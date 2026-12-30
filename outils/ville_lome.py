# Lomé pour le projet Godot, relevée sur un plan papier au 1:60 000 (coordonnées en pixels du plan, réduites pour le jeu)
# Écrit donnees/lome.bin (routes), textures/zones.png (eau, sable, herbe) et donnees/lome.json (rues, carrefours, bâtiments, plantes, objets)
import os, json, math, random, zlib, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(ICI, "..", "godot"); R = random.Random(7)
E = 1.9; OX, OY = 640, 660; T = lambda p: ((p[0] - OX) * E, (p[1] - OY) * E) # 1 pixel du plan = 1,9 m de jeu ; nord en haut (-y)
X0, Y0 = T((150, 215)); X1, Y1 = T((1235, 1075)); RES = 1.25
BD, AV, PA, SA, PI = 0, 1, 2, 3, 4; LARG = {BD: 13., AV: 8., PA: 5.6, SA: 4.4, PI: 21.} # boulevard à terre-plein, avenue, rue pavée, rue de sable, piste
ROUTES = [ # nom, type, points du plan
 ("Boulevard de la République", BD, [(214, 1026), (280, 1001), (345, 978), (412, 952), (480, 928), (520, 916), (578, 897), (625, 882), (688, 860)]),
 ("Boulevard du Mono", BD, [(688, 860), (790, 824), (890, 792), (1005, 757), (1047, 744), (1128, 716), (1172, 668), (1215, 620), (1228, 617)]),
 ("Boulevard du 13 Janvier", BD, [(345, 978), (335, 915), (333, 860), (375, 812), (410, 775), (448, 752), (500, 739), (575, 742), (612, 750), (665, 796), (688, 860)]),
 ("Avenue de la Victoire", BD, [(375, 812), (358, 745), (330, 688), (280, 632), (232, 580)]),
 ("Avenue du RPT", BD, [(232, 580), (230, 470), (232, 362)]),
 ("Boulevard du 30 Août", BD, [(232, 362), (240, 300), (258, 232)]),
 ("Boulevard Eyadéma", BD, [(432, 252), (470, 330), (495, 380), (540, 455), (590, 545), (597, 582)]),
 ("Avenue des Nations", BD, [(597, 582), (590, 650), (575, 742)]), ("Avenue de la Gare", AV, [(575, 742), (566, 795), (470, 828), (400, 880), (335, 915)]),
 ("Boulevard de la Paix", BD, [(597, 582), (645, 578), (700, 555), (752, 533), (764, 446), (830, 366), (930, 256)]),
 ("Boulevard Jean-Paul II", AV, [(640, 232), (650, 310), (657, 380), (637, 480), (619, 583)]), ("Rue de Forever", AV, [(490, 370), (570, 335), (650, 310)]),
 ("Avenue de l'Université", AV, [(230, 455), (300, 443), (410, 412), (500, 392)]), ("Boulevard de l'Oti", AV, [(752, 533), (795, 550), (890, 500), (1010, 478), (1062, 540), (1132, 620), (1128, 716)]),
 ("Boulevard Houphouët-Boigny", AV, [(612, 750), (690, 700), (760, 652), (850, 602), (960, 570), (1062, 540)]), ("Avenue d'Akodésséwa", AV, [(1062, 540), (1052, 640), (1047, 744)]),
 ("Avenue de Bè", AV, [(795, 550), (752, 635), (760, 652), (790, 700), (825, 748), (819, 816)]), ("Avenue de Tokoin", AV, [(232, 620), (325, 585), (462, 575), (500, 535), (555, 508), (572, 512)]),
 ("Avenue du Grand Marché", AV, [(410, 412), (424, 500), (436, 640), (448, 752), (470, 828), (520, 916)]), ("Rue de Dékon", AV, [(462, 575), (482, 660), (500, 739), (522, 812), (540, 909)]),
 ("Rue du Commerce", PA, [(566, 795), (565, 850), (578, 897)]), ("Rue de Kodjoviakopé", PA, [(214, 872), (333, 856)]), ("Rue de l'Océan", PA, [(214, 962), (337, 925)]),
 ("Rue des Cocotiers", PA, [(612, 860), (690, 832), (822, 790), (1008, 735), (1049, 715)]), ("Rue d'Amoutivé", PA, [(588, 688), (690, 660), (752, 640)]), ("Rue du Lac", PA, [(778, 690), (880, 668), (975, 640), (1052, 630)]), ("Rue d'Ablogamé", PA, [(858, 598), (882, 690), (905, 783)]),
 ("Rue de Nyékonakpoé", PA, [(214, 795), (290, 778), (362, 762)]), ("Rue des Écoles", SA, [(214, 832), (354, 806)]), ("Rue du Wharf", SA, [(246, 790), (262, 868), (285, 998)]), ("Rue de la Frontière", SA, [(300, 776), (314, 812), (300, 860), (318, 930)]),
 ("Rue de Bassadji", SA, [(690, 700), (735, 755), (755, 812)]), ("Rue du Château d'eau", SA, [(655, 722), (700, 760), (728, 819)]), ("Rue de Gbenyedzi", SA, [(975, 566), (1000, 640), (1008, 735)]), ("Rue de Souza", SA, [(905, 720), (1005, 690), (1050, 680)]),
 ("Rue de Hédzranawoé", PA, [(645, 262), (718, 232), (742, 292), (775, 322), (838, 356)]), ("Rue du Marché", PA, [(652, 306), (716, 300), (742, 292)]), ("Rue du Séminaire", SA, [(716, 300), (735, 365), (764, 446)]), ("Rue Nord", PA, [(775, 322), (735, 398), (708, 452), (640, 470)]), ("Rue de Noukafou", PA, [(708, 452), (764, 446)]),
 ("Rue de Lomé II", PA, [(440, 268), (530, 248), (640, 232)]), ("Rue des Étudiants", PA, [(258, 232), (340, 240), (432, 252)]), ("Rue des Manguiers", PA, [(572, 334), (590, 385), (612, 440), (637, 480)]), ("Rue de Djidjolé", PA, [(520, 425), (585, 445), (612, 440)]),
 ("Rue de Klikamé", SA, [(300, 443), (310, 505), (325, 585)]), ("Rue de Casablanca", PA, [(231, 520), (310, 505), (424, 500), (500, 480), (552, 476)]), ("Rue du Stade", SA, [(424, 455), (470, 450), (530, 438)]), ("Rue de l'Hôpital", SA, [(436, 640), (478, 640), (592, 628)]), ("Rue Doulassamé", SA, [(355, 740), (400, 700), (442, 700), (491, 700)]),
 ("Route de l'aéroport", AV, [(930, 256), (962, 262), (995, 290)]), ("Piste", PI, [(806, 500), (1022, 254)]), ("Route du port", AV, [(1172, 668), (1200, 690), (1226, 702)]),
]
RONDS = [("colombe", (597, 582), 15., 8.5), ("lions", (232, 362), 15., 8.5)] # monument, centre, rayon de l'îlot, demi-largeur de l'anneau
LAGUNE = [([(150, 752), (240, 742), (330, 722), (358, 712)], 11), ([(358, 712), (420, 694), (500, 668), (590, 640), (640, 612)], 4.5), ([(640, 610), (700, 594), (745, 582)], 14), ([(745, 582), (790, 572)], 5), ([(790, 572), (900, 552), (1025, 528)], 10)]
COTE = [(100, 1078), (214, 1045), (345, 1000), (480, 951), (625, 908), (690, 886), (790, 850), (890, 820), (1005, 792), (1100, 782), (1160, 742), (1185, 712), (1260, 700)]
def courbe(P, pas=4.): # courbe de Catmull-Rom échantillonnée
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); L = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; k = .55; n = max(2, int(np.hypot(*(c - b)) / pas)); m0, m1 = (c - a) * k, (d - b) * k; l = np.hypot(*(c - b)); m0 *= min(1, l / max(1e-6, np.hypot(*m0))); m1 *= min(1, l / max(1e-6, np.hypot(*m1)))
        for t in np.arange(n) / n: L.append((2 * t ** 3 - 3 * t * t + 1) * b + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * c + (t ** 3 - t * t) * m1)
    return np.array(L + [P[-2]])
