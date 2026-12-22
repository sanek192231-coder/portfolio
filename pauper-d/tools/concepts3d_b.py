# round 2 of 3D concepts for video 3: music player card, pop-up card, flipping stadium cards
import sys, os, math, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concepts3d import *
from PIL import Image, ImageDraw
GREEN = (30, 215, 96)
def pil2tex(p): return cv2.cvtColor(np.array(p.convert('RGBA')), cv2.COLOR_RGBA2BGRA)
def rgb(im): return Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
cover = rgb(cv2.imread(f'{S}/edit/f0.png')[0:1080, 390:1530])
def rounded(img, rad):
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1), rad, fill=255); o = Image.new('RGBA', img.size, (0, 0, 0, 0)); o.paste(img, (0, 0), m); return o
# ---------- A. player card
CW, CH, VX, VY = 1000, 1500, 20, 250
def player(shot, prog, end=False):
    c = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, CW - 1, CH - 1), 64, fill=(252, 249, 242, 255))
    if not end:
        c.alpha_composite(rounded(cover.resize((170, 170), Image.LANCZOS), 22), (40, 44))
        d.text((240, 92), 'Red Gold Rise', font=INTER('Bold', 66), fill=INK, anchor='lm'); d.text((240, 172), 'Pauper D', font=INTER('Medium', 44), fill=(120, 112, 104), anchor='lm')
        c.alpha_composite(rounded(rgb(cv2.resize(SH[shot], (960, 540), interpolation=cv2.INTER_AREA)), 40), (VX, VY))
        y = 870; d.rounded_rectangle((44, y, 956, y + 12), 6, fill=(222, 214, 200)); x = 44 + int(912 * prog); d.rounded_rectangle((44, y, x, y + 12), 6, fill=RED); d.ellipse((x - 17, y - 11, x + 17, y + 23), fill=RED)
        d.text((44, y + 60), '0:%02d' % int(15 * prog), font=INTER('Medium', 34), fill=(120, 112, 104), anchor='lm'); d.text((956, y + 60), '0:15', font=INTER('Medium', 34), fill=(120, 112, 104), anchor='rm')
        cy = 1130; d.ellipse((500 - 92, cy - 92, 500 + 92, cy + 92), fill=INK); d.rounded_rectangle((470, cy - 38, 490, cy + 38), 6, fill=(252, 249, 242)); d.rounded_rectangle((510, cy - 38, 530, cy + 38), 6, fill=(252, 249, 242))
        for sx in (-1, 1):
            bx = 500 + sx * 250
            d.polygon([(bx - sx * 34, cy - 34), (bx - sx * 34, cy + 34), (bx + sx * 14, cy)], fill=INK); d.rounded_rectangle((bx + sx * 14 - 5, cy - 34, bx + sx * 14 + 5, cy + 34), 3, fill=INK)
        d.rounded_rectangle((180, 1330, 820, 1440), 55, outline=(210, 202, 188), width=4); d.text((500, 1385), 'Listen on Spotify', font=INTER('Bold', 46), fill=(170, 162, 150), anchor='mm')
    else:
        c.alpha_composite(rounded(cover.resize((920, 920), Image.LANCZOS), 44), (40, 40))
        d.text((500, 1030), 'PAUPER D', font=INTER('Bold', 40), fill=RED, anchor='mm'); d.text((500, 1118), 'Red Gold Rise', font=INTER('Bold', 84), fill=INK, anchor='mm')
        d.rounded_rectangle((150, 1210, 850, 1340), 65, fill=GREEN + (255,)); d.text((500, 1275), 'Listen on Spotify', font=INTER('Bold', 56), fill=(10, 10, 10), anchor='mm')
        d.line([(500, 1372), (500, 1450)], fill=INK, width=14); d.polygon([(460, 1430), (540, 1430), (500, 1486)], fill=INK)
    return pil2tex(c)
t = (yy / H)[..., None]; bgA = noise((np.array((214, 238, 252), np.float32) * (1 - t) + np.array((170, 214, 246), np.float32) * t).astype(np.uint8), 3, 11)
def sub(face, x0, y0, x1, y1, tw, th):
    TL, TR, BR, BL = [np.array(p) for p in face]; u = (TR - TL) / tw; v = (BL - TL) / th
    return [TL + u * x0 + v * y0, TL + u * x1 + v * y0, TL + u * x1 + v * y1, TL + u * x0 + v * y1]
