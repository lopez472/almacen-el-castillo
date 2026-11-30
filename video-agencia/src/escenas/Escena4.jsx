import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, Easing, Img, staticFile } from 'remotion';
import { SORA, INTER, Titulo, Etiqueta, ClipIA, Telefono, Laptop, Navegador, entra, lim, existe } from '../comun/base';
import { SitioTienda, SitioRestaurante, SitioInmobiliaria, SitioEmpresa } from '../sitios/Sitios';
import { COLOR, MARCA } from '../config';

const cl = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };

/* ───────── ESCENA 4 · Portafolio por tipo de negocio (18–25 s) ───────── */
const PORTA = [['Restaurantes', 'fuegoysal.com', SitioRestaurante], ['Tiendas', 'noir.store', SitioTienda], ['Inmobiliarias', 'altura.co', SitioInmobiliaria], ['Empresas', 'nexo.com.co', SitioEmpresa]];
export const Escena4 = () => {
  const f = useCurrentFrame();
  const paso = 46;
  return (
    <AbsoluteFill style={{ perspective: 1800 }}>
      <Titulo lineas={['Diseñamos páginas web', 'que hacen destacar', <span style={{ color: COLOR.oro }}>tu negocio</span>]} desde={10} top={180} tam={74} espera={5} />
      {PORTA.map(([tipo, url, Sitio], i) => {
        const t = (f - 30 - i * paso) / paso;            // 0 = al frente
        const visible = t > -1.2 && t < 1.6;
        const x = interpolate(t, [-1, 0, 1], [900, 0, -820], cl);
        const z = interpolate(t, [-1, 0, 1], [-600, 0, -500], cl);
        const ry = interpolate(t, [-1, 0, 1], [-38, 0, 34], cl);
        const op = interpolate(t, [-1.1, -0.6, 0.7, 1.4], [0, 1, 1, 0], cl);
        return visible && (
          <div key={tipo} style={{ position: 'absolute', left: 0, right: 0, top: 640, transform: `translateX(${x}px) translateZ(${z}px) rotateY(${ry}deg)`, opacity: op }}>
            <Navegador url={url} ancho={860} alto={640} estilo={{ left: 110, top: 0 }}>
              <div style={{ position: 'absolute', inset: 0, transform: 'scale(1.1)', transformOrigin: 'top left' }}><Sitio /></div>
            </Navegador>
            <div style={{ position: 'absolute', left: 0, right: 0, top: 690, textAlign: 'center', fontFamily: SORA, fontWeight: 600, fontSize: 52, color: COLOR.blanco }}>{tipo}</div>
          </div>
        );
      })}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1500, display: 'flex', justifyContent: 'center', gap: 14 }}>
        {PORTA.map((_, i) => { const act = Math.round((f - 30) / paso) === i; return <div key={i} style={{ width: act ? 46 : 14, height: 14, borderRadius: 7, background: act ? COLOR.oro : 'rgba(255,255,255,.25)' }} />; })}
      </div>
    </AbsoluteFill>
  );
};

