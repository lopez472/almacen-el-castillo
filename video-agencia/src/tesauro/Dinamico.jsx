import React from 'react';
import { AbsoluteFill, Sequence, Audio, staticFile, interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from 'remotion';
import { FondoCine, Transicion, Destello, Titulo, existe } from '../comun/base';
import { V, Cel, Etiq, Pastilla, Aura, Legal, Cierre, cl, entra, SORA, INTER } from './comun';

const verde = (t) => <span style={{ color: V.verde }}>{t}</span>;
const useRebote = (desde, rigidez = 140, amort = 9) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return spring({ frame: f - desde, fps, config: { stiffness: rigidez, damping: amort } });
};

/* Palabra que entra rebotando */
const Pop = ({ children, desde, top, tam = 120, color = V.blanco, rot = 0 }) => {
  const s = useRebote(desde, 180, 10);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top, textAlign: 'center', fontFamily: SORA, fontWeight: 800, fontSize: tam, letterSpacing: '-0.03em', color,
      transform: `scale(${s}) rotate(${(1 - s) * rot}deg)`, opacity: Math.min(1, s * 2), textShadow: '0 10px 40px rgba(0,0,0,0.6)' }}>{children}</div>
  );
};

/* Onda expansiva */
const Onda = ({ en, x = 540, y = 1050, color = '53,208,95' }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [en, en + 22], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) });
  if (f < en) return null;
  return <div style={{ position: 'absolute', left: x - 500 * p, top: y - 500 * p, width: 1000 * p, height: 1000 * p, borderRadius: '50%', border: `${6 * (1 - p) + 1}px solid rgba(${color},${1 - p})` }} />;
};

