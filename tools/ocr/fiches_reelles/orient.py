import sys, os, re, glob, subprocess, json
from multiprocessing import Pool
import numpy as np, cv2, pytesseract
from PIL import Image
KEY = re.compile(r'FICHE|SUIVI|LISTAGE|Symptômes|Symptomes|Temp|Village|Sant[eé]|Circonstances|Prénom|contact', re.I)
def score(img):
    s = cv2.resize(img, None, fx=.6, fy=.6)
    t = pytesseract.image_to_string(s, lang='fra', config='--psm 3')
    return len(KEY.findall(t)), t
def deskew(img):
    b = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, 15)
    lines = cv2.HoughLinesP(b, 1, np.pi/1800, 200, minLineLength=img.shape[1]//3, maxLineGap=10)
    if lines is None: return img, 0
    ang = []
    for x1,y1,x2,y2 in lines.reshape(-1,4):
        a = np.degrees(np.arctan2(y2-y1, x2-x1))
        if abs(a) < 6: ang.append(a)
    if not ang: return img, 0
    a = float(np.median(ang)); h, w = img.shape
    M = cv2.getRotationMatrix2D((w/2, h/2), a, 1)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=255), a
ROT = {0: None, 90: cv2.ROTATE_90_CLOCKWISE, 180: cv2.ROTATE_180, 270: cv2.ROTATE_90_COUNTERCLOCKWISE}
def one(p):
    img = cv2.imread(p, 0)
    try:
        o = subprocess.run(['tesseract', p, '-', '--psm', '0'], capture_output=True, text=True).stdout
        r = int(re.search(r'Rotate: (\d+)', o).group(1))
    except Exception: r = 0
    order = [r] + [x for x in (0, 90, 270, 180) if x != r]
    best = None
    for rot in order:
        im = img if ROT[rot] is None else cv2.rotate(img, ROT[rot])
        sc, t = score(im)
        if best is None or sc > best[0]: best = (sc, rot, im, t)
        if sc >= 4: break
    sc, rot, im, t = best
    im, a = deskew(im)
    kind = 'suivi' if re.search(r'SUIVI\s+INDIVIDUEL', t, re.I) else 'listage' if re.search(r'LISTAGE', t, re.I) else 'autre'
    out = 'pages/' + os.path.basename(p)
    cv2.imwrite(out, im)
    return os.path.basename(p), rot, round(a, 2), sc, kind
if __name__ == '__main__':
    files = sorted(glob.glob('raw/*.png'))
    with Pool(2) as pool: res = pool.map(one, files, chunksize=4)
    json.dump(res, open('orient.json', 'w'), indent=0)
    from collections import Counter
    print(Counter(r[4] for r in res)); print([r for r in res if r[4] != 'suivi'])
