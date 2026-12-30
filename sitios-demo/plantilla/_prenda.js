function prenda(tipo, color, extra = "#1b1720") {
  const g = "g" + (++uid);
  const sombra = `<defs><linearGradient id="${g}" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".18"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient></defs>`;
  const L = `stroke="#1b1720" stroke-width="4" stroke-linejoin="round"`;
  const S = `fill="url(#${g})"`;
  const formas = {
    camiseta: p => `<path d="M62 42 88 30q12 14 24 0l26 12 30 30-20 20-12-9v117H64V83l-12 9-20-20z" fill="${p}" ${L}/><path d="M62 42 88 30q12 14 24 0l26 12 30 30-20 20-12-9v117H64V83l-12 9-20-20z" ${S}/><path d="M88 30q12 18 24 0" fill="none" ${L}/>`,
    buzo: p => `<path d="M60 48 84 34h32l24 14 22 70-18 6-14-50v126H70V74l-14 50-18-6z" fill="${p}" ${L}/><path d="M60 48 84 34h32l24 14 22 70-18 6-14-50v126H70V74l-14 50-18-6z" ${S}/><path d="M80 36q20 34 40 0" fill="${p}" ${L}/><path d="M80 150h40v28H80z" fill="none" ${L}/><path d="M94 60v22M106 60v22" stroke="${extra}" stroke-width="3"/>`,
    jean: p => `<path d="M64 30h72l12 182h-38l-10-112-10 112H52z" fill="${p}" ${L}/><path d="M64 30h72l12 182h-38l-10-112-10 112H52z" ${S}/><path d="M64 46h72M100 46v54M72 46q2 20 18 22M128 46q-2 20-18 22" fill="none" stroke="#1b1720" stroke-width="3" stroke-dasharray="6 5"/>`,
    vestido: p => `<path d="M84 30h32l4 46q36 70 44 138H36q8-68 44-138z" fill="${p}" ${L}/><path d="M84 30h32l4 46q36 70 44 138H36q8-68 44-138z" ${S}/><path d="M80 78q20 12 40 0" fill="none" stroke="${extra}" stroke-width="7"/><path d="M84 30v-14M116 30v-14" ${L}/>`,
    chaqueta: p => `<path d="M58 44 82 30l18 16 18-16 24 14 22 78-18 6-12-46v124H66V82l-12 46-18-6z" fill="${p}" ${L}/><path d="M58 44 82 30l18 16 18-16 24 14 22 78-18 6-12-46v124H66V82l-12 46-18-6z" ${S}/><path d="M100 46v160M82 30l8 40 10-24 10 24 8-40" fill="none" ${L}/><circle cx="88" cy="120" r="3" fill="#1b1720"/><circle cx="112" cy="120" r="3" fill="#1b1720"/>`,
    falda: p => `<path d="M70 50h60l30 140H40z" fill="${p}" ${L}/><path d="M70 50h60l30 140H40z" ${S}/><path d="M70 50h60v14H70zM86 64l-14 126M114 64l14 126" fill="none" ${L}/>`,
    tenis: p => `<path d="M28 150q2-40 30-44l40-30q14 22 40 26l32 6q14 4 14 22v20H28z" fill="${p}" ${L}/><path d="M28 150q2-40 30-44l40-30q14 22 40 26l32 6q14 4 14 22v20H28z" ${S}/><path d="M28 150h156v20H28z" fill="#fff" ${L}/><path d="M86 94l12 8M76 102l12 8M66 110l12 8" stroke="${extra}" stroke-width="4"/>`,
    gorra: p => `<path d="M44 140q0-70 60-70t58 64z" fill="${p}" ${L}/><path d="M44 140q0-70 60-70t58 64z" ${S}/><path d="M150 132q40 2 46 18-40 8-76-6z" fill="${p}" ${L}/><circle cx="104" cy="70" r="6" fill="${extra}" ${L}/>`,
    bolso: p => `<path d="M70 86q0-46 30-46t30 46" fill="none" stroke="#1b1720" stroke-width="9"/><path d="M42 84h116l-10 120H52z" fill="${p}" ${L}/><path d="M42 84h116l-10 120H52z" ${S}/><path d="M60 112h80" stroke="${extra}" stroke-width="5"/>`
  };
  return `<svg viewBox="0 0 200 240" aria-hidden="true">${sombra}${(formas[tipo] || formas.camiseta)(color)}</svg>`;
}