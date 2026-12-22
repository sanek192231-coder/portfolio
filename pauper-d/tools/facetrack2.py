# similarity track of his face through the mic shot (src 2252..2348): T[f] maps reference-face (src 2311) coordinates to frame f
import cv2, numpy as np, json
S = '/tmp/claude-0/s/921603813878/scratchpad'; cap = cv2.VideoCapture(S + '/clip/src.mp4'); F0, F1, REF = 2252, 2348, 2311
fr = {}
cap.set(cv2.CAP_PROP_POS_FRAMES, F0)
for f in range(F0, F1 + 1): fr[f] = cap.read()[1]
ecc = {int(k): np.float32(v) for k, v in json.load(open(S + '/mat/facetrack.json'))['T'].items()}
sift = cv2.SIFT_create(nfeatures=0, contrastThreshold=0.02); bf = cv2.BFMatcher()
g = lambda im: cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
rm = np.zeros((1080, 1920), np.uint8); rm[395:590, 850:1045] = 255          # beanie, glasses, nose: no mouth, no mic
kr, dr = sift.detectAndCompute(g(fr[REF]), rm); print('ref kp', len(kr))
T = {}; MC = np.float32([952, 603, 1])
for f in range(F0, F1 + 1):
    fm = np.zeros((1080, 1920), np.uint8); fm[330:800, 760:1140] = 255
    kf, df = sift.detectAndCompute(g(fr[f]), fm); mm = bf.knnMatch(dr, df, k=2); good = [a for a, b in mm if a.distance < 0.75 * b.distance]
    A, inl = cv2.estimateAffinePartial2D(np.float32([kr[m.queryIdx].pt for m in good]), np.float32([kf[m.trainIdx].pt for m in good]), method=cv2.RANSAC, ransacReprojThreshold=2.0)
    T[f] = A.astype(np.float32); d = float(np.linalg.norm(A @ MC - ecc[f] @ MC)) if f in ecc else -1
    if f % 6 == 0 or f < 2268: print(f, 'matches', len(good), 'inl', int(inl.sum()), 'scale', round(float(np.hypot(A[0, 0], A[1, 0])), 3), 'vs ecc', round(d, 1))
# light temporal smoothing of the four similarity parameters
P = np.array([[np.hypot(T[f][0, 0], T[f][1, 0]), np.arctan2(T[f][1, 0], T[f][0, 0]), *(T[f] @ MC)] for f in range(F0, F1 + 1)])
from scipy.ndimage import gaussian_filter1d
Ps = gaussian_filter1d(P, 1.0, axis=0, mode='nearest'); print('max smoothing shift px', np.abs(Ps[:, 2:] - P[:, 2:]).max().round(2))
out = {}
for k, f in enumerate(range(F0, F1 + 1)):
    s, a, mx, my = Ps[k]; R = s * np.float32([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); t = np.float32([mx, my]) - R @ MC[:2]; out[f] = np.hstack([R, t[:, None]]).astype(np.float32)
json.dump({str(f): out[f].tolist() for f in out}, open(S + '/mat/facetrack2.json', 'w'))
np.savez_compressed(S + '/mat/mouthsrc.npz', **{str(f): fr[f][350:1000, 700:1250] for f in fr})
X0, X1, Y0, Y1 = 870, 1034, 548, 672; o = []
for f in list(range(2252, 2270)) + [2280, 2300, 2311, 2320, 2333, 2348]:
    al = cv2.warpAffine(fr[f], out[f], (1920, 1080), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)[Y0:Y1, X0:X1]; al = cv2.resize(al, None, fx=1.9, fy=1.9, interpolation=cv2.INTER_CUBIC)
    for yy in (567, 603, 650): cv2.line(al, (0, int((yy - Y0) * 1.9)), (al.shape[1], int((yy - Y0) * 1.9)), (0, 255, 0), 1)
    cv2.line(al, (int((952 - X0) * 1.9), 0), (int((952 - X0) * 1.9), al.shape[0]), (0, 255, 0), 1); cv2.putText(al, str(f), (4, 20), 0, 0.65, (0, 255, 255), 2); o.append(al)
cv2.imwrite(S + '/chk/track2.jpg', np.vstack([np.hstack(o[r:r + 8]) for r in range(0, 24, 8)]))
