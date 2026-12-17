"""Video en vector plano para Tesauro Créditos (créditos para celulares)."""
from .base import confeti, escena, persona

VERDE, ORO, OSCURO = "#0f5b46", "#f2b705", "#0a2f25"
MARCA = {"nombre": "Tesauro Créditos", "llamada_accion": "Estrena celular a cuotas. ¡Escríbenos!",
         "whatsapp": "", "sitio_web": "", "usuario_redes": "",
         "colores": {"primario": VERDE, "secundario": ORO, "oscuro": OSCURO}}
LOGO = False
NOMBRES = {"marta": "Marta", "asesor": "Andrés"}
VOCES = {"marta": {"edge": "es-CO-SalomeNeural", "edge_rate": "+4%"}}

PERSONAJES = {
    "marta": persona(piel="#e3a983", pelo="#4a2c1d", peinado="mono", camisa="#ef6b57", pantalon="#33415c",
                     aretes="#f2b705"),
    "asesor": persona(piel="#a8714a", pelo="#1f1a17", peinado="corto", camisa=VERDE, pantalon="#22303f",
                      audifonos="#1f2937"),
}

GUION = {
    "titulo": "A Marta se le rompió el celular con el que vende",
    "texto_gancho": "¿Y ahora con qué vendo?",
    "escenas": [
        {"numero": 1, "proposito": "gancho", "texto_pantalla": "",
         "lineas": [{"hablante": "marta", "voz": "marta", "texto": "¡Nooo! ¡Se me rompió el celular!"}]},
        {"numero": 2, "proposito": "problema", "texto_pantalla": "",
         "lineas": [{"hablante": "narrador", "voz": "narrador", "texto": "Marta vendía todo por WhatsApp, pero no tenía cómo pagar un celular nuevo de contado."}]},
        {"numero": 3, "proposito": "problema", "texto_pantalla": "",
         "lineas": [{"hablante": "marta", "voz": "marta", "texto": "¡Y sin celular no me llegan los pedidos!"}]},
        {"numero": 4, "proposito": "solucion", "texto_pantalla": "",
         "lineas": [{"hablante": "narrador", "voz": "narrador", "texto": "Entonces descubrió Tesauro Créditos: estrena celular y págalo a cuotas, con asesoría personalizada."}]},
        {"numero": 5, "proposito": "solucion", "texto_pantalla": "",
         "lineas": [{"hablante": "marta", "voz": "marta", "texto": "¡Celular nuevo y los pedidos llegando otra vez!"}]},
        {"numero": 6, "proposito": "cierre", "texto_pantalla": "",
         "lineas": [{"hablante": "narrador", "voz": "narrador", "texto": "¿Quieres estrenar celular? Escríbele a Tesauro Créditos y recibe asesoría sin compromiso."}]},
    ],
}

WA = ('<svg width="70" height="70" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm4.5 12.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.3c0-.1-.2-.2-.4-.3z"/></svg>')


def celular(ancho: int, pantalla: str = "#60a5fa", roto: bool = False, contenido: str = "") -> str:
    """Celular plano (alto = 2 x ancho). Con roto=True la pantalla aparece quebrada."""
    alto = ancho * 2
    grietas = ('<svg style="position:absolute;inset:0;width:100%;height:100%" viewBox="0 0 100 200" preserveAspectRatio="none">'
               '<path d="M58 70 L30 20 M58 70 L90 40 M58 70 L20 110 M58 70 L80 150 M58 70 L45 190 M30 20 L10 10 '
               'M20 110 L4 130 M80 150 L96 180" stroke="#fff" stroke-width="1.6" fill="none"/>'
               '<circle cx="58" cy="70" r="6" fill="none" stroke="#fff" stroke-width="1.4"/></svg>') if roto else ""
    fondo = "#1f2937" if roto else pantalla
    return (f'<div style="width:{ancho}px;height:{alto}px;background:#111827;border-radius:{ancho // 7}px;'
            f'padding:{ancho // 18}px;position:relative">'
            f'<div style="width:100%;height:100%;background:{fondo};border-radius:{ancho // 10}px;position:relative;'
            f'overflow:hidden">{contenido}{grietas}</div>'
            f'<div style="position:absolute;left:50%;top:{ancho // 30}px;width:{ancho // 4}px;height:{ancho // 25}px;'
            f'margin-left:-{ancho // 8}px;background:#000;border-radius:9px"></div></div>')


