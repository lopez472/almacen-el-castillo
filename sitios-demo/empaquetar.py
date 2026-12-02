"""Convierte cada tienda en un sitio listo para publicar (Netlify, hosting, GitHub Pages).

Los archivos de cada carpeta están escritos como contenido de página; este script les pone la
estructura HTML completa (doctype, idioma, viewport y estilos base) y los deja en publicar/.
Uso: python3 empaquetar.py
"""
from pathlib import Path

AQUI = Path(__file__).parent
BASE = """<!doctype html>
<html lang="es-CO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>html{-webkit-text-size-adjust:100%}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>
{cabeza}
</head>
<body>
{cuerpo}
</body>
</html>
"""

for tienda in ("ropa", "motos"):
    texto = (AQUI / tienda / "index.html").read_text(encoding="utf-8")
    corte = texto.index("</style>") + len("</style>")
    cabeza, cuerpo = texto[:corte], texto[corte:]
    cabeza = cabeza.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    destino = AQUI / "publicar" / tienda / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(BASE.replace("{cabeza}", cabeza.strip()).replace("{cuerpo}", cuerpo.strip()),
                       encoding="utf-8")
    print("Listo:", destino)
