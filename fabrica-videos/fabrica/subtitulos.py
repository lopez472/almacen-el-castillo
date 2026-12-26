"""Subtítulos dinámicos (ASS): grupos de 1-3 palabras, la palabra que suena resalta y
"salta". Además rótulo del gancho (0-2 s) y rótulos de impacto por escena."""
from __future__ import annotations

import re

from .voz import AudioEscena, Palabra


def _color_ass(hex_color: str, alfa: str = "00") -> str:
    h = hex_color.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alfa}{b}{g}{r}".upper()


def _t(seg: float) -> str:
    seg = max(seg, 0)
    h = int(seg // 3600)
    m = int(seg % 3600 // 60)
    s = seg % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _limpiar(texto: str) -> str:
    return texto.replace("{", "(").replace("}", ")").replace("\\", "")


def agrupar(palabras: list[Palabra], max_palabras=3, max_letras=16) -> list[list[Palabra]]:
    grupos, actual = [], []
    for p in palabras:
        largo = sum(len(x.texto) + 1 for x in actual) + len(p.texto)
        if actual and (len(actual) >= max_palabras or largo > max_letras
                       or p.inicio - actual[-1].fin > 0.35):
            grupos.append(actual)
            actual = []
        actual.append(p)
        if re.search(r"[.!?…,;:]$", p.texto):
            grupos.append(actual)
            actual = []
    if actual:
        grupos.append(actual)
    return grupos


SIN_TILDE = str.maketrans("ÁÉÍÓÚÜ", "AEIOUU")


def generar_ass(escenas_audio: list[AudioEscena], guion: dict, cfg: dict,
                duracion_total: float, inicios_escena: list[float]) -> str:
    colores = cfg["marca"]["colores"]
    amarillo = _color_ass(colores["secundario"])
    blanco = "&H00FFFFFF"
    negro = "&H00000000"

    # Estilo "pixel": letra de píxeles (Press Start 2P), más pequeña porque es muy ancha.
    pixel = cfg.get("estilo_subtitulos") == "pixel"
    fuente = "Press Start 2P" if pixel else "Inter Black"
    # A 1/6 de resolución (180 px de ancho), 96 px = 16 px = el doble exacto de la cuadrícula de 8 px.
    t_sub, t_gancho, t_rot = (96, 96, 96) if pixel else (96, 104, 72)
    borde, borde_g, sombra = (12, 12, 0) if pixel else (7, 8, 3)
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{fuente},{t_sub},{blanco},{amarillo},{negro},&H96000000,0,0,0,0,100,100,0,0,1,{borde},{sombra},2,70,70,560,1
Style: Gancho,{fuente},{t_gancho},{blanco},{blanco},{negro},&H64000000,0,0,0,0,100,100,0,0,1,{borde_g},{sombra},8,60,60,300,1
Style: Rotulo,{fuente},{t_rot},{negro},{negro},{amarillo},{amarillo},0,0,0,0,100,100,0,0,3,18,0,8,80,80,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev: list[str] = []

    # Gancho: entra con "pop" en los primeros 2.2 s.
    gancho = _limpiar(guion.get("texto_gancho", "")).upper()
    if gancho:
        ev.append(f"Dialogue: 2,{_t(0)},{_t(2.3)},Gancho,,0,0,0,,"
                  r"{\fad(0,180)\fscx40\fscy40\t(0,180,\fscx112\fscy112)\t(180,300,\fscx100\fscy100)}"
                  f"{gancho}")

    # Rótulos de impacto por escena (desde la escena 2 para no chocar con el gancho).
    for i, esc in enumerate(guion["escenas"]):
        rot = _limpiar(esc.get("texto_pantalla", "")).upper().strip()
        if i == 0 or not rot or i >= len(inicios_escena):
            continue
        ini = inicios_escena[i] + 0.15
        fin = min(ini + 1.9, inicios_escena[i] + escenas_audio[i].duracion - 0.05)
        if fin - ini > 0.6:
            ev.append(f"Dialogue: 1,{_t(ini)},{_t(fin)},Rotulo,,0,0,0,,"
                      r"{\fad(80,120)\frz-3\fscx70\fscy70\t(0,150,\fscx100\fscy100)}" + rot)

    # Subtítulos palabra por palabra: el grupo entra con un "pop" y la palabra que suena
    # se pinta de amarillo. Ningún grupo se superpone con el siguiente.
    todas = [p for e in escenas_audio for p in e.palabras]
    grupos = agrupar(todas, 2, 9) if pixel else agrupar(todas)
    for gi, grupo in enumerate(grupos):
        textos = [_limpiar(p.texto).upper() for p in grupo]
        limite = grupos[gi + 1][0].inicio if gi + 1 < len(grupos) else duracion_total
        for k, p in enumerate(grupo):
            ini = p.inicio
            fin = grupo[k + 1].inicio if k + 1 < len(grupo) else min(p.fin + 0.15, limite)
            if fin - ini < 0.04:
                continue
            partes = [r"{\c" + amarillo + r"\3c&H000000&\bord9}" + tx + r"{\r}" if j == k else tx
                      for j, tx in enumerate(textos)]
            entrada = (r"{\fscx82\fscy82\t(0,110,\fscx106\fscy106)\t(110,190,\fscx100\fscy100)}"
                       if k == 0 else "")
            ev.append(f"Dialogue: 0,{_t(ini)},{_t(fin)},Sub,,0,0,0,,{entrada}" + " ".join(partes))
    texto = cab + "\n".join(ev) + "\n"
    if pixel:  # la letra de píxeles dibuja Á, É, Í, Ó, Ú como minúsculas: se escriben sin tilde
        cuerpo = texto.split("[Events]", 1)
        texto = cuerpo[0] + "[Events]" + cuerpo[1].translate(SIN_TILDE)
    return texto
