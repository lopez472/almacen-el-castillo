"""Video en vector plano para Tesauro Créditos."""
from .base import confeti, escena, persona

VERDE, ORO, OSCURO = "#0f5b46", "#f2b705", "#0a2f25"
MARCA = {"nombre": "Tesauro Créditos", "llamada_accion": "Escríbenos y recibe asesoría sin compromiso",
         "whatsapp": "", "sitio_web": "", "usuario_redes": "",
         "colores": {"primario": VERDE, "secundario": ORO, "oscuro": OSCURO}}
LOGO = False
NOMBRES = {"marta": "Marta", "asesor": "Andrés"}
VOCES = {"marta": {"edge": "es-CO-SalomeNeural", "edge_rate": "+4%"}}

PERSONAJES = {
    "marta": persona(piel="#e3a983", pelo="#4a2c1d", peinado="mono", camisa="#ef6b57", pantalon="#33415c",
                     delantal="#2a9d8f", aretes="#f2b705"),
    "asesor": persona(piel="#a8714a", pelo="#1f1a17", peinado="corto", camisa=VERDE, pantalon="#22303f",
                      audifonos="#1f2937"),
}

GUION = {
    "titulo": "A Marta se le dañó la nevera en diciembre",
    "texto_gancho": "¿Y ahora qué hago?",
    "escenas": [
        {"numero": 1, "proposito": "gancho", "texto_pantalla": "",
         "lineas": [{"hablante": "marta", "voz": "marta", "texto": "¡No puede ser! ¡Se me dañó la nevera justo en diciembre!"}]},
        {"numero": 2, "proposito": "problema", "texto_pantalla": "MONTAÑAS DE PAPELES",
         "lineas": [{"hablante": "narrador", "voz": "narrador", "texto": "Marta necesitaba plata para seguir vendiendo, pero en todas partes le pedían montañas de papeles."}]},
        {"numero": 3, "proposito": "problema", "texto_pantalla": "",
         "lineas": [{"hablante": "marta", "voz": "marta", "texto": "¡Y encima me tocaba esperar semanas!"}]},
        {"numero": 4, "proposito": "solucion", "texto_pantalla": "",
         "lineas": [{"hablante": "narrador", "voz": "narrador", "texto": "Entonces encontró Tesauro Créditos: asesoría personalizada y un trámite sencillo desde el celular."}]},
        {"numero": 5, "proposito": "solucion", "texto_pantalla": "",
         "lineas": [{"hablante": "marta", "voz": "marta", "texto": "¡Nevera nueva y la tienda llena otra vez!"}]},
        {"numero": 6, "proposito": "cierre", "texto_pantalla": "",
         "lineas": [{"hablante": "narrador", "voz": "narrador", "texto": "¿Necesitas un crédito? Escríbele a Tesauro Créditos y recibe asesoría sin compromiso."}]},
    ],
}


