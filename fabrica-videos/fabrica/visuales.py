"""Generación de imágenes y animaciones de cada escena con Replicate."""
from __future__ import annotations

import logging
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .config import ErrorFabrica
from .medios import (ajustar_imagen_vertical, clip_desde_imagen, es_4k, imagen_liviana,
                     normalizar_clip)
from .replicate_api import (Replicate, data_uri, duracion_permitida, primer_campo,
                            valor_permitido)

log = logging.getLogger("fabrica.visuales")

NEGATIVO = ("text, letters, watermark, logo, subtitles, deformed hands, extra fingers, "
            "blurry, distorted face, low quality")


class Visuales:
    def __init__(self, cfg: dict, carpeta_personajes: Path, rep: Replicate | None = None):
        self.cfg = cfg
        self.rep = rep or Replicate()
        self.carpeta_personajes = carpeta_personajes
        self.estilo = " ".join(cfg["estilo_visual"].split())
        self.avisos: list[str] = []

    # ── imágenes ─────────────────────────────────────────────
    def _entrada_imagen(self, modelo: str, prompt: str) -> dict:
        props = self.rep.esquema(modelo)
        entrada = {"prompt": prompt}
        if "aspect_ratio" in props:
            ar = valor_permitido(props, "aspect_ratio", ["9:16", "2:3"])
            if ar:
                entrada["aspect_ratio"] = ar
        elif "width" in props and "height" in props:
            entrada.update(width=768, height=1344)
        if "output_format" in props:
            fmt = valor_permitido(props, "output_format", ["jpg", "png", "webp"])
            if fmt:
                entrada["output_format"] = fmt
        if "output_quality" in props:
            entrada["output_quality"] = 95
        if "safety_tolerance" in props:
            entrada["safety_tolerance"] = 2
        if "prompt_upsampling" in props:
            entrada["prompt_upsampling"] = False
        if "negative_prompt" in props:
            entrada["negative_prompt"] = NEGATIVO
        return entrada

    def escalar(self, crudo: Path) -> Path:
        """En 4K agranda la imagen con un escalador IA (más detalle que un reescalado normal)."""
        modelo = (self.cfg["modelos"].get("escalador") or "").strip()
        if not (es_4k() and modelo):
            return crudo
        try:
            props = self.rep.esquema(modelo)
            campo = primer_campo(props, ["image", "img", "input_image"])
            if not campo:
                raise ErrorFabrica(f"{modelo} no acepta imagen de entrada")
            liviana = imagen_liviana(crudo, crudo.with_suffix(".esc.jpg"))
            entrada = {campo: data_uri(liviana)}
            if "scale" in props:
                entrada["scale"] = 4 if (props["scale"].get("maximum", 4) >= 4) else props["scale"]["maximum"]
            if "face_enhance" in props:
                entrada["face_enhance"] = False
            url = self.rep.predecir(modelo, entrada, limite_s=300)
            grande = self.rep.descargar(url, crudo.with_suffix(".x4"))
            liviana.unlink(missing_ok=True)
            return grande
        except ErrorFabrica as e:
            self.avisos.append(f"Escalador IA no disponible; se escaló con Lanczos ({e}).")
            return crudo

    def _finalizar_imagen(self, crudo: Path, destino: Path) -> Path:
        grande = self.escalar(crudo)
        ajustar_imagen_vertical(grande, destino)
        for f in {crudo, grande}:
            f.unlink(missing_ok=True)
        return destino

    def texto_a_imagen(self, prompt: str, destino: Path) -> Path:
        modelo = self.cfg["modelos"]["imagen"]
        url = self.rep.predecir(modelo, self._entrada_imagen(modelo, prompt), limite_s=300)
        return self._finalizar_imagen(self.rep.descargar(url, destino.with_suffix(".orig")), destino)

    def imagen_con_referencia(self, prompt: str, referencia: Path, destino: Path) -> Path:
        modelo = self.cfg["modelos"]["imagen_con_referencia"]
        props = self.rep.esquema(modelo)
        campo = primer_campo(props, ["input_image", "image", "image_prompt", "reference_image"])
        if not campo:
            raise ErrorFabrica(f"El modelo {modelo} no acepta imagen de referencia.")
        liviana = imagen_liviana(referencia, destino.with_suffix(".ref.jpg"))
        entrada = self._entrada_imagen(modelo, prompt)
        entrada[campo] = data_uri(liviana)
        url = self.rep.predecir(modelo, entrada, limite_s=300)
        liviana.unlink(missing_ok=True)
        return self._finalizar_imagen(self.rep.descargar(url, destino.with_suffix(".orig")), destino)

    # ── elenco consistente ───────────────────────────────────
    def referencia_personaje(self, pid: str) -> Path | None:
        p = self.cfg["personajes"].get(pid)
        if not p:
            return None
        ruta = self.carpeta_personajes / f"{pid}.jpg"
        if ruta.exists():
            return ruta
        log.info("Creando imagen de referencia del personaje %s…", p["nombre"])
        prompt = (f"character design reference, full body, front view, friendly pose, plain soft "
                  f"gradient background, {' '.join(p['apariencia'].split())}, {self.estilo}")
        return self.texto_a_imagen(prompt, ruta)

    # ── escenas ──────────────────────────────────────────────
    def imagen_escena(self, escena: dict, destino: Path) -> Path:
        prompt = f"{escena['prompt_imagen']}. {self.estilo}"
        ref = self.referencia_personaje(escena.get("personaje_principal") or "")
        if ref:
            p = self.cfg["personajes"][escena["personaje_principal"]]
            prompt = (f"Keep this exact same character ({p['nombre']}) with identical design, "
                      f"face, colors and outfit. New scene: {prompt}")
            try:
                return self.imagen_con_referencia(prompt, ref, destino)
            except ErrorFabrica as e:
                self.avisos.append(f"Escena {escena['numero']}: sin referencia de personaje ({e}).")
                log.warning("Falló la imagen con referencia; se genera sin ella: %s", e)
        return self.texto_a_imagen(prompt, destino)

    def animar(self, imagen: Path, escena: dict, segundos: float, destino: Path) -> Path:
        modelo = self.cfg["modelos"]["video"]
        props = self.rep.esquema(modelo)
        campo_img = primer_campo(props, ["start_image", "first_frame_image", "image",
                                         "input_image", "first_frame"])
        if not campo_img:
            raise ErrorFabrica(f"El modelo {modelo} no acepta una imagen inicial.")
        liviana = imagen_liviana(imagen, destino.with_suffix(".in.jpg"))
        entrada = {
            "prompt": f"{escena['prompt_movimiento']}. Smooth fluid animation, consistent "
                      f"character, cinematic, stylized 3D cartoon.",
            campo_img: data_uri(liviana),
        }
        if "duration" in props:
            entrada["duration"] = duracion_permitida(props, "duration", segundos)
        if "aspect_ratio" in props:
            ar = valor_permitido(props, "aspect_ratio", ["9:16"])
            if ar:
                entrada["aspect_ratio"] = ar
        if "resolution" in props:
            res = valor_permitido(props, "resolution", ["720p", "768p", "1080p", "480p", "512p"])
            if res:
                entrada["resolution"] = res
        if "mode" in props:
            m = valor_permitido(props, "mode", ["standard", "std", "pro"])
            if m:
                entrada["mode"] = m
        if "negative_prompt" in props:
            entrada["negative_prompt"] = NEGATIVO
        if "prompt_optimizer" in props:
            entrada["prompt_optimizer"] = False
        url = self.rep.predecir(modelo, entrada, limite_s=1200)
        liviana.unlink(missing_ok=True)
        return self.rep.descargar(url, destino)

    def producir_escena(self, escena: dict, segundos: float, carpeta: Path, animar: bool,
                        variante: int) -> dict:
        n = escena["numero"]
        img = self.imagen_escena(escena, carpeta / f"escena_{n:02d}.jpg")
        clip = carpeta / f"clip_{n:02d}.mp4"
        tipo = "imagen_con_movimiento"
        if animar:
            try:
                crudo = self.animar(img, escena, segundos, carpeta / f"ia_{n:02d}.mp4")
                normalizar_clip(crudo, segundos, clip)
                tipo = "animacion_ia"
            except ErrorFabrica as e:
                self.avisos.append(f"Escena {n}: la animación IA falló y se usó movimiento de "
                                   f"cámara sobre la imagen IA ({e}).")
                log.warning("Escena %d sin animación IA: %s", n, e)
        if tipo != "animacion_ia":
            clip_desde_imagen(img, segundos, clip, variante)
        return {"numero": n, "imagen": img, "clip": clip, "tipo": tipo, "segundos": segundos}

    def producir(self, guion: dict, duraciones: list[float], carpeta: Path) -> list[dict]:
        carpeta.mkdir(parents=True, exist_ok=True)
        # Las referencias del elenco se crean primero (una vez) para no duplicarlas en paralelo.
        for pid in {e.get("personaje_principal") for e in guion["escenas"]}:
            if pid:
                try:
                    self.referencia_personaje(pid)
                except ErrorFabrica as e:
                    self.avisos.append(f"No se pudo crear la referencia de {pid}: {e}")
        modo = self.cfg.get("modo_animacion", "video")
        max_anim = int(self.cfg.get("escenas_animadas_max", 99)) if modo == "video" else 0
        trabajos = []
        with ThreadPoolExecutor(max_workers=int(self.cfg.get("paralelo", 4))) as ex:
            for i, (esc, seg) in enumerate(zip(guion["escenas"], duraciones)):
                trabajos.append(ex.submit(self.producir_escena, esc, seg, carpeta,
                                          i < max_anim, i))
            resultados = [t.result() for t in trabajos]
        return resultados


def limpiar(carpeta: Path) -> None:
    shutil.rmtree(carpeta, ignore_errors=True)
