# storyboard example for the "TV" direction: clip frames composited into the generated plates (retro TV in a fan's room, hall with an audience) + the end card
import sys, cv2, numpy as np, math
sys.path.insert(0, '/tmp/claude-0/s/921603813878/scratchpad/tools')
from v3lib import *
T = S + '/tvx/'
def plate(n):
    im = cv2.resize(cv2.imread(T + n + '.png'), (1080, 1920), interpolation=cv2.INTER_LANCZOS4); f = im.astype(np.float32); g = f[..., 1] - np.maximum(f[..., 0], f[..., 2])
    m = np.clip((g - 40) / 60.0, 0, 1); nl, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8)); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); m[lab != k] = 0
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 1.2); x, y, w, h = st[k][:4]
    o = f.copy(); o[..., 1] = np.where(m > 0.02, np.minimum(f[..., 1], np.maximum(f[..., 0], f[..., 2]) + 4), f[..., 1]); return np.clip(o, 0, 255).astype(np.uint8), m, (x, y, w, h)
def static(w, h, seed):
    r = np.random.RandomState(seed); a = cv2.resize(r.rand(h // 3, w // 3).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST) * 150 + 60
    a += 40 * np.sin(np.arange(h)[:, None] / 9.0 + 3 * np.sin(np.arange(h)[:, None] / 47.0)); return np.clip(np.dstack([a * 1.04, a, a * 0.97]), 0, 255)
def crt(a):
    h, w = a.shape[:2]; a = a.astype(np.float32); a *= (0.93 + 0.07 * (np.arange(h) % 3 > 0))[:, None, None]
    yy, xx = np.mgrid[0:h, 0:w]; v = 1 - 0.30 * (((xx - w / 2) / (w / 2)) ** 2 * ((yy - h / 2) / (h / 2)) ** 2 + 0.25 * (((xx - w / 2) / (w / 2)) ** 4 + ((yy - h / 2) / (h / 2)) ** 4)); return np.clip(a * v[..., None] * 1.05 + 6, 0, 255)
def on_screen(pl, i, tube=True, st=0.0, seed=1):
    im, m, (x, y, w, h) = pl; fr = clipc(i) if tube else clip(i); inset = 0.955 if tube else 1.0; sw = int(w * inset); sh = int(sw * fr.shape[0] / fr.shape[1])
    if not tube: sw = w; sh = min(h, int(round(w * fr.shape[0] / fr.shape[1])))
    scr = np.zeros((h, w, 3), np.float32) + (10 if tube else 0); pic = cv2.resize(fr, (sw, sh), interpolation=cv2.INTER_AREA).astype(np.float32)
    if st > 0: pic = pic * (1 - st) + static(sw, sh, seed) * st
    x0 = (w - sw) // 2; y0 = (h - sh) // 2; scr[y0:y0 + sh, x0:x0 + sw] = pic
    if tube: scr = crt(scr)
    o = im.astype(np.float32); a = m[y:y + h, x:x + w, None]; o[y:y + h, x:x + w] = scr * a + o[y:y + h, x:x + w] * (1 - a)
    if tube:                                                    # the tube lights the room a little
        gl = cv2.GaussianBlur(m, (0, 0), 60)[..., None] * 0.10; o = o * (1 + gl)
    return np.clip(o, 0, 255).astype(np.uint8)
def crop(im, cx, cy, wd):
    hd = wd * 16 / 9.0; x0 = int(max(0, min(1080 - wd, cx - wd / 2))); y0 = int(max(0, min(1920 - hd, cy - hd / 2))); return cv2.resize(im[y0:int(y0 + hd), x0:int(x0 + wd)], (1080, 1920), interpolation=cv2.INTER_CUBIC)
def end_card(i):
    bg = cv2.GaussianBlur(cv2.resize(clipc(350), (3413, 1920))[:, 1166:2246], (0, 0), 38).astype(np.float32) * 0.42 + np.array((14, 12, 30), np.float32)
    c = rgb(np.clip(bg, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(c); cov = COVER.resize((760, 760), Image.LANCZOS); mk = Image.new('L', (760, 760), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 759, 759), 44, fill=255)
    sh = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((150, 330, 930, 1110), 60, fill=(0, 0, 0, 150)); c.paste(Image.new('RGB', (1080, 1920), (0, 0, 0)), (0, 0), sh.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(30)).split()[3]); c.paste(cov, (160, 300), mk)
    d = ImageDraw.Draw(c); d.text((540, 1146), 'PAUPER D', font=INTER('Bold', 44), fill=GOLD, anchor='mm'); d.text((540, 1242), 'RED GOLD RISE', font=ANTON(124), fill=(250, 246, 236), anchor='mm')
    r = np.random.RandomState(7); n = 64
    for k in range(n):                                          # audio spectrum
        e = 0.12 + 0.88 * math.exp(-((k - 14) / 7.0) ** 2) * (0.6 + 0.4 * r.rand()) + 0.25 * math.exp(-((k - 40) / 9.0) ** 2) * r.rand(); hh = 8 + 120 * e; x = 156 + k * 12
        d.rounded_rectangle((x, 1404 - hh, x + 7, 1404), 3, fill=(250, 246, 236) if k % 9 else GOLD)
    d.rounded_rectangle((180, 1452, 900, 1592), 70, fill=GREEN); d.text((540, 1522), 'Listen on Spotify', font=INTER('Bold', 62), fill=(10, 10, 10), anchor='mm')
    d.line([(540, 1630), (540, 1700)], fill=(250, 246, 236), width=16); d.polygon([(492, 1690), (588, 1690), (540, 1760)], fill=(250, 246, 236)); return cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR)
TV = plate('tv'); HALL = plate('hall'); x, y, w, h = TV[2]; cx, cy = x + w / 2, y + h / 2
F = [(on_screen(TV, 2, st=0.72, seed=3), '0–0,7 с', 'Кімната фаната. Рука вмикає телік,\nпо екрану йдуть перешкоди'),
     (crop(on_screen(TV, 22), cx + 20, cy - 60, 880), '0,7–1,5 с', 'З перешкод проявляється кліп:\nтрибуни, FAITHFUL. Камера наїжджає'),
     (crop(on_screen(TV, 84), cx + 6, cy - 10, 700), '1,5–7,5 с', 'Екран майже на весь кадр.\nPauper D, потім фанати біля стадіону'),
     (on_screen(HALL, 290, tube=False), '7,5–11,1 с', 'Перемикання каналу → той самий кліп\nуже на великому екрані, зал фанатів'),
     (on_screen(HALL, 352, tube=False), '11,1–12,4 с', 'Pauper D доспівує на великому екрані,\nзал з піднятими руками, звук стихає'),
     (end_card(0), '12,4–15 с', 'Фінал: обкладинка, назва, хвиля звуку,\nListen on Spotify і стрілка вниз')]
for k, (im, _, _) in enumerate(F): cv2.imwrite(f'{S}/tvx/f{k + 1}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 93])
FW, FH, G, TOP, CAP = 600, 1067, 40, 190, 170; SW_ = 3 * FW + 4 * G; SHH = TOP + 2 * (FH + CAP) + G
c = Image.new('RGB', (SW_, SHH), (246, 241, 232)); d = ImageDraw.Draw(c); d.text((G, 70), 'PAUPER D — RED GOLD RISE', font=ANTON(76), fill=RED, anchor='lm'); d.text((G, 142), 'Відео 3 (15 с, 9:16) · напрям «Телік» · приклад-розкадровка', font=INTER('Medium', 34), fill=INK, anchor='lm')
for k, (im, tm, tx) in enumerate(F):
    px = G + (k % 3) * (FW + G); py = TOP + (k // 3) * (FH + CAP); c.paste(rgb(cv2.resize(im, (FW, FH), interpolation=cv2.INTER_AREA)), (px, py))
    d.text((px, py + FH + 34), f'{k + 1}.  {tm}', font=INTER('Bold', 34), fill=RED, anchor='lm')
    for q, ln in enumerate(tx.split('\n')): d.text((px, py + FH + 82 + q * 40), ln, font=INTER('Regular', 29), fill=INK, anchor='lm')
c.save(S + '/tvx/board.jpg', quality=92); print(c.size)
