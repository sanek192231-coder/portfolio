# round 3 of 3D concepts for video 3: magazine, film strip, arcade cabinet (3-frame storyboards, clip frames only)
from v3lib import *
cap = cv2.VideoCapture(S + '/clip/src.mp4')
def grab(f): cap.set(cv2.CAP_PROP_POS_FRAMES, f); return cap.read()[1][:, CX0:CX1]
ST = dict(bill=clipc(22), mic=clipc(80), fans=clipc(160), gg=clipc(300), plate=grab(1215), car=grab(990), fans0=grab(315), gg0=grab(1186), mic0=clipc(50))
JM = 80
def pim(name, w, h, rad=0):
    im = rgb(cv2.resize(ST[name], (w, h), interpolation=cv2.INTER_AREA)).convert('RGBA')
    if rad: m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), rad, fill=255); im.putalpha(m)
    return im
def cover(sz, rad=0):
    im = COVER.resize((sz, sz), Image.LANCZOS).convert('RGBA')
    if rad: m = Image.new('L', (sz, sz), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sz - 1, sz - 1), rad, fill=255); im.putalpha(m)
    return im
def spotify(d, cx, cy, w=380, h=72, fs=62): d.rounded_rectangle((cx - w, cy - h, cx + w, cy + h), h, fill=GREEN + (255,)); d.text((cx, cy), 'Listen on Spotify', font=INTER('Bold', fs), fill=(10, 10, 10), anchor='mm')
def arrow(d, cx, y0, y1, col=INK, w=18): d.line([(cx, y0), (cx, y1 - 40)], fill=col, width=w); d.polygon([(cx - 54, y1 - 62), (cx + 54, y1 - 62), (cx, y1)], fill=col)
def vgrad(c0, c1):
    t = (np.mgrid[0:H, 0:W][0] / float(H))[..., None]; return noise((np.array(c0[::-1], np.float32) * (1 - t) + np.array(c1[::-1], np.float32) * t).astype(np.uint8), 2, 7)
