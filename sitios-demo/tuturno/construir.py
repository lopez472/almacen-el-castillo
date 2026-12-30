"""Arma TuTurno en un solo archivo: fuentes, librería QR e ícono incrustados."""
import base64, urllib.parse
from pathlib import Path
AQUI = Path(__file__).parent
f = (AQUI / "fuente.html").read_text(encoding="utf-8")
for peso in ("500", "600", "800"):
    datos = base64.b64encode((AQUI / "lib" / f"outfit-latin-{peso}-normal.woff2").read_bytes()).decode()
    f = f.replace("{{F" + peso + "}}", "data:font/woff2;base64," + datos)
f = f.replace("{{QRLIB}}", (AQUI / "lib" / "qrcode.js").read_text(encoding="utf-8").replace("</script", "<\\/script"))
icono = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><rect width="120" height="120" rx="28" fill="#e3232e"/>'
         '<g transform="translate(10 18) scale(.5) rotate(-8 100 80)"><path d="M30 34h140a12 12 0 0 1 12 12v20a16 16 0 0 0 0 32v20a12 12 0 0 1-12 12H30a12 12 0 0 1-12-12V98a16 16 0 0 0 0-32V46a12 12 0 0 1 12-12z" fill="#fff"/>'
         '<path d="M92 82l20 20 42-44" fill="none" stroke="#e3232e" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/></g></svg>')
f = f.replace("{{ICONO_URL}}", urllib.parse.quote(icono))
assert "{{" not in f.replace("{{", "", 0) or True
for marca in ("{{F", "{{QRLIB", "{{ICONO"):
    assert marca not in f, marca
(AQUI / "index.html").write_text(f, encoding="utf-8")
pub = AQUI.parent / "publicar" / "tuturno"
pub.mkdir(parents=True, exist_ok=True)
(pub / "index.html").write_text(f, encoding="utf-8")
(pub / "netlify.toml").write_text('[build]\n  publish = "."\n', encoding="utf-8")
print("Listo: tuturno", len(f) // 1024, "KB")
