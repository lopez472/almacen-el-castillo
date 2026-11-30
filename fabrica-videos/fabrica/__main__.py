"""Línea de comandos de la fábrica.

  python -m fabrica producir --franja auto|manana|tarde [--fecha AAAA-MM-DD] [--forzar]
  python -m fabrica revisar --id 2026-12-01-0700 --accion aprobar|rechazar|publicado [--nota ".."]
  python -m fabrica comentario            # procesa /aprobar, /rechazar… de un issue (Actions)
  python -m fabrica panel --salida _site  # construye el panel web estático
  python -m fabrica estado                # lista los videos y su estado
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import shutil
import sys
from pathlib import Path

from .almacen import ESTADOS, Almacen
from .config import RAIZ, ErrorFabrica, cargar_config, configurar_logs, resolver_franja
from .github_api import GitHub

log = logging.getLogger("fabrica")

ACCIONES = {"aprobar": "aprobado", "rechazar": "rechazado", "publicado": "publicado",
            "pendiente": "pendiente_aprobacion"}


def revisar(video_id: str, accion: str, nota: str = "", por: str = "") -> dict:
    estado = ACCIONES.get(accion)
    if not estado:
        raise ErrorFabrica(f"Acción desconocida: {accion}")
    alm = Almacen()
    v = alm.cambiar_estado(video_id, estado, nota, por)
    gh = GitHub()
    if gh.activo and v.get("issue"):
        texto = {"aprobado": "✅ Video **aprobado**. Listo para publicar a las "
                             f"{v['hora_publicacion']} del {v['fecha']}.",
                 "rechazado": "🗑️ Video **rechazado**." + (f" Motivo: {nota}" if nota else ""),
                 "publicado": "🚀 Marcado como **publicado**.",
                 "pendiente_aprobacion": "↩️ Vuelve a pendiente de aprobación."}[estado]
        if por:
            texto += f" (por @{por})" if not por.startswith("panel") else f" ({por})"
        gh.actualizar_issue(v["issue"], estado, texto)
    log.info("Video %s → %s", video_id, ESTADOS[estado])
    return v


def procesar_comentario() -> None:
    """Lee el evento issue_comment de GitHub Actions y aplica la orden."""
    evento = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    cuerpo = (evento.get("comment", {}).get("body") or "").strip()
    autor = evento.get("comment", {}).get("user", {}).get("login", "")
    asociacion = evento.get("comment", {}).get("author_association", "")
    numero = evento.get("issue", {}).get("number")
    if asociacion not in ("OWNER", "MEMBER", "COLLABORATOR"):
        log.info("Comentario de %s ignorado (no es dueño ni colaborador).", autor)
        return
    m = re.match(r"^/(aprobar|rechazar|publicado|pendiente)\b\s*(.*)", cuerpo, re.S | re.I)
    if not m:
        log.info("El comentario no contiene una orden.")
        return
    alm = Almacen()
    v = next((x for x in alm.videos() if x.get("issue") == numero), None)
    if not v:
        log.warning("No hay video asociado al issue #%s", numero)
        return
    revisar(v["id"], m.group(1).lower(), m.group(2).strip()[:500], autor)


def construir_panel(salida: Path) -> None:
    alm = Almacen()
    alm.escribir_indice()
    salida.mkdir(parents=True, exist_ok=True)
    shutil.copytree(RAIZ / "panel", salida, dirs_exist_ok=True)
    destino_datos = salida / "datos"
    shutil.copytree(alm.raiz, destino_datos, dirs_exist_ok=True)
    gh = GitHub()
    (salida / "config.json").write_text(json.dumps({
        "repo": gh.repo, "flujo_revision": "fabrica-revisar.yml",
        "estados": ESTADOS}, ensure_ascii=False), encoding="utf-8")
    log.info("Panel construido en %s con %d videos.", salida, len(alm.videos()))


def correr_radar(forzar: bool = False) -> None:
    from .notificar import notificar
    from .radar import ejecutar_radar, radar_vigente, reporte_markdown
    cfg = cargar_config()
    raiz = Almacen().raiz
    if not forzar and radar_vigente(raiz, float(cfg["radar"].get("refrescar_horas", 8))):
        log.info("Ya hay un radar reciente; se reutiliza (usa --forzar para repetirlo).")
        return
    r = ejecutar_radar(cfg, raiz)
    top = "\n".join(f"{i + 1}. {v['plataforma']} · {v['vistas'] / 1e6:.1f} M vistas · {v['url']}"
                     for i, v in enumerate(r["virales"][:5]))
    patrones = "\n".join(f"• {x}" for x in (r.get("analisis") or {}).get("patrones_ganadores", [])[:4])
    texto = (f"📡 Radar viral: {len(r['virales'])} videos con IA de más de "
             f"{int(cfg['radar']['umbral_vistas']) / 1e6:.0f} M vistas "
             f"(TikTok {r['virales_por_red']['tiktok']}, Instagram {r['virales_por_red']['instagram']}; "
             f"revisados {r['revisados']}).\n\n{top or 'Ninguno cumplió los filtros hoy.'}"
             + (f"\n\nPatrones:\n{patrones}" if patrones else ""))
    notificar(texto, markdown=reporte_markdown(r))
    print(json.dumps({"virales": len(r["virales"]), "por_red": r["virales_por_red"],
                      "revisados": r["revisados"], "errores": r["errores"]}, ensure_ascii=False))


def main(argv=None) -> int:
    configurar_logs()
    p = argparse.ArgumentParser(prog="fabrica", description="Fábrica de videos IA · Mundo Online")
    sub = p.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("producir")
    pr.add_argument("--franja", default="auto")
    pr.add_argument("--fecha")
    pr.add_argument("--forzar", action="store_true")
    rv = sub.add_parser("revisar")
    rv.add_argument("--id", required=True)
    rv.add_argument("--accion", required=True, choices=list(ACCIONES))
    rv.add_argument("--nota", default="")
    rv.add_argument("--por", default="")
    sub.add_parser("comentario")
    pa = sub.add_parser("panel")
    pa.add_argument("--salida", default="_site")
    sub.add_parser("estado")
    ra = sub.add_parser("radar")
    ra.add_argument("--forzar", action="store_true", help="ignorar el radar reciente")
    a = p.parse_args(argv)

    try:
        if a.cmd == "producir":
            from .produccion import producir
            cfg = cargar_config()
            r = producir(cfg, resolver_franja(cfg, a.franja), a.fecha, a.forzar)
            if os.environ.get("GITHUB_OUTPUT"):
                with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
                    f.write(f"id={r['id']}\nnuevo={'true' if r.get('_nuevo') else 'false'}\n")
            print(json.dumps({"id": r["id"], "estado": r["estado"], "titulo": r.get("titulo"),
                              "video": r.get("video_url") or r.get("video_local")},
                             ensure_ascii=False))
        elif a.cmd == "revisar":
            revisar(a.id, a.accion, a.nota, a.por)
        elif a.cmd == "comentario":
            procesar_comentario()
        elif a.cmd == "panel":
            construir_panel(Path(a.salida))
        elif a.cmd == "radar":
            correr_radar(a.forzar)
        elif a.cmd == "estado":
            for v in Almacen().videos():
                print(f"{v['id']:<24} {ESTADOS.get(v['estado'], v['estado']):<26} {v.get('titulo', '')}")
    except ErrorFabrica as e:
        log.error("%s", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
