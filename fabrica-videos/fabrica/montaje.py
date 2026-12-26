"""Montaje final: transiciones, tarjeta de cierre, música, efectos, subtítulos, marca de agua
y exportación vertical (1080x1920 o 4K 2160x3840) H.264/AAC para Reels, TikTok y Facebook."""
from __future__ import annotations

import logging
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import CARPETA_MUSICA, FUENTE_TEXTO, FUENTE_TITULO, ASSETS
from .medios import FPS, alto, ancho, clip_desde_imagen, ejecutar, es_4k

log = logging.getLogger("fabrica.montaje")

TRANSICION = 0.28
DURACION_TARJETA = 2.6
TRANSICIONES = ["smoothleft", "fade", "slideup", "circleopen", "smoothup", "wipeleft",
                "zoomin", "radial"]


# ── tarjeta final ────────────────────────────────────────────
def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _texto_centrado(d: ImageDraw.ImageDraw, y: int, texto: str, fuente, color, ancho_lienzo: int,
                    margen: int, interlinea=1.12) -> int:
    palabras, lineas, actual = texto.split(), [], ""
    for p in palabras:
        prueba = f"{actual} {p}".strip()
        if d.textlength(prueba, font=fuente) <= ancho_lienzo - 2 * margen:
            actual = prueba
        else:
            lineas.append(actual)
            actual = p
    if actual:
        lineas.append(actual)
    salto = int(fuente.size * interlinea)
    for ln in lineas:
        w = d.textlength(ln, font=fuente)
        d.text(((ancho_lienzo - w) / 2, y), ln, font=fuente, fill=color,
               stroke_width=max(2, fuente.size // 22), stroke_fill=(0, 0, 0))
        y += salto
    return y


LOGO_CLARO = ASSETS / "logo-mundo-online.png"         # blanco, para fondos oscuros
LOGO_OSCURO = ASSETS / "logo-mundo-online-oscuro.png"  # original, para fondos claros
LOGO_AGUA = ASSETS / "logo-marca-agua.png"            # blanco con sombra suave


def crear_tarjeta_final(cfg: dict, destino: Path, frase: str = "") -> Path:
    """Tarjeta de cierre con logo, llamada a la acción y contacto, a la resolución de salida."""
    m = cfg["marca"]
    W, H = ancho(), alto()
    k = W / 1080                       # todo se diseña en base 1080 y se escala
    c1, c2, osc = _hex(m["colores"]["primario"]), _hex(m["colores"]["secundario"]), \
        _hex(m["colores"]["oscuro"])
    im = Image.new("RGB", (W, H), osc)
    d = ImageDraw.Draw(im)
    for y in range(H):  # degradado vertical
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(osc[i] * (1 - t) + c1[i] * t) for i in range(3)))
    brillo = Image.new("L", (W, H), 0)
    ImageDraw.Draw(brillo).ellipse((140 * k, 420 * k, 940 * k, 1220 * k), fill=150)
    brillo = brillo.filter(ImageFilter.GaussianBlur(160 * k))
    im = Image.composite(Image.new("RGB", (W, H), c1), im, brillo)
    d = ImageDraw.Draw(im)

    f_marca = ImageFont.truetype(str(FUENTE_TITULO), int(118 * k))
    f_frase = ImageFont.truetype(str(FUENTE_TITULO), int(76 * k))
    f_dato = ImageFont.truetype(str(FUENTE_TEXTO), int(54 * k))
    margen = int(70 * k)
    y = int(470 * k)
    if LOGO_CLARO.exists():
        with Image.open(LOGO_CLARO) as lg:
            lg = lg.convert("RGBA")
            ancho_logo = int(820 * k)
            lg = lg.resize((ancho_logo, int(lg.height * ancho_logo / lg.width)), Image.LANCZOS)
            im.paste(lg, ((W - lg.width) // 2, y), lg)
            y += lg.height + int(90 * k)
    else:
        y = _texto_centrado(d, int(520 * k), m["nombre"].upper(), f_marca, c2, W, margen)
        y += int(50 * k)
    y = _texto_centrado(d, y, frase or m["llamada_accion"], f_frase, (255, 255, 255), W, margen)
    y += int(70 * k)
    for dato in (m.get("whatsapp") and f"WhatsApp {m['whatsapp']}", m.get("sitio_web"),
                 m.get("usuario_redes")):
        if dato:
            w = d.textlength(dato, font=f_dato) + 70 * k
            d.rounded_rectangle(((W - w) / 2, y - 12 * k, (W + w) / 2, y + 74 * k), int(40 * k),
                                fill=(255, 255, 255))
            d.text(((W - w) / 2 + 35 * k, y), dato, font=f_dato, fill=osc)
            y += int(110 * k)
    im.save(destino, "JPEG", quality=95)
    return destino


# ── audio ────────────────────────────────────────────────────
def crear_whoosh(destino: Path) -> Path:
    """Efecto de transición sintetizado (ruido filtrado con barrido), sin derechos de terceros."""
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
              "anoisesrc=color=pink:duration=0.45:amplitude=0.6:sample_rate=48000",
              "-af", "highpass=f=500,lowpass=f=5000,afade=t=in:d=0.18,afade=t=out:st=0.2:d=0.25,"
                     "volume=0.5", "-ac", "2", str(destino)], "crear el efecto de transición")
    return destino


