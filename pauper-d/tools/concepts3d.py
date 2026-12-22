# three different 3D concepts for video 3, as 3-frame storyboards (real perspective, clip frames only)
import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/s/921603813878/scratchpad'
W, H, FOC = 1080, 1920, 1500.0
F = lambda n, s: ImageFont.truetype(f'{S}/fonts2/{n}', s)
INTER = lambda w, s: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-%s.otf" % w, s)
RED = (176, 26, 32); GOLD = (232, 180, 60); CREAM = (240, 231, 210); INK = (24, 18, 16)
cap = cv2.VideoCapture(S + '/clip/src.mp4')
def grab(f): cap.set(cv2.CAP_PROP_POS_FRAMES, f); return cap.read()[1]
SH = {k: grab(f) for k, f in dict(bill=2000, fans=345, gg=1112, car=2062, crowd=962, mic2=2330).items()}
SH['mic'] = cv2.imread(f'{S}/f_v3/0081.jpg'); matte = cv2.imread(f'{S}/mat/m2/2285.png', 0)
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
D = math.radians
def screen_tex(im, bez=34, col=(26, 23, 22), rad=40):
    h, w = im.shape[:2]; t = Image.new('RGBA', (w + 2 * bez, h + 2 * bez), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, w + 2 * bez - 1, h + 2 * bez - 1), rad + bez // 2, fill=col[::-1] + (255,))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), rad, fill=255)
    t.paste(Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)), (bez, bez), m); return cv2.cvtColor(np.array(t), cv2.COLOR_RGBA2BGRA)
# cut-out of Pauper D (frame coords)
RX0, RX1, RY0, PAD = 346, 1574, 238, 16
mm = matte[RY0:, RX0:RX1]; hh, ww = mm.shape
mp = np.zeros((hh + 2 * PAD, ww + 2 * PAD), np.uint8); mp[PAD:PAD + hh, PAD:PAD + ww] = mm; mp[PAD + hh:, PAD:PAD + ww] = mm[-1:]
col = np.zeros((hh + 2 * PAD, ww + 2 * PAD, 3), np.uint8); col[PAD:PAD + hh, PAD:PAD + ww] = SH['mic'][RY0:, RX0:RX1]
edge = cv2.GaussianBlur(cv2.dilate((mp > 110).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))), (0, 0), 1.3); edge[-PAD + 6:] = 0
mf = (mp.astype(np.float32) / 255)[..., None]; mf[PAD + hh:] = 0
STK = np.dstack([(col * mf + np.array((238, 247, 250), np.float32) * (1 - mf)).astype(np.uint8), edge])
rows = np.where((matte > 128).sum(1) > 8)[0]; TOP = rows[0]; HX = np.where(matte[TOP:TOP + 150] > 128)[1].mean()