/* ── 1 · Gancho: celular viejo que se rompe ── */
const D1 = () => {
  const f = useCurrentFrame();
  const temblor = f > 40 && f < 70 ? Math.sin(f * 2.3) * 14 : 0;
  const grieta = interpolate(f, [52, 64], [0, 1], cl);
  const bat = Math.max(1, Math.round(interpolate(f, [10, 60], [15, 1], cl)));
  const cae = interpolate(f, [100, 130], [0, 1], { ...cl, easing: Easing.in(Easing.cubic) });
  return (
    <AbsoluteFill>
      <Aura y={1100} o={0.12} color="255,80,80" />
      <Pop desde={4} top={220} tam={96} rot={-8}>¿Tu celular</Pop>
      <Pop desde={14} top={330} tam={96} rot={8}>ya no da más?</Pop>
      <div style={{ position: 'absolute', left: 540 - 210 + temblor, top: 600 + cae * 1500, width: 420, height: 860, borderRadius: 60, background: 'linear-gradient(160deg,#3a3a3f,#1c1c20)', boxShadow: '0 0 0 3px #555 inset, 0 50px 100px rgba(0,0,0,.7)', transform: `rotate(${cae * 40 + temblor * 0.2}deg)` }}>
        <div style={{ position: 'absolute', inset: 18, borderRadius: 46, background: '#0d0e12', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', top: 70, left: 0, right: 0, textAlign: 'center', fontFamily: INTER, fontSize: 30, color: '#888' }}>Almacenamiento lleno</div>
          <div style={{ position: 'absolute', top: 300, left: '50%', marginLeft: -90, width: 180, height: 90, border: '6px solid #ff4d4d', borderRadius: 16 }}>
            <div style={{ position: 'absolute', right: -20, top: 24, width: 12, height: 30, background: '#ff4d4d', borderRadius: 4 }} />
            <div style={{ position: 'absolute', left: 6, top: 6, bottom: 6, width: 12, background: '#ff4d4d', opacity: (f % 16) < 8 ? 1 : 0.2 }} />
          </div>
          <div style={{ position: 'absolute', top: 420, left: 0, right: 0, textAlign: 'center', fontFamily: SORA, fontWeight: 700, fontSize: 80, color: '#ff4d4d' }}>{bat}%</div>
          <svg width="384" height="824" style={{ position: 'absolute', inset: 0 }}>
            {['M190 380 L150 470 L210 540 L120 700 L160 824', 'M210 540 L320 600 L384 580', 'M150 470 L40 430 L0 460', 'M190 380 L260 250 L240 120 L300 0'].map((d, i) => (
              <path key={i} d={d} stroke="rgba(255,255,255,0.85)" strokeWidth="3" fill="none" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - grieta} />
            ))}
          </svg>
        </div>
      </div>
      {f >= 52 && f < 60 && <AbsoluteFill style={{ background: 'rgba(255,255,255,0.25)' }} />}
    </AbsoluteFill>
  );
};

/* ── 2 · ¡Cámbialo HOY! El Redmi entra con rebote ── */
const D2 = () => {
  const a = useRebote(10, 120, 11), b = useRebote(26, 120, 11);
  return (
    <AbsoluteFill>
      <Aura x={350} y={1100} o={0.18} tam={600} />
      <Aura x={760} y={1100} o={0.22} tam={600} color="60,100,255" />
      <Pop desde={0} top={190} tam={130} rot={-10}>¡Cámbialo</Pop>
      <Pop desde={8} top={330} tam={150} color={V.verde} rot={10}>HOY!</Pop>
      <Onda en={14} x={360} y={1150} />
      <Onda en={30} x={740} y={1150} color="80,120,255" />
      <Cel cual="negro" w={400} x={340} y={1150 - (1 - a) * 1200} rot={-8 + (1 - a) * -30} barrido={30} fase={0} />
      <Cel cual="azul" w={400} x={750} y={1150 - (1 - b) * 1200} rot={8 + (1 - b) * 30} barrido={44} fase={50} halo="rgba(60,100,255,0.4)" />
      <Pop desde={50} top={1700} tam={60}>Redmi A7 Pro</Pop>
    </AbsoluteFill>
  );
};

/* ── 3 · Contador tipo tragamonedas: menos de $9.000 al día ── */
const Rodillo = ({ digito, desde, i }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [desde, desde + 30 + i * 6], [0, 1], { ...cl, easing: Easing.out(Easing.back(1.4)) });
  const pos = (20 + digito) * p;
  return (
    <div style={{ height: 230, overflow: 'hidden', width: 150 }}>
      <div style={{ transform: `translateY(${-pos * 230}px)` }}>
        {Array.from({ length: 30 }, (_, k) => <div key={k} style={{ height: 230, lineHeight: '230px', textAlign: 'center' }}>{k % 10}</div>)}
      </div>
    </div>
  );
};
const D3 = () => {
  const f = useCurrentFrame();
  const z = entra(f, 6, 20);
  const brillo = entra(f, 60, 10) * (1 - entra(f, 70, 20));
  return (
    <AbsoluteFill>
      <Aura y={900} o={0.22 + brillo * 0.3} tam={800} />
      <Pop desde={0} top={260} tam={84}>Estrénalo por</Pop>
      <Pop desde={8} top={370} tam={84}>menos de</Pop>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 560, display: 'flex', justifyContent: 'center', alignItems: 'center', fontFamily: SORA, fontWeight: 800, fontSize: 200, color: V.verde, opacity: z, textShadow: `0 0 ${40 + brillo * 80}px rgba(53,208,95,0.6)` }}>
        <span>$</span><Rodillo digito={9} desde={10} i={0} /><span>.</span><Rodillo digito={0} desde={10} i={1} /><Rodillo digito={0} desde={10} i={2} /><Rodillo digito={0} desde={10} i={3} />
      </div>
      <Pop desde={56} top={830} tam={110} rot={-6}>al día 🤯</Pop>
      <Titulo lineas={['16 cuotas semanales de $60.000']} desde={76} top={1060} tam={46} color={V.verdeClaro} peso={500} />
      <Cel cual="azul" w={300} x={540} y={1560} barrido={70} op={entra(f, 70, 20) * 0.9} halo="rgba(60,100,255,0.35)" flota={8} />
    </AbsoluteFill>
  );
};

