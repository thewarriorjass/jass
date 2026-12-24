import cv2, sys, os, numpy as np
d, P = sys.argv[1], sys.argv[2:]
per = 8 if len(P) > 6 else len(P)
w = 320 if per > 6 else 420
h = w * 16 // 9
I = []
for p in P:
    s, f = p.split(':')
    q = f'{d}/{s}/{int(f):04d}.png'
    im = cv2.resize(cv2.imread(q), (w, h), interpolation=cv2.INTER_AREA) if os.path.exists(q) else np.zeros((h, w, 3), np.uint8)
    cv2.putText(im, p, (6, 18), 0, .5, (255, 255, 255), 1)
    I.append(im)
while len(I) % per:
    I.append(np.zeros((h, w, 3), np.uint8))
cv2.imwrite('../z.jpg', np.vstack([np.hstack(I[i:i + per]) for i in range(0, len(I), per)]), [1, 90])
