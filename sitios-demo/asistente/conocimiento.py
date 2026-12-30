"""Lo que sabe el asistente de cada página (preguntas frecuentes, saludo, sugerencias).
El catálogo de Alma y Torque se toma de plantilla/<tienda>.js; el de la barbería está aquí."""

ALMA = {
    "nombre": "Alma Urbana", "descripcion": "tienda de ropa urbana para mujer y hombre en Medellín, con envíos a toda Colombia",
    "whatsapp": "573005550123",
    "saludo": "¡Hola! Soy el asistente de Alma Urbana. Pregúntame por tallas, precios, envíos, pagos o cambios.",
    "sugerencias": ["¿Cuánto vale el envío?", "¿Cómo sé mi talla?", "¿Puedo pagar contraentrega?", "Busco un jean", "¿Hacen cambios?"],
    "colores": {"fondo": "#000", "texto": "#fff"},
    "faq": [
        {"claves": ["envio", "envios", "domicilio", "llega", "tarda", "demora", "despacho", "ciudad", "enviar"],
         "r": "Enviamos a toda Colombia. El envío cuesta $12.900 y es gratis en compras desde $199.900. Ciudades principales: 1 a 2 días hábiles; resto del país: 2 a 4 días hábiles, con guía de rastreo."},
        {"claves": ["pago", "pagar", "contraentrega", "nequi", "daviplata", "pse", "tarjeta", "efectivo", "transferencia", "cuotas"],
         "r": "Puedes pagar contraentrega (en efectivo al recibir), por Nequi, Daviplata, PSE o transferencia, o con tarjeta de crédito."},
        {"claves": ["cambio", "cambios", "devolucion", "devolver", "cambiar", "garantia", "retracto"],
         "r": "Tienes 30 días para cambiar talla o color; la prenda debe estar sin uso y con etiquetas, y el primer cambio es gratis. Además tienes 5 días hábiles de derecho de retracto en compras a distancia (Ley 1480)."},
        {"claves": ["talla", "tallas", "medida", "medidas", "guia", "horma", "queda"],
         "r": "Cada producto tiene su guía de tallas (toca el producto y abre «Guía de tallas»). Como referencia: S = busto 85–89 cm, M = 90–95 cm, L = 96–102 cm; en jeans, talla 8 ≈ S, 10 ≈ M, 12 ≈ L. Si dudas, escríbenos tu estatura y peso por WhatsApp."},
        {"claves": ["comprar", "pedido", "pedir", "carrito", "ordenar", "como compro"],
         "r": "Elige tu prenda, toca «Elegir talla», selecciona color y talla y agrégala al carrito. Luego toca «Pedir» o el carrito y confirma tu pedido por WhatsApp; te confirmamos disponibilidad antes de cobrar."},
        {"claves": ["direccion", "ubicacion", "tienda fisica", "donde", "local", "visitar", "horario", "abren", "cierran"],
         "r": "Nuestra tienda física está en la Calle 10 # 43-25, local 104, El Poblado, Medellín. Horario: lunes a sábado de 10:00 a. m. a 8:00 p. m. y domingos de 11:00 a. m. a 6:00 p. m."},
        {"claves": ["descuento", "cupon", "oferta", "promocion", "rebaja"],
         "r": "Los productos con la etiqueta «Oferta» tienen precio rebajado. También puedes escribir tu presupuesto en «¿Cuánto quieres gastar?» y te armamos un combo."},
        {"claves": ["whatsapp", "asesor", "contacto", "telefono", "llamar", "humano"],
         "r": "Puedes escribirnos por WhatsApp al 300 555 0123; un asesor te responde enseguida."},
    ],
}

