import React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing, OffthreadVideo, staticFile, getStaticFiles } from 'remotion';
import { continueRender, delayRender } from 'remotion';
import { COLOR } from '../config';

// Fuentes locales (public/fuentes) para que el render no dependa de internet
export const SORA = 'Sora';
export const INTER = 'Inter';
if (typeof window !== 'undefined' && !window.__fuentes) {
  window.__fuentes = true;
  const espera = delayRender('Cargando fuentes');
  Promise.all([['Sora', 'fuentes/Sora.woff2', '300 700'], ['Inter', 'fuentes/Inter.woff2', '400 700']].map(([n, f, w]) =>
    new FontFace(n, `url(${staticFile(f)}) format('woff2')`, { weight: w }).load().then((ff) => document.fonts.add(ff))))
    .then(() => continueRender(espera)).catch((e) => { console.error(e); continueRender(espera); });
}

export const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const suave = Easing.bezier(0.22, 1, 0.36, 1);       // salida elegante
export const entra = (f, desde, dur = 20) => interpolate(f, [desde, desde + dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: suave });
export const existe = (ruta) => getStaticFiles().some((a) => a.name === ruta);

/* Fondo cinematográfico: negro grafito, grano de película, viñeta y destellos anamórficos */
export const FondoCine = ({ tono = 'neutro', destello = true }) => {
  const f = useCurrentFrame();
  const tinte = tono === 'oro' ? 'rgba(216,180,106,0.10)' : tono === 'azul' ? 'rgba(90,140,255,0.10)' : 'rgba(255,255,255,0.04)';
  return (
    <AbsoluteFill style={{ background: COLOR.negro, overflow: 'hidden' }}>
      <AbsoluteFill style={{ background: `radial-gradient(900px 1100px at 50% 42%, ${tinte}, transparent 70%), radial-gradient(1200px 800px at 50% 110%, rgba(255,255,255,0.05), transparent 70%)` }} />
      {destello && (
        <div style={{ position: 'absolute', left: -200, right: -200, top: 760 + Math.sin(f / 40) * 60, height: 2,
          background: 'linear-gradient(90deg, transparent, rgba(140,180,255,0.0) 20%, rgba(170,200,255,0.45) 50%, rgba(140,180,255,0.0) 80%, transparent)',
          filter: 'blur(1px)', opacity: 0.5 + Math.sin(f / 23) * 0.2 }} />
      )}
      <Polvo />
      <Grano />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%, transparent 50%, rgba(0,0,0,0.75) 100%)' }} />
    </AbsoluteFill>
  );
};

const Polvo = () => {
  const f = useCurrentFrame();
  const puntos = React.useMemo(() => Array.from({ length: 40 }, (_, i) => {
    const r = (n) => ((Math.sin(i * 127.1 + n * 311.7) * 43758.5453) % 1 + 1) % 1;
    return { x: r(1) * 1080, y: r(2) * 1920, s: 1 + r(3) * 3, v: 0.2 + r(4) * 0.6, o: 0.15 + r(5) * 0.35 };
  }), []);
  return puntos.map((p, i) => (
    <div key={i} style={{ position: 'absolute', left: p.x + Math.sin((f + i * 20) / 50) * 20, top: ((p.y - f * p.v) % 1920 + 1920) % 1920,
      width: p.s, height: p.s, borderRadius: '50%', background: '#fff', opacity: p.o, filter: 'blur(0.5px)' }} />
  ));
};

const Grano = () => {
  const f = useCurrentFrame();
  const sem = f % 8;
  return (
    <AbsoluteFill style={{ opacity: 0.09, mixBlendMode: 'overlay' }}>
      <svg width="1080" height="1920">
        <filter id={`g${sem}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={sem} stitchTiles="stitch" /><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 1 0" /></filter>
        <rect width="100%" height="100%" filter={`url(#g${sem})`} />
      </svg>
    </AbsoluteFill>
  );
};

/* Título minimalista: cada línea se revela desde una máscara, con desenfoque de entrada */
export const Titulo = ({ lineas, desde = 0, top = 260, tam = 86, centrado = true, color = COLOR.blanco, peso = 600, espera = 6 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: 'absolute', left: 80, right: 80, top, textAlign: centrado ? 'center' : 'left', fontFamily: SORA, fontWeight: peso, fontSize: tam, lineHeight: 1.08, letterSpacing: '-0.025em', color }}>
      {lineas.map((l, i) => {
        const p = entra(f, desde + i * espera, 26);
        return (
          <div key={i} style={{ overflow: 'hidden', paddingBottom: 8 }}>
            <div style={{ transform: `translateY(${(1 - p) * 110}%)`, filter: `blur(${(1 - p) * 10}px)`, opacity: p }}>{l}</div>
          </div>
        );
      })}
    </div>
  );
};

/* Etiqueta pequeña con línea dorada (estilo agencia) */
export const Etiqueta = ({ texto, desde, top, izquierda = 80 }) => {
  const f = useCurrentFrame();
  const p = entra(f, desde, 18);
  return (
    <div style={{ position: 'absolute', top, left: izquierda, display: 'flex', alignItems: 'center', gap: 18, opacity: p }}>
      <div style={{ width: 70 * p, height: 2, background: COLOR.oro }} />
      <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 24, letterSpacing: '0.32em', color: COLOR.oroClaro, textTransform: 'uppercase' }}>{texto}</div>
    </div>
  );
};

