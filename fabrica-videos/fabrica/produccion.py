"""Orquesta la producción completa de un video."""
from __future__ import annotations

import logging
import os
import shutil
import traceback
from datetime import datetime

from .almacen import Almacen
from .config import (ErrorFabrica, Franja, ahora_colombia, directorio_salida, guardar_json)
from .github_api import RAMA_DATOS, GitHub
from .guionista import Guionista, contar_palabras
from .medios import es_4k, fijar_resolucion
from .montaje import DURACION_TARJETA, crear_miniatura, crear_vista_previa, montar
from .notificar import notificar
from .publicacion import armar_descripcion
from .radar import ejecutar_radar, radar_vigente, resumen_para_guionista
from .subtitulos import generar_ass
from .verificar import verificar_video
from .animador import AnimadorVectorial
from .visuales import Visuales
from .voz import Narrador

log = logging.getLogger("fabrica.produccion")

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_en_texto(d: datetime) -> str:
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]} de {d.year}"


def costo_claude(modelo: str, uso: dict) -> float | None:
    precios = {"claude-opus-5-5": (4, 20), "claude-sonnet-5-5": (2, 10),
               "claude-haiku-5-5": (0.10, 0.50)}
    if modelo not in precios:
        return None
    pi, po = precios[modelo]
    return round(uso["input_tokens"] / 1e6 * pi + uso["output_tokens"] / 1e6 * po, 3)


def obtener_radar(cfg: dict, almacen: Almacen, guionista) -> dict | None:
    """Usa el radar viral reciente o lo ejecuta. Si falla, la producción sigue sin él."""
    cr = cfg.get("radar") or {}
    if not cr.get("activo"):
        return None
    raiz = almacen.raiz
    vigente = radar_vigente(raiz, float(cr.get("refrescar_horas", 8)))
    if vigente:
        log.info("Se reutiliza el radar viral de %s.", vigente["creado_en"])
        return vigente
    if not os.environ.get("APIFY_TOKEN", "").strip():
        log.warning("Radar viral desactivado: falta APIFY_TOKEN.")
        return None
    try:
        return ejecutar_radar(cfg, raiz, claude=guionista.claude)
    except Exception as e:   # el radar es un plus: nunca detiene la producción
        log.warning("El radar viral falló: %s", e)
        return None


