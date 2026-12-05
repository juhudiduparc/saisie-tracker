"""Portage Python de la chaîne de lecture de l'application (prepImage, charRead, normDigit, réseau de caractères).
Sert à extraire des exemples de caractères des vraies fiches scannées, découpés exactement comme sur le téléphone."""
import json, base64, numpy as np, cv2

CLS = '0123456789/-ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'

def load_model(path):
    m = json.load(open(path)); P = {}
    for k, v in m['layers'].items():
        q = np.frombuffer(base64.b64decode(v['data']), np.int8).astype(np.float32)
        P[k] = (q * v['scale']).reshape(v['shape'])
    return P

def _conv(x, w, b):  # x: N,H,W,C  w: 3,3,Ci,Co  SAME
    N, H, W, C = x.shape; xp = np.pad(x, ((0, 0), (1, 1), (1, 1), (0, 0)))
    cols = np.stack([xp[:, i:i + H, j:j + W, :] for i in range(3) for j in range(3)], 3)  # N,H,W,9,C
    return np.maximum(0, cols.reshape(N, H, W, 9 * C) @ w.reshape(9 * C, -1) + b)
def _pool(x): N, H, W, C = x.shape; return x.reshape(N, H // 2, 2, W // 2, 2, C).max((2, 4))
def features(P, X):
    x = _pool(_conv(X[..., None], P['c1'], P['b1'])); x = _pool(_conv(x, P['c2'], P['b2']))
    return np.maximum(0, x.reshape(len(X), -1) @ P['d1'] + P['e1'])
def probs(P, X):
    lg = features(P, X) @ P['d2'] + P['e2']; lg -= lg.max(1, keepdims=True); e = np.exp(lg); return e / e.sum(1, keepdims=True)

def norm_digit(ink):
    """Port exact de normDigit() : plus grand côté à 20 px, centre de masse au centre de 28×28."""
    h, w = ink.shape; ys, xs = np.nonzero(ink > .05); out = np.zeros((28, 28), np.float32)
    if len(xs) == 0: return out
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); ink = ink[y0:y1 + 1, x0:x1 + 1]; ch, cw = ink.shape
    s = 20 / max(cw, ch); nw, nh = max(1, round(cw * s)), max(1, round(ch * s))
    a = cv2.resize(ink, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    tot = a.sum() + 1e-6; cy = (a.sum(1) * np.arange(nh)).sum() / tot; cx = (a.sum(0) * np.arange(nw)).sum() / tot
    oy, ox = int(round(14 - cy)), int(round(14 - cx))
    for y in range(nh):
        yy = y + oy
        if 0 <= yy < 28:
            xa, xb = max(0, ox), min(28, ox + nw)
            if xb > xa: out[yy, xa:xb] = a[y, xa - ox:xb - ox]
    return out

def gray_of(c, blue=False):
    b, g, r = [c[..., i].astype(np.float32) for i in range(3)]
    lum = .299 * r + .587 * g + .114 * b
    gr = np.minimum(lum, r * .9 + 40)          # formule actuelle de l'application
    if blue:                                   # renfort de l'encre bleue : le bleu pâle devient foncé, le noir reste noir
        gr = np.minimum(gr, r - .8 * np.maximum(0, b - r) + 10)
    return np.clip(gr, 0, 255)

def prep(c, blue=False, width=2000, k=.3, cap=215):
    s = width / c.shape[1]; c = cv2.resize(c, (width, round(c.shape[0] * s)), interpolation=cv2.INTER_AREA)
    g = gray_of(c, blue); h, w = g.shape
    # fond du papier : quantile haut par blocs de 24 px, lissé, division
    B = 24; bh, bw = -(-h // B), -(-w // B); bg = np.zeros((bh, bw), np.float32)
    for by in range(bh):
        for bx in range(bw):
            v = g[by * B:by * B + B:3, bx * B:bx * B + B:3].ravel(); bg[by, bx] = np.sort(v)[::-1][int(len(v) * .1)] if len(v) else 255
    for _ in range(2): bg = cv2.blur(bg, (3, 3), borderType=cv2.BORDER_REPLICATE)
    bgf = cv2.resize(bg, (w, h), interpolation=cv2.INTER_LINEAR)
    gray = np.clip(g * 245 / np.maximum(40, bgf), 0, 255)
    # Sauvola, fenêtre 41
    m = cv2.boxFilter(gray, cv2.CV_64F, (41, 41), borderType=cv2.BORDER_REPLICATE)
    m2 = cv2.boxFilter(gray * gray, cv2.CV_64F, (41, 41), borderType=cv2.BORDER_REPLICATE)
    sd = np.sqrt(np.maximum(0, m2 - m * m)); thr = np.minimum(m * (1 + k * (sd / 128 - 1)), cap)
    binm = (gray < thr).astype(np.uint8)
    # lignes horizontales et pointillés (longs, fins) effacés, sauf là où un trait les traverse
    loose = (gray < 205).astype(np.uint8)
    cl = cv2.morphologyEx(loose, cv2.MORPH_CLOSE, np.ones((1, 15), np.uint8))
    ln = cv2.morphologyEx(cl, cv2.MORPH_OPEN, np.ones((1, 180), np.uint8))
    thick = cv2.morphologyEx(ln, cv2.MORPH_OPEN, np.ones((8, 1), np.uint8))
    ln = ln & (1 - thick)
    up = np.roll(loose, 5, 0); dn = np.roll(loose, -5, 0); keep = up & dn
    kill = (ln > 0) & (keep == 0)
    vl = cv2.morphologyEx(binm, cv2.MORPH_OPEN, np.ones((220, 1), np.uint8))
    kill |= (vl > 0) & ~((np.roll(binm, 3, 1) > 0) & (np.roll(binm, -3, 1) > 0))
    gray = gray.copy(); gray[kill] = 255; binm[kill] = 0
    return {'gray': gray.astype(np.uint8), 'bin': binm, 'scale': s, 'w': w, 'h': h}

def tight_box(P, box):
    """Bande d'encre principale de la zone (comme tightBox de l'application)."""
    x0, y0, x1, y1 = [int(v) for v in box]; x0 = max(0, x0); y0 = max(0, y0); x1 = min(P['w'], x1); y1 = min(P['h'], y1)
    if x1 - x0 < 10 or y1 - y0 < 8: return None
    b = P['bin'][y0:y1, x0:x1]; n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    keep = [i for i in range(1, n) if st[i, 4] >= 8 and st[i, 3] >= 6]
    if not keep: return None
    ys = np.concatenate([[st[i, 1], st[i, 1] + st[i, 3]] for i in keep]); xs = np.concatenate([[st[i, 0], st[i, 0] + st[i, 2]] for i in keep])
    return [x0 + max(0, xs.min() - 3), y0 + max(0, ys.min() - 3), x0 + min(x1 - x0, xs.max() + 3), y0 + min(y1 - y0, ys.max() + 3)]

def char_read(P, box, mode=None, close=0, ov=.5, frag=False, ratio=None, unit=None, tiny=0):
    """Port de charRead() : composantes, regroupement vertical, découpe des blocs larges, normalisation 28×28.
    Renvoie la liste des segments ({'x':28×28} ou {'sep':' '}) dans l'ordre de lecture."""
    x0, y0, x1, y1 = [int(v) for v in box]; x0 = max(0, x0); y0 = max(0, y0); x1 = min(P['w'], x1); y1 = min(P['h'], y1)
    W, H = x1 - x0, y1 - y0
    if W < 8 or H < 8: return None
    b = P['bin'][y0:y1, x0:x1]; g = P['gray'][y0:y1, x0:x1].astype(np.float32)
    bc = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close))) if close else b
    n, lab, st, _ = cv2.connectedComponentsWithStats(bc, 8)
    if close: lab = np.where(b > 0, lab, 0)  # composantes trouvées sur l'image refermée, encre d'origine conservée
    comps = [dict(id=i, n=int(st[i, 4]), ax=int(st[i, 0]), bx=int(st[i, 0] + st[i, 2] - 1), ay=int(st[i, 1]), by=int(st[i, 1] + st[i, 3] - 1)) for i in range(1, n)]
    if not comps: return None
    bh = max(c['by'] - c['ay'] + 1 for c in comps)
    cs = sorted([c for c in comps if c['n'] >= max(6, bh * bh * .01) and (c['by'] - c['ay'] + 1 >= bh * .18 or c['bx'] - c['ax'] + 1 >= bh * .3)], key=lambda c: c['ax'])
    ch = []
    for c in cs:
        last = ch[-1] if ch else None
        olap = min(last['bx'], c['bx']) - max(last['ax'], c['ax']) if last else -1
        small = frag and last and (c['bx'] - c['ax'] + 1 < bh * .28 or last['bx'] - last['ax'] + 1 < bh * .28) and olap > -2
        if last and (olap > ov * min(last['bx'] - last['ax'], c['bx'] - c['ax']) or small):
            last['ids'].append(c['id']); last['ax'] = min(last['ax'], c['ax']); last['bx'] = max(last['bx'], c['bx']); last['ay'] = min(last['ay'], c['ay']); last['by'] = max(last['by'], c['by'])
        else: ch.append(dict(ids=[c['id']], ax=c['ax'], bx=c['bx'], ay=c['ay'], by=c['by']))
    if not ch or len(ch) > 30: return None
    hs = sorted(c['by'] - c['ay'] + 1 for c in ch); hMed = hs[len(ch) >> 1]
    r0, u0 = (1.15, .62) if mode == 'alpha' else (1.35, .68); ratio = ratio or r0; unit = unit or u0
    if tiny: ch = [c for c in ch if (c['by'] - c['ay'] + 1) >= tiny * hMed or (c['bx'] - c['ax'] + 1) >= tiny * hMed]
    if not ch: return None
    parts = []
    for c in ch:
        cw, chh = c['bx'] - c['ax'] + 1, c['by'] - c['ay'] + 1; ref = max(chh, hMed * .8)
        k = min(6, round(cw / (unit * ref))) if cw > ratio * ref else 1
        if k <= 1: parts.append(c); continue
        m = np.isin(lab[c['ay']:c['by'] + 1, c['ax']:c['bx'] + 1], c['ids']); col = m.sum(0); prev = c['ax']
        for i in range(1, k):
            t = round(cw * i / k); r = round(cw * .18 / k * 2); lo, hi = max(1, t - r), min(cw - 2, t + r)
            bi = lo + int(np.argmin(col[lo:hi + 1])) if hi >= lo else t
            parts.append({**c, 'ax': prev, 'bx': c['ax'] + bi - 1}); prev = c['ax'] + bi
        parts.append({**c, 'ax': prev, 'bx': c['bx']})
    out = []; lastBx = None
    for c in parts:
        cw, chh = c['bx'] - c['ax'] + 1, c['by'] - c['ay'] + 1
        if cw < 1: continue
        if lastBx is not None and c['ax'] - lastBx > hMed * (.45 if mode == 'alpha' else .55): out.append({'sep': ' '})
        lastBx = c['bx']
        if mode == 'num' and chh < hMed * .35 and cw < hMed * .35: out.append({'sep': '.'}); continue
        m = np.isin(lab[c['ay']:c['by'] + 1, c['ax']:c['bx'] + 1], c['ids'])
        ink = np.where(m, np.minimum(1, (255 - g[c['ay']:c['by'] + 1, c['ax']:c['bx'] + 1]) / 200), 0).astype(np.float32)
        if mode == 'num' and chh < hMed * .45 and cw > chh * 1.4: out.append({'x': norm_digit(ink), 'dash': True, 'box': (x0 + c['ax'], y0 + c['ay'], cw, chh)}); continue
        out.append({'x': norm_digit(ink), 'box': (x0 + c['ax'], y0 + c['ay'], cw, chh)})
    return out