def tienda_fondo(con_nevera_rota: bool = True, nevera_nueva: bool = False) -> str:
    """Interior de tienda de barrio: pared, estantes con productos, mostrador y nevera."""
    estantes = ""
    colores = ["#ef4444", "#f59e0b", "#3b82f6", "#22c55e", "#a855f7", "#ec4899", "#14b8a6", "#f97316"]
    for fila, y in enumerate((260, 420, 580)):
        estantes += f'<div class="abs" style="left:60px;top:{y + 110}px;width:520px;height:18px;background:#8a5a3b;border-radius:6px"></div>'
        for k in range(7):
            c = colores[(k + fila * 3) % len(colores)]
            alto = 70 + (k * 17 + fila * 11) % 40
            estantes += (f'<div class="abs" style="left:{78 + k * 72}px;top:{y + 110 - alto}px;width:56px;height:{alto}px;'
                         f'background:{c};border-radius:8px 8px 4px 4px"><div style="margin:14px 8px;height:14px;background:rgba(255,255,255,.75);border-radius:4px"></div></div>')
    nevera = ""
    if con_nevera_rota or nevera_nueva:
        cuerpo = "#e8eef3" if nevera_nueva else "#c9d3da"
        nevera = f'''
<div class="abs" style="left:660px;top:330px;width:330px;height:760px;background:{cuerpo};border-radius:30px;box-shadow:inset -26px 0 0 rgba(0,0,0,.08)">
  <div class="abs" style="left:24px;top:24px;width:282px;height:330px;background:{'#bfe6ff' if nevera_nueva else '#9fb3c1'};border-radius:16px"></div>
  <div class="abs" style="left:24px;top:376px;width:282px;height:360px;background:{'#bfe6ff' if nevera_nueva else '#9fb3c1'};border-radius:16px"></div>
  <div class="abs" style="left:250px;top:150px;width:20px;height:120px;background:#5b6b77;border-radius:10px"></div>
  <div class="abs" style="left:250px;top:430px;width:20px;height:120px;background:#5b6b77;border-radius:10px"></div>
  {''.join(f'<div class="abs" style="left:{50 + j * 62}px;top:{70 if j % 2 else 90}px;width:44px;height:{110 if j % 2 else 90}px;background:{c};border-radius:12px"></div>' for j, c in enumerate(["#ef4444", "#22c55e", "#f59e0b", "#3b82f6"]))}
</div>'''
    return f'''
<div class="abs" style="inset:0;background:#fde7c8"></div>
<div class="abs" style="left:0;top:0;width:1080px;height:120px;background:repeating-linear-gradient(90deg,#ef6b57 0 90px,#fff 90px 180px)"></div>
<div class="abs" style="left:0;top:120px;width:1080px;height:26px;background:rgba(0,0,0,.08)"></div>
{estantes}{nevera}
<div class="abs" style="left:0;top:1090px;width:1080px;height:830px;background:#c98d5c"></div>
<div class="abs" style="left:0;top:1090px;width:1080px;height:30px;background:rgba(0,0,0,.12)"></div>
<div class="abs" style="left:0;top:1300px;width:1080px;height:4px;background:rgba(0,0,0,.1)"></div>'''


def e1(d):
    css = """
.camara{animation:temblor .5s linear 0.25s 2 both}
[data-personaje="marta"]{left:180px;top:460px;width:520px;height:910px;animation:saltito .7s ease-out .1s both}
[data-personaje="marta"] .brazo-izq{animation:manoCabezaI .35s ease-out .25s both}
[data-personaje="marta"] .brazo-der{animation:manoCabezaD .35s ease-out .25s both}
.humo{left:760px;top:250px;width:120px;height:120px;border-radius:50%;background:#6b7280}
.chispa{width:70px;height:70px;background:#facc15;clip-path:polygon(50% 0,62% 38%,100% 50%,62% 62%,50% 100%,38% 62%,0 50%,38% 38%)}
.excl{left:640px;top:200px;font:900 220px Inter;color:#ef4444;animation:pop .4s ease-out .3s both;text-shadow:8px 8px 0 #7f1d1d}"""
    humo = "".join(f'<div class="abs humo" style="left:{720 + k * 70}px;animation:humo 1.4s ease-out {k * .35:.2f}s infinite"></div>' for k in range(3))
    chispas = "".join(f'<div class="abs chispa" style="left:{700 + k * 90}px;top:{560 + (k % 2) * 140}px;animation:chispa .5s linear {k * .17:.2f}s infinite"></div>' for k in range(3))
    return escena(css, f'<div class="camara">{tienda_fondo()}{humo}{chispas}<div class="abs excl">!</div><div data-personaje="marta"></div></div>', d)