/* Transición: la escena entra desde un leve zoom con desenfoque y sale con un empuje + destello */
export const Transicion = ({ children, dur, entrada = 14, salida = 14 }) => {
  const f = useCurrentFrame();
  const pin = entra(f, 0, entrada);
  const pout = interpolate(f, [dur - salida, dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) });
  const escala = 1.06 - 0.06 * pin + pout * 0.12;
  return (
    <AbsoluteFill style={{ opacity: pin * (1 - pout), transform: `scale(${escala})`, filter: `blur(${(1 - pin) * 18 + pout * 22}px)` }}>
      {children}
    </AbsoluteFill>
  );
};

export const Destello = ({ en }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [en - 4, en, en + 10], [0, 0.55, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 45%, rgba(255,240,210,0.9), rgba(255,220,160,0.25) 40%, transparent 70%)', opacity: o, mixBlendMode: 'screen', pointerEvents: 'none' }} />;
};

/* Espacio para un clip generado con IA: si existe public/clips/<nombre>.mp4 se usa, si no se muestra el respaldo */
export const ClipIA = ({ nombre, respaldo, oscurecer = 0.45 }) => {
  const ruta = `clips/${nombre}.mp4`;
  if (!existe(ruta)) return respaldo;
  return (
    <AbsoluteFill>
      <OffthreadVideo src={staticFile(ruta)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(5,5,6,${oscurecer + 0.2}) 0%, rgba(5,5,6,${oscurecer}) 40%, rgba(5,5,6,${oscurecer + 0.3}) 100%)` }} />
    </AbsoluteFill>
  );
};

/* Celular realista en CSS */
export const Telefono = ({ ancho = 420, children, estilo = {}, brillo = 0.5 }) => {
  const alto = ancho * 2.06;
  return (
    <div style={{ position: 'absolute', width: ancho, height: alto, borderRadius: ancho * 0.16, padding: ancho * 0.03,
      background: 'linear-gradient(145deg, #3a3b42, #121317 45%, #2a2b31)', boxShadow: `0 60px 120px rgba(0,0,0,0.75), 0 0 0 2px #4a4b52 inset, 0 0 80px rgba(140,170,255,${brillo * 0.25})`, ...estilo }}>
      <div style={{ position: 'relative', width: '100%', height: '100%', borderRadius: ancho * 0.13, overflow: 'hidden', background: '#0c0d10' }}>
        {children}
        <div style={{ position: 'absolute', top: ancho * 0.03, left: '50%', width: ancho * 0.28, height: ancho * 0.075, marginLeft: -ancho * 0.14, borderRadius: 40, background: '#000' }} />
        <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(115deg, rgba(255,255,255,0.10), transparent 35%)', pointerEvents: 'none' }} />
      </div>
    </div>
  );
};

/* Laptop realista en CSS */
export const Laptop = ({ ancho = 900, children, estilo = {} }) => {
  const alto = ancho * 0.62;
  return (
    <div style={{ position: 'absolute', width: ancho, ...estilo }}>
      <div style={{ width: ancho, height: alto, borderRadius: 28, padding: 18, background: 'linear-gradient(145deg,#2c2d33,#0e0f12)', boxShadow: '0 0 0 2px #45464d inset, 0 50px 100px rgba(0,0,0,0.7)' }}>
        <div style={{ position: 'relative', width: '100%', height: '100%', borderRadius: 12, overflow: 'hidden', background: '#0b0b0e' }}>
          {children}
          <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(120deg, rgba(255,255,255,0.08), transparent 40%)', pointerEvents: 'none' }} />
        </div>
      </div>
      <div style={{ width: ancho * 1.16, height: 30, marginLeft: -ancho * 0.08, borderRadius: '0 0 30px 30px', background: 'linear-gradient(180deg,#5a5b62,#2a2b30)', boxShadow: '0 30px 60px rgba(0,0,0,0.7)' }} />
    </div>
  );
};

/* Ventana de navegador para mostrar sitios */
export const Navegador = ({ url, children, ancho = 760, alto = 520, estilo = {} }) => (
  <div style={{ position: 'absolute', width: ancho, height: alto, borderRadius: 22, overflow: 'hidden', background: '#0e0f13', boxShadow: '0 40px 90px rgba(0,0,0,0.7), 0 0 0 1px rgba(255,255,255,0.1)', ...estilo }}>
    <div style={{ height: 52, display: 'flex', alignItems: 'center', gap: 10, padding: '0 20px', background: '#17181d', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
      {['#ff5f57', '#febc2e', '#28c840'].map((c) => <div key={c} style={{ width: 13, height: 13, borderRadius: '50%', background: c }} />)}
      <div style={{ flex: 1, marginLeft: 20, height: 30, borderRadius: 15, background: '#0e0f13', color: '#8a8b93', fontFamily: INTER, fontSize: 17, display: 'flex', alignItems: 'center', paddingLeft: 16 }}>🔒 {url}</div>
    </div>
    <div style={{ position: 'relative', height: alto - 52, overflow: 'hidden' }}>{children}</div>
  </div>
);

export { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing };
