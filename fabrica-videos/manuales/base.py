"""Piezas comunes para videos hechos a mano en vector plano: personajes SVG con partes
animables (boca, ojos, brazos…) y la base HTML/CSS de cada escena (1080x1920)."""
from __future__ import annotations

from pathlib import Path

FUENTES = (Path(__file__).resolve().parent.parent / "assets" / "fuentes").as_uri()


def persona(piel: str, pelo: str, peinado: str, camisa: str, pantalon: str, zapatos: str = "#2b2d42",
            delantal: str | None = None, bigote: str | None = None, gorra: str | None = None,
            aretes: str | None = None, panza: bool = False, extra_mano: str = "", audifonos: str | None = None) -> str:
    """Personaje de cuerpo entero, viewBox 400x700, sin contornos (estilo plano)."""
    sombra_piel = "rgba(0,0,0,.12)"
    ancho_cuerpo = 104 if panza else 88
    pelo_svg = {
        "corto": f'<path d="M112 178c-6-70 40-108 92-108 56 0 96 38 86 108-12-30-30-46-50-52-40 18-90 18-128 52z" fill="{pelo}"/>',
        "cola": f'<path d="M110 186c-8-76 40-116 94-116s100 40 90 116c-16-34-44-56-94-60-46 4-74 26-90 60z" fill="{pelo}"/>'
                f'<circle cx="300" cy="120" r="34" fill="{pelo}"/><circle cx="318" cy="150" r="28" fill="{pelo}"/>'
                f'<circle cx="296" cy="96" r="22" fill="{pelo}"/>',
        "mono": f'<path d="M112 184c-8-74 40-112 92-112s98 38 88 112c-14-30-42-52-90-56-46 4-74 26-90 56z" fill="{pelo}"/>'
                f'<circle cx="200" cy="74" r="40" fill="{pelo}"/>',
        "calvo": f'<path d="M116 200c-8-30 0-52 14-60v70zM284 200c8-30 0-52-14-60v70z" fill="{pelo}"/>',
        "largo": f'<path d="M106 300c-30-110-10-230 98-230s128 120 98 230c-14-60-14-120-24-150-30-20-118-20-150 0-10 30-10 90-22 150z" fill="{pelo}"/>',
    }[peinado]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 700">
<ellipse cx="200" cy="676" rx="120" ry="16" fill="rgba(0,0,0,.18)"/>
<g class="piernas">
  <rect x="152" y="470" width="42" height="190" rx="18" fill="{pantalon}"/>
  <rect x="206" y="470" width="42" height="190" rx="18" fill="{pantalon}"/>
  <path d="M138 662q0-22 30-22h26v28h-56z" fill="{zapatos}"/><path d="M206 640h26q30 0 30 22v6h-56z" fill="{zapatos}"/>
</g>
<g class="brazo-izq">
  <rect x="{200 - ancho_cuerpo - 26}" y="300" width="40" height="170" rx="20" fill="{camisa}"/>
  <circle cx="{200 - ancho_cuerpo - 6}" cy="476" r="22" fill="{piel}"/>
</g>
<g class="brazo-der">
  <rect x="{200 + ancho_cuerpo - 14}" y="300" width="40" height="170" rx="20" fill="{camisa}"/>
  <circle cx="{200 + ancho_cuerpo + 6}" cy="476" r="22" fill="{piel}"/>{extra_mano}
</g>
<g class="cuerpo">
  <path d="M{200 - ancho_cuerpo} 330q0-44 44-44h{2 * ancho_cuerpo - 88}q44 0 44 44l{10 if panza else 4} 170h-{2 * ancho_cuerpo + (20 if panza else 8)}z" fill="{camisa}"/>
  <path d="M{200 + ancho_cuerpo - 10} 330l{14 if panza else 8} 170h-30z" fill="rgba(0,0,0,.10)"/>
  {f'<path d="M150 330h100l8 176H142z" fill="{delantal}"/><path d="M160 330q40-50 80 0" fill="none" stroke="{delantal}" stroke-width="10"/><rect x="172" y="410" width="56" height="40" rx="8" fill="rgba(0,0,0,.08)"/>' if delantal else ''}
  <rect x="184" y="250" width="32" height="44" rx="10" fill="{piel}"/>
  <path d="M184 270h32v16q-16 10-32 0z" fill="{sombra_piel}"/>
