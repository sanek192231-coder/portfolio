import cv2, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plan15 import src, N
S = '/tmp/claude-0/s/921603813878/scratchpad'; os.makedirs(S + '/f_v3', exist_ok=True)
cap = cv2.VideoCapture(S + '/clip/src.mp4'); pos = -1
for i in range(N):
    f = src(i)
    if f != pos:
        if f != pos + 1: cap.set(cv2.CAP_PROP_POS_FRAMES, f)
        ok, im = cap.read(); pos = f
    cv2.imwrite(f'{S}/f_v3/{i + 1:04d}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 97])
print('ok')
