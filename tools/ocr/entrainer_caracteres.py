"""Entraîne un petit réseau de lecture de chiffres manuscrits (0-9, '/', '-') pour l'application.
Données : MNIST (chiffres manuscrits réels) + chiffres dessinés avec 37 polices manuscrites,
déformés (rotation, inclinaison, épaisseur du trait, flou, bruit). Les 6 polices du banc d'essai sont exclues."""
import gzip, os, glob, random, json, base64, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import jax, jax.numpy as jnp
D = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(1); random.seed(1)
CLS = list('0123456789/-ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')
NC = len(CLS)

def idx(path):
    with gzip.open(path) as f: d = f.read()
    if d[2] == 8 and d[3] == 3: n, r, c = np.frombuffer(d[4:16], '>i4'); return np.frombuffer(d[16:], np.uint8).reshape(n, r, c)
    return np.frombuffer(d[8:], np.uint8)

def normalize(ink):
    """ink : tableau float 0..1 (1 = encre), recadré. Même algorithme que normDigit() dans l'application :
    plus grand côté ramené à 20 px, centrage par centre de masse dans 28×28."""
    ys, xs = np.nonzero(ink > .05)
    if len(xs) == 0: return np.zeros((28, 28), np.float32)
    ink = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = ink.shape; s = 20 / max(h, w); nh, nw = max(1, round(h * s)), max(1, round(w * s))
    im = Image.fromarray((ink * 255).astype(np.uint8)).resize((nw, nh), Image.BILINEAR)
    a = np.asarray(im, np.float32) / 255
    tot = a.sum() + 1e-6; cy = (a.sum(1) * np.arange(nh)).sum() / tot; cx = (a.sum(0) * np.arange(nw)).sum() / tot
    out = np.zeros((28, 28), np.float32); oy, ox = int(round(14 - cy)), int(round(14 - cx))
    for y in range(nh):
        yy = y + oy
        if 0 <= yy < 28:
            for x in range(nw):
                xx = x + ox
                if 0 <= xx < 28: out[yy, xx] = a[y, x]
    return out

def augment(a):
    """a : 28×28 float. Rotation, inclinaison, épaisseur, bruit."""
    im = Image.fromarray((a * 255).astype(np.uint8))
    if random.random() < .5: im = im.filter(ImageFilter.MaxFilter(3))
    elif random.random() < .2: im = im.filter(ImageFilter.MinFilter(3))
    sh = random.uniform(-.25, .25); ang = random.uniform(-12, 12); sc = random.uniform(.85, 1.12)
    im = im.transform((28, 28), Image.AFFINE, (1 / sc, sh, -14 * sh + 14 * (1 - 1 / sc), 0, 1 / sc, 14 * (1 - 1 / sc)), resample=Image.BILINEAR)
    im = im.rotate(ang, resample=Image.BILINEAR)
    b = np.asarray(im, np.float32) / 255
    b = normalize(b) if b.max() > 0 else b
    if random.random() < .3: b = np.clip(b + rng.normal(0, .08, b.shape), 0, 1)
    return b.astype(np.float32)

def render(font, ch, size):
    f = ImageFont.truetype(font, size); l, t, r, b = f.getbbox(ch)
    if r - l <= 1 or b - t <= 1: return None
    im = Image.new('L', (r - l + 30, b - t + 30), 0); ImageDraw.Draw(im).text((15 - l, 15 - t), ch, font=f, fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(random.uniform(0, .9))), np.float32) / 255
    return normalize(a)

def synth(fonts, per):
    X, Y = [], []
    for fnt in fonts:
        for ci, ch in enumerate(CLS):
            k = per * (3 if ch in '/-' else 1 if ch.isdigit() else .7)
            k = int(k)
            for _ in range(k):
                a = render(fnt, ch, random.randint(40, 90))
                if a is None or a.max() == 0: continue
                X.append(augment(a)); Y.append(ci)
    return np.array(X), np.array(Y)

def mnist_aug(X, frac):
    out = X.astype(np.float32) / 255; n = int(len(out) * frac); sel = rng.choice(len(out), n, replace=False)
    for i in sel: out[i] = augment(out[i])
    return out

# ---------- modèle : conv 3×3 ×16 → pool → conv 3×3 ×32 → pool → dense 64 → 12
def init(key):
    k = jax.random.split(key, 4); he = lambda k, s, fan: jax.random.normal(k, s) * np.sqrt(2 / fan)
    return {'c1': he(k[0], (3, 3, 1, 32), 9), 'b1': jnp.zeros(32), 'c2': he(k[1], (3, 3, 32, 64), 288), 'b2': jnp.zeros(64),
            'd1': he(k[2], (7 * 7 * 64, 128), 3136), 'e1': jnp.zeros(128), 'd2': he(k[3], (128, NC), 128), 'e2': jnp.zeros(NC)}