L = [(n, t, courbe([T(p) for p in q])) for n, t, q in ROUTES]
W, H = int((X1 - X0) / RES), int((Y1 - Y0) / RES); gx, gy = X0 + (np.arange(W) + .5) * RES, Y0 + (np.arange(H) + .5) * RES
def champ(P, marge, w=W, h=H, res=RES): # distance signée à une ligne brisée, et distance le long, autour de la ligne seulement
    d = np.full((h, w), 1e4, "f4"); s = np.zeros((h, w), "f4"); sg = np.ones((h, w), "f4"); cum = 0.; x, y = X0 + (np.arange(w) + .5) * res, Y0 + (np.arange(h) + .5) * res
    for (ax, ay), (bx, by) in zip(P[:-1], P[1:]):
        l = math.hypot(bx - ax, by - ay); i0, i1 = [int(np.clip((v - X0) / res, 0, w)) for v in (min(ax, bx) - marge, max(ax, bx) + marge)]; j0, j1 = [int(np.clip((v - Y0) / res, 0, h)) for v in (min(ay, by) - marge, max(ay, by) + marge)]
        if l < 1e-6 or i0 >= i1 or j0 >= j1: continue
        q = np.s_[j0:j1, i0:i1]; X, Y = np.meshgrid(x[i0:i1], y[j0:j1]); ux, uy = (bx - ax) / l, (by - ay) / l; u = np.clip((X - ax) * ux + (Y - ay) * uy, 0, l); D = np.hypot(X - ax - u * ux, Y - ay - u * uy); t = D < d[q]; d[q] = np.where(t, D, d[q]); s[q] = np.where(t, cum + u, s[q]); sg[q] = np.where(t, np.sign(-(X - ax) * uy + (Y - ay) * ux), sg[q]); cum += l
    return d, s, sg
