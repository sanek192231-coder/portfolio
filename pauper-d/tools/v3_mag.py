# video 3, variant "Magazine": a glossy magazine lies on a table and fills the frame. The clip plays on the page, every new lyric line
# turns the page, Pauper D rises out of the picture, settles on the lower half of the page and keeps singing; the back cover is the end card.
from v3lib import *
PW, PH = 1000, 1778; PAPER = (250, 246, 236); VX, VY, VW, VH = 30, 216, 940, 661; KS = VW / float(CX1 - CX0)
MW = 1700.0; MH = MW * PH / PW; C0 = np.array([0.0, 10.0, 2500.0]); RP = Ry(D(3.0)) @ Rx(D(-9.0)) @ Rz(D(-2.0))
CUTS = [POP0, POP1, 225, 332, END0]; TURN = 15; POPS = POP0 + TURN - 3; MOVE0 = POP1 - 15
def grain(a, seed):
    r = np.random.RandomState(seed); h, w = a.shape[:2]
    return np.clip(a.astype(np.float32) * (0.975 + 0.05 * cv2.resize(r.rand(h // 5 + 1, w // 5 + 1).astype(np.float32), (w, h))[..., None]) + r.normal(0, 2.0, (h, w, 1)), 0, 255).astype(np.uint8)
def fit(d, txt, width, size):
    while d.textlength(txt, font=ANTON(size)) > width: size -= 4
    return ANTON(size)
def badge(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD); d.text((cx, cy - r * 0.26), 'NEW', font=ANTON(int(r * 0.52)), fill=INK, anchor='mm'); d.text((cx, cy + r * 0.28), 'SINGLE', font=ANTON(int(r * 0.52)), fill=INK, anchor='mm')
def lines(d, x0, y0, x1, n, seed):
    r = np.random.RandomState(seed)
    for k in range(n): d.rounded_rectangle((x0, y0 + k * 34, x1 - int(r.rand() * 0.3 * (x1 - x0)) * (k % 3 == 2), y0 + k * 34 + 15), 7, fill=(222, 215, 200))
def cover_page():
    c = Image.new('RGB', (PW, PH), PAPER); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, PW, 196), fill=RED); d.text((500, 88), 'FAITHFUL', font=ANTON(168), fill=PAPER, anchor='mm'); d.text((500, 174), 'GAME DAY ISSUE  ·  SAN FRANCISCO', font=INTER('Bold', 22), fill=GOLD, anchor='mm')
    d.text((40, 950), 'PAUPER D', font=INTER('Bold', 62), fill=RED, anchor='lm')
    d.text((34, 1150), 'RED GOLD', font=ANTON(280), fill=INK, anchor='lm'); d.text((34, 1450), 'RISE', font=ANTON(280), fill=INK, anchor='lm'); badge(d, 760, 1462, 196)
    d.rectangle((40, 1700, 960, 1706), fill=INK); d.text((40, 1738), 'NEW SINGLE OUT NOW', font=INTER('Bold', 28), fill=INK, anchor='lm'); d.text((960, 1738), 'No. 49', font=INTER('Bold', 28), fill=RED, anchor='rm')
    return c
def inner_page(head, num, seed):
    c = Image.new('RGB', (PW, PH), PAPER); d = ImageDraw.Draw(c)
    d.text((32, 100), 'FAITHFUL', font=ANTON(166), fill=RED, anchor='lm')
    for k, (t, col) in enumerate((('PAUPER D', INK), ('RED GOLD RISE', INK), ('NEW SINGLE', RED))): d.text((966, 54 + k * 46), t, font=INTER('Bold', 30), fill=col, anchor='rm')
    d.rectangle((30, 184, 970, 191), fill=INK)
    d.text((32, 978), head, font=fit(d, head, 936, 156), fill=INK, anchor='lm'); d.rectangle((30, 1064, 970, 1068), fill=RED)
    badge(d, 156, 1236, 124); lines(d, 780, 1104, 968, 12, seed); lines(d, 40, 1420, 250, 9, seed + 1)
    d.text((966, 1744), str(num), font=INTER('Bold', 30), fill=(150, 142, 130), anchor='rm')
    return c
def end_base():
    c = Image.new('RGB', (PW, PH), RED); d = ImageDraw.Draw(c); cov = COVER.resize((900, 900), Image.LANCZOS); m = Image.new('L', (900, 900), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 899, 899), 30, fill=255); c.paste(cov, (50, 60), m)
    d.text((500, 1040), 'PAUPER D', font=INTER('Bold', 46), fill=GOLD, anchor='mm'); d.text((500, 1150), 'RED GOLD RISE', font=ANTON(156), fill=PAPER, anchor='mm'); return c
def tobgr(c, seed): return grain(cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR), seed)
PAGES = [tobgr(cover_page(), 50)] + [tobgr(inner_page(h, 12 + 2 * k, 60 + k), 51 + k) for k, h in enumerate(('PAUPER D', 'GAME DAY', 'SAN FRANCISCO', 'RED GOLD RISE'))]
ENDB = end_base(); ENDG = grain(np.zeros((PH, PW, 3), np.uint8) + 128, 57).astype(np.float32) / 128.0
BLANK = tobgr(Image.new('RGB', (PW, PH), (244, 239, 228)), 58)
def end_page(te):
    c = ENDB.copy(); d = ImageDraw.Draw(c); k = 1 + 0.03 * math.sin(te * 5.0) * lin(te, 0.6, 0.9)
    w2, h2 = int(390 * k), int(76 * k); d.rounded_rectangle((500 - w2, 1352 - h2, 500 + w2, 1352 + h2), h2, fill=GREEN); d.text((500, 1352), 'Listen on Spotify', font=INTER('Bold', int(64 * k)), fill=(10, 10, 10), anchor='mm')
    o = int(18 * abs(math.sin(max(te - 0.7, 0) * 4.2))); d.line([(500, 1466 + o), (500, 1556 + o)], fill=PAPER, width=18); d.polygon([(446, 1536 + o), (554, 1536 + o), (500, 1616 + o)], fill=PAPER)
    return np.clip(cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR) * ENDG, 0, 255).astype(np.uint8)
