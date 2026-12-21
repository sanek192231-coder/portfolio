"""Pauper D – Red Gold Rise · 30 s 9:16 teaser (V2 cut) – full composition.
phone (pick-up, screen on) -> Instagram post -> billboard -> bus stop -> vinyl -> phone closer -> 3D end card.
Audio = V2 cut (exact clip sync). Clip subtitles removed (inpainted) and re-set in the 9:16 safe zone."""
import cv2, numpy as np, json, math, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/tmp/claude-0/s/921603813878/scratchpad"
W, H, FPS, N = 1080, 1920, 30, 900
CLIPDIR = sys.argv[1] if len(sys.argv) > 1 else f"{S}/v2f"
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else f"{S}/out916"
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
        if not os.path.exists(p): p = f"{S}/v2f/{n + 1:04d}.jpg"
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

# ---------------------------------------------------------------- scenes (2x upscaled stills, 1728x3072)
def load(n): return grade_scene(cv2.imread(f"{S}/scenes/{n}_2x.png"))
PHONE, BILL, BUS, VINYL = load("phone"), load("billboard"), load("busstop"), load("vinyl")
Q_PHONE = np.float64([[495, 711], [1232, 697], [1266, 2300], [531, 2318]])
Q_BILL = np.float64([[261, 371], [1561, 507], [1561, 1076], [261, 993]])
Q_BUS = np.float64([[628, 718], [1306, 720], [1306, 2071], [627, 2079]])
V_C, V_R, V_LABEL = np.float64([846, 1506]), 762.0, 212.0
ARM = np.int32([(1740, 960), (1690, 960), (1670, 1140), (1644, 1340), (1616, 1520), (1580, 1660), (1490, 1724), (1410, 1784),
                (1230, 1900), (1216, 1960), (1280, 2036), (1400, 2000), (1460, 1940), (1520, 1820), (1600, 1724), (1656, 1620),
                (1690, 1460), (1720, 1240), (1750, 1060)])
BASE_S = W / 1728  # still -> frame at full fit

# ---------------------------------------------------------------- Instagram UI
SCR_W, SCR_H, SCR_OFF = 1080, 2360, 220     # phone screen render; IG layout (1080x1920) sits at y=220
VID_Y, VID_H = 170, 1350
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

def ig_static():
    """IG chrome without video (RGBA 1080x1920), drawn once per like-state"""
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    d.ellipse((36, 52, 124, 140), outline=(225, 48, 108), width=5)
    img.paste(AVATAR, (41, 57), AVATAR)
    d.text((146, 70), "pauperd", font=font("SemiBold", 34), fill="white")
    d.text((146, 112), "Pauper D · Red Gold Rise", font=font("Regular", 26), fill=(175, 175, 175))
    for i in range(3): d.ellipse((1000 + i * 18, 94, 1010 + i * 18, 104), fill="white")
    return img

IG_BASE = ig_static()
def ig_frame(video, t_like, likes0=24812):
    img = IG_BASE.copy(); d = ImageDraw.Draw(img)
    v = fit_full(video, W, VID_H)
    img.paste(Image.fromarray(cv2.cvtColor(v, cv2.COLOR_BGR2RGB)), (0, VID_Y))
    liked = t_like is not None and t_like >= 0
    y = 1600
    sc = 1.0 + (0.35 * math.sin(clamp(t_like / 0.35) * math.pi) if liked else 0)
    hp = heart_pts(70, y, 62 * sc)
    if liked: d.polygon(hp, fill=(255, 48, 64))
    else: d.line(hp + [hp[0]], fill="white", width=5, joint="curve")
    d.ellipse((140, y - 30, 204, y + 30), outline="white", width=5); d.polygon([(146, y + 18), (138, y + 36), (162, y + 26)], fill="white")
    p = [(240, y - 28), (304, y - 28), (262, y + 32), (258, y - 2)]
    d.line(p + [p[0]], fill="white", width=5, joint="curve"); d.line([(258, y - 2), (304, y - 28)], fill="white", width=5)
    b = [(990, y - 32), (1030, y - 32), (1030, y + 32), (1010, y + 14), (990, y + 32)]
    d.line(b + [b[0]], fill="white", width=5, joint="curve")
    d.text((40, 1662), f"{likes0 + (1 if liked else 0):,} likes", font=font("SemiBold", 30), fill="white")
    d.text((40, 1710), "pauperd", font=font("SemiBold", 30), fill="white")
    d.text((180, 1710), "Red Gold Rise — out now on Spotify", font=font("Regular", 30), fill=(230, 230, 230))
    d.text((40, 1758), "View all 1,204 comments", font=font("Regular", 28), fill=(150, 150, 150))
    out = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    if liked and t_like < 0.9:  # big heart burst over the video
        a = math.sin(clamp(t_like / 0.9) * math.pi); s = 150 + 90 * ease_out_back(t_like / 0.3)
        ov = Image.new("L", (W, H), 0); ImageDraw.Draw(ov).polygon(heart_pts(540, VID_Y + VID_H / 2, s), fill=int(235 * a))
        m = np.array(ov).astype(np.float32)[..., None] / 255
        out = (out * (1 - m) + np.array([255, 255, 255]) * m).astype(np.uint8)
    return out

