import React from 'react';
import { AbsoluteFill, Img, staticFile, interpolate, useCurrentFrame, Easing } from 'remotion';
import { SORA, INTER, entra, suave } from '../comun/base';

export const V = { verde: '#35d05f', verdeOsc: '#0f7a2e', verdeClaro: '#9ff0b5', blanco: '#f5f3ee', gris: '#9a9aa3', negro: '#050506' };
export const WHATSAPP = '312 812 3396';
export const LEGAL = 'Crédito sujeto a estudio y aprobación. Inicial $99.000 + 16 cuotas semanales de $60.000 u 8 quincenales de $120.000. Valor total $1.059.000.';
export const cl = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };

const CELS = {
  negro: { src: 'tesauro/redmi-negro-c.png', r: 1230 / 441 },
  azul: { src: 'tesauro/redmi-azul-c.png', r: 1230 / 441 },
  moto: { src: 'tesauro/motorola-verde-c.png', r: 1224 / 540 },
};

export const pesos = (n) => '$' + Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');

/* Celular recortado con flotación, halo de color, contorno de luz y barrido de brillo */
export const Cel = ({ cual, w, x, y, rot = 0, fase = 0, barrido = 20, halo = 'rgba(53,208,95,0.30)', op = 1, escala = 1, flota = 10 }) => {
  const f = useCurrentFrame();
  const { src, r } = CELS[cual];
  const h = w * r;
  const fl = Math.sin((f + fase) / 30) * flota;
  const pos = interpolate(f, [barrido, barrido + 40], [130, -30], { ...cl, easing: Easing.inOut(Easing.cubic) });
  const url = `url(${staticFile(src)})`;
  return (
    <div style={{ position: 'absolute', left: x - w / 2, top: y - h / 2 + fl, width: w, height: h, opacity: op, transform: `rotate(${rot}deg) scale(${escala})` }}>
      <div style={{ position: 'absolute', left: '-35%', right: '-35%', top: '5%', bottom: '15%', background: `radial-gradient(closest-side, ${halo}, transparent)`, filter: 'blur(30px)' }} />
      <Img src={staticFile(src)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', filter: 'drop-shadow(0 0 2px rgba(255,255,255,0.35)) drop-shadow(0 40px 60px rgba(0,0,0,0.8))' }} />
      <div style={{ position: 'absolute', inset: 0, WebkitMaskImage: url, WebkitMaskSize: '100% 100%', maskImage: url, maskSize: '100% 100%',
        background: 'linear-gradient(105deg, transparent 42%, rgba(255,255,255,0.42) 50%, transparent 58%)', backgroundSize: '300% 100%', backgroundPosition: `${pos}% 0`, mixBlendMode: 'screen' }} />
    </div>
  );
};

/* Etiqueta con línea verde */
export const Etiq = ({ texto, desde, top, centro = true }) => {
  const f = useCurrentFrame();
  const p = entra(f, desde, 18);
  return (
    <div style={{ position: 'absolute', top, left: 0, right: 0, display: 'flex', justifyContent: centro ? 'center' : 'flex-start', paddingLeft: centro ? 0 : 80, alignItems: 'center', gap: 18, opacity: p }}>
      <div style={{ width: 60 * p, height: 2, background: V.verde }} />
      <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 24, letterSpacing: '0.32em', color: V.verdeClaro, textTransform: 'uppercase' }}>{texto}</div>
      {centro && <div style={{ width: 60 * p, height: 2, background: V.verde }} />}
    </div>
  );
};

