# video 3, variant "Film strip": a curved strip of film fills the frame. The clip plays in the middle cell, clean stills from the clip sit above
# and below it; every new lyric line rolls the strip on to the next shot. Pauper D steps out of the middle cell and keeps singing in front of it.
from v3lib import *
CWd, CHt = 1000, 740; VX, VY, VW, VH = 54, 56, 892, 627; KS = VW / float(CX1 - CX0); PAPER = (250, 246, 236)
CU = 1.66; Z0 = 2400.0; HW = CWd * CU / 2; CH = CHt * CU; ANG = 30.0
SHOTS = [(0, POP0), (POP0, POP1), (POP1, 225), (225, 332), (332, END0)]; ROLL = 14; POPS = POP0 + ROLL; MOVE0 = POP1 - 15
STILLS = [1455, 510, 1860, 1530, 1890, 510, 1455]                 # caption-free moments of the clip (source frames) for the neighbouring cells
cap = cv2.VideoCapture(S + '/clip/src.mp4')
def grab(f): cap.set(cv2.CAP_PROP_POS_FRAMES, f); return cap.read()[1][:, CX0:CX1]
def base(h):
    c = Image.new('RGB', (CWd, h), RED); d = ImageDraw.Draw(c)
    for y in range(15, h, 74):
        for x in (12, CWd - 42): d.rounded_rectangle((x, y, x + 30, y + 44), 8, fill=(250, 240, 220))
    return c, d
c, d = base(CHt); d.text((500, 28), 'PAUPER D  ·  RED GOLD RISE', font=INTER('Bold', 24), fill=GOLD, anchor='mm'); d.text((500, CHt - 27), 'FAITHFUL  ·  49', font=INTER('Bold', 24), fill=GOLD, anchor='mm')
CELL = cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR)
def cell(im):
    t = CELL.copy(); t[VY:VY + VH, VX:VX + VW] = cv2.resize(im, (VW, VH), interpolation=cv2.INTER_AREA); return opaque(t)
CLEAN = [cell(grab(f)) for f in STILLS]
EH = 2 * CHt; c, d = base(EH); d.rounded_rectangle((60, 26, CWd - 60, EH - 26), 30, fill=PAPER)
cov = COVER.resize((790, 790), Image.LANCZOS); m = Image.new('L', (790, 790), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 789, 789), 26, fill=255); c.paste(cov, (105, 60), m)
d.text((500, 902), 'PAUPER D', font=INTER('Bold', 40), fill=RED, anchor='mm'); d.text((500, 994), 'RED GOLD RISE', font=ANTON(128), fill=INK, anchor='mm'); ENDB = c
def endtex(te):
    c = ENDB.copy(); d = ImageDraw.Draw(c); k = 1 + 0.03 * math.sin(te * 5.0) * lin(te, 0.6, 0.9)
    w2, h2 = int(360 * k), int(70 * k); d.rounded_rectangle((500 - w2, 1160 - h2, 500 + w2, 1160 + h2), h2, fill=GREEN); d.text((500, 1160), 'Listen on Spotify', font=INTER('Bold', int(60 * k)), fill=(10, 10, 10), anchor='mm')
    o = int(16 * abs(math.sin(max(te - 0.7, 0) * 4.2))); d.line([(500, 1262 + o), (500, 1340 + o)], fill=INK, width=18); d.polygon([(448, 1322 + o), (552, 1322 + o), (500, 1396 + o)], fill=INK)
    return opaque(cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR))
_FR = {}
def shot_cell(k, i):
    a, b = SHOTS[k]; fr = min(max(i, a), b - 1)
    if fr not in _FR:
        if len(_FR) > 3: _FR.clear()
        _FR[fr] = cell(clipc(fr))
    return _FR[fr]
t_ = (np.mgrid[0:H, 0:W][0] / float(H))[..., None]
SKY = noise((np.array((240, 208, 168), np.float32) * (1 - t_) + np.array((236, 232, 222), np.float32) * t_).astype(np.uint8), 2, 35)
def roll(i):
    """strip position (in cells) and the bend of the drum"""
    s = 1.0
    for k in range(1, 5): s += 2.0 * ease_io(lin(i, SHOTS[k][0], SHOTS[k][0] + ROLL))
    u = ease_io(lin(i, END0, END0 + ROLL + 4)); return s + 2.5 * u, ANG * (1 - u)