def elegir_musica(semilla: str) -> Path | None:
    pistas = sorted(p for p in CARPETA_MUSICA.glob("*") if p.suffix.lower() in
                    (".mp3", ".wav", ".m4a", ".ogg", ".aac"))
    if not pistas:
        return None
    return random.Random(semilla).choice(pistas)


# ── montaje ──────────────────────────────────────────────────
def montar(clips: list[Path], duraciones: list[float], narracion: Path, ass: Path,
           cfg: dict, destino: Path, trabajo: Path, semilla: str, frase_cierre: str = "") -> dict:
    """Une los clips con transiciones, agrega tarjeta final, audio y subtítulos."""
    trabajo.mkdir(parents=True, exist_ok=True)
    rng = random.Random(semilla)

    # Tarjeta final animada.
    tarjeta_img = crear_tarjeta_final(cfg, trabajo / "tarjeta_final.jpg", frase_cierre)
    tarjeta = clip_desde_imagen(tarjeta_img, DURACION_TARJETA + TRANSICION,
                                trabajo / "clip_tarjeta.mp4", variante=0)
    todos = list(clips) + [tarjeta]
    durs = list(duraciones) + [DURACION_TARJETA]

    # Cada clip (menos el último) se alarga TRANSICION para que el cruce no acorte el video:
    # así la escena i empieza exactamente cuando empieza su audio.
    entradas: list[str] = []
    for c in todos:
        entradas += ["-i", str(c)]
    filtros = []
    for i, d in enumerate(durs):
        largo = d + (TRANSICION if i < len(durs) - 1 else 0)
        # tpad congela el último cuadro por si el clip viene un poco más corto de lo necesario.
        filtros.append(f"[{i}:v]tpad=stop_mode=clone:stop_duration=2,"
                       f"trim=duration={largo:.3f},setpts=PTS-STARTPTS,fps={FPS},"
                       f"format=yuv420p,settb=AVTB[v{i}]")
    previo, acumulado, cortes = "v0", 0.0, []
    for i in range(1, len(durs)):
        acumulado += durs[i - 1]
        tr = rng.choice(TRANSICIONES) if i < len(durs) - 1 else "fadeblack"
        salida = f"x{i}"
        filtros.append(f"[{previo}][v{i}]xfade=transition={tr}:duration={TRANSICION}:"
                       f"offset={acumulado:.3f}[{salida}]")
        previo = salida
        cortes.append(acumulado)
    total = sum(durs)
    fontsdir = str(FUENTE_TITULO.parent).replace(":", r"\:")
    ass_esc = str(ass).replace(":", r"\:").replace("'", r"\'")
    base_sub = previo
    extra_entradas: list[str] = []
    logo_agua = LOGO_AGUA if LOGO_AGUA.exists() else LOGO_CLARO
    if cfg.get("marca_de_agua", True) and logo_agua.exists():
        # Logo pequeño arriba a la derecha; se oculta durante la tarjeta final (que ya lo trae).
        idx_logo = len(todos)
        extra_entradas = ["-i", str(logo_agua)]
        wl = int(ancho() * 0.22) // 2 * 2
        mx, my = int(ancho() * 0.045), int(alto() * 0.045)
        filtros.append(f"[{idx_logo}:v]scale={wl}:-2:flags=lanczos,format=rgba,"
                       f"colorchannelmixer=aa=0.85[logo]")
        filtros.append(f"[{previo}][logo]overlay=W-w-{mx}:{my}:"
                       f"enable='lt(t,{total - DURACION_TARJETA:.3f})'[conlogo]")
        base_sub = "conlogo"
    filtros.append(f"[{base_sub}]subtitles='{ass_esc}':fontsdir='{fontsdir}',format=yuv420p[vout]")

    # Audio: voz + efectos en cada corte + música con compresión lateral (baja bajo la voz).
    entradas += extra_entradas
    n = len(todos) + (1 if extra_entradas else 0)
    whoosh = crear_whoosh(trabajo / "whoosh.wav")
    entradas += ["-i", str(narracion), "-i", str(whoosh)]
    i_voz, i_wh = n, n + 1
    musica = elegir_musica(semilla)
    a = [f"[{i_voz}:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={total:.3f},"
         f"volume=1.0[voz]"]
    mezcla = ["[voz]"]
    if cortes:
        a.append(f"[{i_wh}:a]asplit={len(cortes)}" + "".join(f"[w{k}]" for k in range(len(cortes))))
        for k, t in enumerate(cortes):
            ms = max(int((t - 0.18) * 1000), 0)
            a.append(f"[w{k}]adelay={ms}|{ms},volume=0.35[wd{k}]")
            mezcla.append(f"[wd{k}]")
    if musica:
        entradas += ["-stream_loop", "-1", "-i", str(musica)]
        i_mu = n + 2
        vol = float(cfg.get("volumen_musica", 0.12))
        a.append(f"[{i_mu}:a]aresample=48000,aformat=channel_layouts=stereo,"
                 f"atrim=duration={total:.3f},volume={vol * 2.2:.3f},"
                 f"afade=t=in:d=0.4,afade=t=out:st={max(total - 1.6, 0):.3f}:d=1.6[mus]")
        a.append("[voz]asplit=2[voz1][vozsc]")
        a.append("[mus][vozsc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[musd]")
        mezcla[0] = "[voz1]"
        mezcla.append("[musd]")
    a.append("".join(mezcla) + f"amix=inputs={len(mezcla)}:duration=first:normalize=0,"
             f"atrim=duration={total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")
    filtros += a

    ejecutar(["ffmpeg", "-y", "-loglevel", "error", *entradas,
              "-filter_complex", ";".join(filtros), "-map", "[vout]", "-map", "[aout]",
              "-t", f"{total:.3f}", "-c:v", "libx264", *codificacion_video(),
              "-pix_fmt", "yuv420p", "-r", str(FPS),
              "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
              str(destino)], "montar el video final")
    log.info("Video montado: %s (%.1f s)", destino.name, total)
    return {"duracion": round(total, 2), "musica": musica.name if musica else None,
            "cortes": [round(c, 2) for c in cortes]}


