"""Produce un video hecho a mano (guion + escenas vectoriales escritas en un módulo) con el
mismo motor de la fábrica: voces, animación cuadro a cuadro, subtítulos, música y montaje.

Uso:  python -m manuales.hacer tesauro        (desde la carpeta fabrica-videos)
      python -m manuales.hacer mundo_online
"""
from __future__ import annotations

import importlib
import json
import os
import sys
from pathlib import Path

from fabrica import montaje
from fabrica.animador import preparar_html, renderizar_html
from fabrica.config import RAIZ, cargar_config, configurar_logs
from fabrica.medios import fijar_resolucion
from fabrica.montaje import DURACION_TARJETA, crear_miniatura, crear_vista_previa, montar, pixelar
from fabrica.subtitulos import generar_ass
from fabrica.verificar import verificar_video
from fabrica.voz import Narrador


def main(nombre: str) -> None:
    configurar_logs()
    mod = importlib.import_module(f"manuales.{nombre}")
    cfg = cargar_config()
    cfg["marca"].update(mod.MARCA)
    cfg["voces"].update(getattr(mod, "VOCES", {}))
    cfg["personajes"] = {k: {"nombre": v} for k, v in mod.NOMBRES.items()}
    cfg["marca_de_agua"] = getattr(mod, "LOGO", False)
    pixel = os.environ.get("ESTILO") == "pixel"
    if pixel:
        cfg["estilo_subtitulos"] = "pixel"
        nombre_salida = nombre + "_pixel"
    else:
        nombre_salida = nombre
    # En pixel art las escenas se arman en 1080p y al final se pixelan y amplían a 4K.
    fijar_resolucion("1080p" if pixel else os.environ.get("RESOLUCION", "4k"))
    if not getattr(mod, "LOGO", False):
        montaje.LOGO_CLARO = montaje.LOGO_AGUA = Path("/no-existe.png")
    musica = os.environ.get("FABRICA_MUSICA_DIR")
    if musica:
        montaje.CARPETA_MUSICA = Path(musica)

    salida = Path(os.environ.get("FABRICA_SALIDA", RAIZ / "salida")) / "manuales" / nombre_salida
    salida.mkdir(parents=True, exist_ok=True)
    guion = mod.GUION
    (salida / "guion.json").write_text(json.dumps(guion, ensure_ascii=False, indent=2), encoding="utf-8")

    narracion, escenas_audio = Narrador(cfg).narrar(guion, salida / "voz")
    duraciones = [e.duracion for e in escenas_audio]
    print("Duración de la voz:", round(sum(duraciones), 2), "s ·", [round(d, 2) for d in duraciones])

    clips, inicio = [], 0.0
    for i, (fabrica_escena, d, ae) in enumerate(zip(mod.ESCENAS, duraciones, escenas_audio), 1):
        hablas = [{"p": l["hablante"], "i": round(l["inicio"] - inicio, 3),
                   "f": round(l["inicio"] - inicio + l["duracion"], 3)} for l in ae.lineas]
        html = preparar_html(fabrica_escena(d), mod.PERSONAJES, hablas)
        clip = salida / f"clip_{i:02d}.mp4"
        renderizar_html(html, d + 0.4, clip, 30)
        print(f"Escena {i} lista ({d:.2f} s)")
        clips.append(clip)
        inicio += d

    inicios = [sum(duraciones[:i]) for i in range(len(duraciones))]
    total = sum(duraciones) + DURACION_TARJETA
    ass = salida / "subtitulos.ass"
    ass.write_text(generar_ass(escenas_audio, guion, cfg, total, inicios), encoding="utf-8")
    final = salida / f"{nombre_salida}.mp4"
    base = salida / "base_1080p.mp4" if pixel else final
    info = montar(clips, duraciones, narracion, ass, cfg, base, salida / "montaje", semilla=nombre,
                  frase_cierre=mod.MARCA["llamada_accion"])
    if pixel:
        fijar_resolucion(os.environ.get("RESOLUCION", "4k"))
        pixelar(base, final)
    chequeo = verificar_video(final, 15, 50)
    crear_miniatura(final, inicios[1] + 1 if len(inicios) > 1 else 1, salida / "miniatura.jpg")
    crear_vista_previa(final, salida / f"{nombre_salida}-1080p.mp4")
    (salida / "descripcion.md").write_text(mod.PUBLICACION, encoding="utf-8")
    print(json.dumps({"video": str(final), "montaje": info, "verificacion": chequeo}, ensure_ascii=False, indent=1))
    if not chequeo["ok"]:
        sys.exit("El video no pasó la verificación.")


if __name__ == "__main__":
    main(sys.argv[1])
