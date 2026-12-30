# Tiendas de demostración · Mundo Online

Dos tiendas en línea completas para mostrar a clientes o adaptar:

| Tienda | Carpeta | Para publicar |
|---|---|---|
| **Alma Urbana** (ropa) | `ropa/` | `publicar/ropa/index.html` |
| **Torque Moto** (accesorios de moto) | `motos/` | `publicar/motos/index.html` |

## Cómo están hechas
Las dos usan **el mismo formato de la tienda de Almacén El Castillo**, en blanco y negro:
- franja de mensaje arriba;
- encabezado con me gusta, logo en el centro, buscador y carrito;
- categorías en botones redondos;
- recuadro **«¿Cuánto quieres gastar?»** con combo sugerido;
- tarjetas con botón «Agregar»;
- detalle con galería por color, tallas y **«Arma tu combo»**;
- panel de carrito y me gusta;
- botón flotante **«Pedir ($total)»** que envía el pedido por WhatsApp;
- pie con reseñas, «Compra fácil y segura», «Visítanos», «Cómo llegar» y «Escríbenos».

Extras:
- **Ropa:** tallas con agotadas y guía de tallas.
- **Motos:** recuadro «¿Qué moto tienes?» con compatibilidad por producto y tabla de tallas de casco.

## Archivos
- `plantilla/tienda.html`: diseño y funciones comunes (un solo lugar para cambiar el estilo de las dos).
- `plantilla/ropa.js` y `plantilla/motos.js`: datos de cada tienda (productos, precios, contacto, reseñas).
- `python3 construir.py`: genera `ropa/index.html`, `motos/index.html` y la versión para publicar en `publicar/`.

## Para adaptarla a un cliente real
1. En `plantilla/<tienda>.js`, cambia el nombre, la franja, el WhatsApp, la dirección, el horario, los productos y las reseñas.
2. Reemplaza las ilustraciones por fotos reales de los productos.
3. Ejecuta `python3 construir.py` y sube `publicar/<tienda>` a Netlify (arrastrar y soltar en app.netlify.com/drop).

Todo el contenido (productos, precios, contactos y reseñas) es de ejemplo.

## Asistente de dudas (en las tres páginas)
Cada página tiene un botón **«¿Dudas? Pregúntame»** abajo a la izquierda. El asistente responde sobre envíos, pagos, cambios, tallas, horarios, precios y productos; en Torque Moto también sobre la compatibilidad con cada moto. Si no sabe algo, ofrece WhatsApp.

- **Sin configurar nada:** responde con la información de la tienda (`asistente/conocimiento.py` y el catálogo). Funciona en cualquier hosting y no cuesta nada.
- **Con IA (Claude):**
  1. Publica la carpeta completa `publicar/<tienda>` en Netlify desde Git o con `netlify deploy`. El modo arrastrar y soltar no instala funciones.
  2. En *Site settings → Environment variables* agrega `ANTHROPIC_API_KEY`, la clave de console.anthropic.com.
  3. Opcional: `CLAUDE_MODELO=claude-haiku-5-5` para gastar mucho menos (por defecto usa `claude-opus-5-5`).

  Con eso, la función `/api/asistente` responde con IA usando solo la información de la tienda. Si falla, el asistente vuelve a las respuestas automáticas.

Para cambiar lo que sabe cada asistente, edita `asistente/conocimiento.py` y ejecuta `python3 construir.py`.