s = Scene(bgA); s.plane(player('bill', 0.07), (120, 60, 2300), 1500, yaw=-30, pitch=12, roll=-7, shadow=0.35); A1 = s.render()
s = Scene(bgA); fc = s.plane(player('mic', 0.42), (0, 30, 2540), 1560, yaw=8, pitch=-3, roll=1.5, shadow=0.35)
s.popout(sub(fc, VX, VY, VX + 960, VY + 540, CW, CH), sc=1.75, lift=210, bez=0); A2 = s.render()
s = Scene(bgA); s.plane(player('mic', 1, end=True), (0, 30, 2540), 1560, yaw=-7, pitch=3, roll=-1, shadow=0.35); A3 = s.render()
# ---------- B. pop-up card (fills the whole vertical frame: back wall with the clip, floor with the title)
def panel(shot=None, floor=False, end=False):
    if not floor:
        c = Image.new('RGBA', (1800, 1560), (250, 246, 236, 255)); d = ImageDraw.Draw(c)
        d.text((900, 150), 'PAUPER D', font=INTER('Bold', 64), fill=INK, anchor='mm'); d.text((900, 330), 'RED GOLD RISE', font=F('Anton-Regular.ttf', 250), fill=RED, anchor='mm')
        c.paste(rgb(cv2.resize(SH[shot], (1720, 968), interpolation=cv2.INTER_AREA)), (40, 540)); return pil2tex(c)
    c = Image.new('RGBA', (1800, 1500), (244, 238, 224, 255)); d = ImageDraw.Draw(c)
    if end:
        c.paste(cover.resize((700, 700), Image.LANCZOS), (550, 110)); d.text((900, 900), 'Red Gold Rise', font=F('Anton-Regular.ttf', 150), fill=INK, anchor='mm')
        d.rounded_rectangle((400, 1010, 1400, 1190), 90, fill=GREEN + (255,)); d.text((900, 1100), 'Listen on Spotify', font=INTER('Bold', 84), fill=(10, 10, 10), anchor='mm')
        d.line([(900, 1230), (900, 1370)], fill=INK, width=22); d.polygon([(820, 1340), (980, 1340), (900, 1460)], fill=INK)
    else:
        for k in range(9): d.rectangle((0, 150 + k * 150, 1800, 150 + k * 150 + 8), fill=(232, 222, 200))
        d.text((900, 1050), 'FAITHFUL', font=F('Anton-Regular.ttf', 420), fill=(228, 206, 160), anchor='mm')
    return pil2tex(c)
g2 = 1 - 0.22 * np.clip(np.sqrt(((xx - 540) / 900.0) ** 2 + ((yy - 1000) / 1400.0) ** 2), 0, 1)[..., None]
bgB = noise((np.array((150, 190, 226), np.float32)[None, None] * g2).astype(np.uint8), 3, 12)
def popcard(theta, shot, pop=True, end=False):
    Wc = 2120.0; Hb = Wc * 1560 / 1800; Hf = Wc * 1500 / 1800; fold = np.array([0, 520.0, 3250.0])
    s = Scene(bgB, C=(0, -1250, 0), pitch=-24)
    s.plane(panel(floor=True, end=end), fold + np.array([0, 0, -Hf / 2]), Wc, pitch=-90, bright=0.94, shadow=0.3)
    th = D(theta); s.plane(panel(shot), fold + Rx(th) @ np.array([0, -Hb / 2, 0]), Wc, pitch=theta, bright=1.0 - 0.25 * math.sin(th), shadow=0.2)
    if pop:
        sw = 1900.0; shh = sw * STK.shape[0] / STK.shape[1]; lean = 4 + theta * 0.9
        s.plane(STK, fold + np.array([0, 0, -520.0]) + Rx(D(lean)) @ np.array([0, -shh / 2 + 14, 0]), sw, pitch=lean, shadow=0.4)
    return s.render()
