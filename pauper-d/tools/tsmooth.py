# temporal smoothing of the inpainted lyric patch (removes shimmer); only inside the mask, never across shot cuts
import cv2, numpy as np, os, sys
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
shots = [(536, 553), (554, 597), (598, 699), (700, 701)]
R = 3; wts = {d: np.exp(-(d / 1.6) ** 2) for d in range(-R, R + 1)}
cache = {}
def get(n):
    if n not in cache:
        f = cv2.imread(f'{src}/{n + 1:04d}.jpg').astype(np.float32)
        m = cv2.imread(f'{src}_m/{n + 1:04d}.png', 0); m = (m > 0).astype(np.float32) if m is not None else np.zeros(f.shape[:2], np.float32)
        cache[n] = (f, m)
    return cache[n]
for a, b in shots:
    for n in range(a, b + 1):
        f, m = get(n)
        if m.sum() == 0: cv2.imwrite(f'{out}/{n + 1:04d}.jpg', f.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96]); continue
        acc = np.zeros_like(f); ws = np.zeros(m.shape, np.float32)
        for d in range(-R, R + 1):
            k = n + d
            if k < a or k > b: continue
            fk, mk = get(k); w = wts[d] * mk
            acc += fk * w[..., None]; ws += w
        sm = acc / np.maximum(ws, 1e-6)[..., None]
        soft = cv2.GaussianBlur(m, (0, 0), 3); soft = np.maximum(soft, m)[..., None]
        res = sm * soft + f * (1 - soft)
        cv2.imwrite(f'{out}/{n + 1:04d}.jpg', np.clip(res, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
        for k in list(cache):
            if k < n - R: del cache[k]
print('ok')
