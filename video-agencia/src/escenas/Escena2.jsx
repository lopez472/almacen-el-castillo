import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, Easing, Img, staticFile } from 'remotion';
import { SORA, INTER, Titulo, Etiqueta, ClipIA, Telefono, Laptop, Navegador, entra, lim, existe } from '../comun/base';
import { SitioTienda, SitioRestaurante, SitioInmobiliaria, SitioEmpresa } from '../sitios/Sitios';
import { COLOR, MARCA } from '../config';

const cl = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };

/* ───────── ESCENA 2 · Todos buscan desde el celular (5–10 s) ───────── */
const BUSQUEDAS = [
  ['restaurante cerca de mí', -330, 520, -380, -10], ['zapatos deportivos', 320, 470, -520, 8], ['apartamento en arriendo', -40, 760, -120, -3],
  ['abogado laboral', -360, 1080, -650, 6], ['repuestos para moto', 340, 1040, -300, -7], ['spa y masajes', 20, 1330, -800, 4],
];
const Busqueda = ({ q, x, y, z, rot, i }) => {
  const f = useCurrentFrame();
  const p = entra(f, 6 + i * 8, 22);
  const chars = Math.floor(lim((f - 18 - i * 8) / 26) * q.length);
  return (
    <Telefono ancho={300} brillo={0.6} estilo={{ left: 540 + x - 150, top: y - 300, transform: `translateZ(${z + interpolate(f, [0, 160], [0, 260], cl)}px) rotateY(${rot}deg) rotateZ(${rot * 0.4}deg)`, opacity: p }}>
      <AbsoluteFill style={{ background: '#0f1014', padding: '70px 18px 0' }}>
        <div style={{ height: 52, borderRadius: 26, background: '#1d1e24', display: 'flex', alignItems: 'center', padding: '0 18px', fontFamily: INTER, fontSize: 17, color: '#e8e8ec', gap: 10 }}>
          <span>🔍</span><span>{q.slice(0, chars)}<span style={{ opacity: f % 20 < 10 ? 1 : 0 }}>|</span></span>
        </div>
        {[0, 1, 2, 3].map((k) => {
          const pr = entra(f, 50 + i * 8 + k * 6, 14);
          return (
            <div key={k} style={{ marginTop: 18, opacity: pr, transform: `translateY(${(1 - pr) * 20}px)` }}>
              <div style={{ height: 12, width: `${70 - k * 8}%`, borderRadius: 6, background: k === 0 ? '#7fa6ff' : '#3a3b44' }} />
              <div style={{ height: 9, width: '90%', borderRadius: 5, background: '#25262d', marginTop: 8 }} />
              <div style={{ height: 9, width: '60%', borderRadius: 5, background: '#25262d', marginTop: 6 }} />
            </div>
          );
        })}
      </AbsoluteFill>
    </Telefono>
  );
};
const Escena2Respaldo = () => (
  <AbsoluteFill style={{ perspective: 1600, transformStyle: 'preserve-3d' }}>
    {BUSQUEDAS.map(([q, x, y, z, r], i) => <Busqueda key={i} q={q} x={x} y={y} z={z} rot={r} i={i} />)}
  </AbsoluteFill>
);
export const Escena2 = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <ClipIA nombre="escena2" respaldo={<Escena2Respaldo />} />
      <AbsoluteFill style={{ background: 'radial-gradient(700px 500px at 50% 20%, rgba(5,5,6,.85), transparent 70%)' }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 230, textAlign: 'center' }}>
        <Titulo lineas={['¿Y tu negocio']} desde={60} top={0} tam={96} />
        <Titulo lineas={[<span style={{ color: COLOR.oro }}>dónde está?</span>]} desde={70} top={112} tam={110} />
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1700, textAlign: 'center', fontFamily: INTER, fontSize: 26, letterSpacing: '0.2em', color: COLOR.gris, opacity: entra(f, 90, 20) }}>
        TODO EMPIEZA CON UNA BÚSQUEDA
      </div>
    </AbsoluteFill>
  );
};

