"""Ideas, guiones y control de calidad con Claude.

Flujo:
 1. (Opcional) investigar tendencias del día con búsqueda web.
 2. Generar N ideas candidatas teniendo en cuenta el historial reciente.
 3. Descartar ideas parecidas a las ya usadas (comparación local + evaluación de Claude).
 4. Escribir el guion de la mejor idea.
 5. Evaluarlo con una rúbrica; reescribir si no alcanza el puntaje mínimo.
 6. Si tras las reescrituras no pasa, probar la siguiente idea.
"""
from __future__ import annotations

import json
import logging
import re
import unicodedata

from .config import ErrorFabrica
from .llm import Claude

log = logging.getLogger("fabrica.guionista")

FORMATOS = [
    "antes_y_despues", "competencia_dos_negocios", "objeto_que_habla",
    "cliente_frustrado", "giro_inesperado", "parodia_de_genero",
    "mini_telenovela", "documental_de_naturaleza", "noticiero_absurdo",
    "pov", "reto_o_apuesta", "viaje_en_el_tiempo",
]
PROPOSITOS = ["gancho", "historia", "problema", "solucion", "cierre"]

PALABRAS_MIN, PALABRAS_MAX = 55, 100


# ─────────────────────────── utilidades ───────────────────────────
def _normalizar(texto: str) -> set[str]:
    t = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    vacias = {"el", "la", "los", "las", "un", "una", "de", "del", "que", "y", "en", "a",
              "su", "por", "con", "para", "se", "no", "es", "al", "lo", "como", "pero",
              "sus", "mas", "web", "pagina", "negocio", "cliente", "clientes"}
    return {p for p in re.findall(r"[a-z]{3,}", t) if p not in vacias}


