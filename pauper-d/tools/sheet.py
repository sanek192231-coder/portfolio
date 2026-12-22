import cv2, numpy as np, glob, sys
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
fs = sorted(glob.glob(d + '/*.jpg')); ims = [cv2.resize(cv2.imread(f), (324, 576)) for f in fs]
for im, f in zip(ims, fs): cv2.putText(im, f[-8:-4], (6, 26), 0, 0.8, (0, 0, 255), 2)
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[r:r + cols]) for r in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
