"""Calcula cuánto abre la boca cada personaje (30 por segundo) a partir de voz.wav.
Uso: python3 envolvente.py carpeta_del_video  -> escribe envolvente.js (window.ENV)"""
import sys, json, numpy as np, soundfile as sf
d = sys.argv[1]; x, sr = sf.read(f'{d}/voz.wav')
if x.ndim > 1: x = x.mean(1)
paso = sr // 30; n = len(x) // paso
r = np.array([np.sqrt(np.mean(x[i*paso:(i+1)*paso] ** 2)) for i in range(n)])
r = np.convolve(r, [0.25, 0.5, 0.25], 'same'); r = np.clip(r / (np.percentile(r[r > 0.005], 90) + 1e-9), 0, 1)
open(f'{d}/envolvente.js', 'w').write('window.ENV=' + json.dumps([round(float(v), 2) for v in r]) + ';')
print('envolvente', n, 'cuadros')