class Scene:
    def __init__(s, bg, C=(0, 0, 0), yaw=0, pitch=0): s.im = bg.copy(); s.C = np.array(C, np.float64); s.R = (Ry(D(yaw)) @ Rx(D(pitch))).T; s.items = []
    def proj(s, P):
        q = (np.asarray(P, np.float64) - s.C) @ s.R.T; return np.stack([W / 2 + FOC * q[:, 0] / q[:, 2], H / 2 + FOC * q[:, 1] / q[:, 2]], 1), q[:, 2]
    def quad(s, tex, corners, bright=1.0, shadow=0.0): s.items.append((tex, np.array(corners, np.float64), bright, shadow))
    def plane(s, tex, c, w, yaw=0, pitch=0, roll=0, bright=1.0, shadow=0.0):
        h = w * tex.shape[0] / tex.shape[1]; R = Ry(D(yaw)) @ Rx(D(pitch)) @ Rz(D(roll))
        P = [np.array(c) + R @ np.array(v, np.float64) for v in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]
        s.quad(tex, P, bright, shadow); return P
    def popout(s, face, sc=2.1, lift=240, bez=34):                       # face = corners of a screen_tex plane showing the mic frame
        TL, TR, BR, BL = [np.array(p) for p in face]; fw, fh = 1920 + 2 * bez, 1080 + 2 * bez
        u = (TR - TL) / fw; v = (BL - TL) / fh; n = np.cross(u, v); n = n / np.linalg.norm(n) * -1
        if (n @ (s.C - TL)) < 0: n = -n
        px, py = HX, TOP + 0.10 * (1080 - TOP)
        def wp(fx, fy): x = px + (fx - px) * sc; y = py + (fy - py) * sc; return TL + u * (x + bez) + v * (y + bez) + n * lift
        s.quad(STK, [wp(RX0 - PAD, RY0 - PAD), wp(RX1 + PAD, RY0 - PAD), wp(RX1 + PAD, 1080 + PAD), wp(RX0 - PAD, 1080 + PAD)], 1.0, 0.45)
    def render(s):
        its = []
        for tex, P, b, sh in s.items:
            p, z = s.proj(P)
            if z.min() < 120: continue
            its.append((z.mean(), tex, p, b, sh))
        for _, tex, p, b, sh in sorted(its, key=lambda t: -t[0]):
            h, w = tex.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(p))
            wp = cv2.warpPerspective(tex, M, (W, H), flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            a = wp[..., 3:4].astype(np.float32) / 255
            if sh > 0:
                k = max(p[:, 0].max() - p[:, 0].min(), 200) / 1000.0; M2 = np.float32([[1, 0, 46 * k], [0, 1, 74 * k]])
                sa = cv2.GaussianBlur(cv2.warpAffine(wp[..., 3], M2, (W, H)), (0, 0), 26 * k + 4).astype(np.float32) / 255 * sh
                s.im = (s.im * (1 - sa[..., None])).astype(np.uint8)
            s.im = (np.clip(wp[..., :3].astype(np.float32) * b, 0, 255) * a + s.im * (1 - a)).astype(np.uint8)
        return s.im
def noise(a, amt=4, seed=1):
    r = np.random.RandomState(seed); big = cv2.resize(r.rand(H // 40, W // 40).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    return np.clip(a.astype(np.float32) * (0.96 + 0.06 * big) + r.normal(0, amt, (H, W, 1)), 0, 255).astype(np.uint8)
def title(im, fill=INK, sub=RED, big=True):
    p = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(p)
    d.text((540, 112), 'PAUPER D', font=INTER('Bold', 36), fill=sub, anchor='mm'); d.text((540, 214), 'RED GOLD RISE', font=F('Anton-Regular.ttf', 112), fill=fill, anchor='mm')
    return cv2.cvtColor(np.array(p), cv2.COLOR_RGB2BGR)
yy, xx = np.mgrid[0:H, 0:W]
T = {k: screen_tex(v) for k, v in SH.items()}; TW = 1988.0           # texture width incl. bezel
# ---------- 1. phone
bg1 = title(noise(np.full((H, W, 3), CREAM[::-1], np.uint8)))
PHN = {k: screen_tex(v, bez=52, rad=64) for k, v in SH.items()}
s = Scene(bg1); s.plane(PHN['bill'], (60, -260, 1500), 1650, yaw=-26, pitch=22, roll=-14, shadow=0.4); a1 = s.render()
s = Scene(bg1); f = s.plane(PHN['mic'], (0, -180, 2500), 1650, yaw=-7, pitch=4, shadow=0.4); s.popout(f, bez=52); a2 = s.render()
CARD = screen_tex(SH['fans'][:, 192:1728], bez=30, col=(250, 248, 240), rad=6)
s = Scene(bg1); s.plane(CARD, (0, 80, 2500), 1740, yaw=5, pitch=-2, roll=-1.5, shadow=0.4)
s.plane(PHN['fans'], (260, 1280, 2300), 1500, yaw=18, pitch=48, roll=24, shadow=0.3)
s.plane(STK, (-420, -640, 2380), 900, roll=-6, shadow=0.45); a3 = s.render()
# ---------- 2. jumbotron cube
r = np.sqrt(((xx - 540) / 800.0) ** 2 + ((yy - 900) / 1300.0) ** 2); g = np.clip(1.12 - 0.5 * r, 0.5, 1.12)[..., None]
bg2 = title(noise((np.array(RED[::-1], np.float32)[None, None] * g).clip(0, 255).astype(np.uint8), 3, 2), fill=GOLD, sub=(250, 240, 220))
def cube(ang, faces, pop=None, cy=-120, cz=3500, w=1600):
    s = Scene(bg2, C=(0, -520, 0), pitch=-6); lines = []
    for i, k in enumerate(faces):
        a = D(ang + 90 * i); n = Ry(a) @ np.array([0, 0, -1.0]); c = np.array([0, cy, cz]) + n * (w * TW / 1920 / 2)
        if n @ (s.C - c) <= 0: continue
        fc = s.plane(T[k], c, w * TW / 1920, yaw=math.degrees(a), bright=0.62 + 0.38 * max(0, -n[2]) ** 1.5)
        lines += [fc[0], fc[1]]
        if pop == i: s.popout(fc, sc=2.0, lift=230)
    im = s.im
    for p0 in lines:                                                      # cables
        a, _ = s.proj([p0, p0 + np.array([0, -3000, 0])]); cv2.line(im, tuple(int(v) for v in a[0]), tuple(int(v) for v in a[1]), (30, 24, 70), 5, cv2.LINE_AA)
    return s.render()
b1 = cube(14, ['bill', 'fans', 'gg', 'mic']); b2 = cube(-47, ['fans', 'gg', 'mic', 'bill']); b3 = cube(6, ['mic', 'bill', 'fans', 'gg'], pop=0)
# ---------- 3. flight through floating screens
t = (yy / H)[..., None]; sky = np.array((244, 214, 170), np.float32) * (1 - t) + np.array((236, 240, 244), np.float32) * t
cl = np.zeros((H, W), np.float32); rs = np.random.RandomState(4)
for _ in range(16): cv2.ellipse(cl, (int(rs.randint(0, W)), int(rs.randint(250, H))), (int(rs.randint(140, 320)), int(rs.randint(40, 90))), 0, 0, 360, 1.0, -1)
cl = cv2.GaussianBlur(cl, (0, 0), 38)[..., None] * 0.75; bg3 = title(noise((sky * (1 - cl) + 255 * cl).astype(np.uint8), 3, 3), fill=RED, sub=INK)
ORD = ['bill', 'fans', 'gg', 'car', 'mic']
POS = [np.array([760 * math.sin(k * 1.15), -1250 * k, 3000 * k], np.float64) for k in range(5)]
def fly(u, pop=False):
    k = int(u); fr = u - k; e = fr * fr * (3 - 2 * fr); foc = POS[k] * (1 - e) + POS[min(k + 1, 4)] * e
    s = Scene(bg3, C=foc + np.array([0, 60, -2560]), pitch=0)
    for i, name in enumerate(ORD):
        fc = s.plane(T[name], POS[i], 1700, yaw=10 * math.sin(i * 1.15 + 0.6), bright=1.0, shadow=0.22)
        if pop and i == 4: s.popout(fc, sc=2.0, lift=230)
    return s.render()
c1 = fly(0.0); c2 = fly(0.42); c3 = fly(4.0, pop=True)
# ---------- sheet
rowsI = [(a1, a2, a3), (b1, b2, b3), (c1, c2, c3)]
names = ['1. Телефон', '2. Табло-куб', '3. Політ крізь екрани']
desc = ['Телефон падає в кадр і грає кліп. Pauper D виходить з екрана до глядача і співає. Потім телефон падає, а кліп розгортається великим кадром.',
        'Куб у 3D, як табло над стадіоном. На кожній грані свій кадр кліпу. На кожен рядок пісні куб плавно повертається наступною гранею. На своєму кадрі він виходить з грані.',
        'Екрани з кадрами кліпу висять у небі один за одним. Камера летить від екрана до екрана під кожен рядок пісні. На останньому екрані він виходить до глядача.']
fw, fh, g, tx = 380, 676, 22, 520
sheet = Image.new('RGB', (tx + 3 * fw + 4 * g + 20, 3 * (fh + g) + g), (26, 24, 24)); d = ImageDraw.Draw(sheet)
def wrap(txt, font, width):
    out, line = [], ''
    for wd in txt.split():
        if d.textlength((line + ' ' + wd).strip(), font=font) > width: out.append(line); line = wd
        else: line = (line + ' ' + wd).strip()
    return out + [line]
for r_, fr in enumerate(rowsI):
    y = g + r_ * (fh + g)
    d.text((34, y + 40), names[r_], font=INTER('Bold', 44), fill=(245, 240, 230))
    for i, ln in enumerate(wrap(desc[r_], INTER('Regular', 26), tx - 70)): d.text((34, y + 122 + i * 38), ln, font=INTER('Regular', 26), fill=(196, 190, 178))
    for c_, im in enumerate(fr):
        sheet.paste(Image.fromarray(cv2.cvtColor(cv2.resize(im, (fw, fh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)), (tx + g + c_ * (fw + g), y))
sheet.save(f'{S}/chk/concepts_3d.jpg', quality=92); print(sheet.size)
