import { Composition } from 'remotion';
import { Publicidad } from './Publicidad';
import { TesauroEstrena, TesauroProximo } from './tesauro/Videos';
import { TesauroCambialo } from './tesauro/Dinamico';
import { DURACION, FPS } from './config';
export const Raiz = () => (
  <>
    <Composition id="Publicidad" component={Publicidad} durationInFrames={DURACION} fps={FPS} width={1080} height={1920} />
    <Composition id="TesauroEstrena" component={TesauroEstrena} durationInFrames={750} fps={30} width={1080} height={1920} />
    <Composition id="TesauroProximo" component={TesauroProximo} durationInFrames={750} fps={30} width={1080} height={1920} />
    <Composition id="TesauroCambialo" component={TesauroCambialo} durationInFrames={750} fps={30} width={1080} height={1920} />
  </>
);
