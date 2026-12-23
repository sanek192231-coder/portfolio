# Original music + sound design for the ad, synthesised from scratch (no samples).  python audio.py <25|15> <out.wav>
import numpy as np, sys, wave
from scipy.signal import butter, sosfilt, fftconvolve
V, OUT = sys.argv[1], sys.argv[2]; SR = 44100; rng = np.random.default_rng(7)
C = dict(D=15, ab=1.2, s2=2.5, s3=5.5, s4=8.5, s5=11, s6=13, end=13, pops=[.5, 1, 1.5, 2], days=[.2, .5, .8]) if V == '15' else \
    dict(D=25, ab=1.5, s2=3, s3=7, s4=12, s5=17, s6=20, end=22, pops=[.5, 1.5, 2.5, 3.5], days=[.4, .9, 1.4])
N = int(C['D'] * SR); hasC = C['end'] > C['s6']
dry = np.zeros(N + SR * 3); wet = np.zeros_like(dry); duck = np.zeros_like(dry)   # duck = music bus that pumps with the kick
def add(bus, t0, x, g=1.0):
    i = int(t0 * SR)
    if i < 0: x = x[-i:]; i = 0
    bus[i:i + len(x)] += x[:len(bus) - i] * g
tt = lambda d: np.arange(int(d * SR)) / SR
def filt(x, kind, f, order=2): return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)
noise = lambda d: rng.standard_normal(int(d * SR))
mf = lambda m: 440 * 2 ** ((m - 69) / 12)

def kick(g=1.0):
    t = tt(.32); f = 46 + 110 * np.exp(-t * 32); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) * g + filt(noise(.32), 'high', 3000) * np.exp(-t * 300) * .12
def clap():
    t = tt(.22); n = filt(noise(.22), 'band', [900, 3600]); e = np.exp(-t * 26) + .7 * np.exp(-np.abs(t - .012) * 400) + .5 * np.exp(-np.abs(t - .024) * 400); return n * e * .5
def hat(op=False):
    d = .16 if op else .05; t = tt(d); return filt(noise(d), 'high', 7500) * np.exp(-t * (22 if op else 75)) * .32
def pluck(m, d=.5, bright=1.0):
    t = tt(d); f = mf(m); x = sum(np.sin(2 * np.pi * f * h * t + h) / h * np.exp(-t * (3.2 + h * 2.6 / bright)) for h in range(1, 9)); return x * (1 - np.exp(-t * 900)) * .3
def bass(m, d):
    t = tt(d); f = mf(m); x = np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 9)
    return x * np.minimum(1, t * 200) * np.exp(-t * 2.2) * np.minimum(1, (d - t) * 60) * .5
def pad(ms, d):
    t = tt(d); x = sum(np.sin(2 * np.pi * mf(m) * (1 + dt) * t + i) for i, m in enumerate(ms) for dt in (-.003, .003)); return x * np.minimum(1, t * 3) * np.minimum(1, (d - t) * 3) * .035
def bell(m, d=1.4, g=1.0):
    t = tt(d); f = mf(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 7) + .25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 11)) * .3 * g
def blip(m, d=.16):
    t = tt(d); f = mf(m) * (1 + .25 * np.exp(-t * 60)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22) * .35
def whoosh(d=.5, f0=500, f1=6000, g=.35):
    n = noise(d); t = tt(d); out = np.zeros_like(n); K = 12
    for k in range(K):                                  # crude swept band-pass: cross-faded fixed bands
        fc = f0 * (f1 / f0) ** (k / (K - 1)); w = np.exp(-((t / d * (K - 1) - k) ** 2) / 1.2)
        out += filt(n, 'band', [fc * .7, min(fc * 1.4, SR * .45)]) * w
    return out * np.sin(np.pi * t / d) ** 1.5 * g
def boom(g=1.0):
    t = tt(1.4); return (np.sin(2 * np.pi * (38 + 30 * np.exp(-t * 9)) * t) * np.exp(-t * 3.2) * .9 + filt(noise(1.4), 'high', 5000) * np.exp(-t * 3.5) * .16) * g
def riser(d):
    t = tt(d); x = filt(noise(d), 'high', 2500) * (t / d) ** 2.2 * .3; f = 220 * 2 ** (t / d * 2); return x + np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d) ** 2 * .1

# ---- café: room tone, steam, cup, payment beep
room = filt(noise(C['s2'] + .4), 'low', 420) * .05; room *= np.minimum(1, tt(C['s2'] + .4) * 6) * np.minimum(1, (C['s2'] + .4 - tt(C['s2'] + .4)) * 3); add(dry, 0, room)
t = tt(1.25); add(dry, 0, filt(noise(1.25), 'high', 3800) * np.sin(np.pi * t / 1.25) ** .7 * .11)                 # espresso steam
t = tt(.25); add(dry, .3, sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, dcy in ((2150, 38), (3380, 52), (5230, 70))) * .1); add(wet, .3, blip(60) * .5)
add(dry, C['ab'] - .2, whoosh(.4, 700, 5000, .28))
tp = C['ab'] + .55
for dt, f, d in ((0, 1568, .075), (.115, 2093, .13)):
    t = tt(d); x = np.sin(2 * np.pi * f * t) * np.minimum(1, t * 600) * np.minimum(1, (d - t) * 500) * .2; add(dry, tp + dt, x); add(wet, tp + dt, x * .4)
add(dry, C['s2'] - .9, riser(.9)); add(dry, C['s2'] - .45, whoosh(.6, 400, 8000, .4))

