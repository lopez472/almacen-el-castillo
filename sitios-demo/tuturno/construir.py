"""Arma TuTurno en un solo archivo: fuentes, librería QR e ícono incrustados."""
import base64, urllib.parse
from pathlib import Path
AQUI = Path(__file__).parent
f = (AQUI / "fuente.html").read_text(encoding="utf-8")
for peso in ("500", "600", "800"):
    datos = base64.b64encode((AQUI / "lib" / f"outfit-latin-{peso}-normal.woff2").read_bytes()).decode()
    f = f.replace("{{F" + peso + "}}", "data:font/woff2;base64," + datos)
for k, a in (("SERIF", "normal"), ("SERIFI", "italic")):
    f = f.replace("{{" + k + "}}", "data:font/woff2;base64," + base64.b64encode((AQUI / "lib" / f"instrument-serif-latin-400-{a}.woff2").read_bytes()).decode())
f = f.replace("{{QRLIB}}", (AQUI / "lib" / "qrcode.js").read_text(encoding="utf-8").replace("</script", "<\\/script"))
icono = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><rect width="120" height="120" rx="28" fill="#111"/>'
         '<g transform="translate(10 18) scale(.5) rotate(-8 100 80)"><path d="M30 34h140a12 12 0 0 1 12 12v20a16 16 0 0 0 0 32v20a12 12 0 0 1-12 12H30a12 12 0 0 1-12-12V98a16 16 0 0 0 0-32V46a12 12 0 0 1 12-12z" fill="#fff"/>'
         '<path d="M92 82l20 20 42-44" fill="none" stroke="#111" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/></g></svg>')
f = f.replace("{{ICONO_URL}}", urllib.parse.quote(icono))
FORMA = "M30 34h140a12 12 0 0 1 12 12v20a16 16 0 0 0 0 32v20a12 12 0 0 1-12 12H30a12 12 0 0 1-12-12V98a16 16 0 0 0 0-32V46a12 12 0 0 1 12-12z"
ficha = ('<svg viewBox="0 0 200 160" aria-hidden="true"><g transform="rotate(-8 100 80)">'
         f'<path d="{FORMA}" fill="rgba(0,0,0,.2)" transform="translate(10 12)"/><path d="{FORMA}" fill="#fff"/>'
         '<path d="M92 82l20 20 42-44" fill="none" stroke="#111" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/></g></svg>')
f = f.replace("{{FICHA_SPLASH}}", ficha)
for marca in ("{{F", "{{QRLIB", "{{ICONO", "{{FICHA", "{{SERIF"):
    assert marca not in f, marca
(AQUI / "index.html").write_text(f, encoding="utf-8")
pub = AQUI.parent / "publicar" / "tuturno"
pub.mkdir(parents=True, exist_ok=True)
(pub / "index.html").write_text(f, encoding="utf-8")
(pub / "netlify.toml").write_text('[build]\n  publish = "."\n', encoding="utf-8")
# PWA: manifiesto, íconos y service worker (cache para que abra rápido y sin señal)
import json
from PIL import Image
src = Image.open(AQUI.parent.parent / "descargas" / "tuturno-logo" / "tuturno-icono-app.png").convert("RGBA")
px = src.load()
for y in range(src.height):
    for x in range(src.width):
        r, g, b, a = px[x, y]
        if r > g + 40:  # rojo de la marca -> negro, conservando el degradado
            k = max(0, min(255, int((r - 150) * .35)))
            px[x, y] = (k, k, k, a)
for t in (192, 512):
    src.resize((t, t), Image.LANCZOS).save(pub / f"icono-{t}.png")
(pub / "manifest.webmanifest").write_text(json.dumps({
    "name": "TuTurno", "short_name": "TuTurno", "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#0b0b0b", "theme_color": "#0b0b0b", "lang": "es-CO",
    "icons": [{"src": f"icono-{t}.png", "sizes": f"{t}x{t}", "type": "image/png", "purpose": "any maskable"} for t in (192, 512)]
}, ensure_ascii=False, indent=1), encoding="utf-8")
version = base64.urlsafe_b64encode(__import__("hashlib").sha256(f.encode()).digest()[:6]).decode()
(pub / "sw.js").write_text(f"""const C='tuturno-{version}', A=['./','index.html','manifest.webmanifest','icono-192.png','icono-512.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(A)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
e.respondWith(fetch(e.request).then(r=>{{const k=r.clone();caches.open(C).then(c=>c.put(e.request,k));return r}}).catch(()=>caches.match(e.request).then(r=>r||caches.match('index.html'))))}});
""", encoding="utf-8")
(pub / "_headers").write_text("/*\n  X-Frame-Options: DENY\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: no-referrer\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n  Strict-Transport-Security: max-age=31536000\n", encoding="utf-8")
print("Listo: tuturno", len(f) // 1024, "KB")
