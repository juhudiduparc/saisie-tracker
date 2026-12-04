"""Génère de fausses fiches remplies à la main (polices manuscrites) et abîmées comme des photos de téléphone."""
import random, json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
random.seed(7); np.random.seed(7)
D = os.path.dirname(os.path.abspath(__file__))
HW = [os.path.join(D, 'fonts', f) for f in ['Caveat.ttf', 'IndieFlower.ttf', 'Kalam.ttf', 'PatrickHand.ttf', 'ShadowsIntoLight.ttf', 'ReenieBeanie.ttf']]
PR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; PRB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NOMS = ['KAHINDO Marie', 'Paluku Jean', 'MASIKA Rose', 'Kambale Eric', 'Muhindo Paul', 'KAVIRA Esther', 'Sikuli Anne', 'Mumbere Josué', 'Kasereka David', 'Mbusa Pascal', 'Ndungo Claire', 'Vahwere Grace']
VILL = ['Durba', 'Mungbere', 'Kokiza', 'Arumbi', 'Watsa centre', 'Gombari', 'Tora', 'Kalimva']
W, H = 1700, 2300

def hw_text(img, xy, text, font, size, ink, rot=None):
    f = ImageFont.truetype(font, size)
    l, t, r, b = f.getbbox(text)
    tile = Image.new('L', (r - l + 40, b - t + 40), 0)
    ImageDraw.Draw(tile).text((20 - l, 20 - t), text, font=f, fill=255)
    tile = tile.rotate(rot if rot is not None else random.uniform(-4, 4), expand=True, resample=Image.BICUBIC)
    col = Image.new('RGB', tile.size, ink)
    img.paste(col, (int(xy[0]), int(xy[1] - tile.size[1] / 2)), tile)

def mark(dr, box, kind, ink):
    x0, y0, x1, y1 = box; j = lambda: random.uniform(-3, 3); w = random.choice([3, 4, 5])
    if kind == 'x':
        dr.line([(x0 + 2 + j(), y0 + 2 + j()), (x1 - 2 + j(), y1 - 2 + j())], fill=ink, width=w)
        dr.line([(x1 - 2 + j(), y0 + 2 + j()), (x0 + 2 + j(), y1 - 2 + j())], fill=ink, width=w)
    else:
        dr.line([(x0 + 3, (y0 + y1) / 2 + j()), ((x0 + x1) / 2 + j(), y1 - 2), (x1 + 8 + j(), y0 - 10 + j())], fill=ink, width=w)

def form(title, rows, gt, seed):
    random.seed(seed)
    img = Image.new('RGB', (W, H), (250, 249, 244)); dr = ImageDraw.Draw(img)
    fP = ImageFont.truetype(PR, 34); fT = ImageFont.truetype(PRB, 42)
    dr.text((90, 80), 'RÉPUBLIQUE DÉMOCRATIQUE DU CONGO · ZS WATSA', font=ImageFont.truetype(PR, 28), fill=(30, 30, 30))
    dr.text((90, 140), title, font=fT, fill=(10, 10, 10))
    font = random.choice(HW); ink = random.choice([(20, 40, 130), (25, 25, 30), (30, 50, 110)])
    size = random.randint(46, 58) if 'Reenie' not in font else random.randint(60, 70)
    y = 280
    for r in rows:
        lab = r['label'] + ' :'
        dr.text((90, y), lab, font=fP, fill=(15, 15, 15))
        lx = 90 + fP.getlength(lab) + 20
        if r.get('opts'):
            x = lx; boxes = []
            for o in r['opts']:
                dr.rectangle([x, y + 4, x + 30, y + 34], outline=(20, 20, 20), width=3)
                dr.text((x + 42, y), o, font=fP, fill=(15, 15, 15)); boxes.append((x, y + 4, x + 30, y + 34, o))
                x += 42 + fP.getlength(o) + 50
                if x > W - 300: x = lx; y += 60
            if r.get('value') is not None:
                bx = boxes[r['opts'].index(r['value'])]
                if random.random() < .8: mark(dr, bx[:4], random.choice(['x', 'v']), ink)
                else:
                    ox = bx[0] + 42; ow = fP.getlength(bx[4])
                    dr.ellipse([ox - 14, bx[1] - 14, ox + ow + 14, bx[3] + 12], outline=ink, width=4)
        else:
            x1 = W - 110
            for xx in range(int(lx), x1, 14): dr.line([(xx, y + 40), (xx + 6, y + 40)], fill=(90, 90, 90), width=2)
            if r.get('value'):
                hw_text(img, (lx + random.randint(10, 80), y + 16 + random.randint(-8, 6)), r['value'], font, size, ink)
        y += random.randint(112, 130)
    # dégradations photo
    a = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    light = 0.70 + 0.30 * (xx / W * random.uniform(.4, 1) + yy / H * random.uniform(0, .6)) / 1.6
    cx, cy = random.uniform(0, W), random.uniform(0, H)
    shadow = 1 - 0.28 * np.exp(-(((xx - cx) / (W * .35)) ** 2 + ((yy - cy) / (H * .25)) ** 2))
    a = a * (light * shadow)[..., None] + np.random.normal(0, 7, a.shape)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    img = img.rotate(random.uniform(-3, 3), expand=True, fillcolor=(70, 60, 50), resample=Image.BICUBIC)
    m = 40; w2, h2 = img.size
    q = (random.uniform(0, m), random.uniform(0, m), random.uniform(0, m), h2 - random.uniform(0, m), w2 - random.uniform(0, m), h2 - random.uniform(0, m), w2 - random.uniform(0, m), random.uniform(0, m))
    img = img.transform((w2, h2), Image.QUAD, q, resample=Image.BICUBIC)
    img = img.filter(ImageFilter.GaussianBlur(random.uniform(.5, 1.1)))
    tw = random.randint(1200, 1500); img = img.resize((tw, int(img.size[1] * tw / img.size[0])), Image.LANCZOS)
    return img, os.path.basename(font)

