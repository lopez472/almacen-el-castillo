"""Dobles de prueba para ejecutar el pipeline SIN llamar a servicios externos.

Solo se usan en las pruebas automáticas (pytest). La producción real nunca los importa.
"""
from __future__ import annotations

import copy
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from fabrica.voz import AudioLinea, Palabra, _palabras_uniformes, TASA

GUION = {
    "titulo": "La panadería invisible",
    "texto_gancho": "¡Nadie encuentra este pan!",
    "personajes_usados": ["ramiro", "webi"],
    "escenas": [
        {"numero": 1, "proposito": "gancho", "personaje_principal": "ramiro",
         "prompt_imagen": "baker alone in an empty bakery", "prompt_movimiento": "camera pushes in",
         "texto_pantalla": "",
         "lineas": [{"hablante": "ramiro", "voz": "hombre_mayor",
                     "texto": "¡Hice el mejor pan del mundo y nadie vino!"}]},
        {"numero": 2, "proposito": "historia", "personaje_principal": "",
         "prompt_imagen": "customer searching on phone", "prompt_movimiento": "pan left",
         "texto_pantalla": "0 RESULTADOS",
         "lineas": [{"hablante": "narrador", "voz": "narrador",
                     "texto": "Mientras tanto, Sofía buscaba pan artesanal cerca en Google."},
                    {"hablante": "Sofía", "voz": "mujer_joven",
                     "texto": "¿Panadería Don Ramiro? No aparece nada."}]},
        {"numero": 3, "proposito": "problema", "personaje_principal": "ramiro",
         "prompt_imagen": "baker confused", "prompt_movimiento": "baker scratches head",
         "texto_pantalla": "",
         "lineas": [{"hablante": "ramiro", "voz": "hombre_mayor",
                     "texto": "Pero si llevo treinta años aquí, ¡todo el barrio me conoce!"}]},
        {"numero": 4, "proposito": "solucion", "personaje_principal": "webi",
         "prompt_imagen": "website mascot appears", "prompt_movimiento": "mascot spins",
         "texto_pantalla": "VISIBLE 24/7",
         "lineas": [{"hablante": "webi", "voz": "narrador_joven",
                     "texto": "El barrio sí, Don Ramiro, pero Internet no. Con una página web te "
                              "encuentran, ven tu menú y te escriben por WhatsApp."}]},
        {"numero": 5, "proposito": "cierre", "personaje_principal": "ramiro",
         "prompt_imagen": "bakery full of customers", "prompt_movimiento": "crowd celebrates",
         "texto_pantalla": "",
         "lineas": [{"hablante": "narrador", "voz": "narrador",
                     "texto": "¿Tu negocio también es invisible? Escríbenos y te creamos tu "
                              "página web profesional."}]},
    ],
    "publicacion": {"titulo_corto": "Panadería invisible", "instagram": "¿Te pasa? 🥖",
                    "tiktok": "Nadie encontraba su pan 😅", "facebook": "Historia real de barrio.",
                    "hashtags": ["paginaweb", "#emprendedores", "negocios colombia"],
                    "pregunta_para_comentarios": "¿Tu negocio aparece en Google?"},
}


class ClaudeFalso:
    """Responde según el esquema pedido con datos fijos."""

    def __init__(self, puntajes=(9, 9)):
        self.uso = {"input_tokens": 1000, "output_tokens": 500}
        self.puntajes = list(puntajes)
        self.llamadas = []

    def investigar(self, sistema, mensaje, max_busquedas=5):
        self.llamadas.append("investigar")
        return "- Temporada navideña: más búsquedas de regalos locales."

    def json(self, sistema, mensaje, esquema, esfuerzo="high", max_tokens=16000, imagenes=None):
        props = esquema["properties"]
        if "ideas" in props:
            self.llamadas.append("ideas")
            return {"ideas": [
                {"titulo": f"Idea {i}", "formato": "giro_inesperado",
                 "premisa": f"Premisa original número {i} sobre {tema}",
                 "gancho": "Un pan que vuela", "problema": "nadie lo encuentra",
                 "solucion_web": "aparecer en Google", "giro_humor": "el pan se queja",
                 "personajes": ["ramiro"]}
                for i, tema in enumerate(["panaderos astronautas", "peluquería del futuro",
                                          "taller de motos parlante"])]}
        if "patrones_ganadores" in props:
            self.llamadas.append("radar")
            self.ultimo_radar = mensaje
            return {"videos": [{"indice": 0, "por_que_funciona": "giro absurdo en 1 s",
                                "tipo_de_gancho": "objeto que habla", "formato": "mini historia",
                                "estructura": "gancho-conflicto-giro", "estilo_visual": "3D cartoon",
                                "como_adaptarlo_a_paginas_web": "la web habla con el dueño"}],
                    "patrones_ganadores": ["objetos que hablan"], "ganchos_que_funcionan": ["¿Y si tu tienda hablara?"],
                    "ideas_adaptadas": [{"titulo": "La vitrina habla", "premisa": "...", "basada_en": [0]}],
                    "evitar": ["memes viejos"]}
        if "evaluaciones" in props:
            self.llamadas.append("eval_ideas")
            return {"evaluaciones": [
                {"indice": i, "gancho": 8, "originalidad": 8 - i, "humor": 7, "claridad": 8,
                 "potencial_compartir": 7, "repetida": False, "comentario": "ok"}
                for i in range(3)]}
        if "puntajes" in props:
            self.llamadas.append("critica")
            p = self.puntajes.pop(0) if self.puntajes else 9
            return {"puntajes": {k: p for k in props["puntajes"]["properties"]},
                    "problemas_graves": [], "mejoras": ["más ritmo"]}
        if "escenas" in props:
            self.llamadas.append("guion")
            return copy.deepcopy(GUION)
        raise AssertionError("esquema inesperado")


