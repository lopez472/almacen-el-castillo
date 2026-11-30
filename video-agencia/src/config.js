// ✏️ Edita aquí los datos de tu marca. El video los toma automáticamente.
export const MARCA = {
  nombre: 'TU MARCA',              // se muestra si no hay logo en public/marca/logo.png
  eslogan: 'Diseño web profesional',
  whatsapp: '+57 300 000 0000',
  web: 'www.tumarca.com',
  instagram: '@tumarca',
};

// Colores de la campaña
export const COLOR = {
  negro: '#050506',
  grafito: '#121318',
  linea: 'rgba(255,255,255,0.12)',
  blanco: '#f5f3ee',
  gris: '#9a9aa3',
  oro: '#d8b46a',
  oroClaro: '#f1d9a3',
};

export const FPS = 30;
// Duración de cada escena en cuadros (30 cuadros = 1 segundo)
export const ESCENAS = {
  e1: { desde: 0, dur: 160 },     // 0–5 s
  e2: { desde: 150, dur: 160 },   // 5–10 s
  e3: { desde: 300, dur: 250 },   // 10–18 s
  e4: { desde: 540, dur: 220 },   // 18–25 s
  e5: { desde: 750, dur: 150 },   // 25–30 s
};
export const DURACION = 900;