def popq(P, tw, th, vx, vy, ks, sc, lift):
    """corners of the live cut-out popping out of a clip window at (vx, vy) on a plane with corners P"""
    f = onplane(P, tw, th); x0, y0, x1, y1 = pop_rect(JM, sc)
    return [f(vx + (x - CX0) * ks, vy + y * ks, lift) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
# ================= 7. magazine
PW, PH = 1000, 1778; PAPER = (250, 246, 236)
def page(kind):
    c = Image.new('RGBA', (PW, PH), PAPER + (255,)); d = ImageDraw.Draw(c)
    if kind == 'cover':
        d.rectangle((0, 0, PW, 330), fill=RED); d.text((500, 172), 'FAITHFUL', font=ANTON(270), fill=PAPER, anchor='mm'); d.text((500, 304), 'GAME DAY ISSUE  ·  SAN FRANCISCO', font=INTER('Bold', 26), fill=GOLD, anchor='mm')
        c.alpha_composite(pim('bill', 940, 661), (30, 360)); d.text((40, 1140), 'PAUPER D', font=INTER('Bold', 54), fill=RED, anchor='lm')
        d.text((36, 1300), 'RED GOLD', font=ANTON(250), fill=INK, anchor='lm'); d.text((36, 1540), 'RISE', font=ANTON(250), fill=INK, anchor='lm')
        d.ellipse((620, 1380, 950, 1710), fill=GOLD); d.text((785, 1510), 'NEW', font=ANTON(84), fill=INK, anchor='mm'); d.text((785, 1596), 'SINGLE', font=ANTON(84), fill=INK, anchor='mm')
    elif kind == 'inner':
        c.alpha_composite(pim('mic', 940, 661), (30, 330)); d.text((40, 170), 'RED GOLD RISE', font=ANTON(170), fill=RED, anchor='lm'); d.rectangle((40, 270, 960, 278), fill=INK)
        for k in range(9): d.rounded_rectangle((40 + (k % 2) * 470, 1580 + (k // 2) * 34, 480 + (k % 2) * 470 - (60 if k % 3 == 0 else 0), 1596 + (k // 2) * 34), 8, fill=(214, 206, 192))
        d.text((960, 1740), '49', font=INTER('Bold', 30), fill=(150, 142, 130), anchor='rm')
    elif kind == 'blank':
        for k in range(30): d.rounded_rectangle((60, 200 + k * 46, 940 - (k * 97 % 260), 218 + k * 46), 8, fill=(232, 226, 212))
    else:
        d.rectangle((0, 0, PW, PH), fill=RED); c.alpha_composite(cover(900, 30), (50, 60)); d.text((500, 1044), 'PAUPER D', font=INTER('Bold', 44), fill=GOLD, anchor='mm'); d.text((500, 1150), 'RED GOLD RISE', font=ANTON(150), fill=PAPER, anchor='mm')
        spotify(d, 500, 1346); arrow(d, 500, 1460, 1640, PAPER)
    return pil2tex(c)
TABLE = vgrad((226, 200, 164), (196, 164, 126)); MW = 1640.0; MH = MW * PH / PW
def mag(kind, turn=None, pop=False, yaw=5, pitch=-13, roll=-2.5):
    s = Scene(TABLE); c0 = np.array([0, 0, 2500.0]); R = Ry(D(yaw)) @ Rx(D(pitch)) @ Rz(D(roll))
    for k in range(4, 0, -1): s.quad(page('blank'), [c0 + R @ np.array(v, np.float64) for v in ((-MW / 2 + 5 * k, -MH / 2 + 7 * k, 9.0 * k), (MW / 2 + 9 * k, -MH / 2 + 7 * k, 9.0 * k), (MW / 2 + 9 * k, MH / 2 + 9 * k, 9.0 * k), (-MW / 2 + 5 * k, MH / 2 + 9 * k, 9.0 * k))], bright=0.93 - 0.02 * k, shadow=0.35 if k == 4 else 0.08)
    P = [c0 + R @ np.array(v, np.float64) for v in ((-MW / 2, -MH / 2, 0), (MW / 2, -MH / 2, 0), (MW / 2, MH / 2, 0), (-MW / 2, MH / 2, 0))]; s.quad(page(kind), P, shadow=0.1)
    if pop: s.quad(sticker(JM), popq(P, PW, PH, 30, 330, 940.0 / (CX1 - CX0), 1.75, 230), shadow=0.45, layer=1)
    if turn is not None:
        a = D(turn); Q = [c0 + R @ (np.array([-MW / 2, y, 0]) + np.array([x * math.cos(a), 0, -x * math.sin(a)])) for x, y in ((0, -MH / 2), (MW, -MH / 2), (MW, MH / 2), (0, MH / 2))]
        s.quad(page('blank')[:, ::-1], Q, bright=0.86, shadow=0.45, layer=2)
    return s.render()
A1 = mag('cover'); A2 = mag('inner', turn=68, pop=True, yaw=-4); A3 = mag('end', yaw=-5, roll=2)
# ================= 8. film strip
CWd, CHt = 1000, 740
def cell(name=None, end=False, tall=1):
    c = Image.new('RGBA', (CWd, CHt * tall), RED + (255,)); d = ImageDraw.Draw(c)
    for y in range(26, CHt * tall, 74):
        for x in (14, CWd - 50): d.rounded_rectangle((x, y, x + 36, y + 44), 9, fill=(250, 240, 220, 255))
    if end:
        d.rounded_rectangle((70, 30, CWd - 70, CHt * tall - 30), 26, fill=PAPER + (255,)); c.alpha_composite(cover(760, 22), (120, 60)); d.text((500, 888), 'PAUPER D', font=INTER('Bold', 38), fill=RED, anchor='mm'); d.text((500, 976), 'RED GOLD RISE', font=ANTON(120), fill=INK, anchor='mm')
        spotify(d, 500, 1130, 350, 68, 58); arrow(d, 500, 1226, 1390)
    else:
        c.alpha_composite(pim(name, 860, 605, 14), (70, 68)); d.text((500, 36), 'PAUPER D  ·  RED GOLD RISE', font=INTER('Bold', 24), fill=GOLD, anchor='mm'); d.text((500, CHt - 34), 'FAITHFUL  49', font=INTER('Bold', 24), fill=GOLD, anchor='mm')
    return pil2tex(c)
SKY = vgrad((168, 208, 240), (232, 240, 244)); CU = 1.66
def strip(names, off=0.0, pop=False, end=False):
    s = Scene(SKY); z0 = 2400.0; hw = CWd * CU / 2; ch = CHt * CU; ang = 30.0; P0 = None
    def pos(e):                                   # a point on the drum-like curve, e = distance from the centre in cells
        sg = 1 if e >= 0 else -1; e = abs(e)
        if e <= 0.5: return sg * e * ch, 0.0
        a = D(ang); return sg * (0.5 * ch + (e - 0.5) * ch * math.cos(a)), (e - 0.5) * ch * math.sin(a)
    def seg(k): return [pos(k - 0.5 + off), pos(k + 0.5 + off)]
    for k, nm in zip((-1, 0, 1), names):
        (y0, za), (y1, zb) = seg(k); tall = 2 if (end and k == 0) else 1
        if end and k == 1: continue
        if end and k == 0: (y1, zb) = seg(1)[1]
        tex = cell(nm, end=(end and k == 0), tall=tall); P = [np.array([-hw, y0, z0 + za]), np.array([hw, y0, z0 + za]), np.array([hw, y1, z0 + zb]), np.array([-hw, y1, z0 + zb])]
        s.quad(tex, P, bright=1.0 if k == 0 else 0.84, shadow=0.3)
        if k == 0: P0 = P
    if pop: s.quad(sticker(JM), popq(P0, CWd, CHt, 70, 68, 860.0 / (CX1 - CX0), 1.9, 240), shadow=0.45, layer=1)
    return s.render()
B1 = strip(('plate', 'bill', 'mic0')); B2 = strip(('car', 'mic', 'fans0'), pop=True); B3 = strip(('gg0', None, None), end=True)
# ================= 9. arcade cabinet
CABW = 1000.0
def marquee():
    c = Image.new('RGBA', (1000, 250), INK + (255,)); d = ImageDraw.Draw(c); d.rounded_rectangle((14, 14, 986, 236), 18, fill=RED); d.rounded_rectangle((26, 26, 974, 224), 12, outline=GOLD, width=5)
    d.text((500, 62), 'PAUPER D', font=INTER('Bold', 36), fill=PAPER, anchor='mm'); d.text((500, 150), 'RED GOLD RISE', font=ANTON(132), fill=GOLD, anchor='mm'); return pil2tex(c)
def screenp(name=None, end=False):
    c = Image.new('RGBA', (1000, 760), INK + (255,)); d = ImageDraw.Draw(c); d.rounded_rectangle((30, 28, 970, 732), 30, fill=(46, 42, 44))
    if end: d.rounded_rectangle((50, 46, 950, 714), 22, fill=RED); c.alpha_composite(cover(640, 16), (180, 60))
    else: c.alpha_composite(pim(name, 900, 633, 22), (50, 64))
    return pil2tex(c)
def panel(lit=False):
    c = Image.new('RGBA', (1000, 360), (238, 228, 206, 255)); d = ImageDraw.Draw(c); d.rectangle((0, 0, 1000, 12), fill=INK); d.rectangle((0, 348, 1000, 360), fill=INK)
    d.ellipse((180, 110, 320, 250), fill=(60, 56, 58)); d.ellipse((205, 135, 295, 225), fill=(30, 28, 30))
    for k, col in enumerate((RED, GOLD, (0, 150, 80))):
        x = 560 + k * 150; d.ellipse((x - 62, 118, x + 62, 242), fill=(60, 56, 58)); d.ellipse((x - 50, 124, x + 50, 224), fill=tuple(min(255, int(v * (1.25 if lit and k == 1 else 1.0))) for v in col)); d.ellipse((x - 30, 136, x + 8, 162), fill=(255, 255, 255, 90))
    return pil2tex(c)
def ball():
    n = 150; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); r = np.hypot(xx - n / 2, yy - n / 2) / (n / 2); hl = np.exp(-(((xx - n * 0.36) ** 2 + (yy - n * 0.32) ** 2) / (2 * (n * 0.13) ** 2)))
    col = np.array(RED[::-1], np.float32) * (1.1 - 0.45 * r[..., None] ** 2) + 150 * hl[..., None]; return np.dstack([np.clip(col, 0, 255).astype(np.uint8), (np.clip((1 - r) / 0.03, 0, 1) * 255).astype(np.uint8)])
def lower(end=False):
    c = Image.new('RGBA', (1000, 900), RED + (255,)); d = ImageDraw.Draw(c); d.rectangle((0, 0, 1000, 12), fill=INK)
    for k in range(7): d.polygon([(0, 120 + k * 130), (1000, -40 + k * 130), (1000, 10 + k * 130), (0, 170 + k * 130)], fill=(196, 40, 40))
    if end: d.rounded_rectangle((70, 70, 930, 420), 30, fill=PAPER + (255,)); spotify(d, 500, 190, 370, 76, 62); arrow(d, 500, 286, 404)
    else:
        d.text((500, 210), 'FAITHFUL', font=ANTON(250), fill=GOLD, anchor='mm')
        d.rounded_rectangle((330, 420, 670, 700), 18, fill=(40, 36, 38))
        for x in (420, 580): d.rounded_rectangle((x - 50, 470, x + 50, 650), 10, fill=(70, 66, 68)); d.rounded_rectangle((x - 8, 500, x + 8, 560), 4, fill=(250, 210, 90))
    return pil2tex(c)
def side():
    c = Image.new('RGBA', (700, 2300), (150, 20, 26, 255)); d = ImageDraw.Draw(c)
    for k in range(4): d.polygon([(0, 500 + k * 420), (700, 200 + k * 420), (700, 330 + k * 420), (0, 630 + k * 420)], fill=GOLD if k % 2 == 0 else PAPER)
    d.rectangle((0, 0, 16, 2300), fill=INK); return pil2tex(c)
def cabinet(name, yaw=0.0, z=1900.0, cy=0.0, pop=False, end=False, lit=False, dx=0.0):
    s = Scene(vgrad((176, 212, 240), (236, 226, 204))); R = Ry(D(yaw)); O = np.array([dx, cy, z])
    def part(tex, y0, h, t0, t1, zoff0=0.0, zoff1=0.0, **kw):     # a front panel from height y0 to y0+h; zoff = how far it leans back at its top / bottom
        P = [O + R @ np.array(v) for v in ((-CABW / 2, y0, zoff0), (CABW / 2, y0, zoff0), (CABW / 2, y0 + h, zoff1), (-CABW / 2, y0 + h, zoff1))]; s.quad(tex, P, **kw); return P
    top = -1090.0
    sx = CABW / 2 if yaw > 0 else -CABW / 2; Ps = [O + R @ np.array(v) for v in ((sx, top - 40, 60.0), (sx, top - 40, 760.0), (sx, top + 2260, 760.0), (sx, top + 2260, 60.0))]
    if abs(yaw) > 1: s.quad(side(), Ps if yaw > 0 else [Ps[1], Ps[0], Ps[3], Ps[2]], bright=0.8, shadow=0.3)
    part(marquee(), top, 250, 0, 0, -70.0, 0.0, shadow=0.25)
    Pscr = part(screenp(name, end), top + 250, 760, 0, 0, 0.0, 170.0, bright=1.0)
    Ppan = part(panel(lit), top + 1010, 150, 0, 0, 170.0, -110.0, shadow=0.2)
    f = onplane(Ppan, 1000, 360); bw = 78.0; b0 = f(250, 180, 120.0); s.quad(ball(), [b0 + np.array(v) for v in ((-bw, -bw, 0), (bw, -bw, 0), (bw, bw, 0), (-bw, bw, 0))], shadow=0.4, layer=1)
    part(lower(end), top + 1160, 1100, 0, 0, -110.0, -110.0, bright=0.97, shadow=0.2)
    if pop: s.quad(sticker(JM), popq(Pscr, 1000, 760, 50, 64, 900.0 / (CX1 - CX0), 1.8, 230), shadow=0.45, layer=2)
    return s.render()
C1 = cabinet('bill', yaw=24, z=2100, dx=-90); C2 = cabinet('mic', yaw=-6, z=1620, cy=160, pop=True, lit=True); C3 = cabinet(None, yaw=8, z=1700, cy=70, end=True)
# ================= sheet
rowsI = [(A1, A2, A3), (B1, B2, B3), (C1, C2, C3)]
names = ['7. Журнал', '8. Плівка', '9. Ігровий автомат']
desc = ['Глянцевий журнал на столі: на обкладинці грає кліп. На кожен рядок пісні сторінка перегортається на наступний кадр, він піднімається зі сторінки і співає. Остання сторінка — обкладинка треку і кнопка.',
        'Вигнута кіноплівка на весь кадр: по центру грає кліп, зверху і знизу сусідні кадри з кліпу. На кожен рядок плівка прокручується на наступний кадр, він виходить з центрального. В кінці на плівці обкладинка і кнопка.',
        'Аркадний автомат: назва на вивісці, кліп на екрані, джойстик і кнопки блимають під біт. Камера під’їжджає до екрана, він виходить з нього. В кінці на екрані обкладинка, а внизу «Listen on Spotify».']
why = ['Чим відрізняється: перехід між кадрами — перегортання сторінок.', 'Чим відрізняється: весь кадр зайнятий кліпом, перехід — прокрутка, як у стрічці Reels.', 'Чим відрізняється: один об’ємний предмет, камера рухається навколо нього.']
fw, fh, g_, tx = 380, 676, 22, 520
sheet = Image.new('RGB', (tx + 3 * fw + 4 * g_ + 20, 3 * (fh + g_) + g_), (26, 24, 24)); d = ImageDraw.Draw(sheet)
def wrap(txt, font, width):
    out, line = [], ''
    for wd in txt.split():
        if d.textlength((line + ' ' + wd).strip(), font=font) > width: out.append(line); line = wd
        else: line = (line + ' ' + wd).strip()
    return out + [line]
for r_, fr in enumerate(rowsI):
    y = g_ + r_ * (fh + g_); d.text((34, y + 40), names[r_], font=INTER('Bold', 44), fill=(245, 240, 230)); yy_ = y + 122
    for ln in wrap(desc[r_], INTER('Regular', 26), tx - 70): d.text((34, yy_), ln, font=INTER('Regular', 26), fill=(196, 190, 178)); yy_ += 38
    yy_ += 22
    for ln in wrap(why[r_], INTER('Medium', 24), tx - 70): d.text((34, yy_), ln, font=INTER('Medium', 24), fill=(232, 180, 60)); yy_ += 35
    for c_, im in enumerate(fr): sheet.paste(Image.fromarray(cv2.cvtColor(cv2.resize(im, (fw, fh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)), (tx + g_ + c_ * (fw + g_), y))
sheet.save(f'{S}/chk/concepts_3d_c.jpg', quality=92); print(sheet.size)
