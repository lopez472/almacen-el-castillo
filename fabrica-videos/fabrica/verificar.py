"""Controles automáticos del archivo final antes de darlo por bueno."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from .medios import alto, ancho, sondear


def verificar_video(ruta: Path, dur_min: float, dur_max: float) -> dict:
    errores, info = [], {}
    if not ruta.exists():
        return {"ok": False, "errores": [f"No existe {ruta}"], "info": {}}
    tam = ruta.stat().st_size
    info["tamano_mb"] = round(tam / 1e6, 2)
    if tam < 300_000:
        errores.append(f"El archivo pesa muy poco ({tam} bytes).")
    datos = sondear(ruta)
    v = next((s for s in datos["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in datos["streams"] if s["codec_type"] == "audio"), None)
    dur = float(datos["format"].get("duration", 0))
    info["duracion"] = round(dur, 2)
    if not v:
        errores.append("No tiene pista de video.")
    else:
        info.update(resolucion=f"{v['width']}x{v['height']}", codec_video=v["codec_name"],
                    fps=v.get("r_frame_rate"))
        if (v["width"], v["height"]) != (ancho(), alto()):
            errores.append(f"Resolución {v['width']}x{v['height']} (se esperaba {ancho()}x{alto()}).")
        if v["codec_name"] != "h264":
            errores.append(f"Códec de video {v['codec_name']} (se esperaba h264).")
    if not a:
        errores.append("No tiene pista de audio.")
    else:
        info["codec_audio"] = a["codec_name"]
    # Video y audio deben durar lo mismo (si no, la imagen se congela o se corta).
    for nombre, s in (("video", v), ("audio", a)):
        if s and s.get("duration") and abs(float(s["duration"]) - dur) > 0.5:
            errores.append(f"La pista de {nombre} dura {float(s['duration']):.1f}s y el archivo {dur:.1f}s.")
    if not dur_min <= dur <= dur_max:
        errores.append(f"Duración {dur:.1f}s fuera del rango {dur_min}-{dur_max}s.")

    # ¿Hay sonido real? ¿La imagen no es negra?
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ruta), "-vf",
                        "blackdetect=d=1.0:pix_th=0.08", "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", r.stderr)
    if m:
        info["volumen_medio_db"] = float(m.group(1))
        if float(m.group(1)) < -40:
            errores.append("El audio está prácticamente en silencio.")
    negro = sum(float(x) for x in re.findall(r"black_duration:([\d.]+)", r.stderr))
    info["segundos_negros"] = round(negro, 2)
    if dur and negro > dur * 0.3:
        errores.append(f"{negro:.1f}s de pantalla negra.")
    return {"ok": not errores, "errores": errores, "info": info}
