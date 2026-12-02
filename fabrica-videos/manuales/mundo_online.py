"""Video en vector plano para Mundo Online: la panadería invisible de don Ramiro."""
from .base import confeti, escena, persona, webi

AZUL, AMARILLO, OSCURO = "#2563eb", "#facc15", "#0b1220"
MARCA = {"nombre": "Mundo Online", "llamada_accion": "Escríbenos y te creamos tu página web profesional",
         "colores": {"primario": AZUL, "secundario": AMARILLO, "oscuro": OSCURO}}
LOGO = True
NOMBRES = {"ramiro": "Don Ramiro", "lupita": "Lupita", "webi": "Webi"}
VOCES = {
    "narrador": {"edge": "es-CO-GonzaloNeural"},
    "ramiro": {"edge": "es-VE-SebastianNeural", "edge_pitch": "-6Hz", "edge_rate": "-2%"},
    "lupita": {"edge": "es-CO-SalomeNeural", "edge_rate": "+6%"},
    "webi": {"edge": "es-US-AlonsoNeural", "edge_pitch": "+8Hz", "edge_rate": "+6%"},
}
TELEFONO = '<g transform="translate(30 400) rotate(-10)"><rect x="0" y="0" width="56" height="96" rx="12" fill="#111827"/><rect x="6" y="8" width="44" height="78" rx="6" fill="#60a5fa"/></g>'
PERSONAJES = {
    "ramiro": persona(piel="#c98b5a", pelo="#9ca3af", peinado="calvo", camisa="#3b6fb6", pantalon="#3f3f46",
                      delantal="#ffffff", bigote="#6b7280", gorra="#374151", panza=True),
    "lupita": persona(piel="#d9a07a", pelo="#2b1a12", peinado="cola", camisa="#ffc531", pantalon="#3557a3",
                      aretes="#e0336f", extra_mano=TELEFONO),
    "webi": webi(),
}

GUION = {
    "titulo": "La panadería invisible de don Ramiro",
    "texto_gancho": "¿Tu negocio no existe?",
    "escenas": [
        {"numero": 1, "proposito": "gancho", "texto_pantalla": "",
         "lineas": [{"hablante": "lupita", "voz": "lupita", "texto": "¡Busqué la panadería de don Ramiro en Google y no aparece!"}]},
        {"numero": 2, "proposito": "historia", "texto_pantalla": "",
         "lineas": [{"hablante": "ramiro", "voz": "ramiro", "texto": "¿Cómo que no aparezco? ¡Llevo treinta años en este barrio!"}]},
        {"numero": 3, "proposito": "problema", "texto_pantalla": "",
         "lineas": [{"hablante": "narrador", "voz": "narrador", "texto": "Mientras tanto, la panadería de enfrente salía primero y se llevaba todos los pedidos."}]},
        {"numero": 4, "proposito": "solucion", "texto_pantalla": "",
         "lineas": [{"hablante": "webi", "voz": "webi", "texto": "Tranquilo, don Ramiro. Con una página web lo encuentran, ven su menú y le piden por WhatsApp."}]},
        {"numero": 5, "proposito": "solucion", "texto_pantalla": "",
         "lineas": [{"hablante": "ramiro", "voz": "ramiro", "texto": "¡Ahora hasta me piden domicilios!"}]},
        {"numero": 6, "proposito": "cierre", "texto_pantalla": "",
         "lineas": [{"hablante": "narrador", "voz": "narrador", "texto": "¿Tu negocio también es invisible? En Mundo Online te creamos tu página web profesional. ¡Escríbenos!"}]},
    ],
}


