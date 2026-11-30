"""Notificaciones al terminar cada producción: Telegram (con el video), webhook opcional
(Discord/Slack) y resumen en la ejecución de GitHub Actions."""
from __future__ import annotations

import logging
import os
from pathlib import Path

import requests

from .medios import alto, ancho

log = logging.getLogger("fabrica.notificar")


def telegram(texto: str, video: Path | None = None) -> bool:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not (token and chat):
        return False
    base = f"https://api.telegram.org/bot{token}"
    try:
        # Telegram permite enviar videos de hasta 50 MB con la API de bots.
        if video and video.exists() and video.stat().st_size < 49_000_000:
            with open(video, "rb") as f:
                r = requests.post(f"{base}/sendVideo", data={
                    "chat_id": chat, "caption": texto[:1024], "supports_streaming": "true",
                    "width": ancho(), "height": alto()}, files={"video": f}, timeout=300)
        else:
            r = requests.post(f"{base}/sendMessage", data={
                "chat_id": chat, "text": texto[:4000], "disable_web_page_preview": "false"},
                timeout=60)
        if r.status_code >= 400:
            log.warning("Telegram respondió %s: %s", r.status_code, r.text[:200])
            return False
        return True
    except requests.RequestException as e:
        log.warning("No se pudo notificar por Telegram: %s", e)
        return False


def webhook(texto: str) -> bool:
    url = os.environ.get("NOTIFICACION_WEBHOOK_URL", "").strip()
    if not url:
        return False
    try:
        r = requests.post(url, json={"text": texto, "content": texto[:1900]}, timeout=30)
        return r.status_code < 400
    except requests.RequestException as e:
        log.warning("No se pudo notificar por webhook: %s", e)
        return False


def resumen_actions(markdown: str) -> None:
    ruta = os.environ.get("GITHUB_STEP_SUMMARY")
    if ruta:
        with open(ruta, "a", encoding="utf-8") as f:
            f.write(markdown + "\n")


def notificar(texto: str, video: Path | None = None, markdown: str | None = None) -> dict:
    enviados = {"telegram": telegram(texto, video), "webhook": webhook(texto)}
    resumen_actions(markdown or texto)
    log.info("Notificaciones: %s", enviados)
    return enviados