# ------------------------------------------------------------------ carte des routes : bord, longueur, milieu, type + distance au carrefour
e1 = np.full((H, W), 60., "f4"); e2 = e1.copy(); al = np.zeros((H, W), "f4"); mi = np.full((H, W), 60., "f4"); ty = np.zeros((H, W), "f4")
for n, t, P in L:
    d, s, sg = champ(P, 62); e = d - LARG[t]; a = e < e1; e2 = np.where(a, e1, np.minimum(e2, e)); al = np.where(a, s, al); mi = np.where(a, d * sg, mi); ty = np.where(a, t, ty); e1 = np.where(a, e, e1)
k = 9.; h = np.clip(k - np.abs(e2 - e1), 0, k) / k; e = e1 - h * h * k * .25; e = np.where(ty == PI, e1, e); aut = e2 # coins de rue arrondis
X, Y = np.meshgrid(gx, gy)
for n, c, r, hw in RONDS:
    c = T(c); d = np.hypot(X - c[0], Y - c[1]); an = np.abs(d - r - hw) - hw; dedans = d < r + hw; e = np.where(dedans, an, np.minimum(e, an)); ici = d < r + 2 * hw + .5; aut = np.where(ici, -5, np.minimum(aut, np.maximum(an, -5))); ty = np.where(ici, AV, ty); al = np.where(ici, np.arctan2(Y - c[1], X - c[0]) * (r + hw), al); mi = np.where(ici, d - r - hw, mi)
carte = np.stack([np.clip(e, -24, 40), np.where(e < 14, al, 0), np.where(e < 14, mi, 60), ty * 32 + np.clip(np.round((aut + 6) * 4) / 4, 0, 30)], -1); carte[..., :3] = np.round(carte[..., :3] * 32) / 32
open(os.path.join(G, "donnees", "lome.bin"), "wb").write(zlib.compress(carte.astype("<f2").tobytes(), 9))
# ------------------------------------------------------------------ zones : eau (distance au bord), sable, herbe, quartier dense
RZ = 2.5; w, h_ = int((X1 - X0) / RZ), int((Y1 - Y0) / RZ); zx, zy = np.meshgrid(X0 + (np.arange(w) + .5) * RZ, Y0 + (np.arange(h_) + .5) * RZ); eau = np.full((h_, w), 1e3, "f4")
for q, l in LAGUNE: d, _, _ = champ(courbe([T(p) for p in q]), 80, w, h_, RZ); eau = np.minimum(eau, d - l * E * (1 + .0))
C = courbe([T(p) for p in COTE]); mer = zy - np.interp(zx, C[:, 0], C[:, 1]); mer = -mer * .93; eau = np.minimum(eau, mer)
def poly(q): # intérieur d'un polygone, bords adoucis
    from PIL import ImageDraw; im = Image.new("L", (w, h_)); ImageDraw.Draw(im).polygon([((T(p)[0] - X0) / RZ, (T(p)[1] - Y0) / RZ) for p in q], fill=255); from PIL import ImageFilter; return np.array(im.filter(ImageFilter.GaussianBlur(3)), "f4") / 255
sable = np.clip((62 - mer) / 24, 0, 1); herbe = np.maximum.reduce([poly([(300, 250), (425, 270), (480, 385), (330, 420), (300, 330)]), poly([(780, 480), (1000, 215), (1090, 215), (1060, 330), (830, 540)]), poly([(1062, 215), (1235, 215), (1235, 330), (1062, 330)]) * .7, np.clip((14 - eau) / 10, 0, 1) * (mer > 90)])
Image.fromarray(np.stack([np.clip(128 - eau * 4, 0, 255), sable * 255, herbe * 255], -1).astype("u1"), "RGB").save(os.path.join(G, "textures", "zones.png"))
lit = lambda M_, x, y, r: M_[int(np.clip((y - Y0) / r, 0, M_.shape[0] - 1)), int(np.clip((x - X0) / r, 0, M_.shape[1] - 1))]
# ------------------------------------------------------------------ réseau : carrefours et tronçons pour la circulation
noeuds, tr = [], []
def noeud(p):
    for i, q in enumerate(noeuds):
        if math.hypot(p[0] - q[0], p[1] - q[1]) < 16: return i
    noeuds.append([float(p[0]), float(p[1])]); return len(noeuds) - 1