def calle(fondo="#bfe3ff") -> str:
    edificios = "".join(f'<div class="abs" style="left:{x}px;top:{t}px;width:{w}px;height:{1100 - t}px;background:{c};border-radius:10px 10px 0 0">'
                        + "".join(f'<div class="abs" style="left:{20 + (k % 3) * (w // 3)}px;top:{30 + (k // 3) * 90}px;width:{w // 3 - 30}px;height:54px;background:rgba(255,255,255,.55);border-radius:6px"></div>' for k in range(9))
                        + '</div>' for x, t, w, c in ((-20, 420, 300, "#93c5fd"), (300, 520, 260, "#a5b4fc"), (580, 380, 280, "#7dd3fc"), (880, 480, 240, "#c4b5fd")))
    return f'''<div class="abs" style="inset:0;background:linear-gradient({fondo},#e0f2fe)"></div>
<div class="abs" style="left:780px;top:120px;width:170px;height:170px;border-radius:50%;background:#fde047"></div>
{edificios}<div class="abs" style="left:0;top:1100px;width:1080px;height:820px;background:#9ca3af"></div>
<div class="abs" style="left:0;top:1100px;width:1080px;height:60px;background:#d1d5db"></div>'''


def panaderia(clientes: int = 0) -> str:
    panes = "".join(f'<div class="abs" style="left:{90 + (k % 5) * 110}px;top:{300 + (k // 5) * 170}px;width:90px;height:56px;background:#d97706;border-radius:45px;box-shadow:inset 0 -12px 0 #b45309">'
                    f'<div style="margin:18px 20px;height:6px;background:#fcd34d;border-radius:3px"></div></div>' for k in range(10))
    return f'''<div class="abs" style="inset:0;background:#fff7ed"></div>
<div class="abs" style="left:0;top:0;width:1080px;height:150px;background:repeating-linear-gradient(90deg,#2563eb 0 90px,#fff 90px 180px)"></div>
<div class="abs" style="left:60px;top:250px;width:620px;height:430px;background:#fed7aa;border-radius:20px"></div>
<div class="abs" style="left:60px;top:392px;width:620px;height:14px;background:#c2410c"></div>
<div class="abs" style="left:60px;top:562px;width:620px;height:14px;background:#c2410c"></div>
{panes}
<div class="abs" style="left:740px;top:230px;width:280px;height:200px;background:#1e3a8a;border-radius:20px;color:#fff;font:900 40px/1.1 Inter;display:grid;place-items:center;text-align:center">PANADERÍA<br>DON RAMIRO</div>
<div class="abs" style="left:0;top:1010px;width:1080px;height:910px;background:#b45309"></div>
<div class="abs" style="left:0;top:1010px;width:1080px;height:40px;background:#92400e"></div>'''


def e1(d):
    css = """
.camara{animation:temblor .4s linear .2s 2 both}
[data-personaje="lupita"]{left:-40px;top:520px;width:600px;height:1050px;animation:saltito .6s ease-out .1s both}
[data-personaje="lupita"] .brazo-der{transform:rotate(-40deg)}
[data-personaje="lupita"] .brazo-izq{animation:manoCabezaI .35s ease-out .3s both}
.cel{left:430px;top:330px;width:520px;height:860px;background:#111827;border-radius:60px;padding:24px;transform:rotate(4deg);animation:subir .5s cubic-bezier(.2,1.3,.5,1) both}
.pant{width:100%;height:100%;background:#fff;border-radius:40px;padding:34px 26px;position:relative}
.barra{height:86px;border-radius:43px;border:4px solid #e5e7eb;display:flex;align-items:center;gap:12px;padding:0 20px;font:700 26px Inter;color:#111827;white-space:nowrap;overflow:hidden}
.lupa{width:34px;height:34px;border:6px solid #4285f4;border-radius:50%;position:relative;flex:none}
.cursor{display:inline-block;width:3px;height:34px;background:#111827;animation:aparecer .5s steps(1) infinite alternate}
.nada{margin-top:120px;text-align:center;font:900 44px/1.15 Inter;color:#111827;animation:pop .4s ease-out 1s both}
.nada small{display:block;font:700 28px Inter;color:#6b7280;margin-top:16px}
.cara{width:190px;height:190px;border-radius:50%;background:#e5e7eb;margin:0 auto 26px;position:relative}
.cara::before,.cara::after{content:"";position:absolute;top:66px;width:24px;height:24px;border-radius:50%;background:#6b7280}
.cara::before{left:52px}.cara::after{right:52px}
.cara i{position:absolute;left:55px;top:120px;width:80px;height:40px;border:8px solid #6b7280;border-bottom:0;border-radius:50px 50px 0 0}
.letra{display:inline-block;animation:aparecer .01s linear both}"""
    texto = "panadería don ramiro"
    letras = "".join(f'<span class="letra" style="animation-delay:{.15 + k * .035:.3f}s">{c if c != " " else "&nbsp;"}</span>' for k, c in enumerate(texto))
    return escena(css, f'''<div class="camara">{calle()}
<div class="abs cel"><div class="pant"><div class="barra"><span class="lupa"></span>{letras}<span class="cursor"></span></div>
<div class="nada"><div class="cara"><i></i></div>Sin resultados<small>No encontramos ese negocio</small></div></div></div>
<div data-personaje="lupita"></div></div>''', d)


