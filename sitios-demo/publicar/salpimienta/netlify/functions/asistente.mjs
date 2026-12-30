// Asistente con IA (Claude) para la tienda. Netlify Functions v2.
// Requiere la variable de entorno ANTHROPIC_API_KEY en Netlify (Site settings → Environment variables).
// Opcional: CLAUDE_MODELO (por defecto claude-opus-5-5; claude-haiku-5-5 es mucho más económico).
import Anthropic from "@anthropic-ai/sdk";
import conocimiento from "./conocimiento.mjs";

const cop = (n) => "$" + Math.round(Number(n) || 0).toLocaleString("es-CO");
const catalogo = (conocimiento.productos || []).map((p) =>
  `- ${p.nombre}: ${cop(p.precio)}${p.antes ? ` (antes ${cop(p.antes)})` : ""}` +
  `${p.opciones ? `; ${p.opciones.titulo}: ${p.opciones.valores.join(", ")}` : ""}` +
  `${p.universal === false && p.motos ? `; compatible con: ${p.motos.join(", ")}` : ""}` +
  `${p.desc ? `. ${p.desc}` : ""}`).join("\n");
const faq = (conocimiento.faq || []).map((f) => `- ${f.r}`).join("\n");

const SISTEMA = `Eres el asistente virtual de ${conocimiento.nombre}, ${conocimiento.descripcion}.
Respondes dudas de clientes en español de Colombia, con calidez y en 1 a 4 frases cortas.
Usa SOLO la información de abajo. Si no está, di que no lo sabes y sugiere escribir por WhatsApp${conocimiento.whatsapp ? ` (${conocimiento.whatsapp})` : ""}.
Nunca inventes precios, descuentos, tiempos, garantías ni disponibilidad. No hables de temas ajenos a la tienda.
Cuando el cliente quiera comprar o agendar, explícale cómo hacerlo en la página.

INFORMACIÓN DE LA TIENDA:
${faq}

CATÁLOGO:
${catalogo}`;

const cliente = new Anthropic();

export default async (req) => {
  if (req.method !== "POST") return new Response("Método no permitido", { status: 405 });
  let datos;
  try { datos = await req.json(); } catch { return Response.json({ error: "JSON inválido" }, { status: 400 }); }
  const mensajes = (Array.isArray(datos?.mensajes) ? datos.mensajes : [])
    .filter((m) => (m.role === "user" || m.role === "assistant") && typeof m.content === "string")
    .slice(-10)
    .map((m) => ({ role: m.role, content: m.content.slice(0, 500) }));
  while (mensajes.length && mensajes[0].role !== "user") mensajes.shift();
  if (!mensajes.length || mensajes[mensajes.length - 1].role !== "user")
    return Response.json({ error: "Falta la pregunta" }, { status: 400 });

  try {
    const r = await cliente.beta.messages.create({
      model: process.env.CLAUDE_MODELO || "claude-opus-5-5",
      max_tokens: 600,
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default",
      output_config: { effort: "low" },
      system: SISTEMA,
      messages: mensajes,
    });
    if (r.stop_reason === "refusal") return Response.json({ error: "rechazo" }, { status: 502 });
    const texto = r.content.filter((b) => b.type === "text").map((b) => b.text).join("").trim();
    if (!texto) return Response.json({ error: "sin respuesta" }, { status: 502 });
    return Response.json({ respuesta: texto });
  } catch (e) {
    console.error("Error del asistente:", e?.status, e?.message);
    return Response.json({ error: "no disponible" }, { status: 503 });
  }
};

export const config = { path: "/api/asistente" };
