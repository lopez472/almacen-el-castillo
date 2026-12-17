let uid = 0;
/*PIEZA*/
const C = {Rojo:"#e10600",Negro:"#2a2d33",Blanco:"#eef0f2",Amarillo:"#ffd400",Azul:"#1f5fbf",Gris:"#8a9099"};
const col = (...n) => n.map(x => [x, C[x]]);
const TIENDA = {
  clave: "torque", nombre: "Torque Moto", lema: "Accesorios", lemaPie: "Rueda seguro",
  franja: "¡Instalación gratis en nuestro taller! Pide por WhatsApp al 310 555 0145",
  whatsapp: "573105550145",
  direccion: "Carrera 30 # 12-40, Bogotá",
  horario: "Lunes a viernes 8:00 a. m. – 6:30 p. m. · Sábados 8:00 a. m. – 4:00 p. m.",
  notaPedido: "Te confirmamos disponibilidad y compatibilidad con tu moto antes de cobrar.",
  categorias: ["Cascos", "Protección", "Comunicación", "Luces", "Equipaje", "Repuestos"],
  info: [["Cascos certificados", "Todos con certificación DOT o ECE 22.06, etiqueta y factura."], ["Envíos a toda Colombia", "1 a 4 días hábiles. Gratis desde $250.000. Contraentrega disponible."], ["Instalación gratis", "En nuestro taller de Bogotá, con tu compra de accesorios."]],
  motos: {
    "Yamaha": ["FZ 2.0","FZ25","MT-03","NMAX","XTZ 150","YBR 125"],
    "Honda": ["CB 190R","XR 150L","Navi 110","CB 125F","XRE 300"],
    "Suzuki": ["Gixxer 150","GN 125","DR 150","Best 125"],
    "AKT": ["NKD 125","TT 200","CR4 125","Dynamic 125"],
    "Bajaj": ["Pulsar NS 200","Pulsar NS 160","Boxer CT 100","Dominar 400"],
    "TVS": ["Apache RTR 160","Raider 125","Sport 100"],
    "Kawasaki": ["Z400","Versys 300","Ninja 400"]
  },
  dibujo: (t, c) => pieza(t, c),
  productos: [
    {id:1,nombre:"Casco integral Viper Racing",cat:"Cascos",tipo:"casco",precio:459900,oferta:389900,colores:col("Rojo","Negro","Blanco"),opciones:{titulo:"Talla",valores:["S","M","L","XL"]},universal:true,desc:"Certificación DOT + ECE 22.06. Calota en policarbonato, visor antiempañante con pinlock y cierre micrométrico. Peso: 1.450 g.",extra:"casco",combo:[4,5]},
    {id:2,nombre:"Casco abatible Touring Pro",cat:"Cascos",tipo:"abatible",precio:529900,colores:col("Negro","Gris","Blanco"),opciones:{titulo:"Talla",valores:["M","L","XL","XXL"]},universal:true,desc:"Certificación DOT + ECE 22.06. Doble visor con gafa solar interna y espacio para intercomunicador. Peso: 1.650 g.",extra:"casco",combo:[5,4]},
    {id:3,nombre:"Chaqueta Cordura con protecciones",cat:"Protección",tipo:"chaqueta",precio:399900,oferta:349900,colores:col("Rojo","Amarillo","Azul"),opciones:{titulo:"Talla",valores:["S","M","L","XL"]},universal:true,desc:"Cordura 600D impermeable, protecciones CE en hombros, codos y espalda, reflectivos 360° y forro térmico desmontable.",combo:[4,8]},
    {id:4,nombre:"Guantes táctiles con nudillera",cat:"Protección",tipo:"guantes",precio:89900,colores:col("Rojo","Negro"),opciones:{titulo:"Talla",valores:["S","M","L","XL"]},universal:true,desc:"Cuero sintético y malla, nudillos rígidos, pulgar e índice táctiles para usar el celular.",combo:[1]},
    {id:5,nombre:"Intercomunicador Bluetooth X2",cat:"Comunicación",tipo:"intercom",precio:299900,oferta:259900,colores:col("Rojo","Negro"),universal:true,desc:"Alcance hasta 1.000 m entre motos, batería de hasta 12 horas, radio FM y resistencia al agua IP67.",combo:[10]},
    {id:6,nombre:"Exploradoras LED 60 W (par)",cat:"Luces",tipo:"luces",precio:169900,colores:col("Negro"),opciones:{titulo:"Luz",valores:["Blanca","Ámbar"]},universal:true,desc:"60 W por par a 12 V. Incluye relé, interruptor y soportes. Instalación gratis en el taller.",combo:[10]},
    {id:7,nombre:"Baúl trasero 45 L con base",cat:"Equipaje",tipo:"baul",precio:219900,colores:col("Negro"),universal:true,desc:"Capacidad para dos cascos abatibles, cerradura con llave, base universal y respaldo para el parrillero.",combo:[8]},
    {id:8,nombre:"Impermeable dos piezas reflectivo",cat:"Protección",tipo:"impermeable",precio:119900,colores:col("Amarillo","Azul","Negro"),opciones:{titulo:"Talla",valores:["M","L","XL","XXL"]},universal:true,desc:"PVC reforzado, franjas reflectivas en pecho y espalda. Incluye chaqueta, pantalón y bolsa.",combo:[4,9]},
    {id:9,nombre:"Botas Adventure impermeables",cat:"Protección",tipo:"botas",precio:299900,colores:col("Negro"),opciones:{titulo:"Talla",valores:["39","40","41","42","43","44"]},universal:true,desc:"Cuero con membrana impermeable, protección de tobillo y espinilla, suela antideslizante.",combo:[8]},
    {id:10,nombre:"Soporte de celular antivibración",cat:"Comunicación",tipo:"soporte",precio:99900,oferta:79900,colores:col("Negro"),opciones:{titulo:"Montaje",valores:["Manubrio","Espejo"]},universal:true,desc:"Para celulares de 4,7 a 6,9 pulgadas. Aluminio con amortiguador de vibración.",combo:[5]},
    {id:11,nombre:"Sliders anticaída",cat:"Repuestos",tipo:"slider",precio:149900,colores:col("Rojo","Negro","Azul"),motos:["Pulsar NS 200","Pulsar NS 160","FZ25","MT-03","Gixxer 150","Apache RTR 160","Z400"],desc:"Nylon de alta resistencia con tornillería en acero inoxidable. Se instalan sin cortes.",combo:[12]},
    {id:12,nombre:"Kit de arrastre reforzado",cat:"Repuestos",tipo:"arrastre",precio:189900,colores:col("Rojo"),motos:["Pulsar NS 200","Pulsar NS 160","FZ 2.0","XTZ 150","CB 190R","XR 150L","NKD 125","TT 200","Boxer CT 100","Apache RTR 160","Gixxer 150","GN 125"],desc:"Cadena 428H con O-ring, piñón y corona. Hasta 25.000 km con buen mantenimiento.",combo:[11]}
  ],
  extras: {
    casco: `<details><summary>¿Qué talla de casco soy?</summary><p class="suave" style="margin-top:.4rem">Mide alrededor de la cabeza, un dedo por encima de las cejas y las orejas.</p><div class="tabla"><table><thead><tr><th>Talla</th><th>XS</th><th>S</th><th>M</th><th>L</th><th>XL</th><th>XXL</th></tr></thead><tbody><tr><td>cm</td><td>53–54</td><td>55–56</td><td>57–58</td><td>59–60</td><td>61–62</td><td>63–64</td></tr></tbody></table></div></details>`
  },
  resenas: [
    {nombre:"Camilo T. · Pulsar NS 200",estrellas:5,texto:"Compré el intercomunicador y me lo dejaron instalado en el casco en 20 minutos. Se escucha muy bien."},
    {nombre:"Daniela P. · NMAX",estrellas:5,texto:"Me ayudaron a elegir la talla del casco por WhatsApp y llegó a Bucaramanga en dos días, con factura."},
    {nombre:"Jhon F. · XTZ 150",estrellas:4,texto:"Las exploradoras alumbran bastante. Pagué contraentrega y el kit traía todo para instalarlas."},
    {nombre:"Sergio L. · FZ25",estrellas:5,texto:"Los sliders quedaron perfectos y la instalación fue gratis. Muy buena atención."}
  ]
};
