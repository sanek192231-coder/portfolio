# styleframes for video 3, round 7: same phone pop-out, calmer worlds, reggae only as a hint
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


ANT = lambda z: F('Anton-Regular.ttf', z)
# 5 — football field: the phone stands on the pitch, yard lines run into the distance (green = the only reggae hint besides the logo)
HZ = 760
a = np.zeros((H, W, 3), np.float32)
for y in range(H):
    if y < HZ: t = y / HZ; a[y] = np.array((206, 226, 240)) * (1 - t) + np.array((244, 238, 222)) * t
bg = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(bg)
ys = [HZ + int(1160 * (k / 9.0) ** 1.9) for k in range(10)]
for k in range(9):
    d.rectangle((0, ys[k], W, ys[k + 1]), fill=(72, 150, 86) if k % 2 else (62, 138, 78))
    if k: d.rectangle((0, ys[k] - max(2, k), W, ys[k] + max(2, k)), fill=(236, 240, 228))
for sx in (-1, 1):
    d.polygon([(540 + sx * 250, HZ), (540 + sx * 262, HZ), (540 + sx * 1010, H), (540 + sx * 950, H)], fill=(236, 240, 228))
bg = noise(bg, 4, 5); d = ImageDraw.Draw(bg)
d.text((540, 250), 'RED GOLD RISE', font=ANT(150), fill=RED, anchor='mm'); d.text((540, 120), 'PAUPER D', font=INTER('Bold', 40), fill=INK, anchor='mm')
f5 = hero(bg, shadow=0.5); f5.paste(logo, (465, 1680), lm)
# 6 — studio: warm light, glossy floor with the phone's reflection. Nothing else on screen
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 540) / 900.0) ** 2 + ((yy - 760) / 1300.0) ** 2)
a = np.array((250, 243, 226), np.float32)[None, None] * (1 - np.clip(r, 0, 1)[..., None] * 0.20); FL = 1150
a[FL:] *= (0.93 - 0.10 * ((yy[FL:] - FL) / (H - FL)))[..., None]
bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
ref = p.transpose(Image.FLIP_TOP_BOTTOM); ra = np.array(ref).astype(np.float32); ra[..., 3] *= (np.linspace(0.34, 0, PH) ** 1.3)[:, None]
ref = Image.fromarray(ra.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)); bg.alpha_composite(ref, (540 - PW // 2, 2 * FL - 800 - PH // 2 - 46))
bg = noise(bg.convert('RGB'), 3, 6); d = ImageDraw.Draw(bg)
d.text((540, 250), 'RED GOLD RISE', font=ANT(150), fill=INK, anchor='mm'); d.text((540, 120), 'PAUPER D', font=INTER('Bold', 40), fill=RED, anchor='mm')
f6 = hero(bg, shadow=0.36); f6.paste(logo, (465, 1680), lm)
# 7 — big type: FAITHFUL tone-on-tone across the whole background, the phone in front of it
bg = noise(Image.new('RGB', (W, H), CREAM), 4, 7); d = ImageDraw.Draw(bg); TONE = (226, 207, 170)
for k, (t, y) in enumerate((('FAITH', 250), ('FUL', 800), ('FAITH', 1350), ('FUL', 1900))):
    d.text((540 + (40 if k % 2 else -20), y), t, font=ANT(600), fill=TONE if k != 1 else (214, 190, 150), anchor='mm')
d.text((60, 86), 'PAUPER D', font=INTER('Bold', 40), fill=RED, anchor='lm'); d.text((W - 60, 86), 'RED GOLD RISE', font=INTER('Bold', 40), fill=INK, anchor='rm')
d.rectangle((60, 124, W - 60, 128), fill=INK)
f7 = hero(bg); f7.paste(logo, (465, 1680), lm)
# 8 — jersey: off-white fabric, two red bands with gold piping
a = np.full((H, W, 3), (246, 243, 236), np.float32); a[(yy // 6 + xx // 6) % 2 == 0] *= 0.985
bg = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(bg)
for y0 in (1460, 1600):
    d.rectangle((0, y0, W, y0 + 96), fill=RED); d.rectangle((0, y0 - 14, W, y0 - 6), fill=GOLD); d.rectangle((0, y0 + 102, W, y0 + 110), fill=GOLD)
bg = noise(bg, 3, 8); d = ImageDraw.Draw(bg)
d.text((540, 250), 'RED GOLD RISE', font=ANT(150), fill=RED, anchor='mm', stroke_width=5, stroke_fill=GOLD); d.text((540, 120), 'PAUPER D', font=INTER('Bold', 40), fill=INK, anchor='mm')
f8 = hero(bg); f8.paste(logo, (465, 1760), lm)

names = ['5. Футбольне поле', '6. Студія: світло і відбиття', '7. Великий напис FAITHFUL', '8. Джерсі: біле, червоне, золото']
subs = ['телефон стоїть на газоні, лінії йдуть вдалину', 'на екрані тільки телефон і він', 'тон у тон, майже непомітно', 'смуги як на рукаві форми']
cw, ch, g = 520, 924, 30; sheet = Image.new('RGB', (4 * cw + 5 * g, ch + 190), (26, 24, 24)); d = ImageDraw.Draw(sheet)
for k, f in enumerate((f5, f6, f7, f8)):
    x = g + k * (cw + g); sheet.paste(f.convert('RGB').resize((cw, ch), Image.LANCZOS), (x, g))
    d.text((x, ch + g + 22), names[k], font=INTER('Bold', 27), fill=(245, 240, 230)); d.text((x, ch + g + 66), subs[k], font=INTER('Regular', 23), fill=(190, 184, 172))
sheet.save(f'{S}/chk/ideas_v8_video3_popout2.jpg', quality=92); print(sheet.size)
