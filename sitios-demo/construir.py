"""Arma las dos tiendas desde una sola plantilla (estilo Almacén El Castillo, blanco y negro).

  plantilla/tienda.html   diseño y funciones comunes
  plantilla/ropa.js       datos de Alma Urbana (productos, contacto, reseñas)
  plantilla/motos.js      datos de Torque Moto

Genera ropa/index.html y motos/index.html (vista previa) y publicar/<tienda>/index.html
(sitio completo listo para Netlify u otro hosting).   Uso: python3 construir.py
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "asistente"))
import conocimiento  # noqa: E402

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
ASIS = AQUI / "asistente"
WIDGET = (ASIS / "asistente.js").read_text(encoding="utf-8")
EXTRAER = """
const TIENDA_JS = require("fs").readFileSync(process.argv[1], "utf8");
const T = new Function(TIENDA_JS + "; return TIENDA;")();
console.log(JSON.stringify({
  motos: T.motos ? Object.values(T.motos).flat() : null,
  productos: T.productos.map(p => ({id: p.id, nombre: p.nombre, precio: p.oferta || p.precio, antes: p.oferta ? p.precio : null,
    desc: p.desc, opciones: p.opciones || null, universal: T.motos ? !!p.universal : null, motos: p.motos || null,
    claves: [p.cat, p.tipo].join(" ")}))
}));
"""


def con_asistente(html: str, datos: dict) -> str:
    """Agrega el asistente de dudas al final de la página."""
    config = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    bloque = f"<script>window.ASISTENTE = {config};</script>\n<script>\n{WIDGET}\n</script>\n"
    i = html.rfind("</body>")
    return html[:i] + bloque + html[i:] if i >= 0 else html + bloque


def carpeta_netlify(destino: Path, datos: dict) -> None:
    """Deja junto a index.html la función de IA (Netlify) con el conocimiento de la tienda."""
    fn = destino / "netlify" / "functions"
    fn.mkdir(parents=True, exist_ok=True)
    shutil.copy(ASIS / "netlify" / "functions" / "asistente.mjs", fn / "asistente.mjs")
    saber = {k: datos.get(k) for k in ("nombre", "descripcion", "whatsapp", "faq", "productos")}
    (fn / "conocimiento.mjs").write_text("export default " + json.dumps(saber, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    shutil.copy(ASIS / "package.json", destino / "package.json")
    shutil.copy(ASIS / "netlify.toml", destino / "netlify.toml")

for nombre, t in TIENDAS.items():
    datos = (P / t["datos"]).read_text(encoding="utf-8")
    marca, archivo = t["dibujos"]
    datos = datos.replace(marca, (P / archivo).read_text(encoding="utf-8"))
    html = (plantilla.replace("{{TITULO}}", t["titulo"]).replace("{{DESCRIPCION}}", t["descripcion"])
            .replace("{{JSONLD}}", json.dumps(t["ld"], ensure_ascii=False))
            .replace("/*__TIENDA__*/", datos))
    tmp = AQUI / "plantilla" / f".{nombre}.tmp.js"
    tmp.write_text(datos, encoding="utf-8")
    extra = json.loads(subprocess.run(["node", "-e", EXTRAER, str(tmp)], capture_output=True, text=True, check=True).stdout)
    tmp.unlink()
    saber = dict(conocimiento.ALMA if nombre == "ropa" else conocimiento.TORQUE)
    saber["productos"] = extra["productos"]
    if extra["motos"]:
        saber["motos"] = extra["motos"]
    html = con_asistente(html, saber)
    (AQUI / nombre / "index.html").write_text(html, encoding="utf-8")
    corte = html.index("</style>") + len("</style>")
    cabeza = html[:corte].replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    destino = AQUI / "publicar" / nombre / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(BASE.replace("{cabeza}", cabeza.strip()).replace("{cuerpo}", html[corte:].strip()), encoding="utf-8")
    carpeta_netlify(destino.parent, saber)
    print("Listo:", nombre)

# Barbería: la página ya existe (barberia/fuente.html); solo se le agrega el asistente.
fuente = (AQUI / "barberia" / "fuente.html").read_text(encoding="utf-8")
saber = dict(conocimiento.BARBERIA)
html = con_asistente(fuente, saber)
(AQUI / "barberia" / "index.html").write_text(html, encoding="utf-8")
destino = AQUI / "publicar" / "barberia" / "index.html"
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text("<!doctype html>\n<html lang=\"es-CO\">\n<head>\n<meta charset=\"utf-8\">\n"
                   "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
                   "<style>body{margin:0}[hidden]{display:none!important}</style>\n</head>\n<body>\n"
                   + html + "\n</body>\n</html>\n", encoding="utf-8")
carpeta_netlify(destino.parent, saber)
print("Listo: barberia")

# Alma Urbana · Colección Calle: página propia (coleccion/fuente.html) con sus productos.
import re  # noqa: E402

fuente = (AQUI / "coleccion" / "fuente.html").read_text(encoding="utf-8")
datos = json.loads(re.search(r'<script type="application/json" id="datos">(.*?)</script>', fuente, re.S).group(1))
saber = dict(conocimiento.ALMA)
saber["productos"] = [{"id": p["id"], "nombre": p["nombre"], "precio": p.get("oferta") or p["precio"],
                       "antes": p["precio"] if p.get("oferta") else None, "desc": p["desc"],
                       "opciones": {"titulo": "Talla", "valores": p["tallas"]} if len(p["tallas"]) > 1 else None,
                       "universal": None, "motos": None,
                       "claves": " ".join([p["cat"], p["tipo"], *p["colores"]]).lower()} for p in datos]
html = con_asistente(fuente, saber)
(AQUI / "coleccion" / "index.html").write_text(html, encoding="utf-8")
destino = AQUI / "publicar" / "coleccion" / "index.html"
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text("<!doctype html>\n<html lang=\"es-CO\">\n<head>\n<meta charset=\"utf-8\">\n"
                   "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
                   "</head>\n<body>\n" + html + "\n</body>\n</html>\n", encoding="utf-8")
carpeta_netlify(destino.parent, saber)
print("Listo: coleccion")

# Mordisco (comidas rápidas): página propia con su asistente.
fuente = (AQUI / "rapidas" / "fuente.html").read_text(encoding="utf-8")
saber = dict(conocimiento.MORDISCO)
html = con_asistente(fuente, saber)
(AQUI / "rapidas" / "index.html").write_text(html, encoding="utf-8")
destino = AQUI / "publicar" / "rapidas" / "index.html"
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text(html, encoding="utf-8")
carpeta_netlify(destino.parent, saber)
print("Listo: rapidas")

# Tom & Jerry comida rápida: misma base de Mordisco con su logo incrustado.
import base64 as _b64
fuente = (AQUI / "tomjerry" / "fuente.html").read_text(encoding="utf-8")
for f in (AQUI / "tomjerry" / "medios").iterdir():
    fuente = fuente.replace("{{" + f.name + "}}", "data:image/webp;base64," + _b64.b64encode(f.read_bytes()).decode())
assert "{{" not in fuente.replace("{{THREE}}", "")
fuente = fuente.replace("{{THREE}}", (AQUI / "concierto" / "lib" / "three-0.149.0.min.js").read_text(encoding="utf-8").replace("</script", "<\\/script"))
saber = dict(conocimiento.TOMJERRY)
html = con_asistente(fuente, saber)
(AQUI / "tomjerry" / "index.html").write_text(html, encoding="utf-8")
destino = AQUI / "publicar" / "tomjerry" / "index.html"
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text(html, encoding="utf-8")
carpeta_netlify(destino.parent, saber)
print("Listo: tomjerry")

# Sal Pimienta: la misma página de Tom & Jerry con su logo y un menú de ejemplo.
fuente = (AQUI / "salpimienta" / "fuente.html").read_text(encoding="utf-8")
for f in (AQUI / "salpimienta" / "medios").iterdir():
    fuente = fuente.replace("{{" + f.name + "}}", "data:image/webp;base64," + _b64.b64encode(f.read_bytes()).decode())
assert "{{" not in fuente.replace("{{THREE}}", "")
fuente = fuente.replace("{{THREE}}", (AQUI / "concierto" / "lib" / "three-0.149.0.min.js").read_text(encoding="utf-8").replace("</script", "<\\/script"))
saber = dict(conocimiento.SALPIMIENTA)
html = con_asistente(fuente, saber)
(AQUI / "salpimienta" / "index.html").write_text(html, encoding="utf-8")
destino = AQUI / "publicar" / "salpimienta" / "index.html"
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text(html, encoding="utf-8")
carpeta_netlify(destino.parent, saber)
print("Listo: salpimienta")

# Perry el Ornitorrinco: ejemplo de venta de perros con mascota propia y perro en 3D.
fuente = (AQUI / "perry" / "fuente.html").read_text(encoding="utf-8")
for f in (AQUI / "perry" / "medios").iterdir():
    fuente = fuente.replace("{{" + f.name + "}}", "data:image/webp;base64," + _b64.b64encode(f.read_bytes()).decode())
assert "{{" not in fuente.replace("{{THREE}}", "")
fuente = fuente.replace("{{THREE}}", (AQUI / "concierto" / "lib" / "three-0.149.0.min.js").read_text(encoding="utf-8").replace("</script", "<\\/script"))
saber = dict(conocimiento.PERRY)
html = con_asistente(fuente, saber)
(AQUI / "perry" / "index.html").write_text(html, encoding="utf-8")
destino = AQUI / "publicar" / "perry" / "index.html"
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text(html, encoding="utf-8")
carpeta_netlify(destino.parent, saber)
print("Listo: perry")

# Eclipse Tour (estadio 3D): página de prueba con three.js incrustado.
fuente = (AQUI / "concierto" / "fuente.html").read_text(encoding="utf-8")
three = (AQUI / "concierto" / "lib" / "three-0.149.0.min.js").read_text(encoding="utf-8").replace("</script", "<\\/script")
html = fuente.replace("{{THREE}}", three)
(AQUI / "concierto" / "index.html").write_text(html, encoding="utf-8")
destino = AQUI / "publicar" / "concierto" / "index.html"
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text(html, encoding="utf-8")
print("Listo: concierto")

# Mundo Online: página propia (mundo/fuente.html) con sus imágenes y videos incrustados.
import base64  # noqa: E402

TIPOS_MEDIO = {".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png", ".mp4": "video/mp4"}
fuente = (AQUI / "mundo" / "fuente.html").read_text(encoding="utf-8")
for archivo in sorted((AQUI / "mundo" / "medios").iterdir()):
    marca = "{{" + archivo.name + "}}"
    if marca in fuente:
        datos_b64 = base64.b64encode(archivo.read_bytes()).decode()
        fuente = fuente.replace(marca, f"data:{TIPOS_MEDIO[archivo.suffix]};base64,{datos_b64}")
assert "{{" not in fuente, "falta un archivo en mundo/medios"
(AQUI / "mundo" / "index.html").write_text(fuente, encoding="utf-8")
destino = AQUI / "publicar" / "mundo" / "index.html"
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text(fuente, encoding="utf-8")
print("Listo: mundo")
