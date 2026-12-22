# shared 3D toolkit for the video-3 variants: perspective camera, textured planes, live cut-out of Pauper D, beat pulse
import cv2, numpy as np, math, sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plan15 import src as SRC, N, T_END, POP0, POP1, BEAT0
S = '/tmp/claude-0/s/921603813878/scratchpad'
W, H, FPS, FOC = 1080, 1920, 30, 1500.0
END0 = int(round(T_END * FPS))
F = lambda n, s: ImageFont.truetype(f'{S}/fonts2/{n}', s)
INTER = lambda w, s: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-%s.otf" % w, s)
ANTON = lambda s: F('Anton-Regular.ttf', s)
RED = (176, 26, 32); GOLD = (232, 180, 60); GREEN = (30, 215, 96); CREAM = (240, 231, 210); INK = (24, 18, 16)   # RGB
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lin(t, a, b): return clamp((t - a) / (b - a))
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x * x
def lerp(a, b, x): return a + (b - a) * x
def back(u): u = clamp(u); return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2
def pulse(i):
    b = ((i - BEAT0) % 14.0625) / 14.0625
    return ease_io(b / 0.24) if b < 0.24 else 1 - ease_io((b - 0.24) / 0.76)
D = math.radians
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def pil2tex(p): return cv2.cvtColor(np.array(p.convert('RGBA')), cv2.COLOR_RGBA2BGRA)
def rgb(im): return Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
def opaque(im): return np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
def rmask(w, h, rad): m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), rad, fill=255); return (np.array(m).astype(np.float32) / 255)[..., None]
def noise(a, amt=4, seed=1):
    r = np.random.RandomState(seed); big = cv2.resize(r.rand(H // 40, W // 40).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    return np.clip(a.astype(np.float32) * (0.96 + 0.06 * big) + r.normal(0, amt, (H, W, 1)), 0, 255).astype(np.uint8)
def clip(i): return cv2.imread(f"{S}/f_v3/{min(max(i, 0), N - 1) + 1:04d}.jpg")
COVER = rgb(cv2.imread(f'{S}/edit/f0.png')[0:1080, 390:1530])
LOGO_IM = Image.open(f'{S}/pauper-logo.png').convert('RGB')
def logo(d):
    im = LOGO_IM.resize((d, d), Image.LANCZOS); m = Image.new('L', (d, d), 0); ImageDraw.Draw(m).ellipse((1, 1, d - 2, d - 2), fill=255); o = Image.new('RGBA', (d, d)); o.paste(im, (0, 0), m); return o

# ---- live cut-out (frame coords of the mic shot)
RX0, RX1, RY0, PADS = 346, 1574, 238, 16
MATTE = {f: cv2.imread(f"{S}/mat/m2/{f}.png", 0) for f in range(SRC(POP0), SRC(POP1 - 1) + 2) if os.path.exists(f"{S}/mat/m2/{f}.png")}
def _head(m):
    rows = np.where((m > 128).sum(1) > 8)[0]; top = int(rows[0]); band = m[top:top + int(0.25 * (1080 - top))] > 128
    return top, float(np.where(band)[1].mean())
_hd = {f: _head(m) for f, m in MATTE.items()}
def head(f):
    ks = [k for k in range(f - 12, f + 13) if k in _hd]; w = np.array([math.exp(-0.5 * ((k - f) / 5.0) ** 2) for k in ks]); w /= w.sum()
    return float((w * [_hd[k][0] for k in ks]).sum()), float((w * [_hd[k][1] for k in ks]).sum())
import json
_K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))
def sticker_tex(im, f, border=True, matte=None):
    m = (MATTE[f] if matte is None else matte)[RY0:, RX0:RX1]; h, w = m.shape
    mp = np.zeros((h + 2 * PADS, w + 2 * PADS), np.uint8); mp[PADS:PADS + h, PADS:PADS + w] = m; mp[PADS + h:, PADS:PADS + w] = m[-1:]
    col = np.zeros((h + 2 * PADS, w + 2 * PADS, 3), np.uint8); col[PADS:PADS + h, PADS:PADS + w] = im[RY0:, RX0:RX1]
    mf = (mp.astype(np.float32) / 255)[..., None]; mf[PADS + h:] = 0
    if not border: return np.dstack([col, (mf[..., 0] * 255).astype(np.uint8)])
    edge = cv2.GaussianBlur(cv2.dilate((mp > 110).astype(np.uint8) * 255, _K), (0, 0), 1.3); edge[-PADS + 6:] = 0
    return np.dstack([(col * mf + np.array((238, 247, 250), np.float32) * (1 - mf)).astype(np.uint8), edge])