_PG = {}
def page(p, fr, te=0.0):
    """page p with the clip frame fr in its window"""
    if p == 5: return end_page(te)
    if (p, fr) not in _PG:
        if len(_PG) > 2: _PG.clear()
        t = PAGES[p].copy(); t[VY:VY + VH, VX:VX + VW] = cv2.resize(clipc(fr), (VW, VH), interpolation=cv2.INTER_AREA); _PG[(p, fr)] = t
    return _PG[(p, fr)]
g = 1 - 0.22 * np.clip(np.sqrt(((np.mgrid[0:H, 0:W][1] - 540) / 900.0) ** 2 + ((np.mgrid[0:H, 0:W][0] - 960) / 1500.0) ** 2), 0, 1)[..., None]
TABLE = noise((np.array((150, 186, 214), np.float32)[None, None] * g).astype(np.uint8), 2, 33)
SHG = np.zeros((8, 256, 4), np.uint8); SHG[..., 3] = (255 * np.clip(1.25 - np.linspace(0, 1.25, 256), 0, 1) ** 1.5)[None]
def P2W(x, y, lift=0.0, a=0.0):
    """page texture coords -> world; a = turn angle of that page about the spine (degrees)"""
    px = x * MW / PW; ca, sa = math.cos(D(a)), math.sin(D(a))
    return C0 + RP @ np.array([-MW / 2 + px * ca - lift * sa, y * MH / PH - MH / 2, -px * sa - lift * ca])
SH_ = STK_RECT[3] - STK_RECT[1]; SW_ = STK_RECT[2] - STK_RECT[0]; FWP = 1240.0; FCX = 545.0; FBOT = PH + 64.0; FHP = FWP * SH_ / SW_
def rest(a, pb):
    """the cut-out standing on the lower half of a page"""
    r = D(1.2 * (pb - 0.4)); out = []
    for dx, dy in ((-FWP / 2, -FHP), (FWP / 2, -FHP), (FWP / 2, 0), (-FWP / 2, 0)): out.append(P2W(FCX + dx * math.cos(r) - dy * math.sin(r), FBOT + dx * math.sin(r) + dy * math.cos(r), 120.0, a))
    return out
