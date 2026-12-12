"""Cliente de Claude: respuestas JSON estructuradas e investigación web."""
from __future__ import annotations

import base64
import json
import logging
import os
import re
import subprocess
import tempfile
import threading
import time
from pathlib import Path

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

    def texto(self, mensaje: str, sistema: str = "", herramientas: str = "",
              max_turnos: int = 4) -> str:
        with self.cliente.beta.messages.stream(
                model=self.modelo, max_tokens=64000, system=sistema or "Eres un experto.",
                messages=[{"role": "user", "content": mensaje}],
                output_config={"effort": "high"}) as st:
            r = st.get_final_message()
        self._registrar_uso(r)
        self._verificar_fin(r)
        return "\n".join(b.text for b in r.content if b.type == "text").strip()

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


# ─────────────────────────────────────────────────────────────────────────────
#  Claude Code con la suscripción del usuario (sin API key).
#  Usa el binario oficial `claude` en modo no interactivo (-p) y la clave de
#  `claude setup-token` guardada como CLAUDE_CODE_OAUTH_TOKEN.
# ─────────────────────────────────────────────────────────────────────────────
class ClaudeCode:
    def __init__(self, modelo: str = ""):
        import shutil
        if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN", "").strip():
            raise ErrorFabrica("Falta CLAUDE_CODE_OAUTH_TOKEN (genéralo con `claude setup-token`).")
        if os.environ.get("ANTHROPIC_API_KEY"):
            log.warning("ANTHROPIC_API_KEY está definida: Claude Code la usaría en lugar de tu suscripción.")
        self.binario = shutil.which("claude")
        if not self.binario:
            raise ErrorFabrica("No está instalado Claude Code (`claude`). Revisa el paso de instalación.")
        self.modelo = modelo
        self.uso = {"input_tokens": 0, "output_tokens": 0, "costo_estimado_usd": 0.0, "llamadas": 0}
        self._candado = threading.Lock()

    def _correr(self, prompt: str, sistema: str = "", esquema: dict | None = None,
                herramientas: str = "", max_turnos: int = 4, carpeta: str | None = None,
                limite_s: int = 900) -> dict:
        cmd = [self.binario, "-p", prompt, "--output-format", "json",
               "--max-turns", str(max_turnos)]
        if self.modelo:
            cmd += ["--model", self.modelo]
        if sistema:
            cmd += ["--append-system-prompt", sistema]
        if esquema:
            cmd += ["--json-schema", json.dumps(esquema, ensure_ascii=False)]
        if herramientas:
            cmd += ["--allowedTools", herramientas]
        entorno = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
        ultimo = ""
        for intento in range(3):
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=limite_s,
                                   cwd=carpeta or tempfile.gettempdir(), env=entorno)
            except subprocess.TimeoutExpired:
                ultimo = "tiempo agotado"
                continue
            try:
                datos = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else {}
            except (json.JSONDecodeError, IndexError):
                datos = {}
            if r.returncode == 0 and datos and not datos.get("is_error"):
                with self._candado:
                    u = datos.get("usage") or {}
                    self.uso["input_tokens"] += int(u.get("input_tokens") or 0)
                    self.uso["output_tokens"] += int(u.get("output_tokens") or 0)
                    self.uso["costo_estimado_usd"] += float(datos.get("total_cost_usd") or 0)
                    self.uso["llamadas"] += 1
                return datos
            ultimo = (datos.get("result") or r.stderr or r.stdout or "")[-500:]
            log.warning("Claude Code falló (intento %d): %s", intento + 1, ultimo)
            if any(x in ultimo.lower() for x in ("limit", "límite", "quota")):
                time.sleep(60 * (intento + 1))
        raise ErrorFabrica(f"Claude Code no respondió correctamente: {ultimo}")

    def texto(self, mensaje: str, sistema: str = "", herramientas: str = "",
              max_turnos: int = 4) -> str:
        return (self._correr(mensaje, sistema, herramientas=herramientas,
                             max_turnos=max_turnos).get("result") or "").strip()

    def json(self, sistema: str, mensaje: str, esquema: dict, esfuerzo: str = "high",
             max_tokens: int = 16000, imagenes: list[tuple[str, bytes]] | None = None) -> dict:
        carpeta = None
        if imagenes:
            carpeta = tempfile.mkdtemp(prefix="fabrica-img-")
            rutas = []
            for i, (mime, datos) in enumerate(imagenes, 1):
                ext = {"image/png": "png", "image/webp": "webp", "image/gif": "gif"}.get(mime, "jpg")
                ruta = Path(carpeta) / f"portada_{i}.{ext}"
                ruta.write_bytes(datos)
                rutas.append(ruta.name)
            mensaje = (f"Antes de responder, mira con la herramienta Read estas imágenes de esta "
                       f"carpeta (portadas en orden): {', '.join(rutas)}.\n\n{mensaje}")
        d = self._correr(mensaje, sistema, esquema=esquema,
                         herramientas="Read" if imagenes else "",
                         max_turnos=6 + len(imagenes or []), carpeta=carpeta)
        if isinstance(d.get("structured_output"), dict):
            return d["structured_output"]
        texto = d.get("result") or ""
        m = re.search(r"\{.*\}", texto, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except json.JSONDecodeError:
                pass
        raise ErrorFabrica("Claude Code no devolvió el JSON esperado.")

    def investigar(self, sistema: str, mensaje: str, max_busquedas: int = 5) -> str:
        return self.texto(mensaje, sistema, herramientas="WebSearch", max_turnos=max_busquedas + 3)


def crear_claude(cfg: dict):
    """Elige el motor: suscripción de Claude (Claude Code) o API key de Anthropic."""
    if os.environ.get("CLAUDE_CODE_OAUTH_TOKEN", "").strip() and \
            not os.environ.get("ANTHROPIC_API_KEY", "").strip():
        return ClaudeCode(cfg.get("claude_code_modelo", ""))
    if os.environ.get("ANTHROPIC_API_KEY", "").strip():
        return Claude(cfg["modelos"]["claude"])
    raise ErrorFabrica("Falta la clave de Claude: guarda CLAUDE_CODE_OAUTH_TOKEN (tu suscripción, "
                       "con `claude setup-token`) o ANTHROPIC_API_KEY en los secrets de GitHub.")