for n, t, P in L:
    if t == PI: continue
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); C_ = [(0., noeud(P[0])), (float(cum[-1]), noeud(P[-1]))]
    for n2, t2, Q in L:
        if n2 == n or t2 == PI: continue
        a, b = P[:-1], P[1:]; c, d = Q[:-1], Q[1:]; r = b - a; s = d - c; den = r[:, None, 0] * s[None, :, 1] - r[:, None, 1] * s[None, :, 0]; qp = c[None] - a[:, None]
        with np.errstate(all="ignore"): t_ = (qp[..., 0] * s[None, :, 1] - qp[..., 1] * s[None, :, 0]) / den; u_ = (qp[..., 0] * r[:, None, 1] - qp[..., 1] * r[:, None, 0]) / den
        for i, j in zip(*np.where((t_ >= 0) & (t_ <= 1) & (u_ >= 0) & (u_ <= 1))): C_.append((float(cum[i] + t_[i, j] * np.hypot(*r[i])), noeud(a[i] + r[i] * t_[i, j])))
        for q in (Q[0], Q[-1]):
            D = np.hypot(*(P - q).T); i = int(D.argmin())
            if D[i] < 12: C_.append((float(cum[i]), noeud(P[i])))
    C_.sort(); U = [C_[0]]
    for q in C_[1:]:
        if q[1] != U[-1][1] and q[0] - U[-1][0] > 14: U.append(q)
    for (s0, a), (s1, b) in zip(U[:-1], U[1:]): u = np.linspace(s0, s1, max(2, int((s1 - s0) / 6))); tr.append(dict(a=a, b=b, t=t, l=LARG[t], n=n, p=[[round(float(np.interp(v, cum, P[:, k])), 2) for k in (0, 1)] for v in u]))
for i, q in enumerate(noeuds): q[:] = [round(q[0], 2), round(q[1], 2), next((r + hw for _, c, r, hw in RONDS if math.hypot(T(c)[0] - q[0], T(c)[1] - q[1]) < 20), 0)]
deg = [0] * len(noeuds)
for q in tr: deg[q["a"]] += 1; deg[q["b"]] += 1
print("réseau : %d carrefours, %d tronçons, %.1f km, impasses : %d" % (len(noeuds), len(tr), sum(len(P) * 4 for _, _, P in L) / 1000, deg.count(1)))
# ------------------------------------------------------------------ occupation du sol et placement
F = json.load(open(os.path.join(G, "donnees", "lieux.json"))); occ = np.zeros((int(Y1 - Y0), int(X1 - X0)), bool); B, PL, OB = [], [], []
def cases(x, y, a, f, g=0.): # points d'une emprise tournée ; façade vers (sin a, cos a)
    u, v = np.meshgrid(np.arange(f[0] - g, f[2] + g + .7, .8), np.arange(-f[3] - g, -f[1] + g + .7, .8)); c, s = math.cos(a), math.sin(a); return x + c * u + s * v, y - s * u + c * v
def libre(x, y, a, f, ecart, g=.5):
    px, py = cases(x, y, a, f, g); i, j = (px - X0).astype(int), (py - Y0).astype(int)
    if i.min() < 3 or j.min() < 3 or i.max() >= occ.shape[1] - 3 or j.max() >= occ.shape[0] - 3 or occ[j, i].any(): return False
    if e[(j / RES).astype(int), (i / RES).astype(int)].min() < ecart: return False
    zj, zi = (j / RZ).astype(int).clip(0, h_ - 1), (i / RZ).astype(int).clip(0, w - 1); return eau[zj, zi].min() > 5
def occuper(x, y, a, f, g=0.): px, py = cases(x, y, a, f, g); occ[(py - Y0).astype(int).clip(0, occ.shape[0] - 1), (px - X0).astype(int).clip(0, occ.shape[1] - 1)] = True
def pose(k, x, y, a, ecart, force=False, g=.5):
    if not force and not libre(x, y, a, F[k], ecart, g): return False
    occuper(x, y, a, F[k]); B.append([k, round(x, 2), round(y, 2), round(a, 4)]); return True
def route(nom): return next(P for n, t, P in L if n == nom)
def cherche(k, c, ecart=3, rayon=170, face=None): # la place libre la plus proche, façade vers la rue
    c = T(c); best = None
    for r in np.arange(0, rayon, 4):
        for q in range(max(1, int(r / 3))):
            an = q * 2 * math.pi / max(1, int(r / 3)); x, y = c[0] + math.cos(an) * r, c[1] + math.sin(an) * r; gx_ = lit(e, x + 6, y, RES) - lit(e, x - 6, y, RES); gy_ = lit(e, x, y + 6, RES) - lit(e, x, y - 6, RES); a = math.atan2(-gx_, -gy_) if face is None else face
            if libre(x, y, a, F[k], ecart, 1.5): pose(k, x, y, a, ecart, True); return (x, y, a)
    print("pas de place pour", k)
