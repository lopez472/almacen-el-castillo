"""Narración en español latino con tiempos por palabra (para subtítulos dinámicos).

Proveedores:
 - ElevenLabs (premium): se usa si existe ELEVENLABS_API_KEY y la voz tiene voice_id.
 - Microsoft Edge TTS (gratuito, voces neuronales es-CO / es-MX): por defecto.
"""
from __future__ import annotations

import asyncio
import base64
import logging
import os
import re
import wave
from dataclasses import dataclass, field
from pathlib import Path

import requests

from .config import ErrorFabrica
from .medios import ejecutar, duracion

log = logging.getLogger("fabrica.voz")

TASA = 44100
PAUSA_LINEAS = 0.14      # silencio entre líneas de una misma escena
COLA_ESCENA = 0.30       # respiro al final de cada escena
ESCENA_MIN = 1.8


@dataclass
class Palabra:
    texto: str
    inicio: float
    fin: float


@dataclass
class AudioLinea:
    ruta: Path
    duracion: float
    palabras: list[Palabra]
    hablante: str
    proveedor: str


@dataclass
class AudioEscena:
    numero: int
    duracion: float
    palabras: list[Palabra] = field(default_factory=list)   # tiempos relativos al video
    lineas: list[dict] = field(default_factory=list)


# ── proveedores ──────────────────────────────────────────────
async def _edge(texto: str, voz: str, rate: str, pitch: str, destino: Path) -> list[Palabra]:
    import edge_tts

    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None
    com = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch, boundary="WordBoundary",
                               proxy=proxy)
    palabras: list[Palabra] = []
    with open(destino, "wb") as f:
        async for trozo in com.stream():
            if trozo["type"] == "audio":
                f.write(trozo["data"])
            elif trozo["type"] == "WordBoundary":
                ini = trozo["offset"] / 10_000_000
                palabras.append(Palabra(trozo["text"], ini, ini + trozo["duration"] / 10_000_000))
    return palabras


def _elevenlabs(texto: str, voice_id: str, modelo: str, destino: Path) -> list[Palabra]:
    r = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps",
        params={"output_format": "mp3_44100_128"},
        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"],
                 "Content-Type": "application/json"},
        json={"text": texto, "model_id": modelo,
              "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35,
                                 "use_speaker_boost": True}},
        timeout=120)
    if r.status_code >= 400:
        raise ErrorFabrica(f"ElevenLabs respondió {r.status_code}: {r.text[:300]}")
    datos = r.json()
    destino.write_bytes(base64.b64decode(datos["audio_base64"]))
    al = datos.get("alignment") or datos.get("normalized_alignment") or {}
    chars = al.get("characters", [])
    ini = al.get("character_start_times_seconds", [])
    fin = al.get("character_end_times_seconds", [])
    palabras, actual, t0, t1 = [], "", None, 0.0
    for c, a, b in zip(chars, ini, fin):
        if c.isspace():
            if actual:
                palabras.append(Palabra(actual, t0, t1))
            actual, t0 = "", None
        else:
            if t0 is None:
                t0 = a
            actual += c
            t1 = b
    if actual:
        palabras.append(Palabra(actual, t0, t1))
    return palabras


def _palabras_uniformes(texto: str, dur: float) -> list[Palabra]:
    """Último recurso si el proveedor no entregó tiempos: reparte por longitud de palabra."""
    ps = texto.split()
    total = sum(len(p) + 2 for p in ps) or 1
    t, salida = 0.05, []
    for p in ps:
        d = (dur - 0.1) * (len(p) + 2) / total
        salida.append(Palabra(p, t, t + d))
        t += d
    return salida


# ── utilidades WAV ───────────────────────────────────────────
def _a_wav(origen: Path, destino: Path, tempo: float = 1.0) -> Path:
    filtros = ["silenceremove=start_periods=1:start_threshold=-45dB",
               "areverse", "silenceremove=start_periods=1:start_threshold=-45dB", "areverse"]
    if abs(tempo - 1.0) > 0.01:
        filtros.append(f"atempo={tempo:.3f}")
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-i", str(origen), "-af", ",".join(filtros),
              "-ar", str(TASA), "-ac", "1", "-c:a", "pcm_s16le", str(destino)],
             "convertir la voz a WAV")
    return destino


def _silencio(segundos: float) -> bytes:
    return b"\x00\x00" * int(round(segundos * TASA))


