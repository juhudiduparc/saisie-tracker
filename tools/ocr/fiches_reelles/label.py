import sys, pickle, json, numpy as np, re, itertools; sys.path.insert(0, 'tools')
from zread import binz; from realpipe import band_box, load_model, char_read, probs, CLS; from align import atoms, align
from multiprocessing import Pool
Pm = load_model(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith('.json') else '/home/claude/app/lib/chars-model.json')
C = pickle.load(open('zcache2.pkl', 'rb'))
AGENTS = []  # noms des agents : à renseigner localement (non publiés)
PLACES = ['KOKOLO', 'KOKIZA', 'MISSION', 'KISANGA', 'AGBARABHO', 'AGBARABHU', 'KARAGBA', 'CHAUFFEUR', 'NGANZI', 'HOTEL', 'DOKO', 'MAKOKE', 'KOROGO', 'BETHANIE', 'MANGBE', 'KOKIZA/KOKOLO', 'CITEMISSION', 'KOKOLOCHAUFFEUR']
def dates():
    out = set()
    for m, ds in (('11', range(10, 31)), ('12', range(1, 11))):
        for d in ds:
            for dd in {str(d), f'{d:02d}'}:
                for mm in {m}:
                    for y in ('2026', '26'): out.add(f'{dd}/{mm}/{y}')
    return sorted(out)
DATES = dates()
CANDS = {'equipe': ['DOKO'], 'aire': ['DOKO'], 'agent': AGENTS + [a.replace('-', '') for a in AGENTS], 'quartier': PLACES, 'date_contact': DATES}
def zoneP(z):
    g = z['gray']; b = binz(g, .08); M = z['m']; h, w = g.shape; P = {'gray': g, 'bin': b, 'w': w, 'h': h}
    return P, band_box(P, (M, M, w - M, h - M), h - M - 10)
def one(n):
    res = []
    for k, cands in CANDS.items():
        z = C[n].get((k, 1))
        if z is None: continue
        P, bx = zoneP(z)
        if not bx: continue
        A = atoms(P, bx)
        if not A: continue
        cache = {}; sc = []
        for lab in cands:
            r = align(Pm, A, lab.replace(' ', ''), cache=cache)
            if r: sc.append((r[0], lab, r[1]))
        if not sc: continue
        sc.sort(key=lambda t: -t[0]); best = sc[0]; second = sc[1][0] if len(sc) > 1 else -99
        res.append({'page': n, 'field': k, 'label': best[1], 'score': best[0], 'margin': best[0] - second,
                    'chars': [(np.round(x * 255).astype(np.uint8), int(c), p) for x, c, p in best[2]]})
    return res
if __name__ == '__main__':
    with Pool(2) as p: out = [r for rr in p.map(one, sorted(C), chunksize=4) for r in rr]
    pickle.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else 'labels.pkl', 'wb'))
    import collections; print(len(out), collections.Counter(r['field'] for r in out))
