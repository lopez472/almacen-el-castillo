"""Arma las dos tiendas desde una sola plantilla (estilo Almacén El Castillo, blanco y negro).

  plantilla/tienda.html   diseño y funciones comunes
  plantilla/ropa.js       datos de Alma Urbana (productos, contacto, reseñas)
  plantilla/motos.js      datos de Torque Moto

Genera ropa/index.html y motos/index.html (vista previa) y publicar/<tienda>/index.html
(sitio completo listo para Netlify u otro hosting).   Uso: python3 construir.py
"""
import json
from pathlib import Path

AQUI = Path(__file__).parent
P = AQUI / "plantilla"
TIENDAS = {
    "ropa": {"datos": "ropa.js", "dibujos": ("/*PRENDA*/", "_prenda.js"),
             "titulo": "Alma Urbana · Ropa urbana con envío a toda Colombia",
             "descripcion": "Ropa urbana para mujer y hombre: jeans, vestidos, buzos, tenis y accesorios. Envíos a toda Colombia, pago contraentrega y pedido por WhatsApp.",
             "ld": {"@context": "https://schema.org", "@type": "ClothingStore", "name": "Alma Urbana",
                    "telephone": "+57 300 555 0123", "priceRange": "$$", "currenciesAccepted": "COP",
                    "address": {"@type": "PostalAddress", "streetAddress": "Calle 10 # 43-25, local 104",
                                "addressLocality": "Medellín", "addressRegion": "Antioquia", "addressCountry": "CO"}}},
    "motos": {"datos": "motos.js", "dibujos": ("/*PIEZA*/", "_pieza.js"),
              "titulo": "Torque Moto · Cascos, protección y accesorios para tu moto",
              "descripcion": "Cascos certificados, chaquetas, guantes, intercomunicadores, luces y repuestos. Busca por tu moto, instalación gratis y envíos a toda Colombia.",
              "ld": {"@context": "https://schema.org", "@type": "AutoPartsStore", "name": "Torque Moto Accesorios",
                     "telephone": "+57 310 555 0145", "priceRange": "$$", "currenciesAccepted": "COP",
                     "address": {"@type": "PostalAddress", "streetAddress": "Carrera 30 # 12-40",
                                 "addressLocality": "Bogotá", "addressRegion": "Cundinamarca", "addressCountry": "CO"}}},
}
BASE = """<!doctype html>
<html lang="es-CO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{cabeza}
</head>
<body>
{cuerpo}
</body>
</html>
"""
plantilla = (P / "tienda.html").read_text(encoding="utf-8")
for nombre, t in TIENDAS.items():
    datos = (P / t["datos"]).read_text(encoding="utf-8")
    marca, archivo = t["dibujos"]
    datos = datos.replace(marca, (P / archivo).read_text(encoding="utf-8"))
    html = (plantilla.replace("{{TITULO}}", t["titulo"]).replace("{{DESCRIPCION}}", t["descripcion"])
            .replace("{{JSONLD}}", json.dumps(t["ld"], ensure_ascii=False))
            .replace("/*__TIENDA__*/", datos))
    (AQUI / nombre / "index.html").write_text(html, encoding="utf-8")
    corte = html.index("</style>") + len("</style>")
    cabeza = html[:corte].replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    destino = AQUI / "publicar" / nombre / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(BASE.replace("{cabeza}", cabeza.strip()).replace("{cuerpo}", html[corte:].strip()), encoding="utf-8")
    print("Listo:", nombre)