def imagen_prueba(ruta: Path, semilla: str) -> Path:
    rnd = random.Random(semilla)
    im = Image.new("RGB", (768, 1344), tuple(rnd.randint(30, 220) for _ in range(3)))
    d = ImageDraw.Draw(im)
    for _ in range(25):
        x, y = rnd.randint(0, 700), rnd.randint(0, 1300)
        d.ellipse((x, y, x + rnd.randint(40, 240), y + rnd.randint(40, 240)),
                  fill=tuple(rnd.randint(0, 255) for _ in range(3)))
    im.save(ruta, "JPEG", quality=90)
    return ruta


class ReplicateFalso:
    """Simula Replicate generando archivos locales; registra las entradas recibidas."""

    def __init__(self):
        self.predicciones = []
        self.entradas = []

    def esquema(self, modelo):
        if "esrgan" in modelo:
            return {"image": {}, "scale": {"type": "number", "maximum": 10}, "face_enhance": {}}
        if "kling" in modelo:
            return {"prompt": {"type": "string"}, "start_image": {"type": "string"},
                    "duration": {"type": "integer", "enum": [5, 10]},
                    "mode": {"enum": ["standard", "pro"]},
                    "negative_prompt": {"type": "string"}}
        if "kontext" in modelo:
            return {"prompt": {}, "input_image": {}, "aspect_ratio": {"enum": ["1:1", "9:16"]},
                    "output_format": {"enum": ["jpg", "png"]}}
        return {"prompt": {}, "aspect_ratio": {"enum": ["1:1", "9:16", "16:9"]},
                "output_format": {"enum": ["webp", "jpg", "png"]}, "safety_tolerance": {}}

    def predecir(self, modelo, entrada, limite_s=900):
        self.entradas.append((modelo, entrada))
        self.predicciones.append({"modelo": modelo})
        return f"https://falso/{modelo}/{len(self.predicciones)}"

    def descargar(self, url, destino: Path):
        if "kling" in url:
            img = imagen_prueba(destino.with_suffix(".src.jpg"), url)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(img),
                            "-vf", "scale=720:1280,zoompan=z='1+0.002*on':d=150:s=720x1280:fps=24",
                            "-frames:v", "120", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                            str(destino)], check=True)
        elif "esrgan" in url:
            Image.open(self.entradas_imagen_tmp()).resize((2880, 5120)).save(destino, "JPEG")
        else:
            imagen_prueba(destino, url)
        return destino

    def entradas_imagen_tmp(self):
        import base64, tempfile
        datos = base64.b64decode(self.entradas[-1][1]["image"].split(",", 1)[1])
        f = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
        f.write(datos)
        f.close()
        return f.name


def linea_falsa(self, texto, voz, hablante, carpeta, idx, tempo=1.0):
    """Voz sintética (tonos) con la duración aproximada de una narración real."""
    dur = round(max(0.8, len(texto.split()) * 0.36) / tempo, 3)
    wav = carpeta / f"voz_{idx}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"sine=frequency=220:duration={dur}:sample_rate={TASA}", "-af",
                    "volume=0.6,tremolo=f=6:d=0.7", "-ac", "1", "-c:a", "pcm_s16le", str(wav)],
                   check=True)
    return AudioLinea(wav, dur, _palabras_uniformes(texto, dur), hablante, "prueba")


