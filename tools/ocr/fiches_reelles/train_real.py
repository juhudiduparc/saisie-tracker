"""Réentraînement du réseau de caractères avec les vraies fiches de la ZS Watsa.
Part du réseau actuel (lib/chars-model.json) et mélange : MNIST, caractères synthétiques (polices manuscrites)
et caractères réels découpés sur les fiches (suréchantillonnés et déformés). Évalue sur des fiches mises de côté."""
import sys, os, json, pickle, base64, random, time, glob, numpy as np
sys.path.insert(0, '/home/claude/dig'); sys.path.insert(0, '/home/claude/real/tools')
import train2 as T
import jax, jax.numpy as jnp
from realpipe import load_model
CLS = T.CLS; NC = T.NC; rng = np.random.default_rng(7); random.seed(7)

def real_xy(recs, min_ink=12):
    X, Y = [], []
    for r in recs:
        for x, c, p in r['chars']:
            a = x.astype(np.float32) / 255
            if a.sum() < min_ink: continue
            ch = CLS[c]
            if ch.isalpha():  # majuscule par défaut : les fiches sont écrites en capitales
                c = CLS.index(ch.upper())
            X.append(a); Y.append(c)
    return np.array(X, np.float32), np.array(Y, np.int32)

def main(real_path, out_path, epochs=4, rep=15, seed_model='/home/claude/app/lib/chars-model.json'):
    t0 = time.time(); R = pickle.load(open(real_path, 'rb'))
    Xr, Yr = real_xy(R['train'] + R['doko']); Xt, Yt = real_xy(R['test'], 0)
    print('réels : entraînement', len(Xr), '· test', len(Xt), flush=True)
    Xm = T.idx(f'{T.D}/train-images-idx3-ubyte.gz'); Ym = T.idx(f'{T.D}/train-labels-idx1-ubyte.gz')
    Xmt = T.idx(f'{T.D}/t10k-images-idx3-ubyte.gz') / 255.; Ymt = T.idx(f'{T.D}/t10k-labels-idx1-ubyte.gz')
    fonts = sorted(glob.glob(f'{T.D}/fonts/*.ttf')); Xs, Ys = T.synth(fonts, 14)
    bench = sorted(glob.glob('/home/claude/hw/fonts/*.ttf')); Xb, Yb = T.synth(bench, 6)
    print('synthétiques', len(Xs), f'{time.time()-t0:.0f}s', flush=True)
    Xra = np.concatenate([np.array([T.augment(a) for a in Xr]) for _ in range(rep)]); Yra = np.tile(Yr, rep)
    X = np.concatenate([T.mnist_aug(Xm, .5)[:30000], Xs, Xra]); Y = np.concatenate([Ym[:30000], Ys, Yra]).astype(np.int32)
    P0 = load_model(seed_model); p = {k: jnp.array(v) for k, v in P0.items()}
    m = jax.tree_util.tree_map(jnp.zeros_like, p); v = jax.tree_util.tree_map(jnp.zeros_like, p); t = 0
    pred = lambda p, X: np.concatenate([np.array(T.predict(p, jnp.array(X[i:i + 2000, ..., None]))) for i in range(0, len(X), 2000)]) if len(X) else np.array([])
    ci = lambda a: np.array([CLS[k].lower() for k in a])
    def report(tag):
        pr = pred(p, Xt); pb = pred(p, Xb); dg = Yb < 12
        print(f'{tag} · réel test {np.mean(ci(pr) == ci(Yt)):.3f} (chiffres {np.mean(pr[Yt < 12] == Yt[Yt < 12]):.3f}, lettres {np.mean(ci(pr[Yt >= 12]) == ci(Yt[Yt >= 12])):.3f})'
              f' · MNIST {np.mean(pred(p, Xmt) == Ymt):.4f} · polices banc chiffres {np.mean(pb[dg] == Yb[dg]):.3f} lettres {np.mean(ci(pb[~dg]) == ci(Yb[~dg])):.3f} · {time.time()-t0:.0f}s', flush=True)
    report('départ')
    for ep in range(epochs):
        perm = rng.permutation(len(X)); lr = 6e-4 if ep < epochs - 1 else 2e-4
        for i in range(0, len(X) - 255, 256):
            b = perm[i:i + 256]; t += 1; p, m, v, l = T.step(p, m, v, t, jnp.array(X[b, ..., None]), jnp.array(Y[b]), lr)
        report(f'époque {ep + 1}')
    out = {'classes': CLS, 'layers': {}}
    for k, w in p.items():
        w = np.array(w, np.float32); sc = float(np.abs(w).max() / 127 or 1); q = np.clip(np.round(w / sc), -127, 127).astype(np.int8)
        out['layers'][k] = {'shape': list(w.shape), 'scale': sc, 'data': base64.b64encode(q.tobytes()).decode()}
    json.dump(out, open(out_path, 'w')); print('modèle', out_path, os.path.getsize(out_path), 'octets')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4)
