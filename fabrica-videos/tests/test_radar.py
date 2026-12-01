"""Pruebas del radar viral (sin llamadas a Apify ni a Claude)."""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fabrica import radar  # noqa: E402
from fabrica.config import cargar_config  # noqa: E402
from falsos import ApifyFalso, ClaudeFalso  # noqa: E402

AHORA = datetime.now(timezone.utc)
RECIENTE = (AHORA - timedelta(days=5)).isoformat()
VIEJO = (AHORA - timedelta(days=200)).isoformat()


def tk(url, vistas, texto, fecha=RECIENTE, tags=()):
    return {"webVideoUrl": url, "playCount": vistas, "diggCount": vistas // 20,
            "commentCount": 1000, "shareCount": 5000, "text": texto, "createTimeISO": fecha,
            "authorMeta": {"name": "creador"}, "videoMeta": {"duration": 30, "coverUrl": ""},
            "hashtags": [{"name": t} for t in tags]}


def ig(url, vistas, caption, fecha=RECIENTE, tipo="Video"):
    return {"url": url, "type": tipo, "videoPlayCount": vistas, "likesCount": 9000,
            "commentsCount": 300, "caption": caption, "timestamp": fecha,
            "ownerUsername": "cuenta", "displayUrl": ""}


TIKTOK = [
    tk("https://www.tiktok.com/@a/video/1", 5_400_000, "El negocio que nadie encontraba", tags=["animacionia"]),
    tk("https://www.tiktok.com/@a/video/1?lang=es", 5_400_000, "duplicado #animacionia"),
    tk("https://www.tiktok.com/@b/video/2", 3_000_000, "Bailando en la playa"),            # no es IA
    tk("https://www.tiktok.com/@c/video/3", 900_000, "Video con IA de emprendedor"),       # pocas vistas
    tk("https://www.tiktok.com/@d/video/4", 8_000_000, "Animación IA viejita", fecha=VIEJO),  # antiguo
    tk("https://www.tiktok.com/@e/video/5", 2_100_000, "Mi tienda contada con inteligencia artificial"),
]
INSTAGRAM = [
    ig("https://www.instagram.com/reel/X1/", 2_500_000, "Historia animada hecha con IA 🤖 #videosconia"),
    ig("https://www.instagram.com/p/F1/", 0, "foto de producto", tipo="Image"),
    ig("https://www.instagram.com/reel/X2/", 1_200_000, "otro con IA"),
]


def test_normaliza_y_filtra():
    cr = cargar_config()["radar"]
    vids = [radar.normalizar_tiktok(x) for x in TIKTOK] + \
        [v for v in map(radar.normalizar_instagram, INSTAGRAM) if v]
    assert len(vids) == 8          # la foto de Instagram se descarta
    virales = radar.filtrar(vids, cr)
    urls = [v["url"] for v in virales]
    assert urls == ["https://www.tiktok.com/@a/video/1", "https://www.instagram.com/reel/X1/",
                    "https://www.tiktok.com/@e/video/5"]
    assert all(v["vistas"] >= 2_000_000 and v["es_ia"] and v["reciente"] for v in virales)


def test_palabras_ia_no_coinciden_dentro_de_otras():
    v = {"texto": "Familia en la playa", "hashtags": ["diario"]}
    assert not radar.es_contenido_ia(v, ["ia", "ai"])
    assert radar.es_contenido_ia({"texto": "Hecho con IA", "hashtags": []}, ["ia"])


def test_ejecutar_radar_guarda_reporte_y_resumen(tmp_path):
    cfg = cargar_config()
    claude = ClaudeFalso()
    apify = ApifyFalso(TIKTOK, INSTAGRAM)
    r = radar.ejecutar_radar(cfg, tmp_path, claude=claude, apify=apify)
    assert r["virales_por_red"] == {"tiktok": 2, "instagram": 1}
    assert r["virales"][0]["analisis"]["tipo_de_gancho"] == "objeto que habla"
    assert apify.ejecuciones == 2
    actor, entrada, _ = apify.entradas[0]
    assert actor == "clockworks/tiktok-scraper" and entrada["oldestPostDate"]  # fecha llenada
    assert entrada["shouldDownloadVideos"] is False
    assert (tmp_path / "tendencias" / "ultimo.json").exists()
    assert "Patrones ganadores" in (tmp_path / "tendencias" / "ultimo.md").read_text()
    assert radar.radar_vigente(tmp_path, 8)
    texto = radar.resumen_para_guionista(r)
    assert "5,400,000" in texto and "nunca copies" in texto


def test_radar_sin_resultados_no_llama_a_claude(tmp_path):
    claude = ClaudeFalso()
    r = radar.ejecutar_radar(cargar_config(), tmp_path, claude=claude, apify=ApifyFalso())
    assert r["virales"] == [] and "radar" not in claude.llamadas
    assert radar.resumen_para_guionista(r) == ""


def test_guionista_recibe_el_radar():
    from fabrica.guionista import Guionista
    cfg = cargar_config()
    claude = ClaudeFalso()
    capturado = {}
    original = claude.json

    def espia(sistema, mensaje, esquema, **kw):
        if "ideas" in esquema["properties"]:
            capturado["msg"] = mensaje
        return original(sistema, mensaje, esquema, **kw)
    claude.json = espia
    Guionista(cfg, claude=claude).crear([], [], "hoy", "mañana", radar="PATRON-XYZ 5,400,000 vistas")
    assert "PATRON-XYZ" in capturado["msg"] and "RADAR VIRAL" in capturado["msg"]