def producir(cfg: dict, franja: Franja, fecha: str | None = None, forzar: bool = False) -> dict:
    ancho_salida, alto_salida = fijar_resolucion(cfg.get("resolucion", "1080p"))
    almacen = Almacen()
    gh = GitHub()
    hoy = ahora_colombia(cfg)
    fecha = fecha or hoy.strftime("%Y-%m-%d")
    fecha_dt = datetime.strptime(fecha, "%Y-%m-%d")
    previo = almacen.existe(fecha, franja.clave)
    if previo and not forzar:
        log.info("Ya existe el video %s para esta franja; no se repite.", previo["id"])
        return previo

    video_id = f"{fecha}-{franja.publicar.replace(':', '')}"
    if previo:
        video_id += "-" + hoy.strftime("%H%M%S")
    registro = {
        "id": video_id, "fecha": fecha, "franja": franja.clave,
        "hora_publicacion": franja.publicar, "estado": "produciendo",
        "creado_en": hoy.isoformat(timespec="seconds"), "titulo": "(en producción)",
        "modo_animacion": cfg.get("modo_animacion"),
        "resolucion": f"{ancho_salida}x{alto_salida}",
        "historial": [{"estado": "produciendo", "fecha": hoy.isoformat(timespec="seconds")}],
    }
    almacen.guardar_video(registro)
    carpeta_datos = almacen.carpeta_video(fecha, video_id)
    trabajo = directorio_salida() / fecha / video_id
    trabajo.mkdir(parents=True, exist_ok=True)

    guionista = None
    visuales = None
    try:
        # 1. Idea + guion con control de calidad.
        guionista = Guionista(cfg)
        historial = almacen.historial_reciente(int(cfg.get("dias_sin_repetir", 60)))
        historial = [h for h in historial if h["titulo"] != "(en producción)"]
        reporte_radar = obtener_radar(cfg, almacen, guionista)
        idea, guion, meta = guionista.crear(historial, almacen.comentarios_rechazo(),
                                            fecha_en_texto(fecha_dt), franja.nombre,
                                            resumen_para_guionista(reporte_radar))
        if reporte_radar:
            meta["radar"] = {"creado_en": reporte_radar["creado_en"],
                             "virales_por_red": reporte_radar["virales_por_red"],
                             "referencias": [{k: v.get(k) for k in ("plataforma", "url", "autor", "vistas")}
                                             for v in reporte_radar["virales"][:8]]}
        registro.update(titulo=guion["titulo"], premisa=idea["premisa"],
                        formato=idea["formato"], personajes=guion.get("personajes_usados", []),
                        puntaje_idea=idea.get("puntaje"),
                        inspiracion=idea.get("inspiracion", ""),
                        puntaje_guion=meta["critica"]["promedio"],
                        calidad_justa=bool(meta["critica"].get("calidad_justa")))
        guardar_json(carpeta_datos / "idea.json", {"idea": idea, **meta})

        # 2. Voces (definen la duración de cada escena).
        narrador = Narrador(cfg)
        dmax = float(cfg["duracion_max"])
        narracion, escenas_audio = narrador.narrar(guion, trabajo / "voz")
        total_voz = sum(e.duracion for e in escenas_audio)
        if total_voz + DURACION_TARJETA > dmax + 2:
            factor = (total_voz + DURACION_TARJETA) / dmax
            if factor <= 1.15:
                log.info("Voz de %.1fs; se acelera x%.2f para entrar en %ss.", total_voz, factor, dmax)
                narracion, escenas_audio = narrador.narrar(guion, trabajo / "voz", tempo=factor)
            else:
                log.info("Voz de %.1fs: se pide a Claude una versión más corta.", total_voz)
                guion = guionista.reescribir(guion, {
                    "problemas_graves": [f"La narración dura {total_voz:.0f}s y el máximo es "
                                         f"{dmax - DURACION_TARJETA:.0f}s. Acórtalo al menos un "
                                         f"{(1 - 1 / factor) * 100:.0f}% sin perder el gancho."],
                    "mejoras": []})
                narracion, escenas_audio = narrador.narrar(guion, trabajo / "voz")
            total_voz = sum(e.duracion for e in escenas_audio)
        guardar_json(carpeta_datos / "guion.json", guion)
        duraciones = [e.duracion for e in escenas_audio]

        # 3. Imágenes y animación por escena.
        if cfg.get("modo_animacion") == "vectorial":
            visuales = AnimadorVectorial(cfg, guionista.claude, almacen.carpeta_personajes())
            escenas = visuales.producir(guion, duraciones, trabajo / "escenas", escenas_audio)
        else:
            visuales = Visuales(cfg, almacen.carpeta_personajes())
            escenas = visuales.producir(guion, duraciones, trabajo / "escenas")

        # 4. Subtítulos y montaje.
        inicios, t = [], 0.0
        for d in duraciones:
            inicios.append(t)
            t += d
        total = total_voz + DURACION_TARJETA
        ass_txt = generar_ass(escenas_audio, guion, cfg, total, inicios)
        ass = trabajo / "subtitulos.ass"
        ass.write_text(ass_txt, encoding="utf-8")
        final = trabajo / f"{video_id}.mp4"
        info_montaje = montar([e["clip"] for e in escenas], duraciones, narracion, ass, cfg,
                              final, trabajo / "montaje", semilla=video_id)

        # 5. Verificación del archivo.
        chequeo = verificar_video(final, float(cfg["duracion_min"]) - 3, dmax + 6)
        if not chequeo["ok"]:
            raise ErrorFabrica("El video no pasó la verificación: " + "; ".join(chequeo["errores"]))

        # 6. Guardar todo.
        crear_miniatura(final, min(inicios[1] + 0.8 if len(inicios) > 1 else 1.0,
                                               total - 3), carpeta_datos / "miniatura.jpg")
        shutil.copy(ass, carpeta_datos / "subtitulos.ass")
        registro.update(
            estado="pendiente_aprobacion", duracion=chequeo["info"]["duracion"],
            verificacion=chequeo, montaje=info_montaje, palabras=contar_palabras(guion),
            escenas=[{"numero": e["numero"], "tipo": e["tipo"], "segundos": round(e["segundos"], 2)}
                     for e in escenas],
            voces=sorted({l["proveedor"] for e in escenas_audio for l in e.lineas}),
            avisos=visuales.avisos,
            costos={"claude_usd_aprox": costo_claude(getattr(guionista.claude, "modelo", ""),
                                                     guionista.claude.uso)
                    if hasattr(guionista.claude, "cliente") else None,
                    "motor_claude": "suscripcion (Claude Code)" if not hasattr(guionista.claude, "cliente")
                    else "API",
                    "claude_tokens": guionista.claude.uso,
                    "replicate_predicciones": len(getattr(getattr(visuales, "rep", None), "predicciones", []))},
            carpeta=f"datos/{fecha}/{video_id}",
            miniatura=f"datos/{fecha}/{video_id}/miniatura.jpg",
        )
        registro["historial"].append({"estado": "pendiente_aprobacion",
                                      "fecha": ahora_colombia(cfg).isoformat(timespec="seconds")})
        if gh.activo:
            registro["video_url"] = gh.subir_archivo(fecha, final, f"{video_id}.mp4", "video/mp4")
        else:
            registro["video_local"] = str(final)
        md, textos = armar_descripcion(guion, registro, cfg)
        (carpeta_datos / "descripcion.md").write_text(md, encoding="utf-8")
        guardar_json(carpeta_datos / "publicacion.json", textos)
        registro["publicacion"] = textos

        # 7. Issue de aprobación + notificación.
        if gh.activo:
            issue = gh.crear_issue(f"🎬 {fecha} {franja.publicar} · {guion['titulo']}",
                                   cuerpo_issue(registro, guion, textos, gh))
            registro["issue"] = issue["number"]
            registro["issue_url"] = issue["html_url"]
        almacen.guardar_video(registro)
        aviso_video = final
        if es_4k():   # Telegram admite máximo 50 MB: se envía una vista previa 1080p.
            aviso_video = crear_vista_previa(final, trabajo / f"{video_id}-1080p.mp4")
        notificar(texto_notificacion(registro, gh), aviso_video, resumen_md(registro, gh))
        log.info("Producción terminada: %s", video_id)
        return {**registro, "_nuevo": True}

    except Exception as e:
        log.error("La producción falló: %s", e)
        registro.update(estado="fallido", error=str(e)[:2000],
                        traza=traceback.format_exc()[-3000:])
        if guionista:
            registro["costos"] = {"claude_tokens": guionista.claude.uso}
            if guionista.bitacora:
                guardar_json(carpeta_datos / "bitacora.json", guionista.bitacora)
        if visuales:
            registro.setdefault("costos", {})["replicate_predicciones"] = len(
                getattr(getattr(visuales, "rep", None), "predicciones", []))
        registro["historial"].append({"estado": "fallido",
                                      "fecha": ahora_colombia(cfg).isoformat(timespec="seconds")})
        almacen.guardar_video(registro)
        notificar(f"❌ Falló la producción del video {fecha} {franja.publicar}.\n{str(e)[:600]}",
                  markdown=f"## ❌ Producción fallida {video_id}\n\n```\n{str(e)[:3000]}\n```")
        raise


