import sys, numpy as np, cv2; sys.path.insert(0, 'tools'); from realpipe import char_read, tight_box, band_box
def binz(gray, k=.3, cap=215):
    g = gray.astype(np.float64)
    m = cv2.boxFilter(g, cv2.CV_64F, (41, 41), borderType=cv2.BORDER_REPLICATE); m2 = cv2.boxFilter(g * g, cv2.CV_64F, (41, 41), borderType=cv2.BORDER_REPLICATE)
    sd = np.sqrt(np.maximum(0, m2 - m * m)); return (g < np.minimum(m * (1 + k * (sd / 128 - 1)), cap)).astype(np.uint8)
def zone_segments(z, k=.3, cap=215, mode='alpha', **kw):
    g = z['gray']; b = binz(g, k, cap); M = z['m']; h, w = g.shape
    P = {'gray': g, 'bin': b, 'w': w, 'h': h}
    bx = band_box(P, (M, M, w - M, h - M), h - M - 10)
    if not bx: return None, None
    return char_read(P, bx, mode, **kw), bx
