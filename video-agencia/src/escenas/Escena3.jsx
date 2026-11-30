import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, Easing, Img, staticFile } from 'remotion';
import { SORA, INTER, Titulo, Etiqueta, ClipIA, Telefono, Laptop, Navegador, entra, lim, existe } from '../comun/base';
import { SitioTienda, SitioRestaurante, SitioInmobiliaria, SitioEmpresa } from '../sitios/Sitios';
import { COLOR, MARCA } from '../config';

const cl = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };

/* ───────── ESCENA 3 · La página web en el computador (10–18 s) ───────── */
const Llamado = ({ texto, x, y, desde, lado = 'izq' }) => {
  const f = useCurrentFrame();
  const p = entra(f, desde, 18);
  return (
    <div style={{ position: 'absolute', left: x, top: y, display: 'flex', alignItems: 'center', gap: 14, flexDirection: lado === 'izq' ? 'row' : 'row-reverse', opacity: p }}>
      <div style={{ width: 16, height: 16, borderRadius: '50%', background: COLOR.oro, boxShadow: `0 0 0 6px rgba(216,180,106,.2)` }} />
      <div style={{ width: 60 * p, height: 2, background: COLOR.oro }} />
      <div style={{ padding: '12px 22px', borderRadius: 14, background: 'rgba(20,20,24,.85)', border: '1px solid rgba(216,180,106,.4)', fontFamily: INTER, fontWeight: 600, fontSize: 26, color: COLOR.blanco, whiteSpace: 'nowrap' }}>{texto}</div>
    </div>
  );
};
export const Escena3 = () => {
  const f = useCurrentFrame();
  const sube = entra(f, 0, 40);
  const rx = interpolate(f, [0, 60], [38, 8], { ...cl, easing: Easing.out(Easing.cubic) });
  const ry = interpolate(f, [0, 250], [-14, 10], cl);
  const zoom = interpolate(f, [0, 250], [0.92, 1.06], cl);
  const scroll = interpolate(f, [60, 170], [0, 330], { ...cl, easing: Easing.inOut(Easing.cubic) });
  const cursor = { x: interpolate(f, [70, 110], [700, 300], { ...cl, easing: Easing.inOut(Easing.cubic) }), y: interpolate(f, [70, 110], [430, 300], { ...cl, easing: Easing.inOut(Easing.cubic) }) };
  const clic = interpolate(f, [112, 128], [0, 1], cl);
  const tel = entra(f, 150, 30);
  return (
    <AbsoluteFill style={{ perspective: 2000 }}>
      <Titulo lineas={['Es momento de llevar', 'tu negocio al', <span style={{ color: COLOR.oro }}>siguiente nivel</span>]} desde={20} top={190} tam={76} espera={5} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 640, transform: `translateY(${(1 - sube) * 500}px) scale(${zoom})`, transformOrigin: '50% 40%' }}>
        <Laptop ancho={900} estilo={{ left: 90, top: 0, transform: `rotateX(${rx}deg) rotateY(${ry}deg)`, transformStyle: 'preserve-3d' }}>
          <div style={{ position: 'absolute', inset: 0, transform: 'scale(0.82)', transformOrigin: 'top left', width: '122%', height: '122%' }}>
            <SitioTienda scroll={scroll} />
          </div>
          <div style={{ position: 'absolute', right: 26, bottom: 26, width: 70, height: 70, borderRadius: '50%', background: '#25d366', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 36, boxShadow: '0 10px 30px rgba(37,211,102,.5)', transform: `scale(${1 + 0.06 * Math.sin(f / 6)})` }}>💬</div>
          <div style={{ position: 'absolute', left: cursor.x, top: cursor.y, fontSize: 40, transform: `scale(${1 - 0.15 * Math.sin(clic * Math.PI)})` }}>🖱️</div>
          <div style={{ position: 'absolute', left: cursor.x - 30, top: cursor.y - 30, width: 80, height: 80, borderRadius: '50%', border: '3px solid #d8b46a', opacity: clic > 0 && clic < 1 ? 1 - clic : 0, transform: `scale(${0.5 + clic * 1.5})` }} />
        </Laptop>
      </div>
      <Telefono ancho={330} brillo={0.8} estilo={{ left: 680, top: 1010, transform: `translateX(${(1 - tel) * 500}px) rotateY(${-18 + tel * 6}deg) rotateZ(4deg)`, opacity: tel }}>
        <div style={{ position: 'absolute', inset: 0, overflow: 'hidden' }}>
          <div style={{ position: 'absolute', inset: 0, transform: 'scale(0.64)', transformOrigin: 'top left', width: '156%', height: '156%' }}><SitioTienda movil scroll={interpolate(f, [170, 240], [0, 420], cl)} /></div>
        </div>
      </Telefono>
      <Llamado texto="Tienda virtual" x={60} y={1290} desde={70} />
      <Llamado texto="Catálogo de productos" x={60} y={1390} desde={100} />
      <Llamado texto="Botón de WhatsApp" x={60} y={1490} desde={130} />
      <Llamado texto="Adaptable a celulares" x={60} y={1590} desde={175} />
    </AbsoluteFill>
  );
};