def vad(i):
    nom = random.choice(NOMS); tel = '08' + ''.join(random.choice('0123456789') for _ in range(8)); men = str(random.randint(1, 450))
    h, f, e = str(random.randint(0, 6)), str(random.randint(0, 7)), str(random.randint(0, 4))
    rows = [dict(label='Numéro ménage', value=men), dict(label='Nom du chef de ménage', value=nom), dict(label='Téléphone', value=tel[:4] + ' ' + tel[4:7] + ' ' + tel[7:]), dict(label='Homme', value=h), dict(label='Femme', value=f), dict(label='Enfant de < 5 ans', value=e)]
    gt = {'VitdJLgwZGP': men, 'ZrDlucWyBLL': nom, 'pCL3QDmn8VL': tel, 'GA8RQ9Jif6x': h, 'c6YybKix34l': f, 'seqGQW4JXvo': e}
    return 'MVE - FICHE DE VISITE À DOMICILE', rows, gt, 'bPjiA2vJKeW:'

def con(i):
    nom = random.choice(NOMS); age = str(random.randint(2, 75)); sexe = random.choice(['Masculin', 'Feminin'])
    rel = random.choice([('Parent', 'P'), ('Enfant', 'E'), ('Fratrie', 'F'), ('Voisinage', 'V')]); d = random.randint(1, 28); mo = random.randint(9, 11)
    ds = random.choice([f'{d:02d}/{mo:02d}/2026', f'{d}/{mo}/26', f'{d:02d}-{mo:02d}-2026'])
    tel = '09' + ''.join(random.choice('0123456789') for _ in range(8)); vil = random.choice(VILL); chef = random.choice(NOMS)
    rows = [dict(label='Nom et prénom du contact', value=nom), dict(label='Age(ans)', value=age), dict(label='Sexe', opts=['Masculin', 'Feminin'], value=sexe),
            dict(label='Relation avec le contact', opts=['Parent', 'Enfant', 'Fratrie', 'Voisinage'], value=rel[0]), dict(label='Date de dernier contact avec le cas source', value=ds),
            dict(label='Téléphone', value=tel), dict(label='Village/Quartier', value=vil), dict(label='Chef de famille', value=chef)]
    gt = {'luaR4AtJPBC': nom, 'ANjgCylgyBb': age, 'a4OXn5u2eJy': sexe, 'doL36yFlRUG': rel[1], 'rFE7EHPn5S8': f'2026-{mo:02d}-{d:02d}', 'pZdBAvSrCDl': tel, 'WjYvI3l1i1r': vil, 'MDYb4IIopc6': chef}
    return "MVE - FICHE D'IDENTIFICATION ET SUIVI INDIVIDUEL DES CONTACTS", rows, gt, 'wyLS271t8Id:'

def suivi(i):
    d = random.randint(1, 28); vu = random.random() < .7; t = str(random.randint(36, 39))
    rows = [dict(label='Date de suivi', value=f'{d:02d}/11/2026'), dict(label='Le contact a été vu?', opts=['Oui', 'Non'], value='Oui' if vu else 'Non')]
    gt = {'YErKiJ9fvXj': f'2026-11-{d:02d}', 'a9PXWLKqQQG': 'true' if vu else 'false'}
    if vu:
        sy = random.choice(['Oui', 'Non']); rows += [dict(label='Température', value=t), dict(label='Le contact présente-t-il un ou plusieurs symptômes ?', opts=['Oui', 'Non', 'Je ne sais pas'], value=sy)]
        gt.update({'HeM3XSBCGlD': t, 'L0lvdD4XWzk': sy[0]})
    else:
        ra = random.choice([('Absence', 'Ab'), ('Déplacé', 'D'), ('Jamais vu', 'JV')])
        rows += [dict(label='Contact non vu - Raisons', opts=['Absence', 'Déplacé', 'Jamais vu'], value=ra[0])]; gt['HLR2jTQTUJN'] = ra[1]
    return 'MVE - CONTACTS : SUIVI JOURNALIER DES CONTACTS', rows, gt, 'wyLS271t8Id:YIebrtM7xO2'

if __name__ == '__main__':
    out = os.path.join(D, 'set'); os.makedirs(out, exist_ok=True); meta = []
    k = 0
    for gen, n in [(vad, 6), (con, 8), (suivi, 6)]:
        for i in range(n):
            k += 1; title, rows, gt, tpl = gen(i); img, font = form(title, rows, gt, 100 + k)
            name = f'f{k:02d}.jpg'; img.save(os.path.join(out, name), quality=random.randint(55, 75))
            meta.append({'file': name, 'tpl': tpl, 'font': font, 'gt': gt})
    json.dump(meta, open(os.path.join(out, 'gt.json'), 'w'), ensure_ascii=False, indent=1)
    print(k, 'fiches')
