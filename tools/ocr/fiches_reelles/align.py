"""Alignement forcé : une zone manuscrite + un texte connu → un découpage en autant de morceaux que de caractères.
Sur-segmentation en « atomes » (composantes, blocs larges coupés aux creux), puis programmation dynamique
qui regroupe les atomes en N caractères en maximisant la probabilité du réseau pour chaque lettre attendue."""
import numpy as np, cv2, sys
sys.path.insert(0, 'tools')
from realpipe import norm_digit, probs, CLS

def atoms(P, box):
    x0, y0, x1, y1 = [int(v) for v in box]; b = P['bin'][y0:y1, x0:x1]; g = P['gray'][y0:y1, x0:x1].astype(np.float32)
    H, W = b.shape
    if W < 6 or H < 6: return None
    bc = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(bc, 8); lab = np.where(b > 0, lab, 0)
    cs = [i for i in range(1, n) if st[i, 4] >= 6]
    if not cs: return None
    hMed = float(np.median([st[i, 3] for i in cs])); bh = max(st[i, 3] for i in cs)
    cs = [i for i in cs if st[i, 3] >= .3 * hMed or st[i, 2] >= .3 * hMed]
    cs.sort(key=lambda i: st[i, 0])
    # regroupe les morceaux superposés horizontalement (traits d'une même lettre)
    grp = []
    for i in cs:
        ax, bx = st[i, 0], st[i, 0] + st[i, 2] - 1
        if grp and min(grp[-1]['bx'], bx) - max(grp[-1]['ax'], ax) > .4 * min(grp[-1]['bx'] - grp[-1]['ax'], bx - ax):
            grp[-1]['ids'].append(i); grp[-1]['ax'] = min(grp[-1]['ax'], ax); grp[-1]['bx'] = max(grp[-1]['bx'], bx)
        else: grp.append({'ids': [i], 'ax': ax, 'bx': bx})
    # blocs larges : coupés aux creux de la projection verticale (sur-segmentation volontaire)
    at = []
    for gq in grp:
        m = np.isin(lab, gq['ids']); cw = gq['bx'] - gq['ax'] + 1
        k = int(round(cw / (.55 * bh))) if cw > .9 * bh else 1
        if k <= 1: at.append({'m': m, 'ax': gq['ax'], 'bx': gq['bx']}); continue
        col = m[:, gq['ax']:gq['bx'] + 1].sum(0); prev = gq['ax']; cuts = []
        for j in range(1, k):
            t = round(cw * j / k); r = max(2, round(cw * .3 / k)); lo, hi = max(1, t - r), min(cw - 2, t + r)
            if hi < lo: continue
            cuts.append(gq['ax'] + lo + int(np.argmin(col[lo:hi + 1])))
        for cpos in cuts + [gq['bx'] + 1]:
            mm = m.copy(); mm[:, :prev] = False; mm[:, cpos:] = False
            if mm.any(): at.append({'m': mm, 'ax': prev, 'bx': cpos - 1})
            prev = cpos
    if not at or len(at) > 60: return None
    return {'atoms': at, 'g': g, 'hMed': hMed, 'bh': bh, 'off': (x0, y0)}

def group_x(A, i, j):
    m = np.zeros_like(A['atoms'][0]['m'])
    for a in A['atoms'][i:j]: m |= a['m']
    ys, xs = np.nonzero(m)
    if len(xs) == 0: return None, None
    ink = np.where(m, np.minimum(1, (255 - A['g']) / 200), 0).astype(np.float32)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return norm_digit(ink), (xs.max() - xs.min() + 1, ys.max() - ys.min() + 1, xs.min(), ys.min())

def cls_idx(ch):
    if ch.isdigit() or ch in '/-': return [CLS.index(ch)]
    out = [i for i in (CLS.find(ch.upper()), CLS.find(ch.lower())) if i >= 0]
    if ch.upper() == 'O': out.append(0)
    if ch.upper() in 'IL': out.append(1)
    return out

def align(Pm, A, label, maxg=4, cache=None, skip=0, skipcost=1.2):
    """Renvoie (score moyen log-prob, [(x28, classe)]) ou None. label sans espaces."""
    at = A['atoms']; n = len(at); L = len(label)
    if L == 0 or n < L or n > L * maxg + 6 + 2 * skip: return None
    if cache is None: cache = {}
    need = [(i, j) for i in range(n) for j in range(i + 1, min(n, i + maxg) + 1) if (i, j) not in cache]
    xs, keys = [], []
    for (i, j) in need:
        x, geo = group_x(A, i, j)
        if x is None: cache[(i, j)] = None; continue
        xs.append(x); keys.append((i, j, geo))
    if xs:
        p = probs(Pm, np.array(xs))
        for (i, j, geo), pp, x in zip(keys, p, xs): cache[(i, j)] = (pp, x, geo)
    bh = A['bh']; NEG = -1e9
    D = np.full((L + 1, n + 1), NEG); back = {}
    for i in range(0, min(skip, n) + 1): D[0, i] = -skipcost * i  # traits ignorés avant la valeur (« le », « : »)
    for c in range(1, L + 1):
        ids = cls_idx(label[c - 1])
        for j in range(c, n + 1):
            best, bi = NEG, -1
            for i in range(max(c - 1, j - maxg), j):
                if D[c - 1, i] <= NEG / 2: continue
                e = cache.get((i, j))
                if e is None: continue
                pp, x, (w, h, _, _) = e
                pen = 0
                if w > 1.6 * bh and label[c - 1] not in 'MW': pen -= 2      # trop large pour une lettre
                if w < .12 * bh and label[c - 1] not in 'I1/-lJ': pen -= 2   # débris
                s = D[c - 1, i] + np.log(max(pp[k] for k in ids) + 1e-5) + pen
                if s > best: best, bi = s, i
            D[c, j] = best; back[(c, j)] = bi
    ends = [(D[L, j] - skipcost * (n - j), j) for j in range(max(L, n - skip), n + 1)]  # traits ignorés après la valeur
    tot, j = max(ends)
    if tot <= NEG / 2: return None
    out = []
    for c in range(L, 0, -1):
        i = back[(c, j)]; pp, x, _ = cache[(i, j)]; ids = cls_idx(label[c - 1])
        k = max([q for q in ids if q >= 12] or ids, key=lambda q: pp[q]) if label[c - 1].isalpha() else ids[0]
        out.append((x, k, float(pp[ids].max()))); j = i
    out.reverse()
    return tot / L, out
