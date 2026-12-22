# video 2: pure cut of the clip, 1:1. Clip window (centre 80% of the 16:9 frame, captions intact) over a blurred copy of the same frame.
import cv2, numpy as np, math, sys, os
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/s/921603813878/scratchpad'; sys.path.insert(0, S + '/tools')
P15 = os.environ.get('PLAN') == '15'                 # PLAN=15: the same cut and music as the two vertical videos (16 s), in this square layout
if P15: from plan15 import SEGS, src, N, T_END
else: from plan20 import SEGS, src, N, T_END
W = H = 1080; FPS = 30
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ONLY = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
FONT = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
def font(w, s): return ImageFont.truetype(FONT % w, s)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lin(t, a, b): return clamp((t - a) / (b - a))
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_out_back(x, k=1.6): x = clamp(x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def round_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return np.array(m)
RM = round_mask(1000, 1000, 36)
def paste_quad(frame, content, quad, mask):
    h, w = content.shape[:2]
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(quad))
    wp = cv2.warpPerspective(content, Hm, (W, H), flags=cv2.INTER_LINEAR)
    mw = cv2.warpPerspective(mask, Hm, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    return (wp * mw + frame * (1 - mw)).astype(np.uint8)
def rot3d_quad(cx, cy, size, rx, ry, zdist=2.2):
    s = size / 2
    P = np.array([[-s, -s, 0], [s, -s, 0], [s, s, 0], [-s, s, 0]], np.float64)
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    P = P @ (Ry @ Rx).T; f = zdist * size
    return np.float64([(cx + p[0] * f / (f + p[2]), cy + p[1] * f / (f + p[2])) for p in P])
COVER = cv2.imread(f"{S}/edit/f0.png")[0:1080, 390:1530]; COVER = cv2.resize(COVER, (1000, 1000), interpolation=cv2.INTER_AREA)
EC = dict(cov=440, cov_y=298, t1=552, t2=620, wave=708, pill=800, arrow=868)
# the end card matches the two vertical videos: small gold artist name, the title in Anton caps, a calm sound line, green button, arrow
ANTON = lambda sz: ImageFont.truetype(S + '/fonts2/Anton-Regular.ttf', sz); CREAM = (240, 231, 210); GOLD = (232, 180, 60); GREEN = (30, 215, 96)
def _env():
    raw = np.frombuffer(open(S + ('/viz/a.raw' if P15 else '/viz/a20.raw'), 'rb').read(), np.int16).astype(np.float32) / 32768; win = 2048; hann = np.hanning(win); fq = np.fft.rfftfreq(win, 1 / 22050.0); sel = (fq >= 55) & (fq < 420); e = np.zeros(N, np.float32)
    for i in range(N):
        c = int((i + 0.5) / FPS * 22050); seg = raw[max(0, c - win // 2):c + win // 2]; seg = np.pad(seg, (0, win - len(seg))); e[i] = np.sqrt((np.abs(np.fft.rfft(seg * hann))[sel] ** 2).mean())
    db = 20 * np.log10(e + 1e-6); lo, hi = np.percentile(db, 15), np.percentile(db, 98); e = np.clip((db - lo) / (hi - lo + 1e-6), 0, 1) ** 1.6
    for i in range(1, N): e[i] = 0.7 * max(e[i], e[i - 1] * 0.8) + 0.3 * e[i - 1]
    return e
ENV = _env()
def end_overlay(fr, t):
    pil = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    a1 = ease_out(lin(t, 0.55, 0.95)); a2 = ease_out(lin(t, 0.75, 1.15)); a3 = ease_out(lin(t, 1.0, 1.35)); aw = ease_out(lin(t, 0.65, 1.05))
    def txt(y, s, f, col, a, dy=30):
        if a <= 0: return
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((W // 2, y + dy * (1 - a)), s, font=f, fill=col + (int(255 * a),), anchor="mm")
        pil.alpha_composite(lay)
    txt(EC["t1"], "PAUPER D", font("Bold", 30), GOLD, a1)
    txt(EC["t2"], "RED GOLD RISE", ANTON(84), CREAM, a1)
    if aw > 0:                                           # the same calm line as on the TV end card: it swells with the bass
        k = 2; i = min(int(round((T_END + t) * FPS)), N - 1); A = 0.22 + 0.55 * ENV[i]; n = 160; x = np.linspace(0, 1, n); hn = np.hanning(n) ** 0.8; wd_, amp = 540, 34
        lay = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for ph, al, lw in ((0.9, 90, 2), (0.6, 130, 2), (0.3, 170, 2), (0.0, 255, 3)):
            y = A * hn * (0.6 * np.sin(2 * np.pi * 2.6 * x - 0.14 * i + ph) + 0.4 * np.sin(2 * np.pi * 4.3 * x + 0.09 * i + 1.7 * ph))
            dl.line([((W / 2 - wd_ / 2 + wd_ * x[q]) * k, (EC["wave"] - y[q] * amp) * k) for q in range(n)], fill=CREAM + (int(al * aw),), width=lw * k, joint='curve')
        pil.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    if a2 > 0:
        bs = 0.6 + 0.4 * ease_out_back(lin(t, 0.75, 1.15)); bw, bh = 500 * bs, 96 * bs; yP = EC["pill"]
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((W / 2 - bw / 2, yP - bh / 2, W / 2 + bw / 2, yP + bh / 2), bh / 2, fill=GREEN + (int(255 * a2),))
        dl.text((W / 2, yP), "Listen on Spotify", font=font("Bold", int(43 * bs)), fill=(10, 10, 10, int(255 * a2)), anchor="mm")
        pil.alpha_composite(lay)
    if a3 > 0:
        bounce = 12 * abs(math.sin((t - 1.0) * 4.2)); L = 78
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); c = CREAM + (int(255 * a3),); y0 = EC["arrow"] + bounce
        dl.line([(W / 2, y0), (W / 2, y0 + L)], fill=c, width=11)
        dl.polygon([(W / 2 - 33, y0 + L - 28), (W / 2 + 33, y0 + L - 28), (W / 2, y0 + L + 22)], fill=c)
        pil.alpha_composite(lay)
    return cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)

WW, WH = 1080, 760; WX = 0; WY = (H - WH) // 2; BAND = 160          # black bars sit flush against the clip, as in Anna's sketch
# --- variant B: black bars with the lion mark and the song title, thin reggae stripes, clip inset over a grainy background ---
LG = np.asarray(Image.open(S + '/pauper-logo.png').convert('RGB'), np.float32); gy = LG.mean(2); yy, xx = np.mgrid[0:1500, 0:1500]
ink = ((gy < 150) & ((xx - 750) ** 2 + (yy - 750) ** 2 < 725 ** 2) & (yy < 838)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8); keep = np.isin(lab, [k for k in range(1, n) if st[k, 4] > 40]); ys, xs = np.where(keep)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); LION = (255 - np.clip((150 - gy) * 4, 0, 255) * keep)[y0:y1 + 1, x0:x1 + 1].astype(np.uint8)   # black lion on white, nothing else from the logo
def pick(yr):                                  # stripe colours straight from the logo
    r = LG[yr[0]:yr[1], 650:850].reshape(-1, 3); return tuple(int(v) for v in np.median(r, 0))
STR = [pick((1290, 1330)), pick((1375, 1410)), pick((1455, 1480))]
def band_art():
    k = 2; im = Image.new('RGBA', (W * k, H * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # no solid black any more: the bars are the black-and-white blurred picture itself
    for j, c in enumerate(STR):                # three hair-thin stripes on the inner edge of each bar
        d.rectangle((0, (H - 12 + 4 * j) * k, W * k, (H - 12 + 4 * j + 4) * k - 1), fill=c + (255,))   # bottom stripes sit under the black bar
    D = 48 * k; cx, cy = (44 + 24) * k, ((BAND - 12) // 2) * k; d.ellipse((cx - D // 2, cy - D // 2, cx + D // 2, cy + D // 2), fill=(255, 255, 255, 255))
    lh, lw = LION.shape; py_, px_ = np.where(LION < 128); (mx, my), mr = cv2.minEnclosingCircle(np.stack([px_, py_], 1).astype(np.float32))   # the lion is centred by the circle that encloses its ink, and fills the disc
    sc = 0.86 * (D / 2) / mr; li = Image.fromarray(LION).resize((int(round(lw * sc)), int(round(lh * sc))), Image.LANCZOS)
    im.paste(Image.merge('RGB', [li] * 3), (int(round(cx - mx * sc)), int(round(cy - my * sc))), Image.eval(li, lambda v: 255 - v))
    d.text((cx + D // 2 + 14 * k, cy), 'PAUPER D', font=font('ExtraBold', 50 * k), fill=(255, 255, 255, 255), anchor='lm')
    by = (H - 12 - (BAND - 12) // 2) * k; d.text((110 * k, by), 'Red Gold Rise', font=font('Regular', 50 * k), fill=(255, 255, 255, 255), anchor='lm')
    # right side, to balance the logo and the title: a small light-grey call to action with a down arrow
    f_ = font('Medium', 24 * k); x_ = (W - 44 - 30) * k
    for ch in reversed('LISTEN ON SPOTIFY'):
        x_ -= d.textlength(ch, font=f_) + 3 * k; d.text((x_, cy), ch, font=f_, fill=GREY + (255,), anchor='lm')
    ax = (W - 44 - 9) * k; d.line((ax, cy - 11 * k, ax, cy + 10 * k), fill=GREY + (255,), width=3 * k); d.line((ax - 8 * k, cy + 2 * k, ax, cy + 10 * k, ax + 8 * k, cy + 2 * k), fill=GREY + (255,), width=3 * k, joint='curve')
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)
GREY = (176, 176, 176); TIMES = {}
def time_tag(sec):                              # small elapsed-time label for the progress line in the bottom bar
    if sec not in TIMES:
        im = Image.new('L', (160, 40), 0); ImageDraw.Draw(im).text((156, 20), '0:%02d' % sec, font=font('Medium', 24), fill=255, anchor='rm'); TIMES[sec] = np.asarray(im, np.float32)[..., None] / 255
    return TIMES[sec]
BART = band_art(); RMW = round_mask(WW, WH, 1).astype(np.float32)[..., None] / 255
sh = np.zeros((H, W), np.float32); sh[WY + 10:WY + WH + 26, WX:WX + WW] = 1; sh = cv2.GaussianBlur(sh, (0, 0), 24); SHADE = (1 - 0.6 * sh)[..., None]
rng = np.random.default_rng(7); GR = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7) for _ in range(6)]; GR = [g / g.std() for g in GR]
def layout(im, i=0, t=0.0, vis=1.0):
    bg = cv2.resize(im[:, 420:1500], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bg = cv2.GaussianBlur(bg, (0, 0), 9); z = 1.18; M = np.float32([[4 * z, 0, -W * (z - 1) / 2], [0, 4 * z, -H * (z - 1) / 2]])
    bg = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    bg = np.repeat(np.clip((bg.mean(2, keepdims=True) - 105) * 1.45 + 105, 0, 255), 3, 2) * 0.42                    # black and white, contrasty, dark enough for the white type
    bg = np.clip(bg + GR[(i // 2) % 6][..., None] * 8 * vis, 0, 255) * SHADE                       # heavy film grain, on the background only
    win = cv2.resize(im[:, 192:1728], (WW, WH), interpolation=cv2.INTER_AREA).astype(np.float32); bg[WY:WY + WH, WX:WX + WW] = win * RMW + bg[WY:WY + WH, WX:WX + WW] * (1 - RMW)
    if vis > 0:                                 # bars slide in over the first half second, and leave before the end card
        e = vis; dy = int(round((1 - e) * BAND)); a = BART[..., 3:4] / 255
        for (ya, yb, sgn) in ((0, BAND, -1), (H - BAND, H, 1)):
            src_a, src_c = a[ya:yb], BART[ya:yb, :, 2::-1]; hh = yb - ya - dy
            if hh <= 0: continue
            if sgn < 0: bg[0:hh] = src_c[dy:] * src_a[dy:] + bg[0:hh] * (1 - src_a[dy:])
            else: bg[H - hh:H] = src_c[:hh] * src_a[:hh] + bg[H - hh:H] * (1 - src_a[:hh])
        if e > 0.98:                             # tiny "now playing" bars next to the song title
            for j in range(4):
                h_ = 14 + 16 * (0.5 + 0.5 * math.sin(t * (2.6 + 0.5 * j) + j * 1.7)); x_ = 46 + j * 13; cv2.rectangle(bg, (x_, int(H - 86 + 18 - h_)), (x_ + 7, int(H - 86 + 18)), (255, 255, 255), -1)
            py_ = H - 12 - (BAND - 12) // 2; xa, xb = W - 44 - 150, W - 44; pr = min(i / (T_END * 30.0), 1.0)          # thin progress line with the elapsed time, bottom right
            cv2.rectangle(bg, (xa, py_ - 1), (xb, py_ + 1), (96, 96, 96), -1); cv2.rectangle(bg, (xa, py_ - 1), (int(xa + 150 * pr), py_ + 1), (235, 235, 235), -1); cv2.circle(bg, (int(xa + 150 * pr), py_), 5, (235, 235, 235), -1, cv2.LINE_AA)
            tg = time_tag(int(i / 30)); r_ = bg[py_ - 20:py_ + 20, xa - 176:xa - 16]; r_[:] = r_ * (1 - tg) + GREY[0] * tg
    return np.clip(bg, 0, 255).astype(np.uint8)
def end_card(fr, te):
    k = ease_io(lin(te, 0.0, 0.6))
    bg = cv2.GaussianBlur(fr, (0, 0), 1 + 14 * k).astype(np.float32); bg = bg * (1 - k) + bg.mean(2, keepdims=True) * k; bg = (bg * (1 - 0.6 * k)).astype(np.uint8)   # the backdrop goes black and white under the end card
    p = ease_out(lin(te, 0.05, 0.85)); a = ease_out(lin(te, 0.0, 0.3))
    size = lerp(240, EC["cov"], p); cy = lerp(H / 2, EC["cov_y"], p)
    rx = 0.04 * math.sin(te * 1.4) * p + 0.18 * math.sin(p * math.pi)
    ry = -0.35 * math.sin(p * math.pi) + 0.07 * math.sin(te * 1.2 + 0.3) * p
    q3 = rot3d_quad(W / 2, cy, size, rx, ry)
    s = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(s, (q3 + [18, 34]).astype(np.int32), 255)
    s = cv2.GaussianBlur(s, (0, 0), 28).astype(np.float32)[..., None] / 255 * 0.6 * p
    bg = (bg * (1 - s)).astype(np.uint8)
    out = paste_quad(bg, COVER, q3, (RM * a).astype(np.uint8))
    return end_overlay(out, te)

# 12 s fix: the source shot of the fans dissolves into a repeat of itself; from the caption change (frame 339) the picture goes to the
# low-angle shot of the same walk-up from the first chorus (src 144, same lyric phase), so it reads as one move towards the stadium.
# the ending runs like the two vertical videos: low-angle walk-up -> the Golden Gate ride on "THEM SUPPORT THE FRANCHISE" (i=381, src 1086, same lyric phase) -> Pauper D at the stadium (i=429)
SEGS2 = SEGS[:3] + [[339, 144], [381, 1086], [429, 2259]]; XF0, XFN = 339, 0
def src2(i):
    if P15: return src(i)
    s_ = [x for x in SEGS2 if x[0] <= i][-1]; return min(s_[1] + i - s_[0], 2348)
cap = cv2.VideoCapture(S + '/clip/src.mp4'); last = -10
for i in (ONLY or range(N)):
    f = src2(i)
    if f != last + 1: cap.set(cv2.CAP_PROP_POS_FRAMES, f)
    ok, im = cap.read(); last = f
    if XF0 <= i < XF0 + XFN:                          # soft 6-frame mix from the wide walking shot into the low-angle one
        cap.set(cv2.CAP_PROP_POS_FRAMES, 314 + i - 284); im0 = cap.read()[1]; w_ = (i - XF0 + 1) / (XFN + 1.0); im = cv2.addWeighted(im, w_, im0, 1 - w_, 0); last = -10
    t = i / FPS; fr = layout(im, i, t, 1 - ease_io(lin(t, T_END - 0.35, T_END)))
    if t >= T_END: fr = end_card(fr, t - T_END)
    cv2.imwrite(f"{OUT}/{i + 1:04d}.jpg", fr, [cv2.IMWRITE_JPEG_QUALITY, 96])
