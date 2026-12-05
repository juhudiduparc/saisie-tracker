import json, re, unicodedata
def nz(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
def find(W, pat, cond=lambda w: True):
    r = [w for w in W if re.fullmatch(pat, nz(w[0]).strip(':.,')) and cond(w)]
    return sorted(r, key=lambda w: (w[2], w[1]))
def zones(W, w_img, h_img):
    """Zones manuscrites de la fiche de suivi individuel (coordonnées page redressée, 150 dpi)."""
    Z = {}; top = lambda w: w[2] < h_img * .45
    eq = find(W, r'equipe', top); qv = find(W, r'quartier/?village|quartier.*', top)
    tel = find(W, r'telephone', lambda w: top(w) and w[1] < w_img * .35)
    com = find(W, r'communautaire', top)
    aires = find(W, r'aire', lambda w: top(w) and w[1] > w_img * .3 and w[2] > h_img * .15)
    aire = []
    for a in aires:
        c = [w for w in W if nz(w[0]).strip(':.').startswith('sant') and 0 < w[1] - a[1] < 200 and abs(w[2] - a[2]) < 15]
        if c: aire = [c[0]]; break
    cont = find(W, r'contact', lambda w: top(w) and w[1] > w_img * .4 and w[2] > h_img * .2)
    def right(lbl, x1, key, dy=-14, hh=40):
        x, y, w, h = lbl[1], lbl[2], lbl[3], lbl[4]; yc = y + h // 2
        Z[key] = [x + w + 4, yc - 30, x1, yc + 9]
    nomag = find(W, r'nom', lambda w: top(w) and w[1] > w_img * .3)
    xmid = (nomag[0][1] - 10) if nomag else int(w_img * .43)
    if eq: right(eq[0], xmid, 'equipe')
    if qv: right(qv[0], (aires[0][1] - 12) if aires else xmid, 'quartier')
    if tel: right(tel[0], xmid, 'telephone')
    if com: right(com[0], int(w_img * .9), 'agent')
    if aire: right(aire[0], int(w_img * .9), 'aire')
    if cont: right(sorted(cont, key=lambda w: w[2])[0], int(w_img * .9), 'date_contact')
    # tableau : colonnes repérées par les en-têtes
    age = find(W, r'age'); sexe = find(W, r'sexe'); stat = find(W, r'statut'); cont2 = find(W, r'contaminante')
    symp = find(W, r'symptomes')
    if age and sexe and cont2:
        y0 = max(cont2[0][2] + cont2[0][4], age[0][2] + age[0][4] + 25) + 6; y1 = y0 + 95
        xa, xs = age[0][1], sexe[0][1]
        xl = max(0, cont2[0][1] - 40)
        xn = (age[0][1] - int((xs - xa) * 2.6))
        Z['contaminant'] = [xl, y0, xn - 4, y1]
        Z['contact'] = [xn, y0, xa - 6, y1]
        Z['age'] = [xa - 8, y0, xs - 4, y0 + 50]
        Z['sexe'] = [xs - 6, y0, xs + (xs - xa) - 2, y0 + 50]
        if stat: Z['vaccin'] = [stat[0][1] - 10, y0, (symp[0][1] - 8) if symp else stat[0][1] + 90, y0 + 55]
    return Z