/* ── 4 · Carrusel giratorio: Redmi negro, Redmi azul, Motorola verde ── */
const D4 = () => {
  const f = useCurrentFrame();
  const giro = interpolate(f, [0, 150], [0, -240], { ...cl, easing: Easing.inOut(Easing.cubic) });
  const items = [['negro', 0, 'Redmi A7 Pro · Negro'], ['azul', 120, 'Redmi A7 Pro · Azul'], ['moto', 240, 'Motorola G06 · Verde']];
  const frente = items.reduce((m, it) => { const a = (((it[1] + giro) % 360) + 360) % 360; const d = Math.min(a, 360 - a); return d < m[0] ? [d, it] : m; }, [999, null])[1];
  return (
    <AbsoluteFill>
      <Aura y={1050} o={0.2} tam={800} color={frente[0] === 'azul' ? '60,100,255' : '53,208,95'} />
      <Pop desde={0} top={200} tam={96}>¿Cuál es el tuyo?</Pop>
      {items.map(([c, ang]) => ({ c, a: (ang + giro) * Math.PI / 180 })).sort((p, q) => Math.cos(p.a) - Math.cos(q.a)).map(({ c, a }) => {
        const z = Math.cos(a); const esc = 0.62 + 0.38 * (z + 1) / 2;
        return <Cel key={c} cual={c} w={c === 'moto' ? 380 : 360} x={540 + Math.sin(a) * 330} y={1080} escala={esc} op={0.35 + 0.65 * (z + 1) / 2} barrido={9999} flota={6} fase={c.length * 20}
          halo={c === 'azul' ? 'rgba(60,100,255,0.35)' : 'rgba(53,208,95,0.3)'} />;
      })}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1640, textAlign: 'center', fontFamily: SORA, fontWeight: 700, fontSize: 54, color: V.blanco }}>{frente[2]}</div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1720, textAlign: 'center', fontFamily: INTER, fontSize: 32, color: V.verdeClaro }}>{frente[0] === 'moto' ? '50 MP · 128 GB · 8 GB RAM' : '128 GB · 8 GB RAM'}</div>
    </AbsoluteFill>
  );
};

/* ── 5 · Plan en fichas que rebotan ── */
const Ficha = ({ arriba, abajo, desde, top, rot }) => {
  const s = useRebote(desde, 160, 10);
  return (
    <div style={{ position: 'absolute', left: 120, right: 120, top, height: 210, borderRadius: 40, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center',
      background: 'linear-gradient(135deg, rgba(53,208,95,0.22), rgba(255,255,255,0.04))', border: '2px solid rgba(159,240,181,0.4)', transform: `scale(${s}) rotate(${rot * (1 - s) + rot * 0.15}deg)`, opacity: Math.min(1, s * 2), boxShadow: '0 30px 70px rgba(0,0,0,0.5)' }}>
      <div style={{ fontFamily: SORA, fontWeight: 800, fontSize: 84, color: V.verde, letterSpacing: '-0.03em' }}>{arriba}</div>
      <div style={{ fontFamily: INTER, fontWeight: 500, fontSize: 34, color: V.blanco }}>{abajo}</div>
    </div>
  );
};
const D5 = () => (
  <AbsoluteFill>
    <Aura y={950} o={0.18} />
    <Pop desde={0} top={200} tam={96}>Así de fácil 👇</Pop>
    <Ficha arriba="$99.000" abajo="de cuota inicial" desde={10} top={420} rot={-6} />
    <Ficha arriba="$60.000" abajo="semanal · o $120.000 quincenal" desde={24} top={700} rot={6} />
    <Ficha arriba="4 meses" abajo="¡y es tuyo!" desde={38} top={980} rot={-6} />
    <Legal desde={50} top={1300} />
  </AbsoluteFill>
);

const D6 = () => <Cierre frase={['¡Cámbialo hoy!', 'Págalo en 4 meses']} />;

export const TesauroCambialo = () => {
  const escenas = [[0, 130, D1, 'neutro'], [120, 140, D2, 'azul'], [250, 150, D3, 'neutro'], [390, 160, D4, 'azul'], [540, 110, D5, 'neutro'], [640, 110, D6, 'neutro']];
  const musica = 'audio/tesauro-cambialo-musica.wav', voz = 'audio/tesauro-cambialo-voz.mp3';
  return (
    <AbsoluteFill style={{ background: V.negro }}>
      {escenas.map(([desde, dur, C, tono], i) => (
        <Sequence key={i} from={desde} durationInFrames={dur}>
          <Transicion dur={dur} entrada={i === 0 ? 1 : 10} salida={i === escenas.length - 1 ? 1 : 10}>
            <FondoCine tono={tono} />
            <C />
          </Transicion>
        </Sequence>
      ))}
      {escenas.slice(1).map(([desde], i) => <Destello key={i} en={desde + 6} />)}
      {existe(musica) && <Audio src={staticFile(musica)} volume={existe(voz) ? 0.4 : 0.9} />}
      {existe(voz) && <Audio src={staticFile(voz)} />}
    </AbsoluteFill>
  );
};