def similitud(a: str, b: str) -> float:
    sa, sb = _normalizar(a), _normalizar(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def contar_palabras(guion: dict) -> int:
    return sum(len(l["texto"].split()) for e in guion["escenas"] for l in e["lineas"])


# ─────────────────────────── esquemas ───────────────────────────
def _obj(props: dict) -> dict:
    return {"type": "object", "properties": props, "required": list(props),
            "additionalProperties": False}


_S = {"type": "string"}
_N = {"type": "number"}

ESQUEMA_IDEAS = _obj({"ideas": {"type": "array", "items": _obj({
    "titulo": _S,
    "formato": {"type": "string", "enum": FORMATOS},
    "premisa": _S,
    "gancho": _S,
    "problema": _S,
    "solucion_web": _S,
    "giro_humor": _S,
    "personajes": {"type": "array", "items": _S},
    "inspiracion": _S,
})}})

ESQUEMA_EVAL_IDEAS = _obj({"evaluaciones": {"type": "array", "items": _obj({
    "indice": {"type": "integer"},
    "gancho": _N, "originalidad": _N, "humor": _N, "claridad": _N,
    "potencial_compartir": _N,
    "repetida": {"type": "boolean"},
    "comentario": _S,
})}})


def esquema_guion(voces: list[str]) -> dict:
    return _obj({
        "titulo": _S,
        "texto_gancho": _S,
        "personajes_usados": {"type": "array", "items": _S},
        "escenas": {"type": "array", "items": _obj({
            "numero": {"type": "integer"},
            "proposito": {"type": "string", "enum": PROPOSITOS},
            "personaje_principal": _S,
            "prompt_imagen": _S,
            "prompt_movimiento": _S,
            "texto_pantalla": _S,
            "lineas": {"type": "array", "items": _obj({
                "hablante": _S,
                "voz": {"type": "string", "enum": voces},
                "texto": _S,
            })},
        })},
        "publicacion": _obj({
            "titulo_corto": _S,
            "instagram": _S,
            "tiktok": _S,
            "facebook": _S,
            "hashtags": {"type": "array", "items": _S},
            "pregunta_para_comentarios": _S,
        }),
    })


ESQUEMA_CRITICA = _obj({
    "puntajes": _obj({
        "gancho_2_segundos": _N, "historia": _N, "humor_y_entretenimiento": _N,
        "claridad_del_problema": _N, "solucion_pagina_web": _N, "llamada_a_la_accion": _N,
        "ritmo_y_duracion": _N, "originalidad": _N, "potencial_visual": _N,
    }),
    "problemas_graves": {"type": "array", "items": _S},
    "mejoras": {"type": "array", "items": _S},
})


# ─────────────────────────── prompts ───────────────────────────
def _contexto_marca(cfg: dict) -> str:
    m = cfg["marca"]
    elenco = "\n".join(
        f"- id `{pid}`: {p['nombre']} — {p['rol']}. Personalidad: {p['personalidad']}. "
        f"Voz: {p['voz']}."
        for pid, p in cfg["personajes"].items())
    return f"""NEGOCIO: {m['nombre']} — vende {m['servicio']} en {m['pais']}.
Llamada a la acción base: "{m['llamada_accion']}".
Público: dueños de negocios pequeños y medianos, emprendedores, tenderos, restaurantes,
peluquerías, talleres, tiendas en línea, profesionales independientes de Latinoamérica.

ELENCO RECURRENTE (úsalo cuando encaje; puedes crear personajes nuevos de una sola vez):
{elenco}
"""


SISTEMA = """Eres el director creativo y guionista principal de una agencia que produce videos
cortos verticales animados con IA (Reels, TikTok, Shorts) para vender páginas web.
Escribes en español latino neutro con sabor colombiano, natural y gracioso, nunca acartonado.
Piensas como un editor de contenido viral: el primer segundo decide todo.

Reglas firmes:
- Nada de "persona hablando a cámara" ni presentaciones aburridas: siempre una mini historia
  con personajes animados, situaciones graciosas o inesperadas y escenarios realistas.
- Estructura obligatoria: gancho (0-2 s) → historia → problema del negocio → solución con una
  página web → llamada a la acción para contratar a {marca}.
- No prometas cifras de ventas, visualizaciones, ni resultados garantizados. Habla de
  beneficios reales de una página web (aparecer en Google, atender 24/7, verse profesional,
  catálogo, WhatsApp, reservas, confianza) sin inventar estadísticas.
- No uses marcas registradas, celebridades ni personajes con derechos de autor.
- Humor blanco, sin burlas ofensivas por origen, género, aspecto o condición.
"""


class Guionista:
    def __init__(self, cfg: dict, claude: Claude | None = None):
        self.cfg = cfg
        self.claude = claude or Claude(cfg["modelos"]["claude"])
        self.sistema = SISTEMA.format(marca=cfg["marca"]["nombre"]) + "\n" + _contexto_marca(cfg)
        self.voces = list(cfg["voces"].keys())
        self.bitacora: list[dict] = []   # todo lo que se decidió, para el panel

    # 1 ─ investigación
    def investigar(self, fecha_texto: str) -> str:
        if not self.cfg.get("investigar_tendencias", True):
            return ""
        try:
            resumen = self.claude.investigar(
                "Eres un investigador de tendencias de redes sociales para pequeños negocios en "
                "Latinoamérica. Responde en español con viñetas breves.",
                f"Hoy es {fecha_texto} en Colombia. Busca en la web: (1) fechas comerciales, "
                "temporadas o eventos de esta semana relevantes para negocios en Colombia; "
                "(2) formatos o tendencias de humor actuales en Reels/TikTok en español; "
                "(3) problemas frecuentes que tienen hoy los emprendedores para vender en línea. "
                "Devuelve máximo 12 viñetas útiles para inspirar videos cortos sobre páginas web. "
                "No inventes datos: si no encuentras algo, omítelo.")
            log.info("Investigación de tendencias lista (%d caracteres).", len(resumen))
            return resumen
        except Exception as e:  # la investigación es un plus; no detiene la producción
            log.warning("No se pudo investigar tendencias: %s", e)
            return ""

    # 2 ─ ideas
    def generar_ideas(self, historial: list[dict], rechazos: list[str], tendencias: str,
                      fecha_texto: str, franja: str, radar: str = "") -> list[dict]:
        n = int(self.cfg.get("ideas_candidatas", 6))
        hist = "\n".join(f"- [{h['formato']}] {h['titulo']}: {h['premisa']}" for h in historial) \
            or "(sin videos previos)"
        msg = f"""Fecha: {fecha_texto}. Franja de publicación: {franja}.

VIDEOS YA HECHOS (NO repitas sus historias, chistes ni situaciones; busca ángulos nuevos):
{hist}

COMENTARIOS DEL DUEÑO SOBRE VIDEOS RECHAZADOS (aprende de esto):
{chr(10).join('- ' + r for r in rechazos) or '(ninguno)'}

TENDENCIAS E INSPIRACIÓN DE HOY (úsalas solo si encajan):
{tendencias or '(sin investigación hoy)'}

RADAR VIRAL — LO QUE ESTÁ FUNCIONANDO AHORA EN TIKTOK E INSTAGRAM:
{radar or '(sin datos del radar hoy)'}
Al menos la mitad de las ideas deben aprovechar un patrón comprobado del radar (formato,
tipo de gancho, ritmo, estilo visual), pero con historia, personajes y chistes 100% propios.

Propón {n} ideas MUY diferentes entre sí para un video de 20 a 40 segundos. Varía el formato,
el tipo de negocio, el escenario y el tono. Para cada una: un gancho visual + frase que atrape
en los primeros 2 segundos, el problema concreto del negocio, cómo una página web lo resuelve
y el giro de humor. En `personajes` pon ids del elenco recurrente o descripciones cortas de
personajes nuevos. En `inspiracion` explica qué patrón viral o tendencia aprovecha (o
"original" si no se basa en ninguno)."""
        datos = self.claude.json(self.sistema, msg, ESQUEMA_IDEAS, esfuerzo="high")
        ideas = datos["ideas"]
        log.info("Claude propuso %d ideas.", len(ideas))
        return ideas

    # 3 ─ filtro y evaluación de ideas
    def elegir_ideas(self, ideas: list[dict], historial: list[dict]) -> list[dict]:
        candidatas = []
        for i, idea in enumerate(ideas):
            texto = f"{idea['titulo']} {idea['premisa']} {idea['gancho']}"
            maxsim = max((similitud(texto, f"{h['titulo']} {h['premisa']}") for h in historial),
                         default=0.0)
            idea["similitud_maxima"] = round(maxsim, 3)
            if maxsim >= 0.42:
                idea["descartada"] = f"Muy parecida a una historia reciente ({maxsim:.0%})."
                log.info("Idea descartada por repetición: %s", idea["titulo"])
            candidatas.append(idea)

        hist = "\n".join(f"- {h['titulo']}: {h['premisa']}" for h in historial) or "(ninguno)"
        lista = "\n".join(f"{i}. [{x['formato']}] {x['titulo']} — {x['premisa']} | Gancho: "
                          f"{x['gancho']} | Humor: {x['giro_humor']} | Inspiración: "
                          f"{x.get('inspiracion', '')}"
                          for i, x in enumerate(candidatas))
        msg = f"""Evalúa con dureza cada idea de 1 a 10 en: gancho (¿detiene el scroll en 2 s?),
originalidad, humor, claridad (¿se entiende el problema y la solución?) y potencial de
compartir/comentar (premia las que aprovechan bien un patrón viral comprobado sin copiarlo).
Marca `repetida`=true si se parece en esencia a un video ya hecho.

VIDEOS YA HECHOS:
{hist}

IDEAS:
{lista}"""
        ev = self.claude.json(self.sistema, msg, ESQUEMA_EVAL_IDEAS, esfuerzo="medium")
        for e in ev["evaluaciones"]:
            if 0 <= e["indice"] < len(candidatas):
                idea = candidatas[e["indice"]]
                idea["evaluacion"] = e
                idea["puntaje"] = round((e["gancho"] * 1.5 + e["originalidad"] * 1.3 + e["humor"]
                                         + e["claridad"] + e["potencial_compartir"]) / 5.8, 2)
                if e["repetida"] and "descartada" not in idea:
                    idea["descartada"] = "Claude la consideró repetida: " + e["comentario"]
        validas = [x for x in candidatas if "descartada" not in x and "puntaje" in x]
        validas.sort(key=lambda x: x["puntaje"], reverse=True)
        self.bitacora.append({"paso": "ideas", "candidatas": candidatas})
        if not validas:
            raise ErrorFabrica("Todas las ideas resultaron repetidas o sin evaluar.")
        return validas

    # 4 ─ guion
    def _instrucciones_guion(self) -> str:
        voces = ", ".join(self.voces)
        dmin, dmax = self.cfg["duracion_min"], self.cfg["duracion_max"]
        return f"""FORMATO DEL GUION
- Duración hablada total: {dmin}-{dmax} s ⇒ entre {PALABRAS_MIN} y {PALABRAS_MAX} palabras
  sumando todas las líneas. Frases cortas, ritmo rápido.
- 5 a 8 escenas. La escena 1 es el GANCHO: algo visualmente sorprendente y una frase que
  genere curiosidad o risa inmediata (máx. 10 palabras). La última escena es el CIERRE con la
  llamada a la acción para contratar a {self.cfg['marca']['nombre']}.
- Cada escena: 1 a 3 líneas de diálogo/narración. `hablante` = "narrador", el id de un
  personaje del elenco o el nombre de un personaje nuevo. `voz` ∈ [{voces}] (respeta la voz
  del elenco; usa "narrador" para el narrador).
- `personaje_principal`: id del elenco que aparece en la escena (para mantener su apariencia)
  o "" si no hay ninguno del elenco.
- `prompt_imagen`: EN INGLÉS, descripción visual detallada y concreta del fotograma: quién,
  qué hace, expresión, lugar, objetos, encuadre (close-up, wide shot...). Describe a los
  personajes nuevos con detalle. No pidas texto escrito dentro de la imagen.
- `prompt_movimiento`: EN INGLÉS, qué se mueve durante 5 s (acción del personaje + cámara),
  p. ej. "the baker throws his hands up in frustration, camera slowly pushes in".
- `texto_pantalla`: 0 a 5 palabras grandes de impacto para esa escena o "" (los subtítulos
  ya muestran el diálogo; esto es un rótulo extra, úsalo con moderación).
- `texto_gancho`: rótulo que aparece en los primeros 2 segundos (máx. 6 palabras).
- `publicacion`: textos listos para pegar. Instagram (con saltos de línea y emojis
  moderados, termina con la llamada a la acción), TikTok (corto, 1-2 líneas), Facebook
  (cercano, 2-4 líneas). 8-15 hashtags relevantes en español, mezclando amplios y de nicho
  (con #). Una pregunta para provocar comentarios.
"""

    def escribir_guion(self, idea: dict) -> dict:
        msg = f"""Escribe el guion completo de este video:

IDEA ELEGIDA
Título: {idea['titulo']}
Formato: {idea['formato']}
Premisa: {idea['premisa']}
Gancho: {idea['gancho']}
Problema: {idea['problema']}
Solución con página web: {idea['solucion_web']}
Giro de humor: {idea['giro_humor']}
Personajes: {', '.join(idea['personajes'])}

{self._instrucciones_guion()}"""
        return self.claude.json(self.sistema, msg, esquema_guion(self.voces), esfuerzo="high")

    # 5 ─ crítica
    def criticar(self, guion: dict) -> dict:
        palabras = contar_palabras(guion)
        msg = f"""Actúa como un jefe de contenido exigente. Califica de 1 a 10 este guion de
video vertical animado. Sé severo: 8 o más solo si de verdad está listo para publicarse.
Lista problemas graves (si hay) y mejoras concretas y accionables.

Datos medidos: {palabras} palabras habladas (objetivo {PALABRAS_MIN}-{PALABRAS_MAX}),
{len(guion['escenas'])} escenas.

GUION:
{json.dumps(guion, ensure_ascii=False, indent=1)}"""
        c = self.claude.json(self.sistema, msg, ESQUEMA_CRITICA, esfuerzo="medium")
        p = c["puntajes"]
        pesos = {"gancho_2_segundos": 2.0, "originalidad": 1.5, "humor_y_entretenimiento": 1.3}
        total = sum(v * pesos.get(k, 1.0) for k, v in p.items())
        c["promedio"] = round(total / sum(pesos.get(k, 1.0) for k in p), 2)
        if not PALABRAS_MIN <= palabras <= PALABRAS_MAX:
            c["problemas_graves"].append(
                f"Tiene {palabras} palabras; debe tener entre {PALABRAS_MIN} y {PALABRAS_MAX}.")
        c["aprobado"] = c["promedio"] >= float(self.cfg["puntaje_minimo"]) and not c["problemas_graves"]
        return c

    def reescribir(self, guion: dict, critica: dict) -> dict:
        msg = f"""Reescribe y mejora este guion aplicando TODAS las observaciones. Mantén la idea
central, pero cambia lo que haga falta para que el gancho sea más fuerte, el humor más
efectivo y el ritmo más ágil.

OBSERVACIONES:
{chr(10).join('- ' + x for x in critica['problemas_graves'] + critica['mejoras'])}

GUION ACTUAL:
{json.dumps(guion, ensure_ascii=False, indent=1)}

{self._instrucciones_guion()}"""
        return self.claude.json(self.sistema, msg, esquema_guion(self.voces), esfuerzo="high")

    # Orquestación completa
    def crear(self, historial, rechazos, fecha_texto, franja, radar: str = ""
              ) -> tuple[dict, dict, dict]:
        tendencias = self.investigar(fecha_texto)
        ideas = self.generar_ideas(historial, rechazos, tendencias, fecha_texto, franja, radar)
        validas = self.elegir_ideas(ideas, historial)
        mejor = None
        for idea in validas[:3]:
            log.info("Escribiendo guion para: %s (puntaje idea %.2f)", idea["titulo"], idea["puntaje"])
            guion = self.escribir_guion(idea)
            critica = self.criticar(guion)
            rondas = [{"guion": guion, "critica": critica}]
            n = 0
            while not critica["aprobado"] and n < int(self.cfg["max_reescrituras"]):
                n += 1
                log.info("Guion con %.2f; reescribiendo (ronda %d).", critica["promedio"], n)
                guion = self.reescribir(guion, critica)
                critica = self.criticar(guion)
                rondas.append({"guion": guion, "critica": critica})
            self.bitacora.append({"paso": "guion", "idea": idea["titulo"],
                                  "rondas": [{"critica": r["critica"]} for r in rondas]})
            if critica["aprobado"]:
                log.info("Guion aprobado por control de calidad: %.2f", critica["promedio"])
                return idea, guion, {"tendencias": tendencias, "critica": critica,
                                     "bitacora": self.bitacora}
            if not critica["problemas_graves"] and (
                    mejor is None or critica["promedio"] > mejor[2]["promedio"]):
                mejor = (idea, guion, critica)
            log.info("La idea «%s» no alcanzó la calidad mínima; se prueba otra.", idea["titulo"])
        rescate = float(self.cfg.get("puntaje_rescate", 0) or 0)
        if mejor and rescate and mejor[2]["promedio"] >= rescate:
            log.warning("Se usa el mejor guion (%.2f) marcado como calidad justa.", mejor[2]["promedio"])
            mejor[2]["calidad_justa"] = True
            return mejor[0], mejor[1], {"tendencias": tendencias, "critica": mejor[2],
                                        "bitacora": self.bitacora}
        raise ErrorFabrica("Ningún guion alcanzó el puntaje mínimo de calidad. "
                           "No se produce video hoy para no publicar algo flojo.")
