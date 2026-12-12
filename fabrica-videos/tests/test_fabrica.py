"""Pruebas automáticas de la fábrica (sin llamadas a servicios externos)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fabrica import guionista as g  # noqa: E402
from fabrica.almacen import Almacen  # noqa: E402
from fabrica.config import Franja, cargar_config  # noqa: E402
from fabrica.medios import sondear  # noqa: E402
from fabrica.replicate_api import duracion_permitida, valor_permitido  # noqa: E402
from fabrica.subtitulos import agrupar  # noqa: E402
from fabrica.voz import Narrador, Palabra  # noqa: E402
from falsos import ClaudeFalso, ReplicateFalso, linea_falsa  # noqa: E402


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    monkeypatch.setenv("FABRICA_DATOS", str(tmp_path / "datos"))
    monkeypatch.setenv("FABRICA_SALIDA", str(tmp_path / "salida"))
    for v in ("GITHUB_TOKEN", "GITHUB_REPOSITORY", "TELEGRAM_BOT_TOKEN", "ELEVENLABS_API_KEY",
              "GITHUB_STEP_SUMMARY", "NOTIFICACION_WEBHOOK_URL"):
        monkeypatch.delenv(v, raising=False)
    return tmp_path


def test_similitud_detecta_repeticion():
    a = "Un panadero pierde clientes porque nadie encuentra su panadería en Google"
    b = "El panadero pierde clientes: nadie encuentra la panadería en Google"
    c = "Una peluquera viaja en el tiempo y descubre las reservas en línea"
    assert g.similitud(a, b) > 0.42
    assert g.similitud(a, c) < 0.2


def test_esquema_guion_es_estricto():
    cfg = cargar_config()
    esq = g.esquema_guion(list(cfg["voces"]))
    def revisar(n):
        if n.get("type") == "object":
            assert n["additionalProperties"] is False
            assert set(n["required"]) == set(n["properties"])
            for p in n["properties"].values():
                revisar(p)
        if n.get("type") == "array":
            revisar(n["items"])
    revisar(esq)
    revisar(g.ESQUEMA_IDEAS)
    revisar(g.ESQUEMA_CRITICA)


def test_mapeo_de_parametros_replicate():
    props = {"duration": {"type": "integer", "enum": [5, 10]},
             "aspect_ratio": {"enum": ["16:9", "9:16"]}}
    assert duracion_permitida(props, "duration", 4.2) == 5
    assert duracion_permitida(props, "duration", 7) == 10
    assert duracion_permitida(props, "duration", 14) == 10
    assert duracion_permitida({"duration": {"type": "integer", "minimum": 2, "maximum": 12}},
                              "duration", 6.3) == 7
    assert valor_permitido(props, "aspect_ratio", ["9:16"]) == "9:16"
    assert valor_permitido({"r": {"enum": ["1:1"]}}, "r", ["9:16"]) is None


def test_agrupar_subtitulos():
    ps = [Palabra(w, i * 0.3, i * 0.3 + 0.25) for i, w in
          enumerate("Hola, esto es una prueba muy rápida de subtítulos.".split())]
    grupos = agrupar(ps)
    assert all(1 <= len(x) <= 3 for x in grupos)
    assert grupos[0][-1].texto == "Hola,"


def test_guionista_reescribe_si_puntaje_bajo():
    cfg = cargar_config()
    falso = ClaudeFalso(puntajes=[6, 9])
    gu = g.Guionista(cfg, claude=falso)
    idea, guion, meta = gu.crear([], [], "lunes 30 de noviembre de 2026", "mañana")
    assert falso.llamadas.count("critica") == 2
    assert "guion" in falso.llamadas
    assert meta["critica"]["aprobado"]
    assert idea["titulo"] == "Idea 0"


def test_guionista_descarta_ideas_repetidas():
    cfg = cargar_config()
    gu = g.Guionista(cfg, claude=ClaudeFalso())
    historial = [{"titulo": "Idea 0", "premisa": "Premisa original número 0 sobre panaderos astronautas",
                  "formato": "x", "personajes": [], "estado": "publicado"}]
    ideas = gu.generar_ideas(historial, [], "", "hoy", "mañana")
    validas = gu.elegir_ideas(ideas, historial)
    assert "Idea 0" not in [v["titulo"] for v in validas]


def test_produccion_completa_con_dobles(entorno, monkeypatch):
    """Ejecuta TODO el pipeline real (voz→escenas→subtítulos→montaje→verificación→registro)
    sustituyendo solo las llamadas de red por dobles locales."""
    from fabrica import produccion, visuales
    cfg = cargar_config()
    cfg["investigar_tendencias"] = True
    cfg["resolucion"] = "1080p"
    cfg["modo_animacion"] = "video"
    claude = ClaudeFalso()
    rep = ReplicateFalso()
    monkeypatch.setattr(produccion, "Guionista", lambda c: g.Guionista(c, claude=claude))
    monkeypatch.setattr(produccion, "Visuales",
                        lambda c, carpeta: visuales.Visuales(c, carpeta, rep=rep))
    monkeypatch.setattr(Narrador, "linea", linea_falsa)

    franja = Franja("manana", "07:00", "mañana")
    r = produccion.producir(cfg, franja, fecha="2026-12-01")
    assert r["estado"] == "pendiente_aprobacion"
    assert r["id"] == "2026-12-01-0700"
    video = Path(r["video_local"])
    info = sondear(video)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"]) == (1080, 1920)
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert abs(float(v["duration"]) - float(a["duration"])) < 0.3
    assert 20 <= r["duracion"] <= 46
    assert r["verificacion"]["ok"]
    assert {e["tipo"] for e in r["escenas"]} == {"animacion_ia"}

    carpeta = Almacen().raiz / "2026-12-01" / r["id"]
    for f in ("registro.json", "guion.json", "idea.json", "descripcion.md", "miniatura.jpg",
              "publicacion.json", "subtitulos.ass"):
        assert (carpeta / f).exists(), f
    pub = json.loads((carpeta / "publicacion.json").read_text())
    assert "#paginaweb" in pub["hashtags"] and "#negocioscolombia" in pub["hashtags"]

    # Personajes del elenco: se creó su referencia y se usó el modelo con referencia.
    assert (Almacen().carpeta_personajes() / "ramiro.jpg").exists()
    modelos = [m for m, _ in rep.entradas]
    assert cfg["modelos"]["imagen_con_referencia"] in modelos
    kling = [e for m, e in rep.entradas if m == cfg["modelos"]["video"]]
    assert kling and all(e["start_image"].startswith("data:image/jpeg;base64,") for e in kling)
    assert all(e["duration"] in (5, 10) for e in kling)

    # No se repite la misma franja.
    r2 = produccion.producir(cfg, franja, fecha="2026-12-01")
    assert r2["id"] == r["id"] and not r2.get("_nuevo")

    # Revisión y panel.
    from fabrica.__main__ import construir_panel, revisar
    revisar(r["id"], "rechazar", "El final es flojo")
    assert Almacen().obtener(r["id"])["estado"] == "rechazado"
    assert "El final es flojo" in Almacen().comentarios_rechazo()[0]
    revisar(r["id"], "aprobar")
    sitio = entorno / "_site"
    construir_panel(sitio)
    indice = json.loads((sitio / "datos" / "videos.json").read_text())
    assert indice["videos"][0]["estado"] == "aprobado"
    assert (sitio / "index.html").exists() and (sitio / "panel.js").exists()


def test_produccion_4k_con_logo(entorno, monkeypatch):
    from fabrica import produccion, visuales
    cfg = cargar_config()
    cfg.update(resolucion="4k", modo_animacion="imagen", investigar_tendencias=False)
    rep = ReplicateFalso()
    monkeypatch.setattr(produccion, "Guionista", lambda c: g.Guionista(c, claude=ClaudeFalso()))
    monkeypatch.setattr(produccion, "Visuales",
                        lambda c, carpeta: visuales.Visuales(c, carpeta, rep=rep))
    monkeypatch.setattr(Narrador, "linea", linea_falsa)
    r = produccion.producir(cfg, Franja("tarde", "17:00", "tarde"), fecha="2026-12-02")
    v = next(s for s in sondear(Path(r["video_local"]))["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"]) == (2160, 3840)
    assert r["resolucion"] == "2160x3840" and r["verificacion"]["ok"]
    assert {e["tipo"] for e in r["escenas"]} == {"imagen_con_movimiento"}
    assert any("esrgan" in m for m, _ in rep.entradas)       # escalador IA usado en 4K
    assert not r["avisos"]
    vista = Path(r["video_local"]).with_name(f"{r['id']}-1080p.mp4")
    assert vista.exists() and vista.stat().st_size < 49_000_000


def test_produccion_fallida_queda_registrada(entorno, monkeypatch):
    from fabrica import produccion
    from fabrica.config import ErrorFabrica
    cfg = cargar_config()

    class Roto:
        def __init__(self, c):
            raise ErrorFabrica("Falta la variable ANTHROPIC_API_KEY")
    monkeypatch.setattr(produccion, "Guionista", Roto)
    with pytest.raises(ErrorFabrica):
        produccion.producir(cfg, Franja("tarde", "17:00", "tarde"), fecha="2026-12-01")
    v = Almacen().obtener("2026-12-01-1700")
    assert v["estado"] == "fallido" and "ANTHROPIC_API_KEY" in v["error"]


def test_produccion_vectorial_solo_con_claude(entorno, monkeypatch):
    """Modo 'vectorial': sin Replicate. Claude dibuja; el navegador graba cada escena."""
    from fabrica import produccion
    from falsos import ClaudeCodeFalso
    cfg = cargar_config()
    cfg.update(resolucion="1080p", modo_animacion="vectorial", investigar_tendencias=False,
               fps_vectorial=12)
    claude = ClaudeCodeFalso()
    monkeypatch.setattr(produccion, "Guionista", lambda c: g.Guionista(c, claude=claude))
    monkeypatch.setattr(Narrador, "linea", linea_falsa)
    r = produccion.producir(cfg, Franja("manana", "07:00", "mañana"), fecha="2026-12-03")
    assert r["verificacion"]["ok"], r["verificacion"]
    assert {e["tipo"] for e in r["escenas"]} == {"animacion_vectorial"}
    assert r["costos"]["replicate_predicciones"] == 0
    assert claude.llamadas.count("escena") == 5
    assert (Almacen().carpeta_personajes() / "ramiro.svg").exists()
    assert claude.llamadas.count("personaje") == 2      # ramiro y webi, una sola vez cada uno


def test_html_saneado_y_personajes():
    from fabrica.animador import insertar_personajes, sanear
    from falsos import SVG_PERSONAJE
    html = sanear('<div onclick="x()"><script>alert(1)</script><img src="https://x.com/a.png">'
                  '<div data-personaje="ramiro"></div><div data-personaje="ramiro"></div></div>')
    assert "<script" not in html and "onclick" not in html and "x.com" not in html
    final = insertar_personajes(html, {"ramiro": SVG_PERSONAJE})
    assert final.count('class="boca"') == 2
    assert 'id="ramiro1-piel"' in final and 'id="ramiro2-piel"' in final
    assert "url(#ramiro2-piel)" in final