def e2(d):
    css = """
.camara{animation:zoomLento {D}s ease-out both}
[data-personaje="ramiro"]{left:250px;top:420px;width:560px;height:980px}
[data-personaje="ramiro"] .brazo-izq{animation:brazoArriba 1.3s ease-in-out .2s both}
[data-personaje="ramiro"] .brazo-der{animation:brazoArribaD 1.3s ease-in-out .2s both}
[data-personaje="ramiro"] .cabeza{animation:negar .5s ease-in-out .3s 3}
.mostrador{left:0;top:1080px;width:1080px;height:300px;background:#7c2d12;border-top:24px solid #9a3412}
.harina{width:200px;height:200px;border-radius:50%;background:#fff}
.grito{left:110px;top:170px;font:900 130px Inter;color:#dc2626;text-shadow:6px 6px 0 #7f1d1d;animation:pop .35s ease-out .25s both}"""
    harina = "".join(f'<div class="abs harina" style="left:{260 + k * 160}px;top:1000px;animation:humo 1.2s ease-out {.2 + k * .1:.1f}s both"></div>' for k in range(4))
    return escena(css, f'<div class="camara">{panaderia()}<div data-personaje="ramiro"></div><div class="abs mostrador"></div>{harina}<div class="abs grito">¡¿QUÉ?!</div></div>', d)


def e3(d):
    css = """
.camara{animation:panIzq {D}s ease-in-out both}
.local{top:560px;width:470px;height:560px;border-radius:24px 24px 0 0}
.toldo{height:90px;border-radius:24px 24px 0 0}
.letrero{position:absolute;left:30px;right:30px;top:110px;height:90px;border-radius:14px;display:grid;place-items:center;font:900 38px Inter}
.puerta{position:absolute;left:150px;bottom:0;width:170px;height:250px;background:#1f2937;border-radius:16px 16px 0 0}
.cola{width:110px;height:200px;border-radius:55px 55px 16px 16px;animation:entrarIzq .6s ease-out both}
.cola::before{content:"";position:absolute;left:20px;top:-70px;width:70px;height:70px;border-radius:50%;background:#f1c27d}
.noti{left:80px;padding:18px 24px;background:#fff;border-radius:22px;font:900 30px Inter;color:#111827;box-shadow:0 10px 0 rgba(0,0,0,.12);display:flex;gap:14px;align-items:center;animation:bocadillo .35s ease-out both}
.noti b{width:44px;height:44px;border-radius:50%;background:#22c55e;display:grid;place-items:center;color:#fff}
.rodante{left:0;top:1030px;width:120px;height:120px;border-radius:50%;border:12px dashed #a16207;animation:rodar {D}s linear both}"""
    cola = "".join(f'<div class="abs cola" style="left:{40 + k * 105}px;top:{1130 - (k % 2) * 10}px;background:{c};animation-delay:{k * .2:.1f}s"></div>' for k, c in enumerate(["#ef4444", "#8b5cf6", "#10b981", "#f59e0b"]))
    notis = "".join(f'<div class="abs noti" style="top:{200 + k * 110}px;animation-delay:{.6 + k * .55:.2f}s"><b>✓</b>Nuevo pedido</div>' for k in range(4))
    return escena(css, f'''<div class="camara">{calle("#a5d8ff")}
<div class="abs local" style="left:40px;background:#fde68a"><div class="toldo" style="background:repeating-linear-gradient(90deg,#16a34a 0 60px,#fff 60px 120px)"></div><div class="letrero" style="background:#16a34a;color:#fff">PAN DE ENFRENTE</div><div class="puerta"></div></div>
<div class="abs local" style="left:570px;background:#e5e7eb;filter:grayscale(1)"><div class="toldo" style="background:repeating-linear-gradient(90deg,#2563eb 0 60px,#fff 60px 120px)"></div><div class="letrero" style="background:#1e3a8a;color:#fff">DON RAMIRO</div><div class="puerta"></div></div>
{cola}{notis}<div class="abs rodante"></div></div>''', d)