def pos(e, ang):
    sg = 1 if e >= 0 else -1; e = abs(e)
    if e <= 0.5: return sg * e * CH, 0.0
    a = D(ang); return sg * (0.5 * CH + (e - 0.5) * CH * math.cos(a)), (e - 0.5) * CH * math.sin(a)
def put(s, tex, e0, units, ang):
    """a cell (texture) lying on the strip from e0 to e0 + units, split where the strip bends"""
    e1 = e0 + units; br = [e0] + [b for b in (-0.5, 0.5) if e0 + 1e-4 < b < e1 - 1e-4 and ang > 0.05] + [e1]; h = tex.shape[0]
    for ea, eb in zip(br[:-1], br[1:]):
        if eb < -2.7 or ea > 2.7: continue
        r0, r1 = int(round((ea - e0) / units * h)), int(round((eb - e0) / units * h))
        if r1 - r0 < 2: continue
        (ya, za), (yb, zb) = pos(ea, ang), pos(eb, ang); mid = abs((ea + eb) / 2)
        s.quad(tex[r0:r1], [(-HW, ya, Z0 + za), (HW, ya, Z0 + za), (HW, yb, Z0 + zb), (-HW, yb, Z0 + zb)], bright=1.0 - (0.17 * ang / ANG if mid > 0.5 else 0.0))
SH_ = STK_RECT[3] - STK_RECT[1]; SW_ = STK_RECT[2] - STK_RECT[0]; ZF = Z0 - 300.0; FWw = 1300.0; FHw = FWw * SH_ / SW_; FBOT = 1390.0
def rest(pb, drop=0.0):
    r = D(1.2 * (pb - 0.4)); out = []
    for dx, dy in ((-FWw / 2, -FHw), (FWw / 2, -FHw), (FWw / 2, 0), (-FWw / 2, 0)): out.append(np.array([dx * math.cos(r) - dy * math.sin(r), FBOT + drop + dx * math.sin(r) + dy * math.cos(r), ZF]))
    return out
PC = [np.array(v) for v in ((-HW, -CH / 2, Z0), (HW, -CH / 2, Z0), (HW, CH / 2, Z0), (-HW, CH / 2, Z0))]
def render(i):
    t = i / FPS; pb = pulse(i); X = 90 * math.sin(2 * math.pi * t / 9.0 + 0.4) * ease_io(lin(i, 0, 30)) * (1 - 0.7 * ease_io(lin(i, END0 - 20, END0 + 8)))
    s = Scene(SKY, C=(X, 0, 0), yaw=-math.degrees(math.atan2(X, Z0)) * 0.9, zoom=1.0 + 0.006 * pb); sc, ang = roll(i)
    for n in range(int(math.floor(sc - 3.2)), int(math.ceil(sc + 3.2)) + 1):
        if n < 0 or n == 12 or (n == 11 and i >= END0): continue      # the end card stays out of sight until its moment
        if n > 10 or n % 2 == 0: tex = CLEAN[min(n // 2, 6) if n <= 10 else 6]
        else: tex = shot_cell(n // 2, i)
        put(s, tex, sc - n - 0.5, 1.0, ang)                             # the film runs downwards: the next shot comes in from above
    if i >= END0: put(s, endtex(t - T_END), sc - 12.5, 2.0, ang)
    if POPS <= i < END0 + 14:
        j = jlive(i)
        if i < POP1:
            u = lin(i, POPS, POPS + 12); w = ease_io(lin(i, MOVE0, POP1)); x0, y0, x1, y1 = pop_rect(j, (1.0 + 0.5 * back(u)) * (1 + 0.012 * pb)); f = onplane(PC, CWd, CHt); lift = 14 + 200 * ease_out(u)
            QA = [f(VX + (x - CX0) * KS, VY + y * KS, lift) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            s.quad(sticker(j), [qa * (1 - w) + qb * w for qa, qb in zip(QA, rest(pb))], shadow=0.42, layer=1, soff=(30, 34))
        else: s.quad(norm_sticker(j), rest(pb, 1500.0 * ease_in(lin(i, END0, END0 + 13))), shadow=0.42, layer=1, soff=(30, 34))
    return s.render()
if __name__ == '__main__': run(render)
