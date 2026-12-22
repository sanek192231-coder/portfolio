# video 3, variant "Sound system": the whole frame is a wall of speaker boxes (reggae sound system, 49ers colours).
# The clip plays on the screen in the middle, the woofer breathes softly on the beat, Pauper D steps out of the screen
# and stays as a sticker on a box; a flight-case lid swings shut with the end card.
from v3lib import *
OV = 80; WW, WT = W + 2 * OV, H + 2 * OV; Z0 = 2400.0; U = Z0 / FOC                    # wall texture px -> world
T = lambda x, y: (x + OV, y + OV)                                                      # screen px -> wall texture px
SX, SY, SWd, SHt = 40, 420, 1000, 703                                                  # screen opening (screen px)
WCX, WCY, WR = 338, 1478, 292                                                          # woofer
HORN = (722, 1205, 1040, 1375); PORT = (148, 1812, 528, 1872)
CRM = (240, 231, 210); CHAR = (30, 27, 29); METAL = (196, 196, 190)
SS = 2
def box(d, x0, y0, x1, y1, col, trim=None):
    x0, y0 = T(x0, y0); x1, y1 = T(x1, y1); q = [v * SS for v in (x0, y0, x1, y1)]
    d.rectangle(q, fill=CHAR); g = 4 * SS; d.rectangle((q[0] + g, q[1] + g, q[2] - g, q[3] - g), fill=col)
    if trim: d.rectangle((q[0] + 26 * SS, q[1] + 26 * SS, q[2] - 26 * SS, q[3] - 26 * SS), outline=trim, width=3 * SS)
    for cx, cy, sx, sy in ((q[0], q[1], 1, 1), (q[2], q[1], -1, 1), (q[2], q[3], -1, -1), (q[0], q[3], 1, -1)):       # metal corners
        a, b = cx + sx * g, cy + sy * g; c, e = cx + sx * 58 * SS, cy + sy * 58 * SS
        d.polygon([(a, b), (c, b), (c, cy + sy * 26 * SS), (cx + sx * 26 * SS, e), (a, e)], fill=METAL); d.ellipse((cx + sx * 22 * SS - 7 * SS, cy + sy * 22 * SS - 7 * SS, cx + sx * 22 * SS + 7 * SS, cy + sy * 22 * SS + 7 * SS), fill=(120, 120, 116))
