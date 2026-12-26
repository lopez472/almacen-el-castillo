"""Animación vectorial hecha por Claude (modo "vectorial").

Claude diseña una vez a cada personaje del elenco como SVG con partes nombradas (boca, ojos,
brazos…) y luego escribe cada escena como una página HTML con SVG + animaciones CSS. Un
navegador sin pantalla (Chromium vía Playwright) "congela" el tiempo y toma una foto por
cuadro; ffmpeg arma el clip. El motor añade vida automáticamente:
  • la boca del personaje que está hablando se mueve sincronizada con la voz,
  • los personajes parpadean de forma natural.
No se usan servicios de imágenes ni de video: solo Claude + software libre.
"""
from __future__ import annotations

import logging
import os
import re
import subprocess
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .config import ErrorFabrica
from .medios import FPS, alto, ancho, clip_desde_imagen

log = logging.getLogger("fabrica.animador")

LIENZO_W, LIENZO_H = 1080, 1920     # las escenas se diseñan en este tamaño y se escalan
PARTES = ["cuerpo", "cabeza", "ojos", "boca", "brazo-izq", "brazo-der", "piernas"]

GUIA_ESTILO = """GUÍA DE ESTILO (obligatoria)
- Dibujo animado 2D vectorial moderno y expresivo: formas redondeadas, contornos gruesos
  oscuros (stroke 6-10), colores vivos y degradados suaves, sombras planas, fondos con
  profundidad (3+ capas: fondo, plano medio, primer plano).
- Escenarios latinoamericanos reconocibles y realistas (barrio, tienda, panadería, calle,
  oficina, celular en mano…). Detalles que cuenten la historia.
- Movimiento fluido y con intención: anticipación, rebote y aceleración suave
  (cubic-bezier). Mínimo 4 elementos en movimiento por escena + movimiento de cámara
  (envuelve todo en <div class="camara"> y anímala: acercamiento, paneo o sacudida).
- Exageración cómica en reacciones (saltos, temblores, ojos grandes, sudor, signos).
- Texto dentro de la escena SOLO si ayuda a contar la historia y en español (letreros,
  pantalla de celular, buscador con "0 resultados", estrellas de reseñas). Nunca subtítulos.
- Deja libre de texto la franja inferior (y de 1250 a 1700) porque ahí van los subtítulos,
  y la esquina superior derecha (logo).
- Nada de marcas registradas, logos reales ni personajes con derechos de autor."""


# ─────────────────────────── utilidades HTML/SVG ───────────────────────────
def extraer_bloque(texto: str, etiqueta: str) -> str:
    """Saca el contenido de ```etiqueta ...``` o, si no hay, el documento/SVG crudo."""
    m = re.search(rf"```{etiqueta}\s*\n(.*?)```", texto, re.S | re.I)
    if m:
        return m.group(1).strip()
    if etiqueta == "svg":
        m = re.search(r"<svg\b.*</svg>", texto, re.S | re.I)
    else:
        m = re.search(r"<!doctype html.*</html>|<html\b.*</html>", texto, re.S | re.I)
    if not m:
        raise ErrorFabrica(f"Claude no devolvió un bloque {etiqueta}.")
    return m.group(0).strip()


def sanear(html: str) -> str:
    """Quita scripts, manejadores de eventos y recursos externos (determinismo y seguridad)."""
    html = re.sub(r"<script\b.*?</script>", "", html, flags=re.S | re.I)
    html = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*')", "", html, flags=re.I)
    html = re.sub(r"(?:src|href)\s*=\s*([\"'])(?:https?:)?//[^\"']*\1", 'src=""', html, flags=re.I)
    html = re.sub(r"@import[^;]+;", "", html, flags=re.I)
    html = re.sub(r"url\(\s*([\"']?)(?:https?:)?//[^)]*\)", "none", html, flags=re.I)
    return html


