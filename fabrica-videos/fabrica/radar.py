"""Radar viral: busca en TikTok e Instagram los videos animados con IA que están funcionando
ahora en el nicho (más de N vistas, publicados hace pocos días) y Claude analiza POR QUÉ
funcionan, para inspirar guiones ORIGINALES.

Los datos públicos se obtienen con Apify (https://apify.com), porque TikTok e Instagram no
ofrecen una API pública para buscar videos de otras cuentas por vistas. La fábrica no descarga
ni reutiliza los videos: solo guarda enlaces, cifras, textos y portadas para el análisis.
"""
from __future__ import annotations

import copy
import logging
import os
import re
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from .config import ErrorFabrica, guardar_json, leer_json

log = logging.getLogger("fabrica.radar")

APIFY = "https://api.apify.com/v2"


# ─────────────────────────── utilidades ───────────────────────────
def _campo(d: dict, *rutas, defecto=None):
    """Devuelve el primer valor no vacío entre varias rutas posibles ('a.b.c')."""
    for ruta in rutas:
        v = d
        for parte in ruta.split("."):
            v = v.get(parte) if isinstance(v, dict) else None
            if v is None:
                break
        if v not in (None, "", [], {}):
            return v
    return defecto


def _numero(v) -> int:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def _fecha(v) -> datetime | None:
    if v in (None, ""):
        return None
    if isinstance(v, (int, float)) or (isinstance(v, str) and v.isdigit()):
        n = float(v)
        return datetime.fromtimestamp(n / 1000 if n > 1e11 else n, tz=timezone.utc)
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return None