# ── textos ───────────────────────────────────────────────────
def texto_notificacion(r: dict, gh: GitHub) -> str:
    partes = ["🎬 Nuevo video listo para revisar",
              f"«{r['titulo']}»",
              f"📅 {r['fecha']} · publicar {r['hora_publicacion']} (Colombia)",
              f"⏱ {r.get('duracion')} s · {r.get('resolucion')} · guion {r.get('puntaje_guion')}/10",
              "Estado: pendiente de tu aprobación"]
    if r.get("issue_url"):
        partes.append(f"Aprobar: {r['issue_url']}")
    if gh.activo:
        partes.append(f"Panel: {gh.url_panel()}")
    return "\n".join(partes)


def resumen_md(r: dict, gh: GitHub) -> str:
    filas = "\n".join(f"| {k} | {v} |" for k, v in (
        ("Título", r["titulo"]), ("Publicar", f"{r['fecha']} {r['hora_publicacion']}"),
        ("Duración", f"{r.get('duracion')} s"), ("Puntaje guion", r.get("puntaje_guion")),
        ("Escenas", ", ".join(e["tipo"] for e in r.get("escenas", []))),
        ("Video", r.get("video_url", r.get("video_local", ""))),
        ("Aprobación", r.get("issue_url", "—"))))
    avisos = "\n".join(f"- ⚠️ {a}" for a in r.get("avisos", []))
    return f"## ✅ Video producido: {r['id']}\n\n| Campo | Valor |\n|---|---|\n{filas}\n\n{avisos}"


def cuerpo_issue(r: dict, guion: dict, textos: dict, gh: GitHub) -> str:
    mini = gh.url_cruda(r["miniatura"])
    guion_md = "\n".join(
        f"{e['numero']}. **{e['proposito']}** — " +
        " / ".join(f"*{l['hablante']}*: {l['texto']}" for l in e["lineas"])
        for e in guion["escenas"])
    avisos = "\n".join(f"- ⚠️ {a}" for a in r.get("avisos", [])) or "- Ninguno"
    return f"""## {guion['titulo']}

<img src="{mini}" width="270" alt="miniatura">

**▶️ Ver / descargar el video:** {r.get('video_url')}

| | |
|---|---|
| Publicar | **{r['fecha']} a las {r['hora_publicacion']}** (hora Colombia) |
| Duración | {r.get('duracion')} s · {r.get('resolucion')} |
| Formato | {r.get('formato')} |
| Puntaje del guion | {r.get('puntaje_guion')}/10 {'(calidad justa)' if r.get('calidad_justa') else ''} |
| Escenas | {', '.join(e['tipo'] for e in r.get('escenas', []))} |
| Panel | {gh.url_panel()} |

### Premisa
{r.get('premisa')}

**Inspiración:** {r.get('inspiracion') or 'original'}

### Guion
{guion_md}

### Instagram
```
{textos['instagram']}
```
### TikTok
```
{textos['tiktok']}
```
### Facebook
```
{textos['facebook']}
```

### Avisos de producción
{avisos}

---
### ¿Cómo apruebo?
Escribe un comentario en este issue con una de estas órdenes:
- `/aprobar` — queda aprobado para publicar.
- `/rechazar motivo del rechazo` — se descarta y la fábrica aprende del motivo.
- `/publicado` — cuando ya lo subiste a tus redes.

Archivos: rama `{RAMA_DATOS}`, carpeta `{r['carpeta']}`.
"""