def tienda_fondo() -> str:
    """Local de Marta: pared, estantes con productos y piso."""
    estantes = ""
    colores = ["#ef4444", "#f59e0b", "#3b82f6", "#22c55e", "#a855f7", "#ec4899", "#14b8a6", "#f97316"]
    for fila, y in enumerate((260, 420, 580)):
        estantes += f'<div class="abs" style="left:60px;top:{y + 110}px;width:960px;height:18px;background:#8a5a3b;border-radius:6px"></div>'
        for k in range(13):
            c = colores[(k + fila * 3) % len(colores)]
            alto = 70 + (k * 17 + fila * 11) % 40
            estantes += (f'<div class="abs" style="left:{78 + k * 72}px;top:{y + 110 - alto}px;width:56px;height:{alto}px;'
                         f'background:{c};border-radius:8px 8px 4px 4px"><div style="margin:14px 8px;height:14px;'
                         f'background:rgba(255,255,255,.75);border-radius:4px"></div></div>')
    return f'''
<div class="abs" style="inset:0;background:#fde7c8"></div>
<div class="abs" style="left:0;top:0;width:1080px;height:120px;background:repeating-linear-gradient(90deg,#ef6b57 0 90px,#fff 90px 180px)"></div>
<div class="abs" style="left:0;top:120px;width:1080px;height:26px;background:rgba(0,0,0,.08)"></div>
{estantes}
<div class="abs" style="left:0;top:1090px;width:1080px;height:830px;background:#c98d5c"></div>
<div class="abs" style="left:0;top:1090px;width:1080px;height:30px;background:rgba(0,0,0,.12)"></div>'''


def e1(d):
    css = """
.camara{animation:temblor .45s linear .7s 2 both}
[data-personaje="marta"]{left:60px;top:480px;width:500px;height:875px;animation:saltito .6s ease-out .75s both}
[data-personaje="marta"] .brazo-izq{animation:manoCabezaI .35s ease-out .8s both}
[data-personaje="marta"] .brazo-der{animation:manoCabezaD .35s ease-out .8s both}
.cae{left:600px;top:420px;animation:caerCel .8s cubic-bezier(.5,0,1,.6) both}
@keyframes caerCel{from{transform:translateY(-900px) rotate(-200deg)}to{transform:translateY(0) rotate(14deg)}}
.estrella{width:120px;height:120px;background:#fff;clip-path:polygon(50% 0,61% 35%,98% 35%,68% 57%,79% 91%,50% 70%,21% 91%,32% 57%,2% 35%,39% 35%)}
.excl{left:860px;top:180px;font:900 200px Inter;color:#ef4444;text-shadow:8px 8px 0 #7f1d1d;animation:pop .35s ease-out .8s both}"""
    estrellas = "".join(f'<div class="abs estrella" style="left:{560 + k * 150}px;top:{1000 + (k % 2) * 60}px;'
                        f'animation:chispa .5s ease-out {.75 + k * .08:.2f}s 2 both"></div>' for k in range(3))
    return escena(css, f'<div class="camara">{tienda_fondo()}<div class="abs cae">{celular(300, roto=True)}</div>'
                       f'{estrellas}<div class="abs excl">!</div><div data-personaje="marta"></div></div>', d)


def e2(d):
    css = """
.camara{animation:zoomLento {D}s ease-in-out both}
.fondo{inset:0;background:linear-gradient(#e0e7ff,#c7d2fe)}
.vitrina{left:120px;top:300px;width:840px;height:440px;background:#fff;border-radius:30px;box-shadow:0 18px 0 rgba(0,0,0,.08)}
.cel{top:340px}
.etiqueta{left:400px;top:120px;padding:24px 36px 24px 76px;background:#facc15;color:#1f2937;font:900 62px Inter;white-space:nowrap;border-radius:18px;
  clip-path:polygon(14% 0,100% 0,100% 100%,14% 100%,0 50%);transform-origin:20% 50%;
  animation:caer .6s cubic-bezier(.3,1.5,.6,1) .5s both,negar 1s ease-in-out 1.3s infinite}
.cartera{left:600px;top:1010px;width:320px;height:200px;background:#7c4a2d;border-radius:30px;animation:pop .4s ease-out 1.4s both}
.cartera i{position:absolute;left:30px;top:-34px;width:260px;height:64px;background:#5b3520;border-radius:20px 20px 0 0}
.vacia{left:610px;top:1240px;width:300px;text-align:center;font:900 40px Inter;color:#1e1b4b;animation:aparecer .3s 1.8s both}
[data-personaje="marta"]{left:60px;top:780px;width:420px;height:735px}
[data-personaje="marta"] .cabeza{animation:negar 1.2s ease-in-out .8s infinite}
.gota{left:350px;top:900px;width:26px;height:38px;background:#60a5fa;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;animation:gota 1.1s ease-in infinite}"""
    vitrina = "".join(f'<div class="abs cel" style="left:{190 + k * 200}px">{celular(150, c)}</div>'
                      for k, c in enumerate(["#60a5fa", "#a78bfa", "#34d399", "#f472b6"]))
    return escena(css, f'''<div class="camara"><div class="abs fondo"></div><div class="abs vitrina"></div>{vitrina}
<div class="abs etiqueta">¿DE CONTADO?</div>
<div class="abs cartera"><i></i></div>
<div data-personaje="marta"></div><div class="abs gota"></div></div>''', d)


