# 🎬 Fábrica de videos IA · Mundo Online

Produce **2 videos verticales animados por día** (7:00 a. m. y 5:00 p. m., hora Colombia)
para vender páginas web. Todo corre en **GitHub Actions**: no necesitas tener el computador
encendido. Los videos **quedan pendientes de tu aprobación**; nada se publica solo.

---

## 1. Cómo funciona

```
 GitHub Actions (cron en UTC)
 10:00 UTC = 5:00 a. m. COL ─┐            20:00 UTC = 3:00 p. m. COL ─┐
                             ▼                                         ▼
 ┌──────────────────────────────────────────────────────────────────────────┐
 │ 0. Radar viral     TikTok + Instagram: videos con IA de +2 M vistas y    │
 │                    análisis de por qué funcionan (Apify + Claude)        │
 │ 1. Investigación   Claude + búsqueda web: fechas comerciales, tendencias │
 │ 2. Ideas           6 ideas nuevas, comparadas con los últimos 60 días    │
 │ 3. Filtro          descarta repetidas (similitud local + juicio de IA)   │
 │ 4. Guion           gancho 2 s → historia → problema → web → CTA          │
 │ 5. Control         rúbrica 1-10; reescribe hasta 2 veces; si no, otra idea│
 │ 6. Voces           una voz por personaje, con tiempos por palabra        │
 │ 7. Escenas         imagen IA (personaje consistente) → animación IA      │
 │ 8. Montaje         transiciones, subtítulos dinámicos, música, efectos,  │
 │                    tarjeta final, logo, 4K H.264, -14 LUFS              │
 │ 9. Verificación    resolución, duración, audio, video≈audio, sin negro   │
 │10. Guardado        MP4 → Releases · guion/textos/estado → rama datos     │
 │11. Aviso           issue de aprobación + Telegram (con el video)         │
 └──────────────────────────────────────────────────────────────────────────┘
                 Panel web (GitHub Pages) · aprobar / rechazar
```

| Pieza | Servicio | ¿Obligatorio? |
|---|---|---|
| Ideas, guiones, evaluación, textos para redes | **Claude API** (Anthropic), modelo `claude-opus-5-5` | Sí |
| Investigación de tendencias | Búsqueda web de Claude (misma cuenta) | Incluido (se puede apagar) |
| Radar viral TikTok + Instagram | **Apify** (datos públicos) + análisis de Claude | Recomendado |
| Imágenes de escenas y personajes | **Replicate** · `flux-1.1-pro` y `flux-kontext-pro` | Sí |
| Animación de escenas | **Replicate** · `kling-v2.1` (imagen → video) | Sí en modo `video` |
| Voces en español latino | Microsoft Edge TTS (gratis, voces es-CO/es-MX) | Incluido |
| Voces premium | ElevenLabs | Opcional |
| Edición y montaje | ffmpeg + libass (en el runner de GitHub), exporta en **4K** | Incluido |
| Escalado a 4K de imágenes | **Replicate** · `real-esrgan` | Incluido en 4K |
| Almacenamiento | GitHub Releases (MP4) + rama `fabrica-datos` | Incluido |
| Panel de control | GitHub Pages | Incluido |
| Notificaciones | Issue de GitHub + Telegram (+ webhook Discord/Slack) | Telegram opcional |

Los nombres de los modelos de Replicate se cambian en `config/marca.yaml`. El sistema lee el
esquema publicado de cada modelo y arma los parámetros que ese modelo acepta, así que puedes
cambiar a otro modelo de imagen→video (por ejemplo uno más nuevo o más barato) sin tocar código.

---

## 2. Lo que tienes que configurar (una sola vez)

### Paso 1 · Unir este código a la rama principal
Las tareas programadas de GitHub **solo corren desde la rama principal** (`main`).
Une la rama `claude/ai-video-factory-automation-10ybon` a `main` (Pull request → Merge).
La tienda en Netlify no se reconstruye por estos cambios (ver `netlify.toml`).