def render(i):
    t = i / FPS; pb = pulse(i); X = 70 * math.sin(2 * math.pi * t / 9.0 + 0.4) * ease_io(lin(i, 0, 30))
    s = Scene(TABLE, C=(X, 0, 0), yaw=-math.degrees(math.atan2(X, 2500.0)) * 0.9, zoom=1.0 + 0.006 * pb)
    for k in range(4, 0, -1):
        s.quad(opaque(BLANK), [C0 + RP @ np.array(v, np.float64) for v in ((-MW / 2 + 5 * k, -MH / 2 + 8 * k, 9.0 * k), (MW / 2 + 10 * k, -MH / 2 + 8 * k, 9.0 * k), (MW / 2 + 10 * k, MH / 2 + 10 * k, 9.0 * k), (-MW / 2 + 5 * k, MH / 2 + 10 * k, 9.0 * k))], bright=0.95 - 0.025 * k, shadow=0.36 if k == 4 else 0.06)
    p = sum(1 for c in CUTS if i >= c); cut = CUTS[p - 1] if p else None; turning = p > 0 and i < cut + TURN
    flat = lambda: [P2W(0, 0), P2W(PW, 0), P2W(PW, PH), P2W(0, PH)]
    s.quad(opaque(page(p, i, t - T_END)), flat(), shadow=0.05)
    j = jlive(i); live = norm_sticker(j) if i >= POP1 else sticker(j)
    if POP1 <= i < END0: s.quad(live, rest(0.0, pb), shadow=0.4, layer=1, soff=(30, 34))
    elif POPS <= i < POP1:                                              # he rises out of the picture, then walks down the page
        u = lin(i, POPS, POPS + 12); w = ease_io(lin(i, MOVE0, POP1)); x0, y0, x1, y1 = pop_rect(j, (1.0 + 0.42 * back(u)) * (1 + 0.012 * pb)); lift = 14 + 150 * ease_out(u)
        QA = [P2W(VX + (x - CX0) * KS, VY + y * KS, lift) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        s.quad(live, [qa * (1 - w) + qb * w for qa, qb in zip(QA, rest(0.0, pb))], shadow=0.4, layer=1, soff=(30, 34))
    if turning:
        u = ease_io(lin(i, cut, cut + TURN)); a = 180.0 * u; curl = 46.0 * math.sin(math.pi * u); n = 10; tex = page(p - 1, cut - 1); x = 0.0; z = 0.0; dx = MW / n; pts = [(0.0, 0.0)]
        for m in range(n):
            th = D(min(a + curl * ((m + 0.5) / n - 0.35), 179.0)); x += dx * math.cos(th); z -= dx * math.sin(th); pts.append((x, z))
        xr = max(x for x, _ in pts); sw = max(xr, 0) + 170 * math.sin(D(a))
        if sw > 4: s.quad(SHG, [C0 + RP @ np.array(v) for v in ((-MW / 2, -MH / 2, -3.0), (-MW / 2 + sw, -MH / 2, -3.0), (-MW / 2 + sw, MH / 2, -3.0), (-MW / 2, MH / 2, -3.0))], layer=2, op=0.42 * math.sin(D(a)) ** 0.7)
        for m in range(n):
            (xa, za), (xb, zb) = pts[m], pts[m + 1]; c0_, c1_ = int(round(PW * m / n)), int(round(PW * (m + 1) / n))
            Q = [C0 + RP @ np.array(v) for v in ((-MW / 2 + xa, -MH / 2, za), (-MW / 2 + xb, -MH / 2, zb), (-MW / 2 + xb, MH / 2, zb), (-MW / 2 + xa, MH / 2, za))]
            front = s.facing(Q); th = math.atan2(-(zb - za), xb - xa)
            s.quad(opaque((tex if front else BLANK)[:, c0_:c1_]), Q, bright=(1.0 - 0.16 * math.sin(th)) if front else 0.80 + 0.12 * abs(math.cos(th)), layer=3)
        if POP1 <= cut - 1 and a < 84: s.quad(live, rest(a, pb), layer=4, op=1 - lin(a, 62, 84))
    return s.render()
if __name__ == '__main__': run(render)