# ---- music, 120 BPM, bars of 2 s from the reveal.  F – C – Dm – Bb
CH = [(41, [53, 57, 60, 67]), (36, [52, 55, 60, 62]), (38, [53, 57, 62, 64]), (34, [53, 58, 62, 60])]; ARP = [0, 2, 1, 3, 2, 3, 1, 2]
T0, TE = C['s2'], C['D']; nb = int(np.ceil((TE - T0) / 2))
def sect(t):   # which part of the film a beat falls into
    if t < C['s3']: return 'price'
    if t < C['s4']: return 'demo'
    if t < C['s5']: return 'incl'
    if t < C['s6']: return 'days'
    if t < C['end']: return 'cafe'
    return 'end'
kicks = []
for b in range(nb):
    root, tones = CH[b % 4]; tb = T0 + b * 2
    if tb >= TE - .1: break
    stop = TE - 1.0                                     # the band stops one second before the end, tails ring out
    add(duck, tb, pad([m for m in tones] + [root + 12], min(2.05, max(.3, TE - tb))), 1.0 if sect(tb) != 'cafe' else .7)
    for s in range(8):                                  # eighth notes
        ts = tb + s * .25; sc = sect(ts)
        if ts >= stop: break
        beat = s % 2 == 0
        g = dict(price=.8, demo=1, incl=1, days=.75, cafe=.45, end=1)[sc]
        add(duck, ts, pluck(tones[ARP[s]] + 12, .55, 1.0 if sc != 'cafe' else .5), g); add(wet, ts, pluck(tones[ARP[s]] + 12, .55), g * .35)
        if sc in ('demo', 'incl', 'end') or (sc == 'price' and beat): add(duck, ts, bass(root + (12 if s in (3, 6) else 0), .24), .9)
        if sc == 'days' and beat: add(duck, ts, bass(root, .45), .7)
        if beat and sc in ('price', 'demo', 'incl', 'end') and not (sc == 'price' and (s // 2) % 2 == 1 and ts < T0 + 2):
            kicks.append(ts); add(dry, ts, kick(), .8)
        if s in (2, 6) and sc in ('demo', 'incl', 'end'): c = clap(); add(dry, ts, c, .55); add(wet, ts, c, .25)
        if sc in ('demo', 'incl', 'end'): add(dry, ts, hat(s == 7), .5 if beat else .9)
        if sc == 'price' and not beat: add(dry, ts, hat(), .5)
# accents on the picture
add(dry, C['s2'], boom()); add(wet, C['s2'], bell(77, 1.6), .7)
kq = (C['s3'] - C['s2']) / 4; add(wet, C['s2'] + 1.0 * kq, bell(84, 1.8) + bell(89, 1.8) * .6, 1.0); add(dry, C['s2'] + 1.0 * kq, bell(84, 1.2), .5)   # the price lands
for ts in (C['s3'], C['s4'], C['s5']): add(dry, ts - .32, whoosh(.5, 500, 7000, .3))
L = (C['s4'] - C['s3'] - .45) / 3
for j in (1, 2): add(dry, C['s3'] + .22 + j * L - .25, whoosh(.45, 800, 5000, .2))
for i, b in enumerate(C['pops']): x = blip([81, 84, 86, 89][i]); add(dry, C['s4'] + b, x, .8); add(wet, C['s4'] + b, x, .6); add(wet, C['s4'] + b, bell([81, 84, 86, 89][i], .9, .5), .6)
for i, b in enumerate(C['days']): x = blip([77, 81, 84][i], .12); add(dry, C['s5'] + b, x, .9); add(wet, C['s5'] + b, x, .5)
a3 = C['s5'] + C['days'][2]
for j, m in enumerate((84, 89, 93)): add(wet, a3 + .42 + j * .09, bell(m, 1.5, .6)); add(dry, a3 + .42 + j * .09, bell(m, .8, .3))
if hasC:
    add(dry, C['s6'] - .5, riser(.5) * .6); room2 = filt(noise(C['end'] - C['s6']), 'low', 420) * .04; add(dry, C['s6'], room2)
    add(dry, C['end'] - .45, whoosh(.6, 400, 8000, .4))
add(dry, C['end'], boom(.9)); add(wet, C['end'], bell(77, 2.0) + bell(84, 2.0) * .7, .8)
ke = min(1, (C['D'] - C['end']) / 3); add(wet, C['end'] + .95 * ke, bell(89, 1.6), .7); add(dry, C['end'] + .95 * ke, blip(89), .6)
# final chord at the stop
root, tones = CH[int((TE - 1.0 - T0) // 2) % 4]
for m in tones: add(wet, TE - 1.0, pluck(m + 12, 1.6), .8)
add(dry, TE - 1.0, kick(), .8); add(duck, TE - 1.0, bass(root, .9), .9)

# sidechain, reverb, master
gain = np.ones_like(dry)
for k in kicks: i = int(k * SR); t = tt(.3); gain[i:i + len(t)] = np.minimum(gain[i:i + len(t)], 1 - .55 * np.exp(-t * 9))
ir_t = tt(1.5); ir = np.stack([rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 4.2) for _ in range(2)]); ir[:, :int(.012 * SR)] = 0
mono = dry + duck * gain; send = wet + duck * gain * .25 + filt(dry, 'high', 600) * .12
st = np.stack([mono + fftconvolve(send, ir[c])[:len(mono)] * .05 for c in range(2)])[:, :N]
st = filt(st, 'high', 28); st[:, -int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)) ** 1.5; st[:, :int(.01 * SR)] *= np.linspace(0, 1, int(.01 * SR))
st = np.tanh(st * 1.6 / np.percentile(np.abs(st), 99.9)) ; st = st / np.abs(st).max() * 10 ** (-1 / 20)
rms = 20 * np.log10(np.sqrt((st ** 2).mean())); print('dur', N / SR, 'rms dBFS', round(rms, 1), 'peak', round(20 * np.log10(np.abs(st).max()), 1))
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st.T * 32767).astype('<i2').tobytes()); w.close()