### Paso 2 · Cuenta de Anthropic (Claude) → `ANTHROPIC_API_KEY`
1. Entra a **console.anthropic.com** y crea una cuenta.
2. *Settings → Billing*: agrega una tarjeta y compra créditos (empieza con 10–20 USD).
3. *Settings → API Keys → Create Key*. Copia la clave (empieza por `sk-ant-`).

### Paso 3 · Cuenta de Replicate → `REPLICATE_API_TOKEN`
1. Entra a **replicate.com** e inicia sesión con tu GitHub.
2. *Account → Billing*: agrega una tarjeta (Replicate cobra por uso).
3. *Account → API tokens → Create token*. Copia el token (empieza por `r8_`).

### Paso 4 · Apify para el radar viral → `APIFY_TOKEN` (recomendado)
TikTok e Instagram no tienen una API pública para buscar videos de otras cuentas por número de
vistas. Apify es un servicio que consulta esos datos públicos (vistas, likes, textos, enlaces).
1. Entra a **apify.com** y crea una cuenta (tiene un crédito mensual gratis para probar).
2. Abre y agrega los actores **clockworks/tiktok-scraper** y **apify/instagram-hashtag-scraper**
   (botón *Try for free*). Revisa su precio por resultado en esa misma página.
3. *Settings → API & Integrations → Personal API tokens*: copia tu token.
4. Guárdalo como secret `APIFY_TOKEN`.

Ten presente que extraer datos de TikTok e Instagram con estas herramientas puede ir contra
sus condiciones de uso; el uso de Apify es decisión tuya. La fábrica solo lee datos públicos,
**no descarga ni reutiliza los videos** y crea historias propias.

### Paso 5 · Telegram para recibir cada video en el celular (recomendado)
1. En Telegram abre **@BotFather**, escribe `/newbot`, ponle un nombre. Te da un **token**.
2. Abre tu bot nuevo y escríbele cualquier mensaje (por ejemplo "hola").
3. En el navegador abre `https://api.telegram.org/bot<TOKEN>/getUpdates` y busca
   `"chat":{"id": 123456789` → ese número es tu **chat id**.

### Paso 6 · Guardar las claves en GitHub
En el repositorio: **Settings → Secrets and variables → Actions → New repository secret**.

| Secret | Valor |
|---|---|
| `ANTHROPIC_API_KEY` | clave de Anthropic |
| `REPLICATE_API_TOKEN` | token de Replicate |
| `APIFY_TOKEN` | token de Apify (radar viral) |
| `TELEGRAM_BOT_TOKEN` | token de @BotFather (opcional) |
| `TELEGRAM_CHAT_ID` | tu chat id (opcional) |
| `ELEVENLABS_API_KEY` | solo si usas ElevenLabs (opcional) |
| `NOTIFICACION_WEBHOOK_URL` | webhook de Discord o Slack (opcional) |

En la pestaña **Variables** (misma pantalla) agrega tus datos de contacto para la tarjeta final:

| Variable | Ejemplo |
|---|---|
| `MARCA_WHATSAPP` | `+57 300 000 0000` |
| `MARCA_SITIO_WEB` | `mundoonline.com.co` |
| `MARCA_USUARIO` | `@mundoonline` |
| `MODO_ANIMACION` | `video` o `imagen` (opcional; si no, usa `marca.yaml`) |

### Paso 7 · Activar el panel (GitHub Pages)
**Settings → Pages → Build and deployment → Source: GitHub Actions.**
El panel queda en `https://lopez472.github.io/almacen-el-castillo/`.

### Paso 8 · Primera prueba
**Actions → "Fábrica de videos IA" → Run workflow**. Para gastar poco en la primera prueba
elige `modo_animacion = imagen`. Tarda ~5–10 min en modo imagen y ~15–30 min en modo video.

### Opcional · Voces premium con ElevenLabs
1. Crea cuenta en **elevenlabs.io** (plan Starter o Creator).
2. En *Voices → Voice Library* filtra por *Spanish* y acento *Latin American / Colombian*,
   agrega las voces que te gusten y copia su **Voice ID**.
3. Pégalos en `config/marca.yaml` (campo `elevenlabs_voice_id` de cada voz) y guarda la
   clave como secret `ELEVENLABS_API_KEY`. Las voces sin ID siguen usando Edge TTS.

