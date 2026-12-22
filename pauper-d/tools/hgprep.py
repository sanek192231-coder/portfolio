# the lip-synced avatar clip (green screen, 25 fps) -> cut-out textures in the same layout as the live cut-out of the mic shot (frame 2311)
import sys, os, cv2, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/921603813878/scratchpad/tools')
import v3lib as L
S = L.S; cap = cv2.VideoCapture(S + '/hgsrc/hg.mp4'); n = int(cap.get(7)); fr = []
while True:
    ok, im = cap.read()
    if not ok: break
    fr.append(im)
print('frames', len(fr))
def key(im):
    f = im.astype(np.float32); g = f[..., 1] - np.maximum(f[..., 0], f[..., 2]); a = 1 - np.clip((g - 40) / 50.0, 0, 1)
    fg = (a > 0.5).astype(np.uint8); nl, lab, st, _ = cv2.connectedComponentsWithStats(fg); big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); a[lab != big] = 0          # only him
    bgm = (a < 0.5).astype(np.uint8); nl, lab, st, _ = cv2.connectedComponentsWithStats(bgm)
    for k in range(1, nl):                                                                                                         # small green patches inside him are the hoodie, not background
        x, y, w, h, ar = st[k]
        if ar < 2500 and x > 0 and y > 0 and x + w < im.shape[1] and y + h < im.shape[0]: a[lab == k] = 1
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), 0.8)
    near = cv2.dilate((a < 0.98).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; o = f.copy(); lim = np.maximum(f[..., 0], f[..., 2]) + 6; o[..., 1] = np.where(near, np.minimum(f[..., 1], lim), f[..., 1])   # no green fringe
    return np.clip(o, 0, 255).astype(np.uint8), a
# where his face is, against the reference face of the mic shot
ref = cv2.cvtColor(L.clip(2311 - 2205), cv2.COLOR_BGR2GRAY); rm = np.zeros((1080, 1920), np.uint8); rm[395:590, 850:1045] = 255
sift = cv2.SIFT_create(contrastThreshold=0.02); bf = cv2.BFMatcher(); kr, dr = sift.detectAndCompute(ref, rm); C = np.float32([952, 520]); P = []
for a in range(0, len(fr), 6):
    kf, df = sift.detectAndCompute(cv2.cvtColor(fr[a], cv2.COLOR_BGR2GRAY), None); mm = bf.knnMatch(dr, df, k=2); good = [x for x, y in mm if x.distance < 0.75 * y.distance]
    if len(good) < 12: continue
    A, inl = cv2.estimateAffinePartial2D(np.float32([kr[m.queryIdx].pt for m in good]), np.float32([kf[m.trainIdx].pt for m in good]), method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if A is None or inl.sum() < 10: continue
    P.append([np.hypot(A[0, 0], A[1, 0]), *(A[:, :2] @ C + A[:, 2])])
P = np.array(P); sc, cx, cy = np.median(P, 0); print('tracked', len(P), 'scale', P[:, 0].min().round(3), sc.round(3), P[:, 0].max().round(3), 'centre', cx.round(1), cy.round(1), 'spread', P[:, 1:].std(0).round(1))
M = np.float32([[sc, 0, cx - sc * C[0]], [0, sc, cy - sc * C[1]]])                      # mic-shot frame coordinates -> avatar clip
os.makedirs(S + '/hgtex', exist_ok=True); touch = 0
for a, im in enumerate(fr):
    col, al = key(im); w = cv2.warpAffine(col, M, (1920, 1080), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(al, M, (1920, 1080), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP)
    mm = (np.clip(m, 0, 1) * 255).astype(np.uint8); touch += int(mm[L.RY0:, L.RX0].max() > 100 or mm[L.RY0:, L.RX1 - 1].max() > 100)
    cv2.imwrite(f'{S}/hgtex/{a:04d}.png', L.sticker_tex(w, None, True, mm), [cv2.IMWRITE_PNG_COMPRESSION, 1])
print('frames touching the side of the texture', touch)
o = [cv2.imread(f'{S}/hgtex/{a:04d}.png', cv2.IMREAD_UNCHANGED) for a in (60, 150, 236, 300)]; bgc = np.full(o[0].shape[:2] + (3,), (120, 90, 60), np.uint8)
cv2.imwrite(S + '/chk/hgtex.jpg', np.hstack([(x[..., :3] * (x[..., 3:] / 255.0) + bgc * (1 - x[..., 3:] / 255.0)).astype(np.uint8) for x in o] + [L.norm_sticker(106)[..., :3]]))
