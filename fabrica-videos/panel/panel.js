/* Panel de control de la Fábrica de videos IA · Mundo Online */
const $ = (s) => document.querySelector(s);
let CONFIG = { repo: "", flujo_revision: "fabrica-revisar.yml", estados: {} };
let VIDEOS = [];
let filtro = "pendiente_aprobacion";

const leerToken = () => { try { return localStorage.getItem("fabrica_token") || ""; } catch { return ""; } };
const guardarToken = (t) => { try { t ? localStorage.setItem("fabrica_token", t) : localStorage.removeItem("fabrica_token"); } catch {} };

function toast(msg, ms = 3500) {
  const t = $("#toast"); t.textContent = msg; t.style.display = "block";
  clearTimeout(toast._t); toast._t = setTimeout(() => (t.style.display = "none"), ms);
}
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

async function cargar() {
  try { CONFIG = await (await fetch("config.json", { cache: "no-store" })).json(); } catch {}
  const r = await fetch("datos/videos.json", { cache: "no-store" });
  VIDEOS = r.ok ? (await r.json()).videos : [];
  if (!VIDEOS.some((v) => v.estado === filtro)) filtro = "todos";
  pintar();
}

function pintarResumen() {
  const cuenta = {};
  VIDEOS.forEach((v) => (cuenta[v.estado] = (cuenta[v.estado] || 0) + 1));
  const orden = ["pendiente_aprobacion", "aprobado", "publicado", "rechazado", "fallido", "produciendo"];
  const chips = [`<span class="chip ${filtro === "todos" ? "activo" : ""}" data-f="todos">Todos<b>${VIDEOS.length}</b></span>`]
    .concat(orden.filter((e) => cuenta[e]).map((e) =>
      `<span class="chip ${filtro === e ? "activo" : ""}" data-f="${e}">${esc(CONFIG.estados[e] || e)}<b>${cuenta[e]}</b></span>`));
  $("#resumen").innerHTML = chips.join("");
  document.querySelectorAll(".chip").forEach((c) => (c.onclick = () => { filtro = c.dataset.f; pintar(); }));
}

function tarjeta(v) {
  const media = v.video_url
    ? `<video controls preload="none" playsinline poster="${esc(v.miniatura || "")}" src="${esc(v.video_url)}"></video>`
    : v.miniatura ? `<img src="${esc(v.miniatura)}" alt="">` : `<span style="color:#888">sin video</span>`;
  const puede = !!CONFIG.repo;
  const acciones = [];
  if (["pendiente_aprobacion", "rechazado"].includes(v.estado)) acciones.push(`<button class="ok" data-a="aprobar">✅ Aprobar</button>`);
  if (["pendiente_aprobacion", "aprobado"].includes(v.estado)) acciones.push(`<button class="no" data-a="rechazar">🗑️ Rechazar</button>`);
  if (v.estado === "aprobado") acciones.push(`<button class="pub" data-a="publicado">🚀 Publicado</button>`);
  if (v.video_url) acciones.push(`<a href="${esc(v.video_url)}" download><button>⬇️ Descargar</button></a>`);
  if (v.issue_url) acciones.push(`<a href="${esc(v.issue_url)}" target="_blank" rel="noopener"><button>💬 Issue</button></a>`);
  const pub = v.publicacion || {};
  const copiar = (k, txt) => txt ? `<p><b>${k}</b> <button data-copiar="${esc(k)}">Copiar</button></p><pre data-txt="${esc(k)}">${esc(txt)}</pre>` : "";
  return `<article class="card" data-id="${esc(v.id)}">
    <div class="media">${media}</div>
    <div class="cuerpo">
      <div><span class="estado e-${esc(v.estado)}">${esc(CONFIG.estados[v.estado] || v.estado)}</span></div>
      <h2>${esc(v.titulo)}</h2>
      <div class="meta">📅 Publicar ${esc(v.fecha)} · ${esc(v.hora_publicacion)} (Colombia)<br>
        ⏱ ${esc(v.duracion ?? "–")} s · Guion ${esc(v.puntaje_guion ?? "–")}/10 ${v.calidad_justa ? "· calidad justa" : ""}<br>
        🛠 Producido ${esc((v.creado_en || "").replace("T", " ").slice(0, 16))} · ${esc(v.formato || "")}</div>
      ${v.error ? `<pre>${esc(v.error)}</pre>` : ""}
      ${(v.avisos || []).map((a) => `<div class="aviso">⚠️ ${esc(a)}</div>`).join("")}
      ${v.premisa ? `<details><summary>💡 Idea utilizada</summary><p>${esc(v.premisa)}</p>${v.inspiracion ? `<p class="meta"><b>Inspiración:</b> ${esc(v.inspiracion)}</p>` : ""}<div class="ideas" data-carga="idea"></div></details>` : ""}
      ${v.carpeta ? `<details><summary>📝 Guion</summary><div data-carga="guion">Cargando…</div></details>` : ""}
      ${pub.instagram ? `<details><summary>📣 Descripciones y hashtags</summary>
        ${copiar("Instagram", pub.instagram)}${copiar("TikTok", pub.tiktok)}${copiar("Facebook", pub.facebook)}</details>` : ""}
      ${(v.historial || []).length ? `<details><summary>🕓 Historial</summary>${v.historial.map((h) =>
        `<div class="meta">${esc((h.fecha || "").replace("T", " ").slice(0, 16))} · ${esc(CONFIG.estados[h.estado] || h.estado)} ${h.nota ? "· " + esc(h.nota) : ""}</div>`).join("")}</details>` : ""}
      <div class="acciones">${puede ? acciones.join("") : ""}</div>
    </div></article>`;
}

