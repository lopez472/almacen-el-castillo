"""Carga de configuración, rutas y utilidades comunes."""
from __future__ import annotations

import json
import logging
import os
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

RAIZ = Path(__file__).resolve().parent.parent          # fabrica-videos/
ASSETS = RAIZ / "assets"
FUENTE_TITULO = ASSETS / "fuentes" / "Inter-Black.otf"
FUENTE_TEXTO = ASSETS / "fuentes" / "Inter-Bold.otf"
CARPETA_MUSICA = ASSETS / "musica"

log = logging.getLogger("fabrica")


class ErrorFabrica(RuntimeError):
    """Error que detiene la producción con un mensaje claro."""


def configurar_logs() -> None:
    logging.basicConfig(
        level=os.environ.get("NIVEL_LOG", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s · %(message)s",
        datefmt="%H:%M:%S",
    )


def cargar_config(ruta: Path | None = None) -> dict:
    ruta = ruta or RAIZ / "config" / "marca.yaml"
    with open(ruta, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    # Variables de entorno opcionales que sobreescriben el YAML.
    if os.environ.get("MODO_ANIMACION"):
        cfg["modo_animacion"] = os.environ["MODO_ANIMACION"]
    if os.environ.get("RESOLUCION"):
        cfg["resolucion"] = os.environ["RESOLUCION"]
    for clave, env in (("whatsapp", "MARCA_WHATSAPP"), ("sitio_web", "MARCA_SITIO_WEB"),
                       ("usuario_redes", "MARCA_USUARIO")):
        if os.environ.get(env):
            cfg["marca"][clave] = os.environ[env]
    return cfg


def directorio_datos() -> Path:
    """Carpeta donde viven los datos persistentes (rama fabrica-datos en GitHub)."""
    d = Path(os.environ.get("FABRICA_DATOS", RAIZ / "datos-locales")).resolve()
    d.mkdir(parents=True, exist_ok=True)
    return d


def directorio_salida() -> Path:
    d = Path(os.environ.get("FABRICA_SALIDA", RAIZ / "salida")).resolve()
    d.mkdir(parents=True, exist_ok=True)
    return d


def ahora_colombia(cfg: dict) -> datetime:
    return datetime.now(ZoneInfo(cfg["marca"].get("zona_horaria", "America/Bogota")))


def slug(texto: str, largo: int = 40) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return t[:largo].strip("-") or "video"


def guardar_json(ruta: Path, datos) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(ruta.suffix + ".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(ruta)


def leer_json(ruta: Path, defecto=None):
    if not ruta.exists():
        return defecto
    return json.loads(ruta.read_text(encoding="utf-8"))


def requerir_env(nombre: str, para: str) -> str:
    valor = os.environ.get(nombre, "").strip()
    if not valor:
        raise ErrorFabrica(
            f"Falta la variable {nombre} (necesaria para {para}). "
            f"Agrégala en GitHub > Settings > Secrets and variables > Actions."
        )
    return valor


@dataclass
class Franja:
    clave: str      # "manana" | "tarde"
    publicar: str   # "07:00"
    nombre: str     # "mañana"


def resolver_franja(cfg: dict, valor: str | None) -> Franja:
    franjas = cfg["franjas"]
    if not valor or valor == "auto":
        valor = "manana" if ahora_colombia(cfg).hour < 12 else "tarde"
    valor = valor.replace("ñ", "n")
    if valor not in franjas:
        raise ErrorFabrica(f"Franja desconocida: {valor}. Usa 'manana' o 'tarde'.")
    f = franjas[valor]
    return Franja(clave=valor, publicar=f["publicar"], nombre=f["nombre"])
