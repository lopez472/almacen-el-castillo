"""Música original cinematográfica-corporativa sincronizada con las escenas.
Uso: python3 herramientas/musica.py  -> public/audio/musica.wav (30 s, estéreo, 44.1 kHz)"""
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100; DUR = float(os.environ.get('DUR', 30)); N = int(DUR * SR); t = np.arange(N) / SR
rng = np.random.default_rng(int(os.environ.get('SEMILLA', 3)))
BPM = 100; BEAT = 60 / BPM; BAR = 4 * BEAT
lp = lambda x, f, o=2: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)

def pista(): return np.zeros(N)
def add(b, x, at, g=1.0):
    s = int(at * SR)
    if s >= N: return
    n = min(len(x), N - s); b[s:s + n] += g * x[:n]
def env(L, a=0.01, r=0.3):
    tt = np.arange(L) / SR; return np.minimum(1, tt / a) * np.exp(-tt / r)

# reverb: respuesta impulsiva sintética
ir_t = np.arange(int(2.6 * SR)) / SR
IR = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.75); IR = lp(IR, 6000); IR /= np.abs(IR).sum() / 8
def reverb(x, mezcla=0.35): return x * (1 - mezcla) + fftconvolve(x, IR)[:N] * mezcla

ACORDES = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G
RAICES = [45, 41, 48, 43]
SEC_E2, SEC_E3, SEC_E4, SEC_E5 = [float(x) for x in os.environ.get('CORTES', '5,10,18,25').split(',')]
SALIDA = os.environ.get('SALIDA', 'public/audio/musica.wav')

# 1) drone y colchón de cuerdas
cuerdas = pista()
for b in range(int(DUR / BAR) + 1):
    st = b * BAR; c = ACORDES[b % 4]; L = int(BAR * 1.1 * SR); tt = np.arange(L) / SR
    w = sum(np.sin(2 * np.pi * mtof(m + o) * tt * (1 + d)) for m in c for o in (0, 12) for d in (-0.003, 0.003))
    e = np.minimum(1, tt / 0.8) * np.minimum(1, (BAR * 1.1 - tt) / 0.5)
    add(cuerdas, lp(w * e, 1800 if st < SEC_E3 else 3200), st, 0.018)
drone = np.sin(2 * np.pi * mtof(33) * t) * 0.10 + np.sin(2 * np.pi * mtof(45) * t) * 0.05
drone *= np.clip(1 - (t - SEC_E3) / 3, 0.35, 1)

# 2) pulso de corcheas (crece en la escena 2, completo desde la 3)
pulso = pista()
for k in range(int(DUR / (BEAT / 2))):
    at = k * BEAT / 2; b = int(at / BAR) % 4
    if at < 2.0 or at > DUR - 1.4: continue
    L = int(0.22 * SR); tt = np.arange(L) / SR
    x = np.sign(np.sin(2 * np.pi * mtof(RAICES[b] + 12) * tt)) * env(L, 0.003, 0.08)
    vol = np.interp(at, [2, SEC_E2, SEC_E3, DUR - 2], [0.02, 0.05, 0.09, 0.09])
    add(pulso, lp(x, np.interp(at, [2, SEC_E3, 20], [500, 2200, 3500])), at, vol)

# 3) ritmo: bombo, palmas, hi-hat (desde la escena 3)
ritmo = pista()
for k in range(int(DUR / BEAT)):
    at = k * BEAT
    if at < SEC_E3 - 0.01 or at > DUR - 1.5: continue
    L = int(0.4 * SR); tt = np.arange(L) / SR; ph = 2 * np.pi * np.cumsum(45 + 90 * np.exp(-tt * 35)) / SR
    add(ritmo, np.sin(ph) * np.exp(-tt * 9), at, 0.55)
    if k % 2 == 1:
        L2 = int(0.25 * SR); add(ritmo, bp(rng.standard_normal(L2), 1200, 6000) * env(L2, 0.002, 0.07), at, 0.16)
    for h in range(2):
        L3 = int(0.05 * SR); add(ritmo, hp(rng.standard_normal(L3), 8000) * env(L3, 0.001, 0.02), at + h * BEAT / 2, 0.05)

