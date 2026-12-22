# video 3, variant "Jumbotron": the four-sided scoreboard that hangs over an arena. Every side is a screen; the clip plays on the front one and
# every new lyric line turns the cube to the next side. The cube is seen from below and from the side, like from the stands, so it reads as a solid box. Pauper D steps out of the screen and keeps singing under it; a banner unrolls for the end card.
from v3lib import *
FWt, FHt = 1500, 1360; RIB = 170; VX, VY, VW, VH = 40, RIB + 30, 1420, 999; KS = VW / float(CX1 - CX0); PAPER = (250, 246, 236)
ZFRONT = 2400.0; WF = 1664.0; A = WF / 2; ZC = ZFRONT + A; HF = WF * FHt / FWt; YC = -382.0
SHOTS = [(0, POP0), (POP0, POP1), (POP1, 225), (225, 332), (332, END0)]; CUTS = [POP0, POP1, 225, 332, END0]; ROT = 16; POPS = POP0 + ROT - 2; MOVE0 = POP1 - 15
cap = cv2.VideoCapture(S + '/clip/src.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES, int(os.environ.get('BGF', 990))); st = cap.read()[1][:, int(os.environ.get('BGX', 60)):int(os.environ.get('BGX', 60)) + 608]
st = cv2.GaussianBlur(cv2.resize(st, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 10).astype(np.float32); g_ = st.mean(2, keepdims=True)
BG = noise(np.clip((g_ + (st - g_) * 0.95) * 0.9 + 26, 0, 255).astype(np.uint8), 2, 37)
def face_base():
    c = Image.new('RGB', (FWt, FHt), (30, 27, 29)); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, FWt, RIB - 8), fill=RED); d.rectangle((14, 14, FWt - 14, RIB - 22), outline=GOLD, width=4)
    d.text((300, 82), 'PAUPER D', font=INTER('Bold', 46), fill=GOLD, anchor='mm'); d.text((900, 80), 'RED GOLD RISE', font=ANTON(118), fill=PAPER, anchor='mm')
    d.rectangle((0, VY + VH + 26, FWt, FHt), fill=(18, 16, 18)); d.text((750, VY + VH + 26 + (FHt - VY - VH - 26) // 2 - 2), 'FAITHFUL   ·   SAN FRANCISCO   ·   FAITHFUL', font=ANTON(66), fill=GOLD, anchor='mm')
    for x in (0, FWt - 12): d.rectangle((x, 0, x + 12, FHt), fill=(52, 48, 50))
    return cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR)
FB = face_base()
OFF0 = float(os.environ.get('OFF', -16)); CAMX = float(os.environ.get('CAMX', 650)); CAMY = float(os.environ.get('CAMY', 800)); ZOUT = float(os.environ.get('ZOUT', 0.045))
def under():
    c = Image.new('RGBA', (800, 800), (26, 23, 25, 255)); d = ImageDraw.Draw(c); d.rectangle((14, 14, 785, 785), outline=(70, 64, 66, 255), width=10); d.ellipse((250, 250, 550, 550), fill=(14, 12, 13, 255), outline=(70, 64, 66, 255), width=8)
    for k in range(28):
        a = 2 * math.pi * k / 28; x, y = 400 + 300 * math.cos(a), 400 + 300 * math.sin(a); d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=(255, 236, 190, 255))
    for x in (90, 710):
        for y in (90, 710): d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(255, 244, 214, 255))
    return pil2tex(c)
