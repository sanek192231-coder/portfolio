# builds src/assets from the generated stills (gen/) and the site files (dl/)
import cv2, numpy as np, shutil, sys, glob, os
R = sys.argv[1]; G, D, A = R + '/gen/', R + '/dl/', R + '/src/assets/'

def up(im, f=2.0):
    o = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_LANCZOS4)
    b = cv2.GaussianBlur(o, (0, 0), 2.2)
    return np.clip(o.astype(np.float32) * 1.55 - b.astype(np.float32) * 0.55, 0, 255).astype(np.uint8)

a = cv2.imread(G + 'a3.png'); cv2.imwrite(A + 'a.jpg', up(a), [cv2.IMWRITE_JPEG_QUALITY, 93])
# b: soften the background figure so it reads as out-of-focus
b = cv2.imread(G + 'b2.png'); m = np.zeros(b.shape[:2], np.float32); cv2.rectangle(m, (430, 230), (768, 718), 1, -1)
m = cv2.GaussianBlur(m, (0, 0), 22)[..., None]; b = (b * (1 - m) + cv2.GaussianBlur(b, (0, 0), 20) * m).astype(np.uint8)
cv2.imwrite(A + 'b.jpg', up(b), [cv2.IMWRITE_JPEG_QUALITY, 93])
# cup thumbnail
cv2.imwrite(A + 'cup.jpg', cv2.resize(a[690:1150, 180:640], (600, 600), interpolation=cv2.INTER_LANCZOS4), [cv2.IMWRITE_JPEG_QUALITY, 93])

# c: put the site screenshot onto the blank phone screen
c = cv2.imread(G + 'c3.png'); g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); mk = (g > 236).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(mk); k = 1 + np.argmax(st[1:, 4]); mk = (lab == k).astype(np.uint8)
x0, y0, w, h = st[k][:4]
def fit(pts):  # line through points: returns (a,b,c) with ax+by=c
    vx, vy, px, py = cv2.fitLine(np.array(pts, np.float32), cv2.DIST_L2, 0, .01, .01).ravel(); return (vy, -vx, vy * px - vx * py)
ys = range(int(y0 + h * .2), int(y0 + h * .8)); xs = range(int(x0 + w * .3), int(x0 + w * .7))
L = fit([(np.argmax(mk[y]), y) for y in ys]); Rr = fit([(mk.shape[1] - 1 - np.argmax(mk[y][::-1]), y) for y in ys])
T = fit([(x, np.argmax(mk[y0 + h // 2:y0:-1, x] == 0) * -1 + y0 + h // 2) for x in xs]); B = fit([(x, np.argmax(mk[y0 + h // 2:, x] == 0) + y0 + h // 2) for x in xs])
def X(l1, l2): return np.linalg.solve(np.array([l1[:2], l2[:2]], np.float64), np.array([l1[2], l2[2]], np.float64))
q = np.array([X(L, T), X(Rr, T), X(Rr, B), X(L, B)], np.float32); print('screen quad', q.round(1).tolist())
F = 2.0; cu = up(c, F); s = cv2.imread(D + 'demo-rootline-phone.webp'); sh, sw = s.shape[:2]
H = cv2.getPerspectiveTransform(np.array([[0, 0], [sw, 0], [sw, sh], [0, sh]], np.float32), q * F)
wp = cv2.warpPerspective(s, H, (cu.shape[1], cu.shape[0]), flags=cv2.INTER_AREA)
mu = cv2.resize(mk.astype(np.float32), None, fx=F, fy=F, interpolation=cv2.INTER_LINEAR); mu = cv2.GaussianBlur(cv2.erode(mu, np.ones((3, 3))), (0, 0), 1.2)[..., None]
out = cu * (1 - mu) + (wp.astype(np.float32) * .96 + 4) * mu
cv2.imwrite(A + 'c.jpg', out.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
for f in glob.glob(D + 'demo-*.webp') + glob.glob(D + 'manrope-*.woff2') + [D + 'logo-got-it.svg']: shutil.copy(f, A)
print(sorted(os.listdir(A)))