__all__ = ["ClaudeFalso", "ReplicateFalso", "linea_falsa", "GUION", "Palabra"]


class ApifyFalso:
    """Devuelve resultados con el formato de los actores de TikTok e Instagram."""

    def __init__(self, tiktok=None, instagram=None):
        self.ejecuciones = 0
        self.entradas = []
        self.datos = {"tiktok": tiktok or [], "instagram": instagram or []}

    def ejecutar(self, actor, entrada, max_items, limite_s=600):
        self.ejecuciones += 1
        self.entradas.append((actor, entrada, max_items))
        return self.datos["tiktok" if "tiktok" in actor else "instagram"]


SVG_PERSONAJE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 700">
<defs><linearGradient id="piel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c98b5a"/><stop offset="1" stop-color="#a86b3c"/></linearGradient></defs>
<g class="piernas"><rect x="140" y="520" width="50" height="160" rx="20" fill="#2d3a5c" stroke="#1a1a2e" stroke-width="8"/><rect x="210" y="520" width="50" height="160" rx="20" fill="#2d3a5c" stroke="#1a1a2e" stroke-width="8"/></g>
<g class="cuerpo"><rect x="110" y="300" width="180" height="250" rx="60" fill="#ffffff" stroke="#1a1a2e" stroke-width="8"/></g>
<g class="brazo-izq"><rect x="70" y="320" width="45" height="170" rx="22" fill="url(#piel)" stroke="#1a1a2e" stroke-width="8"/></g>
<g class="brazo-der"><rect x="285" y="320" width="45" height="170" rx="22" fill="url(#piel)" stroke="#1a1a2e" stroke-width="8"/></g>
<g class="cabeza"><circle cx="200" cy="200" r="110" fill="url(#piel)" stroke="#1a1a2e" stroke-width="8"/>
<path d="M140 245 Q200 215 260 245" stroke="#555" stroke-width="18" fill="none"/></g>
<g class="ojos"><circle cx="160" cy="185" r="18" fill="#fff" stroke="#1a1a2e" stroke-width="6"/><circle cx="240" cy="185" r="18" fill="#fff" stroke="#1a1a2e" stroke-width="6"/><circle cx="162" cy="188" r="8"/><circle cx="242" cy="188" r="8"/></g>
<g class="boca"><ellipse cx="200" cy="262" rx="26" ry="9" fill="#7a1f1f" stroke="#1a1a2e" stroke-width="5"/></g>
</svg>"""

HTML_ESCENA = """<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;width:1080px;height:1920px;background:linear-gradient(#7dd3fc,#fde68a);font-family:Inter,Arial}
.camara{position:absolute;inset:0;animation:zoom 4s ease-in-out both}
@keyframes zoom{from{transform:scale(1)}to{transform:scale(1.12)}}
.sol{position:absolute;left:760px;top:140px;width:200px;height:200px;border-radius:50%;background:#facc15;animation:latir 1s ease-in-out infinite alternate}
@keyframes latir{to{transform:scale(1.15)}}
.tienda{position:absolute;left:90px;top:520px;width:900px;height:700px;background:#ef4444;border:10px solid #1a1a2e;border-radius:30px}
.letrero{position:absolute;left:250px;top:430px;padding:20px 50px;background:#fff;border:8px solid #1a1a2e;border-radius:20px;font-size:70px;font-weight:900;animation:caer .8s cubic-bezier(.3,1.6,.6,1) both}
@keyframes caer{from{transform:translateY(-600px) rotate(-20deg)}}
[data-personaje="ramiro"]{position:absolute;left:330px;top:820px;width:400px;height:700px;animation:entrar 1s ease-out both}
@keyframes entrar{from{transform:translateX(-900px)}}
[data-personaje="ramiro"] .brazo-der{transform-box:fill-box;transform-origin:top center;animation:saludo .5s ease-in-out infinite alternate}
@keyframes saludo{to{transform:rotate(-60deg)}}
</style></head><body><div class="camara"><div class="sol"></div><div class="tienda"></div>
<div class="letrero">PANADERÍA</div><div data-personaje="ramiro"></div></div></body></html>"""


class ClaudeCodeFalso(ClaudeFalso):
    """Como ClaudeFalso, pero además dibuja (devuelve SVG/HTML fijos)."""

    def texto(self, mensaje, sistema="", herramientas="", max_turnos=4):
        if "Diseña al personaje" in mensaje:
            self.llamadas.append("personaje")
            return "```svg\n" + SVG_PERSONAJE + "\n```"
        self.llamadas.append("escena")
        return "Aquí está:\n```html\n" + HTML_ESCENA + "\n```"
