# video 3, round 2: TV with a black-and-white / dimmed room (the clip is the only colour), a visualizer promo card,
# and an audio-driven waveform (real spectrum of the teaser's sound) instead of the fake bars.
import sys, cv2, numpy as np, math, os
sys.path.insert(0, '/tmp/claude-0/s/921603813878/scratchpad/tools')
from v10 import *
from PIL import ImageFilter
FPS = 30; N = 486; SR = 22050; CREAM_ = (250, 246, 236)
raw = np.frombuffer(open(S + '/viz/a.raw', 'rb').read(), np.int16).astype(np.float32) / 32768
def _spec(nb=36):
    win = 2048; hann = np.hanning(win); fq = np.fft.rfftfreq(win, 1 / SR); edges = np.geomspace(55, 9000, nb + 1); out = np.zeros((N, nb), np.float32)
    for i in range(N):
        c = int((i + 0.5) / FPS * SR); seg = raw[max(0, c - win // 2):c + win // 2]; seg = np.pad(seg, (0, win - len(seg))); mag = np.abs(np.fft.rfft(seg * hann))
        for b in range(nb):
            sel = (fq >= edges[b]) & (fq < edges[b + 1]); out[i, b] = np.sqrt((mag[sel] ** 2).mean()) if sel.any() else mag[np.argmin(np.abs(fq - (edges[b] + edges[b + 1]) / 2))]
    db = 20 * np.log10(out + 1e-6); lo = np.percentile(db, 15, 0); hi = np.percentile(db, 98, 0); e = np.clip((db - lo) / (hi - lo + 1e-6), 0, 1) ** 1.6
    for i in range(1, N): e[i] = np.maximum(e[i], e[i - 1] * 0.80)                         # fast attack, soft release
    p = np.pad(e, ((0, 0), (1, 1)), mode='edge'); return (p[:, :-2] + 2 * p[:, 1:-1] + p[:, 2:]) / 4
SPEC = _spec(); ENV = SPEC[:, :10].mean(1)
for _i in range(1, N): ENV[_i] = 0.7 * ENV[_i - 1] + 0.3 * ENV[_i]
LEV = float(np.percentile(np.abs(np.convolve(raw, np.ones(40) / 40, 'same')), 99.7)) * 0.9
_lg = np.asarray(LOGO_IM.resize((1500, 1500)), np.float32); REG = [tuple(int(v) for v in np.median(_lg[a:b, 650:850].reshape(-1, 3), 0)) for a, b in ((1290, 1330), (1375, 1410), (1455, 1480))]   # red, yellow, green of the logo (RGB)
CUTS = [83, 143, 268, 368, END0]
def glitch(pic, i):
    """TV-style glitch on a shot change: torn rows, colour split, bursts of static and of the three reggae colours"""
    c = min(CUTS, key=lambda c: abs(i - c)); s = 1 - abs(i - c) / 4.0
    if s <= 0: return pic
    rng = np.random.default_rng(i * 131 + 7); h, w = pic.shape[:2]; o = pic.copy(); o[..., 2] = np.roll(pic[..., 2], int(14 * s), 1); o[..., 0] = np.roll(pic[..., 0], -int(14 * s), 1); y = 0
    while y < h:
        bh = int(rng.integers(h // 22, h // 6)); r = rng.random(); sl = slice(y, min(h, y + bh)); y += bh
        if r < 0.55: o[sl] = np.roll(o[sl], int(rng.normal(0, 0.10 * w * s)), 1)
        elif r < 0.55 + 0.20 * s: o[sl] = o[sl] * 0.35 + np.float32(REG[int(rng.integers(0, 3))][::-1]) * 0.65
        elif r < 0.55 + 0.32 * s: o[sl] = o[sl] * 0.4 + rng.integers(0, 255, (sl.stop - sl.start, w, 1)) * 0.6
    if s > 0.7: o = np.roll(o, int(rng.normal(0, 0.06 * h)), 0)
    return o * (1 + 0.12 * s * rng.normal())
def glitch_on(pic, i):
    """the switch-on: the picture tears and settles during the first frames"""
    s = max(0.0, 1 - i / 12.0); rng = np.random.default_rng(i * 131 + 7); h, w = pic.shape[:2]; o = pic.copy(); y = 0
    while y < h and s > 0:
        bh = int(rng.integers(h // 22, h // 6)); sl = slice(y, min(h, y + bh)); y += bh
        if rng.random() < 0.6: o[sl] = np.roll(o[sl], int(rng.normal(0, 0.10 * w * s)), 1)
    return o
def wave(i, style, width, amp, col=CREAM_):
    k = 2; pad = 12; Wd = (width + 2 * pad) * k; Hd = (2 * amp + 2 * pad) * k; L = Image.new('RGBA', (Wd, Hd), col + (0,)); d = ImageDraw.Draw(L); cy = Hd / 2; i = min(max(i, 0), N - 1)
    if style == 'line':                                   # oscilloscope: the actual sound wave around this frame
        A = 0.22 + 0.55 * ENV[i]; n = 160; x = np.linspace(0, 1, n); hn = np.hanning(n) ** 0.8                  # a calm flowing line that swells with the bass, not a jumping oscilloscope
        for ph, a, wd, cc in ((0.9, 90, 3, col), (0.6, 130, 3, col), (0.3, 170, 3, col), (0.0, 255, 5, col)):
            y = A * hn * (0.6 * np.sin(2 * np.pi * 2.6 * x - 0.14 * i + ph) + 0.4 * np.sin(2 * np.pi * 4.3 * x + 0.09 * i + 1.7 * ph)); d.line([((pad + width * x[q]) * k, cy - y[q] * amp * k) for q in range(n)], fill=tuple(cc) + (a,), width=wd * k, joint='curve')
    else:
        e = SPEC[i]; arr = np.concatenate([e[::-1], e[1:]]); n = len(arr); tp = 0.25 + 0.75 * np.hanning(n + 2)[1:-1] ** 0.8; pitch = width / n; bw = max(3.0, pitch * 0.5)
        for q in range(n):
            hh = 2.5 + amp * arr[q] * tp[q]; x = (pad + q * pitch + (pitch - bw) / 2) * k                                   # white bars: everything around the clip is black and white
            if style == 'mirror': d.rounded_rectangle((x, cy - hh * k, x + bw * k, cy + hh * k), bw * k / 2, fill=col + (255,))
            else:                                         # bars up from a baseline with a faint reflection
                b0 = cy + amp * 0.42 * k; h1 = (3 + 1.35 * amp * arr[q] * tp[q]) * k; d.rounded_rectangle((x, b0 - h1, x + bw * k, b0), bw * k / 2, fill=col + (255,)); d.rounded_rectangle((x, b0 + 4 * k, x + bw * k, b0 + 4 * k + max(bw * k, 0.32 * h1)), bw * k / 2, fill=col + (60,))
    return L.resize((Wd // k, Hd // k), Image.LANCZOS)
def put(c, L, x, y, a=1.0):
    m = L.getchannel('A')
    if a < 1: m = m.point(lambda v: int(v * a))
    c.paste(L.convert('RGB'), (int(x), int(y)), m)
def lin(v, a, b): return max(0.0, min(1.0, (v - a) / (b - a)))
def sm(t): return t * t * (3 - 2 * t)
_E = {}
def end_card11(i, style):
    if 'b' not in _E:
        bg = cv2.GaussianBlur(cv2.resize(clipc(386), (3413, 1920))[:, 1166:2246], (0, 0), 38).astype(np.float32); bg = np.repeat(bg.mean(2, keepdims=True), 3, 2) * 0.34 + 10          # black-and-white backdrop: the cover and the button carry the colour
        c = rgb(np.clip(bg, 0, 255).astype(np.uint8)); cov = COVER.resize((760, 760), Image.LANCZOS); mk = Image.new('L', (760, 760), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 759, 759), 44, fill=255)
        sh = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(sh).rounded_rectangle((150, 330, 930, 1110), 60, fill=150); c.paste(Image.new('RGB', (1080, 1920), (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(30))); c.paste(cov, (160, 300), mk)
        d = ImageDraw.Draw(c); d.text((540, 1146), 'PAUPER D', font=INTER('Bold', 44), fill=GOLD, anchor='mm'); d.text((540, 1242), 'RED GOLD RISE', font=ANTON(124), fill=CREAM_, anchor='mm')
        d.rounded_rectangle((180, 1452, 900, 1592), 70, fill=GREEN); d.text((540, 1522), 'Listen on Spotify', font=INTER('Bold', 62), fill=(10, 10, 10), anchor='mm'); _E['b'] = c
    c = _E['b'].copy(); L = wave(i, style, 800, 52); put(c, L, 540 - L.width / 2, 1378 - L.height / 2); d = ImageDraw.Draw(c); b = 10 * math.sin(i * 0.35)
    d.line([(540, 1630 + b), (540, 1700 + b)], fill=CREAM_, width=16); d.polygon([(492, 1690 + b), (588, 1690 + b), (540, 1760 + b)], fill=CREAM_); return cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR)
_T = {}; PLATE_DY = int(os.environ.get('PLATE_DY', 34))
def tv(i, mode, zoom=True):
    """the single TV: 'bw' = the room is black and white, 'dim' = the room is dark and muted and the screen lights it"""
    if mode not in _T:
        base, m, Q = plate(14); base = np.asarray(base, np.float32); g = (base @ np.float32([0.114, 0.587, 0.299]))[..., None]
        if mode == 'bw': b2 = np.clip((np.repeat(g, 3, 2) - 128) * 1.10 + 120, 0, 255)
        else:
            c0 = Q[0].mean(0); yy, xx = np.mgrid[0:1920, 0:1080]; lt = np.minimum(0.34 + 0.70 * np.exp(-((xx - c0[0]) ** 2 + (yy - c0[1]) ** 2) / (2 * 520.0 ** 2)), 1.0); b2 = np.clip((np.repeat(g, 3, 2) - 128) * 1.30 + 128, 0, 255) * lt[..., None]          # the room is black and white: the clip is the only colour
        q = Q[0]; px = int((q[3][0] + q[2][0]) / 2); py = int(max(q[3][1], q[2][1])) + PLATE_DY                    # a tiny red-yellow-green plate on the cabinet under the screen
        _T[mode] = (b2.astype(np.float32), m, Q)
    base, m, Q = _T[mode]; j = min(i, END0 + 12); lay = np.zeros((1920, 1080, 3), np.float32)
    if 'bb' not in _T:                                    # the picture fills the whole glass: the bounding box of the screen mask, not a 4-point guess
        ys, xs = np.where(np.asarray(m)[..., 0] > 0.3); _T['bb'] = (max(0, xs.min() - 3), min(1080, xs.max() + 4), max(0, ys.min() - 3), min(1920, ys.max() + 4))
    x0, x1, y0, y1 = _T['bb']; wq, hq = x1 - x0, y1 - y0; pic = cv2.resize(clipc(j), (wq, hq), interpolation=cv2.INTER_AREA).astype(np.float32)          # no glitch between the shots: the only effect is the switch-on at the start
    yy, xx = np.mgrid[0:hq, 0:wq]; u = (xx - wq / 2) / (wq / 2); v = (yy - hq / 2) / (hq / 2); pic = pic * (0.93 + 0.07 * (np.arange(hq) % 3 > 0))[:, None, None] * (1 - 0.10 * (u * u * v * v))[..., None] * 1.03 + 4
    if i < 12: s = (1 - i / 12.0) ** 0.7; pic = glitch_on(pic, i) * (1 - s) + static(wq, hq, i * 7) * s
    lay[y0:y1, x0:x1] = pic
    o = lay * m + base * (1 - m)
    if mode == 'dim':                                     # the screen's own colour spills softly into the dark room
        s = cv2.GaussianBlur(cv2.resize((lay * m).astype(np.float32), (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 15); o = o + cv2.resize(s, (1080, 1920), interpolation=cv2.INTER_CUBIC).mean(2, keepdims=True) * 0.45 * (1 - m)          # the screen lights the room, in grey
    if zoom:
        z = 1.06 + 0.16 * min(i, END0) / END0; c0 = Q[0].mean(0); cx = 540 + (c0[0] - 540) * 0.5; cy = 960 + (c0[1] - 960) * 0.5; M = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]]); o = cv2.warpAffine(o, M, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if i >= END0: t = sm(min(1, (i - END0) / 10.0)); o = o * (1 - t) + end_card11(i, 'mirror' if mode == 'bw' else 'line').astype(np.float32) * t
    return np.clip(o, 0, 255).astype(np.uint8)
_C = {}
def card(i):
    """visualizer promo card: grainy blurred backdrop, thin frame, the clip where the cover sits, title, live waveform, Spotify button"""
    X0, Y0, CW_, CH_ = 60, 356, 960, 676
    if 'mk' not in _C:
        mk = Image.new('L', (CW_ * 2, CH_ * 2), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, CW_ * 2 - 1, CH_ * 2 - 1), 72, fill=255); _C['mk'] = mk.resize((CW_, CH_), Image.LANCZOS)
        cm = Image.new('L', (CH_ * 2, CH_ * 2), 0); ImageDraw.Draw(cm).rounded_rectangle((0, 0, CH_ * 2 - 1, CH_ * 2 - 1), 72, fill=255); _C['cm'] = cm.resize((CH_, CH_), Image.LANCZOS); _C['cov'] = COVER.resize((CH_, CH_), Image.LANCZOS)
        sh = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(sh).rounded_rectangle((X0 + 6, Y0 + 22, X0 + CW_ - 6, Y0 + CH_ + 40), 44, fill=175); _C['sh'] = sh.filter(ImageFilter.GaussianBlur(30))
        f = Image.new('RGBA', (2160, 3840), CREAM_ + (0,)); ImageDraw.Draw(f).rounded_rectangle((60, 280, 2100, 3360), 76, outline=CREAM_ + (150,), width=5); f = f.resize((1080, 1920), Image.LANCZOS)
        gl = f.filter(ImageFilter.GaussianBlur(9)); _C['fr'] = Image.alpha_composite(gl, f)
        h = Image.new('RGBA', (1080, 1920), CREAM_ + (0,)); ImageDraw.Draw(h).text((540, 290), 'OUT NOW', font=ANTON(84), fill=CREAM_ + (255,), anchor='mm'); _C['hd'] = h
        t_ = Image.new('RGBA', (1080, 1920), CREAM_ + (0,)); d = ImageDraw.Draw(t_); d.text((540, 1112), 'RED GOLD RISE', font=ANTON(100), fill=CREAM_ + (255,), anchor='mm'); d.text((540, 1194), 'PAUPER D', font=INTER('Bold', 40), fill=(190, 190, 190, 255), anchor='mm'); _C['ti'] = t_
        rng = np.random.default_rng(3); _C['gr'] = [cv2.GaussianBlur(rng.normal(0, 1, (1920, 1080)).astype(np.float32), (0, 0), 0.7) for _ in range(4)]; _C['gr'] = [g / g.std() for g in _C['gr']]
    j = min(i, END0 + 12); fr = clipc(j); s = cv2.resize(fr, (683, 480), interpolation=cv2.INTER_AREA)[:, 206:476]; s = cv2.GaussianBlur(s, (0, 0), 20); bg = cv2.resize(s, (1080, 1920), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    g = bg.mean(2, keepdims=True); bg = np.repeat(g, 3, 2) * 0.46 + 15 + _C['gr'][(i // 2) % 4][..., None] * 7          # black-and-white backdrop
    c = rgb(np.clip(bg, 0, 255).astype(np.uint8)); c.paste(Image.new('RGB', (1080, 1920), (0, 0, 0)), (0, 0), _C['sh']); t = sm(lin(i, END0, END0 + 14)) if i >= END0 else 0.0
    a0 = sm(lin(i, 0, 8)) * (1 - t); pic = rgb(cv2.resize(fr, (CW_, CH_), interpolation=cv2.INTER_AREA)); c.paste(pic, (X0, Y0), _C['mk'] if a0 == 1 else _C['mk'].point(lambda v: int(v * a0)))          # the clip fades in over the first frames
    if t > 0: c.paste(_C['cov'], (540 - CH_ // 2, Y0), _C['cm'].point(lambda v: int(v * t)))     # the clip gives way to the cover
    put(c, _C['fr'], 0, 0, lin(i, 0, 12)); put(c, _C['hd'], 0, int(10 * (1 - sm(lin(i, 2, 14)))), sm(lin(i, 2, 14))); put(c, _C['ti'], 0, int(10 * (1 - sm(lin(i, 8, 22)))), sm(lin(i, 8, 22)))
    L = wave(i, 'reflect', 860, 58); put(c, L, 540 - L.width / 2, 1272 - L.height / 2, lin(i, 12, 26))
    k = 2; P = Image.new('RGBA', (660 * k, 132 * k), (255, 255, 255, 0)); d = ImageDraw.Draw(P); mixc = lambda a, b: tuple(int(a[q] + (b[q] - a[q]) * t) for q in range(3))
    d.rounded_rectangle((10 * k, 10 * k, 650 * k, 122 * k), 56 * k, fill=tuple(GREEN) + (int(255 * t),), outline=mixc(CREAM_, GREEN) + (255,), width=3 * k); d.text((330 * k, 66 * k), 'Listen on Spotify', font=INTER('Bold', 50 * k), fill=mixc(CREAM_, (10, 10, 10)) + (255,), anchor='mm')
    put(c, P.resize((660, 132), Image.LANCZOS), 210, 1326, lin(i, 16, 30))
    if t > 0:
        A = Image.new('RGBA', (120, 130), CREAM_ + (0,)); d = ImageDraw.Draw(A); b = 8 * math.sin(i * 0.35); d.line([(60, 14 + b), (60, 70 + b)], fill=CREAM_ + (255,), width=14); d.polygon([(22, 62 + b), (98, 62 + b), (60, 112 + b)], fill=CREAM_ + (255,)); put(c, A, 480, 1444, t)
    return cv2.cvtColor(np.array(c), cv2.COLOR_RGB2BGR)
FN = {'tvbw': lambda i: tv(i, 'bw'), 'tvdim': lambda i: tv(i, 'dim'), 'card': card}
if __name__ == '__main__':
    v, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    for i in ([int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(N)): cv2.imwrite(f'{out}/{i + 1:04d}.jpg', FN[v](i), [cv2.IMWRITE_JPEG_QUALITY, 95])
