"""Utilidades de ffmpeg/ffprobe y procesamiento de imágenes."""
from __future__ import annotations

import json
import logging
import subprocess
from pathlib import Path

from PIL import Image, ImageOps

from .config import ErrorFabrica

log = logging.getLogger("fabrica.medios")

ANCHO, ALTO, FPS = 1080, 1920, 30


def ejecutar(cmd: list[str], descripcion: str) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise ErrorFabrica(f"ffmpeg falló al {descripcion}:\n{r.stderr[-1500:]}")


def sondear(ruta: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
                        "-show_streams", str(ruta)], capture_output=True, text=True)
    if r.returncode != 0:
        raise ErrorFabrica(f"ffprobe no pudo leer {ruta.name}: {r.stderr[-300:]}")
    return json.loads(r.stdout)


def duracion(ruta: Path) -> float:
    return float(sondear(ruta)["format"]["duration"])


def ajustar_imagen_vertical(origen: Path, destino: Path, ancho=ANCHO, alto=ALTO,
                            calidad=92) -> Path:
    """Recorta/escala cualquier imagen a vertical exacto sin deformarla."""
    with Image.open(origen) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im = ImageOps.fit(im, (ancho, alto), Image.LANCZOS, centering=(0.5, 0.45))
        im.save(destino, "JPEG", quality=calidad)
    return destino


def imagen_liviana(origen: Path, destino: Path, max_bytes=240_000) -> Path:
    """Copia reducida para enviar como data URI a la API (< 256 KB)."""
    with Image.open(origen) as im:
        im = im.convert("RGB")
        im.thumbnail((720, 1280), Image.LANCZOS)
        for q in (85, 78, 70, 62, 55, 48):
            im.save(destino, "JPEG", quality=q, optimize=True)
            if destino.stat().st_size <= max_bytes:
                return destino
        im.thumbnail((540, 960), Image.LANCZOS)
        im.save(destino, "JPEG", quality=60, optimize=True)
    return destino


# Movimientos de cámara para escenas con imagen fija (variedad visual).
_MOVIMIENTOS = [
    # zoom in centrado
    ("min(1.0+0.0016*on,1.28)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    # zoom out
    ("max(1.28-0.0016*on,1.0)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    # paneo hacia la derecha con zoom fijo
    ("1.18", "(iw-iw/zoom)*on/{n}", "ih/2-(ih/zoom/2)"),
    # paneo hacia arriba con zoom suave
    ("min(1.12+0.0008*on,1.3)", "iw/2-(iw/zoom/2)", "(ih-ih/zoom)*(1-on/{n})"),
    # zoom in hacia el tercio superior (caras)
    ("min(1.0+0.0018*on,1.3)", "iw/2-(iw/zoom/2)", "ih/3-(ih/zoom/3)"),
]


def clip_desde_imagen(imagen: Path, segundos: float, destino: Path, variante: int = 0) -> Path:
    """Anima una imagen fija con movimiento de cámara suave (Ken Burns) usando ffmpeg."""
    n = max(int(round(segundos * FPS)), 1)
    z, x, y = _MOVIMIENTOS[variante % len(_MOVIMIENTOS)]
    x, y = x.format(n=n), y.format(n=n)
    # Se escala al doble antes de zoompan para evitar saltos de píxel.
    vf = (f"scale={ANCHO*2}:{ALTO*2}:force_original_aspect_ratio=increase,"
          f"crop={ANCHO*2}:{ALTO*2},"
          f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={ANCHO}x{ALTO}:fps={FPS},"
          f"format=yuv420p")
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(imagen),
              "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast",
              "-crf", "18", "-an", str(destino)], "animar una imagen fija")
    return destino


def normalizar_clip(origen: Path, segundos: float, destino: Path) -> Path:
    """Lleva un clip de IA a 1080x1920, 30 fps y la duración exacta de la escena."""
    actual = duracion(origen)
    filtros = [f"scale={ANCHO}:{ALTO}:force_original_aspect_ratio=increase",
               f"crop={ANCHO}:{ALTO}", f"fps={FPS}"]
    if actual < segundos:
        factor = min(segundos / actual, 1.3)   # cámara lenta leve, imperceptible
        filtros.append(f"setpts={factor:.4f}*PTS")
        restante = segundos - actual * factor
        if restante > 0.02:
            filtros.append(f"tpad=stop_mode=clone:stop_duration={restante + 0.1:.3f}")
    filtros.append("format=yuv420p")
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-i", str(origen), "-vf", ",".join(filtros),
              "-t", f"{segundos:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
              "-an", str(destino)], "normalizar un clip de video")
    return destino
