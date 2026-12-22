# ten framing variants for video 3: the clip plays on the screen(s) of a generated plate (tvx/v10/p1..p10.png)
#   v10.py board                      -> tvx/v10/board.jpg (one still per variant)
#   v10.py <k> <outdir> [frames]      -> frames of variant k (1..10) as 0001.jpg..
import sys, cv2, numpy as np, math, os
sys.path.insert(0, '/tmp/claude-0/s/921603813878/scratchpad/tools')
from v3lib import *
from PIL import ImageFilter
D = S + '/tvx/v10/'
NAMES = ['Таймс-сквер', 'Дирижабль з екраном', 'Вітрина з теліками', 'Концертний екран', 'Проєкція на будівлю', 'Аркадний автомат', 'Бумбокс', 'Вантажівка з екраном', 'Зупинка з екраном', 'Ретро-консоль у руці']
END0 = 371
def order(q):
    c = q.mean(0); q = q[np.argsort(np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]))]; k = int(np.argmin(q.sum(1))); return np.float32(np.roll(q, -k, axis=0))   # clockwise from top-left
_P = {}
def plate(k):
    if k in _P: return _P[k]
    im = cv2.resize(cv2.imread(D + f'p{k}.png'), (1080, 1920), interpolation=cv2.INTER_LANCZOS4); f = im.astype(np.float32); g = f[..., 1] - np.maximum(f[..., 0], f[..., 2]); m = np.clip((g - 40) / 60.0, 0, 1)
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8)); keep = np.zeros(m.shape, np.float32); Q = []
    for c in range(1, n):
        if st[c, cv2.CC_STAT_AREA] < 9000: continue
        cm = (lab == c).astype(np.uint8); hull = cv2.convexHull(max(cv2.findContours(cm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)); q = None
        for e in np.linspace(0.01, 0.12, 23):
            ap = cv2.approxPolyDP(hull, e * cv2.arcLength(hull, True), True)
            if len(ap) == 4: q = ap.reshape(4, 2).astype(np.float32); break
        if q is None: q = cv2.boxPoints(cv2.minAreaRect(hull))
        q = order(q); c0 = q.mean(0); q = c0 + (q - c0) * 1.035; Q.append((st[c, cv2.CC_STAT_AREA], q)); keep[lab == c] = 1
    m = cv2.GaussianBlur(cv2.dilate(m * keep, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
    near = cv2.dilate(keep, np.ones((91, 91), np.uint8)) > 0                # green spill on the bezel around a screen goes neutral too
    o = f.copy(); o[..., 1] = np.where((m > 0.02) | near, np.minimum(f[..., 1], np.maximum(f[..., 0], f[..., 2]) + 4), f[..., 1]); Q.sort(key=lambda t: -t[0])
    _P[k] = (np.clip(o, 0, 255), m[..., None], [q for _, q in Q]); return _P[k]
def static(w, h, seed):
    r = np.random.RandomState(seed); a = cv2.resize(r.rand(h // 4 + 1, w // 4 + 1).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST) * 150 + 60; return np.dstack([a * 1.04, a, a * 0.97])
def screen_pic(fr, a, wq):
    """the clip frame fitted to a screen of aspect a without cutting the lyric captions (centre 80 % of the width always stays)"""
    hq = int(round(wq / a)); ca = min(max(a, 1.42), 16 / 9.0); cw = int(round(1080 * ca)); x0 = (1920 - cw) // 2; src = fr[:, x0:x0 + cw]
    if abs(a - ca) < 0.02: return cv2.resize(src, (wq, hq), interpolation=cv2.INTER_AREA)
    k = max(wq / cw, hq / 1080.0); bg = cv2.resize(src, (int(cw * k) + 1, int(1080 * k) + 1), interpolation=cv2.INTER_AREA); by = (bg.shape[0] - hq) // 2; bx = (bg.shape[1] - wq) // 2
    bg = (cv2.GaussianBlur(bg[by:by + hq, bx:bx + wq], (0, 0), 14).astype(np.float32) * 0.45).astype(np.uint8); k = min(wq / cw, hq / 1080.0); fg = cv2.resize(src, (int(cw * k), int(1080 * k)), interpolation=cv2.INTER_AREA)
    y = (hq - fg.shape[0]) // 2; x = (wq - fg.shape[1]) // 2; bg[y:y + fg.shape[0], x:x + fg.shape[1]] = fg; return bg
def crt(a):
    h, w = a.shape[:2]; a = a * (0.90 + 0.10 * (np.arange(h) % 3 > 0))[:, None, None]; yy, xx = np.mgrid[0:h, 0:w]; u = (xx - w / 2) / (w / 2); v = (yy - h / 2) / (h / 2)
    return a * (1 - 0.30 * (u * u * v * v + 0.25 * (u ** 4 + v ** 4)))[..., None] * 1.04 + 8
def glass(a):
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; g = np.clip(1 - (xx / w * 0.7 + yy / h) * 1.5, 0, 1) ** 2; return a * 0.93 + 255 * 0.10 * g[..., None]
_UI = {}
def player(i):
    """a music-player screen: the clip plays where the cover sits, title, progress and buttons below"""
    j = min(i, END0 + 12); fr = clipc(j); bg = cv2.GaussianBlur(cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 22); bg = cv2.resize(bg, (1080, 1920), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    gr = np.linspace(0.62, 0.20, 1920, dtype=np.float32)[:, None, None]; o = bg * gr + np.float32((18, 14, 16)) * (1 - gr)
    X0, Y0, CW_, CH_ = 60, 400, 960, 676
    if 'm' not in _UI:
        mk = Image.new('L', (CW_ * 2, CH_ * 2), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, CW_ * 2 - 1, CH_ * 2 - 1), 72, fill=255); _UI['m'] = np.asarray(mk.resize((CW_, CH_), Image.LANCZOS), np.float32)[..., None] / 255
        sh = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(sh).rounded_rectangle((X0 - 6, Y0 + 14, X0 + CW_ + 6, Y0 + CH_ + 34), 44, fill=170); _UI['s'] = np.asarray(sh.filter(ImageFilter.GaussianBlur(28)), np.float32)[..., None] / 255
        u = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); d = ImageDraw.Draw(u); W_ = (255, 255, 255, 255); Gy = (255, 255, 255, 170)
        d.line([(132, 596), (164, 628), (196, 596)], fill=W_, width=9, joint='curve'); d.text((1080, 612), 'NOW PLAYING', font=INTER('Medium', 52), fill=Gy, anchor='mm')
        cov = COVER.resize((264, 264), Image.LANCZOS); cm = Image.new('L', (264, 264), 0); ImageDraw.Draw(cm).rounded_rectangle((0, 0, 263, 263), 30, fill=255); u.paste(cov, (120, 2240), cm)
        d.text((432, 2322), 'Red Gold Rise', font=INTER('Bold', 104), fill=W_, anchor='lm'); d.text((432, 2440), 'Pauper D', font=INTER('Regular', 72), fill=Gy, anchor='lm')
        d.ellipse((1924, 2330, 2040, 2446), outline=W_, width=8); d.line([(1982, 2360), (1982, 2416)], fill=W_, width=8); d.line([(1954, 2388), (2010, 2388)], fill=W_, width=8)
        d.rounded_rectangle((120, 2632, 2040, 2646), 7, fill=(255, 255, 255, 80)); d.text((2040, 2716), '0:15', font=INTER('Medium', 52), fill=Gy, anchor='rm')
        cy = 2950; d.ellipse((1080 - 128, cy - 128, 1080 + 128, cy + 128), fill=W_); d.rounded_rectangle((1080 - 46, cy - 52, 1080 - 14, cy + 52), 8, fill=(20, 18, 18, 255)); d.rounded_rectangle((1080 + 14, cy - 52, 1080 + 46, cy + 52), 8, fill=(20, 18, 18, 255))
        for sx, sg in ((620, -1), (1540, 1)): d.polygon([(sx - sg * 44, cy - 54), (sx - sg * 44, cy + 54), (sx + sg * 40, cy)], fill=W_); d.rounded_rectangle((sx + sg * 40 - 8 if sg > 0 else sx - 52, cy - 54, sx + sg * 40 + 8 if sg > 0 else sx - 36, cy + 54), 4, fill=W_)
        _UI['u'] = np.asarray(u.resize((1080, 1920), Image.LANCZOS), np.float32)
    o = o * (1 - 0.55 * _UI['s']); pic = cv2.resize(fr, (CW_, CH_), interpolation=cv2.INTER_AREA).astype(np.float32)
    if i < 9: s_ = 1 - i / 9.0; pic = pic * (1 - s_) + np.float32((30, 26, 28)) * s_
    m = _UI['m']; o[Y0:Y0 + CH_, X0:X0 + CW_] = pic * m + o[Y0:Y0 + CH_, X0:X0 + CW_] * (1 - m); u = _UI['u']; al = u[..., 3:4] / 255; o = o * (1 - al) + u[..., 2::-1] * al
    c = rgb(np.clip(o, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(c); t = min(i, END0) / 450.0; x1 = 60 + 960 * t; d.rounded_rectangle((60, 1316, x1, 1323), 3, fill=(255, 255, 255)); d.ellipse((x1 - 13, 1319 - 13, x1 + 13, 1319 + 13), fill=(255, 255, 255))
    d.text((60, 1358), f'0:{int(min(i, END0) / 30):02d}', font=INTER('Medium', 26), fill=(200, 200, 200), anchor='lm'); return cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR).astype(np.float32)
def end_card(i):
    bg = cv2.GaussianBlur(cv2.resize(clipc(350), (3413, 1920))[:, 1166:2246], (0, 0), 38).astype(np.float32) * 0.42 + np.array((14, 12, 30), np.float32)
    c = rgb(np.clip(bg, 0, 255).astype(np.uint8)); cov = COVER.resize((760, 760), Image.LANCZOS); mk = Image.new('L', (760, 760), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 759, 759), 44, fill=255)
    sh = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(sh).rounded_rectangle((150, 330, 930, 1110), 60, fill=150); c.paste(Image.new('RGB', (1080, 1920), (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(30))); c.paste(cov, (160, 300), mk)
    d = ImageDraw.Draw(c); d.text((540, 1146), 'PAUPER D', font=INTER('Bold', 44), fill=GOLD, anchor='mm'); d.text((540, 1242), 'RED GOLD RISE', font=ANTON(124), fill=(250, 246, 236), anchor='mm')
    for k in range(64):                                         # audio spectrum, moving
        e = 0.12 + 0.88 * math.exp(-((k - 14) / 7.0) ** 2) * (0.6 + 0.4 * math.sin(i * 0.9 + k * 1.7) ** 2) + 0.25 * math.exp(-((k - 40) / 9.0) ** 2) * math.sin(i * 0.6 + k * 2.3) ** 2; hh = 8 + 120 * e; x = 156 + k * 12
        d.rounded_rectangle((x, 1404 - hh, x + 7, 1404), 3, fill=(250, 246, 236) if k % 9 else GOLD)
    d.rounded_rectangle((180, 1452, 900, 1592), 70, fill=GREEN); d.text((540, 1522), 'Listen on Spotify', font=INTER('Bold', 62), fill=(10, 10, 10), anchor='mm'); b = 10 * math.sin(i * 0.35)
    d.line([(540, 1630 + b), (540, 1700 + b)], fill=(250, 246, 236), width=16); d.polygon([(492, 1690 + b), (588, 1690 + b), (540, 1760 + b)], fill=(250, 246, 236)); return cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR)
def scene(k, i, zoom=True):
    if k == 13:
        o = player(i)
        if i >= END0: t = min(1, (i - END0) / 10.0); t = t * t * (3 - 2 * t); o = o * (1 - t) + end_card(i).astype(np.float32) * t
        return np.clip(o, 0, 255).astype(np.uint8)
    base, m, Q = plate(k); j = min(i, END0 + 12); fr = clip(j); lay = np.zeros((1920, 1080, 3), np.float32)
    for n, q in enumerate(Q):
        wq = int(min(1200, max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3])))); hq0 = max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])); pic = screen_pic(fr, wq / hq0, wq).astype(np.float32); hq = pic.shape[0]
        if k in (11, 14): pic = crt(pic)
        if k == 12: pic = glass(pic)
        if i < 9: s = 1 - i / 9.0; pic = pic * (1 - s) + static(wq, hq, i * 7 + n) * s          # the screen wakes up from static
        H = cv2.getPerspectiveTransform(np.float32([[0, 0], [wq, 0], [wq, hq], [0, hq]]), q); w = cv2.warpPerspective(pic, H, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        qm = cv2.fillConvexPoly(np.zeros((1920, 1080), np.uint8), np.int32(q), 255); qm = cv2.dilate(qm, np.ones((9, 9), np.uint8))[..., None] > 0; lay = np.where(qm, w, lay)
    o = lay * m + base * (1 - m)
    if zoom:                                                    # slow push-in towards the main screen
        z = 1 + 0.10 * min(i, END0) / END0; c0 = Q[0].mean(0); cx = 540 + (c0[0] - 540) * 0.5; cy = 960 + (c0[1] - 960) * 0.5; M = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]]); o = cv2.warpAffine(o, M, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if i >= END0: t = min(1, (i - END0) / 10.0); t = t * t * (3 - 2 * t); o = o * (1 - t) + end_card(i).astype(np.float32) * t
    return np.clip(o, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    if sys.argv[1] == 'pick':
        PK = [(14, 84, 'Один телік'), (13, 150, 'Плеєр як у Spotify'), (12, 290, 'Екран у машині')]; FW, FH, G, TOP, CAP = 648, 1152, 36, 180, 90; W = 3 * FW + 4 * G; H = TOP + FH + CAP + G
        c = Image.new('RGB', (W, H), (246, 241, 232)); d = ImageDraw.Draw(c); d.text((G, 66), 'PAUPER D — RED GOLD RISE', font=ANTON(70), fill=RED, anchor='lm'); d.text((G, 134), 'Відео 3 · три обрані варіанти з кліпом · чернетки', font=INTER('Medium', 32), fill=INK, anchor='lm')
        for n, (k, fi, nm) in enumerate(PK):
            im = scene(k, fi, zoom=False); cv2.imwrite(D + f's{k}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 93]); x = G + n * (FW + G); c.paste(rgb(cv2.resize(im, (FW, FH), interpolation=cv2.INTER_AREA)), (x, TOP)); d.text((x, TOP + FH + 40), f'{n + 1}. {nm}', font=INTER('Bold', 36), fill=RED, anchor='lm')
        c.save(D + 'pick.jpg', quality=91); print(c.size); sys.exit()
    if sys.argv[1] == 'board':
        FI = [22, 84, 150, 290, 352, 84, 200, 300, 60, 352]; FW, FH, G, TOP, CAP = 432, 768, 28, 170, 84; W = 5 * FW + 6 * G; H = TOP + 2 * (FH + CAP) + G
        c = Image.new('RGB', (W, H), (246, 241, 232)); d = ImageDraw.Draw(c); d.text((G, 62), 'PAUPER D — RED GOLD RISE', font=ANTON(66), fill=RED, anchor='lm'); d.text((G, 126), 'Відео 3 · 10 варіантів з кліпом · чернетки', font=INTER('Medium', 30), fill=INK, anchor='lm')
        for k in range(1, 11):
            im = scene(k, FI[k - 1], zoom=False); cv2.imwrite(D + f's{k}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 93]); x = G + ((k - 1) % 5) * (FW + G); y = TOP + ((k - 1) // 5) * (FH + CAP)
            c.paste(rgb(cv2.resize(im, (FW, FH), interpolation=cv2.INTER_AREA)), (x, y)); d.text((x, y + FH + 34), f'{k}. {NAMES[k - 1]}', font=INTER('Bold', 30), fill=RED, anchor='lm')
        c.save(D + 'board.jpg', quality=91); print(c.size)
    else:
        k = int(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True); only = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(450)
        for i in only: cv2.imwrite(f'{out}/{i + 1:04d}.jpg', scene(k, i), [cv2.IMWRITE_JPEG_QUALITY, 95])