TORQUE = {
    "nombre": "Torque Moto", "descripcion": "tienda de accesorios, protección y repuestos para motociclistas en Bogotá, con taller y envíos a toda Colombia",
    "whatsapp": "573105550145",
    "saludo": "¡Hola! Soy el asistente de Torque Moto. Pregúntame por cascos, tallas, compatibilidad con tu moto, envíos o la instalación.",
    "sugerencias": ["¿Los cascos son certificados?", "¿Qué talla de casco soy?", "¿Le sirve a mi Pulsar NS 200?", "¿Instalan gratis?", "¿Cuánto vale el envío?"],
    "colores": {"fondo": "#000", "texto": "#fff"},
    "faq": [
        {"claves": ["certificado", "certificados", "certificacion", "dot", "ece", "norma", "homologado"],
         "r": "Sí. Todos nuestros cascos traen certificación DOT o ECE 22.06, con su etiqueta, y te entregamos factura."},
        {"claves": ["talla casco", "talla de casco", "medir cabeza", "contorno", "cabeza"],
         "r": "Mide alrededor de la cabeza, un dedo por encima de las cejas y las orejas: XS 53–54 cm, S 55–56, M 57–58, L 59–60, XL 61–62, XXL 63–64. La tabla también está en el detalle de cada casco."},
        {"claves": ["instalacion", "instalan", "instalar", "taller", "montar", "poner"],
         "r": "Instalamos gratis los accesorios que compres (exploradoras, sliders, soportes, baúles) en nuestro taller de Bogotá: Carrera 30 # 12-40."},
        {"claves": ["envio", "envios", "domicilio", "llega", "tarda", "despacho", "ciudad"],
         "r": "Enviamos a toda Colombia en 1 a 4 días hábiles. El envío cuesta $14.900 y es gratis desde $250.000."},
        {"claves": ["pago", "pagar", "contraentrega", "nequi", "daviplata", "pse", "tarjeta", "addi", "cuotas", "efectivo"],
         "r": "Puedes pagar contraentrega, por Nequi, Daviplata, PSE, tarjeta de crédito o a cuotas con Addi."},
        {"claves": ["compatible", "sirve", "compatibilidad", "moto", "modelo"],
         "r": "Los productos universales sirven para cualquier moto. Para repuestos específicos (sliders, kit de arrastre), elige tu moto en «¿Qué moto tienes?» y te mostramos solo lo compatible, o dime el modelo."},
        {"claves": ["garantia", "cambio", "cambios", "devolucion", "retracto"],
         "r": "Accesorios y electrónicos tienen 6 meses de garantía por defectos de fábrica; cascos y chaquetas, la del fabricante. Cambios de talla en 30 días sin uso, y 5 días hábiles de derecho de retracto (Ley 1480)."},
        {"claves": ["direccion", "ubicacion", "donde", "horario", "abren", "cierran", "local"],
         "r": "Estamos en la Carrera 30 # 12-40, Bogotá. Horario: lunes a viernes de 8:00 a. m. a 6:30 p. m. y sábados de 8:00 a. m. a 4:00 p. m."},
        {"claves": ["comprar", "pedido", "pedir", "carrito", "ordenar"],
         "r": "Toca el producto, elige color y talla u opción, agrégalo al carrito y confirma el pedido por WhatsApp. Si quieres instalación, márcalo en el pedido."},
        {"claves": ["whatsapp", "asesor", "contacto", "telefono", "humano"],
         "r": "Escríbenos por WhatsApp al 310 555 0145 y un asesor te ayuda."},
    ],
}

