"""Cliente de Claude: respuestas JSON estructuradas e investigación web."""
from __future__ import annotations

import base64
import json
import logging

import anthropic

from .config import ErrorFabrica, requerir_env

log = logging.getLogger("fabrica.llm")

_FALLBACK_BETA = "server-side-fallback-2026-07-01"


class Claude:
    def __init__(self, modelo: str):
        requerir_env("ANTHROPIC_API_KEY", "escribir ideas y guiones con Claude")
        self.cliente = anthropic.Anthropic(max_retries=4, timeout=600)
        self.modelo = modelo
        self.usa_fallback = True
        self.uso = {"input_tokens": 0, "output_tokens": 0}

    def _crear(self, **kwargs):
        """Llama a la API con respaldo automático si el modelo rechaza la petición."""
        if self.usa_fallback:
            try:
                return self.cliente.beta.messages.create(
                    betas=[_FALLBACK_BETA], fallbacks="default", **kwargs)
            except anthropic.BadRequestError as e:
                if "fallback" not in str(e).lower():
                    raise
                log.warning("La cuenta no acepta 'fallbacks'; se continúa sin respaldo.")
                self.usa_fallback = False
        return self.cliente.beta.messages.create(**kwargs)

    def _registrar_uso(self, r) -> None:
        self.uso["input_tokens"] += getattr(r.usage, "input_tokens", 0) or 0
        self.uso["output_tokens"] += getattr(r.usage, "output_tokens", 0) or 0

    @staticmethod
    def _verificar_fin(r) -> None:
        if r.stop_reason == "refusal":
            det = getattr(r, "stop_details", None)
            raise ErrorFabrica(f"Claude rechazó la petición: {getattr(det, 'explanation', '')}")
        if r.stop_reason == "max_tokens":
            raise ErrorFabrica("La respuesta de Claude quedó cortada (max_tokens).")

    def json(self, sistema: str, mensaje: str, esquema: dict, esfuerzo: str = "high",
             max_tokens: int = 16000, imagenes: list[tuple[str, bytes]] | None = None) -> dict:
        """Respuesta JSON validada contra `esquema`. `imagenes` = [(mime, bytes), ...]."""
        contenido: str | list = mensaje
        if imagenes:
            contenido = [{"type": "image", "source": {
                "type": "base64", "media_type": mime,
                "data": base64.b64encode(datos).decode()}} for mime, datos in imagenes]
            contenido.append({"type": "text", "text": mensaje})
        r = self._crear(
            model=self.modelo,
            max_tokens=max_tokens,
            system=sistema,
            messages=[{"role": "user", "content": contenido}],
            output_config={"effort": esfuerzo,
                           "format": {"type": "json_schema", "schema": esquema}},
        )
        self._registrar_uso(r)
        self._verificar_fin(r)
        texto = next((b.text for b in r.content if b.type == "text"), None)
        if not texto:
            raise ErrorFabrica("Claude no devolvió texto JSON.")
        return json.loads(texto)

    def investigar(self, sistema: str, mensaje: str, max_busquedas: int = 5) -> str:
        """Usa la herramienta de búsqueda web de Claude y devuelve un resumen en texto."""
        mensajes = [{"role": "user", "content": mensaje}]
        herramientas = [{"type": "web_search_20260209", "name": "web_search",
                         "max_uses": max_busquedas,
                         "user_location": {"type": "approximate", "country": "CO",
                                           "timezone": "America/Bogota"}}]
        for _ in range(4):
            r = self._crear(model=self.modelo, max_tokens=16000, system=sistema,
                            messages=mensajes, tools=herramientas,
                            output_config={"effort": "medium"})
            self._registrar_uso(r)
            if r.stop_reason == "pause_turn":
                mensajes.append({"role": "assistant", "content": r.content})
                continue
            self._verificar_fin(r)
            return "\n".join(b.text for b in r.content if b.type == "text").strip()
        raise ErrorFabrica("La investigación web no terminó tras varios intentos.")