def e4(d):
    css = """
.fondo{inset:0;background:radial-gradient(circle at 60% 40%,#3b82f6,#1e3a8a)}
.rayos{left:-460px;top:-500px;width:2000px;height:2000px;background:repeating-conic-gradient(rgba(250,204,21,.13) 0 8deg,transparent 8deg 22deg);animation:girar 16s linear infinite}
[data-personaje="ramiro"]{left:-90px;top:640px;width:480px;height:840px}
[data-personaje="ramiro"] .cabeza{animation:cabeceo 1.6s ease-in-out infinite}
[data-personaje="webi"]{left:380px;top:250px;width:520px;height:910px;animation:subir .55s cubic-bezier(.2,1.4,.5,1) .2s both}
[data-personaje="webi"] .cuerpo{animation:flotar 1.8s ease-in-out .8s infinite}
[data-personaje="webi"] .brazo-der{animation:saludo .5s ease-in-out .7s 4}
.chispa{width:90px;height:90px;background:#facc15;clip-path:polygon(50% 0,60% 40%,100% 50%,60% 60%,50% 100%,40% 60%,0 50%,40% 40%)}
.web{left:560px;top:1050px;width:470px;padding:22px;background:#fff;border-radius:26px;box-shadow:0 14px 0 rgba(0,0,0,.18);animation:pop .45s ease-out 1.6s both}
.web h4{margin:0 0 12px;font:900 32px Inter;color:#1e3a8a}
.web p{margin:8px 0;font:700 26px Inter;color:#374151;display:flex;justify-content:space-between}
.web a{display:block;margin-top:14px;padding:14px;border-radius:14px;background:#25d366;color:#fff;font:900 26px Inter;text-align:center}"""
    chispas = "".join(f'<div class="abs chispa" style="left:{420 + k * 150}px;top:{230 + (k % 2) * 120}px;animation:chispa .8s ease-in-out {.2 + k * .15:.2f}s infinite"></div>' for k in range(4))
    return escena(css, f'''<div class="abs fondo"></div><div class="abs rayos"></div>{chispas}
<div data-personaje="webi"></div><div data-personaje="ramiro"></div>
<div class="abs web"><h4>Panadería Don Ramiro</h4><p><span>Pan de bono</span><b>$1.500</b></p><p><span>Torta casera</span><b>$25.000</b></p><a>Pedir por WhatsApp</a></div>''', d)