BARBERIA = {
    "nombre": "El Filo", "descripcion": "barbería en Chapinero, Bogotá, con agenda de citas en línea",
    "whatsapp": "573015550188",
    "saludo": "¡Hola! Soy el asistente de Barbería El Filo. Pregúntame por precios, cortes, barberos, horarios o cómo agendar.",
    "sugerencias": ["¿Cuánto vale un fade?", "¿Cómo agendo?", "¿Cómo gano un corte gratis?", "¿Qué horario tienen?", "¿Dónde quedan?"],
    "colores": {"fondo": "#e3261b", "texto": "#fff"},
    "productos": [
        {"nombre": "Corte clásico", "precio": 20000, "desc": "Tijera y máquina, acabado limpio con toalla caliente. Unos 30 minutos.", "claves": "corte clasico tijera maquina"},
        {"nombre": "Fade", "precio": 25000, "desc": "Degradado bajo, medio o alto, perfilado a navaja. Unos 40 minutos.", "claves": "fade degradado desvanecido skin"},
        {"nombre": "Corte + barba", "precio": 35000, "desc": "Corte, barba y ritual de toalla caliente. Unos 60 minutos.", "claves": "corte barba combo completo"},
        {"nombre": "Barba", "precio": 15000, "desc": "Perfilado con navaja, aceite y toalla caliente. Unos 20 minutos.", "claves": "barba perfilado navaja"},
    ],
    "faq": [
        {"claves": ["agendar", "agendo", "cita", "reservar", "reserva", "turno", "apartar"],
         "r": "Toca «Agendar mi cita»: eliges servicio, barbero (o «el primero disponible»), día y hora, y escribes tu nombre y celular. Al final te sale tu tiquete con número de turno y puedes confirmarlo por WhatsApp o agregarlo a Google Calendar."},
        {"claves": ["horario", "abren", "cierran", "domingo", "sabado", "dias", "festivo"],
         "r": "Lunes a jueves de 9:00 a. m. a 8:00 p. m., viernes hasta las 9:00 p. m. y sábados de 8:00 a. m. a 6:00 p. m. Los domingos está cerrado. Hay pausa de almuerzo de 1:00 a 2:00 p. m."},
        {"claves": ["barbero", "barberos", "andres", "camilo", "quien"],
         "r": "Andrés es especialista en fades, skin fade y diseños; Camilo, en cortes clásicos y barba con navaja. En la sección Barberos ves el próximo turno libre de cada uno."},
        {"claves": ["cancelar", "cambiar", "mover", "reprogramar", "mis citas"],
         "r": "En «Mis citas» (arriba en la página) ves tus turnos y puedes cancelarlos. Para cambiar la hora, cancela y vuelve a agendar."},
        {"claves": ["probador", "estilo", "estilos", "como me queda", "foto"],
         "r": "En el Probador de estilos armas tu corte (altura del fade, largo, barba, detalles y color) y comparas el antes y el después. Con «Agendar este estilo» el barbero recibe el estilo que elegiste."},
        {"claves": ["direccion", "ubicacion", "donde", "quedan", "llegar"],
         "r": "Estamos en la Calle 63 # 13-20, Chapinero, Bogotá. En la sección Visítanos está el botón «Cómo llegar»."},
        {"claves": ["pago", "pagar", "efectivo", "nequi", "transferencia"],
         "r": "El pago se hace en la barbería al terminar el servicio. Pregunta allí por los medios de pago disponibles."},
        {"claves": ["gratis", "sellos", "sello", "tarjeta", "fidelidad", "club", "promocion", "puntos", "regalo"],
         "r": "Con el Club El Filo, cada cita que agendas en la página te da un sello en tu tarjeta. Con 10 sellos, tu siguiente corte (clásico o fade) es gratis: al agendar con tu mismo celular te aparece la opción «Usar mi corte gratis». Ves tu tarjeta en «Mis citas»."},
    ],
}

