import React from 'react';
import { SORA, INTER } from '../comun/base';

const S = (o) => o; // ayuda de estilos
const btn = (bg, color) => S({ display: 'inline-block', padding: '14px 30px', borderRadius: 999, background: bg, color, fontFamily: INTER, fontWeight: 700, fontSize: 18 });

/* Visual de producto: botella/objeto con luz de estudio, hecho con gradientes */
export const Producto = ({ w = 180, h = 240, c1 = '#2b2c33', c2 = '#0d0e11', acento = '#d8b46a' }) => (
  <div style={{ position: 'relative', width: w, height: h }}>
    <div style={{ position: 'absolute', left: '50%', bottom: 0, width: w * 0.9, height: w * 0.14, marginLeft: -w * 0.45, borderRadius: '50%', background: 'radial-gradient(rgba(0,0,0,.6), transparent 70%)' }} />
    <div style={{ position: 'absolute', left: '50%', bottom: w * 0.05, width: w * 0.52, height: h * 0.72, marginLeft: -w * 0.26, borderRadius: `${w * 0.12}px ${w * 0.12}px ${w * 0.08}px ${w * 0.08}px`,
      background: `linear-gradient(90deg, ${c2}, ${c1} 40%, ${c2} 75%, ${c1})`, boxShadow: `inset 0 0 0 1px rgba(255,255,255,.08)` }}>
      <div style={{ position: 'absolute', left: '18%', top: '8%', width: '10%', height: '70%', borderRadius: 8, background: 'rgba(255,255,255,.16)' }} />
      <div style={{ position: 'absolute', left: '15%', right: '15%', top: '42%', height: '20%', borderRadius: 4, background: acento, opacity: .9 }} />
    </div>
    <div style={{ position: 'absolute', left: '50%', bottom: w * 0.05 + h * 0.72, width: w * 0.2, height: h * 0.14, marginLeft: -w * 0.1, borderRadius: 6, background: `linear-gradient(90deg, ${c2}, ${acento}, ${c2})` }} />
  </div>
);