def codificacion_video() -> list[str]:
    """Parámetros H.264: en 4K se limita la tasa de bits para que el archivo sea manejable."""
    if es_4k():
        return ["-preset", "fast", "-crf", "19", "-maxrate", "28M", "-bufsize", "56M",
                "-profile:v", "high", "-level:v", "5.1"]
    return ["-preset", "medium", "-crf", "20", "-profile:v", "high", "-level:v", "4.1"]


def crear_vista_previa(video: Path, destino: Path) -> Path:
    """Copia liviana en 1080x1920 (para Telegram, que acepta hasta 50 MB)."""
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf",
              "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast",
              "-crf", "24", "-maxrate", "8M", "-bufsize", "16M", "-c:a", "aac", "-b:a", "128k",
              "-movflags", "+faststart", str(destino)], "crear la vista previa")
    return destino


def pixelar(origen: Path, destino: Path, ancho_bajo: int = 180, colores: int = 128) -> Path:
    """Convierte un video en pixel art: lo reduce a baja resolución, limita la paleta sin
    difuminado y lo amplía con píxeles nítidos (vecino más cercano) a la resolución de salida."""
    alto_bajo = ancho_bajo * 16 // 9
    vf = (f"scale={ancho_bajo}:{alto_bajo}:flags=area,split[a][b];"
          f"[a]palettegen=max_colors={colores}:stats_mode=full:reserve_transparent=0[p];"
          f"[b][p]paletteuse=dither=none,scale={ancho()}:{alto()}:flags=neighbor,format=yuv420p")
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-i", str(origen), "-filter_complex", vf,
              "-c:v", "libx264", *codificacion_video(), "-tune", "animation", "-r", str(FPS),
              "-c:a", "copy", "-movflags", "+faststart", str(destino)], "pixelar el video")
    return destino


def crear_miniatura(video: Path, segundo: float, destino: Path) -> Path:
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{segundo:.2f}", "-i", str(video),
              "-frames:v", "1", "-vf", "scale=540:960", "-q:v", "3", str(destino)],
             "crear la miniatura")
    return destino