# 4) bajo
bajo = pista()
for k in range(int(DUR / (BEAT / 2))):
    at = k * BEAT / 2
    if at < SEC_E3 or at > DUR - 1.4: continue
    b = int(at / BAR) % 4; L = int(0.3 * SR); tt = np.arange(L) / SR
    add(bajo, np.tanh(1.8 * np.sin(2 * np.pi * mtof(RAICES[b] - 12) * tt)) * env(L, 0.005, 0.18), at, 0.16)

# 5) piano: motivo que entra en la escena 3 y se eleva en la 4
piano = pista()
MOTIVO = [0, 2, 1, 2, 0, 2, 1, 2]
for b in range(int(DUR / BAR) + 1):
    st = b * BAR
    if st < SEC_E3 - 0.01 or st > DUR - 2: continue
    c = ACORDES[b % 4]; oct_ = 12 if st < SEC_E4 else 24
    for k, i in enumerate(MOTIVO):
        f0 = mtof(c[i] + oct_); L = int(1.2 * SR); tt = np.arange(L) / SR
        x = (np.sin(2 * np.pi * f0 * tt) + 0.4 * np.sin(4 * np.pi * f0 * tt) * np.exp(-tt * 3) + 0.15 * np.sin(6 * np.pi * f0 * tt) * np.exp(-tt * 6)) * np.exp(-tt * 2.6)
        add(piano, x, st + k * BEAT / 2, 0.06)

# 6) efectos de transición: subidas, impactos y barridos
fx = pista()
def subida(fin, dur=2.0, g=0.25):
    L = int(dur * SR); tt = np.arange(L) / SR
    ruido = bp(rng.standard_normal(L), 400, 7000) * (tt / dur) ** 2
    tono = np.sin(2 * np.pi * np.cumsum(200 + 900 * (tt / dur) ** 2) / SR) * (tt / dur) ** 3 * 0.3
    add(fx, (ruido + tono) * g, fin - dur)
def impacto(at, g=0.9):
    L = int(2.5 * SR); tt = np.arange(L) / SR; ph = 2 * np.pi * np.cumsum(30 + 70 * np.exp(-tt * 10)) / SR
    x = np.sin(ph) * np.exp(-tt * 2.2) + lp(rng.standard_normal(L), 300) * np.exp(-tt * 4) * 0.6
    add(fx, x * g, at)
def barrido(at, g=0.18):
    L = int(0.7 * SR); tt = np.arange(L) / SR; add(fx, bp(rng.standard_normal(L), 600, 5000) * np.sin(np.pi * tt / 0.7) ** 2 * g, at - 0.35)
for s in (SEC_E2, SEC_E4): barrido(s)
subida(SEC_E3, 2.2); impacto(SEC_E3)
subida(SEC_E5, 2.0); impacto(SEC_E5, 1.0)
# acorde final sostenido
L = int(5 * SR); tt = np.arange(L) / SR
final = sum(np.sin(2 * np.pi * mtof(m) * tt) for m in (48, 55, 60, 64, 67, 72)) * np.minimum(1, tt / 0.05) * np.exp(-tt / 2.2)
add(fx, lp(final, 4000), SEC_E5 + 0.05, 0.05)

mezcla = drone + reverb(cuerdas, 0.5) + reverb(pulso, 0.2) + ritmo + bajo + reverb(piano, 0.4) + reverb(fx, 0.3)
mezcla *= np.clip(t / 1.2, 0, 1) * np.clip((DUR - t) / 1.5, 0, 1)
mezcla = np.tanh(mezcla / np.max(np.abs(mezcla)) * 1.3) * 0.85
izq = mezcla + 0.02 * np.roll(piano, 300); der = mezcla + 0.02 * np.roll(piano, -300)
sf.write(SALIDA, np.stack([izq, der], 1), SR)
print(SALIDA, 'listo')