for n, c, r, hw in RONDS: x, y = T(c); B.append([n, round(x, 2), round(y, 2), .6 if n == "lions" else 0.]); occuper(x, y, 0, [-16, -16, 16, 16])
LIEUX = {}
for k, c, nom in (("tour_bceao", (390, 905), "Tour dorée"), ("tour_cedeao", (545, 700), "Tour de la Communauté"), ("banque_lames", (475, 800), "Banque à lames"), ("aerogare", (905, 235), "Aéroport"), ("pharmacie", (300, 470), "Pharmacie d'Agoè"), ("immeuble_djidjole", (545, 420), "Djidjolé"), ("appart_djidjole", (560, 400), "Résidence Djidjolé"), ("coin_orange", (505, 760), "Dékon"), ("hotel_brique", (262, 385), "Hôtel des Lions"), ("immeuble_carrele", (430, 520), "Tokoin")):
    q = cherche(k, c, 5); q and LIEUX.__setitem__(nom, [round(q[0]), round(q[1])])
LIEUX.update({"Colombe de la Paix": [round(v) for v in T((597, 582))], "Les Lions": [round(v) for v in T((232, 362))], "Dékon": [round(v) for v in T((500, 739))], "Plage": [round(v) for v in T((690, 870))]})
for i in range(9): q = T((700 + i * 0, 0)) # cité des Anges : maisons blanches en rang
for i in range(26):
    c = T((330 + (i % 9) * 11, 285 + (i // 9) * 26)); pose("maison_anges", c[0], c[1], math.pi if (i // 9) % 2 else 0, 3)
for x, y, a in ((965, 236, 2.4), (985, 262, 2.4)): c = T((x, y)); pose("avion", c[0] , c[1], a, -30, True)
for i in range(14): c = T((1185 + (i % 4) * 10, 645 + (i // 4) * 9)); pose("conteneurs", c[0], c[1], .3, 3)
for x, y in ((1212, 690), (1222, 678)): c = T((x, y)); pose("grue", c[0], c[1], .4, 2)
CENTRE, BOUL, RUE = "immeuble_1 immeuble_1 immeuble_2 coin_orange immeuble_carrele echoppes boutique_1 boutique_2 pharmacie hotel_brique appart_djidjole immeuble_3".split(), "immeuble_1 echoppes echoppes boutique_1 boutique_2 boutique_3 villa_1 immeuble_carrele appart_djidjole hotel_brique villa_portail immeuble_2 maison_2 immeuble_djidjole pharmacie coin_orange".split(), "maison_1 maison_2 maison_3 maison_4 maison_5 maison_6 villa_1 villa_2 villa_3 villa_4 villa_portail echoppes boutique_1 maison_anges".split()
RARE = {"immeuble_djidjole": 5, "pharmacie": 7, "coin_orange": 9, "hotel_brique": 10, "appart_djidjole": 12, "immeuble_3": 6, "villa_portail": 30, "immeuble_carrele": 22}; nb = {}
def rang(P, hw, liste, recul, trou):
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); ln = cum[-1]
    for sd in (-1, 1):
        p = 6.; dernier = None
        while p < ln - 4:
            k = R.choice(liste)
            if k == dernier or (k in RARE and nb.get(k, 0) >= RARE[k]): p += .3; continue
            f = F[k]; m = p + (f[2] - f[0]) / 2; x, y = np.interp(m, cum, P[:, 0]), np.interp(m, cum, P[:, 1]); i = min(int(np.searchsorted(cum, m)), len(P) - 1); d = P[i] - P[i - 1]; d = d / np.hypot(*d); nx, ny = -d[1] * sd, d[0] * sd; o = hw + recul - f[1]; ok = pose(k, x + nx * o, y + ny * o, math.atan2(-nx, -ny), recul - 1.3)
            if ok: nb[k] = nb.get(k, 0) + 1; dernier = k; p += f[2] - f[0] + R.uniform(*trou)
            else: p += 3
for n, t, P in sorted(L, key=lambda q: q[1]):
    if t == PI: continue
    c = P[len(P) // 2]; centre = math.hypot(c[0] - T((480, 830))[0], c[1] - T((480, 830))[1]) < 330; rang(P, LARG[t], CENTRE if centre and t <= AV else BOUL if t <= AV else RUE, {BD: 6.5, AV: 5., PA: 3.6, SA: 2.6}[t], (.4, 2.5) if centre else (.8, 4.5))
for n, t, P in L: # deuxième et troisième rangs, derrière les façades
    if t != PI: rang(P, LARG[t], RUE[:10] if t > AV else RUE[:10] + ["immeuble_1", "immeuble_1", "villa_1"], 19., (1.5, 8)); rang(P, LARG[t], RUE[:10], 34., (2, 12))
nr = len(B)
for _ in range(9000): # cœur des îlots
    if len(B) > nr + 600: break
    x, y = R.uniform(X0 + 20, X1 - 20), R.uniform(Y0 + 20, Y1 - 20)
    if e.max() > 0 and 9 < lit(e, x, y, RES) and lit(herbe, x, y, RZ) < .3 and lit(sable, x, y, RZ) < .1: pose(R.choice(RUE[:10]), x, y, math.atan2(lit(e, x - 6, y, RES) - lit(e, x + 6, y, RES), lit(e, x, y - 6, RES) - lit(e, x, y + 6, RES)), 7, g=1.2)
for n, t, P in L: # murs de clôture entre les maisons
    if t not in (PA, SA, AV): continue
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    for sd in (-1, 1):
        suite = []
        for p in list(np.arange(8, cum[-1] - 8, 4.)) + [None]: # seulement des murs d'au moins trois panneaux, avec parfois un passage
            if p is not None:
                x, y = np.interp(p, cum, P[:, 0]), np.interp(p, cum, P[:, 1]); i = min(int(np.searchsorted(cum, p)), len(P) - 1); d = P[i] - P[i - 1]; d = d / np.hypot(*d); nx, ny = -d[1] * sd, d[0] * sd; o = LARG[t] + 4.4; q = (x + nx * o, y + ny * o); a = math.atan2(-nx, -ny)
                if R.random() < .94 and lit(sable, *q, RZ) < .1 and lit(herbe, *q, RZ) < .5 and libre(*q, a, F["cloture"], 3.2, -.2): suite.append((*q, a)); continue
            if len(suite) >= 3:
                for m in suite: pose("cloture", *m, 3.2, True)
            suite = []
from PIL import ImageFilter
om = Image.fromarray((occ * 255).astype("u1")).resize((occ.shape[1] // 2 * 2, occ.shape[0] // 2 * 2)); o1, o2 = (np.asarray(om.filter(ImageFilter.GaussianBlur(k)), float) / 255 for k in (1.1, 3.2)); Image.fromarray((np.clip(o1 * .75 + o2 * .45, 0, 1) * 255).astype("u1"), "L").save(os.path.join(G, "textures", "ombre.png")) # le ciel est caché au pied des murs
# plantes et mobilier
def plante(k, x, y, sc, ecart, r=1.6, a=None):
    if not (X0 + 5 < x < X1 - 5 and Y0 + 5 < y < Y1 - 5) or lit(e, x, y, RES) < ecart or lit(eau, x, y, RZ) < 2: return False
    i, j = int(x - X0), int(y - Y0); q = int(math.ceil(r))
    if occ[max(0, j - q):j + q + 1, max(0, i - q):i + q + 1].any(): return False
    occ[j, i] = True; PL.append([k, round(x, 2), round(y, 2), round(R.uniform(0, 6.28) if a is None else a, 3), round(sc, 2)]); return True
def objet(k, x, y, a=None): OB.append([k, round(x, 2), round(y, 2), round(R.uniform(0, 6.28) if a is None else a, 2)])
def long(P, pas, dec=0.):
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    for p in np.arange(10 + dec, cum[-1] - 8, pas): x, y = np.interp(p, cum, P[:, 0]), np.interp(p, cum, P[:, 1]); i = min(int(np.searchsorted(cum, p)), len(P) - 1); d = P[i] - P[i - 1]; yield x, y, d / np.hypot(*d)
for n, t, P in L:
    if t == PI: continue
    hw = LARG[t]; mer_ = n in ("Boulevard de la République", "Boulevard du Mono", "Rue des Cocotiers")
    for i, (x, y, d) in enumerate(long(P, 13 if t < PA else 17)):
        if t == BD and lit(aut, x, y, RES) > 7: # terre-plein : lampadaires doubles, palmiers nains, haies
            if i % 3 == 0: occ[int(y - Y0), int(x - X0)] = True; PL.append(["lampe_double", round(x, 2), round(y, 2), round(math.atan2(-d[0], -d[1]), 3), 1.])
            elif i % 3 == 1: PL.append(["palmier_nain" if i % 2 else "haie_1", round(x, 2), round(y, 2), R.uniform(0, 6), round(R.uniform(.7, .95), 2)])
        for sd in (-1, 1):
            nx, ny = -d[1] * sd, d[0] * sd; q = (x + nx * (hw + 1.6), y + ny * (hw + 1.6))
            if t in (AV, PA) and (i + (sd > 0) * 2) % 4 == 0: plante("lampe", *q, 1, 1.2, .5, math.atan2(-nx, -ny))
            elif t == SA and sd > 0 and i % 2 == 0: plante("poteau", *q, 1, 1.0, .5, math.atan2(-d[0], -d[1]))
            elif R.random() < (.62 if t < PA else .38): k = R.choice(["cocotier_1", "cocotier_2"] if mer_ else ["manguier_1", "manguier_3", "manguier_3", "palmier_royal", "cocotier_2", "flamboyant"] if t < PA else ["manguier_1", "manguier_3", "manguier_2"]); plante(k, *q, R.uniform(.75, 1.05), 1.2, 1.7)
        if t <= AV and lit(sable, x, y, RZ) < .4:
            for sd in (-1, 1): # étals sous parasol, avec chaises et bricoles à renverser
                if R.random() < (.42 if t == AV else .24):
                    nx, ny = -d[1] * sd, d[0] * sd; q = (x + nx * (hw + 3.1) + d[0] * 5, y + ny * (hw + 3.1) + d[1] * 5)
                    if lit(e, *q, RES) > 2.3 and plante("_", *q, 1, 2.2, 1.2):
                        PL.pop(); objet("parasol_%d" % R.randint(1, 4), *q, math.atan2(-nx, -ny))
                        for _ in range(R.randint(1, 3)): objet(R.choice(["o_chaise", "o_chaise", "o_bidon", "o_caisse", "o_poubelle", "o_table"]), q[0] + d[0] * R.uniform(1.8, 4) * R.choice((-1, 1)), q[1] + d[1] * R.uniform(1.8, 4) * R.choice((-1, 1)))
FEUX = []
for i, q in enumerate(noeuds): # feux aux grands carrefours, panneaux d'affichage
    V = [(t["l"], np.array(t["p"][min(4, len(t["p"]) - 1)] if t["a"] == i else t["p"][-min(5, len(t["p"]))]) - q[:2]) for t in tr if i in (t["a"], t["b"]) and t["t"] <= AV]
    if len(V) < 3 or q[2]: continue
    ax = V[0][1] / np.hypot(*V[0][1]); FEUX.append([i, round(float(ax[0]), 3), round(float(ax[1]), 3)])
    for l, v in V: v = v / np.hypot(*v); m = 13 + 3; x, y = q[0] + v[0] * m + v[1] * (l + 1.2), q[1] + v[1] * m - v[0] * (l + 1.2); plante("feu_tricolore", x, y, 1, .8, .5, math.atan2(-v[1], v[0]) + math.pi / 2) and PL[-1].append(0 if abs(float(v @ ax)) > .7 else 1)
    v = V[0][1] / np.hypot(*V[0][1]); s = V[1][1] / np.hypot(*V[1][1]); b = v + s; b = b / max(.2, np.hypot(*b)); 
    for r in (24, 28, 32): 
        if plante("panneau_%d" % R.randint(1, 4), q[0] + b[0] * r, q[1] + b[1] * r, 1, 3.2, 3, math.atan2(-b[0], -b[1])): break
for k in range(170): x = R.uniform(X0 + 20, X1 - 80); C0 = np.interp(x, C[:, 0], C[:, 1]); plante(R.choice(["cocotier_1", "cocotier_1", "cocotier_2"]), x, C0 - R.uniform(16, 60), R.uniform(.8, 1.2), 3, 1.5)
for k in range(16): x = R.uniform(X0 + 40, X1 - 160); C0 = np.interp(x, C[:, 0], C[:, 1]); pose("pirogue", x, C0 - R.uniform(9, 14), R.uniform(-.5, .5) + 1.6, 3)
for n, t, P in L: # voitures et motos garées entre le trottoir et les façades
    if t not in (AV, BD): continue
    for x, y, d in long(P, 21, 4):
        for sd in (-1, 1):
            nx, ny = -d[1] * sd, d[0] * sd; u = R.random(); o = LARG[t] + 3.45; q = (x + nx * o, y + ny * o)
            if lit(sable, *q, RZ) > .3: continue
            if u < .30: plante(R.choice(["v_berline", "v_berline", "v_break", "v_taxi", "v_minibus"]), *q, 1, 2.9, 2.3, math.atan2(-d[0], -d[1]) + (math.pi if sd < 0 else 0) + R.uniform(-.04, .04))
            elif u < .52:
                for j in range(R.randint(2, 4)): plante("moto_garee", q[0] + d[0] * j * 1.05, q[1] + d[1] * j * 1.05, 1, 2.6, .4, math.atan2(-nx, -ny) + R.uniform(-.15, .15))
n0 = len(PL)
for _ in range(9000): # arbres des cours, herbes hautes
    if len(PL) > n0 + 620: break
    x, y = R.uniform(X0 + 8, X1 - 8), R.uniform(Y0 + 8, Y1 - 8); he = lit(herbe, x, y, RZ)
    if lit(sable, x, y, RZ) < .2 and (he < .5 or R.random() < .25) and not (T((770, 0))[0] < x < T((1100, 0))[0] and y < T((0, 540))[1] and he > .4): plante(R.choice(["manguier_1", "manguier_2", "manguier_2", "manguier_3", "cocotier_1", "cocotier_2", "haie_1", "haie_2", "flamboyant"]), x, y, R.uniform(.8, 1.25), 4, 2.6)
n1 = len(PL)
for _ in range(26000):
    if len(PL) > n1 + 5200: break
    x, y = R.uniform(X0 + 8, X1 - 8), R.uniform(Y0 + 8, Y1 - 8); ee = lit(e, x, y, RES)
    if lit(sable, x, y, RZ) < .15 and lit(eau, x, y, RZ) > 1 and (ee > 3.4 and ee < 12 or lit(herbe, x, y, RZ) > .5 and ee > 1) and not occ[int(y - Y0), int(x - X0)]: PL.append(["herbe", round(x, 2), round(y, 2), round(R.uniform(0, 6), 2), round(R.uniform(.7, 1.5), 2)])
from collections import Counter
print(len(B), "bâtiments", dict(Counter(b[0] for b in B).most_common(50))); print(len(PL), "plantes et mobilier", dict(Counter(b[0] for b in PL))); print(len(OB), "objets")
import heapq
def chemin(a, b): # plus court chemin d'un carrefour à l'autre
    D, V, T_ = {a: 0}, {}, [(0, a)]
    while T_:
        d, u = heapq.heappop(T_)
        if u == b: break
        for q in tr:
            for x, y, P in ((q["a"], q["b"], q["p"]), (q["b"], q["a"], q["p"][::-1])):
                if x == u and q["t"] <= AV and d + len(P) < D.get(y, 1e9): D[y] = d + len(P); V[y] = (u, P, q["l"]); heapq.heappush(T_, (D[y], y))
    out = []
    while b != a: u, P, l = V[b]; out = [(P, l)] + out; b = u
    return out
pres = lambda c: min(range(len(noeuds)), key=lambda i: math.hypot(noeuds[i][0] - T(c)[0], noeuds[i][1] - T(c)[1])); etapes = [pres(c) for c in ((575, 742), (375, 812), (232, 580), (230, 455), (410, 412), (500, 392), (490, 370), (650, 310), (619, 583), (752, 533), (795, 550), (752, 635), (612, 750))]; CI = []
morceaux = [(P, l) for a, b in zip(etapes, etapes[1:] + etapes[:1]) for P, l in chemin(a, b)]
def rond(q): return next((n for n in noeuds if n[2] and math.hypot(n[0] - q[0], n[1] - q[1]) < 3), None)
for P, l in morceaux:
    r0, r1 = rond(P[0]), rond(P[-1]); P = np.array(P); d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None]; P = P + np.stack([-d[:, 1], d[:, 0]], 1) * l * .5; m = 3 if len(P) > 8 else 1; P = P[7 if r0 else m:-7 if r1 else -m]
    if r0 and CI: # rond-point : on le contourne par la droite
        a0, a1 = (math.atan2(q[1] - r0[1], q[0] - r0[0]) for q in (CI[-1], P[0])); da = (a0 - a1) % (2 * math.pi); k = max(3, int(da / .25)); CI += [[round(r0[0] + r0[2] * math.cos(a0 - da * j / k), 2), round(r0[1] + r0[2] * math.sin(a0 - da * j / k), 2)] for j in range(1, k)]
    CI += [[round(float(x), 2), round(float(y), 2)] for x, y in P]
dep = route("Boulevard du 13 Janvier"); i = len(dep) // 2 + 12; d = dep[i + 1] - dep[i]; d /= np.hypot(*d); dx = dep[i] + np.array([-d[1], d[0]]) * 7
json.dump(dict(origine=[X0, Y0], taille=[W, H], resolution=RES, zones=RZ, etendue=[X1 - X0, Y1 - Y0], depart=[round(float(dx[0]), 2), round(float(dx[1]), 2), round(math.atan2(-d[0], -d[1]), 4)], lieux=LIEUX, noeuds=noeuds, troncons=tr, circuit=CI, batiments=B, plantes=PL, objets=OB, feux=FEUX), open(os.path.join(G, "donnees", "lome.json"), "w"), separators=(",", ":"), ensure_ascii=False)
if len(sys.argv) > 1: # aperçu du plan
    im = np.zeros((H, W, 3), "u1"); im[:] = (196, 150, 110); Z = lambda M_: M_[(np.arange(H) * RES / RZ).astype(int).clip(0, h_ - 1)][:, (np.arange(W) * RES / RZ).astype(int).clip(0, w - 1)]
    im[Z(herbe) > .5] = (120, 150, 80); im[Z(sable) > .5] = (235, 214, 160); im[Z(eau) < 0] = (70, 130, 190); im[e < 0] = (60, 60, 64); im[(e < 0) & (ty == PA)] = (130, 120, 110); im[(e < 0) & (ty == SA)] = (216, 176, 130); o = occ[(np.arange(H) * RES).astype(int).clip(0, occ.shape[0] - 1)][:, (np.arange(W) * RES).astype(int).clip(0, occ.shape[1] - 1)]; im[o & (e > 0)] = (240, 236, 226); Image.fromarray(im).save(sys.argv[1])
