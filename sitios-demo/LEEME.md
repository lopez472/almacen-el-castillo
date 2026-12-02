# Tiendas de demostración · Mundo Online

Dos tiendas en línea completas para mostrar a clientes o adaptar:

| Tienda | Carpeta | Para publicar |
|---|---|---|
| **Alma Urbana** (ropa) | `ropa/` | `publicar/ropa/index.html` |
| **Torque Moto** (accesorios de moto) | `motos/` | `publicar/motos/index.html` |

## Qué incluye cada una
- **Venta:** catálogo con búsqueda, filtros y orden; ficha de producto con colores y tallas u opciones, y botón de pregunta por WhatsApp.
- **Compra:** carrito con barra de envío gratis y pedido completo por WhatsApp (productos, total, datos de entrega y forma de pago).
- **Confianza:**
  - medios de pago colombianos (contraentrega, Nequi, Daviplata, PSE, tarjeta);
  - envíos, cambios y garantía;
  - preguntas frecuentes, incluido el derecho de retracto de la Ley 1480;
  - reseñas;
  - ubicación con botón «Cómo llegar» y horario.
- **Legal:** política de datos (Ley 1581), términos y enlace a la SIC.
- **SEO:** título, descripción, Open Graph y datos estructurados para Google (ClothingStore y AutoPartsStore).
- **Diseño:** adaptado a celular, modo oscuro y botón flotante de WhatsApp. La bolsa o el carrito se recuerdan en el navegador.
- **Ropa:** guía de tallas, favoritos y suscripción al club con cupón.
- **Motos:** buscador «¿Qué moto tienes?» por marca, modelo y año, compatibilidad por producto, certificación de cascos, calculadora de talla de casco, taller con servicios e instalación gratis.

## Para adaptarla a un cliente real
1. Cambia el número de WhatsApp (`const WA = ...` y los enlaces `wa.me`), la dirección, el horario, el NIT y el correo.
2. Edita la lista de productos `const P = [...]` (nombre, precio, colores, tallas).
3. Reemplaza las ilustraciones por fotos reales de los productos.
4. Reemplaza las reseñas de ejemplo por reseñas reales de clientes.
5. Ejecuta `python3 empaquetar.py` y sube la carpeta `publicar/<tienda>` a Netlify (arrastrar y soltar en app.netlify.com/drop).

Todo el contenido (productos, precios, contactos y reseñas) es de ejemplo.
