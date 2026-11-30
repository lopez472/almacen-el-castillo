import React from 'react';
import { AbsoluteFill, Sequence, Audio, staticFile } from 'remotion';
import { FondoCine, Transicion, Destello, existe } from './comun/base';
import { Escena1 } from './escenas/Escena1';
import { Escena2 } from './escenas/Escena2';
import { Escena3 } from './escenas/Escena3';
import { Escena4 } from './escenas/Escena4';
import { Escena5 } from './escenas/Escena5';
import { ESCENAS } from './config';

const LISTA = [['e1', Escena1, 'neutro'], ['e2', Escena2, 'azul'], ['e3', Escena3, 'oro'], ['e4', Escena4, 'neutro'], ['e5', Escena5, 'oro']];

export const Publicidad = () => (
  <AbsoluteFill style={{ background: '#050506' }}>
    {LISTA.map(([k, Componente, tono], i) => {
      const { desde, dur } = ESCENAS[k];
      return (
        <Sequence key={k} from={desde} durationInFrames={dur} name={`Escena ${i + 1}`}>
          <Transicion dur={dur} entrada={i === 0 ? 1 : 14} salida={i === LISTA.length - 1 ? 1 : 14}>
            <FondoCine tono={tono} />
            <Componente />
          </Transicion>
        </Sequence>
      );
    })}
    {['e2', 'e3', 'e4', 'e5'].map((k) => <Destello key={k} en={ESCENAS[k].desde + 6} />)}
    {existe('audio/musica.wav') && <Audio src={staticFile('audio/musica.wav')} volume={existe('audio/voz.mp3') ? 0.45 : 0.9} />}
    {existe('audio/voz.mp3') && <Audio src={staticFile('audio/voz.mp3')} />}
  </AbsoluteFill>
);