### Logo, resolución y música
- **Logo:** ya está integrado (`assets/logo-mundo-online*.png`): aparece grande en la tarjeta
  final y pequeño arriba a la derecha durante el video (`marca_de_agua: true/false`).
- **Resolución:** `resolucion: "4k"` (2160x3840) por defecto en `marca.yaml`; cámbiala a
  `"1080p"` si prefieres archivos más livianos y producción más rápida. También se puede
  elegir en *Run workflow* o con la variable `RESOLUCION`. En 4K, Telegram recibe una vista
  previa en 1080p (su límite es 50 MB) y el archivo 4K completo queda en Releases.
  Ten en cuenta que los modelos de IA generan a menor resolución: las imágenes se agrandan con
  un escalador IA y los clips animados con un filtro de alta calidad. Instagram, TikTok y
  Facebook recomprimen al publicar, así que la ventaja del 4K se nota sobre todo al editar o
  reutilizar el material.
- Música: pon pistas libres de derechos en `assets/musica/` (ver `assets/musica/LEEME.md`).

---

## 3. Radar viral

Antes de cada producción (5:00 a. m. y 3:00 p. m.) la fábrica:
1. Busca en TikTok (hashtags + búsquedas) e Instagram (hashtags de Reels) del nicho:
   negocios, emprendimiento, marketing, páginas web, animación con IA.
2. Se queda solo con los videos que **superan 2 millones de vistas**, fueron **publicados en los
   últimos 45 días** y están **hechos o animados con IA** (según texto y hashtags).
3. Claude analiza cada uno (también su portada): por qué funciona, tipo de gancho, formato,
   estructura, estilo visual y cómo adaptarlo a páginas web. Además resume los patrones y ganchos
   comunes y propone ideas adaptadas.
4. El guionista usa esos patrones en al menos la mitad de las ideas del día, con historia,
   personajes y chistes propios. Cada video guarda en qué se inspiró.

Resultado: aviso por Telegram con los 5 más vistos y la pestaña **📡 Radar viral** del panel,
con enlace a cada original. También puedes lanzarlo a mano en *Actions → "Fábrica · radar viral"*.
Umbral, días, hashtags y búsquedas se cambian en `marca.yaml` (sección `radar`). Si Apify falla
o no hay token, el video se produce igual sin el radar.

> Copiar patrones probados sube las probabilidades, pero **ningún sistema puede garantizar
> 100 000 o 1 000 000 de vistas**: también influyen la cuenta, la constancia, el horario y el
> algoritmo de cada red. Usa el panel para ver qué patrones te funcionan y rechaza (con motivo)
> lo que no te guste, para que la fábrica aprenda.

## 4. Revisar y aprobar

Cada video llega así:
- **Telegram**: el video + título + enlace para aprobar.
- **Issue de GitHub** con miniatura, enlace al MP4, guion y textos para Instagram, TikTok y
  Facebook. Comenta:
  - `/aprobar`
  - `/rechazar el gancho no da risa` → la fábrica usa el motivo para mejorar las próximas ideas.
  - `/publicado` cuando ya lo subiste.
- **Panel web**: todos los videos con reproductor, estado, fecha, guion, idea utilizada,
  ideas candidatas descartadas, descripciones con botón *Copiar*, historial y botones de
  aprobar/rechazar. Para usar los botones, toca **🔑 Acceso** y pega un token *fine-grained*
  de GitHub (github.com/settings/personal-access-tokens → solo este repositorio →
  permiso **Actions: Read and write**).

Estados: `Pendiente de aprobación` → `Aprobado` → `Publicado` (o `Rechazado`). Si algo falla
queda en `Falló la producción` con el error y te llega un aviso.

> **Importante:** este repositorio es **público**: el panel, los guiones y los MP4 se pueden ver
> por cualquiera que tenga el enlace. Si prefieres privacidad, cambia el repositorio a privado
> (GitHub Pages en repos privados requiere un plan pago de GitHub).

---

## 5. Dónde queda cada cosa

