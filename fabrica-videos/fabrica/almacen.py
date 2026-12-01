"""Registro persistente de videos, ideas usadas y estados de aprobación.

Estructura (en la rama `fabrica-datos` del repositorio):

    datos/
      videos.json                 índice generado para el panel (no se edita a mano)
      personajes/<id>.jpg         imágenes de referencia del elenco
      AAAA-MM-DD/<id>/            una carpeta por video
          registro.json           estado, fechas, enlaces y métricas (fuente de verdad)
          guion.json              guion completo con escenas
          idea.json               idea elegida + candidatas + evaluaciones
          descripcion.md          textos para Instagram, TikTok y Facebook
          subtitulos.ass
          miniatura.jpg
"""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

from .config import directorio_datos, guardar_json, leer_json

ESTADOS = {
    "produciendo": "En producción",
    "pendiente_aprobacion": "Pendiente de aprobación",
    "aprobado": "Aprobado",
    "rechazado": "Rechazado",
    "publicado": "Publicado",
    "fallido": "Falló la producción",
}


class Almacen:
    def __init__(self, raiz: Path | None = None):
        self.raiz = (raiz or directorio_datos()) / "datos"
        self.raiz.mkdir(parents=True, exist_ok=True)
        self.indice = self.raiz / "videos.json"

    # ── registros ─────────────────────────────────────────────
    # Cada video guarda su propio registro.json: así dos procesos que escriben a la vez
    # (producción y aprobación) nunca editan el mismo archivo y git no genera conflictos.
    def videos(self) -> list[dict]:
        vids = [leer_json(p) for p in self.raiz.glob("????-??-??/*/registro.json")]
        vids = [v for v in vids if v]
        vids.sort(key=lambda v: (v["fecha"], v.get("hora_publicacion", ""), v["id"]), reverse=True)
        return vids

    def escribir_indice(self) -> int:
        vids = self.videos()
        guardar_json(self.indice, {"actualizado": datetime.now().isoformat(timespec="seconds"),
                                   "videos": vids})
        return len(vids)

    def obtener(self, video_id: str) -> dict | None:
        return next((v for v in self.videos() if v["id"] == video_id), None)

    def guardar_video(self, registro: dict) -> None:
        guardar_json(self.carpeta_video(registro["fecha"], registro["id"]) / "registro.json",
                     registro)

    def cambiar_estado(self, video_id: str, estado: str, nota: str = "", por: str = "") -> dict:
        if estado not in ESTADOS:
            raise ValueError(f"Estado inválido: {estado}")
        v = self.obtener(video_id)
        if not v:
            raise KeyError(f"No existe el video {video_id}")
        v["estado"] = estado
        v.setdefault("historial", []).append({
            "estado": estado, "nota": nota, "por": por,
            "fecha": datetime.now().isoformat(timespec="seconds"),
        })
        if nota:
            v.setdefault("notas", []).append(nota)
        self.guardar_video(v)
        return v

    # ── carpetas ──────────────────────────────────────────────
    def carpeta_video(self, fecha: str, video_id: str) -> Path:
        d = self.raiz / fecha / video_id
        d.mkdir(parents=True, exist_ok=True)
        return d

    def carpeta_personajes(self) -> Path:
        d = self.raiz / "personajes"
        d.mkdir(parents=True, exist_ok=True)
        return d

    # ── memoria para no repetir ───────────────────────────────
    def historial_reciente(self, dias: int) -> list[dict]:
        limite = (datetime.now() - timedelta(days=dias)).strftime("%Y-%m-%d")
        salida = []
        for v in self.videos():
            if v["fecha"] >= limite and v.get("estado") != "fallido":
                salida.append({
                    "titulo": v.get("titulo", ""),
                    "premisa": v.get("premisa", ""),
                    "formato": v.get("formato", ""),
                    "personajes": v.get("personajes", []),
                    "estado": v.get("estado"),
                })
        return salida

    def comentarios_rechazo(self, limite: int = 15) -> list[str]:
        notas = []
        for v in self.videos():
            if v.get("estado") == "rechazado":
                for n in v.get("notas", []):
                    notas.append(f"«{v.get('titulo','')}»: {n}")
        return notas[:limite]

    def existe(self, fecha: str, franja: str) -> dict | None:
        return next((v for v in self.videos()
                     if v["fecha"] == fecha and v.get("franja") == franja
                     and v.get("estado") not in ("fallido",)), None)
