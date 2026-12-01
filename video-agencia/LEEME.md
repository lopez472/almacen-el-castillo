# Video publicitario · Venta de páginas web

Publicidad vertical de 30 segundos (1080×1920, 30 fps) hecha con **Remotion** (React → MP4).
Concepto: **"Tu negocio merece estar en internet"**. Estética negra y dorada, cinematográfica.

## Estructura

```
src/config.js            ← nombre de marca, WhatsApp, web, Instagram, colores y tiempos
src/Publicidad.jsx       ← línea de tiempo: escenas, transiciones, destellos, música y voz
src/comun/base.jsx       ← fondo de cine (grano, viñeta, destellos), títulos, transición,
                           espacio para clip de IA, celular, laptop y ventana de navegador
src/escenas/Escena1.jsx  ← 0–5 s   "Tus clientes están buscando en internet…"
src/escenas/Escena2.jsx  ← 5–10 s  "¿Y tu negocio dónde está?"
src/escenas/Escena3.jsx  ← 10–18 s "Es momento de llevar tu negocio al siguiente nivel"
src/escenas/Escena4.jsx  ← 18–25 s "Diseñamos páginas web que hacen destacar tu negocio"
src/escenas/Escena5.jsx  ← 25–30 s Cierre con logo, contacto y llamada a la acción
src/sitios/Sitios.jsx    ← diseños de páginas: tienda (escritorio y celular), restaurante,
                           inmobiliaria y empresa
herramientas/musica.py   ← genera la música original (public/audio/musica.wav)
public/fuentes/          ← Sora e Inter (locales, el render no depende de internet)
```

## Personalizar

| Qué | Cómo |
|---|---|
| **Logo** | Pon tu logo como `public/marca/logo.png` (fondo transparente). Si no existe, sale el nombre de `config.js`. |
| **Datos de contacto** | Edita `MARCA` en `src/config.js`. |
| **Clips de IA (personas reales)** | Pon `public/clips/escena1.mp4` (empresario con su celular en su negocio) y/o `public/clips/escena2.mp4` (personas buscando en el celular). El video los usa automáticamente con un oscurecido cinematográfico; si no existen, usa la versión en motion graphics. Formato vertical 9:16, mínimo 5 s. |
| **Voz en off** | Pon `public/audio/voz.mp3`. Se agrega sola y la música baja de volumen. |
| **Música** | `python3 herramientas/musica.py` la vuelve a generar. También puedes reemplazar `public/audio/musica.wav` por otra pista libre de derechos. |

## Guion de voz en off (español latino, ~30 s)

> (0 s) Tus clientes están buscando en internet…
> (5 s) ¿Y tu negocio, dónde está?
> (10 s) Es momento de llevar tu negocio al siguiente nivel: tienda virtual, catálogo, contacto directo por WhatsApp… y perfecta en cualquier celular.
> (18 s) Diseñamos páginas web que hacen destacar tu negocio. Restaurantes, tiendas, inmobiliarias y empresas.
> (25 s) Tu negocio merece estar en internet. Solicita tu página web hoy.

## Prompts sugeridos para los clips de IA (Veo, Kling, Sora)

- **escena1.mp4:** "Plano cinematográfico hiperrealista, vertical 9:16. Empresario latino de 40 años detrás del mostrador de su tienda al anochecer, mirando su celular con preocupación, la luz de la pantalla ilumina su cara, local casi vacío, tonos oscuros y cálidos, poca profundidad de campo, cámara que se acerca lentamente."
- **escena2.mp4:** "Montaje cinematográfico hiperrealista, vertical 9:16. Varias personas en distintos lugares (café, calle de noche, sofá en casa) buscando productos en su celular, primeros planos de manos y pantallas iluminadas, tonos oscuros, luces de ciudad desenfocadas, movimiento de cámara suave."

## Renderizar

```bash
npm install
CHROME=/ruta/a/chrome npm run render        # salida/publicidad-paginas-web.mp4
npm run estudio                              # vista previa interactiva en el navegador
```

## Videos Tesauro Créditos (25 s c/u)

- `src/tesauro/comun.jsx` (celular con brillo, pastillas, cierre) y `src/tesauro/Videos.jsx` (composiciones `TesauroEstrena` y `TesauroProximo`).
- Celulares recoloreados en `public/tesauro/` (Redmi negro y azul marino, Motorola verde oscuro). Si consigues fotos reales, reemplaza los PNG con el mismo nombre.
- Música: `DUR=25 CORTES=4,9,15,20 SALIDA=public/audio/tesauro-estrena-musica.wav python3 herramientas/musica.py`
- Voz: `public/audio/tesauro-estrena-voz.mp3` / `tesauro-proximo-voz.mp3` (se agregan solas).
- Render: `npx remotion render src/index.jsx TesauroEstrena salida/tesauro-estrena-hoy.mp4 --browser-executable=$CHROME --codec=h264 --crf=18`

## Clips reales gratis (Mixkit)

`herramientas/clip.sh <busqueda-en-ingles> <nombre> [n-resultado] [segundos]` baja un clip libre de derechos de mixkit.co y lo deja vertical en `public/clips/<nombre>.mp4`. Úsalo en una escena con `<ClipIA nombre="<nombre>" respaldo={...} oscurecer={0.5} />`. No uses los nombres `escena1`/`escena2`: esos los toma el video de páginas web.