def validar_svg_personaje(svg: str) -> list[str]:
    try:
        raiz = ET.fromstring(svg)
    except ET.ParseError as e:
        raise ErrorFabrica(f"SVG del personaje inválido: {e}") from e
    clases = set()
    for el in raiz.iter():
        clases.update((el.get("class") or "").split())
    return [p for p in ("boca", "ojos") if p not in clases]


def prefijar_ids(svg: str, prefijo: str) -> str:
    """Evita choques de id cuando un mismo SVG aparece varias veces en una escena."""
    ids = set(re.findall(r'\sid="([^"]+)"', svg))
    for i in sorted(ids, key=len, reverse=True):
        svg = re.sub(rf'(\sid="){re.escape(i)}"', rf'\g<1>{prefijo}-{i}"', svg)
        svg = svg.replace(f"url(#{i})", f"url(#{prefijo}-{i})")
        svg = re.sub(rf'((?:xlink:)?href=")#{re.escape(i)}"', rf'\g<1>#{prefijo}-{i}"', svg)
    return svg


def insertar_personajes(html: str, svgs: dict[str, str]) -> str:
    """Rellena cada <div data-personaje="id"></div> con el SVG del personaje."""
    contador = {"n": 0}

    def rellenar(m):
        pid = m.group(2)
        svg = svgs.get(pid)
        if not svg:
            return m.group(0)
        contador["n"] += 1
        svg = re.sub(r"<\?xml[^>]*>", "", svg)
        return f"{m.group(1)}{prefijar_ids(svg, f'{pid}{contador['n']}')}{m.group(3)}"

    return re.sub(r'(<(?:div|g|span)\b[^>]*data-personaje="([\w-]+)"[^>]*>)\s*(</(?:div|g|span)>)',
                  rellenar, html)


# Se inyecta en cada escena: controla el tiempo, la boca y el parpadeo.
MOTOR_JS = r"""
<style>
  html{background:#000}
  body{margin:0;width:1080px;height:1920px;overflow:hidden;position:relative}
  [data-personaje]>svg{display:block;width:100%;height:100%;overflow:visible}
  [data-personaje] .boca,[data-personaje] .ojos{transform-box:fill-box;transform-origin:center}
</style>
<script>
window.__hablas = __HABLAS__;
window.__fijar = function(t){
  document.getAnimations().forEach(a => { a.pause(); a.currentTime = t * 1000; });
  document.querySelectorAll('svg').forEach(s => { if (s.pauseAnimations) { s.pauseAnimations(); s.setCurrentTime(t); } });
  document.querySelectorAll('[data-personaje]').forEach((el, i) => {
    const id = el.getAttribute('data-personaje');
    const habla = window.__hablas.some(h => h.p === id && t >= h.i && t <= h.f);
    const ab = habla ? 1 + 1.1 * Math.abs(Math.sin(t * Math.PI * 2 * 4.3 + i)) : 1;
    el.querySelectorAll('.boca').forEach(b => b.style.transform = 'scaleY(' + ab.toFixed(3) + ')');
    const ciclo = (t + i * 1.37) % 3.4;
    const ojo = ciclo < 0.12 ? 0.12 : 1;
    el.querySelectorAll('.ojos').forEach(o => o.style.transform = 'scaleY(' + ojo + ')');
  });
};
</script>
"""


def preparar_html(html: str, svgs: dict[str, str], hablas: list[dict]) -> str:
    import json
    html = insertar_personajes(sanear(html), svgs)
    motor = MOTOR_JS.replace("__HABLAS__", json.dumps(hablas))
    if re.search(r"</head>", html, re.I):
        return re.sub(r"</head>", lambda _m: motor + "</head>", html, count=1, flags=re.I)
    return motor + html


def navegador(p):
    ruta = os.environ.get("FABRICA_CHROMIUM", "").strip()
    return p.chromium.launch(executable_path=ruta) if ruta else p.chromium.launch()


