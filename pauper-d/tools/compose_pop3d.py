# video 3 (15 s, 9:16): a paper-collage world rendered as a layered 3D scene (perspective camera, depth, cast shadows).
# A phone drops onto the page playing the clip, Pauper D comes out of its screen as a live cut-out and sings, the phone falls away and the clip takes over as the big photo.
import cv2, numpy as np, math, sys, os
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/s/921603813878/scratchpad'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plan15 import src as SRC, N, T_END, POP0, POP1, BEAT0
W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ONLY = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
F = lambda n, s: ImageFont.truetype(f'{S}/fonts2/{n}', s)
INTER = lambda w, s: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-%s.otf" % w, s)
ANTON = 'Anton-Regular.ttf'; MARK = 'PermanentMarker-Regular.ttf'
RED = (196, 30, 36); GOLD = (250, 196, 40); GREEN = (0, 146, 70); CREAM = (246, 238, 216); INK = (20, 15, 12); WHITE = (250, 248, 240)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lin(t, a, b): return clamp((t - a) / (b - a))
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x * x
def lerp(a, b, x): return a + (b - a) * x
def bgra(pil): return cv2.cvtColor(np.array(pil.convert('RGBA')), cv2.COLOR_RGBA2BGRA)

# ---------------------------------------------------------------- textures
def torn(w, h, col, seed, amp=10):
    r = np.random.RandomState(seed); pts = []
    for x in range(0, w + 1, 22): pts.append((x, r.randint(0, amp)))
    for y in range(0, h + 1, 22): pts.append((w - r.randint(0, amp), y))
    for x in range(w, -1, -22): pts.append((x, h - r.randint(0, amp)))
    for y in range(h, -1, -22): pts.append((r.randint(0, amp), y))
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(t).polygon(pts, fill=col + (255,))
    n = np.random.RandomState(seed + 50).normal(0, 6, (h, w, 1)); a = np.array(t).astype(np.float32); a[..., :3] = np.clip(a[..., :3] + n, 0, 255)
    return bgra(Image.fromarray(a.astype(np.uint8)))