def e2(d):
    css = """
.camara{animation:zoomLento {D}s ease-in-out both}
.fondo{inset:0;background:linear-gradient(#dfe7ee,#c5d1db)}
.escritorio{left:90px;top:900px;width:900px;height:70px;background:#6b4f3a;border-radius:14px}
.pata{top:960px;width:40px;height:260px;background:#55402f}
.papel{width:300px;height:44px;background:#fff;border-radius:6px;box-shadow:0 6px 0 #d7dde3;animation:caer .45s cubic-bezier(.3,1.4,.6,1) both}
.papel i{display:block;margin:13px 20px;height:8px;width:62%;background:#cbd5e1;border-radius:4px}
.torre{left:540px;top:0;animation:negar 1.2s ease-in-out 1.6s infinite}
.reloj{left:120px;top:250px;width:200px;height:200px;border-radius:50%;background:#fff;border:16px solid #334155}
.aguja{left:92px;top:30px;width:8px;height:72px;background:#334155;transform-origin:4px 72px;animation:girar 1.2s linear infinite}
[data-personaje="marta"]{left:110px;top:760px;width:380px;height:665px}
[data-personaje="marta"] .cabeza{animation:cabeceo 1.4s ease-in-out infinite}
.gota{left:390px;top:880px;width:26px;height:38px;background:#60a5fa;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;animation:gota 1.1s ease-in infinite}"""
    papeles = "".join(f'<div class="abs papel" style="left:0;top:{850 - k * 46}px;animation-delay:{k * .16:.2f}s;transform-origin:center"><i></i></div>' for k in range(14))
    return escena(css, f'''<div class="camara"><div class="abs fondo"></div>
<div class="abs reloj"><div class="abs aguja"></div></div>
<div class="abs pata" style="left:150px"></div><div class="abs pata" style="left:890px"></div>
<div class="abs escritorio"></div>
<div class="abs torre">{papeles}</div>
<div data-personaje="marta"></div><div class="abs gota"></div></div>''', d)


def e3(d):
    css = """
.fondo{inset:0;background:#fef3c7}
.calendario{left:300px;top:200px;width:480px;height:520px;background:#fff;border-radius:24px;box-shadow:0 14px 0 #e5d9b5}
.calendario .tope{height:110px;background:#ef4444;border-radius:24px 24px 0 0}
.hoja{left:300px;top:310px;width:480px;height:410px;background:#fff;border-radius:0 0 24px 24px;display:flex;align-items:center;justify-content:center;font:900 220px Inter;color:#1f2937;transform-origin:50% 0;animation:volar .6s ease-in both}
@keyframes volar{to{transform:translate(500px,-400px) rotate(40deg);opacity:0}}
.caracol{left:0;top:1120px;width:220px;height:140px;animation:cruzar {D}s linear both}
[data-personaje="marta"]{left:300px;top:640px;width:480px;height:840px}
[data-personaje="marta"] .brazo-izq{animation:manoCabezaI .4s ease-out .2s both}
[data-personaje="marta"] .brazo-der{transform:rotate(-30deg)}
.piso{left:0;top:1260px;width:1080px;height:660px;background:#e9c98f}"""
    hojas = "".join(f'<div class="abs hoja" style="{"animation:none" if k == 0 else f"animation-delay:{(6 - k) * .35:.2f}s"}">{30 - k}</div>' for k in range(7))
    caracol = '<svg class="abs caracol" viewBox="0 0 220 140"><path d="M10 120h190q10 0 6 10H20q-14 0-10-10z" fill="#a3e635"/><circle cx="120" cy="70" r="56" fill="#f59e0b"/><path d="M120 70m-34 0a34 34 0 1 0 68 0a24 24 0 1 0-48 0a14 14 0 1 0 28 0" fill="none" stroke="#b45309" stroke-width="8"/><path d="M40 120q-10-60 10-70" stroke="#a3e635" stroke-width="12" stroke-linecap="round" fill="none"/><circle cx="50" cy="48" r="9" fill="#1f2937"/></svg>'
    return escena(css, f'''<div class="abs fondo"></div><div class="abs piso"></div>
<div class="abs calendario"><div class="tope"></div></div>{hojas}
<div data-personaje="marta"></div>{caracol}''', d)


