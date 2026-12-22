# styleframes for video 3, round 6: same phone pop-out, calmer worlds, reggae only as a hint
import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = '/tmp/claude-0/s/921603813878/scratchpad'
W, H = 1080, 1920
F = lambda n, s: ImageFont.truetype(f'{S}/fonts2/{n}', s)
INTER = lambda w, s: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-%s.otf" % w, s)
RED = (176, 26, 32); GOLD = (232, 180, 60); GREEN = (0, 140, 70); CREAM = (240, 231, 210); INK = (24, 18, 16)
frame = cv2.imread(f'{S}/f_v3/0081.jpg'); matte = cv2.imread(f'{S}/mat/m2/2285.png', 0)
# phone
PW, PH = 1012, 592
p = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
d.rounded_rectangle((0, 0, PW - 1, PH - 1), 64, fill=(22, 23, 26, 255)); d.rounded_rectangle((3, 3, PW - 4, PH - 4), 61, outline=(86, 88, 92, 255), width=3)
scr = Image.fromarray(cv2.cvtColor(cv2.resize(frame, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
m = Image.new('L', (960, 540), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 959, 539), 34, fill=255); p.paste(scr, (26, 26), m)
# cut-out
RX0, RX1, RY0, PAD = 346, 1574, 238, 16
mm = matte[RY0:, RX0:RX1]; h, w = mm.shape
mp = np.zeros((h + 2 * PAD, w + 2 * PAD), np.uint8); mp[PAD:PAD + h, PAD:PAD + w] = mm; mp[PAD + h:, PAD:PAD + w] = mm[-1:]
col = np.zeros((h + 2 * PAD, w + 2 * PAD, 3), np.uint8); col[PAD:PAD + h, PAD:PAD + w] = frame[RY0:, RX0:RX1]
def cutout(border):
    a = mp.copy(); a[PAD + h:] = 0; mf = (a.astype(np.float32) / 255)[..., None]
    if border:
        edge = cv2.GaussianBlur(cv2.dilate((mp > 110).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))), (0, 0), 1.3); edge[-PAD + 6:] = 0
        rgb = (col * mf + np.array((250, 247, 238), np.float32) * (1 - mf)).astype(np.uint8); al = edge
    else:
        rgb = col; al = a.astype(np.float32); g = np.ones(al.shape[0], np.float32); g[PAD + h - 150:PAD + h] = np.linspace(1, 0, 150); al = (al * g[:, None]).astype(np.uint8)
    return Image.fromarray(np.dstack([cv2.cvtColor(rgb, cv2.COLOR_BGR2RGB), al]))