class Narrador:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.eleven = bool(os.environ.get("ELEVENLABS_API_KEY", "").strip())

    def proveedor_de(self, voz: str) -> str:
        v = self.cfg["voces"].get(voz) or self.cfg["voces"]["narrador"]
        return "elevenlabs" if self.eleven and v.get("elevenlabs_voice_id") else "edge"

    def _sintetizar(self, texto: str, voz: str, destino_mp3: Path) -> tuple[list[Palabra], str]:
        v = self.cfg["voces"].get(voz) or self.cfg["voces"]["narrador"]
        if self.proveedor_de(voz) == "elevenlabs":
            return _elevenlabs(texto, v["elevenlabs_voice_id"], self.cfg["elevenlabs_modelo"],
                               destino_mp3), "elevenlabs"
        base = int(re.sub(r"[^\d-]", "", self.cfg.get("edge_rate_base", "+0%")) or 0)
        extra = int(re.sub(r"[^\d-]", "", v.get("edge_rate", "+0%")) or 0)
        rate = f"{base + extra:+d}%"
        pitch = v.get("edge_pitch", "+0Hz")
        ultimo = None
        for intento in range(3):
            try:
                pals = asyncio.run(_edge(texto, v["edge"], rate, pitch, destino_mp3))
                return pals, "edge"
            except Exception as e:  # errores de red del servicio de voz
                ultimo = e
                log.warning("Edge TTS falló (intento %d): %s", intento + 1, e)
        raise ErrorFabrica(f"No se pudo generar la voz con Edge TTS: {ultimo}")

    def linea(self, texto: str, voz: str, hablante: str, carpeta: Path, idx: str,
              tempo: float = 1.0) -> AudioLinea:
        mp3 = carpeta / f"voz_{idx}.mp3"
        palabras, prov = self._sintetizar(texto, voz, mp3)
        if mp3.stat().st_size < 500:
            raise ErrorFabrica(f"La voz de la línea {idx} salió vacía.")
        wav = _a_wav(mp3, carpeta / f"voz_{idx}.wav", tempo)
        dur = duracion(wav)
        # El WAV se recortó en silencios iniciales: se alinean los tiempos a la primera palabra.
        if palabras:
            desplaz = palabras[0].inicio
            escala = 1.0 / tempo
            palabras = [Palabra(p.texto, max(0.0, (p.inicio - desplaz) * escala),
                                min(dur, (p.fin - desplaz) * escala)) for p in palabras]
        else:
            palabras = _palabras_uniformes(texto, dur)
        return AudioLinea(wav, dur, palabras, hablante, prov)

    def narrar(self, guion: dict, carpeta: Path, tempo: float = 1.0) -> tuple[Path, list[AudioEscena]]:
        """Genera la pista de voz completa y los tiempos por escena y palabra."""
        carpeta.mkdir(parents=True, exist_ok=True)
        escenas: list[AudioEscena] = []
        pista = bytearray()
        t = 0.0
        for e in guion["escenas"]:
            ae = AudioEscena(numero=e["numero"], duracion=0.0)
            inicio_escena = t
            for j, l in enumerate(e["lineas"]):
                if j:
                    pista += _silencio(PAUSA_LINEAS)
                    t += PAUSA_LINEAS
                al = self.linea(l["texto"], l["voz"], l["hablante"], carpeta,
                                f"{e['numero']:02d}_{j}", tempo)
                with wave.open(str(al.ruta)) as w:
                    pista += w.readframes(w.getnframes())
                ae.palabras += [Palabra(p.texto, t + p.inicio, t + p.fin) for p in al.palabras]
                ae.lineas.append({"hablante": l["hablante"], "texto": l["texto"],
                                  "inicio": round(t, 3), "duracion": round(al.duracion, 3),
                                  "proveedor": al.proveedor})
                t += al.duracion
            cola = COLA_ESCENA
            if t - inicio_escena + cola < ESCENA_MIN:
                cola = ESCENA_MIN - (t - inicio_escena)
            pista += _silencio(cola)
            t += cola
            ae.duracion = round(t - inicio_escena, 3)
            # Se corrige el redondeo acumulado para que audio y video coincidan al cuadro.
            t = len(pista) / 2 / TASA
            escenas.append(ae)
        salida = carpeta / "narracion.wav"
        with wave.open(str(salida), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(TASA)
            w.writeframes(bytes(pista))
        return salida, escenas
