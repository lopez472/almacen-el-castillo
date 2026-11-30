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