</g>
<g class="cabeza">
  {pelo_svg if peinado == "largo" else ""}
  <circle cx="116" cy="196" r="20" fill="{piel}"/><circle cx="284" cy="196" r="20" fill="{piel}"/>
  <circle cx="200" cy="186" r="88" fill="{piel}"/>
  <path d="M200 98a88 88 0 0 1 88 88 88 88 0 0 1-60 83c40-40 44-110-28-171z" fill="{sombra_piel}"/>
  {pelo_svg if peinado != "largo" else ""}
  {f'<circle cx="114" cy="226" r="9" fill="none" stroke="{aretes}" stroke-width="6"/><circle cx="286" cy="226" r="9" fill="none" stroke="{aretes}" stroke-width="6"/>' if aretes else ''}
  <circle cx="148" cy="222" r="14" fill="#ff8a8a" opacity=".45"/><circle cx="252" cy="222" r="14" fill="#ff8a8a" opacity=".45"/>
  <path d="M152 156q16-12 34-4M214 152q18-8 34 4" stroke="#2b2b2b" stroke-width="7" stroke-linecap="round" fill="none"/>
  <path d="M200 192q-10 18 2 22" stroke="rgba(0,0,0,.25)" stroke-width="6" stroke-linecap="round" fill="none"/>
  {f'<path d="M160 224q40-26 80 0q-10 14-40 6-30 8-40-6z" fill="{bigote}"/>' if bigote else ''}
  {f'<path d="M106 150q4-70 94-74 90 4 94 74z" fill="{gorra}"/><path d="M106 150h210q-10 18-50 18H106z" fill="{gorra}"/><path d="M106 146h188" stroke="rgba(0,0,0,.18)" stroke-width="6"/>' if gorra else ''}
  {f'<path d="M104 196q0-110 96-110t96 110" fill="none" stroke="{audifonos}" stroke-width="12"/><rect x="92" y="176" width="26" height="48" rx="10" fill="{audifonos}"/><rect x="282" y="176" width="26" height="48" rx="10" fill="{audifonos}"/><path d="M104 220q10 40 60 40" fill="none" stroke="{audifonos}" stroke-width="6"/><circle cx="168" cy="260" r="8" fill="{audifonos}"/>' if audifonos else ''}
</g>
<g class="ojos">
  <ellipse cx="168" cy="182" rx="14" ry="17" fill="#fff"/><ellipse cx="232" cy="182" rx="14" ry="17" fill="#fff"/>
  <circle cx="171" cy="185" r="8" fill="#1d1d2b"/><circle cx="235" cy="185" r="8" fill="#1d1d2b"/>
  <circle cx="174" cy="181" r="3" fill="#fff"/><circle cx="238" cy="181" r="3" fill="#fff"/>
</g>
<g class="boca"><path d="M180 238q20 22 40 0z" fill="#8c1d2c"/><path d="M188 244q12 6 24 0" stroke="#ff7b8a" stroke-width="5" stroke-linecap="round"/></g>
</svg>"""


def webi(pantalla: str = "#2563eb", marco: str = "#ffffff", acento: str = "#facc15") -> str:
    """Mascota de Mundo Online: una ventana de navegador con vida."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 700">
