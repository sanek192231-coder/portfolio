"""Pauper D – Red Gold Rise · 30 s 9:16 teaser (V2 cut) – full composition.
phone (pick-up, screen on) -> Instagram post -> billboard -> bus stop -> vinyl -> phone closer -> 3D end card.
Audio = V2 cut (exact clip sync). Clip subtitles removed (inpainted) and re-set in the 9:16 safe zone."""
import cv2, numpy as np, json, math, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/tmp/claude-0/s/921603813878/scratchpad"
CFG = json.load(open(sys.argv[1]))          # edit config: fmt, clipdir, n, timeline
FMT = CFG["fmt"]; W, H = (1080, 1920) if FMT == "916" else (1080, 1080)
FPS, N = 30, CFG["n"]
CLIPDIR = CFG["clipdir"]
OUTDIR = sys.argv[2]
ONLY = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
os.makedirs(OUTDIR, exist_ok=True)
FONT = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
def font(w, s): return ImageFont.truetype(FONT % w, s)

# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lin(t, a, b): return clamp((t - a) / (b - a))
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def ease_out_back(x, k=1.6): x = clamp(x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x

_clip = {}
def clip(n):
    n = int(clamp(n, 0, N - 1))
    if n not in _clip:
        if len(_clip) > 40: _clip.clear()
        p = f"{CLIPDIR}/{n + 1:04d}.jpg"
        if CFG.get("cleandir") and os.path.exists(f"{CFG['cleandir']}/{n + 1:04d}.jpg"): p = f"{CFG['cleandir']}/{n + 1:04d}.jpg"
        _clip[n] = cv2.imread(p)
    return _clip[n]

def crop_aspect(img, aspect, cx=None, cy=None, zoom=1.0):
    """crop to aspect (w/h) around (cx,cy) in source px, optional extra zoom"""
    h, w = img.shape[:2]
    if w / h > aspect: ch = h; cw = h * aspect
    else: cw = w; ch = w / aspect
    cw /= zoom; ch /= zoom
    cx = w / 2 if cx is None else cx; cy = h / 2 if cy is None else cy
    x0 = int(clamp(cx - cw / 2, 0, w - cw)); y0 = int(clamp(cy - ch / 2, 0, h - ch))
    return img[y0:y0 + int(ch), x0:x0 + int(cw)]

def cam_matrix(cx, cy, s, rot=0.0, ox=W / 2, oy=H / 2):
    c, si = math.cos(rot) * s, math.sin(rot) * s
    return np.array([[c, -si, ox - c * cx + si * cy], [si, c, oy - si * cx - c * cy], [0, 0, 1]], np.float64)

def render_still(still, M):
    return cv2.warpPerspective(still, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def paste_quad(frame, content, quad_frame, mask_round=0, alpha=1.0):
    """warp content (h,w) into the quad (frame coords TL,TR,BR,BL)"""
    h, w = content.shape[:2]
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    Hm = cv2.getPerspectiveTransform(src, np.float32(quad_frame))
    wp = cv2.warpPerspective(content, Hm, (W, H), flags=cv2.INTER_LINEAR)
    m = np.zeros((h, w), np.uint8)
    if mask_round: cv2.rectangle(m, (0, 0), (w - 1, h - 1), 255, -1); m = round_mask(w, h, mask_round)
    else: m[:] = 255
    mw = cv2.warpPerspective(m, Hm, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255 * alpha
    return (wp * mw + frame * (1 - mw)).astype(np.uint8)

_rm = {}
def round_mask(w, h, r):
    k = (w, h, r)
    if k not in _rm:
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
        _rm[k] = np.array(m)
    return _rm[k]

def xform(M, pts):
    p = np.hstack([np.float64(pts), np.ones((len(pts), 1))]) @ M.T
    return p[:, :2] / p[:, 2:3]


def fit_full(v, w, h, y0=None, fw=None, x0=0):
    """whole 16:9 frame fitted to width (burned-in lyrics never cut) on a blurred cover fill"""
    bg = cv2.resize(crop_aspect(v, w / h), (max(8, w // 8), max(8, h // 8)), interpolation=cv2.INTER_AREA)
    bg = cv2.GaussianBlur(bg, (0, 0), 3)
    bg = cv2.resize(bg, (w, h), interpolation=cv2.INTER_LINEAR)
    bg = (bg.astype(np.float32) * 0.55).astype(np.uint8)
    fw = w if fw is None else fw
    fh = int(round(fw * v.shape[0] / v.shape[1]))
    fg = cv2.resize(v, (fw, fh), interpolation=cv2.INTER_AREA)
    y0 = (h - fh) // 2 if y0 is None else y0
    bg[y0:y0 + fh, x0:x0 + fw] = fg
    return bg

def grade_scene(img):  # warm golden-hour, sun-soaked reggae look (backgrounds only, clip untouched)
    f = img.astype(np.float32) / 255
    h, w = f.shape[:2]
    lum = f.mean(axis=2, keepdims=True)
    # saturation lift
    f = lum + (f - lum) * 1.18
    # warm white balance (BGR): less blue, more red, a touch of green-gold
    f = f * np.float32([0.80, 0.97, 1.10])
    # golden highlights, warm amber shadows
    hi = np.clip((lum - 0.45) / 0.55, 0, 1)
    f = f + hi * np.float32([-0.04, 0.03, 0.06])
    f = f + (1 - lum) * np.float32([0.0, 0.012, 0.03])
    # low sun glow from upper-left
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - 0.05 * w) ** 2 + (yy - 0.10 * h) ** 2) / (0.95 * w)
    glow = np.exp(-d ** 2 * 2.2)[..., None]
    f = 1 - (1 - f) * (1 - glow * np.float32([0.10, 0.30, 0.42]))
    # soft contrast curve, no blown highlights
    f = np.clip(f, 0, 1); f = f + 0.07 * f * (1 - f) * (2 * f - 1) * -1 + 0.05 * f * (1 - f)
    f = 0.02 + 0.95 * f
    # warm vignette
    v = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    f = f * (1 - 0.18 * np.clip(v - 0.55, 0, 1)[..., None] * np.float32([1.2, 1.0, 0.8]))
    return np.clip(f * 255, 0, 255).astype(np.uint8)

SCR_W, SCR_H, SCR_OFF = 1080, 2360, 220     # phone screen render; IG layout (1080x1920) sits at y=220
def heart_pts(x, y, s):
    pts = []
    for t in np.linspace(0, 2 * np.pi, 90):
        hx = 16 * np.sin(t) ** 3; hy = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
        pts.append((x + hx * s / 34, y + hy * s / 34))
    return pts

LOGO = Image.open(f"{S}/pauper-logo.png").convert("RGB")
def circle_logo(d):
    im = LOGO.resize((d, d), Image.LANCZOS); m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
    out = Image.new("RGBA", (d, d)); out.paste(im, (0, 0), m); return out
AVATAR = circle_logo(78)

_shade = {}
def inner_shade(w, h, depth=0.38, r=None):
    k = (w, h, depth)
    if k not in _shade:
        r = r or max(6, int(min(w, h) * 0.018))
        m = np.zeros((h + 2, w + 2), np.uint8); m[1:-1, 1:-1] = 255
        dist = cv2.distanceTransform(m, cv2.DIST_L2, 5)[1:-1, 1:-1]
        _shade[k] = (1 - depth * np.exp(-dist / r))[..., None].astype(np.float32)
    return _shade[k]

def screen_content(img, haze=0.07, haze_col=(205, 200, 192), depth=0.38):
    """make a clip frame look like it is shown on a real outdoor screen in daylight"""
    f = img.astype(np.float32)
    f = f * (1 - haze) + np.float32(haze_col) * haze
    f = f * inner_shade(img.shape[1], img.shape[0], depth)
    return np.clip(f, 0, 255).astype(np.uint8)

def screen_sheen(fr, qf, t, strength=0.10):
    """soft moving reflection across a glass screen"""
    h = np.zeros((H, W), np.float32); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, qf.astype(np.int32), 255)
    x0 = qf[:, 0].min(); x1 = qf[:, 0].max(); pos = x0 + (x1 - x0) * ((t * 0.18) % 1.6 - 0.3)
    xx = np.arange(W, dtype=np.float32)[None, :] + np.arange(H, dtype=np.float32)[:, None] * 0.35
    h = np.exp(-((xx - pos) / 90) ** 2) * (m > 0)
    return np.clip(fr + strength * 255 * h[..., None], 0, 255).astype(np.uint8)


# ================================================================= REGGAE SCENES (generated stills, chroma-green screens)
Q = json.load(open(f"{S}/scenes_r/quads2x.json"))
def soft_grade(img):
    f = img.astype(np.float32) / 255
    lum = f.mean(axis=2, keepdims=True)
    f = lum + (f - lum) * 1.04
    f = 0.015 + 0.97 * f
    return np.clip(f * 255, 0, 255).astype(np.uint8)

def key_alpha(img):
    b, g, r = [img[..., i].astype(np.float32) for i in range(3)]
    a = np.clip((g - np.maximum(r, b) - 25) / 55, 0, 1)
    m = (a > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    if n > 1: keep[lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])] = 1
    zone = cv2.dilate(keep, np.ones((31, 31), np.uint8))
    a = a * zone
    a = np.maximum(a, cv2.erode(keep, np.ones((3, 3), np.uint8)).astype(np.float32))
    return cv2.GaussianBlur(a, (3, 3), 0), zone

def despill(img, zone):
    f = img.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    lim = np.maximum(r, b) * 1.02
    g2 = np.where((g > lim) & (zone > 0), lim, g)
    f[..., 1] = g2
    return f.astype(np.uint8)

def load_scene(name, size=None):
    p = f"{S}/scenes_r/{name}_2x.png"
    img = cv2.imread(p)
    if size: img = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
    a, zone = key_alpha(img)
    img = despill(img, cv2.dilate(zone, np.ones((9, 9), np.uint8)))
    return soft_grade(img), a

PHONE, A_PHONE = load_scene("phone3", (1728, 3096))
BILL, A_BILL = load_scene("billboard")
BUS, A_BUS = load_scene("busstop")
VINYL, A_VINYL = load_scene("vinyl")
Q_PHONE = np.float64(Q["phone3"]["quad"]); Q_BILL = np.float64(Q["billboard"]["quad"]); Q_BUS = np.float64(Q["busstop"]["quad"])
V_C = np.float64(Q["vinyl"]["circle"][:2]); V_R = float(Q["vinyl"]["circle"][2])
BASE_S = W / 1728

# ---- Pauper D symbolism: sleeves on the vinyl table (replace the generic reggae sleeves)
COVER = cv2.imread(f"{S}/edit/f0.png")[0:1080, 390:1530]; COVER = cv2.resize(COVER, (1000, 1000), interpolation=cv2.INTER_AREA)
LOGO = Image.open(f"{S}/pauper-logo.png").convert("RGB")
def logo_sleeve(sz=1000):
    im = Image.new("RGB", (sz, sz), (18, 16, 14)); d = ImageDraw.Draw(im)
    st = sz // 14
    for i, c in enumerate([(206, 32, 41), (246, 190, 0), (0, 140, 69)]): d.rectangle((0, sz - st * (3 - i), sz, sz - st * (2 - i)), fill=c)
    lg = circle_logo(int(sz * 0.62)); im.paste(lg, (int(sz * 0.19), int(sz * 0.08)), lg)
    d.text((sz // 2, int(sz * 0.80)), "RED GOLD RISE", font=font("Black", int(sz * 0.085)), fill=(246, 190, 0), anchor="mm")
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
def sleeve_quad(tr, br, side):
    tr, br = np.float64(tr), np.float64(br); v = (br - tr) / np.linalg.norm(br - tr); u = np.array([v[1], -v[0]])
    # u points from right edge to the left (towards TL)
    return np.float64([tr - u * side * -1 * -1, tr, br, br - u * side * -1 * -1])
def apply_print(still, art, quad, wear=0.22):
    """put art on a sleeve keeping the photo's light (leaf shadows, sun) and paper wear"""
    h0, w0 = still.shape[:2]
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [art.shape[1], 0], [art.shape[1], art.shape[0]], [0, art.shape[0]]]), np.float32(quad))
    wp = cv2.warpPerspective(art, Hm, (w0, h0), flags=cv2.INTER_LINEAR).astype(np.float32)
    m = cv2.warpPerspective(np.full(art.shape[:2], 255, np.uint8), Hm, (w0, h0)); m = cv2.erode(m, np.ones((5, 5), np.uint8))
    m = cv2.GaussianBlur(m, (5, 5), 0).astype(np.float32)[..., None] / 255
    gray = cv2.cvtColor(still, cv2.COLOR_BGR2GRAY).astype(np.float32)
    light = cv2.GaussianBlur(gray, (0, 0), 25); ref = np.percentile(light[m[..., 0] > 0.5], 70) if (m > 0.5).any() else 128
    light = np.clip(light / max(ref, 1), 0.35, 1.35)[..., None]
    wearm = (gray > 170).astype(np.float32)[..., None] * wear  # scuffs / highlights from the old sleeve
    out = wp * light * np.float32([0.92, 0.97, 1.05])
    out = out * (1 - wearm) + still.astype(np.float32) * wearm
    return np.clip(still * (1 - m) + out * m, 0, 255).astype(np.uint8)
# measured on the 1x still, x2
_tr1, _br1 = np.float64([205, 15]) * 2, np.float64([302, 345]) * 2
_v = (_br1 - _tr1); _L = np.linalg.norm(_v); _u = np.array([-_v[1], _v[0]]) / _L   # perpendicular pointing left
Q_SL1 = np.float64([_tr1 - _u * -_L, _tr1, _br1, _br1 - _u * -_L])
Q_SL1 = np.float64([_tr1 + np.array([-_v[1], _v[0]]) / _L * -_L * -1, _tr1, _br1, _br1 + np.array([-_v[1], _v[0]]) / _L * -_L * -1])
_tl2, _tr2 = np.float64([0, 1149]) * 2, np.float64([437, 1313]) * 2
_w = _tr2 - _tl2; _L2 = np.linalg.norm(_w); _d = np.array([-_w[1], _w[0]]) / _L2
Q_SL2 = np.float64([_tl2, _tr2, _tr2 + _d * _L2, _tl2 + _d * _L2])
VINYL = apply_print(VINYL, COVER, Q_SL1)
VINYL = apply_print(VINYL, logo_sleeve(), Q_SL2)

# ---- screen layouts (use the whole screen: clip + Pauper D branding)
def rasta(d, x0, y0, x1, y1, vertical=False):
    cols = [(206, 32, 41), (246, 190, 0), (0, 140, 69)]
    for i, c in enumerate(cols):
        if vertical: d.rectangle((x0 + (x1 - x0) * i / 3, y0, x0 + (x1 - x0) * (i + 1) / 3, y1), fill=c)
        else: d.rectangle((x0, y0 + (y1 - y0) * i / 3, x1, y0 + (y1 - y0) * (i + 1) / 3), fill=c)
def spotify_pill(d, cx, cy, w, h, fs):
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), h / 2, fill=(30, 215, 96))
    d.text((cx, cy), "Listen on Spotify", font=font("Bold", fs), fill=(10, 10, 10), anchor="mm")
