"""side.py out x,y,w,h zoom frames...  -> source | mine"""
import sys, cv2, numpy as np
from lib import frame, WORK
o, r, z = sys.argv[1], [int(v) for v in sys.argv[2].split(",")], float(sys.argv[3]); rows = []
for n in map(int, sys.argv[4:]):
    a = frame(n)[:, :, ::-1]; b = cv2.imread(f"{WORK}/shots/{n:04d}.png").astype(np.float32)
    x, y, w, h = r; p = [cv2.resize(i[y:y+h, x:x+w], None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST if z > 1 else cv2.INTER_AREA) for i in (a, b)]
    row = np.hstack([p[0], np.full((p[0].shape[0], 6, 3), (255, 0, 255), np.float32), p[1]]).astype(np.uint8).copy(); cv2.putText(row, str(n), (4, 22), 0, .7, (0, 0, 255), 2); rows += [row, np.full((6, row.shape[1], 3), (255, 0, 255), np.float32)]
cv2.imwrite(o, np.vstack(rows).astype(np.uint8))