def text_tex(txt, font, fill, pad=24):
    d = ImageDraw.Draw(Image.new('RGB', (4, 4))); bb = d.textbbox((0, 0), txt, font=font)
    t = Image.new('RGBA', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(t).text((pad - bb[0], pad - bb[1]), txt, font=font, fill=fill); return bgra(t)
BM = 320                                               # background margin around the 1080x1920 stage
rs = np.random.RandomState(5)
big = cv2.resize(rs.rand((H + 2 * BM) // 40, (W + 2 * BM) // 40).astype(np.float32), (W + 2 * BM, H + 2 * BM), interpolation=cv2.INTER_CUBIC)
BG = np.clip(np.array((204, 228, 238), np.float32) * (0.95 + 0.07 * big[..., None]) + rs.normal(0, 7, (H + 2 * BM, W + 2 * BM, 1)), 0, 255).astype(np.uint8)
STR_T = [torn(1700, 110, c, i) for i, c in enumerate((RED, GOLD, GREEN))]
STR_B = [torn(1700, 150, c, i + 5) for i, c in enumerate((RED, GOLD, GREEN))]
LOGO_IM = Image.open(f'{S}/pauper-logo.png').convert('RGB')
def logo_tex(d):
    im = LOGO_IM.resize((d, d), Image.LANCZOS); m = Image.new('L', (d, d), 0); ImageDraw.Draw(m).ellipse((1, 1, d - 2, d - 2), fill=255); o = Image.new('RGBA', (d, d)); o.paste(im, (0, 0), m); return bgra(o)
LOGO = logo_tex(200)
LCOL = [(RED, CREAM), (INK, GOLD), (GREEN, CREAM), (GOLD, INK), (CREAM, RED), (RED, GOLD), (INK, CREAM), (GREEN, GOLD)]
LETT = []
for i, ch in enumerate('FAITHFUL'):
    bgc, fg = LCOL[i]; t = Image.new('RGBA', (82, 112), bgc + (255,)); ImageDraw.Draw(t).text((41, 58), ch, font=F(ANTON if i % 2 else MARK, 88 if i % 2 else 78), fill=fg, anchor='mm'); LETT.append(bgra(t))
LROT = (-6, 4, -3, 7, -5, 3, -7, 5)
TAPE = np.zeros((56, 190, 4), np.uint8); TAPE[..., :3] = (96, 214, 250); TAPE[..., 3] = 222
TITLE = text_tex('Red Gold Rise', F(MARK, 96), INK)
TITLE2 = text_tex('Red Gold Rise', F(MARK, 128), INK)
lab = Image.new('RGBA', (430, 84), (0, 0, 0, 0)); ImageDraw.Draw(lab).rounded_rectangle((0, 0, 429, 83), 42, fill=INK + (255,)); ImageDraw.Draw(lab).text((215, 42), 'PAUPER D', font=F(ANTON, 50), fill=GOLD, anchor='mm'); LABEL = bgra(lab)
pl = Image.new('RGBA', (640, 128), (0, 0, 0, 0)); ImageDraw.Draw(pl).rounded_rectangle((0, 0, 639, 127), 64, fill=(30, 215, 96, 255)); ImageDraw.Draw(pl).text((320, 64), 'Listen on Spotify', font=INTER('Bold', 56), fill=(10, 10, 10), anchor='mm'); PILL = bgra(pl)
ar = Image.new('RGBA', (150, 210), (0, 0, 0, 0)); ad = ImageDraw.Draw(ar); ad.line([(75, 8), (72, 150)], fill=INK + (255,), width=20); ad.polygon([(18, 120), (132, 124), (74, 204)], fill=INK + (255,)); ARROW = bgra(ar)
cov = cv2.imread(f"{S}/edit/f0.png")[0:1080, 390:1530]; cov = cv2.resize(cov, (640, 640), interpolation=cv2.INTER_AREA)
COVER = np.full((688, 688, 4), 255, np.uint8); COVER[..., :3] = (240, 248, 250); COVER[24:664, 24:664, :3] = cov

def card_tex(im):                                      # main photo: centre 80% of the clip frame keeps the lyric line whole
    c = np.full((743, 1040, 4), 255, np.uint8); c[..., :3] = (240, 248, 250)
    c[20:723, 20:1020, :3] = cv2.resize(im[:, 192:1728], (1000, 703), interpolation=cv2.INTER_AREA); return c
def pol_tex(sq):
    c = np.full((510, 424, 4), 255, np.uint8); c[..., :3] = (240, 248, 250); c[22:402, 22:402, :3] = sq; return c
# small live snapshots (caption-free crops of other clip moments): name -> (src first, src last, cx, y0, size)
POL = {'crowd': (936, 988, 0.40, 0.0, 1.0), 'gg': (1093, 1134, 0.50, 0.16, 0.54), 'mic': (2255, 2330, 0.50, 0.17, 0.53), 'fans': (330, 420, 0.60, 0.14, 0.56)}
cap = cv2.VideoCapture(S + '/clip/src.mp4'); PF = {}
for k, (a, b, cx, y0, sz) in POL.items():
    cap.set(cv2.CAP_PROP_POS_FRAMES, a); L = []
    for f in range(a, b + 1):
        ok, im = cap.read(); p = int(sz * 1080); x0 = int(cx * 1920 - p / 2); yy = int(y0 * 1080)
        L.append(cv2.resize(im[yy:yy + p, x0:x0 + p], (380, 380), interpolation=cv2.INTER_AREA))
    PF[k] = L
def pol_frame(k, n): L = PF[k]; return pol_tex(L[int(clamp(n, 0, len(L) - 1))])

# phone (landscape) playing the whole 16:9 frame, so the lyric line stays uncropped
PW, PH, SX, SY = 1012, 592, 26, 26; PX, PY = 540, 800
_p = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); _d = ImageDraw.Draw(_p)
_d.rounded_rectangle((0, 0, PW - 1, PH - 1), 64, fill=(26, 23, 22, 255)); _d.rounded_rectangle((3, 3, PW - 4, PH - 4), 61, outline=(92, 88, 86, 255), width=3)
_d.ellipse((8, PH // 2 - 6, 20, PH // 2 + 6), fill=(60, 58, 60, 255))
PHONE = bgra(_p)
_m = Image.new('L', (960, 540), 0); ImageDraw.Draw(_m).rounded_rectangle((0, 0, 959, 539), 34, fill=255); SMASK = (np.array(_m).astype(np.float32) / 255)[..., None]
def phone_tex(im):
    t = PHONE.copy(); s = cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA)
    t[SY:SY + 540, SX:SX + 960, :3] = (s * SMASK + t[SY:SY + 540, SX:SX + 960, :3] * (1 - SMASK)).astype(np.uint8); return t
# Pauper D as a live paper cut-out: matte of the mic shot, white sticker edge
RX0, RX1, RY0, PADS = 346, 1574, 238, 16
MATTE = {f: cv2.imread(f"{S}/mat/m2/{f}.png", 0) for f in range(SRC(POP0), SRC(POP1 - 1) + 2) if os.path.exists(f"{S}/mat/m2/{f}.png")}
def _head(m):
    rows = np.where((m > 128).sum(1) > 8)[0]; top = int(rows[0]); band = m[top:top + int(0.25 * (1080 - top))] > 128
    return top, float(np.where(band)[1].mean())
_hd = {f: _head(m) for f, m in MATTE.items()}
def head(f):                                           # smooth anchor (gaussian over time), so the cut-out never jitters
    ks = [k for k in range(f - 12, f + 13) if k in _hd]; w = np.array([math.exp(-0.5 * ((k - f) / 5.0) ** 2) for k in ks]); w /= w.sum()
    return float((w * [_hd[k][0] for k in ks]).sum()), float((w * [_hd[k][1] for k in ks]).sum())
_K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))
def sticker_tex(im, f):
    m = MATTE[f][RY0:, RX0:RX1]; h, w = m.shape
    mp = np.zeros((h + 2 * PADS, w + 2 * PADS), np.uint8); mp[PADS:PADS + h, PADS:PADS + w] = m; mp[PADS + h:, PADS:PADS + w] = m[-1:]
    col = np.zeros((h + 2 * PADS, w + 2 * PADS, 3), np.uint8); col[PADS:PADS + h, PADS:PADS + w] = im[RY0:, RX0:RX1]
    edge = cv2.GaussianBlur(cv2.dilate((mp > 110).astype(np.uint8) * 255, _K), (0, 0), 1.3); edge[-PADS + 6:] = 0
    mf = (mp.astype(np.float32) / 255)[..., None]; mf[PADS + h:] = 0
    t = np.zeros((h + 2 * PADS, w + 2 * PADS, 4), np.uint8); t[..., :3] = (col * mf + np.array((238, 247, 250), np.float32) * (1 - mf)).astype(np.uint8); t[..., 3] = edge; return t
def pulse(i):                                          # soft "tun-tun" on the beat: quick smooth rise, slow smooth fall
    b = ((i - BEAT0) % 14.0625) / 14.0625
    return ease_io(b / 0.24) if b < 0.24 else 1 - ease_io((b - 0.24) / 0.76)
def back(u): u = clamp(u); return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2

# ---------------------------------------------------------------- 3D
FOC = 2600.0
def camera(t):
    k = ease_out(lin(t, 0, 1.1))
    ry = math.radians(lerp(-17, 0, k) + 7.5 * math.sin(2 * math.pi * t / 8.0) * k)
    rx = math.radians(lerp(15, 0, k) + 4.0 * math.sin(2 * math.pi * t / 6.2 + 0.8) * k)
    zoom = lerp(1.2, 1.0, k) * (1 + 0.018 * math.sin(2 * math.pi * t / 9 + 1)) * (1 + 0.009 * pulse(t * FPS))
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    return Ry @ Rx, zoom
def project(P, R, zoom):
    Q = (np.asarray(P, np.float64) - [W / 2, H / 2, 0]) @ R.T; s = FOC / (FOC - Q[:, 2]) * zoom
    return np.stack([W / 2 + Q[:, 0] * s, H / 2 + Q[:, 1] * s], 1)
def corners(w, h, cx, cy, z, rot, sc=1.0):
    a = math.radians(rot); c, s = math.cos(a), math.sin(a)
    return [(cx + (x * c - y * s) * sc, cy + (x * s + y * c) * sc, z) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
def warp_roi(tex, quad, pad=0):
    x0 = int(max(0, math.floor(quad[:, 0].min()) - pad)); y0 = int(max(0, math.floor(quad[:, 1].min()) - pad))
    x1 = int(min(W, math.ceil(quad[:, 0].max()) + pad)); y1 = int(min(H, math.ceil(quad[:, 1].max()) + pad))
    if x1 - x0 < 2 or y1 - y0 < 2: return None
    h, w = tex.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(quad - [x0, y0]))
    return x0, y0, x1, y1, cv2.warpPerspective(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def draw(canvas, e, R, zoom):
    tex = e['tex']; h, w = tex.shape[:2]; op = e.get('op', 1.0)
    if op <= 0.003: return
    C = corners(w, h, e['x'], e['y'], e['z'], e.get('rot', 0), e.get('sc', 1.0))
    z = e['z']
    if e.get('shadow', True) and z > 1:                                    # shadow cast on the layers below (light from the upper left)
        Cs = [(x + 0.28 * z, y + 0.46 * z, 0) for x, y, _ in C]; sg = 3 + 0.11 * z
        r = warp_roi(tex[..., 3], project(Cs, R, zoom), pad=int(3 * sg) + 2)
        if r is not None:
            x0, y0, x1, y1, a = r; a = cv2.GaussianBlur(a, (0, 0), sg).astype(np.float32) / 255 * (0.5 * op * e.get('sh', 1.0))
            canvas[y0:y1, x0:x1] = (canvas[y0:y1, x0:x1] * (1 - a[..., None])).astype(np.uint8)
    r = warp_roi(tex, project(C, R, zoom))
    if r is None: return
    x0, y0, x1, y1, wp = r; a = wp[..., 3:4].astype(np.float32) / 255 * op
    canvas[y0:y1, x0:x1] = (wp[..., :3] * a + canvas[y0:y1, x0:x1] * (1 - a)).astype(np.uint8)
def drop(i, f0, z_rest, rot, n=9, h=620):
    """element falls onto the page: returns (z, rot, opacity)"""
    if i < f0: return None
    x = (i - f0) / n
    if x < 1: return z_rest + h * (1 - x * x), rot + 16 * (1 - x), clamp((i - f0 + 1) / 3)
    y = (i - f0 - n) / 5.0
    return z_rest + (14 * math.sin(math.pi * y) if y < 1 else 0), rot, 1.0
def wipe(tex, p):
    if p >= 1: return tex
    t = tex.copy(); w = tex.shape[1]; x = int(w * p); t[:, x:, 3] = 0; return t

_STK = {}
def sticker(j):                                        # live cut-out for out-frame j (cached: the last one stays as the sticker)
    if j not in _STK: _STK.clear(); _STK[j] = sticker_tex(cv2.imread(f"{S}/f_v3/{j + 1:04d}.jpg"), SRC(j))
    return _STK[j]
def scene(i, clip):
    t = i / FPS; te = t - T_END; E = []
    out = ease_in(lin(te, 0, 0.45)) if te > 0 else 0.0
    pb = pulse(i)
    dn = 430 * ease_io(lin(te, 0, 0.5)) if te > 0 else 0
    for k in range(3):
        E.append(dict(tex=STR_T[k], x=540, y=160 + 140 * k, z=10 + 9 * k, rot=5))
        E.append(dict(tex=STR_B[k], x=540, y=1380 + 140 * k + dn, z=10 + 9 * k, rot=-7))
    if te < 0.3: E.append(dict(tex=wipe(TITLE, lin(i, 34, 58)), x=335, y=1482, z=40, rot=-5, sh=0.6, op=1 - lin(te, 0, 0.25)))
    # snapshots
    for name, f0, x, y, z, rot, side in (('crowd', 4, 250, 400, 62, -9, -1), ('gg', 30, 822, 1560, 70, 8, 1), ('fans', 262, 806, 1548, 92, 3, 1)):
        d = drop(i, f0, z, rot)
        if d is None: continue
        E.append(dict(tex=pol_frame(name, i - f0 - 6), x=x + side * 760 * out, y=y, z=d[0] + 220 * out, rot=d[1] + side * 22 * out, op=d[2]))
    # main photo with the clip + tapes
    cy = 960 + 1550 * out; cz = 150 + 260 * out; cr = 10 * out
    if i < POP1 + 13:                                                        # the phone: drops in, plays the clip, falls away
        d = drop(i, 0, 150, 0, n=8, h=520); fall = ease_in(lin(i, POP1, POP1 + 13))
        E.append(dict(tex=phone_tex(clip), x=PX - 120 * fall, y=PY + 1950 * fall, z=d[0] + 120 * fall, rot=d[1] - 26 * fall))
    if i >= POP0:                                                           # he comes out of the screen towards the viewer, sings,
        j = min(i, POP1 - 1); f = SRC(j); top, hx = head(f); u = (j - POP0) / 11.0   # then flies to the corner and stays in the collage as a sticker
        s = (1 + 1.1 * back(u)) * (1 + 0.016 * pb * (i < POP1)); zz = 156 + 190 * ease_out(u)
        px = PX - 480 + 0.5 * hx; py = PY - 270 + 0.5 * (top + 0.10 * (1080 - top))
        cx0 = PX - 480 + 0.25 * (RX0 + RX1); cy0 = PY - 270 + 0.25 * (RY0 + 1080)
        x = px + (cx0 - px) * s; y = py + (cy0 - py) * s; rot = 1.8 * math.sin(2 * math.pi * (j - POP0) / 28.125) * clamp(u)
        w = ease_io(lin(i, POP1, POP1 + 14)); arc = math.sin(math.pi * w)
        E.append(dict(tex=sticker(j), x=lerp(x, 246, w) - 760 * out, y=lerp(y, 398, w) - 70 * arc, z=lerp(zz, 98, w) + 110 * arc + 220 * out, sc=0.5 * lerp(s, 1.0, w),
                      rot=lerp(rot, -6, w) - 22 * out, sh=1.25))
    d = drop(i, POP1, cz, cr, n=6, h=150)
    if d: E.append(dict(tex=card_tex(clip), x=540, y=cy, z=d[0], rot=d[1], op=1.0))
    for f0, x, r in ((POP1 + 6, 106, -38), (POP1 + 9, 974, 38)):
        d = drop(i, f0, cz + 4, r, n=6, h=300)
        if d: E.append(dict(tex=TAPE, x=x, y=cy - 362, z=d[0], rot=d[1], op=d[2], sh=0.5))
    # cut-out letters
    sx = -189 * ease_io(lin(te, 0.1, 0.5)) if te > 0 else 0
    for k in range(8):
        d = drop(i, 8 + 3 * k, 110 + 9 * k, LROT[k], n=8, h=500)
        if d: E.append(dict(tex=LETT[k], x=470 + 74 * k + sx, y=300 + (k % 3) * 9 - 5 * pb, z=d[0] + 8 * pb, rot=d[1] + (1.2 if k % 2 else -1.2) * pb, op=d[2]))
    d = drop(i, 40, 120, -10)
    if d:
        E.append(dict(tex=LOGO, x=250, y=1680 + 700 * out, z=d[0], rot=d[1], op=d[2], sc=1 + 0.045 * pb))
    if te > 0:                                                              # end card, same paper world
        j = i - int(T_END * FPS)
        d = drop(j, 4, 130, -3, n=9, h=900)
        if d: E.append(dict(tex=COVER, x=540, y=770, z=d[0], rot=d[1], op=d[2]))
        d = drop(j, 13, 60, 2, n=7, h=500)
        if d: E.append(dict(tex=LABEL, x=540, y=1192, z=d[0], rot=d[1], op=d[2]))
        if te > 0.5: E.append(dict(tex=wipe(TITLE2, lin(te, 0.5, 0.85)), x=540, y=1310, z=30, rot=-2, sh=0.6))
        d = drop(j, 22, 90, -2, n=8, h=600)
        if d: E.append(dict(tex=PILL, x=540, y=1475, z=d[0], rot=d[1], op=d[2]))
        if te > 1.0: E.append(dict(tex=ARROW, x=540, y=1650 + 18 * abs(math.sin((te - 1.0) * 4.2)), z=50, rot=0, op=lin(te, 1.0, 1.15), sh=0.7))
    return sorted(E, key=lambda e: e['z'])

def render(i):
    clip = cv2.imread(f"{S}/f_v3/{min(i, N - 1) + 1:04d}.jpg")
    R, zoom = camera(i / FPS)
    q = project([(-BM, -BM, 0), (W + BM, -BM, 0), (W + BM, H + BM, 0), (-BM, H + BM, 0)], R, zoom)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [W + 2 * BM, 0], [W + 2 * BM, H + 2 * BM], [0, H + 2 * BM]]), np.float32(q))
    canvas = cv2.warpPerspective(BG, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    for e in scene(i, clip): draw(canvas, e, R, zoom)
    return canvas
for i in (ONLY or range(N)):
    cv2.imwrite(f"{OUT}/{i + 1:04d}.jpg", render(i), [cv2.IMWRITE_JPEG_QUALITY, 96])