def grad_bg(w, h):
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    r = 120 - 70 * y + 0 * x; g = 22 - 10 * y + 0 * x; b = 20 - 8 * y + 0 * x
    return Image.fromarray(np.stack([r, g, b], -1).clip(0, 255).astype(np.uint8))

def tracked(d, xy, text, f, fill, tr=0.0, anchor="mm"):
    """letter-spaced text; tr = extra spacing as fraction of font size"""
    sz = f.size; ws = [f.getlength(c) for c in text]; tot = sum(ws) + tr * sz * (len(text) - 1)
    x, y = xy
    x0 = x - tot / 2 if anchor[0] == "m" else (x if anchor[0] == "l" else x - tot)
    for c, w in zip(text, ws):
        d.text((x0, y), c, font=f, fill=fill, anchor="l" + anchor[1]); x0 += w + tr * sz
    return tot
MAROON, CREAM, GOLD = (92, 16, 20), (247, 236, 214), (244, 186, 48)
def flat_bg(w, h):
    y = np.linspace(-1, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
    v = 1 - 0.22 * (x ** 2 + y ** 2) / 2
    return Image.fromarray((np.float32(MAROON)[None, None] * v[..., None]).clip(0, 255).astype(np.uint8))

BW, BH = 1456, 528
CLIP_BW = 1100; CLIP_BX = 0                 # clip on the left (crop keeps every lyric line), compact logo plate on the right
PANEL_X = CLIP_BW
def text3d(im, xy, text, f, col, tr, depth=5, side=(60, 14, 16)):
    """extruded lettering: stacked darker copies + soft shadow, face on top"""
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); tracked(ImageDraw.Draw(sh), (xy[0] + depth + 3, xy[1] + depth + 4), text, f, (0, 0, 0, 150), tr)
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    for k in range(depth, 0, -1):
        tracked(d, (xy[0] + k * 0.8, xy[1] + k), text, f, side + (255,), tr)
    tracked(d, xy, text, f, col + (255,), tr)
    im.alpha_composite(lay)

