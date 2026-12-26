let uid = 0;
/*PRENDA*/
const C = {Negro:"#23202a",Blanco:"#f3f1ee",Azul:"#3f5fa8","Azul oscuro":"#2c3e6b",Fucsia:"#e0336f",Verde:"#4f7a5a",Arena:"#d8c3a0",Lila:"#b39ddb",Rojo:"#c8323b",Gris:"#9a98a0",Mostaza:"#d9a521",Celeste:"#8fbbe0"};
const col = (...n) => n.map(x => [x, C[x]]);
const TALLAS_ROPA = {titulo: "Talla", valores: ["XS","S","M","L","XL"]};
const TIENDA = {
  clave: "alma", nombre: "Alma Urbana", lema: "Ropa urbana", lemaPie: "Viste como eres",
  franja: "¡Envío gratis desde $199.900! Pide por WhatsApp al 300 555 0123",
  whatsapp: "573005550123",
  direccion: "Calle 10 # 43-25, local 104, El Poblado, Medellín",
  horario: "Lunes a sábado 10:00 a. m. – 8:00 p. m. · Domingos 11:00 a. m. – 6:00 p. m.",
  notaPedido: "Pagas contraentrega, Nequi, Daviplata, PSE o tarjeta. Cambios gratis por 30 días.",
  categorias: ["Mujer", "Hombre", "Jeans", "Calzado", "Accesorios"],
  info: [["Envíos a toda Colombia", "1 a 4 días hábiles con guía de rastreo. Gratis desde $199.900."], ["Paga como quieras", "Contraentrega, Nequi, Daviplata, PSE y tarjeta de crédito."], ["Cambios gratis 30 días", "Si no te queda, te la cambiamos sin costo (prenda sin uso)."]],
  dibujo: (t, c) => prenda(t, c),
  productos: [
    {id:1,nombre:"Jean mom fit tiro alto",cat:"Jeans",tipo:"jean",precio:169900,oferta:139900,colores:col("Azul","Celeste","Negro"),opciones:{titulo:"Talla",valores:["6","8","10","12","14"]},desc:"Denim rígido con un toque de elasticidad, tiro alto y bota recta. Horma que estiliza.",extra:"guia",combo:[11,7]},
    {id:2,nombre:"Camiseta oversize Alma",cat:"Hombre",tipo:"camiseta",precio:59900,colores:col("Negro","Blanco","Verde"),opciones:{titulo:"Talla",valores:["S","M","L","XL"]},desc:"Algodón peinado 100 %, corte amplio y hombro caído. No se encoge ni se deforma.",extra:"guia",combo:[9,8]},
    {id:3,nombre:"Vestido midi satinado",cat:"Mujer",tipo:"vestido",precio:149900,colores:col("Fucsia","Negro","Verde"),opciones:{titulo:"Talla",valores:["XS","S","M","L"],agotadas:["L"]},desc:"Tela satinada con caída suave, tiras ajustables y largo a media pierna.",extra:"guia",combo:[10,7]},
    {id:4,nombre:"Buzo hoodie urbano",cat:"Hombre",tipo:"buzo",precio:149900,oferta:119900,colores:col("Gris","Negro","Mostaza"),opciones:{titulo:"Talla",valores:["S","M","L","XL"]},desc:"Perchado por dentro, capota con cordón y bolsillo canguro. Ideal para clima frío.",extra:"guia",combo:[9,8]},
    {id:5,nombre:"Chaqueta denim clásica",cat:"Mujer",tipo:"chaqueta",precio:179900,colores:col("Azul","Negro"),opciones:{titulo:"Talla",valores:["S","M","L"],agotadas:["S"]},desc:"Chaqueta de jean con botones metálicos y bolsillos frontales. Combina con todo.",extra:"guia",combo:[11,1]},
    {id:6,nombre:"Falda plisada corta",cat:"Mujer",tipo:"falda",precio:89900,colores:col("Negro","Lila","Arena"),opciones:{titulo:"Talla",valores:["XS","S","M","L"]},desc:"Plisado permanente, pretina con cremallera invisible y forro interno.",extra:"guia",combo:[11,10]},
    {id:7,nombre:"Tenis blancos Street",cat:"Calzado",tipo:"tenis",precio:219900,oferta:189900,colores:col("Blanco","Negro"),opciones:{titulo:"Talla",valores:["36","37","38","39","40","41","42"],agotadas:["36"]},desc:"Capellada en cuero sintético, suela de caucho cosida y plantilla acolchada.",combo:[8]},
    {id:8,nombre:"Gorra bordada Alma",cat:"Accesorios",tipo:"gorra",precio:49900,colores:col("Negro","Arena","Rojo"),desc:"Gorra de seis paneles en drill con bordado frontal y cierre ajustable.",combo:[2]},
    {id:9,nombre:"Jean recto hombre",cat:"Jeans",tipo:"jean",precio:149900,colores:col("Azul oscuro","Negro"),opciones:{titulo:"Talla",valores:["28","30","32","34","36"]},desc:"Denim de 13 onzas con elastano, bota recta y cinco bolsillos.",combo:[2,7]},
    {id:10,nombre:"Bolso tote en lona",cat:"Accesorios",tipo:"bolso",precio:69900,colores:col("Arena","Negro","Fucsia"),desc:"Lona gruesa, asas largas y bolsillo interno con cierre. Cabe un portátil de 14\".",combo:[3]},
    {id:11,nombre:"Camiseta crop básica",cat:"Mujer",tipo:"camiseta",precio:54900,oferta:45900,colores:col("Blanco","Lila","Rojo"),opciones:{titulo:"Talla",valores:["XS","S","M"]},desc:"Algodón licrado, corte al ombligo y cuello redondo.",extra:"guia",combo:[1,6]},
    {id:12,nombre:"Chaqueta bomber",cat:"Hombre",tipo:"chaqueta",precio:209900,colores:col("Verde","Negro"),opciones:{titulo:"Talla",valores:["M","L","XL"]},desc:"Exterior repelente al agua, forro acolchado y puños en rib.",extra:"guia",combo:[2,9]}
  ],
  extras: {
    guia: `<details><summary>Guía de tallas</summary><div class="tabla"><table><thead><tr><th>Talla</th><th>Busto</th><th>Cintura</th><th>Cadera</th></tr></thead><tbody><tr><td>XS</td><td>80–84</td><td>62–66</td><td>88–92</td></tr><tr><td>S</td><td>85–89</td><td>67–71</td><td>93–97</td></tr><tr><td>M</td><td>90–95</td><td>72–77</td><td>98–103</td></tr><tr><td>L</td><td>96–102</td><td>78–84</td><td>104–110</td></tr><tr><td>XL</td><td>103–110</td><td>85–92</td><td>111–118</td></tr></tbody></table></div><p class="suave" style="margin-top:.4rem">Medidas en centímetros. Jeans: talla 8 ≈ S, 10 ≈ M, 12 ≈ L. ¿Dudas? Escríbenos tu estatura y peso.</p></details>`
  },
  resenas: [
    {nombre:"Valentina R. · Cali",estrellas:5,texto:"El jean mom fit me quedó perfecto y me ayudaron por WhatsApp con la talla. Llegó en dos días."},
    {nombre:"Andrés M. · Bogotá",estrellas:5,texto:"Cambié el buzo por otra talla sin costo y en una semana ya tenía el nuevo."},
    {nombre:"Laura G. · Barranquilla",estrellas:4,texto:"Buena tela y buen precio. Pagué contraentrega y todo llegó como en las fotos."},
    {nombre:"Camila S. · Medellín",estrellas:5,texto:"Fui a la tienda física y me atendieron súper bien. Volveré por más."}
  ]
};
