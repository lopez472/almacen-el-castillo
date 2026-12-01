"""Integración con GitHub: guarda los MP4 en Releases y crea/actualiza Issues de aprobación."""
from __future__ import annotations

import logging
import os
from pathlib import Path

import requests

from .config import ErrorFabrica

log = logging.getLogger("fabrica.github")

API = "https://api.github.com"
RAMA_DATOS = os.environ.get("FABRICA_RAMA_DATOS", "fabrica-datos")


class GitHub:
    def __init__(self):
        self.token = os.environ.get("GITHUB_TOKEN", "").strip()
        self.repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
        self.activo = bool(self.token and self.repo)
        self.s = requests.Session()
        if self.activo:
            self.s.headers.update({"Authorization": f"Bearer {self.token}",
                                   "Accept": "application/vnd.github+json",
                                   "X-GitHub-Api-Version": "2022-11-28"})

    def _r(self, metodo: str, ruta: str, **kw):
        url = ruta if ruta.startswith("http") else f"{API}/repos/{self.repo}{ruta}"
        r = self.s.request(metodo, url, timeout=kw.pop("timeout", 60), **kw)
        if r.status_code >= 400 and r.status_code != 404:
            raise ErrorFabrica(f"GitHub {metodo} {ruta} → {r.status_code}: {r.text[:300]}")
        return r

    # ── Releases (almacenamiento de MP4) ─────────────────────
    def release_del_dia(self, fecha: str) -> dict:
        tag = f"videos-{fecha}"
        r = self._r("GET", f"/releases/tags/{tag}")
        if r.status_code == 200:
            return r.json()
        return self._r("POST", "/releases", json={
            "tag_name": tag, "name": f"Videos {fecha}", "prerelease": True,
            "body": f"Videos producidos por la Fábrica IA de Mundo Online el {fecha}. "
                    f"Guiones y descripciones en la rama `{RAMA_DATOS}`, carpeta `datos/{fecha}/`.",
        }).json()

    def subir_archivo(self, fecha: str, ruta: Path, nombre: str, tipo: str) -> str:
        rel = self.release_del_dia(fecha)
        for a in rel.get("assets", []):
            if a["name"] == nombre:
                self._r("DELETE", f"/releases/assets/{a['id']}")
        url = rel["upload_url"].split("{")[0]
        with open(ruta, "rb") as f:
            r = self.s.post(url, params={"name": nombre}, data=f,
                            headers={"Content-Type": tipo}, timeout=600)
        if r.status_code >= 400:
            raise ErrorFabrica(f"No se pudo subir {nombre} a GitHub: {r.status_code} {r.text[:300]}")
        return r.json()["browser_download_url"]

    # ── Issues (aprobación) ──────────────────────────────────
    def _asegurar_etiquetas(self) -> None:
        for nombre, color in (("video-ia", "2563EB"), ("pendiente-aprobacion", "FACC15"),
                              ("aprobado", "16A34A"), ("rechazado", "DC2626"),
                              ("publicado", "7C3AED")):
            r = self._r("GET", f"/labels/{nombre}")
            if r.status_code == 404:
                self._r("POST", "/labels", json={"name": nombre, "color": color})

    def crear_issue(self, titulo: str, cuerpo: str) -> dict:
        self._asegurar_etiquetas()
        return self._r("POST", "/issues", json={
            "title": titulo, "body": cuerpo,
            "labels": ["video-ia", "pendiente-aprobacion"]}).json()

    def actualizar_issue(self, numero: int, estado: str, comentario: str) -> None:
        etiquetas = ["video-ia", {"pendiente_aprobacion": "pendiente-aprobacion",
                                  "aprobado": "aprobado", "rechazado": "rechazado",
                                  "publicado": "publicado"}.get(estado, "video-ia")]
        cerrar = estado in ("rechazado", "publicado")
        self._r("PATCH", f"/issues/{numero}", json={
            "labels": list(dict.fromkeys(etiquetas)),
            "state": "closed" if cerrar else "open"})
        if comentario:
            self._r("POST", f"/issues/{numero}/comments", json={"body": comentario})

    def url_cruda(self, ruta_en_rama: str) -> str:
        return f"https://raw.githubusercontent.com/{self.repo}/{RAMA_DATOS}/{ruta_en_rama}"

    def url_panel(self) -> str:
        dueño, nombre = self.repo.split("/")
        return os.environ.get("FABRICA_URL_PANEL") or f"https://{dueño}.github.io/{nombre}/"