def plate3d(w, h, r=24, depth=12):
    """a small raised plate: soft shadow, extruded edge, bevel highlight, gradient face"""
    W2, H2 = w + depth + 40, h + depth + 40
    im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20 + depth, 26 + depth, 20 + w + depth, 26 + h + depth), r, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    for k in range(depth, 0, -1):
        c = int(40 + 30 * (1 - k / depth)); d.rounded_rectangle((20 + k * 0.6, 20 + k, 20 + w + k * 0.6, 20 + h + k), r, fill=(c + 40, c // 3, c // 3, 255))
    face = np.zeros((h, w, 4), np.uint8)
    yy = np.linspace(0, 1, h)[:, None]
    face[..., 0] = (150 - 60 * yy).astype(np.uint8); face[..., 1] = (28 - 10 * yy).astype(np.uint8); face[..., 2] = (30 - 10 * yy).astype(np.uint8); face[..., 3] = 255
    fm = Image.new("L", (w, h), 0); ImageDraw.Draw(fm).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    fi = Image.fromarray(face, "RGBA"); fi.putalpha(fm); im.alpha_composite(fi, (20, 20))
    ImageDraw.Draw(im).rounded_rectangle((21, 21, 20 + w - 2, 20 + h - 2), r, outline=(244, 186, 48, 255), width=3)
    ImageDraw.Draw(im).rounded_rectangle((25, 25, 20 + w - 6, 20 + h * 0.45), r - 4, outline=(255, 255, 255, 40), width=2)
    return im

def spotify_hint(im, cx, y, fs=19, ic=24):
    d = ImageDraw.Draw(im); f = font("SemiBold", fs); lab = "on Spotify"; tw = f.getlength(lab)
    x0 = cx - (ic + 8 + tw) / 2
    d.ellipse((x0, y - ic / 2, x0 + ic, y + ic / 2), fill=(30, 215, 96))
    for w_, dy, wd in [(0.62, -4.2, 3), (0.50, 0.6, 2), (0.38, 4.8, 2)]:
        bx = x0 + ic / 2; rw = ic * w_ / 2; k = ic / 24
        d.arc((bx - rw, y + dy * k - rw * 0.55 + 3 * k, bx + rw, y + dy * k + rw * 0.55 + 3 * k), 200, 340, fill=(12, 12, 12), width=max(2, int(wd * k)))
    d.text((x0 + ic + 8, y), lab, font=f, fill=(226, 214, 196), anchor="lm")

def bill_static():
    """minimal: raised logo badge + one 3D wordmark, nothing else"""
    im = flat_bg(BW, BH).convert("RGBA")
    pw = BW - PANEL_X; cx = PANEL_X + pw // 2; cy = BH // 2 - 30
    d0 = 136
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - d0 / 2 + 7, cy - d0 / 2 + 10, cx + d0 / 2 + 7, cy + d0 / 2 + 10), fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    rim = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(rim).ellipse((cx - d0 / 2 - 2, cy - d0 / 2 + 2, cx + d0 / 2 + 2, cy + d0 / 2 + 6), fill=(150, 150, 150, 255))
    im.alpha_composite(rim)
    lg = circle_logo(d0); im.alpha_composite(lg, (cx - d0 // 2, cy - d0 // 2))
    text3d(im, (cx, cy + d0 / 2 + 58), "RED GOLD RISE", font("Black", 30), CREAM, 0.06, depth=4)
    spotify_hint(im, cx, cy + d0 / 2 + 104)
    return np.array(im.convert("RGB"))[..., ::-1].copy()
BILL_BG = bill_static()
def bill_content(n):
    c = BILL_BG.copy()
    c[:, CLIP_BX:CLIP_BX + CLIP_BW] = cv2.resize(crop_aspect(clip(n), CLIP_BW / BH, cy=540), (CLIP_BW, BH), interpolation=cv2.INTER_AREA)
    return screen_content(c, 0.04, (170, 196, 226), 0.36)

UW, UH = 846, 900
CLIP_UH = 620; CLIP_UY = (UH - CLIP_UH) // 2      # slim bands top/bottom, clip as big as the lyrics allow
def bus_static():
    im = flat_bg(UW, UH).convert("RGBA"); d = ImageDraw.Draw(im)
    f = font("Black", 34); tw = tracked(ImageDraw.Draw(Image.new("RGBA", (10, 10))), (0, 0), "PAUPER D", f, CREAM, 0.20)
    lgd = 84; gap = 18; x0 = UW / 2 - (lgd + gap + tw) / 2; yc = CLIP_UY / 2
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((x0 + 4, yc - lgd / 2 + 6, x0 + lgd + 4, yc + lgd / 2 + 6), fill=(0, 0, 0, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    lg = circle_logo(lgd); im.alpha_composite(lg, (int(x0), int(yc - lgd / 2)))
    text3d(im, (x0 + lgd + gap + tw / 2, yc + 2), "PAUPER D", f, CREAM, 0.20, depth=3)
    yb = CLIP_UY + CLIP_UH
    text3d(im, (UW / 2, yb + 52), "RED GOLD RISE", font("Black", 44), CREAM, 0.06, depth=4)
    spotify_hint(im, UW / 2, yb + 106, fs=22, ic=28)
    return np.array(im.convert("RGB"))[..., ::-1].copy()
BUS_BG = bus_static()
def bus_content(n, t):
    c = BUS_BG.copy(); c[CLIP_UY:CLIP_UY + CLIP_UH] = cv2.resize(crop_aspect(clip(n), UW / CLIP_UH, cy=555), (UW, CLIP_UH), interpolation=cv2.INTER_AREA)
    return screen_content(c, 0.03, (165, 190, 220), 0.36)

def subquad(q, u0, v0, u1, v1):
    def P(u, v): return (1 - v) * ((1 - u) * q[0] + u * q[1]) + v * ((1 - u) * q[3] + u * q[2])
    return np.float64([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
FOCUS = {"bill": (CLIP_BX / BW, 0, (CLIP_BX + CLIP_BW) / BW, 1), "bus": (0, CLIP_UY / UH, 1, (CLIP_UY + CLIP_UH) / UH)}

def paste_keyed(fr, still_alpha, M, content, quad_frame):
    """content into the screen quad, visible only where the photo's screen was green (fingers/frames stay in front)"""
    h, w = content.shape[:2]
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(quad_frame))
    wp = cv2.warpPerspective(content, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = cv2.warpPerspective(still_alpha, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    return (wp * a + fr * (1 - a)).astype(np.uint8)

def cam_clamped(still, cx, cy, z, rot=0.0):
    sh, sw = still.shape[:2]
    hw, hh = W / 2 / z, H / 2 / z
    if sw > 2 * hw: cx = clamp(cx, hw, sw - hw)
    if sh > 2 * hh: cy = clamp(cy, hh, sh - hh)
    return cam_matrix(cx, cy, z, rot)

def reveal_cam(still, quad, base_cx, base_cy, base_z, x, cover=1.0):
    qc = quad.mean(0); qw = np.linalg.norm(quad[1] - quad[0]); qh = np.linalg.norm(quad[3] - quad[0])
    z_full = max(W / qw, H / qh) * cover
    z_base = BASE_S * base_z
    z = math.exp(lerp(math.log(z_full), math.log(z_base), x))
    k = (z - z_full) / (z_base - z_full) if z_base != z_full else 1
    cx = lerp(qc[0], base_cx, k); cy = lerp(qc[1], base_cy, k)
    return cam_clamped(still, cx, cy, z) if x > 0.98 else cam_matrix(cx, cy, z)

# ---- Instagram (landscape post: whole clip, lyrics intact) + next post with the cover
VID_H = 608; VID_Y = 960 - VID_H // 2          # playing video sits in the middle of the screen
IG_VIEW_CY = H / 2 if FMT == "916" else 960
W_IG, H_IG = 1080, 1920
def ig_static():
    img = Image.new("RGB", (W_IG, H_IG), (0, 0, 0)); d = ImageDraw.Draw(img)
    def header(y):
        d.ellipse((36, y + 0, 124, y + 88), outline=(225, 48, 108), width=5)
        img.paste(AVATAR, (41, y + 5), AVATAR)
        d.text((146, y + 18), "pauperd", font=font("SemiBold", 34), fill="white")
        d.text((146, y + 60), "Pauper D · Red Gold Rise", font=font("Regular", 26), fill=(175, 175, 175))
        for i in range(3): d.ellipse((1000 + i * 18, y + 40, 1010 + i * 18, y + 50), fill="white")
    # tail of the previous post (cover) + its caption
    cov = Image.fromarray(cv2.cvtColor(cv2.resize(COVER, (1080, 1080)), cv2.COLOR_BGR2RGB)); img.paste(cov.crop((0, 1080 - 330, 1080, 1080)), (0, 0))
    d.text((40, 370), "18,406 likes", font=font("SemiBold", 30), fill="white")
    d.text((40, 414), "pauperd", font=font("SemiBold", 30), fill="white"); d.text((180, 414), "Cover art drop", font=font("Regular", 30), fill=(230, 230, 230))
    header(VID_Y - 112)
    header(VID_Y + VID_H + 330)
    img.paste(cov.crop((0, 0, 1080, H_IG - (VID_Y + VID_H + 440))), (0, VID_Y + VID_H + 440))
    return img
def sf_static():
    """San Francisco photo fills the screen; the clip sits in the middle, nothing else competes"""
    sf = cv2.imread(f"{S}/scenes_r/sf_2x.png"); h0, w0 = sf.shape[:2]
    sc = W_IG / w0; sf = cv2.resize(sf, (W_IG, int(round(h0 * sc))), interpolation=cv2.INTER_AREA)
    y0 = (sf.shape[0] - H_IG) // 2; sf = sf[y0:y0 + H_IG].astype(np.float32)
    # gentle dim toward the clip so the eye lands on it
    yy = np.abs(np.arange(H_IG) - (VID_Y + VID_H / 2))[:, None, None] / (H_IG / 2)
    sf *= (0.80 + 0.20 * np.clip(yy * 1.6 - 0.35, 0, 1))
    # soft contact shadow above/below the clip
    sh = np.zeros((H_IG, W_IG), np.float32); sh[VID_Y - 4:VID_Y + VID_H + 22] = 1
    sh = cv2.GaussianBlur(sh, (0, 0), 22)[..., None]
    sf *= (1 - 0.55 * sh)
    return np.clip(sf, 0, 255).astype(np.uint8)
IG_BASE = sf_static()
def ig_frame(video, t_like=None, likes0=0):
    img = IG_BASE.copy()
    img[VID_Y:VID_Y + VID_H] = cv2.resize(video, (1080, VID_H), interpolation=cv2.INTER_AREA)
    return img

def phone_screen(ig, on=1.0):
    scr = np.zeros((SCR_H, SCR_W, 3), np.uint8)
    scr[SCR_OFF:SCR_OFF + H_IG] = ig
    pil = Image.fromarray(cv2.cvtColor(scr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    d.text((90, 92), "9:41", font=font("SemiBold", 44), fill="white", anchor="lm")
    d.rounded_rectangle((900, 78, 968, 108), 8, outline="white", width=3); d.rectangle((906, 84, 950, 102), fill="white")
    for i in range(4): d.rectangle((820 + i * 16, 104 - i * 8 - 8, 830 + i * 16, 104), fill="white")
    d.text((60, 170), "Home", font=font("Bold", 50), fill="white", anchor="lm")
    yb = SCR_H - 150
    d.rectangle((0, yb - 70, SCR_W, SCR_H), fill=(0, 0, 0))
    for i, x in enumerate([108, 324, 540, 756, 972]):
        if i == 0: d.polygon([(x - 34, yb + 4), (x, yb - 30), (x + 34, yb + 4), (x + 26, yb + 4), (x + 26, yb + 34), (x - 26, yb + 34), (x - 26, yb + 4)], fill="white")
        elif i == 1: d.ellipse((x - 26, yb - 26, x + 20, yb + 20), outline="white", width=5); d.line([(x + 14, yb + 14), (x + 32, yb + 32)], fill="white", width=6)
        elif i == 2: d.rounded_rectangle((x - 32, yb - 32, x + 32, yb + 32), 14, outline="white", width=5); d.line([(x, yb - 16), (x, yb + 16)], fill="white", width=5); d.line([(x - 16, yb), (x + 16, yb)], fill="white", width=5)
        elif i == 3: d.rounded_rectangle((x - 32, yb - 32, x + 32, yb + 32), 14, outline="white", width=5); d.polygon([(x - 8, yb - 12), (x + 14, yb), (x - 8, yb + 12)], fill="white")
        else: pil.paste(circle_logo(64), (x - 32, yb - 32), circle_logo(64))
    d.rounded_rectangle((SCR_W // 2 - 140, SCR_H - 40, SCR_W // 2 + 140, SCR_H - 30), 5, fill="white")
    out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    if on < 1: out = (out.astype(np.float32) * on + 8 * (1 - on)).astype(np.uint8)
    return out

def wobble(t, amp=1.0):
    return (amp * (3.0 * math.sin(t * 1.7) + 1.5 * math.sin(t * 3.1 + 1)), amp * (2.5 * math.sin(t * 1.3 + 2) + 1.2 * math.sin(t * 2.7)),
            amp * 0.0025 * math.sin(t * 1.1 + 0.5))

def phone_scene(t, base_z, base_c, x_zoom, ig_img, on):
    wx, wy, wr = wobble(t, 1 - x_zoom)
    q = Q_PHONE; qw = np.linalg.norm(q[1] - q[0])
    z_full = W / qw
    zb = BASE_S * base_z
    z = math.exp(lerp(math.log(zb), math.log(z_full), ease_io(x_zoom)))
    k = (z - zb) / (z_full - zb)
    scr_c = np.array([SCR_W / 2, SCR_OFF + IG_VIEW_CY])
    Hs = cv2.getPerspectiveTransform(np.float32([[0, 0], [SCR_W, 0], [SCR_W, SCR_H], [0, SCR_H]]), np.float32(q))
    full_c = xform(Hs, [scr_c])[0]
    cx = lerp(base_c[0], full_c[0], k) + wx / max(z, 1e-3) * 0.5; cy = lerp(base_c[1], full_c[1], k) + wy / max(z, 1e-3) * 0.5
    M = cam_matrix(cx, cy, z, wr * (1 - k)) if k > 0.02 else cam_clamped(PHONE, cx, cy, z, wr)
    fr = render_still(PHONE, M)
    qf = xform(M, q)
    top = H / 2 - (SCR_OFF + IG_VIEW_CY)
    rect = np.float64([[0, top], [W, top], [W, top + SCR_H], [0, top + SCR_H]])
    st = ease_io(lin(x_zoom, 0.55, 1.0)); qf = qf * (1 - st) + rect * st
    scr = phone_screen(ig_img, on)
    if st > 0.999:
        fr = cv2.warpPerspective(scr, cv2.getPerspectiveTransform(np.float32([[0, 0], [SCR_W, 0], [SCR_W, SCR_H], [0, SCR_H]]), np.float32(qf)), (W, H))
    else:
        a = cv2.warpPerspective(A_PHONE, M, (W, H), flags=cv2.INTER_LINEAR)
        if st > 0:  # morph: blend keyed alpha toward the full rectangle
            a = a * (1 - st) + st
        Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [SCR_W, 0], [SCR_W, SCR_H], [0, SCR_H]]), np.float32(qf))
        wp = cv2.warpPerspective(scr, Hm, (W, H), flags=cv2.INTER_LINEAR)
        a = a[..., None]; fr = (wp * a + fr * (1 - a)).astype(np.uint8)
    return fr, M

# ---- vinyl: clip fills the whole picture disc, Pauper D logo on the label
LAB_R = 0.17 * V_R
LABEL_D = int(LAB_R * 2); LABEL = circle_logo(LABEL_D)
_sh, _sw = VINYL.shape[:2]
yy, xx = np.mgrid[0:_sh, 0:_sw].astype(np.float32)
RR = np.hypot(xx - V_C[0], yy - V_C[1]); TH = np.arctan2(yy - V_C[1], xx - V_C[0])
GROOVE = (0.5 + 0.5 * np.sin(RR * 1.9)).astype(np.float32)
DISC_A = np.clip((V_R - 3 - RR) / 3, 0, 1).astype(np.float32) * np.maximum(A_VINYL, (RR < 0.30 * V_R).astype(np.float32))
ARC = CFG.get("arc_subs", [])
HIC = {"red": (236, 50, 44), "yellow": (250, 200, 40)}
_glyph = {}
def glyph(c, size, col):
    k = (c, size, col)
    if k not in _glyph:
        f = font("Black", size); w = int(f.getlength(c)) + size; h = int(size * 1.9)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((w / 2, h / 2), c, font=f, fill=col + (255,), anchor="mm", stroke_width=max(4, size // 10), stroke_fill=(10, 10, 10, 255))
        _glyph[k] = (im, f.getlength(c))
    return _glyph[k]
def arc_text(pil, t):
    act = [a for a in ARC if a[0] <= t < a[1]]
    if not act: return
    t0, t1, text, hi, col = act[-1]
    alpha = clamp((t - t0) / 0.10) * clamp((t1 - t) / 0.10)
    if alpha <= 0: return
    r = V_R * 0.80; size = int(V_R * 0.115)
    f = font("Black", size); sp = 0.04 * size
    while True:
        f = font("Black", size); tot = sum(f.getlength(c) for c in text) + sp * (len(text) - 1)
        if tot <= r * math.pi * 1.02 or size < 40: break
        size -= 2; sp = 0.04 * size
    span = tot / r; th = math.pi / 2 + span / 2; words = text.split(" "); wi = 0; inword = False
    lay = Image.new("RGBA", pil.size, (0, 0, 0, 0))
    for c in text:
        if c == " ": wi += 1
        w = words[wi].strip("!?,.").upper() if wi < len(words) else ""
        cc = HIC.get(col, (250, 200, 40)) if hi and w == hi.upper() and c != " " else (255, 255, 255)
        g, adv = glyph(c, size, cc)
        a = th - (adv / 2) / r
        gr = g.rotate(-math.degrees(a - math.pi / 2), resample=Image.BICUBIC, expand=True)
        px = V_C[0] + r * math.cos(a); py = V_C[1] + r * math.sin(a)
        lay.alpha_composite(gr, (int(px - gr.width / 2), int(py - gr.height / 2)))
        th -= (adv + sp) / r
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    pil.alpha_composite(lay)

def vinyl_still(t, video):
    d = int(2 * V_R); x0, y0 = int(V_C[0] - V_R), int(V_C[1] - V_R)
    v = cv2.resize(crop_aspect(video, 1.08), (d, d), interpolation=cv2.INTER_AREA).astype(np.float32)  # slight squeeze keeps more of each lyric line
    canvas = VINYL.astype(np.float32).copy()
    sub = canvas[y0:y0 + d, x0:x0 + d]
    m = DISC_A[y0:y0 + d, x0:x0 + d, None]; g = GROOVE[y0:y0 + d, x0:x0 + d, None]; th = TH[y0:y0 + d, x0:x0 + d, None]
    sheen = (np.cos(2 * (th - t * 1.2)) ** 8) * 0.18
    disc = v * (0.88 + 0.08 * g) + 255 * sheen
    sub[:] = sub * (1 - m) + disc * m
    out = np.clip(canvas, 0, 255).astype(np.uint8)
    lab = LABEL.rotate(-math.degrees(t * 0.35), resample=Image.BICUBIC)
    pil = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    pil.paste(lab, (int(V_C[0] - LABEL_D / 2), int(V_C[1] - LABEL_D / 2)), lab)
    dd = ImageDraw.Draw(pil); dd.ellipse((V_C[0] - 12, V_C[1] - 12, V_C[0] + 12, V_C[1] + 12), fill=(200, 200, 205), outline=(90, 90, 95), width=3)
    pil = pil.convert("RGBA"); arc_text(pil, t)
    return cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)

# ---- end card
def rot3d_quad(cx, cy, size, rx, ry, rz=0.0, zdist=2.2, scale=1.0):
    s = size / 2
    P = np.array([[-s, -s, 0], [s, -s, 0], [s, s, 0], [-s, s, 0]], np.float64)
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    P = P @ (Ry @ Rx).T
    f = zdist * size
    return np.float64([(cx + scale * p[0] * f / (f + p[2]), cy + scale * p[1] * f / (f + p[2])) for p in P])

EC = dict(cov=600, cov_y=700, t1=1140, t2=1232, pill=1395, arrow=1520, fs=100, al=140) if FMT == "916" else \
     dict(cov=430, cov_y=300, t1=585, t2=655, pill=775, arrow=850, fs=80, al=100)

def rot_m(rx, ry):
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    return Ry @ Rx
def proj(P, cx, cy, R, f):
    Q = np.float64(P) @ R.T
    return np.float64([(cx + q[0] * f / (f + q[2]), cy + q[1] * f / (f + q[2])) for q in Q])

def paste_rgba(frame, rgba, quad):
    h, w = rgba.shape[:2]
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(quad))
    c = cv2.warpPerspective(rgba[..., :3], Hm, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)
    a = cv2.warpPerspective(rgba[..., 3], Hm, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    return (c * a + frame * (1 - a)).astype(np.uint8)

def make_disc(D=1000):
    yy, xx = np.mgrid[0:D, 0:D].astype(np.float32); r = np.hypot(xx - D / 2, yy - D / 2) / (D / 2)
    th = np.arctan2(yy - D / 2, xx - D / 2)
    v = 14 + 10 * (0.5 + 0.5 * np.sin(r * 260)) * (r > 0.38)            # grooves
    v = v + 70 * np.cos(2 * th - 0.6) ** 16 * (r > 0.36)                 # light streak
    img = np.dstack([v, v, v]).clip(0, 255).astype(np.uint8)
    a = (np.clip((1 - r) * D / 2, 0, 1) * 255).astype(np.uint8)
    rgba = np.dstack([img, a])
    lab = circle_logo(int(D * 0.36)).convert("RGBA"); pil = Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA))
    pil.alpha_composite(lab, (int(D / 2 - D * 0.18), int(D / 2 - D * 0.18)))
    ImageDraw.Draw(pil).ellipse((D / 2 - 9, D / 2 - 9, D / 2 + 9, D / 2 + 9), fill=(20, 20, 20, 255))
    return pil
DISC = make_disc()
EDGE_COL = COVER[:, -40:].reshape(-1, 3).mean(0) * 0.85

def layer_alpha(lay, a):
    if a >= 1: return lay
    al = lay.getchannel("A").point(lambda v: int(v * a)); lay.putalpha(al); return lay

def spotify_icon(d, cx, cy, r, bg=(16, 16, 16), fg=(30, 215, 96)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=bg)
    for w_, dy, wd in [(1.24, -0.36, 0.17), (1.0, 0.02, 0.14), (0.76, 0.36, 0.12)]:
        rw = r * w_ / 2
        d.arc((cx - rw, cy + dy * r - rw * 0.55 + 0.25 * r, cx + rw, cy + dy * r + rw * 0.55 + 0.25 * r), 200, 340, fill=fg, width=max(3, int(wd * r)))

def button3d(pil, cx, cy, bw, bh, a, press=0.0):
    depth = int(round((14 - 9 * press) * bh / 118)); cy = cy + (14 - depth) * 0.5
    lay = Image.new("RGBA", pil.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", pil.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((cx - bw / 2 + 6, cy - bh / 2 + depth + 14, cx + bw / 2 + 6, cy + bh / 2 + depth + 18), bh / 2, fill=(0, 0, 0, 160))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(lay)
    for k in range(depth, 0, -1): d.rounded_rectangle((cx - bw / 2, cy - bh / 2 + k, cx + bw / 2, cy + bh / 2 + k), bh / 2, fill=(12, 118, 50, 255))
    face = np.zeros((int(bh), int(bw), 4), np.uint8); yy = np.linspace(0, 1, int(bh))[:, None]
    face[..., 0] = (70 - 46 * yy).astype(np.uint8); face[..., 1] = (238 - 30 * yy).astype(np.uint8); face[..., 2] = (126 - 38 * yy).astype(np.uint8); face[..., 3] = 255
    fm = Image.new("L", (int(bw), int(bh)), 0); ImageDraw.Draw(fm).rounded_rectangle((0, 0, int(bw) - 1, int(bh) - 1), bh / 2, fill=255)
    fi = Image.fromarray(face, "RGBA"); fi.putalpha(fm); lay.alpha_composite(fi, (int(cx - bw / 2), int(cy - bh / 2)))
    hl = Image.new("RGBA", pil.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).rounded_rectangle((cx - bw / 2 + bh * 0.3, cy - bh / 2 + 5, cx + bw / 2 - bh * 0.3, cy - bh / 2 + bh * 0.26), bh * 0.13, fill=(255, 255, 255, 55)); lay.alpha_composite(hl.filter(ImageFilter.GaussianBlur(2)))
    f = font("Bold", int(bh * 0.42)); lab = "Listen on Spotify"; tw = f.getlength(lab); ir = bh * 0.27
    x0 = cx - (2 * ir + bh * 0.16 + tw) / 2
    spotify_icon(d, x0 + ir, cy, ir)
    d.text((x0 + 2 * ir + bh * 0.16, cy), lab, font=f, fill=(10, 10, 10, 255), anchor="lm")
    pil.alpha_composite(layer_alpha(lay, a))

def arrow3d(pil, cx, y0, L, a):
    lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hw = L * 0.30; sw = L * 0.06
    def shape(dx, dy): return [(cx - sw + dx, y0 + dy), (cx + sw + dx, y0 + dy), (cx + sw + dx, y0 + L * 0.62 + dy), (cx + hw + dx, y0 + L * 0.62 + dy), (cx + dx, y0 + L + dy), (cx - hw + dx, y0 + L * 0.62 + dy), (cx - sw + dx, y0 + L * 0.62 + dy)]
    sh = Image.new("RGBA", pil.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon(shape(8, 16), fill=(0, 0, 0, 150)); lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    for k in range(7, 0, -1): d.polygon(shape(k * 0.5, k), fill=(150, 140, 130, 255))
    d.polygon(shape(0, 0), fill=(255, 255, 255, 255))
    pil.alpha_composite(layer_alpha(lay, a))

def end_overlay(fr, t):
    pil = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    a1 = ease_out(lin(t, 0.55, 0.95)); a2 = ease_out(lin(t, 0.75, 1.15)); a3 = ease_out(lin(t, 1.0, 1.35))
    if a1 > 0:
        dy = 30 * (1 - a1)
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0))
        text3d(lay, (W // 2, EC["t1"] + dy), "PAUPER D", font("Black", 44 if FMT == "916" else 36), (255, 206, 92), 0.22, depth=4, side=(120, 70, 10))
        text3d(lay, (W // 2, EC["t2"] + dy), "Red Gold Rise", font("ExtraBold", EC["fs"]), (255, 255, 255), 0.0, depth=12 if FMT == "916" else 9, side=(120, 22, 26))
        pil.alpha_composite(layer_alpha(lay, a1))
    if a2 > 0:
        bs = 0.6 + 0.4 * ease_out_back(lin(t, 0.75, 1.15)); sc = 1.0 if FMT == "916" else 0.8
        press = math.sin(math.pi * lin(t, 2.05, 2.35)) if t > 2.0 else 0.0
        button3d(pil, W / 2, EC["pill"], 620 * bs * sc, 120 * bs * sc, a2, press)
    if a3 > 0:
        bounce = 18 * abs(math.sin((t - 1.0) * 4.2))
        arrow3d(pil, W / 2, EC["arrow"] + bounce, EC["al"], a3)
    return cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)

def end_card(fr, M, te):
    k = ease_io(lin(te, 0.0, 0.6))
    bg = cv2.GaussianBlur(fr, (0, 0), 1 + 14 * k)
    bg = (bg.astype(np.float32) * (1 - 0.5 * k)).astype(np.uint8)
    qf = xform(M, Q_PHONE); sc0 = (qf[:, 0].max() - qf[:, 0].min())
    p = ease_out(lin(te, 0.05, 0.85)); sl = ease_out(lin(te, 0.55, 1.25))
    size = lerp(sc0 * 0.9, EC["cov"], p); s2 = size / 2
    cx = lerp(qf[:, 0].mean(), W / 2 - 0.14 * size * sl, p); cy = lerp(qf[:, 1].mean(), EC["cov_y"], p)
    rx = 0.22 * p + 0.06 * math.sin(te * 1.3) * p + 0.25 * math.sin(p * math.pi) * 0.6
    ry = 0.50 * p + 0.12 * math.sin(te * 1.05 + 0.4) * p - 0.45 * math.sin(p * math.pi) * 0.6
    R = rot_m(rx, ry); f = 1.9 * size; dep = 0.06 * size
    F = proj([[-s2, -s2, 0], [s2, -s2, 0], [s2, s2, 0], [-s2, s2, 0]], cx, cy, R, f)
    B = proj([[-s2, -s2, dep], [s2, -s2, dep], [s2, s2, dep], [-s2, s2, dep]], cx, cy, R, f)
    rd = s2 * 0.94; ox = 0.30 * size * sl; zd = dep * 0.5
    Dq = proj([[ox - rd, -rd, zd], [ox + rd, -rd, zd], [ox + rd, rd, zd], [ox - rd, rd, zd]], cx, cy, R, f)
    # shadow of sleeve + disc
    sh = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(sh, (F + [22, 40]).astype(np.int32), 255)
    if sl > 0: cv2.fillConvexPoly(sh, cv2.convexHull((Dq + [22, 40]).astype(np.int32)), 255)
    sh = cv2.GaussianBlur(sh, (0, 0), 30).astype(np.float32)[..., None] / 255 * 0.65 * p
    out = (bg * (1 - sh)).astype(np.uint8)
    if sl > 0:
        disc = np.array(DISC.rotate(-math.degrees(te * 1.6), resample=Image.BICUBIC))
        out = paste_rgba(out, cv2.cvtColor(disc, cv2.COLOR_RGBA2BGRA), Dq)
    # sleeve thickness: side faces, darker than the front
    ec = np.float32(EDGE_COL)
    faces = [(0, 1, 1.0), (1, 2, 0.62), (2, 3, 0.45), (3, 0, 0.75)]
    for i, j, kf in faces:
        col = tuple(float(c) for c in ec * kf)
        poly = np.int32([F[i], F[j], B[j], B[i]])
        cv2.fillConvexPoly(out, cv2.convexHull(poly), col, lineType=cv2.LINE_AA)
    cov = COVER.copy().astype(np.float32)
    yy = np.linspace(0, 1, cov.shape[0])[:, None, None]; cov = cov * (1.06 - 0.16 * yy)   # top-lit
    out = paste_quad(out, np.clip(cov, 0, 255).astype(np.uint8), F, mask_round=10)
    return end_overlay(out, te)

# ================================================================= timeline driven by config
# CFG["scenes"]: list of [kind, t0, t1] ; kinds: phone_open, ig, bill, bus, vinyl, phone_end ; CFG["t_end"], CFG["t_like"]
BASE = {"916": {"bill": (864, 1450, 1.03), "bus": (850, 1480, 1.18), "vinyl": (864, 1536, 1.0), "phone": (869, 1548, 1.0), "phone2": (869, 1545, 1.42)},
        "11":  {"bill": (880, 1000, 1.0), "bus": (840, 1260, 1.05), "vinyl": (790, 1493, 1.0), "phone": (869, 1600, 1.0), "phone2": (869, 1545, 1.25)}}[FMT]
T_END = CFG["t_end"]; T_LIKE = CFG.get("t_like", -1)

def scene_cam_x(t, t0, t1, rin=0.85, pin=0.33, first=False, last=False):
    x = 1.0 if first else ease_out(lin(t, t0, t0 + rin))
    xin = 0.0 if last else ease_in(lin(t, t1 - pin, t1))
    return x * (1 - xin)

def frame_at(n):
    t = n / FPS
    v = clip(n)
    like_t = t - T_LIKE if T_LIKE >= 0 and t >= T_LIKE else None
    for i, (kind, t0, t1) in enumerate(CFG["scenes"]):
        if not (t0 <= t < t1 or i == len(CFG["scenes"]) - 1): continue
        last = i == len(CFG["scenes"]) - 1
        if kind == "phone_open":   # wide hand-held phone, screen turns on, push into IG
            on = ease_out(lin(t, t0 + 0.30, t0 + 0.48))
            x = ease_in(lin(t, t0 + 0.55, t1)) ** 0.8
            pull = ease_io(lin(t, t0, t0 + 0.55))
            bc = BASE["phone"]
            fr, _ = phone_scene(t, bc[2] + 0.10 * pull, (bc[0], bc[1] - 100 * pull), x, ig_frame(v, like_t), on)
            return fr
        if kind == "ig":
            ig = ig_frame(v, like_t)
            x = ease_in(lin(t, t1 - 0.33, t1))
            z = 1 + 0.03 * lin(t, t0, t1 - 0.33)
            z = z + x * (max(W / W_IG, H / VID_H) - z) if not last else z
            cy = lerp(IG_VIEW_CY, VID_Y + VID_H / 2, x)
            M = cam_matrix(W_IG / 2, cy, z)
            return cv2.warpPerspective(ig, M, (W, H), flags=cv2.INTER_LINEAR)
        if kind in ("bill", "bus"):
            still, A, q = (BILL, A_BILL, Q_BILL) if kind == "bill" else (BUS, A_BUS, Q_BUS)
            bc = BASE[kind]; drift = 1.0 + 0.06 * lin(t, t0, t1)
            xx = scene_cam_x(t, t0, t1, last=last)
            M = reveal_cam(still, subquad(q, *FOCUS[kind]), bc[0], bc[1], bc[2] * drift, xx)
            fr = render_still(still, M); qf = xform(M, q)
            content = bill_content(n) if kind == "bill" else bus_content(n, t)
            fr = paste_keyed(fr, A, M, content, qf)
            return fr
        if kind == "vinyl":
            still = vinyl_still(t, v)
            bc = BASE["vinyl"]; drift = 1.0 + 0.05 * lin(t, t0, t1)
            xx = scene_cam_x(t, t0, t1, rin=0.9, pin=0.32, last=last)
            r = V_R * 0.72
            quad = np.float64([[V_C[0] - r, V_C[1] - r], [V_C[0] + r, V_C[1] - r], [V_C[0] + r, V_C[1] + r], [V_C[0] - r, V_C[1] + r]])
            M = reveal_cam(still, quad, bc[0], bc[1], bc[2] * drift, xx)
            return render_still(still, M)
        if kind == "phone_end":
            x = ease_out(lin(t, t0, t0 + 0.85))
            bc = BASE["phone2"]
            fr, M = phone_scene(t, bc[2], (bc[0], bc[1]), 1 - x, ig_frame(v, 1.0), 1.0)
            te = t - T_END
            return fr if te < 0 else end_card(fr, M, te)
    raise RuntimeError(t)

if __name__ == "__main__":
    frames = ONLY if ONLY else range(N)
    for n in frames:
        cv2.imwrite(f"{OUTDIR}/{n + 1:04d}.jpg", frame_at(n), [cv2.IMWRITE_JPEG_QUALITY, 94])
        if n % 50 == 0: print(n, flush=True)