def band_box(P, box, yref):
    """Comme tight_box, mais garde la bande d'écriture posée sur la ligne de l'étiquette (yref) : 
    la ligne du dessus (autre champ, titre) est écartée."""
    x0, y0, x1, y1 = [int(v) for v in box]; x0 = max(0, x0); y0 = max(0, y0); x1 = min(P['w'], x1); y1 = min(P['h'], y1)
    if x1 - x0 < 10 or y1 - y0 < 8: return None
    b = P['bin'][y0:y1, x0:x1]; n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    keep = [i for i in range(1, n) if st[i, 4] >= 8 and st[i, 3] >= 5]
    if not keep: return None
    rows = np.zeros(y1 - y0, int)
    for i in keep: rows[st[i, 1]:st[i, 1] + st[i, 3]] += 1
    bands = []; y = 0
    while y < len(rows):
        if rows[y] == 0: y += 1; continue
        e = y
        while e < len(rows) and rows[e] > 0: e += 1
        bands.append((y, e)); y = e
    yr = yref - y0
    # bande retenue : celle qui couvre la ligne de base de l'étiquette, sinon la plus proche au-dessus
    best = min(bands, key=lambda b: 0 if b[0] <= yr <= b[1] + 2 else min(abs(b[1] - yr), abs(b[0] - yr)) + (50 if b[1] < yr - 25 else 0))
    sel = [i for i in keep if st[i, 1] < best[1] and st[i, 1] + st[i, 3] > best[0]]
    xs0 = min(st[i, 0] for i in sel); xs1 = max(st[i, 0] + st[i, 2] for i in sel)
    return [x0 + max(0, xs0 - 3), y0 + max(0, best[0] - 2), x0 + min(x1 - x0, xs1 + 3), y0 + min(y1 - y0, best[1] + 2)]