def e4(d):
    css = """
.camara{animation:zoomOut 1.2s ease-out both}
.fondo{inset:0;background:radial-gradient(circle at 50% 35%,#1a7a5f,#0a2f25)}
.rayos{left:-460px;top:-500px;width:2000px;height:2000px;background:repeating-conic-gradient(rgba(242,183,5,.12) 0 8deg,transparent 8deg 22deg);animation:girar 18s linear infinite}
.cel{left:330px;top:150px;width:520px;height:960px;background:#111827;border-radius:64px;padding:26px;animation:subir .6s cubic-bezier(.2,1.3,.5,1) both}
.pant{width:100%;height:100%;background:#f1f5f9;border-radius:42px;overflow:hidden;position:relative}
.cab{height:140px;background:#0f5b46;color:#fff;display:flex;align-items:center;gap:18px;padding:0 28px;font:900 34px Inter}
.ava{width:76px;height:76px;border-radius:50%;background:#f2b705;display:grid;place-items:center;color:#0a2f25;font:900 40px Inter}
.burb{margin:22px 26px 0;padding:20px 24px;border-radius:26px;font:700 30px/1.25 Inter;max-width:82%;animation:bocadillo .4s ease-out both}
.ella{background:#fff;color:#111827;border-top-left-radius:6px}
.yo{background:#d9fdd3;color:#111827;margin-left:auto;border-top-right-radius:6px}
.check{display:flex;align-items:center;gap:14px;margin:20px 30px 0;font:900 31px Inter;color:#0a2f25;animation:pop .4s ease-out both}
.check b{width:52px;height:52px;border-radius:50%;background:#16a34a;color:#fff;display:grid;place-items:center;font-size:32px}
[data-personaje="asesor"]{left:-30px;top:720px;width:400px;height:700px;animation:entrarIzq .6s ease-out .3s both}
[data-personaje="asesor"] .brazo-der{animation:saludo .5s ease-in-out .9s infinite}
.moneda{width:110px;height:110px;border-radius:50%;background:#f2b705;box-shadow:inset -12px -12px 0 #c99500;display:grid;place-items:center;font:900 54px Inter;color:#7a5a00;animation:flotar 1.6s ease-in-out infinite}"""
    return escena(css, f'''<div class="camara"><div class="abs fondo"></div><div class="abs rayos"></div>
<div class="abs moneda" style="left:880px;top:220px"></div><div class="abs moneda" style="left:90px;top:330px;animation-delay:.5s"></div>
<div class="abs cel"><div class="pant">
  <div class="cab"><div class="ava">T</div>Tesauro Créditos</div>
  <div class="burb ella" style="animation-delay:.7s">¡Hola Marta! ¿En qué te podemos ayudar?</div>
  <div class="burb yo" style="animation-delay:1.4s">Necesito un crédito para mi tienda</div>
  <div class="check" style="animation-delay:2.1s"><b>✓</b>Asesoría personalizada</div>
  <div class="check" style="animation-delay:2.7s"><b>✓</b>Trámite sencillo</div>
  <div class="check" style="animation-delay:3.3s"><b>✓</b>Desde tu celular</div>
</div></div>
<div data-personaje="asesor"></div></div>''', d)