def _plano(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()


def _hashtags(item: dict) -> list[str]:
    hs = _campo(item, "hashtags", defecto=[]) or []
    salida = []
    for h in hs:
        nombre = h.get("name") if isinstance(h, dict) else h
        if nombre:
            salida.append(str(nombre).lstrip("#").lower())
    return salida


# ─────────────────────────── normalización ───────────────────────────
def normalizar_tiktok(item: dict) -> dict | None:
    url = _campo(item, "webVideoUrl", "url", "videoUrl")
    if not url:
        return None
    return {
        "plataforma": "tiktok",
        "url": url,
        "autor": _campo(item, "authorMeta.name", "authorMeta.nickName", "author.uniqueId",
                        "author", defecto=""),
        "texto": _campo(item, "text", "desc", "caption", defecto=""),
        "vistas": _numero(_campo(item, "playCount", "stats.playCount", "views", defecto=0)),
        "likes": _numero(_campo(item, "diggCount", "stats.diggCount", "likes", defecto=0)),
        "comentarios": _numero(_campo(item, "commentCount", "stats.commentCount", defecto=0)),
        "compartidos": _numero(_campo(item, "shareCount", "stats.shareCount", defecto=0)),
        "guardados": _numero(_campo(item, "collectCount", "stats.collectCount", defecto=0)),
        "fecha": _campo(item, "createTimeISO", "createTime", defecto=None),
        "duracion": _numero(_campo(item, "videoMeta.duration", "duration", defecto=0)),
        "portada": _campo(item, "videoMeta.coverUrl", "videoMeta.originalCoverUrl", "covers.default",
                          "cover", defecto=""),
        "hashtags": _hashtags(item),
    }


def normalizar_instagram(item: dict) -> dict | None:
    tipo = str(_campo(item, "type", "productType", defecto="")).lower()
    vistas = _numero(_campo(item, "videoPlayCount", "videoViewCount", "playCount", "viewCount",
                            defecto=0))
    if "video" not in tipo and "clips" not in tipo and not vistas:
        return None   # foto o carrusel
    url = _campo(item, "url", "postUrl")
    if not url and item.get("shortCode"):
        url = f"https://www.instagram.com/reel/{item['shortCode']}/"
    if not url:
        return None
    return {
        "plataforma": "instagram",
        "url": url,
        "autor": _campo(item, "ownerUsername", "owner.username", defecto=""),
        "texto": _campo(item, "caption", "text", defecto=""),
        "vistas": vistas,
        "likes": _numero(_campo(item, "likesCount", "likeCount", defecto=0)),
        "comentarios": _numero(_campo(item, "commentsCount", "commentCount", defecto=0)),
        "compartidos": _numero(_campo(item, "sharesCount", "reshareCount", defecto=0)),
        "guardados": 0,
        "fecha": _campo(item, "timestamp", "takenAtTimestamp", "taken_at", defecto=None),
        "duracion": _numero(_campo(item, "videoDuration", defecto=0)),
        "portada": _campo(item, "displayUrl", "thumbnailUrl", "images.0", defecto=""),
        "hashtags": _hashtags(item),
    }


def es_contenido_ia(video: dict, palabras: list[str]) -> bool:
    texto = " " + _plano(video["texto"] + " " + " ".join(video["hashtags"])) + " "
    return any(re.search(rf"(?<![a-z]){re.escape(_plano(p))}(?![a-z])", texto) for p in palabras)


def filtrar(videos: list[dict], cfg_radar: dict, ahora: datetime | None = None) -> list[dict]:
    """Deja solo videos con IA, sobre el umbral de vistas y recientes; sin duplicados."""
    ahora = ahora or datetime.now(timezone.utc)
    umbral = int(cfg_radar.get("umbral_vistas", 2_000_000))
    limite = ahora - timedelta(days=int(cfg_radar.get("dias_max", 45)))
    palabras = cfg_radar.get("palabras_ia", [])
    vistos, salida = set(), []
    for v in sorted(videos, key=lambda x: x["vistas"], reverse=True):
        clave = v["url"].split("?")[0].rstrip("/")
        if clave in vistos:
            continue
        vistos.add(clave)
        f = _fecha(v.get("fecha"))
        v["fecha"] = f.isoformat() if f else None
        v["es_ia"] = es_contenido_ia(v, palabras) if palabras else True
        v["reciente"] = bool(f and f >= limite)
        v["interaccion"] = round((v["likes"] + v["comentarios"] * 3 + v["compartidos"] * 5)
                                 / max(v["vistas"], 1) * 100, 2)
        if v["vistas"] >= umbral and v["es_ia"] and v["reciente"]:
            salida.append(v)
    return salida


# ─────────────────────────── Apify ───────────────────────────
class Apify:
    def __init__(self, token: str | None = None):
        self.token = token or os.environ.get("APIFY_TOKEN", "").strip()
        if not self.token:
            raise ErrorFabrica("Falta APIFY_TOKEN (necesario para el radar viral de TikTok e "
                               "Instagram). Agrégalo en GitHub > Settings > Secrets.")
        self.ejecuciones = 0

    def _pedir(self, metodo: str, ruta: str, **kw):
        r = requests.request(metodo, f"{APIFY}{ruta}", timeout=kw.pop("timeout", 120),
                             headers={"Authorization": f"Bearer {self.token}"}, **kw)
        if r.status_code in (401, 403):
            raise ErrorFabrica(f"Apify rechazó el token ({r.status_code}). Revisa APIFY_TOKEN.")
        if r.status_code == 402:
            raise ErrorFabrica("Apify: saldo o plan insuficiente para ejecutar el actor.")
        if r.status_code >= 400:
            raise ErrorFabrica(f"Apify {ruta} respondió {r.status_code}: {r.text[:300]}")
        return r.json()

    def ejecutar(self, actor: str, entrada: dict, max_items: int, limite_s: int = 600) -> list[dict]:
        """Inicia el actor, espera a que termine y devuelve los resultados de su dataset."""
        actor_id = actor.replace("/", "~")
        run = self._pedir("POST", f"/acts/{actor_id}/runs", json=entrada,
                          params={"timeout": limite_s, "maxItems": max_items,
                                  "waitForFinish": 60})["data"]
        self.ejecuciones += 1
        inicio = time.time()
        while run.get("status") in ("READY", "RUNNING", "TIMING-OUT", "ABORTING"):
            if time.time() - inicio > limite_s + 120:
                raise ErrorFabrica(f"El actor {actor} tardó demasiado.")
            run = self._pedir("GET", f"/actor-runs/{run['id']}",
                              params={"waitForFinish": 60})["data"]
        if run.get("status") != "SUCCEEDED":
            raise ErrorFabrica(f"El actor {actor} terminó en estado {run.get('status')}.")
        datos = self._pedir("GET", f"/datasets/{run['defaultDatasetId']}/items",
                            params={"clean": "true", "format": "json", "limit": max_items},
                            timeout=180)
        if not isinstance(datos, list):
            raise ErrorFabrica(f"Respuesta inesperada de Apify ({actor}): {str(datos)[:200]}")
        items = [d for d in datos if isinstance(d, dict) and not d.get("error")]
        if items:
            log.info("%s devolvió %d resultados. Campos: %s", actor, len(items),
                     ", ".join(sorted(items[0])[:40]))
        return items


def _buscar(apify: Apify, cr: dict, red: str, normalizar) -> list[dict]:
    conf = cr[red]
    entrada = copy.deepcopy(conf.get("entrada") or {})
    # Fecha mínima de publicación (solo si el actor usa ese campo en marca.yaml).
    desde = (datetime.now(timezone.utc) - timedelta(days=int(cr.get("dias_max", 45)))).date()
    for clave in ("oldestPostDate", "onlyPostsNewerThan"):
        if clave in entrada:
            entrada[clave] = desde.isoformat()
    crudos = apify.ejecutar(conf["actor"], entrada, max_items=int(conf.get("max_resultados", 300)))
    videos = [v for v in map(normalizar, crudos) if v]
    if crudos and not videos:
        log.warning("%s: %d resultados pero ninguno reconocible como video. Campos del primero: %s",
                    red, len(crudos), sorted(crudos[0])[:40])
    return videos


def buscar_tiktok(apify: Apify, cr: dict) -> list[dict]:
    return _buscar(apify, cr, "tiktok", normalizar_tiktok)


def buscar_instagram(apify: Apify, cr: dict) -> list[dict]:
    return _buscar(apify, cr, "instagram", normalizar_instagram)


# ─────────────────────────── análisis con Claude ───────────────────────────
def _obj(props: dict) -> dict:
    return {"type": "object", "properties": props, "required": list(props),
            "additionalProperties": False}


_S = {"type": "string"}
ESQUEMA_ANALISIS = _obj({
    "videos": {"type": "array", "items": _obj({
        "indice": {"type": "integer"},
        "por_que_funciona": _S,
        "tipo_de_gancho": _S,
        "formato": _S,
        "estructura": _S,
        "estilo_visual": _S,
        "como_adaptarlo_a_paginas_web": _S,
    })},
    "patrones_ganadores": {"type": "array", "items": _S},
    "ganchos_que_funcionan": {"type": "array", "items": _S},
    "ideas_adaptadas": {"type": "array", "items": _obj({
        "titulo": _S, "premisa": _S, "basada_en": {"type": "array", "items": {"type": "integer"}},
    })},
    "evitar": {"type": "array", "items": _S},
})


def _descargar_portada(url: str) -> tuple[str, bytes] | None:
    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        tipo = r.headers.get("content-type", "").split(";")[0]
        if r.status_code == 200 and tipo in ("image/jpeg", "image/png", "image/webp", "image/gif") \
                and 2_000 < len(r.content) < 4_500_000:
            return tipo, r.content
    except requests.RequestException:
        pass
    return None


def analizar(claude, videos: list[dict], cfg: dict) -> dict:
    portadas, lista = [], []
    for i, v in enumerate(videos):
        img = _descargar_portada(v["portada"]) if v.get("portada") and len(portadas) < 12 else None
        if img:
            portadas.append(img)
        lista.append(
            f"{i}. [{v['plataforma']}] @{v['autor']} · {v['vistas']:,} vistas · "
            f"{v['likes']:,} likes · {v['comentarios']:,} comentarios · {v['compartidos']:,} "
            f"compartidos · {v['duracion']} s · {'portada adjunta #' + str(len(portadas)) if img else 'sin portada'}\n"
            f"   Texto: {v['texto'][:400]!r}\n   Hashtags: {' '.join('#' + h for h in v['hashtags'][:15])}")
    msg = f"""Estos son videos REALES que hoy superan {int(cfg['radar']['umbral_vistas']):,} vistas
en TikTok/Instagram, hechos o animados con IA, relacionados con negocios, emprendimiento o
marketing. Se adjuntan las portadas disponibles en el mismo orden.

{chr(10).join(lista)}

Analiza como estratega de contenido viral:
1. Para cada video: por qué funciona, tipo de gancho, formato, estructura, estilo visual y
   cómo adaptar ESE patrón a un video original sobre páginas web para {cfg['marca']['nombre']}.
2. Patrones ganadores comunes y ganchos que se repiten.
3. 5 ideas ORIGINALES adaptadas al nicho de páginas web que usen esos patrones (no copies
   historias, personajes, frases ni marcas de otros creadores; toma solo la mecánica).
4. Qué evitar (cosas saturadas o que no encajan con vender páginas web).
Basa el análisis solo en los datos y portadas; no inventes contenido que no se ve."""
    return claude.json("Eres un estratega de contenido para redes sociales experto en videos "
                       "cortos virales en español para Latinoamérica.", msg, ESQUEMA_ANALISIS,
                       esfuerzo="medium", imagenes=portadas or None)


# ─────────────────────────── orquestación ───────────────────────────
def carpeta_radar(raiz_datos: Path) -> Path:
    d = raiz_datos / "tendencias"
    d.mkdir(parents=True, exist_ok=True)
    return d


def ultimo_radar(raiz_datos: Path) -> dict | None:
    return leer_json(carpeta_radar(raiz_datos) / "ultimo.json")


def radar_vigente(raiz_datos: Path, horas: float) -> dict | None:
    r = ultimo_radar(raiz_datos)
    if not r:
        return None
    f = _fecha(r.get("creado_en"))
    if f and datetime.now(timezone.utc) - f < timedelta(hours=horas):
        return r
    return None


def ejecutar_radar(cfg: dict, raiz_datos: Path, claude=None, apify: Apify | None = None) -> dict:
    cr = cfg["radar"]
    apify = apify or Apify()
    encontrados, errores = [], []
    for nombre, funcion in (("tiktok", buscar_tiktok), ("instagram", buscar_instagram)):
        if not cr.get(nombre, {}).get("activo", True):
            continue
        try:
            vids = funcion(apify, cr)
            log.info("%s: %d videos obtenidos.", nombre, len(vids))
            encontrados += vids
        except (ErrorFabrica, requests.RequestException, ValueError) as e:
            log.warning("Radar %s falló: %s", nombre, e)
            errores.append(f"{nombre}: {e}")
    virales = filtrar(encontrados, cr)[: int(cr.get("max_virales", 15))]
    por_red = {red: sum(1 for v in virales if v["plataforma"] == red) for red in ("tiktok", "instagram")}
    log.info("Virales que cumplen los filtros: %s", por_red)

    analisis = None
    if virales:
        if claude is None:
            from .llm import Claude
            claude = Claude(cfg["modelos"]["claude"])
        analisis = analizar(claude, virales, cfg)
        for a in analisis["videos"]:
            if 0 <= a["indice"] < len(virales):
                virales[a["indice"]]["analisis"] = {k: v for k, v in a.items() if k != "indice"}

    ahora = datetime.now(timezone.utc)
    reporte = {
        "creado_en": ahora.isoformat(timespec="seconds"),
        "criterios": {"umbral_vistas": cr.get("umbral_vistas"), "dias_max": cr.get("dias_max"),
                      "solo_ia": bool(cr.get("palabras_ia"))},
        "revisados": len(encontrados),
        "virales_por_red": por_red,
        "virales": virales,
        "analisis": {k: v for k, v in (analisis or {}).items() if k != "videos"},
        "errores": errores,
        "apify_ejecuciones": apify.ejecuciones,
    }
    carpeta = carpeta_radar(raiz_datos)
    fecha = ahora.astimezone().strftime("%Y-%m-%d")
    guardar_json(carpeta / f"{fecha}-{ahora.strftime('%H%M')}.json", reporte)
    guardar_json(carpeta / "ultimo.json", reporte)
    (carpeta / "ultimo.md").write_text(reporte_markdown(reporte), encoding="utf-8")
    if errores and not encontrados:
        raise ErrorFabrica("El radar no pudo consultar ninguna red: " + "; ".join(errores))
    return reporte


def reporte_markdown(r: dict) -> str:
    filas = "\n".join(
        f"| {v['plataforma']} | [{v['autor'] or 'video'}]({v['url']}) | {v['vistas']:,} | "
        f"{v['interaccion']}% | {(v.get('analisis') or {}).get('por_que_funciona', '')[:140]} |"
        for v in r["virales"])
    a = r.get("analisis") or {}
    lista = lambda xs: "\n".join(f"- {x}" for x in xs) or "- (sin datos)"  # noqa: E731
    ideas = "\n".join(f"- **{i['titulo']}**: {i['premisa']}" for i in a.get("ideas_adaptadas", []))
    return f"""# Radar viral · {r['creado_en'][:16].replace('T', ' ')} UTC

Videos revisados: {r['revisados']} · cumplen (≥{r['criterios']['umbral_vistas']:,} vistas, IA,
últimos {r['criterios']['dias_max']} días): TikTok {r['virales_por_red']['tiktok']},
Instagram {r['virales_por_red']['instagram']}.

| Red | Video | Vistas | Interacción | Por qué funciona |
|---|---|---|---|---|
{filas or '| – | – | – | – | Ningún video cumplió los filtros hoy |'}

## Patrones ganadores
{lista(a.get('patrones_ganadores', []))}

## Ganchos que funcionan
{lista(a.get('ganchos_que_funcionan', []))}

## Ideas adaptadas a páginas web
{ideas or '- (sin datos)'}

## Evitar
{lista(a.get('evitar', []))}
{('## Errores' + chr(10) + lista(r['errores'])) if r.get('errores') else ''}
"""


def resumen_para_guionista(r: dict | None, max_videos: int = 8) -> str:
    """Texto compacto que recibe Claude al generar ideas."""
    if not r or not r.get("virales"):
        return ""
    a = r.get("analisis") or {}
    vids = "\n".join(
        f"- [{v['plataforma']}, {v['vistas']:,} vistas] {(v.get('analisis') or {}).get('formato', '')}"
        f" · gancho: {(v.get('analisis') or {}).get('tipo_de_gancho', '')} · cómo adaptarlo: "
        f"{(v.get('analisis') or {}).get('como_adaptarlo_a_paginas_web', '')}"
        for v in r["virales"][:max_videos])
    return f"""Videos animados con IA que HOY superan {r['criterios']['umbral_vistas']:,} vistas:
{vids}
Patrones ganadores: {'; '.join(a.get('patrones_ganadores', []))}
Ganchos que funcionan: {'; '.join(a.get('ganchos_que_funcionan', []))}
Ideas adaptadas sugeridas: {'; '.join(i['titulo'] + ': ' + i['premisa'] for i in a.get('ideas_adaptadas', []))}
Evitar: {'; '.join(a.get('evitar', []))}
(Usa la MECÁNICA de estos videos; nunca copies sus historias, personajes, frases ni marcas.)"""
