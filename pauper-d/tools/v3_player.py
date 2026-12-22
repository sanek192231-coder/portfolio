# video 3, variant "Player": a music-player card in 3D, the clip plays in its window, Pauper D steps out of it; the card flips to the end card
from v3lib import *
CW, CH, VX, VY, VW, VH = 1000, 1640, 20, 248, 960, 675
KS = VW / float(CX1 - CX0)                      # frame px -> card px
PAPER = (252, 249, 242); GREY = (120, 112, 104)
c = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, CW - 1, CH - 1), 64, fill=PAPER + (255,))
cov = COVER.resize((170, 170), Image.LANCZOS); m = Image.new('L', (170, 170), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 169, 169), 24, fill=255); c.paste(cov, (40, 40), m)
d.text((240, 92), 'Red Gold Rise', font=INTER('Bold', 64), fill=INK, anchor='lm'); d.text((240, 170), 'Pauper D', font=INTER('Medium', 42), fill=GREY, anchor='lm')
PY = 978; d.rounded_rectangle((44, PY, 956, PY + 12), 6, fill=(222, 214, 200)); d.text((956, PY + 62), '0:15', font=INTER('Medium', 36), fill=GREY, anchor='rm')
cy = 1250
for bx, sx in ((120, -1), (520, 1)):
    d.polygon([(bx - sx * 40, cy - 40), (bx - sx * 40, cy + 40), (bx + sx * 18, cy)], fill=INK); d.rounded_rectangle((bx + sx * 18 - 6, cy - 40, bx + sx * 18 + 6, cy + 40), 3, fill=INK)
d.rounded_rectangle((60, 1444, 500, 1548), 52, outline=(206, 198, 184), width=4); d.text((280, 1496), '+  Add to playlist', font=INTER('Bold', 38), fill=GREY, anchor='mm')
FRONT = pil2tex(c); VM = rmask(VW, VH, 40); TIMES = {}
def front(i, pb):
    t = FRONT.copy(); v = cv2.resize(clipc(i), (VW, VH), interpolation=cv2.INTER_AREA)
    t[VY:VY + VH, VX:VX + VW, :3] = (v * VM + t[VY:VY + VH, VX:VX + VW, :3] * (1 - VM)).astype(np.uint8)
    x = 44 + int(912 * min(i / float(N), 1.0)); cv2.rectangle(t, (44, PY), (x, PY + 12), (32, 26, 176, 255), -1, cv2.LINE_AA); cv2.circle(t, (x, PY + 6), 18, (32, 26, 176, 255), -1, cv2.LINE_AA)
    sec = int(i / FPS)
    if sec not in TIMES:
        q = Image.new('RGBA', (160, 60), PAPER + (255,)); ImageDraw.Draw(q).text((0, 30), '0:%02d' % sec, font=INTER('Medium', 36), fill=GREY, anchor='lm'); TIMES[sec] = pil2tex(q)
    t[PY + 32:PY + 92, 44:204] = TIMES[sec]
    r = int(round(104 + 7 * pb)); cv2.circle(t, (320, cy), r, (16, 18, 24, 255), -1, cv2.LINE_AA)                      # pause button breathes softly with the beat
    cv2.rectangle(t, (286, cy - 44), (308, cy + 44), PAPER[::-1] + (255,), -1, cv2.LINE_AA); cv2.rectangle(t, (332, cy - 44), (354, cy + 44), PAPER[::-1] + (255,), -1, cv2.LINE_AA)
    return t
c = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, CW - 1, CH - 1), 64, fill=PAPER + (255,))
cov = COVER.resize((920, 920), Image.LANCZOS); m = Image.new('L', (920, 920), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 919, 919), 44, fill=255); c.paste(cov, (40, 40), m)
d.text((500, 1040), 'PAUPER D', font=INTER('Bold', 42), fill=RED, anchor='mm'); d.text((500, 1134), 'Red Gold Rise', font=INTER('Bold', 92), fill=INK, anchor='mm')
BACK0 = c
def backtex(te):
    c = BACK0.copy(); d = ImageDraw.Draw(c); k = 1 + 0.03 * math.sin(te * 5.0) * lin(te, 0.6, 0.9)
    w2, h2 = int(380 * k), int(72 * k); d.rounded_rectangle((500 - w2, 1310 - h2, 500 + w2, 1310 + h2), h2, fill=GREEN + (255,)); d.text((500, 1310), 'Listen on Spotify', font=INTER('Bold', int(62 * k)), fill=(10, 10, 10), anchor='mm')
    o = int(18 * abs(math.sin(max(te - 0.7, 0) * 4.2))); d.line([(500, 1424 + o), (500, 1510 + o)], fill=INK, width=17); d.polygon([(450, 1490 + o), (550, 1490 + o), (500, 1562 + o)], fill=INK)
    return pil2tex(c)
def render(i):
    t = i / FPS; e = ease_out(lin(i, 0, 17)); pb = pulse(i)
    yaw = lerp(-40, 0, e) + 5.5 * math.sin(2 * math.pi * t / 7.5) * e; pitch = lerp(17, 0, e) + 2.6 * math.sin(2 * math.pi * t / 5.7 + 1) * e; roll = lerp(-10, 0, e)
    cz = lerp(1700, 2400, e); cx = lerp(200, 0, e); cyy = lerp(150, 0, e); wd = 1600 * (1 + 0.006 * pb)
    fl = 180 * ease_io(lin(i, END0, END0 + 18)); s = Scene(backdrop(i))
    if fl < 90:
        P = s.plane(front(i, pb), (cx, cyy, cz), wd, yaw=yaw + fl, pitch=pitch, roll=roll, shadow=0.38, bright=1 - 0.25 * math.sin(D(fl)))
        if i >= POP0:                                                       # he steps out of the video window, then settles at the bottom of the card
            j = min(i, POP1 - 1); u = (j - POP0) / 11.0; sc = (1 + 0.95 * back(u)) * (1 + 0.014 * pb); lift = 215 * ease_out(u)
            x0, y0, x1, y1 = pop_rect(j, sc); A = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]); A = np.stack([VX + (A[:, 0] - CX0) * KS, VY + A[:, 1] * KS], 1)
            rw = 1000.0; rh = rw * (STK_RECT[3] - STK_RECT[1]) / (STK_RECT[2] - STK_RECT[0]); bx, by = 762.0, CH + 12.0
            B = np.array([[bx - rw / 2, by - rh], [bx + rw / 2, by - rh], [bx + rw / 2, by], [bx - rw / 2, by]])
            w = ease_io(lin(i, POP1 - 15, POP1)); Q = A * (1 - w) + B * w; lf = lerp(lift, 30, w) + 120 * math.sin(math.pi * w); f = onplane(P, CW, CH)
            s.quad(sticker(j), [f(x, y, lf) for x, y in Q], shadow=0.42, layer=1)
    else:
        s.plane(backtex(t - T_END), (cx, cyy, cz), wd, yaw=yaw + fl - 180, pitch=pitch, roll=roll, shadow=0.38, bright=1 - 0.25 * math.sin(D(fl)))
    return s.render()
if __name__ == '__main__': run(render)