/* Pastilla de dato (128 GB, 8 GB RAM…) */
export const Pastilla = ({ texto, desde, x, y, chico }) => {
  const f = useCurrentFrame();
  const p = entra(f, desde, 18);
  return (
    <div style={{ position: 'absolute', left: x, top: y, opacity: p, transform: `translateY(${(1 - p) * 24}px) scale(${0.9 + 0.1 * p})`, padding: chico ? '12px 24px' : '16px 30px', borderRadius: 999,
      background: 'rgba(20,24,22,0.72)', border: '1px solid rgba(159,240,181,0.35)', backdropFilter: 'blur(8px)', boxShadow: '0 20px 50px rgba(0,0,0,0.5)',
      fontFamily: SORA, fontWeight: 600, fontSize: chico ? 28 : 34, color: V.blanco, whiteSpace: 'nowrap', display: 'flex', alignItems: 'center', gap: 12 }}>
      <span style={{ width: 10, height: 10, borderRadius: '50%', background: V.verde, boxShadow: `0 0 12px ${V.verde}` }} />{texto}
    </div>
  );
};

/* Resplandor verde de fondo */
export const Aura = ({ x = 540, y = 900, tam = 900, o = 0.18, color = '53,208,95' }) => (
  <AbsoluteFill style={{ background: `radial-gradient(${tam}px ${tam * 1.2}px at ${x}px ${y}px, rgba(${color},${o}), transparent 70%)` }} />
);

export const Legal = ({ desde, top = 1800, texto = LEGAL }) => {
  const f = useCurrentFrame();
  return <div style={{ position: 'absolute', left: 90, right: 90, top, textAlign: 'center', fontFamily: INTER, fontSize: 19, lineHeight: 1.4, color: 'rgba(245,243,238,0.55)', opacity: entra(f, desde, 20) }}>{texto}</div>;
};

/* Cierre con logo, WhatsApp y legal */
export const Cierre = ({ frase = ['Estrena hoy,', 'págalo en 4 meses'] }) => {
  const f = useCurrentFrame();
  const l = entra(f, 4, 30);
  const b = entra(f, 40, 20);
  const pulso = 1 + Math.sin(f / 6) * 0.015 * b;
  return (
    <AbsoluteFill>
      <Aura y={560} o={0.2 * l} tam={700} />
      <Cel cual="negro" w={250} x={250} y={1240} rot={-12} fase={0} barrido={30} op={entra(f, 14, 24) * 0.9} halo="rgba(53,208,95,0.18)" />
      <Cel cual="azul" w={250} x={830} y={1240} rot={12} fase={40} barrido={36} op={entra(f, 18, 24) * 0.9} halo="rgba(70,110,255,0.22)" />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 360, display: 'flex', justifyContent: 'center', opacity: l, transform: `scale(${0.88 + 0.12 * l})`, filter: `blur(${(1 - l) * 12}px)` }}>
        <Img src={staticFile('tesauro/logo.png')} style={{ width: 680 }} />
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 700, textAlign: 'center', fontFamily: SORA, fontWeight: 600, fontSize: 64, lineHeight: 1.1, letterSpacing: '-0.02em', color: V.blanco }}>
        {frase.map((t, i) => { const p = entra(f, 22 + i * 7, 24); return <div key={i} style={{ opacity: p, transform: `translateY(${(1 - p) * 30}px)`, filter: `blur(${(1 - p) * 8}px)`, color: i === 1 ? V.verde : V.blanco }}>{t}</div>; })}
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1480, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22, opacity: b, transform: `translateY(${(1 - b) * 30}px)` }}>
        <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 26, letterSpacing: '0.3em', color: V.verdeClaro }}>ESCRÍBENOS AL WHATSAPP</div>
        <div style={{ transform: `scale(${pulso})`, display: 'flex', alignItems: 'center', gap: 22, padding: '24px 56px', borderRadius: 999, background: `linear-gradient(135deg, #4be37a, ${V.verdeOsc})`, boxShadow: '0 20px 70px rgba(53,208,95,0.45)', fontFamily: SORA, fontWeight: 700, fontSize: 58, color: '#fff' }}>
          <svg width="56" height="56" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.2c0-.1-.2-.2-.4-.3z" /></svg>
          {WHATSAPP}
        </div>
      </div>
      <Legal desde={60} top={1760} />
    </AbsoluteFill>
  );
};

export { entra, suave, SORA, INTER };