def forward(p, x):
    dn = ('NHWC', 'HWIO', 'NHWC')
    x = jax.nn.relu(jax.lax.conv_general_dilated(x, p['c1'], (1, 1), 'SAME', dimension_numbers=dn) + p['b1'])
    x = jax.lax.reduce_window(x, -jnp.inf, jax.lax.max, (1, 2, 2, 1), (1, 2, 2, 1), 'VALID')
    x = jax.nn.relu(jax.lax.conv_general_dilated(x, p['c2'], (1, 1), 'SAME', dimension_numbers=dn) + p['b2'])
    x = jax.lax.reduce_window(x, -jnp.inf, jax.lax.max, (1, 2, 2, 1), (1, 2, 2, 1), 'VALID')
    x = x.reshape(x.shape[0], -1); x = jax.nn.relu(x @ p['d1'] + p['e1']); return x @ p['d2'] + p['e2']
def loss(p, x, y): lg = forward(p, x); return -jnp.mean(jnp.sum(jax.nn.log_softmax(lg) * jax.nn.one_hot(y, NC), -1))
@jax.jit
def step(p, m, v, t, x, y, lr):
    l, g = jax.value_and_grad(loss)(p, x, y)
    m = jax.tree_util.tree_map(lambda a, b: .9 * a + .1 * b, m, g); v = jax.tree_util.tree_map(lambda a, b: .999 * a + .001 * b * b, v, g)
    p = jax.tree_util.tree_map(lambda w, a, b: w - lr * (a / (1 - .9 ** t)) / (jnp.sqrt(b / (1 - .999 ** t)) + 1e-8), p, m, v); return p, m, v, l
predict = jax.jit(lambda p, x: jnp.argmax(forward(p, x), -1))

if __name__ == '__main__':
    t0 = time.time()
    Xm = idx(f'{D}/train-images-idx3-ubyte.gz'); Ym = idx(f'{D}/train-labels-idx1-ubyte.gz'); Xt = idx(f'{D}/t10k-images-idx3-ubyte.gz'); Yt = idx(f'{D}/t10k-labels-idx1-ubyte.gz')
    fonts = sorted(glob.glob(f'{D}/fonts/*.ttf')); random.shuffle(fonts); vf, tf = fonts[:5], fonts[5:]
    Xs, Ys = synth(tf, 34); Xv, Yv = synth(vf, 10)
    bench = sorted(glob.glob('/home/claude/hw/fonts/*.ttf')); Xb, Yb = synth(bench, 10)
    print('données', len(Xm), len(Xs), 'synthétiques', f'{time.time()-t0:.0f}s')
    X = np.concatenate([mnist_aug(Xm, .5), Xs, Xs]); Y = np.concatenate([Ym, Ys, Ys]).astype(np.int32)
    p = init(jax.random.PRNGKey(0)); m = jax.tree_util.tree_map(jnp.zeros_like, p); v = jax.tree_util.tree_map(jnp.zeros_like, p); t = 0
    ev = lambda X, Y: float(np.mean(np.concatenate([np.array(predict(p, jnp.array(X[i:i + 2000, ..., None]))) for i in range(0, len(X), 2000)]) == Y))
    for ep in range(7):
        perm = rng.permutation(len(X)); lr = 2e-3 if ep < 4 else 6e-4
        for i in range(0, len(X) - 255, 256):
            b = perm[i:i + 256]; t += 1; p, m, v, l = step(p, m, v, t, jnp.array(X[b, ..., None]), jnp.array(Y[b]), lr)
        pb = np.concatenate([np.array(predict(p, jnp.array(Xb[i:i + 2000, ..., None]))) for i in range(0, len(Xb), 2000)])
        ci = lambda a: np.array([CLS[k].lower() for k in a]); dg = Yb < 12
        print(f'époque {ep+1} perte {float(l):.3f} · MNIST {ev(Xt/255.,Yt):.4f} · polices non vues {ev(Xv,Yv):.4f} · banc chiffres {np.mean(pb[dg]==Yb[dg]):.4f} · banc lettres (sans casse) {np.mean(ci(pb[~dg])==ci(Yb[~dg])):.4f} · {time.time()-t0:.0f}s', flush=True)
    # export : poids quantifiés sur 8 bits (échelle par tenseur)
    out = {'classes': ''.join(CLS), 'layers': {}}
    for k, w in p.items():
        w = np.array(w, np.float32); sc = float(np.abs(w).max() / 127 or 1); q = np.clip(np.round(w / sc), -127, 127).astype(np.int8)
        out['layers'][k] = {'shape': list(w.shape), 'scale': sc, 'data': base64.b64encode(q.tobytes()).decode()}
    json.dump(out, open(f'{D}/chars-model.json', 'w')); print('modèle', os.path.getsize(f'{D}/chars-model.json'), 'octets')
    np.save(f'{D}/sample_in.npy', Xb[:20]); np.save(f'{D}/sample_out.npy', np.array(forward(p, jnp.array(Xb[:20, ..., None]))))