/* Tienda virtual oscura de lujo */
export const SitioTienda = ({ movil = false, scroll = 0 }) => {
  const p = movil ? 0.62 : 1;
  const productos = [['Esencia Noir', '$189.000', '#3a2f22', '#120d08', '#d8b46a'], ['Brisa Blanca', '$159.000', '#e9e4dc', '#9b958c', '#1b1b1f'], ['Ámbar 24', '$209.000', '#7a4a1a', '#2a1606', '#f1d9a3'], ['Azul Ártico', '$175.000', '#2b4a7a', '#0c1830', '#cfe0ff']];
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top: -scroll, background: '#0b0b0e', color: '#f5f3ee', fontFamily: INTER }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: `${26 * p}px ${40 * p}px`, borderBottom: '1px solid rgba(255,255,255,.07)' }}>
        <div style={{ fontFamily: SORA, fontWeight: 700, fontSize: 30 * p, letterSpacing: '0.2em' }}>NOIR</div>
        {!movil && <div style={{ display: 'flex', gap: 34, fontSize: 17, color: '#a9a9b2' }}><span>Colección</span><span>Novedades</span><span>Ofertas</span><span>Contacto</span></div>}
        <div style={{ fontSize: 24 * p }}>🛍️</div>
      </div>
      <div style={{ position: 'relative', height: 420 * p, margin: `${24 * p}px ${40 * p}px`, borderRadius: 26 * p, overflow: 'hidden', background: 'radial-gradient(500px 300px at 72% 50%, #3a2d1d, #121014 70%)' }}>
        <div style={{ position: 'absolute', left: 44 * p, top: 70 * p, width: movil ? '60%' : '48%' }}>
          <div style={{ fontSize: 15 * p, letterSpacing: '0.3em', color: '#d8b46a', fontWeight: 600 }}>NUEVA COLECCIÓN</div>
          <div style={{ fontFamily: SORA, fontWeight: 600, fontSize: 56 * p, lineHeight: 1.02, marginTop: 14 * p }}>El arte de destacar</div>
          <div style={{ marginTop: 26 * p, ...btn('#d8b46a', '#121014'), fontSize: 18 * p, padding: `${14 * p}px ${30 * p}px` }}>Comprar ahora</div>
        </div>
        <div style={{ position: 'absolute', right: movil ? 10 : 70, bottom: 30 * p, transform: `scale(${p * 1.25})`, transformOrigin: 'bottom right' }}><Producto w={200} h={280} c1="#4a3a26" c2="#15100a" /></div>
      </div>
      <div style={{ padding: `${10 * p}px ${40 * p}px`, fontFamily: SORA, fontSize: 30 * p, fontWeight: 600 }}>Más vendidos</div>
      <div style={{ display: 'grid', gridTemplateColumns: movil ? '1fr 1fr' : 'repeat(4,1fr)', gap: 20 * p, padding: `${10 * p}px ${40 * p}px ${40 * p}px` }}>
        {productos.map(([n, pr, a, b, c]) => (
          <div key={n} style={{ borderRadius: 20 * p, background: '#141418', padding: 16 * p, border: '1px solid rgba(255,255,255,.06)' }}>
            <div style={{ height: 200 * p, borderRadius: 14 * p, background: 'radial-gradient(circle at 50% 40%, #24242b, #0f0f12)', display: 'flex', alignItems: 'flex-end', justifyContent: 'center', paddingBottom: 8 }}>
              <div style={{ transform: `scale(${p * 0.75})`, transformOrigin: 'bottom center' }}><Producto w={160} h={220} c1={a} c2={b} acento={c} /></div>
            </div>
            <div style={{ marginTop: 12 * p, fontWeight: 600, fontSize: 18 * p }}>{n}</div>
            <div style={{ color: '#d8b46a', fontWeight: 700, fontSize: 18 * p, marginTop: 4 }}>{pr}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

/* Restaurante cálido */
export const SitioRestaurante = () => (
  <div style={{ position: 'absolute', inset: 0, background: '#120c08', color: '#f6eadb', fontFamily: INTER }}>
    <div style={{ display: 'flex', justifyContent: 'space-between', padding: '22px 34px', alignItems: 'center' }}>
      <div style={{ fontFamily: SORA, fontWeight: 700, fontSize: 26 }}>Fuego <span style={{ color: '#e8833a' }}>&</span> Sal</div>
      <div style={{ ...btn('#e8833a', '#160c05'), fontSize: 15, padding: '10px 22px' }}>Reservar mesa</div>
    </div>
    <div style={{ position: 'relative', height: 300, margin: '0 34px', borderRadius: 22, overflow: 'hidden', background: 'radial-gradient(400px 260px at 70% 55%, #5a2d12, #160c06 75%)' }}>
      <div style={{ position: 'absolute', left: 34, top: 60, width: '52%' }}>
        <div style={{ fontFamily: SORA, fontWeight: 600, fontSize: 44, lineHeight: 1.05 }}>Sabores que se recuerdan</div>
        <div style={{ marginTop: 14, color: '#d7b99c', fontSize: 17 }}>Cocina de autor · Domicilios</div>
      </div>
      <div style={{ position: 'absolute', right: 30, top: 40, width: 220, height: 220, borderRadius: '50%', background: 'radial-gradient(circle, #f3efe8 52%, #d9d3c9 53%, #f3efe8 60%)', boxShadow: '0 30px 50px rgba(0,0,0,.6)' }}>
        <div style={{ position: 'absolute', left: 60, top: 60, width: 100, height: 100, borderRadius: '50%', background: 'radial-gradient(circle at 40% 40%, #c8662c, #7a2f10)' }} />
        <div style={{ position: 'absolute', left: 80, top: 70, width: 30, height: 14, borderRadius: 8, background: '#6aa84f' }} />
      </div>
    </div>
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 16, padding: '22px 34px' }}>
      {[['Entradas', '🥗'], ['Platos fuertes', '🥩'], ['Postres', '🍰']].map(([n, e]) => (
        <div key={n} style={{ borderRadius: 16, background: '#1e140d', padding: 16, textAlign: 'center' }}><div style={{ fontSize: 40 }}>{e}</div><div style={{ marginTop: 8, fontWeight: 600 }}>{n}</div></div>
      ))}
    </div>
  </div>
);

/* Inmobiliaria clara y elegante */
export const SitioInmobiliaria = () => (
  <div style={{ position: 'absolute', inset: 0, background: '#f4f2ee', color: '#1a1a1d', fontFamily: INTER }}>
    <div style={{ display: 'flex', justifyContent: 'space-between', padding: '22px 34px', alignItems: 'center' }}>
      <div style={{ fontFamily: SORA, fontWeight: 700, fontSize: 24, letterSpacing: '0.08em' }}>ALTURA</div>
      <div style={{ display: 'flex', gap: 22, fontSize: 15, color: '#6a6a70' }}><span>Comprar</span><span>Arrendar</span><span>Vender</span></div>
    </div>
    <div style={{ position: 'relative', height: 300, margin: '0 34px', borderRadius: 22, overflow: 'hidden', background: 'linear-gradient(180deg,#9fb6cf,#e7d7c0)' }}>
      {[[40, 160, 120], [180, 220, 90], [290, 120, 140], [450, 190, 110], [580, 150, 130]].map(([x, h, w], i) => (
        <div key={i} style={{ position: 'absolute', left: x, bottom: 0, width: w, height: h, background: `linear-gradient(90deg,#3c4a5c,#566a80)`, backgroundImage: 'repeating-linear-gradient(0deg, transparent 0 16px, rgba(255,230,170,.5) 16px 22px)' }} />
      ))}
      <div style={{ position: 'absolute', left: 30, top: 34, fontFamily: SORA, fontWeight: 600, fontSize: 40, color: '#fff', textShadow: '0 4px 20px rgba(0,0,0,.3)' }}>Tu próximo hogar</div>
      <div style={{ position: 'absolute', left: 30, right: 30, bottom: 24, height: 56, borderRadius: 14, background: '#fff', display: 'flex', alignItems: 'center', padding: '0 18px', color: '#8a8a90', fontSize: 16, justifyContent: 'space-between' }}>🔍 Ciudad, barrio o código<span style={{ ...btn('#1a1a1d', '#fff'), fontSize: 14, padding: '8px 18px' }}>Buscar</span></div>
    </div>
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 16, padding: '20px 34px' }}>
      {['$420M · 3 hab', '$2.8M/mes · 2 hab', '$680M · 4 hab'].map((t, i) => (
        <div key={t} style={{ borderRadius: 14, background: '#fff', overflow: 'hidden', boxShadow: '0 8px 20px rgba(0,0,0,.08)' }}>
          <div style={{ height: 70, background: ['linear-gradient(135deg,#c9b79a,#8a7457)', 'linear-gradient(135deg,#9db0c4,#5d7189)', 'linear-gradient(135deg,#b7c49d,#6f8457)'][i] }} />
          <div style={{ padding: 10, fontWeight: 600, fontSize: 15 }}>{t}</div>
        </div>
      ))}
    </div>
  </div>
);

