import sys, json, pickle, numpy as np; sys.path.insert(0, 'tools')
from label import zoneP, C, Pm; from align import atoms, align
S = json.load(open('lab/ids.json'))
def run(split):
    out = []
    for b, ids in enumerate(S[split]):
        labs = [l.strip() for l in open(f'lab/{"tr" if split == "train" else "te"}{b}.txt')]
        for (n, k), lab in zip(ids, labs):
            if lab == '#': continue
            P, bx = zoneP(C[n][(k, 1)]); A = atoms(P, bx); txt = lab.replace(' ', '')
            r = align(Pm, A, txt) if A else None
            out.append({'page': n, 'field': k, 'label': lab, 'ok': bool(r), 'score': r[0] if r else None,
                        'chars': [(np.round(x * 255).astype(np.uint8), int(c), p) for x, c, p in r[1]] if r else []})
    return out
tr, te = run('train'), run('test')
doko = []
for n in sorted(C):
    if n.startswith('2ee78438'): continue
    for k in ('equipe', 'aire'):
        z = C[n].get((k, 1))
        if z is None: continue
        P, bx = zoneP(z)
        if not bx: continue
        A = atoms(P, bx)
        if not A or not (3 <= len(A['atoms']) <= 9): continue
        r = align(Pm, A, 'DOKO')
        if r and r[0] > -6: doko.append({'page': n, 'field': k, 'label': 'DOKO', 'ok': True, 'score': r[0], 'chars': [(np.round(x * 255).astype(np.uint8), int(c), p) for x, c, p in r[1]]})
pickle.dump({'train': tr, 'test': te, 'doko': doko}, open(sys.argv[2] if len(sys.argv) > 2 else 'real.pkl', 'wb'))
for nm, L in (('train', tr), ('test', te), ('doko', doko)):
    print(nm, len(L), 'zones,', sum(r['ok'] for r in L), 'alignées,', sum(len(r['chars']) for r in L), 'caractères')
