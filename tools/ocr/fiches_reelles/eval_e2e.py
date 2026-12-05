"""Évaluation de bout en bout sur les zones de test (dossier mis de côté) : lecture d'un champ entier,
comme l'application : bande d'écriture → découpage → réseau. Compare découpage ancien/nouveau et réseau ancien/nouveau."""
import sys, json, pickle, re, numpy as np; sys.path.insert(0, 'tools')
from realpipe import load_model, char_read, probs, CLS
from label import zoneP, C, PLACES
from align import atoms, align
S = json.load(open('lab/ids.json'))
def lev(a, b):
    p = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        c = [i]
        for j in range(1, len(b) + 1): c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] != b[j - 1])))
        p = c
    return p[-1]
OLD = dict(); NEW = dict(close=3, ov=.25, frag=True, ratio=2.0, unit=.9, tiny=.3)
def read(Pm, z, kind, seg, kbin):
    from zread import binz; from realpipe import band_box
    g = z['gray']; b = binz(g, kbin); M = z['m']; h, w = g.shape; P = {'gray': g, 'bin': b, 'w': w, 'h': h}
    bx = band_box(P, (M, M, w - M, h - M), h - M - 10)
    if not bx: return ''
    mode = 'num' if kind == 'num' else 'alpha'
    sg = char_read(P, bx, mode, **seg)
    if not sg: return ''
    xs = [q['x'] for q in sg if 'x' in q]
    if not xs: return ''
    pr = probs(Pm, np.array(xs)); mask = np.array([(i < 12) if mode == 'num' else (i >= 12) for i in range(64)]); out = ''; j = 0
    for q in sg:
        if 'sep' in q: out += q['sep']; continue
        out += CLS[int((pr[j] * mask).argmax())]; j += 1
    return out
def normt(s, kind): return re.sub(r'[^0-9/]', '', s) if kind == 'num' else re.sub(r'[^A-Z]', '', s.upper())
def main(models):
    zones = []
    for b, ids in enumerate(S['test']):
        for (n, k), lab in zip(ids, [l.strip() for l in open(f'lab/te{b}.txt')]):
            if lab != '#': zones.append((n, k, lab))
    print(len(zones), 'zones de test')
    for name, path in models:
        Pm = load_model(path)
        for sname, seg, kb in (('découpage actuel', OLD, .3), ('découpage réglé', NEW, .08)):
            E = N = ex = 0; byk = {}
            for n, k, lab in zones:
                kind = 'num' if k in ('telephone', 'date_contact') else 'alpha'
                r = normt(read(Pm, C[n][(k, 1)], kind, seg, kb), kind); t = normt(lab, kind)
                e = lev(r, t); E += e; N += len(t); ex += r == t
                d = byk.setdefault(kind, [0, 0, 0]); d[0] += e; d[1] += len(t); d[2] += r == t
            print(f'{name:14s} {sname:16s} · caractères justes {1 - E / N:.0%} · champs exacts {ex}/{len(zones)}'
                  + ''.join(f' · {k} {1 - v[0] / v[1]:.0%} ({v[2]} exacts)' for k, v in byk.items()), flush=True)
        # lieux : choix dans le lexique (comme la correction par noms connus de l'application)
        ok = tot = 0
        for n, k, lab in zones:
            if k != 'quartier': continue
            from zread import binz; from realpipe import band_box
            z = C[n][(k, 1)]; P, bx = zoneP(z); A = atoms(P, bx) if bx else None
            if not A: tot += 1; continue
            cache = {}; sc = [(r[0], c) for c in PLACES for r in [align(Pm, A, c, cache=cache)] if r]
            tot += 1; ok += bool(sc) and max(sc)[1].replace('/', '') == lab.replace('/', '')
        print(f'{name:14s} lieux reconnus via le lexique : {ok}/{tot}', flush=True)
if __name__ == '__main__':
    main([('réseau actuel', '/home/claude/app/lib/chars-model.json')] + [(a, b) for a, b in zip(sys.argv[1::2], sys.argv[2::2])])