<ellipse cx="200" cy="676" rx="100" ry="14" fill="rgba(0,0,0,.16)"/>
<g class="brazo-izq"><rect x="20" y="330" width="70" height="30" rx="15" fill="{marco}"/><circle cx="24" cy="345" r="22" fill="{marco}"/></g>
<g class="brazo-der"><rect x="310" y="330" width="70" height="30" rx="15" fill="{marco}"/><circle cx="376" cy="345" r="22" fill="{marco}"/></g>
<g class="cuerpo">
  <rect x="70" y="170" width="260" height="380" rx="40" fill="{marco}"/>
  <rect x="88" y="236" width="224" height="296" rx="24" fill="{pantalla}"/>
  <path d="M88 420c60-40 150-40 224 10v78a24 24 0 0 1-24 24H112a24 24 0 0 1-24-24z" fill="rgba(255,255,255,.12)"/>
  <rect x="150" y="560" width="22" height="90" rx="11" fill="{marco}"/><rect x="228" y="560" width="22" height="90" rx="11" fill="{marco}"/>
  <path d="M130 650q0-18 30-18h20v24h-50zM220 632h20q30 0 30 18v6h-50z" fill="#1d1d2b"/>
</g>
<g class="cabeza">
  <circle cx="110" cy="204" r="9" fill="#ff5f57"/><circle cx="138" cy="204" r="9" fill="#febc2e"/><circle cx="166" cy="204" r="9" fill="#28c840"/>
  <rect x="190" y="194" width="118" height="20" rx="10" fill="#e5e7eb"/>
  <path d="M200 136l10 24 26 2-20 16 6 26-22-14-22 14 6-26-20-16 26-2z" fill="{acento}"/>
  <rect x="196" y="160" width="8" height="14" fill="{acento}"/>
</g>
<g class="ojos">
  <ellipse cx="160" cy="330" rx="26" ry="32" fill="#fff"/><ellipse cx="240" cy="330" rx="26" ry="32" fill="#fff"/>
  <circle cx="165" cy="336" r="14" fill="#0b1220"/><circle cx="245" cy="336" r="14" fill="#0b1220"/>
  <circle cx="170" cy="328" r="5" fill="#fff"/><circle cx="250" cy="328" r="5" fill="#fff"/>