UNDER = under()
def roundel():
    c = Image.new('RGBA', (700, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.ellipse((0, 0, 699, 699), fill=(30, 27, 29, 255)); d.ellipse((14, 14, 685, 685), fill=RED + (255,)); d.ellipse((34, 34, 665, 665), fill=GOLD + (255,)); d.ellipse((46, 46, 653, 653), fill=PAPER + (255,))
    lg = logo(596); c.alpha_composite(lg, (52, 52)); return pil2tex(c)
ROUND = roundel()
cov = COVER.resize((VH, VH), Image.LANCZOS); cb = cv2.cvtColor(np.array(cov), cv2.COLOR_RGB2BGR)
eb = cv2.GaussianBlur(cv2.resize(cb, (VW, VW))[(VW - VH) // 2:(VW - VH) // 2 + VH], (0, 0), 30).astype(np.float32) * 0.55; x0_ = (VW - VH) // 2; eb[:, x0_:x0_ + VH] = cb
ENDF = FB.copy(); ENDF[VY:VY + VH, VX:VX + VW] = np.clip(eb, 0, 255).astype(np.uint8); ENDF = opaque(ENDF)
_FC = {}
def face(c, i):
    if c >= 5: return ENDF
    a, b = SHOTS[max(c, 0)]; fr = min(max(i, a + (8 if c > 0 else 0)), b - 1)     # a side that is still waiting shows its shot a moment in (some shots open on a white flash)
    if fr not in _FC:
        if len(_FC) > 3: _FC.clear()
        t = FB.copy(); t[VY:VY + VH, VX:VX + VW] = cv2.resize(clipc(fr), (VW, VH), interpolation=cv2.INTER_AREA); _FC[fr] = opaque(t)
    return _FC[fr]
BW, BH = 1000, 560
def banner(te):
    c = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, -40, BW - 1, BH - 1), 44, fill=PAPER + (255,)); d.rectangle((0, 0, BW, 14), fill=RED + (255,))
    d.text((500, 58), 'PAUPER D', font=INTER('Bold', 40), fill=RED, anchor='mm'); d.text((500, 148), 'RED GOLD RISE', font=ANTON(138), fill=INK, anchor='mm'); k = 1 + 0.03 * math.sin(te * 5.0) * lin(te, 0.6, 0.9)
    w2, h2 = int(380 * k), int(72 * k); d.rounded_rectangle((500 - w2, 302 - h2, 500 + w2, 302 + h2), h2, fill=GREEN + (255,)); d.text((500, 302), 'Listen on Spotify', font=INTER('Bold', int(62 * k)), fill=(10, 10, 10), anchor='mm')
    o = int(16 * abs(math.sin(max(te - 0.7, 0) * 4.2))); d.line([(500, 398 + o), (500, 470 + o)], fill=INK, width=18); d.polygon([(448, 452 + o), (552, 452 + o), (500, 526 + o)], fill=INK)
    return pil2tex(c)
def corners(phi):
    """a side of the cube turned by phi degrees away from the camera-facing position"""
    n = np.array([math.sin(D(phi)), 0, -math.cos(D(phi))]); r = np.array([math.cos(D(phi)), 0, math.sin(D(phi))]); c = np.array([0, YC, ZC]) + n * A; up = np.array([0, HF / 2, 0])
    return [c - r * A - up, c + r * A - up, c + r * A + up, c - r * A + up]
SH_ = STK_RECT[3] - STK_RECT[1]; SW_ = STK_RECT[2] - STK_RECT[0]; ZF = ZFRONT - 300.0; FWw = 1700.0; FHw = FWw * SH_ / SW_; FBOT = 1410.0
def rest(pb, drop=0.0, g=1.0):
    r = D(1.2 * (pb - 0.4)); out = []; k = g * (1 - ZF / ZFRONT)
    for dx, dy in ((-FWw / 2, -FHw), (FWw / 2, -FHw), (FWw / 2, 0), (-FWw / 2, 0)): out.append(np.array([CAMX * k + dx * math.cos(r) - dy * math.sin(r), CAMY * k + FBOT + drop + dx * math.sin(r) + dy * math.cos(r), ZF]))
    return out
def render(i):
    t = i / FPS; pb = pulse(i); X = 80 * math.sin(2 * math.pi * t / 9.0 + 0.4) * ease_io(lin(i, 0, 30)) * (1 - 0.7 * ease_io(lin(i, END0 - 20, END0 + 8)))
    p = sum(ease_io(lin(i, c, c + ROT)) for c in CUTS); turn = math.sin(math.pi * (p % 1.0))
    g = 1.0; OFF = OFF0                                            # the three-quarter view from below, kept to the very end
    s = Scene(BG, C=(X + CAMX * g, CAMY * g, 0), yaw=-math.degrees(math.atan2(X, ZFRONT)) * 0.9, zoom=(1.0 + 0.006 * pb) * (1 - 0.05 * turn) * (1 - ZOUT * g)); s.ox = s.f * CAMX * g / ZFRONT - 8 * g; s.oy = s.f * CAMY * g / ZFRONT
    for f in range(4):                                             # the cables the cube hangs on
        a = D(45 + 90 * f - 90 * p + OFF); pt = np.array([[A * 1.34 * math.sin(a), YC - HF / 2, ZC - A * 1.34 * math.cos(a)], [A * 1.34 * math.sin(a), YC - HF / 2 - 4000, ZC - A * 1.34 * math.cos(a)]]); q, _ = s.proj(pt)
        cv2.line(s.im, (int(q[0][0]), int(q[0][1])), (int(q[1][0]), int(q[1][1])), (40, 36, 38), 7, cv2.LINE_AA)
    yb = YC + HF / 2; s.quad(UNDER, [(A * 1.4142 * math.sin(D(45 + 90 * f - 90 * p + OFF)), yb, ZC - A * 1.4142 * math.cos(D(45 + 90 * f - 90 * p + OFF))) for f in range(4)], bright=0.92)
    lo = 1 - lin(i, END0 + 4, END0 + 12)                           # the artist's sign that hangs under the cube
    if lo > 0:
        dia = 940.0; HG = 170.0; rz = D(1.6 * (pb - 0.4)); zs = ZFRONT + 200; pv = np.array([0, yb, zs])
        for sx in (-1, 1):
            q, _ = s.proj(np.array([[sx * 260.0, yb - 20, zs], pv + Rz(rz) @ np.array([sx * 250.0, HG + dia * 0.07, 0])])); cv2.line(s.im, (int(q[0][0]), int(q[0][1])), (int(q[1][0]), int(q[1][1])), (40, 36, 38), 6, cv2.LINE_AA)
        s.quad(ROUND, [pv + Rz(rz) @ np.array(v) for v in ((-dia / 2, HG, 0), (dia / 2, HG, 0), (dia / 2, HG + dia, 0), (-dia / 2, HG + dia, 0))], shadow=0.3, op=lo, soff=(20, 26))
    for f in range(4):
        c = f + 4 * int(round((p - f) / 4.0)); phi = (c - p) * 90.0 + OFF; P = corners(phi)
        if abs(phi) >= 120 or not s.facing(P): continue
        s.quad(face(c, i), P, bright=1.0 - 0.42 * (1 - math.cos(D(phi))))
    if POPS <= i < END0 + 14:
        j = jlive(i)
        if i < POP1:
            u = lin(i, POPS, POPS + 12); w = ease_io(lin(i, MOVE0, POP1)); x0, y0, x1, y1 = pop_rect(j, (1.0 + 0.45 * back(u)) * (1 + 0.012 * pb)); fn = onplane(corners((round(p) - p) * 90.0 + OFF), FWt, FHt); lift = 14 + 200 * ease_out(u)
            QA = [fn(VX + (x - CX0) * KS, VY + y * KS, lift) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            s.quad(sticker(j), [qa * (1 - w) + qb * w for qa, qb in zip(QA, rest(pb, 0.0, g))], shadow=0.42, layer=1, soff=(30, 34))
        else: s.quad(norm_sticker(j), rest(pb, 1500.0 * ease_in(lin(i, END0, END0 + 13)), g), shadow=0.42, layer=1, soff=(30, 34))
    if i >= END0 + 8:                                              # the end-card banner unrolls under the cube
        te = t - T_END; u = ease_out(lin(i, END0 + 8, END0 + 24)); rows = max(int(BH * u), 2); kt = 1406.0 / BW; fn = onplane(corners((round(p) - p) * 90.0 + OFF), FWt, FHt)      # it hangs from the front side, in its plane
        s.quad(banner(te)[:rows], [fn(47, FHt + 30, 8), fn(1453, FHt + 30, 8), fn(1453, FHt + 30 + rows * kt, 8), fn(47, FHt + 30 + rows * kt, 8)], shadow=0.4, layer=2, soff=(24, 30))
    return s.render()
if __name__ == '__main__': run(render)
