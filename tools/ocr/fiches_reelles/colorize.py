import cv2, numpy as np, glob, os, sys
from multiprocessing import Pool
sys.path.insert(0, 'tools'); from orient import deskew
ROTS = [None, cv2.ROTATE_90_CLOCKWISE, cv2.ROTATE_180, cv2.ROTATE_90_COUNTERCLOCKWISE]
def th(a): return cv2.resize(a, (96, 96)).astype(np.float32).ravel()
def corr(a, b): a = a - a.mean(); b = b - b.mean(); return float((a * b).sum() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-6))
def one(p):
    n = os.path.basename(p); P = cv2.imread('pages/' + n, 0); C = cv2.imread('rawc/' + n)
    best = None
    for r in ROTS:
        c = C if r is None else cv2.rotate(C, r)
        if c.shape[:2] != P.shape: continue
        g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); _, a = deskew(g)
        h, w = g.shape; M = cv2.getRotationMatrix2D((w / 2, h / 2), a, 1)
        cw = cv2.warpAffine(c, M, (w, h), borderValue=(255, 255, 255))
        s = corr(th(cv2.cvtColor(cw, cv2.COLOR_BGR2GRAY)), th(P))
        if best is None or s > best[0]: best = (s, cw)
    cv2.imwrite('pc/' + n, best[1]); return n, round(best[0], 3)
with Pool(2) as pool: res = pool.map(one, sorted(glob.glob('pages/*.png')))
print(sorted(res, key=lambda x: x[1])[:6])
