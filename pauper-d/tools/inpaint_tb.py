# lyric removal v2: vertically tight box around the actual glyphs (less background erased) ; saves fill + mask
import json, cv2, numpy as np, sys, os, time
sys.path.insert(0, '/tmp/claude-0/s/921603813878/scratchpad/tools')
from lama import inpaint
S = '/tmp/claude-0/s/921603813878/scratchpad'
M = json.load(open(f'{S}/masks.json'))['masks']
def tight_box(im, box):
    x0, y0, x1, y1 = box; pad = 10
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad); x1, y1 = min(im.shape[1], x1 + pad), min(im.shape[0], y1 + pad)
    roi = im[y0:y1, x0:x1].astype(np.int16); mn, mx = roi.min(2), roi.max(2)
    b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
    glyph = ((mn > 195) | ((r > 200) & (g > 160) & (b < 120))).astype(np.uint8) & cv2.dilate((mx < 80).astype(np.uint8), np.ones((5, 5), np.uint8))
    ys, xs = np.where(glyph > 0); m = np.zeros(im.shape[:2], np.uint8)
    if len(xs) < 30: cv2.rectangle(m, (box[0], box[1]), (box[2], box[3]), 255, -1); return m
    cv2.rectangle(m, (x0 + xs.min() - 12, y0 + ys.min() - 9), (x0 + xs.max() + 12, y0 + ys.max() + 9), 255, -1); return m
fd, od, frames = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
os.makedirs(od, exist_ok=True); os.makedirs(od + '_m', exist_ok=True); t0 = time.time()
for n in frames:
    off = 22 if n >= 554 else 0
    im = cv2.imread(f'{fd}/{n + 1:04d}.jpg'); mask = np.zeros(im.shape[:2], np.uint8)
    for bx in M.get(str(n + off), []): mask |= tight_box(im, bx)
    out = inpaint(im, mask, margin=72) if mask.any() else im
    cv2.imwrite(f'{od}/{n + 1:04d}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 96]); cv2.imwrite(f'{od}_m/{n + 1:04d}.png', mask)
    print(n, round(time.time() - t0), flush=True)
