/* Asistente de dudas para las páginas de Mundo Online.
   Se configura con window.ASISTENTE = {nombre, whatsapp, saludo, sugerencias, faq, productos, colores}.
   1) Si el sitio tiene la función /api/asistente (Netlify + Claude), responde con IA.
   2) Si no, o si falla, responde con la información de la tienda (preguntas frecuentes y catálogo). */
(function () {
  "use strict";
  var A = window.ASISTENTE;
  if (!A || document.getElementById("asis-boton")) return;
  var C = Object.assign({ fondo: "#000", texto: "#fff", panel: "#fff", tinta: "#111", suave: "#f2f2f2" }, A.colores || {});
  var historial = [];
  var usarIA = true;

  /* ── utilidades ── */
  function norm(s) {
    return String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9ñ ]/g, " ").replace(/\s+/g, " ").trim();
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  }
  function cop(n) { return "$" + Math.round(Number(n) || 0).toLocaleString("es-CO"); }
  function linkWA(t) { return A.whatsapp ? "https://wa.me/" + A.whatsapp + "?text=" + encodeURIComponent(t || "Hola, tengo una pregunta") : ""; }
  var VACIAS = { el: 1, la: 1, los: 1, las: 1, un: 1, una: 1, de: 1, del: 1, que: 1, y: 1, en: 1, a: 1, por: 1, para: 1, con: 1, es: 1, mi: 1, me: 1, se: 1, lo: 1, tienen: 1, tiene: 1, hay: 1, como: 1, cual: 1, cuales: 1, quiero: 1, puedo: 1, ustedes: 1, usted: 1, yo: 1, su: 1, sus: 1 };
  function palabras(s) { return norm(s).split(" ").filter(function (w) { return w && !VACIAS[w]; }); }
  function coincide(w, clave) {
    var k = norm(clave);
    if (k.indexOf(" ") >= 0) return false;
    return w === k || (k.length >= 4 && (w.indexOf(k) === 0 || k.indexOf(w) === 0) && Math.min(w.length, k.length) >= 4);
  }

  /* ── motor local: preguntas frecuentes + catálogo ── */
  function responderLocal(pregunta) {
    var q = norm(pregunta), ws = palabras(pregunta);
    if (/^(hola|buenas|buenos dias|buenas tardes|buenas noches|hey|holi)\b/.test(q) && ws.length <= 3)
      return { texto: A.saludo || "¡Hola! ¿En qué te puedo ayudar?" };
    if (/\b(gracias|muchas gracias|listo|perfecto|ok|dale)\b/.test(q) && !/\b(cuanto|precio|vale|cuesta)\b/.test(q) && ws.length <= 4)
      return { texto: "¡Con gusto! Si tienes otra duda, aquí estoy." };

    // Catálogo: productos o servicios que se nombran en la pregunta
    var prods = (A.productos || []).map(function (p) {
      var claves = palabras(p.nombre + " " + (p.claves || "")).filter(function (w) { return w.length >= 3; });
      var s = 0;
      ws.forEach(function (w) { if (claves.some(function (k) { return coincide(w, k) || w === k; })) s++; });
      return { p: p, s: s };
    }).filter(function (x) { return x.s > 0; }).sort(function (a, b) { return b.s - a.s; });

    // Compatibilidad con motos (Torque)
    if (A.motos) {
      var modelo = A.motos.find(function (m) { return norm(m).split(" ").every(function (t) { return q.indexOf(t) >= 0; }); });
      if (modelo) {
        var sirven = (A.productos || []).filter(function (p) { return p.universal || (p.motos || []).indexOf(modelo) >= 0; });
        var esp = sirven.filter(function (p) { return !p.universal; });
        return { texto: "Para tu " + modelo + " te sirven todos los productos universales (cascos, guantes, chaquetas, luces, baúl…)" +
          (esp.length ? " y además: " + esp.map(function (p) { return p.nombre + " (" + cop(p.precio) + ")"; }).join(", ") + "." : ".") +
          " Usa el recuadro «¿Qué moto tienes?» para ver solo lo compatible.", productos: esp.slice(0, 3) };
      }
    }

    // Preguntas frecuentes
    var mejor = null, puntos = 0, frase = false;
    (A.faq || []).forEach(function (f) {
      var s = 0, fr = false;
      f.claves.forEach(function (k) {
        var multi = norm(k).indexOf(" ") >= 0;
        if (multi ? q.indexOf(norm(k)) >= 0 : ws.some(function (w) { return coincide(w, k); })) { s += multi ? 2 : 1; if (multi) fr = true; }
      });
      if (s > puntos) { puntos = s; mejor = f; frase = fr; }
    });

    var preguntaPrecio = /\b(precio|precios|cuanto|vale|valen|cuesta|cuestan|costo)\b/.test(q);
    var preguntaTalla = /\b(talla|tallas|medida|tamano)\b/.test(q);
    if (mejor && (frase || (puntos >= 2 && !prods.length)) && !preguntaPrecio) return { texto: mejor.r };
    if (prods.length && (preguntaPrecio || preguntaTalla || !mejor || prods[0].s >= puntos)) {
      if (prods.length > 1 && prods[0].s > prods[1].s) prods = prods.slice(0, 1);
      var top = prods.slice(0, 3).map(function (x) { return x.p; });
      var p0 = top[0], txt;
      if (preguntaTalla && p0.opciones) txt = p0.nombre + " viene en " + p0.opciones.titulo.toLowerCase() + ": " + p0.opciones.valores.join(", ") + (p0.opciones.agotadas && p0.opciones.agotadas.length ? " (agotada: " + p0.opciones.agotadas.join(", ") + ")" : "") + ".";
      else if (top.length === 1) txt = p0.nombre + " cuesta " + cop(p0.precio) + (p0.antes ? " (antes " + cop(p0.antes) + ")" : "") + "." + (p0.desc ? " " + p0.desc : "");
      else txt = "Esto encontré:";
      return { texto: txt, productos: top };
    }
    if (mejor) return { texto: mejor.r };
    return { texto: "No tengo esa respuesta exacta. " + (A.whatsapp ? "Escríbenos por WhatsApp y un asesor te ayuda enseguida." : "Pregúntame por envíos, pagos, precios u horarios."), wa: true };
  }

  /* ── IA (si el sitio tiene /api/asistente) ── */
  function responderIA(pregunta) {
    if (!usarIA || location.protocol === "file:") return Promise.reject();
    var ctrl = new AbortController(); var t = setTimeout(function () { ctrl.abort(); }, 20000);
    return fetch("/api/asistente", { method: "POST", headers: { "Content-Type": "application/json" }, signal: ctrl.signal,
      body: JSON.stringify({ mensajes: historial.slice(-10) }) })
      .then(function (r) { clearTimeout(t); if (r.status === 404 || r.status === 405) usarIA = false; if (!r.ok) throw 0; return r.json(); })
      .then(function (d) { if (!d || !d.respuesta) throw 0; return { texto: d.respuesta, ia: true }; });
  }

  /* ── interfaz ── */
  var css = "#asis-boton{position:fixed;left:calc(16px + env(safe-area-inset-left,0px));bottom:calc(18px + env(safe-area-inset-bottom,0px));z-index:9998;display:flex;align-items:center;gap:8px;border:2px solid " + C.texto + ";background:" + C.fondo + ";color:" + C.texto + ";padding:11px 16px;border-radius:999px;font:700 15px/1 system-ui,sans-serif;box-shadow:0 6px 18px rgba(0,0,0,.3);cursor:pointer}" +
    "#asis-boton i{width:9px;height:9px;border-radius:50%;background:#22c55e;box-shadow:0 0 0 3px rgba(34,197,94,.3)}" +
    "#asis-panel{position:fixed;z-index:9999;left:calc(12px + env(safe-area-inset-left,0px));bottom:calc(12px + env(safe-area-inset-bottom,0px));width:min(380px,calc(100vw - 24px));height:min(560px,calc(100vh - 100px));background:" + C.panel + ";color:" + C.tinta + ";border-radius:18px;box-shadow:0 16px 50px rgba(0,0,0,.35);display:flex;flex-direction:column;overflow:hidden;font:15px/1.45 system-ui,sans-serif}" +
    "#asis-panel[hidden]{display:none!important}" +
    ".asis-cab{display:flex;align-items:center;gap:10px;padding:14px 14px;background:" + C.fondo + ";color:" + C.texto + "}" +
    ".asis-cab b{display:block;font-size:16px}.asis-cab small{opacity:.75;font-size:12px}" +
    ".asis-ava{width:38px;height:38px;border-radius:50%;background:" + C.texto + ";color:" + C.fondo + ";display:grid;place-items:center;font-weight:900}" +
    ".asis-x{margin-left:auto;background:none;border:0;color:inherit;font-size:22px;cursor:pointer;width:36px;height:36px}" +
    ".asis-msgs{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px;background:" + C.suave + "}" +
    ".asis-m{max-width:86%;padding:10px 13px;border-radius:16px;white-space:pre-wrap;word-wrap:break-word}" +
    ".asis-bot{background:#fff;color:#111;border-top-left-radius:4px;align-self:flex-start;box-shadow:0 1px 2px rgba(0,0,0,.08)}" +
    ".asis-yo{background:" + C.fondo + ";color:" + C.texto + ";border-top-right-radius:4px;align-self:flex-end}" +
    ".asis-prods{display:flex;flex-direction:column;gap:6px;margin-top:8px}" +
    ".asis-prod{display:flex;justify-content:space-between;gap:8px;align-items:center;border:1px solid #e5e5e5;border-radius:10px;padding:7px 9px;font-size:14px;background:#fff;color:#111;text-align:left;cursor:pointer}" +
    ".asis-prod b{white-space:nowrap}" +
    ".asis-wa{display:inline-block;margin-top:8px;background:#25d366;color:#fff;padding:8px 12px;border-radius:999px;text-decoration:none;font-weight:700;font-size:14px}" +
    ".asis-sug{display:flex;gap:6px;overflow-x:auto;padding:8px 10px 0;background:#fff;scrollbar-width:none}" +
    ".asis-sug button{flex:none;border:1px solid #d4d4d4;background:#fff;color:#111;border-radius:999px;padding:6px 11px;font-size:13px;cursor:pointer}" +
    ".asis-form{display:flex;gap:8px;padding:10px;background:#fff;border-top:1px solid #eee}" +
    ".asis-form input{flex:1;min-width:0;border:1.5px solid #d4d4d4;border-radius:999px;padding:10px 14px;font-size:16px;color:#111;background:#fff}" +
    ".asis-form button{border:0;background:" + C.fondo + ";color:" + C.texto + ";border-radius:999px;padding:0 16px;font-weight:700;cursor:pointer}" +
    ".asis-escribe{display:inline-flex;gap:4px}.asis-escribe span{width:7px;height:7px;border-radius:50%;background:#999;animation:asisp 1s infinite}" +
    ".asis-escribe span:nth-child(2){animation-delay:.15s}.asis-escribe span:nth-child(3){animation-delay:.3s}" +
    "@keyframes asisp{0%,100%{opacity:.3}50%{opacity:1}}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  var boton = document.createElement("button");
  boton.id = "asis-boton"; boton.type = "button"; boton.innerHTML = "<i></i>¿Dudas? Pregúntame";
  boton.setAttribute("aria-label", "Abrir asistente de dudas");
  var panel = document.createElement("section");
  panel.id = "asis-panel"; panel.hidden = true; panel.setAttribute("aria-label", "Asistente de " + A.nombre);
  panel.innerHTML = '<div class="asis-cab"><div class="asis-ava">' + esc(A.nombre.charAt(0)) + '</div><div><b>Asistente de ' + esc(A.nombre) +
    '</b><small>Responde al instante</small></div><button class="asis-x" type="button" aria-label="Cerrar">×</button></div>' +
    '<div class="asis-msgs" aria-live="polite"></div><div class="asis-sug"></div>' +
    '<form class="asis-form"><input id="asis-entrada" autocomplete="off" maxlength="300" placeholder="Escribe tu pregunta…" aria-label="Tu pregunta"><button type="submit">Enviar</button></form>';
  document.body.appendChild(boton); document.body.appendChild(panel);
  var msgs = panel.querySelector(".asis-msgs"), entrada = panel.querySelector("#asis-entrada");

  function pintar(rol, r) {
    var d = document.createElement("div");
    d.className = "asis-m " + (rol === "yo" ? "asis-yo" : "asis-bot");
    d.textContent = r.texto;
    if (r.productos && r.productos.length) {
      var box = document.createElement("div"); box.className = "asis-prods";
      r.productos.forEach(function (p) {
        var b = document.createElement("button"); b.type = "button"; b.className = "asis-prod";
        b.innerHTML = "<span>" + esc(p.nombre) + "</span><b>" + cop(p.precio) + "</b>";
        b.onclick = function () { if (typeof window.tiendaAbrir === "function" && p.id != null) { panel.hidden = true; window.tiendaAbrir(p.id); } };
        box.appendChild(b);
      });
      d.appendChild(box);
    }
    if (r.wa && A.whatsapp) {
      var a = document.createElement("a"); a.className = "asis-wa"; a.target = "_blank"; a.rel = "noopener";
      a.href = linkWA("Hola, tengo una pregunta: " + (historial.length ? historial[historial.length - 1].content : "")); a.textContent = "Escribir por WhatsApp";
      d.appendChild(a);
    }
    msgs.appendChild(d); msgs.scrollTop = msgs.scrollHeight;
  }
  function preguntar(texto) {
    texto = String(texto || "").trim().slice(0, 300);
    if (!texto) return;
    pintar("yo", { texto: texto });
    historial.push({ role: "user", content: texto });
    var esp = document.createElement("div"); esp.className = "asis-m asis-bot"; esp.innerHTML = '<span class="asis-escribe"><span></span><span></span><span></span></span>';
    msgs.appendChild(esp); msgs.scrollTop = msgs.scrollHeight;
    responderIA(texto).catch(function () { return responderLocal(texto); }).then(function (r) {
      esp.remove();
      if (r.ia) { r.productos = (A.productos || []).filter(function (p) { return norm(r.texto).indexOf(norm(p.nombre)) >= 0; }).slice(0, 3); }
      pintar("bot", r);
      historial.push({ role: "assistant", content: r.texto });
    });
  }
  panel.querySelector(".asis-sug").innerHTML = (A.sugerencias || []).map(function (s) { return '<button type="button">' + esc(s) + "</button>"; }).join("");
  panel.querySelectorAll(".asis-sug button").forEach(function (b) { b.onclick = function () { preguntar(b.textContent); }; });
  panel.querySelector(".asis-form").onsubmit = function (e) { e.preventDefault(); preguntar(entrada.value); entrada.value = ""; };
  panel.querySelector(".asis-x").onclick = function () { panel.hidden = true; boton.hidden = false; };
  boton.onclick = function () {
    panel.hidden = false; boton.hidden = true;
    if (!msgs.children.length) pintar("bot", { texto: A.saludo || "¡Hola! ¿En qué te puedo ayudar?" });
    setTimeout(function () { entrada.focus(); }, 50);
  };
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) { panel.hidden = true; boton.hidden = false; } });
})();