# ---- lip sync: his own mouths from the mic shot (src 2252..2348), put on the cut-out syllable by syllable
_FT = {int(k): np.float32(v) for k, v in json.load(open(S + '/mat/facetrack3.json')).items()}      # reference-face -> frame, pinned to his nose
_MZ = None; MOX, MOY = 700, 350; _MW = (880, 550, 1024, 660)
def _mmask():
    x0, y0, x1, y1 = _MW; m = np.zeros((y1 - y0, x1 - x0), np.float32); cv2.ellipse(m, (952 - x0, 602 - y0), (51, 37), 0, 0, 360, 1.0, -1, cv2.LINE_AA); return cv2.GaussianBlur(m, (0, 0), 2.6)
_MM = _mmask()
def _h(A): return np.vstack([A, [0, 0, 1]]).astype(np.float64)
def with_mouth(im, fj, fm):
    """frame fj of the mic shot with the mouth of frame fm (both source frame numbers)"""
    global _MZ
    if fm is None or fm == fj: return im
    if _MZ is None: _MZ = np.load(S + '/mat/mouthsrc.npz')
    Tj, Tm = _h(_FT[fj]), _h(_FT[fm]); x0, y0, x1, y1 = _MW
    c = (Tj @ np.array([[x0, y0, 1], [x1, y0, 1], [x1, y1, 1], [x0, y1, 1]], np.float64).T).T; bx0, by0 = np.floor(c[:, :2].min(0)).astype(int) - 2; bx1, by1 = np.ceil(c[:, :2].max(0)).astype(int) + 2
    bx0, by0, bx1, by1 = max(bx0, 0), max(by0, 0), min(bx1, im.shape[1]), min(by1, im.shape[0]); sh = np.array([[1, 0, bx0], [0, 1, by0], [0, 0, 1]], np.float64)
    Mm = np.array([[1, 0, -MOX], [0, 1, -MOY], [0, 0, 1]], np.float64) @ Tm @ np.linalg.inv(Tj) @ sh              # box pixel -> pixel of the stored crop of frame fm
    Ma = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], np.float64) @ np.linalg.inv(Tj) @ sh                    # box pixel -> mask pixel
    patch = cv2.warpAffine(_MZ[str(fm)], Mm[:2].astype(np.float32), (bx1 - bx0, by1 - by0), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    a = cv2.warpAffine(_MM, Ma[:2].astype(np.float32), (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)[..., None]
    out = im.copy(); out[by0:by1, bx0:bx1] = (patch * a + out[by0:by1, bx0:bx1] * (1 - a)).astype(np.uint8); return out
def _lyr():
    t = {}
    def put(a, fs):
        for k, f in enumerate(fs): t[a + k] = f
    # "Niners a go rise"
    put(2121, [2348, 2348, 2312, 2322]); put(2125, [2323, 2331, 2332, 2333, 2334]); put(2130, [2338, 2340, 2342, 2343]); put(2134, [2314, 2315, 2315, 2329]); put(2138, [2313, 2314])
    put(2140, [2316, 2317, 2318, 2319, 2320, 2320, 2321, 2308, 2311]); put(2149, [2318, 2323, 2324, 2331, 2332, 2333, 2334, 2335, 2337, 2339, 2340]); put(2160, [2341, 2342, 2343, 2344, 2345, 2346, 2347, 2348, 2312, 2312])
    # "All the faithful"
    put(2170, [2313, 2287, 2288, 2289, 2290, 2291, 2292, 2293, 2294, 2295]); put(2180, [2322, 2313, 2314]); put(2183, [2310, 2323, 2324, 2326, 2328, 2329, 2330]); put(2190, [2309, 2283, 2284, 2285, 2286, 2308, 2311, 2312])
    put(2198, [2305, 2306, 2306, 2306, 2306, 2307])
    # "Them support the franchise"
    put(2204, [2322, 2313, 2314, 2305, 2306]); put(2209, [2299, 2300, 2301, 2315, 2314, 2305, 2306, 2307]); put(2217, [2287, 2288, 2289, 2290, 2296, 2298]); put(2223, [2322, 2313, 2314, 2315])
    put(2227, [2310, 2309, 2320, 2321, 2323, 2324, 2325, 2326, 2327, 2328, 2329]); put(2238, [2317, 2331, 2332, 2333, 2334, 2335, 2336, 2338, 2340, 2341, 2342, 2343, 2344, 2312])
    return t
_LYR = _lyr()
def mouth_src(i):
    """source frame whose mouth the cut-out wears at video frame i (None: the cut-out frame's own mouth, which is already in sync)"""
    if i < POP1 or L2A <= i <= L2A + (POP1 - 2 - POP0): return None          # "Them a keep on go strong": the footage itself
    if i == POP1: return 2312
    if 108 <= i <= 143: return i + 2205                                       # "Them never could a die", first time: his mouth from the shot's second half
    if 144 <= i <= 271: return _LYR.get(i + 1980, 2312)                       # the three lines he is never shown singing: built from his own mouth shapes
    if i < L2A: return 2312
    if i <= 333: return min(i + 1979, 2312)
    if i <= 369: return i + 1979                                              # "Them never could a die", second time
    return 2348 if i <= 372 else 2306
_MOUTH = None
# ---- the lip-synced avatar clip (hgtex/, made by hgprep.py): used for the cut-out when present, LIP=own switches back to the footage-based one
HG = os.environ.get('LIP', 'hg') == 'hg' and os.path.isdir(S + '/hgtex'); _HGA = 0; _HGC = {}
def hg_tex(a):
    if a not in _HGC:
        if len(_HGC) > 3: _HGC.clear()
        _HGC[a] = cv2.imread(f'{S}/hgtex/{a:04d}.png', cv2.IMREAD_UNCHANGED)
    return _HGC[a]
def _reg(j):
    k = HS[SRC(j)]; tj, xj = head(SRC(j)); tr, xr = head(SRC(POP1 - 1)); ox, oy = RX0 - PADS, RY0 - PADS; return k, (xj - ox) - (xr - ox) / k, (tj - oy) - (tr - oy) / k
_STK = {}
def sticker(j, border=True):
    j = int(clamp(j, POP0, POP1 - 1)); key = (j, border, _MOUTH)
    if HG:                                                         # the avatar, shrunk and placed onto him as he stands in clip frame j
        tex = hg_tex(_HGA); k, c0, r0 = _reg(j); return cv2.warpAffine(tex, np.float32([[1 / k, 0, c0], [0, 1 / k, r0]]), (tex.shape[1], tex.shape[0]), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if key not in _STK:
        if len(_STK) > 3: _STK.clear()
        _STK[key] = sticker_tex(with_mouth(clip(j), SRC(j), _MOUTH), SRC(j), border)
    return _STK[key]
STK_RECT = (RX0 - PADS, RY0 - PADS, RX1 + PADS, 1080 + PADS)       # the cut-out texture in frame coordinates
def pop_rect(j, sc):
    """frame-coordinate rectangle of the cut-out scaled by sc around his head"""
    top, hx = head(SRC(int(clamp(j, POP0, POP1 - 1)))); px, py = hx, top + 0.10 * (1080 - top); x0, y0, x1, y1 = STK_RECT
    return px + (x0 - px) * sc, py + (y0 - py) * sc, px + (x1 - px) * sc, py + (y1 - py) * sc

HS = {int(k): v for k, v in json.load(open(S + '/mat/headscale.json')).items()}
_NS = {}
def norm_sticker(j):
    """live cut-out with the clip's own zoom-in taken out, so his size and place stay the same on every frame"""
    if HG: return hg_tex(_HGA)
    j = int(clamp(j, POP0, POP1 - 1)); key = (j, _MOUTH)
    if key not in _NS:
        if len(_NS) > 3: _NS.clear()
        tex = sticker(j); k, c0, r0 = _reg(j)
        _NS[key] = cv2.warpAffine(tex, np.float32([[k, 0, -c0 * k], [0, k, -r0 * k]]), (tex.shape[1], tex.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return _NS[key]
L2A = 273                                                      # his line "Them a keep on go strong" plays a second time from here
def jlive(i):
    """mic-shot frame the cut-out shows at video frame i, so that he never stops singing:
    exact lip sync where his own line plays (47-106 and 273-331), a seamless back-and-forth of the same footage elsewhere"""
    global _MOUTH, _HGA
    _MOUTH = mouth_src(i); _HGA = min(int(round(i * 25 / 30.0)), 371); return _jlive(i)
def _jlive(i):
    e = POP1 - 1; t0 = e + (e - POP0); a = (L2A - t0) // 2
    if i <= e: return max(i, POP0)
    if i <= t0: return e - (i - e)
    if i <= t0 + a: return POP0 + (i - t0)
    if i <= L2A: return POP0 + (L2A - i)
    if i <= L2A + (e - 1 - POP0): return POP0 + (i - L2A)
    return max(e - 1 - (i - (L2A + e - 1 - POP0)), POP0)
# ---- scene
class Scene:
    def __init__(s, bg, C=(0, 0, 0), yaw=0, pitch=0, zoom=1.0, oy=0.0):
        s.im = bg.copy(); s.C = np.array(C, np.float64); s.R = (Ry(D(yaw)) @ Rx(D(pitch))).T; s.items = []; s.f = FOC * zoom; s.oy = oy; s.ox = 0.0
    def proj(s, P):
        q = (np.asarray(P, np.float64) - s.C) @ s.R.T; z = np.maximum(q[:, 2], 1e-6); return np.stack([W / 2 + s.ox + s.f * q[:, 0] / z, H / 2 + s.oy + s.f * q[:, 1] / z], 1), q[:, 2]
    def quad(s, tex, corners, bright=1.0, shadow=0.0, layer=0, op=1.0, soff=(46, 74)): s.items.append((tex, np.array(corners, np.float64), bright, shadow, layer, op, soff))
    def plane(s, tex, c, w, yaw=0, pitch=0, roll=0, **kw):
        h = w * tex.shape[0] / tex.shape[1]; R = Ry(D(yaw)) @ Rx(D(pitch)) @ Rz(D(roll))
        P = [np.array(c, np.float64) + R @ np.array(v, np.float64) for v in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]
        s.quad(tex, P, **kw); return P
    def facing(s, P):
        P = [np.array(p) for p in P]; n = np.cross(P[1] - P[0], P[3] - P[0]); return float(n @ (s.C - P[0])) < 0
    def render(s):
        its = []
        for tex, P, b, sh, layer, op, soff in s.items:
            p, z = s.proj(P)
            if z.min() < 60 or op <= 0.003: continue
            its.append((layer, -z.mean(), tex, p, b, sh, op, soff))
        for layer, _, tex, p, b, sh, op, soff in sorted(its, key=lambda t: (t[0], t[1])):
            h, w = tex.shape[:2]; k = max(p[:, 0].max() - p[:, 0].min(), 200) / 1000.0; pad = int(120 * k + 20) if sh > 0 else 0
            x0 = int(max(0, math.floor(p[:, 0].min()) - pad)); y0 = int(max(0, math.floor(p[:, 1].min()) - pad)); x1 = int(min(W, math.ceil(p[:, 0].max()) + pad + (soff[0] * k if sh > 0 else 0))); y1 = int(min(H, math.ceil(p[:, 1].max()) + pad + (soff[1] * k if sh > 0 else 0)))
            if x1 - x0 < 2 or y1 - y0 < 2: continue
            M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(p - [x0, y0]))
            wp = cv2.warpPerspective(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            roi = s.im[y0:y1, x0:x1]
            if sh > 0:
                sa = cv2.GaussianBlur(cv2.warpAffine(wp[..., 3], np.float32([[1, 0, soff[0] * k], [0, 1, soff[1] * k]]), (x1 - x0, y1 - y0)), (0, 0), 24 * k + 4).astype(np.float32) / 255 * sh * op
                roi[:] = (roi * (1 - sa[..., None])).astype(np.uint8)
            a = wp[..., 3:4].astype(np.float32) / 255 * op
            roi[:] = (np.clip(wp[..., :3].astype(np.float32) * b, 0, 255) * a + roi * (1 - a)).astype(np.uint8)
        s.items = []; return s.im
def onplane(P, tw, th):
    """map texture coords of a plane (corners P) to world; returns fn(x, y, lift)"""
    TL, TR, BR, BL = [np.array(p) for p in P]; u = (TR - TL) / tw; v = (BL - TL) / th; n = np.cross(v, u); n = n / np.linalg.norm(n)
    return lambda x, y, lift=0.0: TL + u * x + v * y + n * lift
def run(render):
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); only = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(N)
    for i in only: cv2.imwrite(f"{out}/{i + 1:04d}.jpg", render(i), [cv2.IMWRITE_JPEG_QUALITY, 96])
# ---- centre crop of the clip (lyrics always sit inside the centre 80 % of the width)
CX0, CX1 = 192, 1728
def clipc(i): return clip(i)[:, CX0:CX1]
_TH = {}
def thumb(i):
    i = min(max(i, 0), N - 1)
    if i not in _TH: _TH[i] = cv2.imread(f"{S}/f_v3/{i + 1:04d}.jpg", cv2.IMREAD_REDUCED_COLOR_8).astype(np.float32)
    return _TH[i]
def backdrop(i, light=0.30, tint=(214, 233, 244)):
    """soft blurred, lightened copy of the current clip frames as an ambient background"""
    a = sum(thumb(i + k) for k in (-10, -5, 0, 5, 10)) / 5.0; h, w = a.shape[:2]; cw = int(h * 9 / 16 * 1.6); a = a[:, (w - cw) // 2:(w + cw) // 2]
    a = cv2.GaussianBlur(cv2.resize(a, (54, 96), interpolation=cv2.INTER_AREA), (0, 0), 9); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
    g = a.mean(2, keepdims=True); a = g + (a - g) * 1.15; a = a * (1 - light) + np.array(tint, np.float32) * light
    return np.clip(a, 0, 255).astype(np.uint8)