function pintar() {
  pintarResumen();
  let lista = VIDEOS.filter((v) => filtro === "todos" || v.estado === filtro);
  const asc = $("#orden").value === "asc";
  lista.sort((a, b) => (a.fecha + a.hora_publicacion).localeCompare(b.fecha + b.hora_publicacion) * (asc ? 1 : -1));
  $("#grid").innerHTML = lista.map(tarjeta).join("");
  $("#vacio").hidden = lista.length > 0;
  document.querySelectorAll(".card").forEach(enlazar);
}

function enlazar(card) {
  const v = VIDEOS.find((x) => x.id === card.dataset.id);
  card.querySelectorAll("[data-a]").forEach((b) => (b.onclick = () => accion(v, b.dataset.a, b)));
  card.querySelectorAll("[data-copiar]").forEach((b) => (b.onclick = async () => {
    const pre = card.querySelector(`pre[data-txt="${b.dataset.copiar}"]`);
    try { await navigator.clipboard.writeText(pre.textContent); toast("Copiado ✔"); } catch { toast("No se pudo copiar"); }
  }));
  card.querySelectorAll("details").forEach((d) => d.addEventListener("toggle", () => d.open && cargarDetalle(v, d), { once: true }));
}

async function cargarDetalle(v, d) {
  const g = d.querySelector('[data-carga="guion"]');
  if (g) {
    try {
      const guion = await (await fetch(`${v.carpeta}/guion.json`)).json();
      g.innerHTML = `<p><b>Gancho:</b> ${esc(guion.texto_gancho)}</p>` + guion.escenas.map((e) =>
        `<p><b>Escena ${e.numero} · ${esc(e.proposito)}</b>${e.texto_pantalla ? ` <i>[${esc(e.texto_pantalla)}]</i>` : ""}<br>` +
        e.lineas.map((l) => `<span class="linea"><i>${esc(l.hablante)}:</i> ${esc(l.texto)}</span>`).join("<br>") + `</p>`).join("");
    } catch { g.textContent = "No se pudo cargar el guion."; }
  }
  const i = d.querySelector('[data-carga="idea"]');
  if (i) {
    try {
      const datos = await (await fetch(`${v.carpeta}/idea.json`)).json();
      const cand = ((datos.bitacora || []).find((b) => b.paso === "ideas") || {}).candidatas || [];
      i.innerHTML = cand.length ? `<p class="meta">Ideas candidatas de ese día:</p>` + cand.map((c) =>
        `<div class="idea ${c.descartada ? "desc" : ""}" title="${esc(c.descartada || "")}">${esc(c.titulo)} · ${esc(c.puntaje ?? "–")}</div>`).join("") : "";
    } catch {}
  }
}