def renderizar_html(html_final: str, segundos: float, destino: Path, fps: int = FPS) -> Path:
    """Graba la página cuadro a cuadro y produce un MP4 a la resolución de salida."""
    from playwright.sync_api import sync_playwright

    n = max(int(round(segundos * fps)), 1)
    escala = ancho() / LIENZO_W
    pagina_html = destino.with_suffix(".html")
    pagina_html.write_text(html_final, encoding="utf-8")
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps),
         "-c:v", "mjpeg", "-i", "-", "-vf", f"scale={ancho()}:{alto()}:flags=lanczos,fps={FPS},"
         f"format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-an",
         str(destino)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        with sync_playwright() as p:
            b = navegador(p)
            pg = b.new_page(viewport={"width": LIENZO_W, "height": LIENZO_H},
                            device_scale_factor=escala)
            pg.goto(pagina_html.resolve().as_uri())
            pg.wait_for_timeout(250)
            for k in range(n):
                pg.evaluate(f"window.__fijar({k / fps:.4f})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            b.close()
    finally:
        ff.stdin.close()
        err = ff.stderr.read().decode(errors="ignore")
        ff.wait()
    if ff.returncode != 0:
        raise ErrorFabrica(f"ffmpeg falló al grabar la animación: {err[-600:]}")
    return destino


def cuadro_de_prueba(html_final: str, t: float, destino: Path) -> dict:
    """Toma una foto de la escena en el segundo t y mide si tiene contenido visual."""
    from PIL import Image, ImageStat
    from playwright.sync_api import sync_playwright

    pagina_html = destino.with_suffix(".html")
    pagina_html.write_text(html_final, encoding="utf-8")
    errores = []
    with sync_playwright() as p:
        b = navegador(p)
        pg = b.new_page(viewport={"width": LIENZO_W, "height": LIENZO_H})
        pg.on("pageerror", lambda e: errores.append(str(e)))
        pg.goto(pagina_html.resolve().as_uri())
        pg.wait_for_timeout(200)
        pg.evaluate(f"window.__fijar({t:.3f})")
        pg.screenshot(path=str(destino), type="png")
        b.close()
    with Image.open(destino) as im:
        st = ImageStat.Stat(im.convert("L").resize((108, 192)))
    return {"desviacion": st.stddev[0], "errores": errores}


# ─────────────────────────── generación con Claude ───────────────────────────
class AnimadorVectorial:
    def __init__(self, cfg: dict, claude, carpeta_personajes: Path):
        self.cfg = cfg
        self.claude = claude
        self.carpeta = carpeta_personajes
        self.avisos: list[str] = []
        self.colores = cfg["marca"]["colores"]

    # Personajes ------------------------------------------------------------
    def personaje_svg(self, pid: str) -> str | None:
        p = self.cfg["personajes"].get(pid)
        if not p:
            return None
        ruta = self.carpeta / f"{pid}.svg"
        if ruta.exists():
            return ruta.read_text(encoding="utf-8")
        log.info("Claude diseña al personaje %s…", p["nombre"])
        prompt = f"""Diseña al personaje «{p['nombre']}» para una serie de videos animados.
Rol: {p['rol']}. Personalidad: {p['personalidad']}.
Apariencia: {' '.join(p['apariencia'].split())}

Devuelve SOLO un bloque ```svg con un SVG autocontenido:
- viewBox="0 0 400 700", personaje de cuerpo entero, de frente, fondo transparente.
- Estilo dibujo animado 2D: contornos gruesos (#1a1a2e), colores vivos, degradados suaves.
- Partes separadas en <g> con estas clases EXACTAS para poder animarlas:
  {', '.join(f'class="{x}"' for x in PARTES)}.
  "boca" debe ser una forma pequeña (boca cerrada o sonrisa) centrada; "ojos" agrupa ambos ojos.
  Los brazos deben poder rotar desde el hombro.
- Sin <script>, sin imágenes externas, sin texto."""
        for intento in range(2):
            svg = extraer_bloque(self.claude.texto(prompt), "svg")
            try:
                faltan = validar_svg_personaje(svg)
            except ErrorFabrica as e:
                prompt += f"\n\nEl intento anterior falló: {e}. Corrígelo."
                continue
            if faltan:
                self.avisos.append(f"{p['nombre']}: el diseño no trae {', '.join(faltan)}.")
            ruta.write_text(svg, encoding="utf-8")
            return svg
        raise ErrorFabrica(f"No se pudo diseñar al personaje {p['nombre']}.")

    # Escenas ---------------------------------------------------------------
    def _prompt_escena(self, guion: dict, escena: dict, segundos: float, hablas: list[dict],
                       elenco: dict[str, str]) -> str:
        lineas = "\n".join(f"  {h['i']:.1f}-{h['f']:.1f} s · {h['nombre']}: «{h['texto']}»"
                           for h in hablas) or "  (sin diálogo)"
        personajes = "\n".join(
            f'  <div data-personaje="{pid}"></div>  → {self.cfg["personajes"][pid]["nombre"]} '
            f'(SVG 400x700 con <g> {", ".join("." + x for x in PARTES)})'
            for pid in elenco) or "  (ninguno del elenco; dibuja tú los personajes necesarios)"
        return f"""Anima la escena {escena['numero']} de {len(guion['escenas'])} del video «{guion['titulo']}».

PROPÓSITO: {escena['proposito']}
QUÉ PASA: {escena['prompt_imagen']}
MOVIMIENTO: {escena['prompt_movimiento']}
DURACIÓN EXACTA: {segundos:.2f} s
DIÁLOGO (tiempos relativos a la escena):
{lineas}

PERSONAJES DEL ELENCO DISPONIBLES (inclúyelos con el marcador; el motor inserta su SVG):
{personajes}
Coloca y anima el contenedor (posición, tamaño con width/height en px, entrada, saltos,
giros) y sus partes con selectores como [data-personaje="id"] .brazo-der. NO animes .boca
ni .ojos: el motor los mueve solo (habla sincronizada y parpadeo). Personajes secundarios
nuevos: dibújalos tú en SVG dentro de la escena.

Colores de marca para detalles: {self.colores['primario']}, {self.colores['secundario']}.

{GUIA_ESTILO}

FORMATO TÉCNICO (obligatorio)
- Devuelve SOLO un bloque ```html con un documento completo. Lienzo de 1080x1920 px.
- Solo HTML + SVG + CSS. Animaciones con @keyframes CSS y animation-fill-mode: both,
  todas dentro de 0-{segundos:.2f} s (sin bucles infinitos que se corten feo).
- Prohibido: <script>, imágenes o fuentes externas, video, iframes.
- Fuentes: usa font-family "Inter", Arial, sans-serif.
- Sincroniza las acciones con el diálogo (reacciones cuando se dice algo)."""

    def escena(self, guion: dict, escena: dict, segundos: float, hablas: list[dict],
               carpeta: Path) -> tuple[Path, str]:
        elenco = {}
        for pid in {escena.get("personaje_principal") or ""} | {h["p"] for h in hablas}:
            if pid in self.cfg["personajes"]:
                svg = self.personaje_svg(pid)
                if svg:
                    elenco[pid] = svg
        prompt = self._prompt_escena(guion, escena, segundos, hablas, elenco)
        n = escena["numero"]
        ultimo_error = ""
        for intento in range(3):
            texto = self.claude.texto(prompt + (f"\n\nCORRIGE ESTE PROBLEMA DEL INTENTO ANTERIOR: "
                                                f"{ultimo_error}" if ultimo_error else ""))
            try:
                html = preparar_html(extraer_bloque(texto, "html"), elenco, hablas)
            except ErrorFabrica as e:
                ultimo_error = str(e)
                continue
            prueba = cuadro_de_prueba(html, min(segundos * 0.6, segundos - 0.1),
                                      carpeta / f"prueba_{n:02d}.png")
            if prueba["desviacion"] < 6:
                ultimo_error = "la escena se ve vacía o de un solo color en la mitad de su duración"
                continue
            if prueba["errores"]:
                log.info("Escena %d con avisos del navegador: %s", n, prueba["errores"][:2])
            (carpeta / f"escena_{n:02d}.html").write_text(html, encoding="utf-8")
            return carpeta / f"prueba_{n:02d}.png", html
        raise ErrorFabrica(f"La escena {n} no se pudo animar: {ultimo_error}")

    def producir(self, guion: dict, duraciones: list[float], carpeta: Path,
                 escenas_audio) -> list[dict]:
        carpeta.mkdir(parents=True, exist_ok=True)
        # Personajes primero (una sola vez cada uno, sin carreras entre hilos).
        usados = {e.get("personaje_principal") for e in guion["escenas"]}
        usados |= {l["hablante"] for e in guion["escenas"] for l in e["lineas"]}
        for pid in sorted(x for x in usados if x in self.cfg["personajes"]):
            try:
                self.personaje_svg(pid)
            except ErrorFabrica as e:
                self.avisos.append(str(e))

        def una(i: int) -> dict:
            esc, seg, ae = guion["escenas"][i], duraciones[i], escenas_audio[i]
            base = sum(duraciones[:i])
            hablas = [{"p": l["hablante"], "i": round(l["inicio"] - base, 3),
                       "f": round(l["inicio"] - base + l["duracion"], 3),
                       "nombre": self.cfg["personajes"].get(l["hablante"], {}).get("nombre", l["hablante"]),
                       "texto": l["texto"]} for l in ae.lineas]
            clip = carpeta / f"clip_{esc['numero']:02d}.mp4"
            try:
                img, html = self.escena(guion, esc, seg, hablas, carpeta)
                renderizar_html(html, seg + 0.4, clip, int(self.cfg.get("fps_vectorial", FPS)))
                return {"numero": esc["numero"], "imagen": img, "clip": clip,
                        "tipo": "animacion_vectorial", "segundos": seg}
            except ErrorFabrica as e:
                # Respaldo honesto: tarjeta animada con el texto de la escena.
                self.avisos.append(f"Escena {esc['numero']}: {e}. Se usó una tarjeta animada.")
                img = tarjeta_respaldo(esc, self.colores, carpeta / f"respaldo_{esc['numero']:02d}.jpg")
                clip_desde_imagen(img, seg, clip, i)
                return {"numero": esc["numero"], "imagen": img, "clip": clip,
                        "tipo": "tarjeta_respaldo", "segundos": seg}

        with ThreadPoolExecutor(max_workers=int(self.cfg.get("paralelo_claude", 3))) as ex:
            return list(ex.map(una, range(len(guion["escenas"]))))


def tarjeta_respaldo(escena: dict, colores: dict, destino: Path) -> Path:
    from PIL import Image, ImageDraw, ImageFont

    from .config import FUENTE_TITULO
    W, H = ancho(), alto()
    k = W / 1080
    c = colores["primario"].lstrip("#")
    im = Image.new("RGB", (W, H), tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FUENTE_TITULO), int(96 * k))
    texto = (escena.get("texto_pantalla") or escena["lineas"][0]["texto"] if escena["lineas"]
             else escena["proposito"]).upper()
    palabras, lineas, actual = texto.split(), [], ""
    for p in palabras:
        if d.textlength(f"{actual} {p}", font=f) > W * 0.84 and actual:
            lineas.append(actual)
            actual = p
        else:
            actual = f"{actual} {p}".strip()
    lineas.append(actual)
    y = H * 0.32
    for ln in lineas[:5]:
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y), ln, font=f, fill="white", stroke_width=int(5 * k), stroke_fill="black")
        y += f.size * 1.15
    im.save(destino, "JPEG", quality=92)
    return destino


