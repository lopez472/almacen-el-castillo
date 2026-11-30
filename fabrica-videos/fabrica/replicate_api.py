"""Cliente mínimo de la API HTTP de Replicate (https://replicate.com/docs/reference/http).

En lugar de suponer los nombres de los parámetros de cada modelo, el cliente lee el
esquema OpenAPI publicado del modelo (`latest_version.openapi_schema`) y arma la
entrada con los campos que el modelo realmente acepta. Si un modelo no tiene un campo
imprescindible (p. ej. la imagen inicial), se detiene con un error claro.
"""
from __future__ import annotations

import base64
import logging
import time
from pathlib import Path

import requests

from .config import ErrorFabrica, requerir_env

log = logging.getLogger("fabrica.replicate")

BASE = "https://api.replicate.com/v1"


class Replicate:
    def __init__(self):
        self.token = requerir_env("REPLICATE_API_TOKEN", "generar imágenes y animaciones")
        self.sesion = requests.Session()
        self.sesion.headers.update({"Authorization": f"Bearer {self.token}",
                                    "Content-Type": "application/json"})
        self._esquemas: dict[str, dict] = {}
        self.predicciones: list[dict] = []   # registro para costos/diagnóstico

    # ── esquema ───────────────────────────────────────────────
    def esquema(self, modelo: str) -> dict:
        """Devuelve {campo: definición} con enums resueltos."""
        if modelo in self._esquemas:
            return self._esquemas[modelo]
        r = self.sesion.get(f"{BASE}/models/{modelo}", timeout=60)
        if r.status_code == 404:
            raise ErrorFabrica(f"El modelo de Replicate «{modelo}» no existe o no es público.")
        r.raise_for_status()
        version = r.json().get("latest_version") or {}
        comps = (version.get("openapi_schema") or {}).get("components", {}).get("schemas", {})
        props = (comps.get("Input") or {}).get("properties") or {}
        if not props:
            raise ErrorFabrica(f"No pude leer los parámetros del modelo «{modelo}».")
        resueltas = {}
        for nombre, d in props.items():
            d = dict(d)
            for ref in d.pop("allOf", []) or []:
                destino = ref.get("$ref", "").split("/")[-1]
                d.update({k: v for k, v in comps.get(destino, {}).items() if k != "title"})
            resueltas[nombre] = d
        self._esquemas[modelo] = resueltas
        return resueltas

    # ── predicción ────────────────────────────────────────────
    def predecir(self, modelo: str, entrada: dict, limite_s: int = 900):
        cuerpo = {"input": entrada}
        for intento in range(4):
            r = self.sesion.post(f"{BASE}/models/{modelo}/predictions", json=cuerpo,
                                 headers={"Prefer": "wait=60"}, timeout=120)
            if r.status_code == 429:
                espera = int(r.headers.get("retry-after", 10))
                log.info("Replicate pide esperar %ss (límite de solicitudes).", espera)
                time.sleep(espera)
                continue
            if r.status_code >= 500 and intento < 3:
                time.sleep(5 * (intento + 1))
                continue
            if r.status_code >= 400:
                raise ErrorFabrica(f"Replicate rechazó la solicitud a {modelo}: "
                                   f"{r.status_code} {r.text[:400]}")
            break
        else:
            raise ErrorFabrica(f"Replicate no respondió para {modelo}.")
        pred = r.json()
        inicio = time.time()
        while pred.get("status") not in ("succeeded", "failed", "canceled"):
            if time.time() - inicio > limite_s:
                raise ErrorFabrica(f"La predicción {pred.get('id')} de {modelo} tardó demasiado.")
            time.sleep(4)
            g = self.sesion.get(pred["urls"]["get"], timeout=60)
            if g.status_code >= 500:
                continue
            g.raise_for_status()
            pred = g.json()
        self.predicciones.append({"modelo": modelo, "id": pred.get("id"),
                                  "estado": pred.get("status"),
                                  "segundos": (pred.get("metrics") or {}).get("predict_time")})
        if pred["status"] != "succeeded":
            raise ErrorFabrica(f"La generación en {modelo} terminó en «{pred['status']}»: "
                               f"{pred.get('error')}")
        salida = pred.get("output")
        if isinstance(salida, list):
            salida = salida[0] if salida else None
        if isinstance(salida, dict):
            salida = salida.get("url") or next(iter(salida.values()), None)
        if not isinstance(salida, str) or not salida.startswith("http"):
            raise ErrorFabrica(f"{modelo} no devolvió un archivo descargable: {salida!r}")
        return salida

    def descargar(self, url: str, destino: Path) -> Path:
        destino.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(url, stream=True, timeout=300) as r:
            r.raise_for_status()
            with open(destino, "wb") as f:
                for trozo in r.iter_content(1 << 16):
                    f.write(trozo)
        if destino.stat().st_size < 1000:
            raise ErrorFabrica(f"El archivo descargado {destino.name} está vacío o dañado.")
        return destino


# ── utilidades para armar entradas según el esquema ──────────
def primer_campo(props: dict, candidatos: list[str]) -> str | None:
    return next((c for c in candidatos if c in props), None)


def valor_permitido(props: dict, campo: str, preferidos: list):
    """Devuelve el primer valor preferido que el campo acepte (o None)."""
    d = props.get(campo) or {}
    permitidos = d.get("enum")
    if not permitidos:
        return preferidos[0]
    return next((p for p in preferidos if p in permitidos), None)


def duracion_permitida(props: dict, campo: str, necesaria: float):
    d = props.get(campo) or {}
    tipo_entero = d.get("type") == "integer"
    if d.get("enum"):
        opciones = sorted(d["enum"])
        mayor = [o for o in opciones if o >= necesaria]
        return mayor[0] if mayor else opciones[-1]
    minimo, maximo = d.get("minimum", 2), d.get("maximum", 10)
    v = min(max(necesaria, minimo), maximo)
    return int(-(-v // 1)) if tipo_entero else round(v, 1)


def data_uri(ruta: Path, mime: str = "image/jpeg") -> str:
    return f"data:{mime};base64," + base64.b64encode(ruta.read_bytes()).decode()