def e3(d):
    css = """
.fondo{inset:0;background:#fee2e2}
.burb{left:560px;padding:22px 28px;background:#fff;border-radius:26px;font:900 34px Inter;color:#111827;box-shadow:0 10px 0 rgba(0,0,0,.08);
  display:flex;gap:16px;align-items:center;animation:bocadillo .35s ease-out both}
.burb b{width:52px;height:52px;border-radius:50%;background:#ef4444;color:#fff;display:grid;place-items:center;font-size:34px}
.cel{left:620px;top:780px;transform:rotate(-8deg)}
[data-personaje="marta"]{left:60px;top:560px;width:500px;height:875px}
[data-personaje="marta"] .brazo-izq{animation:manoCabezaI .4s ease-out .2s both}
[data-personaje="marta"] .brazo-der{animation:brazoArribaD 1.2s ease-in-out .3s infinite}
.piso{left:0;top:1300px;width:1080px;height:620px;background:#fecaca}"""
    burbujas = "".join(f'<div class="abs burb" style="top:{180 + k * 130}px;animation-delay:{.2 + k * .3:.1f}s"><b>✕</b>Pedido perdido</div>'
                       for k in range(4))
    return escena(css, f'<div class="abs fondo"></div><div class="abs piso"></div>{burbujas}'
                       f'<div class="abs cel">{celular(220, roto=True)}</div><div data-personaje="marta"></div>', d)


def e4(d):
    css = """
.camara{animation:zoomOut 1.2s ease-out both}
.fondo{inset:0;background:radial-gradient(circle at 50% 35%,#1a7a5f,#0a2f25)}
.rayos{left:-460px;top:-500px;width:2000px;height:2000px;background:repeating-conic-gradient(rgba(242,183,5,.12) 0 8deg,transparent 8deg 22deg);animation:girar 18s linear infinite}
.grande{left:330px;top:110px;animation:subir .6s cubic-bezier(.2,1.3,.5,1) both}
.cab{height:120px;background:#0f5b46;color:#fff;display:flex;align-items:center;gap:16px;padding:0 24px;font:900 32px Inter}
.ava{width:70px;height:70px;border-radius:50%;background:#f2b705;display:grid;place-items:center;color:#0a2f25;font:900 38px Inter}
.cuota{margin:30px 26px 0;padding:26px;border-radius:26px;background:#fff;text-align:center;animation:pop .4s ease-out .8s both}
.cuota small{display:block;font:700 26px Inter;color:#6b7280}
.cuota b{display:block;font:900 60px Inter;color:#0f5b46;margin-top:6px}
.check{display:flex;align-items:center;gap:14px;margin:24px 30px 0;font:900 30px Inter;color:#0a2f25;animation:pop .4s ease-out both}
.check b{width:50px;height:50px;border-radius:50%;background:#16a34a;color:#fff;display:grid;place-items:center;font-size:30px;flex:none}
[data-personaje="asesor"]{left:-30px;top:740px;width:400px;height:700px;animation:entrarIzq .6s ease-out .3s both}
[data-personaje="asesor"] .brazo-der{animation:saludo .5s ease-in-out .9s infinite}
.moneda{width:110px;height:110px;border-radius:50%;background:#f2b705;box-shadow:inset -12px -12px 0 #c99500;animation:flotar 1.6s ease-in-out infinite}"""
    contenido = ('<div class="cab"><div class="ava">T</div>Tesauro Créditos</div>'
                 '<div class="cuota"><small>Tu celular nuevo</small><b>A CUOTAS</b></div>'
                 '<div class="check" style="animation-delay:1.6s"><b>✓</b>Estrena celular</div>'
                 '<div class="check" style="animation-delay:2.3s"><b>✓</b>Págalo a cuotas</div>'
                 '<div class="check" style="animation-delay:3s"><b>✓</b>Asesoría personalizada</div>')
    return escena(css, f'''<div class="camara"><div class="abs fondo"></div><div class="abs rayos"></div>
<div class="abs moneda" style="left:930px;top:240px"></div><div class="abs moneda" style="left:110px;top:330px;animation-delay:.5s"></div>
<div class="abs grande">{celular(480, "#f1f5f9", contenido=contenido)}</div>
<div data-personaje="asesor"></div></div>''', d)


