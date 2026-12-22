import cv2, numpy as np, sys, os
d, out = sys.argv[1], sys.argv[2]; ids = sys.argv[3:]; cells = []
for i in ids:
    im = cv2.imread(os.path.join(d, i + '.jpg')); c = np.full((440, 310, 3), 30, np.uint8)
    if im is not None:
        h, w = im.shape[:2]; k = min(300 / w, 400 / h); t = cv2.resize(im, (int(w * k), int(h * k))); c[30:30 + t.shape[0], 5:5 + t.shape[1]] = t
    cv2.putText(c, i[-8:], (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2); cells.append(c)
rows = [np.hstack(cells[j:j + 8] + [np.full((440, 310, 3), 30, np.uint8)] * (8 - len(cells[j:j + 8]))) for j in range(0, len(cells), 8)]
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