rows = np.where((matte > 128).sum(1) > 8)[0]; top = rows[0]; hx = np.where(matte[top:top + 150] > 128)[1].mean()
def hero(bg, border=True, shadow=0.42, py0=800):
    im = bg.convert('RGBA')
    def put(layer, x, y, sh, off, blur):
        a = layer.split()[3]; s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.paste(Image.new('RGBA', layer.size, (0, 0, 0, int(255 * sh))), (x + off[0], y + off[1]), a)
        im.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur))); im.alpha_composite(layer, (x, y))
    put(p, 540 - PW // 2, py0 - PH // 2, shadow, (26, 44), 26)
    s = 2.1; c = cutout(border); c = c.resize((int(c.width * 0.5 * s), int(c.height * 0.5 * s)), Image.LANCZOS)
    px = 60 + 0.5 * hx; py = py0 - 270 + 0.5 * (top + 0.10 * (1080 - top)); cx = px + (540 - px) * s; cy = py + (py0 - 270 + 0.25 * (RY0 + 1080) - py) * s
    put(c, int(cx - c.width / 2), int(cy - c.height / 2), shadow + 0.08, (60, 96), 34)
    return im
def noise(im, amt=5, seed=1):
    a = np.array(im.convert('RGB')).astype(np.float32); r = np.random.RandomState(seed)
    big = cv2.resize(r.rand(H // 40, W // 40).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    return Image.fromarray(np.clip(a * (0.96 + 0.06 * big) + r.normal(0, amt, (H, W, 1)), 0, 255).astype(np.uint8))
logo = Image.open(f'{S}/pauper-logo.png').convert('RGB').resize((150, 150), Image.LANCZOS); lm = Image.new('L', (150, 150), 0); ImageDraw.Draw(lm).ellipse((1, 1, 148, 148), fill=255)
def tri(d, x, y, w, hgt=8):
    for k, c in enumerate((RED, GOLD, GREEN)): d.rectangle((x + k * w // 3, y, x + (k + 1) * w // 3 - 1, y + hgt), fill=c)

# 1 — clean cream: phone, him, title. Reggae = one thin three-colour line
bg = noise(Image.new('RGB', (W, H), CREAM)); d = ImageDraw.Draw(bg)
d.text((540, 250), 'RED GOLD RISE', font=F('Anton-Regular.ttf', 150), fill=INK, anchor='mm'); d.text((540, 120), 'PAUPER D', font=INTER('Bold', 40), fill=RED, anchor='mm')
tri(d, 420, 352, 240)
f1 = hero(bg); f1.paste(logo, (465, 1650), lm)
# 2 — team red and gold: 49ers colours, gold lines, no rasta stripes at all (only the logo keeps them)
a = np.zeros((H, W, 3), np.float32); yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.35 * (((xx - 540) / 900.0) ** 2 + ((yy - 860) / 1500.0) ** 2)
a[:] = np.array(RED, np.float32); a *= np.clip(v, 0.55, 1)[..., None] * 1.08
bg = noise(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 4, 2); d = ImageDraw.Draw(bg)
d.rectangle((48, 48, W - 49, H - 49), outline=GOLD, width=5); d.rectangle((66, 66, W - 67, H - 67), outline=GOLD, width=2)
d.text((540, 262), 'RED GOLD RISE', font=F('Anton-Regular.ttf', 150), fill=GOLD, anchor='mm'); d.text((540, 136), 'PAUPER D', font=INTER('Bold', 40), fill=(250, 240, 220), anchor='mm')
f2 = hero(bg, shadow=0.5); f2.paste(logo, (465, 1640), lm)
# 3 — the clip's own sunburst (red / gold / cream rays), softened, behind the phone
ss = 2; big = Image.new('RGB', (W * ss, H * ss), CREAM); d = ImageDraw.Draw(big); cx, cy = 540 * ss, 800 * ss; n = 28
for k in range(n):
    a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 0.5) / n; R = 5000
    d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=(214, 74, 60) if k % 2 == 0 else (226, 186, 110))
bg = Image.blend(big.resize((W, H), Image.LANCZOS), Image.new('RGB', (W, H), CREAM), 0.42); bg = noise(bg, 4, 3); d = ImageDraw.Draw(bg)
def stroke(xy, t, font, fill, anchor='mm'): d.text(xy, t, font=font, fill=fill, anchor=anchor, stroke_width=10, stroke_fill=CREAM)
stroke((540, 250), 'RED GOLD RISE', F('Anton-Regular.ttf', 150), RED); stroke((540, 118), 'PAUPER D', INTER('Bold', 40), INK)
f3 = hero(bg); f3.paste(logo, (465, 1650), lm)
# 4 — full-bleed stadium: the clip itself, soft and bright, fills the screen; phone and him on top. No paper, no stripes
b = cv2.resize(frame[:, 656:1264], (W, H), interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(b, (0, 0), 22)
b = np.clip(b.astype(np.float32) * 0.78 + 255 * 0.22, 0, 255).astype(np.uint8); bg = Image.fromarray(cv2.cvtColor(b, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(bg)
d.text((540, 252), 'RED GOLD RISE', font=F('Anton-Regular.ttf', 150), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=RED)
d.text((540, 122), 'PAUPER D', font=INTER('Bold', 40), fill=(255, 255, 255), anchor='mm')
f4 = hero(bg, border=False, shadow=0.5); f4.paste(logo, (465, 1650), lm)

names = ['1. Чистий кремовий фон', '2. Червоне й золото: кольори команди', '3. Промені з кліпу, приглушені', '4. Стадіон на весь екран, без паперу']
subs = ['реггі — лише тонка лінія під назвою', 'реггі — лише в логотипі', 'реггі — лише в логотипі', 'без обводки, він розчиняється в сцені']
cw, ch, g = 520, 924, 30; sheet = Image.new('RGB', (4 * cw + 5 * g, ch + 190), (26, 24, 24)); d = ImageDraw.Draw(sheet)
for k, f in enumerate((f1, f2, f3, f4)):
    x = g + k * (cw + g); sheet.paste(f.convert('RGB').resize((cw, ch), Image.LANCZOS), (x, g))
    d.text((x, ch + g + 22), names[k], font=INTER('Bold', 27), fill=(245, 240, 230)); d.text((x, ch + g + 66), subs[k], font=INTER('Regular', 23), fill=(190, 184, 172))
sheet.save(f'{S}/chk/ideas_v8_video3_popout.jpg', quality=92); print(sheet.size)