B1 = popcard(52, 'bill', pop=True); B2 = popcard(0, 'mic'); B3 = popcard(0, 'mic2', end=True)
# ---------- C. stadium cards: the whole frame is a wall of cards (title on top, clip in the middle), they flip to the next shot in a wave
def band(kind):
    c = Image.new('RGB', (1920, 1080), RED if kind == 0 else (236, 196, 96)); d = ImageDraw.Draw(c)
    if kind == 0: d.text((960, 300), 'PAUPER D', font=INTER('Bold', 110), fill=(250, 240, 220), anchor='mm'); d.text((960, 690), 'RED GOLD RISE', font=F('Anton-Regular.ttf', 330), fill=GOLD, anchor='mm')
    else:
        d.text((960, 400), 'FAITHFUL', font=F('Anton-Regular.ttf', 470), fill=RED, anchor='mm')
        lg = Image.open(f'{S}/pauper-logo.png').convert('RGB').resize((330, 330), Image.LANCZOS); m = Image.new('L', (330, 330), 0); ImageDraw.Draw(m).ellipse((2, 2, 327, 327), fill=255); c.paste(lg, (795, 700), m)
    return cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR)
TOPB, BOTB = band(0), band(1)
bgC = noise(np.full((H, W, 3), (24, 16, 44), np.uint8), 2, 13)
def wall(a, b, wave, yaw, pop=False, cols=8, rows=15):
    Wt = 1840.0; Ht = Wt * 27 / 16; tw = Wt / cols; th = Ht / rows; c0 = np.array([0, 0.0, 2720.0]); RW = Ry(D(yaw)) @ Rx(D(-3))
    A = np.vstack([TOPB, SH[a], BOTB]); B = np.vstack([TOPB, SH[b], BOTB]); s = Scene(bgC)
    for i in range(cols):
        for j in range(rows):
            mid = 5 <= j < 10
            ph = np.clip((wave - (i + (rows - 1 - j) * 0.55)) / 3.2, 0, 1) if (wave is not None and mid) else 0.0; phi = 180 * (ph * ph * (3 - 2 * ph))
            im = A if phi < 90 else B; x0 = int(i * 1920 / cols); x1 = int((i + 1) * 1920 / cols); y0 = int(j * 3240 / rows); y1 = int((j + 1) * 3240 / rows)
            tx = np.dstack([im[y0:y1, x0:x1], np.full((y1 - y0, x1 - x0), 255, np.uint8)])
            s.plane(tx, c0 + RW @ np.array([(i + 0.5) * tw - Wt / 2, (j + 0.5) * th - Ht / 2, 0]), tw - 9, yaw=yaw, pitch=-3 + (phi if phi < 90 else phi - 180), bright=0.5 + 0.5 * abs(math.cos(D(phi))))
    if pop:
        s.render(); s.items = []
        face = [c0 + RW @ np.array(v, np.float64) for v in ((-Wt / 2, -Ht / 6, 0), (Wt / 2, -Ht / 6, 0), (Wt / 2, Ht / 6, 0), (-Wt / 2, Ht / 6, 0))]; s.popout(face, sc=1.9, lift=260, bez=0)
    return s.render()
C1 = wall('fans', 'gg', None, 12); C2 = wall('fans', 'gg', 7.0, -9); C3 = wall('mic', 'mic', None, 7, pop=True)
# ---------- sheet
rowsI = [(A1, A2, A3), (B1, B2, B3), (C1, C2, C3)]
names = ['4. Плеєр', '5. Pop-up листівка', '6. Картки на трибуні']
desc = ['Картка музичного плеєра в 3D: обкладинка, назва, артист, смужка часу біжить усі 15 секунд, у вікні грає кліп. Він виходить з вікна до глядача. В кінці кнопка стає зеленою «Listen on Spotify».',
        'Листівка розкривається, як дитяча книжка-розкладачка: на задній стінці грає кліп, а він піднімається зі згину паперовою фігурою і співає. В кінці на нижній половині обкладинка і кнопка.',
        'Кліп складений з карток, як у фанатів на трибуні. На кожен рядок пісні картки хвилею перевертаються на наступний кадр. На своєму кадрі він виходить зі стіни.']
why = ['Чому: артист і назва видно з першого кадру, зрозуміло без звуку, кнопка наприкінці вже знайома.',
       'Чому: вихід з кадру — той самий прийом, що у вуличних 3D-екранах, він найкраще зупиняє гортання.',
       'Чому: тема стадіону і Faithful, один ефект на все відео, без зайвих деталей.']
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
sheet.save(f'{S}/chk/concepts_3d_b.jpg', quality=92); print(sheet.size)
