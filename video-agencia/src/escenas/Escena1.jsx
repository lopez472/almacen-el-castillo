import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, Easing, Img, staticFile } from 'remotion';
import { SORA, INTER, Titulo, Etiqueta, ClipIA, Telefono, Laptop, Navegador, entra, lim, existe } from '../comun/base';
import { SitioTienda, SitioRestaurante, SitioInmobiliaria, SitioEmpresa } from '../sitios/Sitios';
import { COLOR, MARCA } from '../config';

const cl = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };

/* ───────── ESCENA 1 · El empresario pierde oportunidades (0–5 s) ───────── */
const NOTIS = [
  ['🔍', 'Alguien buscó "tienda cerca de mí"', 'hace 1 min'],
  ['🛒', 'Tu competencia recibió un pedido', 'hace 3 min'],
  ['📍', '8 personas buscaron tu producto', 'hace 6 min'],
  ['💬', '"¿Tienen página web?"', 'hace 9 min'],
];
const Escena1Respaldo = () => {
  const f = useCurrentFrame();
  const empuje = interpolate(f, [0, 160], [1, 1.18], cl);
  const contador = Math.floor(interpolate(f, [30, 140], [0, 14], cl));
  return (
    <AbsoluteFill style={{ perspective: 1800 }}>
      {/* mostrador con reflejo */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1240, height: 680, background: 'linear-gradient(180deg, rgba(40,42,52,.0), rgba(28,29,36,.55) 18%, rgba(8,8,10,.9) 80%)', WebkitMaskImage: 'radial-gradient(ellipse 70% 60% at 50% 20%, #000 40%, transparent 100%)' }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0, transform: `scale(${empuje})`, transformOrigin: '50% 60%' }}>
        <Telefono ancho={470} brillo={0.9} estilo={{ left: 305, top: 560, transform: `rotateX(${interpolate(f, [0, 160], [18, 8], cl)}deg) rotateZ(-4deg)` }}>
          <AbsoluteFill style={{ background: 'linear-gradient(170deg,#1b1d26,#0a0b10)' }}>
            <div style={{ position: 'absolute', top: 120, left: 0, right: 0, textAlign: 'center', fontFamily: SORA, fontWeight: 300, fontSize: 110, color: '#e9e9ee' }}>9:41</div>
            {NOTIS.map(([ic, t, h], i) => {
              const p = entra(f, 22 + i * 22, 16);
              return (
                <div key={i} style={{ position: 'absolute', left: 18, right: 18, top: 300 + i * 118, padding: '18px 20px', borderRadius: 26, background: 'rgba(255,255,255,.1)', backdropFilter: 'blur(10px)',
                  display: 'flex', gap: 14, alignItems: 'center', opacity: p, transform: `translateY(${(1 - p) * -40}px) scale(${0.9 + 0.1 * p})` }}>
                  <div style={{ fontSize: 34 }}>{ic}</div>
                  <div style={{ flex: 1, fontFamily: INTER, fontSize: 20, color: '#f2f2f5', lineHeight: 1.25 }}>{t}<div style={{ color: '#9a9aa3', fontSize: 16 }}>{h}</div></div>
                </div>
              );
            })}
          </AbsoluteFill>
        </Telefono>
      </div>
      {/* luz de pantalla sobre el mostrador */}
      <div style={{ position: 'absolute', left: 240, top: 1300, width: 600, height: 200, borderRadius: '50%', background: 'radial-gradient(rgba(140,170,255,.25), transparent 70%)', filter: 'blur(20px)' }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1600, textAlign: 'center', opacity: entra(f, 40, 20) }}>
        <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 22, letterSpacing: '0.32em', color: COLOR.gris }}>OPORTUNIDADES PERDIDAS HOY</div>
        <div style={{ fontFamily: SORA, fontWeight: 600, fontSize: 120, color: '#ff6b6b', textShadow: '0 0 40px rgba(255,107,107,.35)' }}>{contador}</div>
      </div>
    </AbsoluteFill>
  );
};
export const Escena1 = () => (
  <AbsoluteFill>
    <ClipIA nombre="escena1" respaldo={<Escena1Respaldo />} />
    <Etiqueta texto="Hoy, en tu ciudad" desde={8} top={190} />
    <Titulo lineas={['Tus clientes están', 'buscando en internet…']} desde={14} top={250} tam={72} />
  </AbsoluteFill>
);

