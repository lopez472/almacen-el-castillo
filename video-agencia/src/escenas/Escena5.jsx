import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, Easing, Img, staticFile } from 'remotion';
import { SORA, INTER, Titulo, Etiqueta, ClipIA, Telefono, Laptop, Navegador, entra, lim, existe } from '../comun/base';
import { SitioTienda, SitioRestaurante, SitioInmobiliaria, SitioEmpresa } from '../sitios/Sitios';
import { COLOR, MARCA } from '../config';

const cl = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };

/* ───────── ESCENA 5 · Cierre con marca y llamada a la acción (25–30 s) ───────── */
export const Escena5 = () => {
  const f = useCurrentFrame();
  const hayLogo = existe('marca/logo.png');
  const l = entra(f, 6, 30);
  const linea = entra(f, 30, 30);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(600px 600px at 50% 40%, rgba(216,180,106,${0.16 * l}), transparent 70%)` }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 380, display: 'flex', justifyContent: 'center', opacity: l, transform: `scale(${0.9 + 0.1 * l})`, filter: `blur(${(1 - l) * 10}px)` }}>
        {hayLogo
          ? <Img src={staticFile('marca/logo.png')} style={{ maxWidth: 520, maxHeight: 260, objectFit: 'contain' }} />
          : <div style={{ fontFamily: SORA, fontWeight: 700, fontSize: 92, letterSpacing: '0.18em', color: COLOR.blanco }}>{MARCA.nombre}</div>}
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 620, textAlign: 'center', fontFamily: INTER, fontWeight: 500, fontSize: 26, letterSpacing: '0.36em', color: COLOR.oroClaro, opacity: entra(f, 20, 20) }}>{MARCA.eslogan.toUpperCase()}</div>
      <div style={{ position: 'absolute', left: '50%', top: 700, width: 520 * linea, height: 2, marginLeft: -260 * linea, background: `linear-gradient(90deg, transparent, ${COLOR.oro}, transparent)` }} />
      <Titulo lineas={['Tu negocio merece', <span style={{ color: COLOR.oro }}>estar en internet</span>]} desde={30} top={790} tam={88} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1080, display: 'flex', justifyContent: 'center', opacity: entra(f, 55, 20), transform: `translateY(${(1 - entra(f, 55, 20)) * 30}px)` }}>
        <div style={{ padding: '26px 60px', borderRadius: 999, background: `linear-gradient(135deg, ${COLOR.oroClaro}, ${COLOR.oro})`, color: '#141210', fontFamily: SORA, fontWeight: 700, fontSize: 44, boxShadow: '0 20px 60px rgba(216,180,106,.35)' }}>Solicita tu página web hoy</div>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1300, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22, fontFamily: INTER, fontSize: 34, color: COLOR.blanco }}>
        {[['💬', MARCA.whatsapp], ['🌐', MARCA.web], ['📷', MARCA.instagram]].map(([ic, t], i) => {
          const p = entra(f, 70 + i * 8, 18);
          return <div key={t} style={{ opacity: p, transform: `translateY(${(1 - p) * 20}px)`, display: 'flex', gap: 16, alignItems: 'center' }}><span>{ic}</span><span>{t}</span></div>;
        })}
      </div>
    </AbsoluteFill>
  );
};
