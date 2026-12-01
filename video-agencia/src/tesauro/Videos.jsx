import React from 'react';
import { AbsoluteFill, Sequence, Audio, staticFile, interpolate, useCurrentFrame, Easing } from 'remotion';
import { FondoCine, Transicion, Destello, Titulo, existe } from '../comun/base';
import { V, Cel, Etiq, Pastilla, Aura, Legal, Cierre, pesos, cl, entra, SORA, INTER } from './comun';

const verde = (t) => <span style={{ color: V.verde }}>{t}</span>;

/* Monta una lista de escenas [desde, dur, Componente, tono] con transiciones, destellos, música y voz */
const Montaje = ({ escenas, musica, voz }) => (
  <AbsoluteFill style={{ background: V.negro }}>
    {escenas.map(([desde, dur, C, tono], i) => (
      <Sequence key={i} from={desde} durationInFrames={dur}>
        <Transicion dur={dur} entrada={i === 0 ? 1 : 14} salida={i === escenas.length - 1 ? 1 : 14}>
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

/* ═════════════ VIDEO 1 · "ESTRENA HOY" (Redmi protagonista) ═════════════ */

const E1a = () => { // 0–4.3 s · gancho: Redmi negro sube con barrido de luz
  const f = useCurrentFrame();
  const s = entra(f, 0, 50);
  return (
    <AbsoluteFill>
      <Aura y={1150} o={0.22 * s} />
      <Etiq texto="Tesauro Créditos" desde={4} top={200} />
      <Titulo lineas={['Estrena hoy.']} desde={8} top={260} tam={124} peso={700} />
      <Titulo lineas={[verde('Redmi A7 Pro')]} desde={22} top={420} tam={72} />
      <Cel cual="negro" w={520} x={540} y={1240 + (1 - s) * 500} escala={1.15 - 0.15 * s} barrido={40} rot={(1 - s) * -6} />
    </AbsoluteFill>
  );
};

const E1b = () => { // 4–9 s · dos colores
  const f = useCurrentFrame();
  const a = entra(f, 0, 30), b = entra(f, 10, 30);
  return (
    <AbsoluteFill>
      <Aura x={300} y={1050} o={0.14} tam={600} />
      <Aura x={780} y={1050} o={0.2} tam={600} color="60,100,255" />
      <Titulo lineas={['Elige tu color']} desde={4} top={210} tam={88} />
      <Cel cual="negro" w={410} x={330 - (1 - a) * 200} y={1080} rot={-7} barrido={18} op={a} fase={0} />
      <Cel cual="azul" w={410} x={750 + (1 - b) * 200} y={1120} rot={7} barrido={30} op={b} fase={45} halo="rgba(60,100,255,0.35)" />
      <div style={{ position: 'absolute', top: 360, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 60, fontFamily: INTER, fontWeight: 600, fontSize: 30, letterSpacing: '0.2em', color: V.blanco }}>
        {[['#1b1c20', 'NEGRO', 16], ['#13235a', 'AZUL', 24]].map(([c, t, d]) => {
          const p = entra(f, d, 16);
          return <div key={t} style={{ display: 'flex', alignItems: 'center', gap: 14, opacity: p }}><span style={{ width: 34, height: 34, borderRadius: '50%', background: c, border: '2px solid rgba(255,255,255,0.6)' }} />{t}</div>;
        })}
      </div>
      <Pastilla texto="128 GB" desde={40} x={90} y={1600} />
      <Pastilla texto="8 GB RAM" desde={48} x={640} y={1600} />
    </AbsoluteFill>
  );
};

const E1c = () => { // 9–15 s · precio y planes
  const f = useCurrentFrame();
  const n = interpolate(f, [10, 45], [0, 99000], { ...cl, easing: Easing.out(Easing.cubic) });
  const z = entra(f, 10, 30);
  return (
    <AbsoluteFill>
      <Aura y={560} o={0.2} tam={700} />
      <Cel cual="azul" w={300} x={900} y={1500} rot={14} barrido={60} op={0.55} halo="rgba(60,100,255,0.25)" />
      <Etiq texto="Llévatelo con" desde={2} top={250} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 320, textAlign: 'center', fontFamily: SORA, fontWeight: 700, fontSize: 210, letterSpacing: '-0.04em', color: V.blanco, opacity: z, transform: `scale(${0.85 + 0.15 * z})`, textShadow: '0 0 60px rgba(53,208,95,0.35)' }}>{pesos(n)}</div>
      <Titulo lineas={['de cuota inicial']} desde={16} top={580} tam={58} color={V.verdeClaro} peso={500} />
      {[['16 cuotas semanales', '$60.000', 50], ['8 cuotas quincenales', '$120.000', 62]].map(([t, v, d], i) => {
        const p = entra(f, d, 22);
        return (
          <div key={t} style={{ position: 'absolute', left: 90, right: 90, top: 780 + i * 210, height: 170, borderRadius: 34, padding: '0 50px', display: 'flex', alignItems: 'center', justifyContent: 'space-between',
            background: 'linear-gradient(135deg, rgba(53,208,95,0.14), rgba(255,255,255,0.03))', border: '1px solid rgba(159,240,181,0.3)', opacity: p, transform: `translateX(${(1 - p) * (i ? 120 : -120)}px)`, boxShadow: '0 30px 60px rgba(0,0,0,0.5)' }}>
            <div style={{ fontFamily: INTER, fontWeight: 500, fontSize: 36, color: V.blanco }}>{t}<div style={{ fontSize: 24, color: V.gris, marginTop: 6 }}>{i ? 'o si prefieres' : 'pagas'}</div></div>
            <div style={{ fontFamily: SORA, fontWeight: 700, fontSize: 64, color: V.verde }}>{v}</div>
          </div>
        );
      })}
      <Titulo lineas={['En 4 meses', verde('es tuyo.')]} desde={92} top={1240} tam={96} peso={700} />
      <Legal desde={100} top={1780} />
    </AbsoluteFill>
  );
};

const E1d = () => { // 15–20 s · también Motorola (Redmi sigue al frente)
  const f = useCurrentFrame();
  const r = entra(f, 0, 30), m = entra(f, 16, 30);
  return (
    <AbsoluteFill>
      <Aura x={380} y={1080} o={0.2} tam={650} color="60,100,255" />
      <Aura x={790} y={1000} o={0.16} tam={500} />
      <Titulo lineas={['Y si prefieres…']} desde={4} top={200} tam={70} color={V.gris} peso={500} />
      <Titulo lineas={[<>Motorola {verde('G06')}</>]} desde={18} top={300} tam={96} peso={700} />
      <Cel cual="moto" w={400} x={790 + (1 - m) * 160} y={1020} rot={8} barrido={34} op={m * 0.95} fase={30} halo="rgba(53,208,95,0.32)" />
      <Cel cual="azul" w={470} x={360 - (1 - r) * 160} y={1150} rot={-5} barrido={60} op={r} halo="rgba(60,100,255,0.35)" />
      <Pastilla texto="Verde oscuro" desde={40} x={640} y={1510} chico />
      <Pastilla texto="50 MP · 128 GB" desde={48} x={600} y={1600} chico />
      <Pastilla texto="Redmi A7 Pro" desde={56} x={110} y={1700} chico />
      <Titulo lineas={['Mismo plan, mismo precio.']} desde={70} top={1790} tam={44} color={V.verdeClaro} peso={500} />
    </AbsoluteFill>
  );
};

const E1e = () => <Cierre frase={['Estrena hoy,', 'págalo en 4 meses']} />;

export const TesauroEstrena = () => (
  <Montaje musica="audio/tesauro-estrena-musica.wav" voz="audio/tesauro-estrena-voz.mp3" escenas={[
    [0, 130, E1a, 'neutro'], [120, 160, E1b, 'azul'], [270, 190, E1c, 'neutro'], [450, 160, E1d, 'azul'], [600, 150, E1e, 'neutro'],
  ]} />
);

/* ═════════════ VIDEO 2 · "TU PRÓXIMO CELULAR" ═════════════ */

const E2a = () => { // gancho: acercamiento al Redmi azul
  const f = useCurrentFrame();
  const z = interpolate(f, [0, 120], [1.9, 1], { ...cl, easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill>
      <Aura y={1100} o={0.25} color="60,100,255" />
      <Cel cual="azul" w={520} x={540} y={1180} escala={z} barrido={50} halo="rgba(60,100,255,0.4)" />
      <Titulo lineas={['Tu próximo celular']} desde={10} top={220} tam={92} peso={700} />
      <Titulo lineas={[verde('te está esperando.')]} desde={20} top={330} tam={80} />
    </AbsoluteFill>
  );
};

const E2b = () => { // ¿Cuál te llevas?
  const f = useCurrentFrame();
  const r = entra(f, 0, 30), m = entra(f, 12, 30);
  return (
    <AbsoluteFill>
      <Aura x={380} y={1050} o={0.22} tam={650} color="60,100,255" />
      <Aura x={820} y={1050} o={0.14} tam={450} />
      <Titulo lineas={['¿Cuál te llevas?']} desde={4} top={200} tam={96} peso={700} />
      <Cel cual="moto" w={330} x={820 + (1 - m) * 140} y={1050} rot={9} barrido={36} op={m * 0.9} fase={50} />
      <Cel cual="azul" w={500} x={380 - (1 - r) * 140} y={1080} rot={-4} barrido={24} op={r} halo="rgba(60,100,255,0.38)" />
      <div style={{ position: 'absolute', left: 80, top: 1560, opacity: entra(f, 36, 20) }}>
        <div style={{ fontFamily: SORA, fontWeight: 700, fontSize: 56, color: V.blanco }}>Redmi A7 Pro</div>
        <div style={{ fontFamily: INTER, fontSize: 30, color: V.verdeClaro, marginTop: 6 }}>Negro · Azul · 128 GB · 8 GB RAM</div>
      </div>
      <div style={{ position: 'absolute', right: 80, top: 1720, textAlign: 'right', opacity: entra(f, 50, 20) }}>
        <div style={{ fontFamily: SORA, fontWeight: 600, fontSize: 38, color: V.blanco }}>Motorola G06</div>
        <div style={{ fontFamily: INTER, fontSize: 26, color: V.gris, marginTop: 4 }}>Verde oscuro · 50 MP</div>
      </div>
    </AbsoluteFill>
  );
};

const E2c = () => { // 3 pasos
  const f = useCurrentFrame();
  const pasos = [['01', 'Escríbenos', 'por WhatsApp'], ['02', 'Paga $99.000', 'de cuota inicial'], ['03', 'Llévatelo hoy', 'y págalo en 4 meses']];
  return (
    <AbsoluteFill>
      <Aura y={900} o={0.14} />
      <Cel cual="negro" w={280} x={930} y={1560} rot={-14} barrido={90} op={0.5} halo="rgba(53,208,95,0.15)" />
      <Etiq texto="Así de fácil" desde={2} top={240} />
      <Titulo lineas={['Estrénalo en', verde('3 pasos')]} desde={6} top={300} tam={96} peso={700} />
      {pasos.map(([n, t, s], i) => {
        const d = 34 + i * 26; const p = entra(f, d, 22);
        const lin = entra(f, d + 10, 30);
        return (
          <div key={n} style={{ position: 'absolute', left: 90, right: 90, top: 640 + i * 300, display: 'flex', alignItems: 'center', gap: 44, opacity: p, transform: `translateY(${(1 - p) * 40}px)` }}>
            <div style={{ width: 160, height: 160, borderRadius: 40, flexShrink: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SORA, fontWeight: 700, fontSize: 68, color: '#06170c',
              background: `linear-gradient(135deg, #6ff09a, ${V.verde})`, boxShadow: `0 0 ${40 * lin}px rgba(53,208,95,0.5)` }}>{n}</div>
            <div>
              <div style={{ fontFamily: SORA, fontWeight: 700, fontSize: 64, color: V.blanco, letterSpacing: '-0.02em' }}>{t}</div>
              <div style={{ fontFamily: INTER, fontSize: 36, color: V.gris, marginTop: 4 }}>{s}</div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const E2d = () => { // beneficio: préstamos
  const f = useCurrentFrame();
  const n = interpolate(f, [30, 75], [0, 3000000], { ...cl, easing: Easing.out(Easing.cubic) });
  const z = entra(f, 30, 30);
  return (
    <AbsoluteFill>
      <Aura y={820} o={0.24} tam={800} />
      <Titulo lineas={['Paga a tiempo', 'y accede a']} desde={4} top={300} tam={82} peso={600} />
      <Etiq texto="Préstamos hasta" desde={24} top={600} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 660, textAlign: 'center', fontFamily: SORA, fontWeight: 700, fontSize: 150, letterSpacing: '-0.04em', color: V.verde, opacity: z, transform: `scale(${0.85 + 0.15 * z})`, textShadow: '0 0 70px rgba(53,208,95,0.5)' }}>
        {pesos(n)}<span style={{ fontSize: 80, verticalAlign: 'top' }}>*</span>
      </div>
      <Titulo lineas={['Y construyes tu', verde('historial crediticio.')]} desde={80} top={980} tam={64} peso={500} />
      <Cel cual="azul" w={300} x={540} y={1560} barrido={100} op={entra(f, 40, 30) * 0.85} halo="rgba(60,100,255,0.3)" flota={6} />
      <Legal desde={90} top={1800} texto="*Préstamos sujetos a evaluación y aprobación, al completar el pago de tus cuotas." />
    </AbsoluteFill>
  );
};

const E2e = () => <Cierre frase={['Tu próximo celular', 'está en Tesauro']} />;

export const TesauroProximo = () => (
  <Montaje musica="audio/tesauro-proximo-musica.wav" voz="audio/tesauro-proximo-voz.mp3" escenas={[
    [0, 140, E2a, 'azul'], [130, 160, E2b, 'neutro'], [280, 200, E2c, 'neutro'], [470, 150, E2d, 'neutro'], [610, 140, E2e, 'neutro'],
  ]} />
);
