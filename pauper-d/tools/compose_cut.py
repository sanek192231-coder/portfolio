# video 2: pure cut of the clip, 1:1. Clip window (centre 80% of the 16:9 frame, captions intact) over a blurred copy of the same frame.
import cv2, numpy as np, math, sys, os
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/s/921603813878/scratchpad'; sys.path.insert(0, S + '/tools')
from plan20 import SEGS, src, N
W = H = 1080; FPS = 30; T_END = 17.5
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
EC = dict(cov=470, cov_y=330, t1=630, t2=700, pill=815, arrow=880, fs=84)
def end_overlay(fr, t):
    pil = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    a1 = ease_out(lin(t, 0.55, 0.95)); a2 = ease_out(lin(t, 0.75, 1.15)); a3 = ease_out(lin(t, 1.0, 1.35))
    def txt(y, s, f, col, a, dy=30):
        if a <= 0: return
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((W // 2, y + dy * (1 - a)), s, font=f, fill=col + (int(255 * a),), anchor="mm")
        pil.alpha_composite(lay)
    txt(EC["t1"], "PAUPER D", font("SemiBold", 44), (255, 214, 120), a1)
    txt(EC["t2"], "Red Gold Rise", font("ExtraBold", EC["fs"]), (255, 255, 255), a1)
    if a2 > 0:
        bs = 0.6 + 0.4 * ease_out_back(lin(t, 0.75, 1.15)); bw, bh = 600 * bs, 118 * bs; yP = EC["pill"]
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((W / 2 - bw / 2, yP - bh / 2, W / 2 + bw / 2, yP + bh / 2), bh / 2, fill=(30, 215, 96, int(255 * a2)))
        dl.text((W / 2, yP), "Listen on Spotify", font=font("Bold", int(52 * bs)), fill=(10, 10, 10, int(255 * a2)), anchor="mm")
        pil.alpha_composite(lay)
    if a3 > 0:
        bounce = 18 * abs(math.sin((t - 1.0) * 4.2)); L = 110
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); c = (255, 255, 255, int(255 * a3)); y0 = EC["arrow"] + bounce
        dl.line([(W / 2, y0), (W / 2, y0 + L)], fill=c, width=14)
        dl.polygon([(W / 2 - 42, y0 + L - 36), (W / 2 + 42, y0 + L - 36), (W / 2, y0 + L + 26)], fill=c)
        pil.alpha_composite(lay)
    return cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)

WW, WH = 1080, 760; WY = (H - WH) // 2
# soft shadow cast by the clip window onto the blurred background
sh = np.zeros((H, W), np.float32); sh[WY:WY + WH] = 1; sh = cv2.GaussianBlur(sh, (0, 0), 26); SHADE = (1 - 0.55 * sh)[..., None]
def layout(im):
    bg = cv2.resize(im[:, 420:1500], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bg = cv2.GaussianBlur(bg, (0, 0), 9); z = 1.18; M = np.float32([[4 * z, 0, -W * (z - 1) / 2], [0, 4 * z, -H * (z - 1) / 2]])
    bg = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    bg = (bg.astype(np.float32) * 0.62 * SHADE).astype(np.uint8)
    bg[WY:WY + WH] = cv2.resize(im[:, 192:1728], (WW, WH), interpolation=cv2.INTER_AREA)
    return bg
def end_card(fr, te):
    k = ease_io(lin(te, 0.0, 0.6))
    bg = cv2.GaussianBlur(fr, (0, 0), 1 + 14 * k); bg = (bg.astype(np.float32) * (1 - 0.5 * k)).astype(np.uint8)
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

cap = cv2.VideoCapture(S + '/clip/src.mp4'); last = -10
for i in (ONLY or range(N)):
    f = src(i)
    if f != last + 1: cap.set(cv2.CAP_PROP_POS_FRAMES, f)
    ok, im = cap.read(); last = f
    fr = layout(im); t = i / FPS
    if t >= T_END: fr = end_card(fr, t - T_END)
    cv2.imwrite(f"{OUT}/{i + 1:04d}.jpg", fr, [cv2.IMWRITE_JPEG_QUALITY, 96])