- **MP4**: *Releases* del repositorio, una por día (`videos-2026-12-01`), archivo
  `2026-12-01-0700.mp4`. Además, copia de respaldo 30 días en los *artifacts* de cada ejecución.
- **Rama `fabrica-datos`** → `datos/AAAA-MM-DD/<id>/`:
  `registro.json` (estado y métricas), `guion.json`, `idea.json` (idea elegida, candidatas,
  evaluaciones, tendencias del día), `descripcion.md`, `publicacion.json`, `subtitulos.ass`,
  `miniatura.jpg`. Personajes del elenco: `datos/personajes/*.jpg`.
  Radar viral: `datos/tendencias/` (`ultimo.json`, `ultimo.md` y un archivo por búsqueda).

---

## 6. Costos aproximados (verifícalos en cada servicio)

El registro de cada video guarda los tokens de Claude y el número de generaciones en Replicate
para que veas el gasto real. Referencias aproximadas:

- **Claude** (`claude-opus-5-5`, 4 USD / 20 USD por millón de tokens de entrada/salida): unos
  0,4–0,9 USD por video (ideas + evaluación + guion + reescrituras + búsqueda web).
- **Replicate** – revisa el precio en la página de cada modelo. Por video: 5–8 imágenes y, en
  modo `video`, 5–8 clips de 5 s. El modo `video` es la parte más cara (de varios dólares por
  video según el modelo); el modo `imagen` cuesta centavos.
- **Apify** (radar): se paga por resultado; con la configuración por defecto se revisan
  hasta ~700 resultados por búsqueda, dos veces al día. Revisa el precio de cada actor y baja
  `max_resultados` o `refrescar_horas: 24` (una búsqueda diaria) si quieres gastar menos.
- **Edge TTS, GitHub Actions** (repos públicos), **Pages, Releases, Telegram**: sin costo.

Para bajar costos: `modo_animacion: imagen`, o `escenas_animadas_max: 3` (anima solo las 3
primeras escenas, incluido el gancho, y el resto usa movimiento de cámara), o un modelo
imagen→video más económico en `modelos.video`.

---

## 7. Ajustes frecuentes (`config/marca.yaml`)

- Personajes recurrentes (Webi, Don Ramiro, Lupita, Carlos): agrega o edita su apariencia y voz.
- `estilo_visual`: el look de todas las escenas.
- `puntaje_minimo` / `puntaje_rescate`: qué tan exigente es el control de calidad.
- `dias_sin_repetir`, `ideas_candidatas`, `duracion_min/max`, `investigar_tendencias`.
- Horarios: cambia los `cron` en `.github/workflows/fabrica-videos.yml` (en UTC = hora
  Colombia + 5) y `franjas` en `marca.yaml`.

---

## 8. Desarrollo local

```bash
cd fabrica-videos
pip install -r requirements.txt          # requiere ffmpeg instalado
python -m pytest -q tests                # pruebas sin servicios externos
export ANTHROPIC_API_KEY=... REPLICATE_API_TOKEN=...
python -m fabrica producir --franja manana
python -m fabrica estado
python -m fabrica radar --forzar          # requiere APIFY_TOKEN
python -m fabrica revisar --id 2026-12-01-0700 --accion aprobar
python -m fabrica panel --salida _site
```

Las pruebas usan dobles locales (en `tests/`) solo para reemplazar las llamadas de red; el
montaje, subtítulos, verificación, registro y panel se ejecutan de verdad.

### Limitaciones conocidas
- Los campos de los actores de Apify no se pudieron comprobar en vivo durante el desarrollo;
  el sistema reconoce varios nombres posibles y, si un actor cambia, registra en el log los
  campos que recibió. La entrada de cada actor se puede ajustar en `marca.yaml` sin tocar código.
- Edge TTS usa el servicio de voz de Microsoft Edge sin cuenta; es estable pero no tiene
  garantía oficial. Si alguna vez falla, configura ElevenLabs.
- GitHub puede retrasar unos minutos las tareas programadas en horas pico.
- Los modelos de IA a veces generan manos o caras imperfectas: por eso cada video pasa por tu
  aprobación antes de publicarse.