c = Image.new('RGB', (WW * SS, WT * SS), CHAR); d = ImageDraw.Draw(c)
box(d, -OV, -OV, W + OV, 390, RED, GOLD); box(d, -OV, 390, W + OV, 1150, CRM); box(d, -OV, 1150, 676, H + OV, GOLD, None); box(d, 676, 1150, W + OV, H + OV, CRM, RED)
p = lambda x, y: tuple(v * SS for v in T(x, y))
d.text(p(540, 176), 'PAUPER D', font=INTER('Bold', 46 * SS), fill=(250, 240, 220), anchor='mm'); d.text(p(540, 282), 'RED GOLD RISE', font=ANTON(168 * SS), fill=GOLD, anchor='mm')
d.rounded_rectangle(p(SX - 16, SY - 16) + p(SX + SWd + 16, SY + SHt + 16), 26 * SS, fill=CHAR)                       # screen bezel
x, y = p(WCX, WCY); r = (WR + 30) * SS; d.ellipse((x - r, y - r, x + r, y + r), fill=(44, 41, 44)); r2 = (WR + 15) * SS
for k in range(8): a = math.radians(22.5 + 45 * k); d.ellipse((x + r2 * math.cos(a) - 7 * SS, y + r2 * math.sin(a) - 7 * SS, x + r2 * math.cos(a) + 7 * SS, y + r2 * math.sin(a) + 7 * SS), fill=METAL)
d.rounded_rectangle(p(HORN[0] - 14, HORN[1] - 14) + p(HORN[2] + 14, HORN[3] + 14), 34 * SS, fill=(44, 41, 44))
d.rounded_rectangle(p(PORT[0] - 8, PORT[1] - 8) + p(PORT[2] + 8, PORT[3] + 8), 36 * SS, fill=(150, 110, 30))
hx0, hy0 = 722, 1590; d.rounded_rectangle(p(hx0, hy0) + p(hx0 + 320, hy0 + 130), 20 * SS, fill=(206, 196, 172)); d.rounded_rectangle(p(hx0 + 16, hy0 + 16) + p(hx0 + 304, hy0 + 114), 12 * SS, fill=(60, 54, 52))
d.rounded_rectangle(p(hx0 + 40, hy0 + 52) + p(hx0 + 280, hy0 + 78), 13 * SS, fill=METAL)                              # handle
wall = np.array(c.resize((WW, WT), Image.LANCZOS)).astype(np.float32)
rs = np.random.RandomState(5); wall = np.clip(wall * (0.985 + 0.03 * cv2.resize(rs.rand(WT // 6, WW // 6).astype(np.float32), (WW, WT))[..., None]) + rs.normal(0, 2.2, (WT, WW, 1)), 0, 255)
m = Image.new('L', (WW * SS, WT * SS), 255); dm = ImageDraw.Draw(m)
dm.rounded_rectangle(p(SX, SY) + p(SX + SWd, SY + SHt), 14 * SS, fill=0); r = WR * SS; dm.ellipse((x - r, y - r, x + r, y + r), fill=0)
dm.rounded_rectangle(p(*HORN[:2]) + p(*HORN[2:]), 22 * SS, fill=0); dm.rounded_rectangle(p(*PORT[:2]) + p(*PORT[2:]), 30 * SS, fill=0)
WM = np.array(m.resize((WW, WT), Image.LANCZOS))
WALL = np.dstack([cv2.cvtColor(wall.astype(np.uint8), cv2.COLOR_RGB2BGR), WM])
hole = 255 - WM; ao = cv2.GaussianBlur(cv2.warpAffine(WM, np.float32([[1, 0, 16], [0, 1, 22]]), (WW, WT), borderValue=255), (0, 0), 14).astype(np.float32) / 255 * (hole.astype(np.float32) / 255)
AO = np.dstack([np.zeros((WT, WW, 3), np.uint8), (np.clip(ao * 0.62, 0, 1) * 255).astype(np.uint8)])
# speaker parts
def radial(R, fn):
    n = int(2 * R + 4); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); cx = n / 2.0; rr = np.hypot(xx - cx, yy - cx) / R; th = np.arctan2(yy - cx, xx - cx)
    col, al = fn(rr, th); return np.dstack([np.clip(col, 0, 255).astype(np.uint8)[..., ::-1], (np.clip(al, 0, 1) * 255).astype(np.uint8)])
edge = lambda rr, r1, w=0.006: np.clip((r1 - rr) / w, 0, 1)
hl = lambda th: np.clip(np.cos(th - math.radians(232)), 0, 1)[..., None]                                        # light from the top left
SUR = radial(WR * 1.02, lambda rr, th: ((34 + 30 * np.exp(-((rr - 0.89) / 0.045) ** 2))[..., None] * np.ones(3) + 26 * hl(th) * np.exp(-((rr - 0.89) / 0.05) ** 2)[..., None], edge(rr, 1.0) * (1 - edge(rr, 0.78))))
CONE = radial(WR * 0.82, lambda rr, th: ((44 + 34 * rr)[..., None] * np.array([1.0, 0.98, 1.02]) + 30 * hl(th) * (rr[..., None] ** 1.5) - 14 * hl(th + math.pi) * rr[..., None], edge(rr, 1.0)))
CAP = radial(WR * 0.30, lambda rr, th: (np.array(GOLD, np.float32) * (0.80 + 0.18 * (1 - rr[..., None] ** 2)) + 46 * hl(th) * np.exp(-((rr - 0.45) / 0.3) ** 2)[..., None] - 60 * np.clip(rr[..., None] - 0.86, 0, 1) * 5, edge(rr, 1.0, 0.03)))
hw, hh = HORN[2] - HORN[0] + 40, HORN[3] - HORN[1] + 40; yy, xx = np.mgrid[0:hh, 0:hw].astype(np.float32); dd = np.maximum(np.abs(xx - hw / 2) / (hw / 2), np.abs(yy - hh / 2) / (hh / 2))
HORNT = opaque(np.clip(np.dstack([20 + 80 * dd ** 1.6] * 3) + 10 * np.sin(dd * 40)[..., None], 0, 255).astype(np.uint8))
DARK = np.zeros((40, 40, 4), np.uint8); DARK[..., :3] = (22, 18, 20); DARK[..., 3] = 255
# lid with the end card
LX0, LY0, LW, LH = -60, 396, 1200, 1600
c = Image.new('RGBA', (LW * SS, LH * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, LW * SS - 1, LH * SS - 1), 18 * SS, fill=CHAR + (255,)); d.rounded_rectangle((5 * SS, 5 * SS, (LW - 5) * SS, (LH - 5) * SS), 14 * SS, fill=CRM + (255,))
d.rounded_rectangle((36 * SS, 36 * SS, (LW - 36) * SS, (LH - 36) * SS), 10 * SS, outline=RED, width=5 * SS)
for cx, cy, sx, sy in ((0, 0, 1, 1), (LW * SS, 0, -1, 1), (LW * SS, LH * SS, -1, -1), (0, LH * SS, 1, -1)):
    d.polygon([(cx, cy), (cx + sx * 96 * SS, cy), (cx + sx * 96 * SS, cy + sy * 40 * SS), (cx + sx * 40 * SS, cy + sy * 96 * SS), (cx, cy + sy * 96 * SS)], fill=METAL); d.ellipse((cx + sx * 34 * SS - 9 * SS, cy + sy * 34 * SS - 9 * SS, cx + sx * 34 * SS + 9 * SS, cy + sy * 34 * SS + 9 * SS), fill=(120, 120, 116))
cov = COVER.resize((820 * SS, 820 * SS), Image.LANCZOS); mm = Image.new('L', cov.size, 0); ImageDraw.Draw(mm).rounded_rectangle((0, 0, cov.size[0] - 1, cov.size[1] - 1), 26 * SS, fill=255); c.paste(cov, (190 * SS, 74 * SS), mm)
for lx in (330, 870): d.rounded_rectangle(((lx - 60) * SS, 1418 * SS, (lx + 60) * SS, 1530 * SS), 12 * SS, fill=METAL); d.rounded_rectangle(((lx - 34) * SS, 1440 * SS, (lx + 34) * SS, 1508 * SS), 8 * SS, fill=(120, 120, 116))
LID0 = c.resize((LW, LH), Image.LANCZOS)
def lidtex(te):
    c = LID0.copy(); d = ImageDraw.Draw(c); k = 1 + 0.03 * math.sin(te * 5.0) * lin(te, 0.6, 0.9); cx = LW // 2
    w2, h2 = int(400 * k), int(76 * k); d.rounded_rectangle((cx - w2, 1010 - h2, cx + w2, 1010 + h2), h2, fill=GREEN + (255,)); d.text((cx, 1010), 'Listen on Spotify', font=INTER('Bold', int(66 * k)), fill=(10, 10, 10), anchor='mm')
    o = int(18 * abs(math.sin(max(te - 0.7, 0) * 4.2))); d.line([(cx, 1126 + o), (cx, 1220 + o)], fill=INK, width=20); d.polygon([(cx - 56, 1200 + o), (cx + 56, 1200 + o), (cx, 1282 + o)], fill=INK)
    return pil2tex(c)
BG = np.full((H, W, 3), (22, 18, 20), np.uint8)
KS = SWd / float(CX1 - CX0); MOVE0 = POP1 - 15
def wpos(x, y, depth=0.0): tx, ty = T(x, y); return np.array([(tx - WW / 2.0) * U, (ty - WT / 2.0) * U, Z0]) * ((Z0 + depth) / Z0)
def render(i):
    t = i / FPS; pb = pulse(i); e = ease_out(lin(i, 0, 26)); X = 150 * math.sin(2 * math.pi * t / 8.0 + 0.4) * e; Y = 70 * math.sin(2 * math.pi * t / 6.3 + 1.2) * e
    zoom = lerp(1.09, 1.0, e) * (1 + 0.004 * pb); lookY = lerp(-60, 0, e)
    s = Scene(BG, C=(X, Y + lookY, 0), yaw=-math.degrees(math.atan2(X, Z0)), pitch=math.degrees(math.atan2(Y, Z0)), zoom=zoom)
    def put(tex, x, y, wpx, depth, sc=1.0, **kw): s.plane(tex, wpos(x, y, depth), wpx * U * sc * (Z0 + depth) / Z0, **kw)
    put(DARK, 540, 960, WW, 190)
    put(opaque(cv2.resize(clipc(i), (SWd + 40, SHt + 28), interpolation=cv2.INTER_AREA)), SX + SWd / 2.0, SY + SHt / 2.0, SWd + 40, 34)
    put(HORNT, (HORN[0] + HORN[2]) / 2.0, (HORN[1] + HORN[3]) / 2.0, hw, 60)
    put(CONE, WCX, WCY, CONE.shape[1], 84, 1 + 0.022 * pb, bright=1 + 0.05 * pb); put(CAP, WCX, WCY, CAP.shape[1], 62, 1 + 0.07 * pb); put(SUR, WCX, WCY, SUR.shape[1], 22)
    put(AO, 540, 960, WW, 3); WP = s.plane(WALL, wpos(540, 960), WW * U)
    f = onplane(WP, WW, WT)
    if i >= POP0:
        j = min(i, POP1 - 1); u = lin(i, POP0, POP0 + 11); w = ease_io(lin(i, MOVE0, POP1)); sc = (1 + 0.92 * back(u)) * (1 + 0.014 * pb)
        x0, y0, x1, y1 = pop_rect(j, sc); A = np.array([T(SX + (x - CX0) * KS, SY + y * KS) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], np.float64)
        rw = 800.0; rh = rw * (STK_RECT[3] - STK_RECT[1]) / (STK_RECT[2] - STK_RECT[0]); bx, by = T(862, 1936); a = D(-4); ca, sa = math.cos(a), math.sin(a)
        B = np.array([[bx + x * ca - y * sa, by + x * sa + y * ca] for x, y in ((-rw / 2, -rh), (rw / 2, -rh), (rw / 2, 0), (-rw / 2, 0))])
        Q = A * (1 - w) + B * w; lift = lerp(210 * ease_out(u), 18, w) + 120 * math.sin(math.pi * w)
        s.quad(sticker(j), [f(x, y, lift) for x, y in Q], shadow=0.45, layer=1)
    if i >= END0:
        te = t - T_END; ang = D(96 * (1 - ease_out(lin(i, END0, END0 + 17)))); hinge = f(*T(LX0, LY0), 26.0); dx = np.array([math.cos(ang), 0, -math.sin(ang)]) * LW * U; dy = np.array([0, LH * U, 0])
        s.quad(lidtex(te), [hinge, hinge + dx, hinge + dx + dy, hinge + dy], shadow=0.5 * (1 - math.sin(ang)) + 0.05, layer=2, bright=1 - 0.3 * math.sin(ang))
    return s.render()
if __name__ == '__main__': run(render)