MORDISCO = {
    "nombre": "Mordisco", "descripcion": "local de comidas rápidas con domicilios en Bucaramanga",
    "whatsapp": "573020414464",
    "saludo": "¡Hola! Soy el asistente de Mordisco 🍔 Pregúntame por el menú, domicilios, horario o formas de pago.",
    "sugerencias": ["¿Cuánto vale el domicilio?", "¿A qué hora abren?", "¿Qué hamburguesas tienen?", "¿Puedo pagar con Nequi?", "¿Qué salsas hay?"],
    "colores": {"fondo": "#e3261b", "texto": "#fff"},
    "faq": [
        {"claves": ["domicilio", "domicilios", "envio", "llega", "tarda", "demora", "cuanto vale el domicilio", "minimo"],
         "r": "El domicilio cuesta $4.000 y llega en 30 a 45 minutos. El pedido mínimo para domicilio es de $15.000. También puedes pasar a recoger sin costo."},
        {"claves": ["horario", "abren", "cierran", "hora", "abierto", "atienden"],
         "r": "Atendemos todos los días de 4:00 p. m. a 11:30 p. m. Si nos escribes cuando estamos cerrados, preparamos tu pedido apenas abramos."},
        {"claves": ["pago", "pagar", "nequi", "daviplata", "efectivo", "transferencia", "tarjeta"],
         "r": "Puedes pagar en efectivo (dinos con cuánto pagas para llevarte el cambio), por Nequi, Daviplata o transferencia."},
        {"claves": ["hamburguesa", "hamburguesas", "burger"],
         "r": "Tenemos hamburguesa sencilla ($16.000), especial con doble carne y tocineta ($26.000), de pollo ($19.000) y ranchera ($24.000). Todas vienen con papas a la francesa."},
        {"claves": ["perro", "perros", "hot dog", "choriperro"],
         "r": "Perro sencillo $9.000, perro especial $14.000 y choriperro $13.000."},
        {"claves": ["salchipapa", "salchipapas"],
         "r": "Salchipapa sencilla desde $12.000 y especial desde $18.000. Las hay en tamaño personal, para 2 y familiar."},
        {"claves": ["desgranado", "desgranados", "maiz", "mazorca"],
         "r": "Desgranado de pollo $17.000 y desgranado mixto $21.000, con maíz tierno, queso gratinado y salsas."},
        {"claves": ["asado", "asados", "churrasco", "pechuga", "costillas", "picada", "picadas"],
         "r": "Asados: churrasco $29.000, pechuga a la plancha $24.000 y costillas BBQ $27.000, con papas y ensalada. Picadas: para 2 a $38.000 y familiar para 4 a $68.000."},
        {"claves": ["bebida", "bebidas", "gaseosa", "jugo", "limonada"],
         "r": "Gaseosa 400 ml $3.500 (1,5 litros +$4.000), jugos naturales desde $6.000 y limonada de coco $8.000."},
        {"claves": ["salsa", "salsas", "adicion", "adiciones", "extra", "tocineta", "queso"],
         "r": "Las salsas son gratis (hasta 3): rosada, tártara, BBQ, piña, mostaza miel, ajo y picante. Adiciones desde $2.500: queso extra, tocineta, huevos de codorniz, maíz, papas, carne extra y más."},
        {"claves": ["direccion", "ubicacion", "donde", "local", "recoger"],
         "r": "Estamos en la Calle 45 # 22-18, barrio La Floresta, Bucaramanga."},
        {"claves": ["pedir", "pedido", "como pido", "ordenar", "comprar"],
         "r": "Toca una categoría, elige tu plato, agrega salsas o adiciones y toca «Agregar». Luego abre tu pedido, llena tus datos y envíalo por WhatsApp."},
    ],
}


def _tomjerry():
    import copy
    d = copy.deepcopy(MORDISCO)
    d["nombre"] = "Tom & Jerry"
    d["descripcion"] = "comida rápida con pedidos por WhatsApp"
    d["whatsapp"] = "573016158106"
    d["saludo"] = "¡Hola! Soy el asistente de Tom & Jerry 🐱🐭🍔 Pregúntame por el menú, domicilios, horario o formas de pago."
    d["colores"] = {"fondo": "#0f8fa0", "texto": "#fff"}
    faq = []
    for f in d["faq"]:
        f = dict(f)
        if "direccion" in f["claves"]:
            f["r"] = "Escríbenos por WhatsApp y te contamos dónde estamos. También hacemos domicilios."
        f["r"] = (f["r"].replace("Mordisco", "Tom & Jerry")
                  .replace("especial con doble carne y tocineta ($26.000)", "Tom & Jerry con doble carne y tocineta ($26.000)")
                  .replace(" Picadas: para 2 a $38.000 y familiar para 4 a $68.000.", "")
                  .replace("$4.000 y llega", "$3.000 y llega")
                  .replace("de 4:00 p. m. a 11:30 p. m.", "de 5:00 p. m. a 11:30 p. m."))
        f["claves"] = [c for c in f["claves"] if c not in ("picada", "picadas")]
        faq.append(f)
    menu = {
        "hamburguesa": "Hamburguesas (sin gratín / con gratín +$3.000): Clásica y de Pollo $15.000, Mixta $20.000, Porky, Doble Carne y Tropical Tom $22.000, Tom And Jerry $25.000 y Jerry Cheese Bacon $28.000.",
        "perro": "Perros (sin gratín / con gratín +$3.000): Sencillo $9.000, Choriperro $13.000, Ranchero y de Pollo $15.000, Jerry $18.000 y Especial Spyke $20.000.",
        "salchipapa": "Salchipapas (sin gratín / con gratín +$3.000): Clásica $13.000, Choripapa y Buttypapa $18.000, Ranchera, Suizapapa y Pollipapa $21.000, y Tom And Jerry $24.000.",
        "desgranado": "Desgranados (ya vienen gratinados): Chorizo y Butty $24.000, Pollo $24.000, Lomito $25.000, Mixto $27.000, Tuffy $28.000, Tom And Jerry $30.000, Mega Tom para 2 personas $40.000 y Super Jerry para 4 personas $55.000.",
        "asado": "Asados con papas a la francesa y ensalada (con gratín +$3.000): Pechuga y Cerdo $24.000, Churrasco y Punta Gorda $30.000, y Pinchos de Pollo $37.000.",
        "bebida": "Por ahora la carta en línea no tiene bebidas. Escríbenos por WhatsApp y te contamos qué hay disponible.",
        "salsa": "Los productos ya traen las salsas de la casa; si quieres algo distinto, escríbelo en la nota del producto. Adiciones: papa $5.000, patacones $5.000, gratín $3.000, maíz $3.000, ranchera $5.000, suiza $6.000, chorizo $3.000, butty $3.000 y tocineta $3.000.",
    }
    for f in faq:
        for k, r in menu.items():
            if k in f["claves"] or k + "s" in f["claves"]:
                f["r"] = r
    d["faq"] = faq
    return d