def e5(d):
    css = """
.camara{animation:zoomLento {D}s ease-out both}
[data-personaje="ramiro"]{left:200px;top:400px;width:580px;height:1015px;animation:saltito .8s ease-in-out .1s 2}
[data-personaje="ramiro"] .brazo-izq{animation:brazoArriba 1.4s ease-in-out .1s infinite}
[data-personaje="ramiro"] .brazo-der{animation:brazoArribaD 1.4s ease-in-out .1s infinite}
.noti{right:40px;padding:16px 22px;background:#fff;border-radius:20px;font:900 28px Inter;color:#111827;box-shadow:0 8px 0 rgba(0,0,0,.15);display:flex;gap:12px;align-items:center;animation:bocadillo .3s ease-out both}
.noti b{width:40px;height:40px;border-radius:50%;background:#2563eb;display:grid;place-items:center;color:#fff}
.moto{left:0;top:1120px;width:300px;height:200px;animation:cruzar 2.6s linear .4s both}"""
    notis = "".join(f'<div class="abs noti" style="top:{460 + k * 96}px;animation-delay:{.2 + k * .35:.2f}s"><b>✓</b>¡Domicilio!</div>' for k in range(5))
    moto = '<svg class="abs moto" viewBox="0 0 300 200"><circle cx="60" cy="150" r="42" fill="#111827"/><circle cx="240" cy="150" r="42" fill="#111827"/><circle cx="60" cy="150" r="16" fill="#9ca3af"/><circle cx="240" cy="150" r="16" fill="#9ca3af"/><path d="M60 150l60-60h80l40 60" stroke="#dc2626" stroke-width="18" fill="none" stroke-linecap="round"/><rect x="40" y="40" width="90" height="70" rx="10" fill="#facc15"/><circle cx="170" cy="40" r="26" fill="#2563eb"/></svg>'
    return escena(css, f'<div class="camara">{panaderia()}<div data-personaje="ramiro"></div>{notis}{moto}{confeti(36, semilla=5)}</div>', d)


def e6(d):
    css = """
.fondo{inset:0;background:linear-gradient(#2563eb,#0b1220)}
.anillo{left:140px;top:120px;width:800px;height:800px;border-radius:50%;border:26px dashed rgba(250,204,21,.6);animation:girar 12s linear infinite}
[data-personaje="webi"]{left:270px;top:110px;width:540px;height:945px;animation:pop .5s ease-out both}
[data-personaje="webi"] .brazo-der{animation:saludo .5s ease-in-out .5s infinite}
[data-personaje="webi"] .cuerpo{animation:flotar 2s ease-in-out infinite}
.titulo{left:0;width:1080px;top:1000px;text-align:center;color:#fff;font:900 84px/1.02 Inter;animation:subir .5s ease-out .3s both}
.titulo span{color:#facc15}
.boton{left:220px;top:1720px;width:640px;height:116px;border-radius:58px;background:#25d366;color:#fff;display:flex;align-items:center;justify-content:center;gap:18px;font:900 44px Inter;animation:pop .45s ease-out .8s both,latir 1.2s ease-in-out 1.4s infinite}"""
    wa = '<svg width="64" height="64" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm4.5 12.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.3c0-.1-.2-.2-.4-.3z"/></svg>'
    return escena(css, f'''<div class="abs fondo"></div><div class="abs anillo"></div><div data-personaje="webi"></div>
<div class="abs titulo">TU PÁGINA WEB<br><span>PROFESIONAL</span></div>
<div class="abs boton">{wa}Escríbenos</div>''', d)


ESCENAS = [e1, e2, e3, e4, e5, e6]

PUBLICACION = """# Mundo Online · La panadería invisible de don Ramiro

## Instagram / Facebook
Don Ramiro lleva 30 años haciendo el mejor pan del barrio… pero en Google no existía 😱🥖
Mientras tanto, la panadería de enfrente salía primero y se llevaba los pedidos.

Con una página web tus clientes te encuentran, ven tu menú y te escriben por WhatsApp. 📲
👉 En Mundo Online te creamos tu página web profesional. ¡Escríbenos!

¿Tu negocio aparece cuando te buscan en Google? Cuéntanos 👇

## TikTok
Su panadería tenía 30 años… y en Google no existía 😅 #MundoOnline #paginaweb

## Hashtags
#MundoOnline #paginaweb #paginasweb #emprendedores #negocios #marketingdigital #tiendaonline #colombia #pymes #emprendimiento
"""
