from v3lib import *
import json
def prof(f):
    m = MATTE[f] > 128; rows = np.where(m.sum(1) > 8)[0]; top = int(rows[0]); w = np.convolve(m.sum(1).astype(np.float32), np.ones(7) / 7, 'same'); return w[top:]
ref = prof(SRC(POP1 - 1)); d = np.arange(20, 300, dtype=np.float32); res = {}
for f in sorted(MATTE):
    p = prof(f); best = None
    for k in np.arange(0.6, 1.8, 0.01):
        x = d / k; ok = x < len(p) - 1
        v = k * np.interp(x[ok], np.arange(len(p)), p); e = float(np.mean(np.abs(v - ref[d[ok].astype(int)])))
        if best is None or e < best[0]: best = (e, k)
    res[f] = best[1]
ks = sorted(res); arr = np.array([res[f] for f in ks]); sm = np.array([np.sum(arr * np.exp(-0.5 * ((np.arange(len(arr)) - n) / 3.0) ** 2)) / np.sum(np.exp(-0.5 * ((np.arange(len(arr)) - n) / 3.0) ** 2)) for n in range(len(arr))])
json.dump({str(f): round(float(v), 4) for f, v in zip(ks, sm)}, open(S + '/mat/headscale.json', 'w'))
print([(f, round(res[f], 2), round(float(v), 2)) for f, v in zip(ks, sm)][::5])