</g>
<g class="boca"><path d="M168 400q32 34 64 0z" fill="#0b1220"/><path d="M182 412q18 10 36 0" stroke="#ff7b8a" stroke-width="7" stroke-linecap="round"/></g>
</svg>"""


CSS_BASE = """
@font-face{font-family:Inter;font-weight:900;src:url('__FUENTES__/Inter-Black.otf')}
@font-face{font-family:Inter;font-weight:700;src:url('__FUENTES__/Inter-Bold.otf')}
*{box-sizing:border-box}
body{margin:0;width:1080px;height:1920px;overflow:hidden;font-family:Inter,Arial,sans-serif;position:relative}
.camara{position:absolute;inset:0;transform-origin:50% 55%}
.abs{position:absolute}
[data-personaje]{position:absolute;width:400px;height:700px}
[data-personaje] .brazo-izq{transform-box:fill-box;transform-origin:70% 6%}
[data-personaje] .brazo-der{transform-box:fill-box;transform-origin:30% 6%}
[data-personaje] .cabeza{transform-box:fill-box;transform-origin:50% 90%}
.sombra{filter:none}
@keyframes zoomLento{from{transform:scale(1)}to{transform:scale(1.1)}}
@keyframes zoomOut{from{transform:scale(1.14)}to{transform:scale(1)}}
@keyframes panIzq{from{transform:scale(1.12) translateX(40px)}to{transform:scale(1.12) translateX(-40px)}}
@keyframes temblor{0%,100%{transform:translate(0,0)}20%{transform:translate(-14px,6px)}40%{transform:translate(12px,-8px)}60%{transform:translate(-10px,4px)}80%{transform:translate(8px,-4px)}}
@keyframes pop{0%{transform:scale(0) rotate(-12deg);opacity:0}60%{transform:scale(1.18) rotate(4deg);opacity:1}100%{transform:scale(1) rotate(0)}}
@keyframes entrarIzq{from{transform:translateX(-1200px)}to{transform:none}}
@keyframes entrarDer{from{transform:translateX(1200px)}to{transform:none}}
@keyframes subir{from{transform:translateY(500px);opacity:0}to{transform:none;opacity:1}}
@keyframes caer{from{transform:translateY(-1400px) rotate(-30deg)}to{transform:none}}
@keyframes flotar{0%,100%{transform:translateY(0)}50%{transform:translateY(-24px)}}
@keyframes saltito{0%,100%{transform:translateY(0) scaleY(1)}40%{transform:translateY(-60px) scaleY(1.04)}70%{transform:translateY(0) scaleY(.94)}}
@keyframes girar{to{transform:rotate(360deg)}}
@keyframes latir{0%,100%{transform:scale(1)}50%{transform:scale(1.12)}}
@keyframes brazoArriba{0%,100%{transform:rotate(0)}30%,80%{transform:rotate(150deg)}}
@keyframes brazoArribaD{0%,100%{transform:rotate(0)}30%,80%{transform:rotate(-150deg)}}
@keyframes saludo{0%,100%{transform:rotate(-120deg)}50%{transform:rotate(-160deg)}}
@keyframes manoCabezaI{to{transform:rotate(160deg)}}
@keyframes manoCabezaD{to{transform:rotate(-160deg)}}
@keyframes cabeceo{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}
@keyframes negar{0%,100%{transform:rotate(0)}25%{transform:rotate(-9deg)}75%{transform:rotate(9deg)}}
@keyframes gota{0%{transform:translateY(0);opacity:0}20%{opacity:1}100%{transform:translateY(160px);opacity:0}}
@keyframes confeti{from{transform:translateY(-200px) rotate(0)}to{transform:translateY(2100px) rotate(720deg)}}
@keyframes aparecer{from{opacity:0}to{opacity:1}}
@keyframes bocadillo{0%{transform:scale(0);opacity:0}70%{transform:scale(1.08);opacity:1}100%{transform:scale(1);opacity:1}}
@keyframes rodar{from{transform:translateX(-300px) rotate(0)}to{transform:translateX(1400px) rotate(900deg)}}
@keyframes cruzar{from{transform:translateX(-500px)}to{transform:translateX(1500px)}}
@keyframes humo{0%{transform:translateY(0) scale(.6);opacity:.9}100%{transform:translateY(-260px) scale(1.6);opacity:0}}
@keyframes chispa{0%,100%{opacity:0;transform:scale(.4)}50%{opacity:1;transform:scale(1.1)}}
"""


def escena(css: str, cuerpo: str, duracion: float) -> str:
    """Documento HTML de una escena. En `css` y `cuerpo` se puede usar {D} = duración (s)."""
    d = f"{duracion:.2f}"
    return ("<!doctype html><html><head><meta charset='utf-8'><style>"
            + CSS_BASE.replace("__FUENTES__", FUENTES) + css.replace("{D}", d)
            + "</style></head><body>" + cuerpo.replace("{D}", d) + "</body></html>")


def confeti(n: int = 40, colores=("#facc15", "#22c55e", "#3b82f6", "#ef4444", "#ffffff"), semilla: int = 7) -> str:
    s, piezas = semilla, []
    for i in range(n):
        s = s * 16807 % 2147483647
        x = s % 1080
        s = s * 16807 % 2147483647
        retraso = (s % 1000) / 1000 * 1.6
        c = colores[i % len(colores)]
        w, h = (18, 30) if i % 2 else (24, 24)
        piezas.append(f'<div class="abs" style="left:{x}px;top:0;width:{w}px;height:{h}px;background:{c};'
                      f'border-radius:{50 if i % 3 == 0 else 4}%;animation:confeti {2.4 + (i % 5) * .3:.1f}s linear {retraso:.2f}s both"></div>')
    return "".join(piezas)