/* Empresa corporativa */
export const SitioEmpresa = () => (
  <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(160deg,#0b1424,#06090f)', color: '#eaf0ff', fontFamily: INTER }}>
    <div style={{ display: 'flex', justifyContent: 'space-between', padding: '22px 34px', alignItems: 'center' }}>
      <div style={{ fontFamily: SORA, fontWeight: 700, fontSize: 24 }}>nexo<span style={{ color: '#5b8cff' }}>.</span></div>
      <div style={{ ...btn('#5b8cff', '#fff'), fontSize: 15, padding: '10px 22px' }}>Agenda una asesoría</div>
    </div>
    <div style={{ padding: '30px 34px 0' }}>
      <div style={{ fontSize: 14, letterSpacing: '0.3em', color: '#5b8cff', fontWeight: 600 }}>CONSULTORÍA EMPRESARIAL</div>
      <div style={{ fontFamily: SORA, fontWeight: 600, fontSize: 46, lineHeight: 1.05, marginTop: 12, width: '80%' }}>Hacemos crecer empresas con estrategia</div>
    </div>
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 16, padding: '30px 34px' }}>
      {[['+250', 'clientes'], ['98%', 'satisfacción'], ['12', 'años']].map(([n, t]) => (
        <div key={t} style={{ borderRadius: 16, padding: 18, background: 'rgba(91,140,255,.08)', border: '1px solid rgba(91,140,255,.25)' }}>
          <div style={{ fontFamily: SORA, fontWeight: 700, fontSize: 40, color: '#fff' }}>{n}</div><div style={{ color: '#9fb2d9', fontSize: 15 }}>{t}</div>
        </div>
      ))}
    </div>
    <div style={{ margin: '0 34px', height: 90, borderRadius: 16, background: 'linear-gradient(90deg, rgba(91,140,255,.25), rgba(91,140,255,.02))', display: 'flex', alignItems: 'flex-end', gap: 14, padding: 16 }}>
      {[30, 45, 38, 60, 52, 75, 70, 90].map((h, i) => <div key={i} style={{ flex: 1, height: `${h}%`, borderRadius: 6, background: '#5b8cff' }} />)}
    </div>
  </div>
);