TOMJERRY = _tomjerry()


def _salpimienta():
    import copy
    d = copy.deepcopy(MORDISCO)
    d["nombre"] = "Sal Pimienta"
    d["descripcion"] = "comida rápida con pedidos por WhatsApp (demostración)"
    d["whatsapp"] = "573020414464"
    d["saludo"] = "¡Hola! Soy el asistente de Sal Pimienta 🍳🍔 Pregúntame por el menú, domicilios, horario o formas de pago."
    d["colores"] = {"fondo": "#1c1410", "texto": "#fff"}
    faq = []
    for f in d["faq"]:
        f = dict(f)
        if "direccion" in f["claves"]:
            f["r"] = "Escríbenos por WhatsApp y te contamos dónde estamos. También hacemos domicilios."
        f["r"] = (f["r"].replace("Mordisco", "Sal Pimienta")
                  .replace("especial con doble carne y tocineta ($26.000)", "Sal Pimienta con doble carne y tocineta ($26.000)")
                  .replace(" Picadas: para 2 a $38.000 y familiar para 4 a $68.000.", "")
                  .replace("$4.000 y llega", "$3.000 y llega")
                  .replace("de 4:00 p. m. a 11:30 p. m.", "de 5:00 p. m. a 11:30 p. m."))
        f["claves"] = [c for c in f["claves"] if c not in ("picada", "picadas")]
        faq.append(f)
    d["faq"] = faq
    return d


SALPIMIENTA = _salpimienta()


def _perry():
    d = _salpimienta()
    d["nombre"] = "Perry el Ornitorrinco"
    d["descripcion"] = "venta de perros calientes con pedidos por WhatsApp (ejemplo)"
    d["saludo"] = "¡Hola! Soy el asistente de Perry el Ornitorrinco 🌭 Pregúntame por los perros, domicilios, horario o formas de pago."
    d["colores"] = {"fondo": "#12507a", "texto": "#fff"}
    menu = "Tenemos tres perros gourmet en pan brioche: Perry $10.000 (salchicha Zenú, cebolla blanca, queso rallado y papitas ripio), Ornitorrinco $12.000 (salchicha Zenú, cebolla blanca, queso gratinado y madurito triturado) y Perry, el Ornitorrinco $15.000 (doble salchicha Zenú, queso gratinado y madurito triturado). Bebidas: Coca-Cola o Cola Román $3.000, agua o agua saborizada $2.000."
    solo = "Vendemos perros gourmet 🌭: Perry $10.000, Ornitorrinco $12.000 y Perry, el Ornitorrinco $15.000. Para tomar: Coca-Cola o Cola Román $3.000, agua o agua saborizada $2.000."
    faq = []
    for f in d["faq"]:
        f = dict(f); f["r"] = f["r"].replace("Sal Pimienta", "Perry")
        c = f["claves"]
        if "perro" in c or "perros" in c: f["r"] = menu
        elif any(k in c for k in ("hamburguesa", "salchipapa", "desgranado", "asado", "bebida", "bebidas", "gaseosa")): f["r"] = solo
        elif "salsa" in c or "salsas" in c: f["r"] = "Nuestras salsas son de piña, maíz, tártara y rosada. Las eliges al armar tu perro."
        faq.append(f)
    d["faq"] = faq
    return d


PERRY = _perry()