def phone_screen(ig, on=1.0):
    """full phone screen (1080x2360): status bar + IG layout + nav bar; on<1 fades from black"""
    scr = np.zeros((SCR_H, SCR_W, 3), np.uint8)
    scr[SCR_OFF:SCR_OFF + H] = ig
    pil = Image.fromarray(cv2.cvtColor(scr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    d.text((90, 92), "9:41", font=font("SemiBold", 44), fill="white", anchor="lm")
    d.rounded_rectangle((900, 78, 968, 108), 8, outline="white", width=3); d.rectangle((906, 84, 950, 102), fill="white")
    for i in range(4): d.rectangle((820 + i * 16, 104 - i * 8 - 8, 830 + i * 16, 104), fill="white")
    d.text((60, 170), "Home", font=font("Bold", 50), fill="white", anchor="lm")
    yb = SCR_H - 150
    for i, x in enumerate([108, 324, 540, 756, 972]):
        if i == 0: d.polygon([(x - 34, yb + 4), (x, yb - 30), (x + 34, yb + 4), (x + 26, yb + 4), (x + 26, yb + 34), (x - 26, yb + 34), (x - 26, yb + 4)], fill="white")
        elif i == 1: d.ellipse((x - 26, yb - 26, x + 20, yb + 20), outline="white", width=5); d.line([(x + 14, yb + 14), (x + 32, yb + 32)], fill="white", width=6)
        elif i == 2: d.rounded_rectangle((x - 32, yb - 32, x + 32, yb + 32), 14, outline="white", width=5); d.line([(x, yb - 16), (x, yb + 16)], fill="white", width=5); d.line([(x - 16, yb), (x + 16, yb)], fill="white", width=5)
        elif i == 3: d.rounded_rectangle((x - 32, yb - 32, x + 32, yb + 32), 14, outline="white", width=5); d.polygon([(x - 8, yb - 12), (x + 14, yb), (x - 8, yb + 12)], fill="white")
        else: pil.paste(circle_logo(64), (x - 32, yb - 32), circle_logo(64))
    d.rounded_rectangle((SCR_W // 2 - 140, SCR_H - 40, SCR_W // 2 + 140, SCR_H - 30), 5, fill="white")
    out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    if on < 1: out = (out.astype(np.float32) * on).astype(np.uint8)
    return out

# ---------------------------------------------------------------- subtitles (safe zone, lower-centre)
SUBS = json.load(open(f"{S}/subs.json"))  # [{t0,t1,text,hi}]
SUB_Y = 1400
HI = {"red": (232, 52, 48), "yellow": (255, 200, 40)}
def draw_subs(frame, t):
    act = [s for s in SUBS if s["t0"] <= t < s["t1"]]
    if not act or t >= 27.0: return frame
    s = act[-1]; age = t - s["t0"]; rem = s["t1"] - t
    a = clamp(age / 0.08) * clamp(rem / 0.10)
    sc = 0.86 + 0.14 * ease_out_back(age / 0.16)
    words = s["text"].split(); hi = s.get("hi", ""); hic = HI.get(s.get("col", "yellow"))
    size = 72
    while True:
        f = font("Black", size); sp = size * 0.28
        ws = [f.getlength(w) for w in words]; tw = sum(ws) + sp * (len(words) - 1)
        if tw <= 960 or size <= 44: break
        size -= 2
    pad = 40; Wc, Hc = int(tw + 2 * pad), int(size * 1.6 + 2 * pad)
    lay = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x = pad; yb = Hc / 2
    for w, wl in zip(words, ws):
        col = hic if hi and w.strip("!,.?").upper() == hi.upper() else (255, 255, 255)
        d.text((x, yb), w, font=f, fill=col + (255,), anchor="lm", stroke_width=max(5, size // 11), stroke_fill=(10, 10, 10, 255))
        x += wl + sp
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.55))
    lay = Image.alpha_composite(sh, lay)
    if sc != 1: lay = lay.resize((max(1, int(Wc * sc)), max(1, int(Hc * sc))), Image.LANCZOS)
    arr = np.array(lay).astype(np.float32); al = arr[..., 3:4] / 255 * a
    x0 = int(W / 2 - arr.shape[1] / 2); y0 = int(SUB_Y - arr.shape[0] / 2)
    fr = frame.astype(np.float32); hh, ww = arr.shape[:2]
    xa, ya = max(0, x0), max(0, y0); xb, yb2 = min(W, x0 + ww), min(H, y0 + hh)
    reg = fr[ya:yb2, xa:xb]; sub = arr[ya - y0:yb2 - y0, xa - x0:xb - x0]; aa = al[ya - y0:yb2 - y0, xa - x0:xb - x0]
    reg[:] = reg * (1 - aa) + sub[..., 2::-1] * aa
    return fr.astype(np.uint8)

# ---------------------------------------------------------------- timeline (seconds, V2 audio timeline)
T_ON, T_ZIN0, T_ZIN1 = 0.30, 0.55, 1.75       # screen on, zoom into the phone
T_LIKE = 4.05                                  # like on the drop
T_B0 = 8.233                                   # cut to Golden Gate -> billboard reveal
T_B_IN0, T_B_IN1 = 10.62, 11.0                 # push into billboard (exhaust smoke)
T_BUS0 = 11.0                                  # bus stop reveal from the white smoke
T_BUS_IN0, T_BUS_IN1 = 17.50, 17.867           # push into bus-stop screen
T_V0 = 17.867                                  # vinyl reveal (fans at KEEP ON GO RISE)
T_V_IN0, T_V_IN1 = 23.78, 24.10                # push into the record (white flash in clip)
T_P2 = 24.10                                   # phone, closer
T_END = 27.0                                   # 3D end card

def reveal_cam(still, quad, base_cx, base_cy, base_z, x, cover=1.0):
    """camera that interpolates from 'screen fills the frame' (x=0) to base framing (x=1)"""
    qc = quad.mean(0); qw = np.linalg.norm(quad[1] - quad[0]); qh = np.linalg.norm(quad[3] - quad[0])
    z_full = max(W / qw, H / qh) * cover
    z_base = BASE_S * base_z
    z = math.exp(lerp(math.log(z_full), math.log(z_base), x))
    k = (z - z_full) / (z_base - z_full) if z_base != z_full else 1
    cx = lerp(qc[0], base_cx, k); cy = lerp(qc[1], base_cy, k)
    return cam_matrix(cx, cy, z)

def scene_frame(still, quad, content, base_cx, base_cy, base_z, x, extra=None, round_r=0):
    M = reveal_cam(still, quad, base_cx, base_cy, base_z, x)
    fr = render_still(still, M)
    if extra: fr = extra(fr, M)
    return paste_quad(fr, content, xform(M, quad), mask_round=round_r)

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

def wobble(t, amp=1.0):
    return (amp * (3.0 * math.sin(t * 1.7) + 1.5 * math.sin(t * 3.1 + 1)), amp * (2.5 * math.sin(t * 1.3 + 2) + 1.2 * math.sin(t * 2.7)),
            amp * 0.0025 * math.sin(t * 1.1 + 0.5))

def phone_scene(t, n, base_z, base_c, x_zoom, ig_img, on, rot_extra=0.0):
    """phone still with handheld motion. x_zoom: 0 = base framing, 1 = IG layout fills the frame"""
    wx, wy, wr = wobble(t, 1 - x_zoom)
    # target camera where the screen's IG region fills the frame exactly
    q = Q_PHONE; qw = np.linalg.norm(q[1] - q[0])
    z_full = W / qw * (SCR_W / SCR_W)
    zb = BASE_S * base_z
    z = math.exp(lerp(math.log(zb), math.log(z_full), ease_io(x_zoom)))
    k = (z - zb) / (z_full - zb)
    # screen point that should land at frame centre when full: IG layout centre
    scr_c = np.array([SCR_W / 2, SCR_OFF + H / 2])
    Hs = cv2.getPerspectiveTransform(np.float32([[0, 0], [SCR_W, 0], [SCR_W, SCR_H], [0, SCR_H]]), np.float32(q))
    full_c = xform(Hs, [scr_c])[0]
    cx = lerp(base_c[0], full_c[0], k) + wx / max(z, 1e-3) * 0.5; cy = lerp(base_c[1], full_c[1], k) + wy / max(z, 1e-3) * 0.5
    M = cam_matrix(cx, cy, z, wr * (1 - k) + rot_extra * (1 - k))
    fr = render_still(PHONE, M)
    qf = xform(M, q)
    # as we arrive, straighten the screen into an exact rectangle (IG fills frame)
    rect = np.float64([[0, -SCR_OFF], [W, -SCR_OFF], [W, SCR_H - SCR_OFF], [0, SCR_H - SCR_OFF]])
    st = ease_io(lin(x_zoom, 0.55, 1.0)); qf = qf * (1 - st) + rect * st
    scr = phone_screen(ig_img, on)
    fr = paste_quad(fr, scr, qf, mask_round=125)
    if on > 0 and x_zoom < 0.9: fr = screen_sheen(fr, qf, t, 0.05)
    return fr, M

# ---------------------------------------------------------------- vinyl disc
LABEL_D = int(V_LABEL * 2)
LABEL = circle_logo(LABEL_D)
yy, xx = np.mgrid[0:3072, 0:1728].astype(np.float32)
RR = np.hypot(xx - V_C[0], yy - V_C[1]); TH = np.arctan2(yy - V_C[1], xx - V_C[0])
DISC_M = ((RR < V_R - 6) & (RR > V_LABEL + 2)).astype(np.float32)
ARM_M = np.zeros((3072, 1728), np.uint8); cv2.fillPoly(ARM_M, [ARM], 255); ARM_M = cv2.GaussianBlur(ARM_M, (9, 9), 0).astype(np.float32) / 255
DISC_M = cv2.GaussianBlur(DISC_M, (5, 5), 0) * (1 - ARM_M)
GROOVE = (0.5 + 0.5 * np.sin(RR * 1.9)).astype(np.float32)
def vinyl_still(t, video):
    """vinyl scene still (1728x3072) with clip on the record, grooves + rotating sheen, logo label"""
    d = int(2 * V_R); v = fit_full(video, d, d, y0=int(d * 0.47), fw=int(d * 0.735), x0=int(d * 0.072)).astype(np.float32)  # lyrics clear of the label
    canvas = VINYL.astype(np.float32).copy()
    x0, y0 = int(V_C[0] - V_R), int(V_C[1] - V_R)
    sub = canvas[y0:y0 + d, x0:x0 + d]
    m = DISC_M[y0:y0 + d, x0:x0 + d, None]; g = GROOVE[y0:y0 + d, x0:x0 + d, None]
    th = TH[y0:y0 + d, x0:x0 + d, None]
    ang = t * 1.2
    sheen = (np.cos(2 * (th - ang)) ** 8) * 0.22
    disc = v * (0.86 + 0.10 * g) + 255 * sheen
    disc = disc * 0.95 + 6
    sub[:] = sub * (1 - m) + disc * m
    out = np.clip(canvas, 0, 255).astype(np.uint8)
    # label (logo) rotating slowly, spindle on top
    lab = LABEL.rotate(-math.degrees((t - 20.8) * 0.30), resample=Image.BICUBIC)
    pil = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    pil.paste(lab, (int(V_C[0] - LABEL_D / 2), int(V_C[1] - LABEL_D / 2)), lab)
    dd = ImageDraw.Draw(pil); dd.ellipse((V_C[0] - 14, V_C[1] - 14, V_C[0] + 14, V_C[1] + 14), fill=(190, 190, 195), outline=(90, 90, 95), width=3)
    out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # tone-arm back on top (from the original photo)
    a = ARM_M[..., None]
    return (out * (1 - a) + VINYL * a).astype(np.uint8)

# ---------------------------------------------------------------- 3D end card
COVER = cv2.imread(f"{S}/edit/f0.png")[0:1080, 390:1530]; COVER = cv2.resize(COVER, (1000, 1000), interpolation=cv2.INTER_AREA)
def rot3d_quad(cx, cy, size, rx, ry, rz=0.0, zdist=2.2, scale=1.0):
    """project a square (size px) rotated by rx,ry (radians) with simple perspective; returns TL,TR,BR,BL"""
    s = size / 2
    P = np.array([[-s, -s, 0], [s, -s, 0], [s, s, 0], [-s, s, 0]], np.float64)
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    P = P @ (Rz @ Ry @ Rx).T
    f = zdist * size
    out = [(cx + scale * p[0] * f / (f + p[2]), cy + scale * p[1] * f / (f + p[2])) for p in P]
    return np.float64(out)

def end_overlay(fr, t):
    """t = seconds since T_END"""
    pil = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert("RGBA"); d = ImageDraw.Draw(pil)
    a1 = ease_out(lin(t, 0.55, 0.95)); a2 = ease_out(lin(t, 0.75, 1.15)); a3 = ease_out(lin(t, 1.0, 1.35))
    def txt(y, s, f, col, a, dy=30):
        if a <= 0: return
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((W // 2, y + dy * (1 - a)), s, font=f, fill=col + (int(255 * a),), anchor="mm")
        pil.alpha_composite(lay)
    txt(1225, "PAUPER D", font("SemiBold", 44), (255, 214, 120), a1)
    txt(1310, "Red Gold Rise", font("ExtraBold", 104), (255, 255, 255), a1)
    if a2 > 0:
        bs = 0.6 + 0.4 * ease_out_back(lin(t, 0.75, 1.15)); bw, bh = 600 * bs, 118 * bs
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((W / 2 - bw / 2, 1460 - bh / 2, W / 2 + bw / 2, 1460 + bh / 2), bh / 2, fill=(30, 215, 96, int(255 * a2)))
        dl.text((W / 2, 1460), "Listen on Spotify", font=font("Bold", int(52 * bs)), fill=(10, 10, 10, int(255 * a2)), anchor="mm")
        pil.alpha_composite(lay)
    if a3 > 0:
        bounce = 22 * abs(math.sin((t - 1.0) * 4.2))
        lay = Image.new("RGBA", pil.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); c = (255, 255, 255, int(255 * a3)); y0 = 1575 + bounce
        dl.line([(W / 2, y0), (W / 2, y0 + 150)], fill=c, width=14)
        dl.polygon([(W / 2 - 46, y0 + 112), (W / 2 + 46, y0 + 112), (W / 2, y0 + 176)], fill=c)
        pil.alpha_composite(lay)
    return cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)

# ---------------------------------------------------------------- per-frame
BUS_CX = {"plate": 960, "bridge": 1040}
def bus_content(n, t):
    v = clip(n)
    cx = 960 if t < 12.95 else 1040
    c = fit_full(v, 678, 1355)
    return screen_content(c, 0.05, (190, 192, 196), 0.42)

def bill_content(n):
    return screen_content(cv2.resize(crop_aspect(clip(n), 2.16, cy=560), (1300, 602), interpolation=cv2.INTER_AREA), 0.08, (200, 204, 210), 0.45)

def frame_at(n):
    t = n / FPS
    v = clip(n)
    like_t = t - T_LIKE if t >= T_LIKE else None
    # ---- 1. phone pick-up -> Instagram
    if t < T_ZIN1:
        on = ease_out(lin(t, T_ON, T_ON + 0.18))
        ig = ig_frame(v, like_t)
        x = ease_in(lin(t, T_ZIN0, T_ZIN1)) ** 0.8
        pull = ease_io(lin(t, 0, T_ZIN0))  # the phone rises slightly into frame before the push
        base_c = (900 - 0 * pull, 1330 - 120 * pull)
        fr, _ = phone_scene(t, n, 1.0 + 0.10 * pull, base_c, x, ig, on)
        return fr
    # ---- 2. Instagram post
    if t < T_B0:
        ig = ig_frame(v, like_t)
        # push into the video window just before the cut
        x = ease_in(lin(t, T_B0 - 0.33, T_B0))
        z = 1 + 0.025 * lin(t, T_ZIN1, T_B0 - 0.33) + x * (H / VID_H - 1 + 0.02)
        cy = lerp(H / 2, VID_Y + VID_H / 2, x)
        M = cam_matrix(W / 2, cy, z)
        return cv2.warpPerspective(ig, M, (W, H), flags=cv2.INTER_LINEAR)
    # ---- 3. billboard
    if t < T_BUS0:
        x = ease_out(lin(t, T_B0, T_B0 + 0.85))
        drift = 1.0 + 0.06 * lin(t, T_B0, T_B_IN0)
        xin = ease_in(lin(t, T_B_IN0, T_B_IN1))
        xx = x * (1 - xin)
        fr = scene_frame(BILL, Q_BILL, bill_content(n), 911, 1144, 1.22 * drift, xx)
        return fr
    # ---- 4. bus stop
    if t < T_V0:
        x = ease_out(lin(t, T_BUS0, T_BUS0 + 0.9))
        drift = 1.0 + 0.07 * lin(t, T_BUS0, T_BUS_IN0)
        xin = ease_in(lin(t, T_BUS_IN0, T_BUS_IN1))
        xx = x * (1 - xin)
        M = reveal_cam(BUS, Q_BUS, 967, 1440, 1.42 * drift, xx)
        fr = render_still(BUS, M); qf = xform(M, Q_BUS)
        fr = paste_quad(fr, bus_content(n, t), qf)
        fr = screen_sheen(fr, qf, t, 0.07)
        return fr
    # ---- 5. vinyl
    if t < T_P2:
        x = ease_out(lin(t, T_V0, T_V0 + 0.9))
        xin = ease_in(lin(t, T_V_IN0, T_V_IN1))
        xx = x * (1 - xin)
        still = vinyl_still(t, v)
        drift = 1.0 + 0.05 * lin(t, T_V0, T_V_IN0)
        quad = np.float64([[V_C[0] - V_R * 0.62, V_C[1] - V_R * 0.62], [V_C[0] + V_R * 0.62, V_C[1] - V_R * 0.62],
                           [V_C[0] + V_R * 0.62, V_C[1] + V_R * 0.62], [V_C[0] - V_R * 0.62, V_C[1] + V_R * 0.62]])
        M = reveal_cam(still, quad, 846, 1506, 1.06 * drift, xx)
        return render_still(still, M)
    # ---- 6. phone closer + 7. 3D end card
    te = t - T_END
    x = ease_out(lin(t, T_P2, T_P2 + 0.85))
    ig = ig_frame(v, 1.0)
    base_c = (880, 1120)
    fr, M = phone_scene(t, n, 1.75, base_c, 1 - x, ig, 1.0)
    if te < 0: return fr
    # end card: phone dims & blurs, cover lifts out of the screen in 3D
    k = ease_io(lin(te, 0.0, 0.6))
    bg = cv2.GaussianBlur(fr, (0, 0), 1 + 14 * k)
    bg = (bg.astype(np.float32) * (1 - 0.5 * k)).astype(np.uint8)
    qf = xform(M, Q_PHONE); sc = (qf[:, 0].max() - qf[:, 0].min())
    p = ease_out(lin(te, 0.05, 0.85))
    size = lerp(sc * 0.9, 640, p); cx = lerp(qf[:, 0].mean(), W / 2, p); cy = lerp(qf[:, 1].mean(), 760, p)
    rx = lerp(0.0, 0.0, p) + 0.10 * math.sin(te * 1.6) * p + 0.55 * math.sin(p * math.pi) * 0.6
    ry = -0.9 * math.sin(p * math.pi) * 0.7 + 0.16 * math.sin(te * 1.3 + 0.3) * p
    q3 = rot3d_quad(cx, cy, size, rx, ry)
    # shadow
    sh = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(sh, (q3 + [18, 34]).astype(np.int32), 255)
    sh = cv2.GaussianBlur(sh, (0, 0), 28).astype(np.float32)[..., None] / 255 * 0.6 * p
    bg = (bg * (1 - sh)).astype(np.uint8)
    cov = COVER.copy()
    # glossy sweep
    g = np.zeros_like(cov, np.float32); xs = np.arange(1000)[None, :] + np.arange(1000)[:, None] * 0.6
    pos = -300 + 1900 * lin(te, 0.6, 1.6); g += (np.exp(-((xs - pos) / 120) ** 2) * 0.35 * 255)[..., None]
    cov = np.clip(cov + g, 0, 255).astype(np.uint8)
    fr = paste_quad(bg, cov, q3, mask_round=36)
    return end_overlay(fr, te)

def render(n):
    fr = frame_at(n)
    return fr  # original burned-in lyrics stay in the clip, no overlay

if __name__ == "__main__":
    frames = ONLY if ONLY else range(N)
    for n in frames:
        cv2.imwrite(f"{OUTDIR}/{n + 1:04d}.jpg", render(n), [cv2.IMWRITE_JPEG_QUALITY, 94])
        if n % 50 == 0: print(n, flush=True)
