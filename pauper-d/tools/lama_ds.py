import cv2, numpy as np, sys, os, torch
sys.path.insert(0, '/tmp/claude-0/s/921603813878/scratchpad/tools')
from lama import M
def inp_ds(im, mask, s=0.5):
    H, W = mask.shape; w, h = int(W * s) // 8 * 8, int(H * s) // 8 * 8
    sm = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); mm = (cv2.resize(mask, (w, h)) > 0).astype(np.float32)
    mm = cv2.dilate(mm, np.ones((3, 3)))
    it = torch.from_numpy(cv2.cvtColor(sm, cv2.COLOR_BGR2RGB)).permute(2, 0, 1)[None].float() / 255
    with torch.no_grad(): o = M(it, torch.from_numpy(mm)[None, None])[0].permute(1, 2, 0).numpy()
    o = cv2.cvtColor(np.clip(o * 255, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    o = cv2.resize(o, (W, H), interpolation=cv2.INTER_CUBIC)
    soft = np.maximum(cv2.GaussianBlur((mask > 0).astype(np.float32), (0, 0), 3), (mask > 0))[..., None]
    return (o * soft + im * (1 - soft)).astype(np.uint8)
src, mdir, od, frames = sys.argv[1], sys.argv[2], sys.argv[3], [int(v) for v in sys.argv[4].split(',')]
s = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
os.makedirs(od, exist_ok=True)
for f in frames:
    im = cv2.imread(f'{src}/{f + 1:04d}.jpg'); mk = cv2.imread(f'{mdir}/{f + 1:04d}.png', 0)
    o = inp_ds(im, mk, s) if mk is not None and mk.any() else im
    cv2.imwrite(f'{od}/{f + 1:04d}.jpg', o, [cv2.IMWRITE_JPEG_QUALITY, 96]); print(f, flush=True)