async function accion(v, a, boton) {
  const token = leerToken();
  if (!token) { $("#dlgToken").showModal(); return; }
  let nota = "";
  if (a === "rechazar") {
    nota = prompt("¿Por qué lo rechazas? (la fábrica aprende de esto)") ?? null;
    if (nota === null) return;
  }
  boton.disabled = true;
  try {
    const r = await fetch(`https://api.github.com/repos/${CONFIG.repo}/actions/workflows/${CONFIG.flujo_revision}/dispatches`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}`, Accept: "application/vnd.github+json" },
      body: JSON.stringify({ ref: "main", inputs: { id: v.id, accion: a, nota } }),
    });
    if (r.status === 204) toast("Orden enviada ✔ El panel se actualiza en 1-2 minutos.", 6000);
    else toast(`GitHub respondió ${r.status}. Revisa el token.`, 6000);
  } catch (e) { toast("Error de red: " + e.message); }
  boton.disabled = false;
}

// ── Radar viral ───────────────────────────────────────────
const fmt = (n) => n >= 1e6 ? (n / 1e6).toFixed(1) + " M" : n >= 1e3 ? Math.round(n / 1e3) + " K" : String(n || 0);
const lista = (xs) => (xs || []).length ? `<ul>${xs.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : `<p class="meta">Sin datos.</p>`;

async function cargarRadar() {
  const cont = $("#vistaRadar");
  cont.innerHTML = `<p class="meta">Cargando radar…</p>`;
  let r;
  try {
    const resp = await fetch("datos/tendencias/ultimo.json", { cache: "no-store" });
    if (!resp.ok) throw new Error();
    r = await resp.json();
  } catch {
    cont.innerHTML = `<div class="vacio">Todavía no hay radar viral. Se genera antes de cada producción (requiere el secret APIFY_TOKEN).</div>`;
    return;
  }
  const a = r.analisis || {};
  const ideas = (a.ideas_adaptadas || []).map((i) => `${i.titulo}: ${i.premisa}`);
  const tarjetas = (r.virales || []).map((v) => {
    const an = v.analisis || {};
    return `<article class="card viral"><div class="cuerpo">
      <div><span class="red ${esc(v.plataforma)}">${esc(v.plataforma)}</span> <span class="meta">@${esc(v.autor)} · ${esc((v.fecha || "").slice(0, 10))}</span></div>
      <div class="vistas">${fmt(v.vistas)} vistas</div>
      <div class="meta">❤️ ${fmt(v.likes)} · 💬 ${fmt(v.comentarios)} · 🔁 ${fmt(v.compartidos)} · interacción ${esc(v.interaccion)}%</div>
      <p style="margin:4px 0">${esc((v.texto || "").slice(0, 180))}</p>
      ${an.por_que_funciona ? `<dl><dt>Por qué funciona</dt><dd>${esc(an.por_que_funciona)}</dd>
        <dt>Gancho</dt><dd>${esc(an.tipo_de_gancho)}</dd><dt>Formato</dt><dd>${esc(an.formato)}</dd>
        <dt>Cómo adaptarlo a páginas web</dt><dd>${esc(an.como_adaptarlo_a_paginas_web)}</dd></dl>` : ""}
      <div class="acciones"><a href="${esc(v.url)}" target="_blank" rel="noopener"><button>▶️ Ver original</button></a></div>
    </div></article>`;
  }).join("");
  cont.innerHTML = `<div class="radar-cab"><h2>📡 Radar viral</h2>
      <div class="meta">Actualizado ${esc((r.creado_en || "").replace("T", " ").slice(0, 16))} UTC ·
      ${r.revisados} videos revisados · cumplen ≥ ${fmt(r.criterios.umbral_vistas)} vistas, hechos con IA,
      últimos ${esc(r.criterios.dias_max)} días: TikTok <b>${r.virales_por_red.tiktok}</b>, Instagram <b>${r.virales_por_red.instagram}</b></div>
      ${(r.errores || []).map((e) => `<div class="aviso">⚠️ ${esc(e)}</div>`).join("")}</div>
    <div class="cols">
      <div class="radar-cab"><b>🏆 Patrones ganadores</b>${lista(a.patrones_ganadores)}</div>
      <div class="radar-cab"><b>🪝 Ganchos que funcionan</b>${lista(a.ganchos_que_funcionan)}</div>
      <div class="radar-cab"><b>💡 Ideas adaptadas a páginas web</b>${lista(ideas)}</div>
      <div class="radar-cab"><b>🚫 Evitar</b>${lista(a.evitar)}</div>
    </div>
    <div class="grid">${tarjetas || `<div class="vacio">Ningún video cumplió los filtros en esta búsqueda.</div>`}</div>`;
}

function mostrar(vista) {
  const radar = vista === "radar";
  $("#vistaVideos").hidden = radar; $("#vistaRadar").hidden = !radar; $("#orden").hidden = radar;
  $("#tabVideos").className = radar ? "" : "prim"; $("#tabRadar").className = radar ? "prim" : "";
  if (radar) cargarRadar();
}
$("#tabVideos").onclick = () => mostrar("videos");
$("#tabRadar").onclick = () => mostrar("radar");

$("#btnToken").onclick = () => { $("#token").value = leerToken(); $("#dlgToken").showModal(); };
$("#btnGuardar").onclick = () => { guardarToken($("#token").value.trim()); $("#dlgToken").close(); toast("Token guardado en este navegador"); };
$("#btnBorrar").onclick = () => { guardarToken(""); $("#token").value = ""; $("#dlgToken").close(); };
$("#btnRecargar").onclick = () => ($("#vistaRadar").hidden ? cargar() : cargarRadar());
$("#orden").onchange = pintar;
cargar();