def e5(d):
    css = """
.camara{animation:zoomLento {D}s ease-out both}
[data-personaje="marta"]{left:20px;top:470px;width:520px;height:910px;animation:saltito .8s ease-in-out .2s 3}
[data-personaje="marta"] .brazo-izq{animation:brazoArriba 1.6s ease-in-out .2s infinite}
.nuevo{left:570px;top:380px;transform:rotate(6deg);animation:pop .5s ease-out both}
.noti{margin:14px 16px 0;padding:14px 16px;background:#fff;border-radius:18px;font:900 24px Inter;color:#111827;display:flex;gap:12px;align-items:center;animation:bocadillo .3s ease-out both}
.noti b{width:38px;height:38px;border-radius:50%;background:#16a34a;display:grid;place-items:center;color:#fff;flex:none}
.brillo{width:80px;height:80px;background:#fff;clip-path:polygon(50% 0,60% 40%,100% 50%,60% 60%,50% 100%,40% 60%,0 50%,40% 40%)}"""
    notis = "".join(f'<div class="noti" style="animation-delay:{.4 + k * .3:.1f}s"><b>✓</b>¡Nuevo pedido!</div>' for k in range(5))
    brillos = "".join(f'<div class="abs brillo" style="left:{540 + (k * 113) % 440}px;top:{330 + (k * 197) % 800}px;'
                      f'animation:chispa 1s ease-in-out {k * .2:.1f}s infinite"></div>' for k in range(6))
    contenido = f'<div style="padding-top:60px">{notis}</div>'
    return escena(css, f'<div class="camara">{tienda_fondo()}{brillos}<div class="abs nuevo">{celular(380, "#22c55e", contenido=contenido)}</div>'
                       f'<div data-personaje="marta"></div>{confeti(36, semilla=11)}</div>', d)


def e6(d):
    css = """
.fondo{inset:0;background:linear-gradient(#0f5b46,#0a2f25)}
.rayos{left:-460px;top:-300px;width:2000px;height:2000px;background:repeating-conic-gradient(rgba(242,183,5,.10) 0 8deg,transparent 8deg 22deg);animation:girar 20s linear infinite}
.cel{left:390px;top:110px;animation:pop .6s ease-out both,flotar 2s ease-in-out .6s infinite}
.moneda{left:610px;top:420px;width:220px;height:220px;border-radius:50%;background:#f2b705;box-shadow:inset -18px -18px 0 #c99500,0 16px 0 rgba(0,0,0,.25);
  display:grid;place-items:center;font:900 130px Inter;color:#7a5a00;animation:pop .5s ease-out .4s both}
.nombre{left:0;width:1080px;top:760px;text-align:center;font:900 108px/1 Inter;color:#fff;letter-spacing:-2px;animation:subir .5s ease-out .3s both}
.nombre span{color:#f2b705;display:block}
.lema{left:0;width:1080px;top:1000px;text-align:center;font:900 48px Inter;color:#d1fae5;animation:aparecer .4s ease-out .6s both}
.boton{left:190px;top:1100px;width:700px;height:120px;border-radius:60px;background:#25d366;color:#fff;display:flex;align-items:center;justify-content:center;
  gap:20px;font:900 46px Inter;animation:pop .5s ease-out .8s both,latir 1.2s ease-in-out 1.4s infinite}
.legal{left:0;width:1080px;top:1800px;text-align:center;color:#cfe7dd;font:700 30px Inter}"""
    return escena(css, f'''<div class="abs fondo"></div><div class="abs rayos"></div>
<div class="abs cel">{celular(280, "#60a5fa")}</div><div class="abs moneda">T</div>
<div class="abs nombre">TESAURO<span>CRÉDITOS</span></div>
<div class="abs lema">Celulares a cuotas</div>
<div class="abs boton">{WA}Escríbenos</div>
<div class="abs legal">Crédito sujeto a estudio y aprobación.</div>''', d)


ESCENAS = [e1, e2, e3, e4, e5, e6]

PUBLICACION = """# Tesauro Créditos · A Marta se le rompió el celular con el que vende

## Instagram / Facebook
Se te cae el celular, se quiebra la pantalla… y con él se van tus pedidos 😩📱
A Marta le pasó: vendía todo por WhatsApp y no tenía cómo pagar uno nuevo de contado.
Con Tesauro Créditos estrenas celular y lo pagas a cuotas, con asesoría personalizada. 💚

👉 Escríbenos y recibe asesoría sin compromiso.
¿Cuántos días aguantarías sin celular? Te leemos 👇

*Crédito sujeto a estudio y aprobación.*

## TikTok
Se le rompió el celular con el que vende 😱 y así estrenó uno a cuotas #TesauroCreditos #celulares

## Hashtags
#TesauroCreditos #celularesacuotas #celulares #creditos #estrenacelular #emprendedores #ventasporwhatsapp #colombia #smartphone #tecnologia
"""
