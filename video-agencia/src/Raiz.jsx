import { Composition } from 'remotion';
import { Publicidad } from './Publicidad';
import { DURACION, FPS } from './config';
export const Raiz = () => (
  <Composition id="Publicidad" component={Publicidad} durationInFrames={DURACION} fps={FPS} width={1080} height={1920} />
);