def e5(d):
    css = """
.camara{animation:zoomLento {D}s ease-out both}
[data-personaje="marta"]{left:120px;top:470px;width:520px;height:910px;animation:saltito .8s ease-in-out .2s 3}
[data-personaje="marta"] .brazo-izq{animation:brazoArriba 1.6s ease-in-out .2s infinite}
[data-personaje="marta"] .brazo-der{animation:brazoArribaD 1.6s ease-in-out .2s infinite}
.brillo{width:80px;height:80px;background:#fff;clip-path:polygon(50% 0,60% 40%,100% 50%,60% 60%,50% 100%,40% 60%,0 50%,40% 40%)}
.cliente{width:150px;height:260px;border-radius:75px 75px 20px 20px;animation:entrarDer .7s ease-out both}
.cliente::before{content:"";position:absolute;left:30px;top:-80px;width:90px;height:90px;border-radius:50%;background:inherit;filter:brightness(1.15)}
.sello{left:640px;top:180px;padding:16px 26px;background:#16a34a;color:#fff;font:900 46px Inter;border-radius:16px;transform:rotate(-8deg);animation:pop .4s ease-out 1s both}"""
    brillos = "".join(f'<div class="abs brillo" style="left:{690 + (k * 97) % 260}px;top:{360 + (k * 151) % 640}px;animation:chispa 1s ease-in-out {k * .2:.1f}s infinite"></div>' for k in range(6))
    clientes = "".join(f'<div class="abs cliente" style="left:{560 + k * 150}px;top:{1000 + (k % 2) * 30}px;background:{c};animation-delay:{.4 + k * .25:.2f}s"></div>' for k, c in enumerate(["#3b82f6", "#a855f7", "#f97316"]))
    return escena(css, f'<div class="camara">{tienda_fondo(False, True)}{brillos}{clientes}<div class="abs sello">¡VENDIENDO!</div><div data-personaje="marta"></div>{confeti(36, semilla=11)}</div>', d)


def e6(d):
    css = """
.fondo{inset:0;background:linear-gradient(#0f5b46,#0a2f25)}
.rayos{left:-460px;top:-300px;width:2000px;height:2000px;background:repeating-conic-gradient(rgba(242,183,5,.10) 0 8deg,transparent 8deg 22deg);animation:girar 20s linear infinite}
.moneda{left:290px;top:170px;width:500px;height:500px;border-radius:50%;background:#f2b705;box-shadow:inset -34px -34px 0 #c99500,0 30px 0 rgba(0,0,0,.25);display:grid;place-items:center;font:900 300px Inter;color:#7a5a00;animation:pop .6s ease-out both,flotar 2s ease-in-out .6s infinite}
.nombre{left:0;width:1080px;top:740px;text-align:center;font:900 112px/1 Inter;color:#fff;letter-spacing:-2px;animation:subir .5s ease-out .3s both}
.nombre span{color:#f2b705;display:block}
.boton{left:190px;top:1020px;width:700px;height:120px;border-radius:60px;background:#25d366;color:#fff;display:flex;align-items:center;justify-content:center;gap:20px;font:900 46px Inter;animation:pop .5s ease-out .8s both,latir 1.2s ease-in-out 1.4s infinite}
.legal{left:0;width:1080px;top:1800px;text-align:center;color:#cfe7dd;font:700 30px Inter}"""
    wa = '<svg width="70" height="70" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm4.5 12.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.3c0-.1-.2-.2-.4-.3z"/></svg>'
    return escena(css, f'''<div class="abs fondo"></div><div class="abs rayos"></div>
<div class="abs moneda">T</div>
<div class="abs nombre">TESAURO<span>CRÉDITOS</span></div>
<div class="abs boton">{wa}Escríbenos</div>
<div class="abs legal">Crédito sujeto a estudio y aprobación.</div>''', d)


ESCENAS = [e1, e2, e3, e4, e5, e6]

PUBLICACION = """# Tesauro Créditos · A Marta se le dañó la nevera en diciembre

## Instagram / Facebook
¿Te ha pasado que justo cuando más vendes, algo se daña? 😩❄️
A Marta le pasó con la nevera de su tienda en plena temporada.
En Tesauro Créditos te asesoramos paso a paso, con un trámite sencillo desde tu celular. 📲

👉 Escríbenos y recibe asesoría sin compromiso.
¿Qué harías tú si se te daña algo en tu negocio? Te leemos 👇

*Crédito sujeto a estudio y aprobación.*

## TikTok
Se le dañó la nevera en diciembre 😱 y así lo resolvió #TesauroCreditos #emprendedores

## Hashtags
#TesauroCreditos #creditos #emprendedores #tiendadebarrio #negocios #colombia #emprender #finanzaspersonales #pymes #diciembre
"""
