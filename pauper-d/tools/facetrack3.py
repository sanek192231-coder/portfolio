# second pass: pin the track to his nose, so a mouth moved from one frame to another lands exactly under it (the head turns a little during the shot)
import cv2, numpy as np, json
S = '/tmp/claude-0/s/921603813878/scratchpad'; REF = 2311; OX, OY = 700, 350
T = {int(k): np.float32(v) for k, v in json.load(open(S + '/mat/facetrack2.json')).items()}; Z = np.load(S + '/mat/mouthsrc.npz'); fr = {f: Z[str(f)] for f in T}
def aligned(f, Tf, x0, y0, x1, y1):
    """frame f resampled into reference-face coordinates, window x0..x1, y0..y1"""
    M = Tf.copy(); M[:, 2] += M[:, :2] @ np.float32([x0, y0]) - np.float32([OX, OY])
    return cv2.warpAffine(fr[f], M, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
g = lambda im: cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 0.8).astype(np.float32)
NX0, NY0, NX1, NY1 = 924, 534, 982, 570; PAD = 18
tpl = g(aligned(REF, T[REF], NX0, NY0, NX1, NY1)); out = {}; ds = []
for f in sorted(T):
    win = g(aligned(f, T[f], NX0 - PAD, NY0 - PAD, NX1 + PAD, NY1 + PAD)); r = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED); _, mx, _, (px, py) = cv2.minMaxLoc(r)
    def sub(a, b, c): return 0.0 if (a - 2 * b + c) == 0 else float(np.clip(0.5 * (a - c) / (a - 2 * b + c), -0.5, 0.5))
    dx = px - PAD + (sub(r[py, px - 1], r[py, px], r[py, px + 1]) if 0 < px < r.shape[1] - 1 else 0); dy = py - PAD + (sub(r[py - 1, px], r[py, px], r[py + 1, px]) if 0 < py < r.shape[0] - 1 else 0)
    ds.append((dx, dy, mx))
ds = np.array(ds); from scipy.ndimage import gaussian_filter1d
sm = gaussian_filter1d(ds[:, :2], 1.2, axis=0, mode='nearest')
for k, f in enumerate(sorted(T)):
    A = T[f].copy(); A[:, 2] += A[:, :2] @ sm[k]; out[f] = A
    if f % 8 == 0 or f < 2256: print(f, 'd', ds[k, :2].round(1), 'cc', round(ds[k, 2], 2))
json.dump({str(f): out[f].tolist() for f in out}, open(S + '/mat/facetrack3.json', 'w'))
X0, X1, Y0, Y1 = 880, 1024, 540, 672; o = []
for f in list(range(2252, 2349, 4)):
    al = cv2.resize(aligned(f, out[f], X0, Y0, X1, Y1), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    for yy in (566, 603, 641): cv2.line(al, (0, (yy - Y0) * 2), (al.shape[1], (yy - Y0) * 2), (0, 255, 0), 1)
    for xx in (903, 952, 1001): cv2.line(al, ((xx - X0) * 2, 0), ((xx - X0) * 2, al.shape[0]), (0, 255, 0), 1)
    cv2.putText(al, str(f), (4, 20), 0, 0.65, (0, 255, 255), 2); o.append(al)
while len(o) % 9: o.append(np.zeros_like(o[0]))
cv2.imwrite(S + '/chk/track3.jpg', np.vstack([np.hstack(o[r:r + 9]) for r in range(0, len(o), 9)]))
