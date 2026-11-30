"""Montaje final: transiciones, tarjeta de cierre, música, efectos, subtítulos y exportación
1080x1920 H.264/AAC lista para Reels, TikTok y Facebook."""
from __future__ import annotations

import logging
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import CARPETA_MUSICA, FUENTE_TEXTO, FUENTE_TITULO, ASSETS
from .medios import ALTO, ANCHO, FPS, clip_desde_imagen, ejecutar

log = logging.getLogger("fabrica.montaje")

TRANSICION = 0.28
DURACION_TARJETA = 2.6
TRANSICIONES = ["smoothleft", "fade", "slideup", "circleopen", "smoothup", "wipeleft",
                "zoomin", "radial"]


# ── tarjeta final ────────────────────────────────────────────
def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _texto_centrado(d: ImageDraw.ImageDraw, y: int, texto: str, fuente, color, ancho_max=940,
                    interlinea=1.12) -> int:
    palabras, lineas, actual = texto.split(), [], ""
    for p in palabras:
        prueba = f"{actual} {p}".strip()
        if d.textlength(prueba, font=fuente) <= ancho_max:
            actual = prueba
        else:
            lineas.append(actual)
            actual = p
    if actual:
        lineas.append(actual)
    alto = int(fuente.size * interlinea)
    for ln in lineas:
        w = d.textlength(ln, font=fuente)
        d.text(((ANCHO - w) / 2, y), ln, font=fuente, fill=color,
               stroke_width=max(2, fuente.size // 22), stroke_fill=(0, 0, 0))
        y += alto
    return y


def crear_tarjeta_final(cfg: dict, destino: Path, frase: str = "") -> Path:
    m = cfg["marca"]
    c1, c2, osc = _hex(m["colores"]["primario"]), _hex(m["colores"]["secundario"]), \
        _hex(m["colores"]["oscuro"])
    im = Image.new("RGB", (ANCHO, ALTO), osc)
    d = ImageDraw.Draw(im)
    for y in range(ALTO):  # degradado vertical
        t = y / ALTO
        d.line([(0, y), (ANCHO, y)], fill=tuple(int(osc[i] * (1 - t) + c1[i] * t) for i in range(3)))
    brillo = Image.new("L", (ANCHO, ALTO), 0)
    ImageDraw.Draw(brillo).ellipse((140, 420, 940, 1220), fill=150)
    brillo = brillo.filter(ImageFilter.GaussianBlur(160))
    im = Image.composite(Image.new("RGB", (ANCHO, ALTO), c1), im, brillo)
    d = ImageDraw.Draw(im)

    f_marca = ImageFont.truetype(str(FUENTE_TITULO), 118)
    f_frase = ImageFont.truetype(str(FUENTE_TITULO), 76)
    f_dato = ImageFont.truetype(str(FUENTE_TEXTO), 54)
    logo = ASSETS / "logo-mundo-online.png"
    y = 380
    if logo.exists():
        with Image.open(logo) as lg:
            lg = lg.convert("RGBA")
            lg.thumbnail((420, 420))
            im.paste(lg, ((ANCHO - lg.width) // 2, y), lg)
            y += lg.height + 40
    else:
        y = 520
    y = _texto_centrado(d, y, m["nombre"].upper(), f_marca, c2)
    y += 50
    y = _texto_centrado(d, y, frase or m["llamada_accion"], f_frase, (255, 255, 255))
    y += 70
    for dato in (m.get("whatsapp") and f"WhatsApp {m['whatsapp']}", m.get("sitio_web"),
                 m.get("usuario_redes")):
        if dato:
            w = d.textlength(dato, font=f_dato) + 70
            d.rounded_rectangle(((ANCHO - w) / 2, y - 12, (ANCHO + w) / 2, y + 74), 40,
                                fill=(255, 255, 255))
            d.text(((ANCHO - w) / 2 + 35, y), dato, font=f_dato, fill=osc)
            y += 110
    im.save(destino, "JPEG", quality=94)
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
    filtros.append(f"[{previo}]subtitles='{ass_esc}':fontsdir='{fontsdir}',format=yuv420p[vout]")

    # Audio: voz + efectos en cada corte + música con compresión lateral (baja bajo la voz).
    n = len(todos)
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
              "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
              "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS),
              "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
              str(destino)], "montar el video final")
    log.info("Video montado: %s (%.1f s)", destino.name, total)
    return {"duracion": round(total, 2), "musica": musica.name if musica else None,
            "cortes": [round(c, 2) for c in cortes]}


def crear_miniatura(video: Path, segundo: float, destino: Path) -> Path:
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{segundo:.2f}", "-i", str(video),
              "-frames:v", "1", "-vf", "scale=540:960", "-q:v", "3", str(destino)],
             "crear la miniatura")
    return destino
