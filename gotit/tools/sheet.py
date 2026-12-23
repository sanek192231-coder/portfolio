import cv2, numpy as np, sys, glob
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6
fs = sorted(glob.glob(d + '/*.jpg')); ims = []
for f in fs:
    im = cv2.resize(cv2.imread(f), (270, 480)); n = int(f.split('/')[-1][:4]) - 1
    cv2.putText(im, f'{n/30:.2f}s', (6, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 0, 0), 4); cv2.putText(im, f'{n/30:.2f}s', (6, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 255, 255), 2); ims.append(im)
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
