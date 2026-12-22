# video 3, variant "Pop-up card": an opened pop-up card. The clip plays on the back wall, Pauper D rises out of it as a paper figure,
# slides forward on the floor and stays there; the end card pops up in front of everything.
from v3lib import *
Wc = 2120.0; K = Wc / 1800.0                                # world units per texture px (wall and floor)
TW, TH = 1800, 1560; CLX, CLY, CLW, CLH = 40, 310, 1720, 1209
FW = 1.0 * CLW / (CX1 - CX0) * K                            # world units per clip-frame px on the wall
F0 = np.array([0.0, 330.0, 3150.0]); HF = 2400.0; FTH = int(HF / K)
PAPER = (250, 246, 236)
def shade(c, top):
    a = np.array(c.convert('RGB')).astype(np.float32); h = a.shape[0]; n = 150
    g = np.ones(h, np.float32); r = np.linspace(0.80, 1.0, n) ** 0.7
    if top: g[:n] = r
    else: g[-n:] = r[::-1]
    return np.clip(a * g[:, None, None], 0, 255).astype(np.uint8)
def grain(a, seed):
    r = np.random.RandomState(seed); h, w = a.shape[:2]
    return np.clip(a.astype(np.float32) * (0.975 + 0.05 * cv2.resize(r.rand(h // 5 + 1, w // 5 + 1).astype(np.float32), (w, h))[..., None]) + r.normal(0, 2.4, (h, w, 1)), 0, 255).astype(np.uint8)
# wall
c = Image.new('RGB', (TW, TH), PAPER); d = ImageDraw.Draw(c)
d.text((900, 62), 'PAUPER D', font=INTER('Bold', 50), fill=INK, anchor='mm'); d.text((900, 196), 'RED GOLD RISE', font=ANTON(200), fill=RED, anchor='mm')
for k, col in enumerate((RED, GOLD, RED)): d.rectangle((40, CLY - 16 + k * 4, 1760, CLY - 13 + k * 4), fill=col)
WALL = grain(cv2.cvtColor(shade(c, False), cv2.COLOR_RGB2BGR), 41); WSH = (np.linspace(0.80, 1.0, 150) ** 0.7)[::-1]
def wall(i):
    t = WALL.copy(); v = cv2.resize(clipc(i), (CLW, CLH), interpolation=cv2.INTER_AREA).astype(np.float32)
    y0 = TH - 150 - CLY
    if y0 < CLH: v[y0:] *= WSH[:CLH - y0, None, None] if CLH - y0 <= 150 else 1
    t[CLY:CLY + CLH, CLX:CLX + CLW] = np.clip(v, 0, 255).astype(np.uint8); return opaque(t)
# floor: a paper football field
D2, D3, DW = 1990.0, 2070.0, 2190.0
c = Image.new('RGB', (TW, FTH), (104, 168, 96)); d = ImageDraw.Draw(c)
for n, y in enumerate(range(330, FTH, 170)):
    if n % 2: d.rectangle((0, y, TW, y + 170), fill=(116, 178, 104))
d.rectangle((0, 0, TW, 330), fill=RED)
for y in range(330, FTH, 340):
    d.rectangle((60, y - 5, TW - 60, y + 5), fill=(246, 244, 236))
    for x in (640, 1160):
        for k in range(1, 4): d.rectangle((x - 22, y + k * 85 - 3, x + 22, y + k * 85 + 3), fill=(246, 244, 236))
d.rectangle((54, 0, 66, FTH), fill=(246, 244, 236)); d.rectangle((TW - 66, 0, TW - 54, FTH), fill=(246, 244, 236))
for k, y in enumerate(range(330 + 170, FTH - 200, 340)):
    for x in (270, 1530): d.text((x, y), str(10 * (k + 1)), font=ANTON(120), fill=(236, 240, 226), anchor='mm')
lg = logo(780); d.ellipse((900 - 404, 960 - 404, 900 + 404, 960 + 404), fill=(246, 244, 236)); c.paste(lg, (900 - 390, 960 - 390), lg)
FLOOR = opaque(grain(cv2.cvtColor(shade(c, True), cv2.COLOR_RGB2BGR), 42))
# standing word
f = ANTON(360); c = Image.new('L', (1700, 520), 0); ImageDraw.Draw(c).text((850, 250), 'FAITHFUL', font=f, fill=255, anchor='mm'); m0 = np.array(c)
back_ = cv2.dilate(m0, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))); ext = np.zeros_like(m0)
for k in range(1, 15): ext = np.maximum(ext, np.roll(np.roll(m0, k, 0), k, 1))
back_ = np.maximum(back_, cv2.dilate(ext, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))))
w_ = np.zeros((520, 1700, 3), np.float32) + np.array((236, 246, 250), np.float32)
for msk, col in ((ext, (26, 18, 132)), (m0, (60, 180, 232))): a_ = (msk.astype(np.float32) / 255)[..., None]; w_ = w_ * (1 - a_) + np.array(col, np.float32) * a_
ys = np.where(back_.max(1) > 0)[0]; xs = np.where(back_.max(0) > 0)[0]
WORD = np.dstack([w_.astype(np.uint8), cv2.GaussianBlur(back_, (0, 0), 1.2)])[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
# little paper pennants along the sidelines
def flag(col):
    c = Image.new('RGBA', (330, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((20, 10, 50, 556), 14, fill=(250, 246, 236, 255)); d.polygon([(36, 22), (318, 112), (36, 214)], fill=(250, 246, 236, 255)); d.polygon([(56, 50), (262, 112), (56, 186)], fill=col + (255,))
    d.rounded_rectangle((29, 20, 41, 556), 6, fill=(196, 186, 168, 255)); return pil2tex(c)
FLAGS = [(flag(RED), -760.0, 900.0, 150.0, 1), (flag(GOLD), 760.0, 900.0, 150.0, -1), (flag(GOLD), -505.0, 1500.0, 215.0, 1), (flag(RED), 505.0, 1500.0, 215.0, -1)]
# end flap
EW, EH = 1000, 1820
c = Image.new('RGBA', (EW, EH), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, EW - 1, EH - 1), 56, fill=PAPER + (255,))
cov = COVER.resize((920, 920), Image.LANCZOS); m = Image.new('L', (920, 920), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 919, 919), 40, fill=255); c.paste(cov, (40, 40), m)
d.text((500, 1010), 'PAUPER D', font=INTER('Bold', 44), fill=RED, anchor='mm'); d.text((500, 1112), 'RED GOLD RISE', font=ANTON(140), fill=INK, anchor='mm')
END0T = c
def endtex(te):
    c = END0T.copy(); d = ImageDraw.Draw(c); k = 1 + 0.03 * math.sin(te * 5.0) * lin(te, 0.6, 0.9)
    w2, h2 = int(390 * k), int(76 * k); d.rounded_rectangle((500 - w2, 1300 - h2, 500 + w2, 1300 + h2), h2, fill=GREEN + (255,)); d.text((500, 1300), 'Listen on Spotify', font=INTER('Bold', int(64 * k)), fill=(10, 10, 10), anchor='mm')
    o = int(18 * abs(math.sin(max(te - 0.7, 0) * 4.2))); d.line([(500, 1408 + o), (500, 1490 + o)], fill=INK, width=18); d.polygon([(448, 1470 + o), (552, 1470 + o), (500, 1546 + o)], fill=INK)
    return pil2tex(c)
g = 1 - 0.25 * np.clip(np.sqrt(((np.mgrid[0:H, 0:W][1] - 540) / 900.0) ** 2 + ((np.mgrid[0:H, 0:W][0] - 900) / 1500.0) ** 2), 0, 1)[..., None]
BG = noise((np.array((226, 204, 168), np.float32)[None, None] * g).astype(np.uint8), 2, 31)
SH = STK_RECT[3] - STK_RECT[1]; SW = STK_RECT[2] - STK_RECT[0]
L2A = 273; L2B = L2A + (POP1 - 2 - POP0); MOVE0 = POP1 - 15; LEAN = float(os.environ.get('LEAN', -8))
import json
HS = {int(k): v for k, v in json.load(open(S + '/mat/headscale.json')).items()}
def norm_sticker(j):
    """live cut-out with the clip's own zoom-in taken out, so his size and place match the still figure"""
    tex = sticker(j); k = HS[SRC(j)]; tj, xj = head(SRC(j)); tr, xr = head(SRC(POP1 - 1)); ox, oy = RX0 - PADS, RY0 - PADS
    c0 = (xj - ox) - (xr - ox) / k; r0 = (tj - oy) - (tr - oy) / k
    return cv2.warpAffine(tex, np.float32([[k, 0, -c0 * k], [0, k, -r0 * k]]), (tex.shape[1], tex.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def render(i):
    t = i / FPS; pb = pulse(i); X = 110 * math.sin(2 * math.pi * t / 8.0 + 0.6) * ease_io(lin(i, 0, 30)) * (1 - 0.7 * ease_io(lin(i, END0 - 20, END0 + 8)))
    s = Scene(BG, C=(X, -700, 0), yaw=-math.degrees(math.atan2(X, 3150.0)) * 0.9, pitch=-10, oy=-190)
    s.plane(FLOOR, F0 + np.array([0, 0, -HF / 2]), Wc, pitch=-90, bright=0.98, shadow=0.34)
    op = back(lin(i, 0, 16)); th = 42 * (1 - op); Hb = TH * K; rt = D(th)
    WP = s.plane(wall(i), F0 + Rx(rt) @ np.array([0, -Hb / 2, 0]), Wc, pitch=th, bright=1.0 - 0.3 * math.sin(max(rt, 0)), shadow=0.22)
    ww = 670.0; wh = ww * WORD.shape[0] / WORD.shape[1]; a = D(-70 * (1 - back(lin(i, 3, 20))) - 4 + 1.2 * (pb - 0.4))       # the word stands up from the floor
    s.plane(WORD, F0 + np.array([0, 0, -DW]) + Rx(a) @ np.array([0, -wh / 2, 0]), ww, pitch=math.degrees(a), shadow=0.36, layer=3, soff=(24, 22))
    for n, (ft, fx, fd, fw, sgn) in enumerate(FLAGS):
        fh = fw * 560 / 330.0; a = D(-80 * (1 - back(lin(i, 5 + 3 * n, 22 + 3 * n)))); rz = D(sgn * (1.5 + 3.0 * (pulse(i - 3 * n) - 0.4)))
        tex = ft if sgn > 0 else ft[:, ::-1]; base = F0 + np.array([fx, 0, -fd]); R = Rx(a) @ Rz(rz)
        s.quad(tex, [base + R @ np.array(v) for v in ((-fw / 2, -fh, 0), (fw / 2, -fh, 0), (fw / 2, 0, 0), (-fw / 2, 0, 0))], shadow=0.3, layer=1, soff=(20, 16))
    if i >= POP0:
        u = lin(i, POP0, POP0 + 12); w = ease_io(lin(i, MOVE0, POP1)); live2 = L2A <= i <= L2B                 # he sings the same line live again when it comes back
        j = min(i, POP1 - 1) if not live2 else POP0 + (i - L2A); sc = (1.0 + 0.34 * back(u)) * (1 + 0.012 * pb)
        x0, y0, x1, y1 = pop_rect(min(i, POP1 - 1), sc); f = onplane(WP, TW, TH); lift = 20 + 230 * ease_out(u)
        QA = [f(CLX + (x - CX0) * CLW / float(CX1 - CX0), CLY + y * CLH / 1080.0, lift) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        sw = SW * FW * 0.70; hh = SH * FW * 0.70; base = F0 + np.array([0, PADS * FW * 0.5, -D2]); R = Rz(D(1.2 * (pb - 0.4)))
        QB = [base + R @ np.array(v) for v in ((-sw / 2, -hh, 0), (sw / 2, -hh, 0), (sw / 2, 0, 0), (-sw / 2, 0, 0))]
        Q = [qa * (1 - w) + qb * w for qa, qb in zip(QA, QB)]; a = lin(i, L2A - 1, L2A + 2) if live2 else 1.0
        if a < 1: s.quad(sticker(POP1 - 1), Q, shadow=0.38, layer=1, soff=(30, 26))
        s.quad(norm_sticker(j) if live2 else sticker(j), Q, shadow=0.38 if a >= 1 else 0.0, layer=1, soff=(30, 26), op=a)
    if i >= END0:
        te = t - T_END; u = back(lin(i, END0, END0 + 15)); ew = 670.0; eh = ew * EH / EW; tex = endtex(te); rows = max(int(EH * min(u, 1.0)), 2); up = eh * u
        base = F0 + np.array([0, 0, -D3]); R = Rx(D(LEAN))
        P = [base + R @ np.array(v) for v in ((-ew / 2, -up, 0), (ew / 2, -up, 0), (ew / 2, -up + eh * rows / EH, 0), (-ew / 2, -up + eh * rows / EH, 0))]
        s.quad(tex[:rows], P, shadow=0.4, layer=2, soff=(30, 30))
    return s.render()
if __name__ == '__main__': run(render)
