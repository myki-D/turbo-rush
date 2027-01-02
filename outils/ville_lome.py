# Lomé pour le projet Godot : vraies rues, vraies eaux et vrais lieux (outils/reel), en coordonnées d'un plan réduit pour le jeu
# Écrit donnees/lome.bin (routes), donnees/decor.bin (bâtiments, plantes, lointain), donnees/lome.json (rues, carrefours, lieux, index du décor), textures/zones.png (eau, sable, herbe), plan.png, enseignes.png
import os, json, math, random, zlib, sys, re
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(ICI, "..", "godot"); R = random.Random(7)
E = 1.9; OX, OY = 640, 660; T = lambda p: ((p[0] - OX) * E, (p[1] - OY) * E) # 1 pixel du plan = 1,9 m de jeu ; nord en haut (-y)
REEL = os.path.join(ICI, "reel"); LR = json.load(open(os.path.join(REEL, "lome_reel.json"))); LX = json.load(open(os.path.join(REEL, "lieux.json"))) + json.load(open(os.path.join(REEL, "lieux_ajoutes.json"))) # vraies rues et vrais lieux (voir outils/reel)
CX0, CY0, CX1, CY1 = LR["cadre"]; X0, Y0 = T((CX0, CY0)); X1, Y1 = T((CX1, CY1)); RES = 1.5
BD, AV, PA, SA, PI = 0, 1, 2, 3, 4; LARG = {BD: 13., AV: 8., PA: 5.6, SA: 4.4, PI: 21.} # boulevard à terre-plein, avenue, rue pavée, rue de sable, piste
JUSTE = {"Voix Express de la CEDEAO": "Voie express de la CEDEAO", "Rue Abgodeka": "Rue Agbodeka", "Rue Abgogeka": "Rue Agbodeka", "Boulevard Eyadema": "Boulevard Eyadéma", "Boulevard Gnassingbe Eyadema": "Boulevard Eyadéma", "Boulevard Houphouet Boigny": "Boulevard Houphouët-Boigny", "Boulevard Félix Houphouët-Boigny": "Boulevard Houphouët-Boigny", "Route vers Segbe": "Route de Ségbé"}
def genre(n, k, P): # type de rue d'après son rang réel
    l = sum(math.dist(a, b) for a, b in zip(P, P[1:])); return BD if k == 0 else AV if k == 1 or (k == 2 and (l > 230 or re.match("Avenue|Boulevard|Route", n or ""))) else PA if k in (2, 3) else SA
sys.path.insert(0, ICI); import aeroport as AE
ROUTES = AE.rues([(JUSTE.get(n, n) or "", genre(n, k, P), P) for n, k, P in LR["rues"]], T, E, OX, OY, BD, AV, PA, PI) # les rues coupées par l'aéroport rejoignent la nouvelle voie express
RONDS = [("colombe", (598.5, 596.5), 13., 8.), ("lions", (248, 377.5), 14., 8.5)] # monument, centre, rayon de l'îlot, demi-largeur de l'anneau
CARREFOURS = [("Carrefour GTA", 336.6, 103.6), ("Agoè Demakpoè", 352, -295), ("Agoè Assiyéyé", 187, -187), ("Carrefour Totsi", 131, 100), ("Adidogomé", -112, 146), ("Avénou", 118, 298), ("Les Lions", 248, 377), ("Colombe de la Paix", 598.5, 596.5), ("Dékon", 499, 756), ("Hédzranawoé", 728, 209), ("Kégué", 715, 31), ("Bè Kpota", 1036, 489), ("Akodésséwa", 1049, 504), ("Djidjolé", 184, 218), ("Agbalépédogan", 236, 99), ("Tokoin", 445, 559), ("Ramco", 455, 604), ("Forever", 500, 440), ("Gbossimé", 301, 494), ("Bè", 760, 650), ("Port de Lomé", 1190, 655), ("Baguida", 1500, 440), ("Kodjoviakopé", 299, 935), ("Nyékonakpoè", 330, 867), ("Hanoukopé", 426, 766), ("Amoutivé", 600, 720), ("Avédji", 13, 90), ("Cacavéli", 215, 0), ("Klikamé", 290, 313), ("Adakpamé", 1323, 341), ("Attiégou", 1068, 245), ("Doumasséssé", 439, 469), ("Atikoumé", 241, 420), ("Wuiti", 632, 363), ("Soviépé", 50, 234), ("Kélégougan", 691, -87), ("Lomé II", 430, 498), ("Vakpossito", -47, -113), ("Sogbossito", 29, -383), ("Togo 2000", 932, 159), ("Ablogamé", 952, 698), ("Assivito", 436, 690), ("Casablanca", 380, 560), ("Assigamé", 540, 850), ("Aflao, la frontière", 250, 960)]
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
gs, gw = (X - AE.O[0]) * AE.U[0] + (Y - AE.O[1]) * AE.U[1], (X - AE.O[0]) * AE.N[0] + (Y - AE.O[1]) * AE.N[1]; ga = AE.goudron(gs, gw); q = ga < e; e, ty, al, mi, aut = np.where(q, ga, e), np.where(q & (ga < 14), PI, ty), np.where(q, gs, al), np.where(q, np.clip(gw, -60, 60), mi), np.where(q, 20, aut) # pistes et tarmac
carte = np.stack([np.clip(e, -24, 40), np.where(e < 14, al, 0), np.where(e < 14, mi, 60), ty * 32 + np.clip(np.round((aut + 6) * 4) / 4, 0, 30)], -1); carte[..., 1] = np.round(carte[..., 1] * np.where(e < 5, 8, 1)) / np.where(e < 5, 8, 1); carte[..., 2] = np.where(e < 5, np.round(carte[..., 2] * 16) / 16, 60); carte[..., 0] = np.round(carte[..., 0] * 16) / 16; carte[..., 0] = np.where(carte[..., 0] > 14, np.round(carte[..., 0] / 2) * 2, carte[..., 0])
open(os.path.join(G, "donnees", "lome.bin"), "wb").write(zlib.compress(carte.astype("<f2").tobytes(), 9))
# ------------------------------------------------------------------ zones : eau (distance au bord), sable, herbe, quartier dense
RZ = 1.5 * E; z_ = np.load(os.path.join(REEL, "eau.npz")); so_ = np.load(os.path.join(REEL, "sols.npz")); h_, w = so_["herbe"].shape; from PIL import ImageFilter
zx, zy = np.meshgrid(X0 + (np.arange(w) + .5) * RZ, Y0 + (np.arange(h_) + .5) * RZ); ez = e[((zy - Y0) / RES).astype(int).clip(0, H - 1), ((zx - X0) / RES).astype(int).clip(0, W - 1)]
doux = lambda M_, k=2: np.array(Image.fromarray((M_ * 255).astype("u1")).filter(ImageFilter.GaussianBlur(k)), "f4") / 255
lac = z_["lac"][:h_, :w].astype("f4") * E; mer = z_["mer"][:h_, :w].astype("f4") * E; port = (zx > T((1070, 0))[0]) & (zx < T((1330, 0))[0]) & (zy < T((0, 790))[1])
mer = np.where(port, mer, np.maximum(mer, 30 - ez)); mer = np.maximum(mer, np.where(ez < 9, 9 - ez, -1e3)); eau = np.minimum(lac, mer) # la plage passe toujours entre la route et la mer
sable = np.where(port, 0, np.clip((58 - mer) / 24, 0, 1)); sable = np.where(mer < 0, 1, sable); herbe = np.maximum(doux(so_["herbe"]) * (sable < .5), np.clip((13 - lac) / 9, 0, 1)); zs_, zw_ = (zx - AE.O[0]) * AE.U[0] + (zy - AE.O[1]) * AE.U[1], (zx - AE.O[0]) * AE.N[0] + (zy - AE.O[1]) * AE.N[1]; terrain = AE.dedans(AE.ENCEINTE, zs_, zw_); herbe = np.where(terrain, .78, herbe); herbe = np.where(terrain & ((zw_ > 276) & (zw_ < 362) | (zw_ > 380) & (zw_ < 442) & ((zs_ < 838) | (zs_ > 940))), 0, herbe); usine = doux(so_["usine"], 3); aero = doux(so_["aero"] | (np.hypot(0, 0) > 1), 1)
Image.fromarray(np.stack([np.clip(128 - eau * 4, 0, 255), sable * 255, herbe * 255], -1).astype("u1"), "RGB").save(os.path.join(G, "textures", "zones.png"))
lit = lambda M_, x, y, r: M_[int(np.clip((y - Y0) / r, 0, M_.shape[0] - 1)), int(np.clip((x - X0) / r, 0, M_.shape[1] - 1))]
# ------------------------------------------------------------------ réseau : carrefours et tronçons pour la circulation
noeuds, tr = [], []
def noeud(p):
    for i, q in enumerate(noeuds):
        if math.hypot(p[0] - q[0], p[1] - q[1]) < 16: return i
    noeuds.append([float(p[0]), float(p[1])]); return len(noeuds) - 1
from collections import Counter
part = Counter((round(p[0], 1), round(p[1], 1)) for n, t, q in ROUTES if t != PI for p in {tuple(a) for a in q})
for (n, t, P), (_, _, q) in zip(L, ROUTES):
    if t == PI: continue
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); U = []
    for i, a in enumerate(q):
        if i in (0, len(q) - 1) or part[(round(a[0], 1), round(a[1], 1))] > 1:
            g_ = T(a); D = np.hypot(*(P - g_).T); D += np.abs(cum / cum[-1] - i / (len(q) - 1)) * 40; k = int(D.argmin()); s0 = 0. if i == 0 else float(cum[-1]) if i == len(q) - 1 else float(cum[k])
            if not U or s0 - U[-1][0] > 14: U.append((s0, noeud(P[k] if i else P[0])))
            elif i == len(q) - 1 and len(U) > 1: U[-1] = (s0, noeud(P[-1]))
    for (s0, a), (s1, b) in zip(U[:-1], U[1:]):
        if a != b: u = np.linspace(s0, s1, max(2, int((s1 - s0) / 6))); tr.append(dict(a=a, b=b, t=t, l=LARG[t], n=n, p=[[round(float(np.interp(v, cum, P[:, k])), 2) for k in (0, 1)] for v in u]))
for i, q in enumerate(noeuds): q[:] = [round(q[0], 2), round(q[1], 2), next((r + hw for _, c, r, hw in RONDS if math.hypot(T(c)[0] - q[0], T(c)[1] - q[1]) < 20), 0)]
deg = [0] * len(noeuds)
for q in tr: deg[q["a"]] += 1; deg[q["b"]] += 1
print("réseau : %d carrefours, %d tronçons, %.1f km, impasses : %d" % (len(noeuds), len(tr), sum(len(P) * 4 for _, _, P in L) / 1000, deg.count(1)))
# ------------------------------------------------------------------ occupation du sol et placement
F = json.load(open(os.path.join(G, "donnees", "lieux.json"))); occ = np.zeros((int(Y1 - Y0), int(X1 - X0)), bool); B, PL, OB = [], [], []
ox_, oy_ = np.meshgrid(X0 + np.arange(occ.shape[1]) + .5, Y0 + np.arange(occ.shape[0]) + .5); TERRAIN = AE.dedans(AE.ENCEINTE, (ox_ - AE.O[0]) * AE.U[0] + (oy_ - AE.O[1]) * AE.U[1], (ox_ - AE.O[0]) * AE.N[0] + (oy_ - AE.O[1]) * AE.N[1]); occ |= TERRAIN; del ox_, oy_ # l'aéroport est placé à la main
def cases(x, y, a, f, g=0.): # points d'une emprise tournée ; façade vers (sin a, cos a)
    u, v = np.meshgrid(np.arange(f[0] - g, f[2] + g + .7, .8), np.arange(-f[3] - g, -f[1] + g + .7, .8)); c, s = math.cos(a), math.sin(a); return x + c * u + s * v, y - s * u + c * v
def libre(x, y, a, f, ecart, g=.5):
    i, j = int(x - X0), int(y - Y0)
    if not (3 < i < occ.shape[1] - 3 and 3 < j < occ.shape[0] - 3) or occ[j, i] or e[int(j / RES), int(i / RES)] < ecart: return False
    for u, v in ((f[0], -f[1]), (f[2], -f[1]), (f[0], -f[3]), (f[2], -f[3])):
        i, j = int(x + math.cos(a) * u + math.sin(a) * v - X0), int(y - math.sin(a) * u + math.cos(a) * v - Y0)
        if not (3 < i < occ.shape[1] - 3 and 3 < j < occ.shape[0] - 3) or occ[j, i] or e[int(j / RES), int(i / RES)] < ecart: return False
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
FACE = [] # places possibles le long des rues : x, y, normale vers la rue, demi-largeur, type
for n, t, P in L:
    if t == PI: continue
    for i in range(1, len(P) - 1):
        d = P[i + 1] - P[i - 1]; d = d / np.hypot(*d); FACE += [(P[i][0], P[i][1], -d[1] * sd, d[0] * sd, LARG[t], t) for sd in (-1, 1)]
FACE = np.array(FACE); RECUL = {BD: 6.5, AV: 5.2, PA: 4., SA: 3.4}
def borde(k, c, rayon=260, pref=14., recul=0.): # la place libre la plus proche, en façade sur la rue, plutôt sur les grandes
    c = T(c); f = F[k]; d = np.hypot(FACE[:, 0] - c[0], FACE[:, 1] - c[1]); o = d + FACE[:, 5] * pref + (FACE[:, 5] == SA) * 25
    for i in np.argsort(o):
        if d[i] > rayon: continue
        x, y, nx, ny, hw, t = FACE[i]; m = hw + RECUL[int(t)] + recul - f[1]; q = (x + nx * m, y + ny * m); a = math.atan2(-nx, -ny)
        if libre(*q, a, f, RECUL[int(t)] - 1.6 + recul, .6): pose(k, *q, a, 0, True); return (*q, a)
    return None
# ------------------------------------------------------------------ la villa du joueur : isolée, en retrait du boulevard, face à la mer ; puis les paillotes sur le sable
INT = json.load(open(os.path.join(G, "donnees", "interieurs.json"))); recul_ = lambda i: FACE[i, :2] + FACE[i, 2:4] * (FACE[i, 4] + RECUL[int(FACE[i, 5])] + 2 - F["villa"][1]); centre_ = np.array([recul_(i) + FACE[i, 2:4] * 38 for i in range(len(FACE))])
i = next(i for i in np.argsort(np.hypot(centre_[:, 0] - 1639, centre_[:, 1] + 446)) if libre(*recul_(i), math.atan2(-FACE[i, 2], -FACE[i, 3]), F["villa"], 2.5, 4))
VILLA = (*recul_(i), math.atan2(-FACE[i, 2], -FACE[i, 3])); B.append(["villa", *[round(float(v), 4) for v in VILLA]]); occuper(*VILLA, F["villa"], 11); print("villa :", B[-1], "à", round(float(lit(mer, *VILLA[:2], RZ))), "m de la mer")
for x0, y0, x1, y1 in INT["villa"]["pelouse"]: # pelouse : l'herbe du jeu y pousse
    u, v = np.meshgrid(np.arange(x0 + 1, x1 - .9, .8), np.arange(y0 + 1, y1 - .9, .8)); c, s_ = math.cos(VILLA[2]), math.sin(VILLA[2]); px, py = VILLA[0] + c * u + s_ * v, VILLA[1] - s_ * u + c * v; herbe[((py - Y0) / RZ).astype(int), ((px - X0) / RZ).astype(int)] = .85
im_ = np.array(Image.open(os.path.join(G, "textures", "zones.png"))); im_[..., 2] = herbe * 255; Image.fromarray(im_).save(os.path.join(G, "textures", "zones.png"))
# ------------------------------------------------------------------ les lieux des vidéos d'abord : grands terrains, avec jardins et piscines ; puis le port
POSES = []; PASSE = ("Hôtel Sarakawa", "Le Patio", "Palais de Lomé", "Marché des fétiches", "Port autonome de Lomé", "Hôtel 2 Février")
def grand(k, g, nom, c, rayon, imp=3, mer_=False, pref=8.): # comme « borde », pour un grand terrain ; mer_ : le jardin du côté de l'eau
    c = T(c); f = F[k]; prof = f[3] - 8; d = np.hypot(FACE[:, 0] - c[0], FACE[:, 1] - c[1]) + FACE[:, 5] * pref
    for i in np.argsort(d):
        if d[i] > rayon: break
        x, y, nx, ny, hw, t = FACE[i]; m = hw + RECUL[int(t)] - f[1]; q = (x + nx * m, y + ny * m); a = math.atan2(-nx, -ny)
        if mer_ and lit(mer, x + nx * prof, y + ny * prof, RZ) > lit(mer, x, y, RZ) - 30: continue
        if libre(*q, a, f, RECUL[int(t)] - 1.6, .6): pose(k, *q, a, 0, True); occuper(*q, a, [-7, f[1] - 6, 7, f[1]], 0); POSES.append((k, g, nom, (float(q[0]), float(q[1]), float(a)), imp)); print(nom, "à", round(float(math.hypot(q[0] - c[0], q[1] - c[1]))), "m de sa vraie place"); return True
    print("PAS DE PLACE POUR", nom)
grand("sarakawa", "hotel", "Hôtel Sarakawa", (1035, 745), 700, mer_=True) or grand("sarakawa", "hotel", "Hôtel Sarakawa", (1035, 731), 700)
for k, g, nom, c, r_, i_ in (("port_siege", "port", "Port autonome de Lomé", (1185, 640), 600, 3), ("palais_lome", "palais", "Palais de Lomé", (338, 971), 600, 3), ("hotel_tour", "hotel_tour", "Hôtel 2 Février", (422, 765), 500, 3), ("fetiches", "halle", "Marché des fétiches", (1041, 416), 500, 3), ("harmonie", "loisirs", "Harmonie Signature", (430, 262), 500, 3), ("elfa", "hotel", "ELFA Suites", (482, 300), 500, 3), ("patio", "hotel", "Hôtel Le Patio", (408, 240), 500, 3), ("ambassadors", "hotel", "Hôtel Ambassadors", (505, 250), 500, 2), ("gourmet", "restaurant", "Le Gourmet", (414, 250), 400, 2), ("bruschetta", "restaurant", "La Bruschetta", (440, 285), 400, 2), ("cascade", "cascade", "Jardin de la Cascade", (1010, -60), 700, 2)): grand(k, g, nom, c, r_, i_)
# le port : portiques sur le quai nord du bassin, porte-conteneurs et paquebot à quai, d'autres navires au mouillage ; rien ne touche la terre
def aflot(k, x, y, a): # place le navire au plus près de ce point, toute la coque dans l'eau
    for r_ in np.arange(0, 220, 4.):
        for q in range(max(1, int(r_ / 4))):
            an = q * 2 * math.pi / max(1, int(r_ / 4)); u, v = x + math.cos(an) * r_, y + math.sin(an) * r_; px, py = cases(u, v, a, F[k], 2); ok = (px > X0 + 2) & (px < X1 - 2) & (py > Y0 + 2) & (py < Y1 - 2); zj, zi = ((py - Y0) / RZ).astype(int).clip(0, h_ - 1), ((px - X0) / RZ).astype(int).clip(0, w - 1)
            if ok.all() and eau[zj, zi].max() < -1. and not occ[(py - Y0).astype(int), (px - X0).astype(int)].any(): B.append([k, round(float(u), 2), round(float(v), 2), round(a, 4)]); occuper(u, v, a, F[k], 3); print(k, "à flot", B[-1][1:3]); return float(u), float(v)
    print("PAS D'EAU POUR", k)
q_ = aflot("cargo", 1068, 206, math.pi / 2); ys_ = q_[1] - 14; yq = next(y_ for y_ in np.arange(ys_, ys_ - 60, -.5) if lit(eau, q_[0], y_, RZ) > 1.)
for k, x in (("grue_rouge", q_[0] - 62), ("grue", q_[0] - 4), ("grue_verte", q_[0] + 50)): B.append([k, round(x, 2), round(float(yq) - 10.5, 2), 0.]); occuper(x, yq - 10.5, 0., [-10, -12.5, 10, 12.5], 2)
aflot("paquebot", 1310, 92, 0.); aflot("cargo", 560, 610, 1.35); aflot("paquebot", -60, 745, -1.45); aflot("cargo", 1640, 150, .4); aflot("cargo", 1180, 560, -1.9); aflot("cargo", -620, 770, 1.5)
PAIL = []
def paillote(nom, c): # sur la plage, le bar vers la route et les transats vers l'eau
    c = T(c); ok = []
    for r_ in np.arange(0, 420, 6):
        for q in range(max(1, int(r_ / 5))):
            an = q * 2 * math.pi / max(1, int(r_ / 5)); x, y = c[0] + math.cos(an) * r_, c[1] + math.sin(an) * r_; d_ = lit(mer, x, y, RZ)
            if not 19 < d_ < 30 or lit(sable, x, y, RZ) < .6: continue
            gx_, gy_ = lit(mer, x + 8, y, RZ) - lit(mer, x - 8, y, RZ), lit(mer, x, y + 8, RZ) - lit(mer, x, y - 8, RZ); a = math.atan2(gx_, gy_)
            if libre(x, y, a, F["paillote"], 2, 2): pose("paillote", x, y, a, 0, True); occuper(x, y, a, F["paillote"], 5); PAIL.append([nom, x, y, a]); return
    print("pas de plage pour", nom)
for nom, c in (("Blue Turtle Bay", (1105, 790)), ("La Pirogue", (600, 925)), ("Coco Plage", (470, 940)), ("Le Filao", (720, 900)), ("Vague Bleue", (360, 950)), ("Chez Afi", (840, 850)), ("Sable Chaud", (1500, 480)), ("L'Alizé", (1660, 420)), ("Le Pêcheur d'Or", (250, 955))): paillote(nom, c)
LIEUX, ENS = [], [] # nom, x, z, genre, importance ; enseignes : x, y, z, angle, largeur, hauteur, genre, nom
SORTIR = lambda nom: "lounge" if any(k in nom.lower() for k in ("lounge", "pub", "opium", "sky bar", "océanos", "atmosphere", "mythik", "magnum", "garden light", "v.i.p", "sunset", "zanzi", "hangar", "elly")) else "restaurant" if any(k in nom.lower() for k in ("resto", "restaurant", "savoureuse", "signature", "chicken", "poulet", "pizza", "croustillant", "cafe", "café", "pêcheur", "terrasse")) else "bar"
LX = [[SORTIR(l[1]) if l[0] == "bar" else l[0], *l[1:]] for l in LX]
LX = [["palais", "Palais des Congrès", *l[2:]] if l[1] == "Palais de Lomé" else l for l in LX if l[1] not in PASSE or l[1] == "Palais de Lomé"]; LX = [[l[0], l[1], 412, 845, 3] if l[1] == "Palais des Congrès" else l for l in LX]; LX.append(["restaurant", "Félicité", 468, 278, 2])
MODELE = lambda g, i: {"hotel": ["hotel", "hotel_petit", "hotel_grand"][(i * 7) % 5 % 3], "independance": "independance"}.get(g, g)
def lieu(k, g, nom, q, imp):
    x, y, a = q; LIEUX.append([nom, round(x, 1), round(y, 1), g, imp]); z = F.get("ens:" + k)
    if z: u, v = z[0], -z[1] + .06; ENS.append([x + math.cos(a) * u + math.sin(a) * v, z[2] + z[4] / 2, y - math.sin(a) * u + math.cos(a) * v, a, z[3], z[4], g, nom])
def ecole_(k, c, rayon=620, acces=12): # école et sa grande cour : bâtiment, parking et cour doivent tomber entre les rues, l'entrée près d'une rue
    c = T(c); f = F[k]; cote = (f[2] - f[0]) / 2; yb = f[3]; pb = {"cours_lumiere": 31.8, "cours_lumiere_2": 24.8}[k]; u, v = np.meshgrid(np.arange(-cote - 1, cote + 1, 1.6), np.arange(-yb - 1, -f[1] + 1, 1.6)); m = (v < -20) | (abs(u) < pb + .6); u, v = u[m], v[m]; mieux = None; ro = (yb + 21) / 2; dm = min(cote, (yb - 21) / 2) - 3
    for r_ in np.arange(0, rayon, 9.):
        for q in range(max(1, int(r_ / 9))):
            an = q * 2 * math.pi / max(1, int(r_ / 9)); mx, my = c[0] + math.cos(an) * r_, c[1] + math.sin(an) * r_
            if not (X0 + 90 < mx < X1 - 90 and Y0 + 90 < my < Y1 - 90) or lit(e, mx, my, RES) < min(dm, 57): continue # milieu de la cour assez loin de toute rue
            for a in np.arange(24) * math.pi / 12:
                co, si = math.cos(a), math.sin(a); x, y = mx + si * ro, my + co * ro; px, py = x + co * u + si * v, y - si * u + co * v
                if px.min() < X0 + 5 or px.max() > X1 - 5 or py.min() < Y0 + 5 or py.max() > Y1 - 5: continue
                av_ = lit(e, x + si * (-f[1] + 4), y + co * (-f[1] + 4), RES)
                if av_ > acces: continue
                if e[((py - Y0) / RES).astype(int), ((px - X0) / RES).astype(int)].min() < 1.5 or occ[(py - Y0).astype(int), (px - X0).astype(int)].any() or eau[((py - Y0) / RZ).astype(int).clip(0, h_ - 1), ((px - X0) / RZ).astype(int).clip(0, w - 1)].min() < 5: continue
                mieux = min(mieux or (1e9,), (av_, x, y, a))
            if mieux: break
        if mieux: break
    if not mieux: return ecole_(k, (c[0] / E + OX, c[1] / E + OY), rayon, acces + 20) if acces < 60 else print("PAS DE PLACE POUR", k)
    _, x, y, a = mieux; co, si = math.cos(a), math.sin(a); occ[(y - si * u + co * v - Y0).astype(int), (x + co * u + si * v - X0).astype(int)] = True; B.append([k, round(float(x), 2), round(float(y), 2), round(float(a), 4)]); print(k, "à", round(math.hypot(x - c[0], y - c[1])), "m de sa vraie place"); return (float(x), float(y), float(a))
rate = []; GRAND = {"stade": 420, "hotel_tour": 300, "siege_gta": 600, "palais": 260, "universite": 320, "stade_petit": 400, "grande_roue": 300, "cathedrale": 300, "marche": 300, "hopital": 560, "banque_tour": 420, "banque": 320, "siege": 300, "salle_sport": 300, "ceet_siege": 300, "cours_lumiere": 300, "cours_lumiere_2": 300, "yas_agence": 260, "ceet_agence": 260, "restaurant": 300, "lounge": 300}
LIEUX.append(["Ma villa", round(float(VILLA[0]), 1), round(float(VILLA[1]), 1), "villa", 3])
for p_ in POSES: lieu(*p_)
for nom, x, y, a in PAIL: lieu("paillote", "paillote", nom, (x, y, a), 2)
AEP = lambda k, s, w, a=0.: B.append([k, *[round(float(v), 2) for v in AE.M(s, w)], round(AE.ANGLE + a, 4)])
AEP("aeroport", *AE.AEROGARE); AEP("aero_tour", *AE.TOUR); [AEP(k, s, w, math.pi) for k, (s, w) in zip(("hangar_ligne", "hangar_jet", "hangar_bois"), AE.HANGARS)] # l'aérogare donne sur la ville d'un côté, sur les avions de l'autre
for nom, as_, aw_, imp in (("Aéroport international Gnassingbé Eyadéma", *AE.AEROGARE, 4), ("Tour de contrôle", *AE.TOUR, 1), ("Hangar de maintenance", 600, 285, 1), ("Hangar des jets privés", 512, 285, 2), ("Hangar Bois", 385, 285, 1)): LIEUX.append([nom, *[round(float(v), 1) for v in AE.M(as_, aw_)], "aeroport", imp])
for i, (g, nom, x, y, imp) in sorted(enumerate(LX), key=lambda q: (-(q[1][0] in ("siege_gta", "ceet_siege", "cours_lumiere", "cours_lumiere_2", "yas_agence", "ceet_agence")), -(q[1][0] in ("hopital", "banque_tour")), -max(q[1][4], 1.5 * (q[1][0] in ("lounge", "restaurant"))), -(F[MODELE(q[1][0], q[0])][2] - F[MODELE(q[1][0], q[0])][0]))):
    if nom.startswith("Port autonome"): x, y = 1185, 640
    k = MODELE(g, i); q = ecole_(k, (x, y)) if k.startswith("cours_") else borde(k, (x, y), GRAND.get(k, 170), 26 if imp > 1 else 12) or (borde({"hotel_grand": "hotel_petit", "hotel": "hotel_petit"}.get(k, k), (x, y), 330) if imp > 1 or k.startswith("hotel") else None)
    if not q and g in ("lounge", "restaurant"): k, g = "bar", "bar"; q = borde(k, (x, y), 200, 12)
    if q: lieu(B[-1][0], g, nom, q, imp)
    else: rate.append(nom)
for g, nom, x, y in (("hopital", "Grand Hôpital de Togo 2000", 930, 150), ("hopital", "Hôpital d'Attiégou", 1070, 245), ("hopital", "Hôpital de Kélégougan", 690, -80), ("hopital", "Hôpital de Baguida", 1450, 400), ("hopital", "Hôpital d'Agoè Nord", 40, -380), ("salle_sport", "Titan Gym Kégué", 715, 31), ("salle_sport", "Forme Plus Hédzranawoé", 728, 209), ("salle_sport", "Olympe Fitness Bè", 760, 640), ("salle_sport", "Muscu Club Agoè", 352, -295), ("salle_sport", "Énergie Gym Adidogomé", -100, 150), ("salle_sport", "Ring & Cardio Tokoin", 445, 559), ("salle_sport", "Atlas Sport Baguida", 1480, 430), ("salle_sport", "Gym de la Plage", 620, 890), ("salle_sport", "Cardio Center GTA", 360, 130), ("yas_agence", "Agence Yas Attiégou", 1060, 230), ("yas_agence", "Agence Yas Baguida", 1470, 430), ("yas_agence", "Agence Yas Kégué", 700, 40), ("yas_agence", "Agence Yas Adidogomé", -90, 140), ("banque_tour", "Banque du Golfe · Siège", 900, 170), ("banque_tour", "Banque de la Lagune · Siège", 690, 560)):
    q = borde(g, (x, y), GRAND.get(g, 300), 10); q and lieu(g, g, nom, q, 2 if g in ("hopital", "banque_tour") else 1); q or rate.append(nom)
def remplir(pas=165, loin=125): # aucune partie de la ville ne reste vide : là où il y a des rues sans rien, on ouvre des bars, des banques, des salles de sport…
    Q_ = R_ = random.Random(21); rot = "bar banque restaurant pharmacie_2 bar salle_sport lounge supermarche banque bar hotel_petit restaurant siege bar yas_agence lounge boutique banque restaurant halle".split(); n_ = Counter(); MAXI = dict(salle_sport=12, yas_agence=7, siege=12, hotel_petit=10, halle=5, supermarche=10, lounge=14, banque=26, boutique=10)
    NOMS = dict(bar=["Maquis {q}", "Bar Le Baobab {q}", "Buvette {q}", "Chez Kossi {q}", "Bar du Soir {q}"], banque=["Banque du Golfe {q}", "Banque de la Lagune {q}", "Crédit Lomé {q}"], restaurant=["La Table de {q}", "Le Fufu d'Or {q}", "Saveurs de {q}"], pharmacie_2=["Pharmacie {q}"], salle_sport=["Gym {q}", "Forme Plus {q}"], lounge=["{q} Lounge", "Le Patio {q} Lounge"], supermarche=["Supermarché {q}"], hotel_petit=["Hôtel {q}", "Résidence {q}"], siege=["Immeuble d'affaires {q}", "Société Générale de Travaux {q}"], yas_agence=["Agence Yas {q}"], boutique=["Boutique {q}"], halle=["Marché {q}"]); i = 0
    for cy in np.arange(Y0 + 60, Y1 - 60, pas):
        for cx in np.arange(X0 + 60, X1 - 60, pas):
            d = np.hypot(FACE[:, 0] - cx, FACE[:, 1] - cy); j = int(d.argmin())
            if d[j] > pas * .6: continue
            x, y = FACE[j, 0], FACE[j, 1]
            if min(math.hypot(x - l[1], y - l[2]) for l in LIEUX if l[3] != "quartier") < loin: continue
            for _ in range(5):
                g = rot[i % len(rot)]; i += 1
                if n_[g] >= MAXI.get(g, 99): continue
                q = borde(g, (x / E + OX, y / E + OY), 95, 3)
                if q: qn = min(CARREFOURS, key=lambda c: math.dist(T(c[1:]), (x, y)))[0].replace("Carrefour ", ""); t_ = NOMS[g]; nom = t_[n_[g] % len(t_)].format(q=qn); lieu(g, "hotel" if g == "hotel_petit" else g, nom, q, 1); n_[g] += 1; break
    print("quartiers remplis :", dict(n_))
# des parkings près des monuments, des sociétés, des marchés, des hôtels
VOISINS = [(nom, x, y, g) for nom, x, y, g, imp in LIEUX if g in ("palais", "stade", "stade_petit", "marche", "cathedrale", "mosquee", "eglise", "universite", "hotel_tour", "halle", "gare", "grande_roue", "ceet_siege", "independance", "siege", "concession", "hotel", "supermarche", "commissariat") and (imp > 1 or g not in ("hotel", "supermarche", "siege"))]; npk = 0
for nom, x, y, g in VOISINS:
    gros = g in ("palais", "stade", "marche", "cathedrale", "universite", "hotel_tour", "grande_roue", "independance", "ceet_siege", "stade_petit"); q = (gros and borde("parking", (x / E + OX, y / E + OY), 210, 2)) or borde("parking_petit", (x / E + OX, y / E + OY), 130, 2)
    if q: npk += 1; gros and LIEUX.append(["Parking · " + nom, round(float(q[0]), 1), round(float(q[1]), 1), "parking", 1])
print("parkings :", npk, "pour", len(VOISINS), "lieux")
remplir()
for i, (nom, x, y) in enumerate(zip(("Maquis Chez Tantie Akou", "Maquis Le Baobab", "Buvette du Carrefour", "Maquis La Détente", "Chez Da Yawa", "Maquis Bon Coin", "Buvette Le Repos", "Maquis Ablodé", "Chez Papa Kodjo", "Maquis La Source", "Buvette Espoir", "Maquis Miawoezon", "Chez Maman Essi", "Maquis Nouvelle Étoile"), *zip(*[CARREFOURS[j % len(CARREFOURS)][1:3] for j in range(0, 14 * 5, 5)]))): # petits bars de quartier, un peu partout
    q = borde("bar", (x, y), 320, -4); q and lieu("bar", "bar", nom, q, 1)
print("lieux placés :", len(LIEUX), "sans place :", rate)
for k, c, nom in (("tour_bceao", (390, 905), "Siège de la BCEAO"), ("tour_cedeao", (505, 700), "Siège de la CEDEAO"), ("banque_lames", (475, 800), "Banque centrale"), ("pharmacie", (300, 470), "Pharmacie du Boulevard"), ("immeuble_djidjole", (200, 218), "Résidence Djidjolé"), ("coin_orange", (505, 760), ""), ("hotel_brique", (262, 400), ""), ("immeuble_carrele", (430, 540), "")):
    q = borde(k, c, 330); q and nom and LIEUX.append([nom, round(q[0], 1), round(q[1], 1), "siege", 2])
for nom, x, y in CARREFOURS: q = min(noeuds, key=lambda q: math.dist(q[:2], T((x, y)))); d = math.dist(q[:2], T((x, y))); LIEUX.append([nom, *([round(v, 1) for v in (q[:2] if d < 90 else T((x, y)))]), "quartier", 4])
LIEUX.append(["Piste 04 · 22", *[round(float(v), 1) for v in AE.M(800, 0)], "aeroport", 1]); LIEUX.append(["Plage de Lomé", *[round(v, 1) for v in T((600, 925))], "plage", 2]); LIEUX.append(["Lagune de Bè", *[round(v, 1) for v in T((740, 610))], "plage", 1])
def passe(c, rayon=70, long_=26): # passerelle au-dessus d'un boulevard, à l'écart du carrefour
    c = T(c)
    for r_ in tr:
        if r_["t"] != BD: continue
        P = np.array(r_["p"]); D = np.hypot(*(P - c).T)
        for i in range(2, len(P) - 2):
            if long_ < D[i] < rayon and min(math.dist(P[i], q[:2]) for q in noeuds) > 24:
                d = P[i + 1] - P[i - 1]; a = math.atan2(-d[0], -d[1]); f = F["passerelle"]
                if any(occ[(cases(*P[i], a, b)[1] - Y0).astype(int).clip(0, occ.shape[0] - 1), (cases(*P[i], a, b)[0] - X0).astype(int).clip(0, occ.shape[1] - 1)].any() for b in ([-18.5, -2, -14, 11], [14, -2, 18.5, 11])): continue
                for b in ([-18.5, -2, -14, 11], [14, -2, 18.5, 11]): occuper(*P[i], a, b)
                B.append(["passerelle", round(P[i][0], 2), round(P[i][1], 2), round(a, 4)]); return (*P[i], a)
for c, nom in (((336.6, 103.6), "CARREFOUR GTA"), ((352, -295), "AGOÈ DEMAKPOÈ"), ((187, -187), "AGOÈ ASSIYÉYÉ"), ((499, 756), "DÉKON"), ((598, 596), "COLOMBE DE LA PAIX"), ((-112, 146), "ADIDOGOMÉ"), ((728, 209), "HÉDZRANAWOÉ"), ((131, 100), "TOTSI"), ((1190, 655), "PORT DE LOMÉ")):
    q = passe(c, 150)
    if q:
        for s_ in (0, math.pi): x, y, a = q; u, v, hh, l_, h_e = 0, 1.56, 6.55, 12, .9; ENS.append([x + math.sin(a + s_) * v, hh, y + math.cos(a + s_) * v, a + s_, l_, h_e, "quartier", nom])
    else: print("pas de passerelle à", nom)
for i in range(60): # conteneurs, grues et navires du port
    c = T((1100 + (i % 15) * 11, 728 + (i // 15) * 9)); lit_ = eau[int(np.clip((c[1] - Y0) / RZ, 0, h_ - 1)), int(np.clip((c[0] - X0) / RZ, 0, w - 1))]; lit_ > 8 and pose("conteneurs", c[0], c[1], .3, 3)
CENTRE, BOUL, RUE = "immeuble_1 immeuble_1 immeuble_2 coin_orange immeuble_carrele boutique echoppes boutique_1 boutique_2 pharmacie hotel_brique appart_djidjole immeuble_3 immeuble_loggias immeuble_loggias tour_verre immeuble_etroit_1 immeuble_etroit_2 immeuble_etroit_2 immeuble_bureaux".split(), "immeuble_1 echoppes echoppes boutique_1 boutique_2 boutique_3 villa_1 immeuble_carrele appart_djidjole hotel_brique villa_portail immeuble_2 maison_2 immeuble_djidjole pharmacie coin_orange immeuble_loggias chantier villa_cube immeuble_etroit_1 immeuble_etroit_1 immeuble_etroit_2 immeuble_bureaux".split(), "maison_1 maison_2 maison_3 maison_4 maison_5 maison_6 villa_1 villa_2 villa_3 villa_4 villa_portail echoppes boutique_1 maison_anges villa_cube villa_cube chantier immeuble_loggias".split()
RANG2 = RUE[:10]; HAUT2 = "immeuble_barre immeuble_1 immeuble_2 immeuble_etroit_2 immeuble_etroit_1 maison_2 maison_4 villa_1 villa_3".split() # derrière les grandes rues : plus haut
FIN_A, FIN_R = "immeuble_etroit_1 immeuble_etroit_2 boutique_1 boutique_3 immeuble_etroit_1 echoppes".split(), "boutique_1 boutique_3 immeuble_etroit_1 maison_3 villa_4 maison_6".split() # façades étroites pour combler les rues
RARE = {"immeuble_bureaux": 46, "immeuble_barre": 150, "tour_verre": 16, "immeuble_loggias": 90, "chantier": 34, "villa_cube": 110, "immeuble_djidjole": 12, "pharmacie": 4, "coin_orange": 26, "hotel_brique": 22, "appart_djidjole": 30, "immeuble_3": 14, "villa_portail": 80, "immeuble_carrele": 60, "boutique": 60, "banque": 14, "siege": 10}; nb = {}
GROS = np.array([T(c[1:]) for c in CARREFOURS[:24]])
def rang(P, hw, liste, recul, trou, pas=3.):
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); ln = cum[-1]
    for sd in (-1, 1):
        p = 6.; dernier = None
        while p < ln - 4:
            k = R.choice(liste)
            xx, yy = np.interp(p, cum, P[:, 0]), np.interp(p, cum, P[:, 1])
            if liste is not RANG2 and pas > 2 and np.hypot(GROS[:, 0] - xx, GROS[:, 1] - yy).min() < 110: k = R.choice(CENTRE)
            if k == dernier or (k in RARE and nb.get(k, 0) >= RARE[k]): p += .3; continue
            f = F[k]; m = p + (f[2] - f[0]) / 2; x, y = np.interp(m, cum, P[:, 0]), np.interp(m, cum, P[:, 1]); i = min(int(np.searchsorted(cum, m)), len(P) - 1); d = P[i] - P[i - 1]; d = d / np.hypot(*d); nx, ny = -d[1] * sd, d[0] * sd; o = hw + recul - f[1]; ok = pose(k, x + nx * o, y + ny * o, math.atan2(-nx, -ny), max(1.1, recul - 2.7) if recul < 8 else recul - 3.5, g=.1)
            if ok: nb[k] = nb.get(k, 0) + 1; dernier = k; p += f[2] - f[0] + R.uniform(*trou)
            else: p += min(pas, 1.5) if recul < 8 else pas
for n, t, P in sorted(L, key=lambda q: q[1]):
    if t == PI: continue
    c = P[len(P) // 2]; centre = math.hypot(c[0] - T((470, 800))[0], c[1] - T((470, 800))[1]) < 430; rang(P, LARG[t], CENTRE if centre and t <= AV else BOUL if t <= AV else RUE, {BD: 6.5, AV: 5., PA: 3.6, SA: 2.6}[t], (.3, 1.6) if centre else (.4, 2.6))
for n, t, P in L: # deuxième et troisième rangs, derrière les façades
    if t != PI: rang(P, LARG[t], FIN_A if t <= AV else FIN_R, {BD: 6.5, AV: 5., PA: 3.6, SA: 2.6}[t], (.15, .6), 1.2) # plus aucun trou en façade
for n, t, P in L:
    if t != PI: rang(P, LARG[t], HAUT2 if t <= AV else RANG2, 19., (.6, 3), 2.5); rang(P, LARG[t], HAUT2 if t == BD else RANG2, 34., (.8, 4), 2.5); rang(P, LARG[t], RANG2, 49., (1, 6), 2.5)
nr = len(B)
for _ in range(90000): # cœur des îlots
    if len(B) > nr + 5200: break
    x, y = R.uniform(X0 + 20, X1 - 20), R.uniform(Y0 + 20, Y1 - 20)
    if e.max() > 0 and 9 < lit(e, x, y, RES) and lit(herbe, x, y, RZ) < .3 and lit(sable, x, y, RZ) < .1 and lit(usine, x, y, RZ) < .2 and lit(aero, x, y, RZ) < .1 and lit(e, x, y, RES) < 59: pose(R.choice(RUE[:10]), x, y, math.atan2(lit(e, x - 6, y, RES) - lit(e, x + 6, y, RES), lit(e, x, y - 6, RES) - lit(e, x, y + 6, RES)), 7, g=.7)
nr = len(B)
for jx in np.arange(X0 + 24, X1 - 24, 17.): # loin des rues : quartiers en damier, vus de loin
    for jy in np.arange(Y0 + 24, Y1 - 24, 18.):
        if R.random() > .72 or lit(e, jx, jy, RES) < 45: continue
        qx, qy = jx // 210, jy // 210; an = math.sin(qx * 12.9 + qy * 78.2) * .7; x, y = jx + R.uniform(-1.5, 1.5), jy + R.uniform(-1.5, 1.5)
        if lit(herbe, x, y, RZ) < .3 and lit(sable, x, y, RZ) < .1 and lit(usine, x, y, RZ) < .2 and lit(aero, x, y, RZ) < .1: pose(R.choice(RANG2 + ["immeuble_1", "immeuble_etroit_2"]), x, y, an + R.choice((0, math.pi / 2)), 7, g=.6)
print("bâtiments :", len(B), "dont loin des rues", len(B) - nr)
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
occ &= ~TERRAIN # dehors devant l'aérogare : lampadaires, palmiers, voitures
def aero_():
    def suite(P): # clôture grillagée, par panneaux de huit mètres
        for a, b in zip(P, P[1:]):
            l = math.dist(a, b); n = max(1, round(l / 8)); k_ = l / n / 8
            for i in range(n): u = (i + .5) / n; x, y = AE.M(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); p, q = AE.M(*a), AE.M(*b); PL.append(["grillage", round(float(x), 2), round(float(y), 2), round(math.atan2(-(q[1] - p[1]), q[0] - p[0]), 3), 1.]); occuper(x, y, PL[-1][3], [-4, -.4, 4, .4])
    c = []
    for q in AE.CLOTURE + [None]:
        if q is None: suite(c); c = []
        else: c.append(q)
    for b in B:
        if b[0] in ("aeroport", "aero_tour") or b[0].startswith("hangar_"): occuper(b[1], b[2], b[3], F[b[0]], 1)
    al_ = lambda s, w, a: (*[round(float(v), 2) for v in AE.M(s, w)], round(AE.ANGLE + a, 3))
    for s in range(706, 1060, 4): # deux grands parkings dans la boucle, de part et d'autre du jardin
        for w, a in ((388, 0.), (399, math.pi), (424, 0.), (435, math.pi)):
            if not 838 < s < 942 and R.random() < .72: x, y, a_ = al_(s * .998 + R.uniform(-.1, .1), w, a); PL.append([R.choice(["v_berline", "v_berline", "v_break", "v_taxi", "v_minibus"]), x, y, a_, 1.])
    for s in range(846, 940, 13): # palmiers royaux, haies et flamboyants du jardin
        for w in (383, 411, 441): x, y, a_ = al_(s, w, 0); PL.append(["palmier_royal" if w != 411 else "flamboyant", x, y, R.uniform(0, 6), round(R.uniform(.95, 1.2), 2)])
        for w in (394, 428): x, y, a_ = al_(s + 6, w, 0); PL.append(["haie_2" if s % 2 else "haie_1", x, y, a_, 1.2])
    for s in list(range(706, 838, 22)) + list(range(950, 1060, 22)): x, y, a_ = al_(s, 411, 0); PL.append(["lampe_double", x, y, a_ + math.pi / 2, 1.]); x, y, a_ = al_(s + 11, 411, 0); PL.append(["palmier_royal", x, y, 1., 1.])
    x, y, a_ = al_(870, 411, 0); PL.append(["aero_parking", x, y, a_, 1.]) # parking, jardin, drapeaux
    for s, w in ((688, 272), (740, 274), (792, 274), (844, 274), (896, 274), (948, 274), (1000, 274), (1052, 274), (1078, 262), (1132, 262), (1187, 262), (1242, 262), (1300, 262), (640, 262), (556, 276), (448, 276), (362, 262)): x, y, a_ = al_(s, w, 0); PL.append(["mat_lum", x, y, a_, 1.]); occuper(x, y, a_, [-1, -1, 1, 1])
    for k, s, w, a in (("e_bus", 1092, 275, 1.57), ("e_bus", 1106, 275, 1.57), ("e_tracteur", 700, 268, .1), ("e_tracteur", 804, 269, 0), ("e_tracteur", 908, 269, -.1), ("e_tracteur", 1012, 269, 0), ("e_bagages", 731, 262, .2), ("e_bagages", 834, 262, 0), ("e_bagages", 939, 262, -.2), ("e_bagages", 990, 274, 1.57), ("e_citerne", 751, 236, .3), ("e_citerne", 959, 234, 0), ("e_citerne", 1310, 262, 0), ("e_pompier", 672, 268, 0), ("e_pompier", 665, 268, 0), ("e_escabeau", 1290, 266, .4), ("e_escabeau", 1284, 266, .3), ("e_bagages", 1172, 268, 1.57)): x, y, a_ = al_(s, w, a); PL.append([k, x, y, a_, 1.]); occuper(x, y, a_, [-1.5, -5.5, 1.5, 5.5])
aero_()
om = Image.fromarray((occ * 255).astype("u1")).resize((occ.shape[1] // 2 * 2, occ.shape[0] // 2 * 2)); o1, o2 = (np.asarray(om.filter(ImageFilter.GaussianBlur(k)), float) / 255 for k in (1.1, 3.2)); Image.fromarray((np.round(np.clip(o1 * .75 + o2 * .45, 0, 1) * 24) / 24 * 255).astype("u1"), "L").resize((int(occ.shape[1] / 1.5), int(occ.shape[0] / 1.5)), Image.BOX).quantize(32).convert("L").save(os.path.join(G, "textures", "ombre.png")) # le ciel est caché au pied des murs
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
    pot = None; hw = LARG[t]; mer_ = lit(mer, *P[len(P) // 2], RZ) < 130
    for i, (x, y, d) in enumerate(long(P, 13 if t < PA else 17)):
        if t == BD and lit(aut, x, y, RES) > 15: # terre-plein : lampadaires doubles, palmiers nains, haies
            if i % 3 == 0: occ[int(y - Y0), int(x - X0)] = True; PL.append(["lampe_double", round(x, 2), round(y, 2), round(math.atan2(-d[0], -d[1]), 3), 1.])
            elif i % 3 == 1: PL.append(["palmier_nain" if i % 2 else "haie_1", round(x, 2), round(y, 2), R.uniform(0, 6), round(R.uniform(.7, .95), 2)])
        for sd in (-1, 1):
            nx, ny = -d[1] * sd, d[0] * sd; q = (x + nx * (hw + 1.6), y + ny * (hw + 1.6))
            if t in (AV, PA) and (i + (sd > 0) * 2) % 4 == 0: plante("lampe", *q, 1, 1.2, .5, math.atan2(-nx, -ny))
            elif (t == SA and sd > 0 and i % 2 == 0) or (t in (AV, PA) and sd < 0 and i % 3 == 1): 
                if plante("poteau", *q, 1, 1.0, .5, math.atan2(-d[0], -d[1])):
                    if pot and 20 < math.hypot(q[0] - pot[0], q[1] - pot[1]) < 75: PL.append(["cable", *pot, math.atan2(pot[0] - q[0], pot[1] - q[1]), 1., math.hypot(q[0] - pot[0], q[1] - pot[1])]) # fils jusqu'au poteau d'avant
                    pot = (round(q[0], 2), round(q[1], 2))
            elif R.random() < (.62 if t < PA else .38): k = R.choice(["cocotier_1", "cocotier_2"] if mer_ else ["manguier_1", "manguier_3", "manguier_3", "manguier_2", "manguier_1", "palmier_royal", "cocotier_2", *(["flamboyant"] if R.random() < .45 else ["manguier_2"])] if t < PA else ["manguier_1", "manguier_3", "manguier_2"]); plante(k, *q, R.uniform(.75, 1.05), 1.2, 1.7)
        if t <= AV and lit(sable, x, y, RZ) < .4:
            for sd in (-1, 1): # étals sous parasol, avec chaises et bricoles à renverser
                if R.random() < (.42 if t == AV else .24):
                    nx, ny = -d[1] * sd, d[0] * sd; q = (x + nx * (hw + 3.1) + d[0] * 5, y + ny * (hw + 3.1) + d[1] * 5)
                    if lit(e, *q, RES) > 2.3 and plante("_", *q, 1, 2.2, 1.2):
                        PL.pop(); objet("parasol_%d" % R.randint(1, 4), *q, math.atan2(-nx, -ny))
                        for _ in range(R.randint(1, 3)): objet(R.choice(["o_chaise", "o_chaise", "o_bidon", "o_caisse", "o_poubelle", "o_table"]), q[0] + d[0] * R.uniform(1.8, 4) * R.choice((-1, 1)), q[1] + d[1] * R.uniform(1.8, 4) * R.choice((-1, 1)))
for b in list(B): # voitures des parkings
    for u, v, a_ in F.get("autos:" + b[0], []):
        if R.random() < .86: c, s_ = math.cos(b[3]), math.sin(b[3]); PL.append([R.choice(["v_berline", "v_berline", "v_break", "v_taxi", "v_berline", "v_break"]), round(b[1] + c * u - s_ * v, 2), round(b[2] - s_ * u - c * v, 2), round(b[3] + a_, 3), 1.])
FEUX = []
for i, q in enumerate(noeuds): # feux aux grands carrefours, panneaux d'affichage
    V = [(t["l"], np.array(t["p"][min(4, len(t["p"]) - 1)] if t["a"] == i else t["p"][-min(5, len(t["p"]))]) - q[:2]) for t in tr if i in (t["a"], t["b"]) and t["t"] <= AV]
    if len(V) < 3 or q[2]: continue
    ax = V[0][1] / np.hypot(*V[0][1]); FEUX.append([i, round(float(ax[0]), 3), round(float(ax[1]), 3)])
    for l, v in V: v = v / np.hypot(*v); m = 13 + 3; x, y = q[0] + v[0] * m + v[1] * (l + 1.9), q[1] + v[1] * m - v[0] * (l + 1.9); plante("feu_tricolore", x, y, 1, .8, .5, math.atan2(-v[1], v[0]) + math.pi / 2) and PL[-1].append(0 if abs(float(v @ ax)) > .7 else 1)
    v = V[0][1] / np.hypot(*V[0][1]); s = V[1][1] / np.hypot(*V[1][1]); b = v + s; b = b / max(.2, np.hypot(*b)); 
    for r in (24, 28, 32): 
        if plante("panneau_%d" % R.randint(1, 4), q[0] + b[0] * r, q[1] + b[1] * r, 1, 3.2, 3, math.atan2(-b[0], -b[1])): break
ys, xs = np.where((sable > .3) & (mer > 9) & (mer < 60)); S_ = R.sample(range(len(xs)), min(len(xs), 700))
for i in S_: plante(R.choice(["cocotier_1", "cocotier_1", "cocotier_2"]), X0 + (xs[i] + R.random()) * RZ, Y0 + (ys[i] + R.random()) * RZ, R.uniform(.8, 1.2), 3, 1.5)
for i in S_[:140]:
    if mer[ys[i], xs[i]] < 20: pose("pirogue", X0 + xs[i] * RZ, Y0 + ys[i] * RZ, R.uniform(-.5, .5) + 1.6, 3)
ys, xs = np.where((mer < -7) & (mer > -75)); npi = 0 # pirogues à flot, au large de la plage et dans la lagune
for i in R.sample(range(len(xs)), min(len(xs), 400)):
    x, y = X0 + xs[i] * RZ, Y0 + ys[i] * RZ; px, py = cases(x, y, 0, [-6, -6, 6, 6]); npi < 90 and px.min() > X0 + 4 and px.max() < X1 - 4 and py.max() < Y1 - 4 and not occ[(py - Y0).astype(int), (px - X0).astype(int)].any() and (B.append(["pirogue", round(float(x), 2), round(float(y), 2), round(R.uniform(0, 6.28), 3)]), occuper(x, y, 0, [-9, -9, 9, 9]), globals().update(npi=npi + 1))
print("pirogues à flot :", npi)
for n, t, P in L: # voitures et motos garées entre le trottoir et les façades
    if t not in (AV, BD): continue
    for x, y, d in long(P, 21, 4):
        for sd in (-1, 1):
            nx, ny = -d[1] * sd, d[0] * sd; u = R.random(); o = LARG[t] + 3.45; q = (x + nx * o, y + ny * o)
            if lit(sable, *q, RZ) > .3: continue
            if .90 < u and t == AV or u > .94: plante(R.choice(["kiosque_1", "kiosque_2"]), x + nx * (LARG[t] + 3.9), y + ny * (LARG[t] + 3.9), 1, 2.6, 1.6, math.atan2(-nx, -ny))
            elif u < .30: plante(R.choice(["v_berline", "v_berline", "v_break", "v_taxi", "v_minibus"]), *q, 1, 2.9, 2.3, math.atan2(-d[0], -d[1]) + (math.pi if sd < 0 else 0) + R.uniform(-.04, .04))
            elif u < .52:
                for j in range(R.randint(2, 4)): plante("moto_garee", q[0] + d[0] * j * 1.05, q[1] + d[1] * j * 1.05, 1, 2.6, .4, math.atan2(-nx, -ny) + R.uniform(-.15, .15))
n0 = len(PL)
for _ in range(30000): # arbres des cours, herbes hautes
    if len(PL) > n0 + 3200: break
    x, y = R.uniform(X0 + 8, X1 - 8), R.uniform(Y0 + 8, Y1 - 8); he = lit(herbe, x, y, RZ)
    if lit(sable, x, y, RZ) < .2 and (he < .5 or R.random() < .25) and lit(usine, x, y, RZ) < .3 and not (T((770, 0))[0] < x < T((1100, 0))[0] and T((0, 200))[1] < y < T((0, 540))[1] and he > .4): plante(R.choice(["manguier_1", "manguier_2", "manguier_2", "manguier_3", "cocotier_1", "cocotier_2", "haie_1", "haie_2", "flamboyant" if R.random() < .3 else "manguier_1"]), x, y, R.uniform(.8, 1.25), 4, 2.6)
n1 = len(PL)
for _ in range(60000):
    if len(PL) > n1 + 13000: break
    x, y = R.uniform(X0 + 8, X1 - 8), R.uniform(Y0 + 8, Y1 - 8); ee = lit(e, x, y, RES)
    if lit(sable, x, y, RZ) < .15 and lit(eau, x, y, RZ) > 1 and (ee > 3.4 and ee < 12 or lit(herbe, x, y, RZ) > .5 and ee > 1) and not occ[int(y - Y0), int(x - X0)]: PL.append(["herbe", round(x, 2), round(y, 2), round(R.uniform(0, 6), 2), round(R.uniform(.7, 1.5), 2)])
print(len(B), "bâtiments", dict(Counter(b[0] for b in B).most_common(50))); print(len(PL), "plantes et mobilier", dict(Counter(b[0] for b in PL))); print(len(OB), "objets")
import heapq
def chemin(a, b): # plus court chemin d'un carrefour à l'autre
    D, V, T_ = {a: 0}, {}, [(0, a)]
    while T_:
        d, u = heapq.heappop(T_)
        if u == b: break
        for q in tr:
            for x, y, P in ((q["a"], q["b"], q["p"]), (q["b"], q["a"], q["p"][::-1])):
                if x == u and q["t"] <= PA and d + len(P) * (1 + (q['t'] == PA)) < D.get(y, 1e9): D[y] = d + len(P) * (1 + (q['t'] == PA)); V[y] = (u, P, q["l"]); heapq.heappush(T_, (D[y], y))
    out = []
    while b != a: u, P, l = V[b]; out = [(P, l)] + out; b = u
    return out
CIRCUIT = ((499, 756), (248, 377.5), (336.6, 103.6), (598.5, 596.5))
pres = lambda c: min(range(len(noeuds)), key=lambda i: math.hypot(noeuds[i][0] - T(c)[0], noeuds[i][1] - T(c)[1])); etapes = [pres(c) for c in CIRCUIT]; CI = []
morceaux = [(P, l) for a, b in zip(etapes, etapes[1:] + etapes[:1]) for P, l in chemin(a, b)]
def rond(q): return next((n for n in noeuds if n[2] and math.hypot(n[0] - q[0], n[1] - q[1]) < 3), None)
for P, l in morceaux:
    r0, r1 = rond(P[0]), rond(P[-1]); P = np.array(P); d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None]; P = P + np.stack([-d[:, 1], d[:, 0]], 1) * l * .5; m = 3 if len(P) > 8 else 1; P = P[7 if r0 else m:-7 if r1 else -m]
    if r0 and CI: # rond-point : on le contourne par la droite
        a0, a1 = (math.atan2(q[1] - r0[1], q[0] - r0[0]) for q in (CI[-1], P[0])); da = (a0 - a1) % (2 * math.pi); k = max(3, int(da / .25)); CI += [[round(r0[0] + r0[2] * math.cos(a0 - da * j / k), 2), round(r0[1] + r0[2] * math.sin(a0 - da * j / k), 2)] for j in range(1, k)]
    CI += [[round(float(x), 2), round(float(y), 2)] for x, y in P]
Q = np.array(CI) # virages arrondis, points réguliers
for _ in range(2): Q = np.stack([Q * .75 + np.roll(Q, -1, 0) * .25, Q * .25 + np.roll(Q, -1, 0) * .75], 1).reshape(-1, 2)
cu = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.vstack([Q, Q[:1]]), axis=0).T))]); u = np.arange(0, cu[-1] - 3, 6.); Q = np.vstack([Q, Q[:1]]); CI = [[round(float(np.interp(v, cu, Q[:, k])), 2) for k in (0, 1)] for v in u]
dep = route("Boulevard du 13 Janvier"); droit = lambda i, s_: sum(np.hypot(*(dep[min(max(i + s_ * k, 0), len(dep) - 1)] - dep[i] - s_ * k * (dep[i + 1] - dep[i]))) for k in range(4, 40, 4)); i = min(range(12, len(dep) - 46), key=lambda i: droit(i, 1)) # départ dans la plus longue ligne droite
d = dep[i + 1] - dep[i]; d /= np.hypot(*d); dx = dep[i] + np.array([-d[1], d[0]]) * 7
AXES = [(n, t, np.asarray(P)) for n, t, P in L if t != PI]; CIa = np.array(CI) # rien au milieu d'une autre rue ni sur la trajectoire du circuit
def gene(x, y): return np.hypot(*(CIa - (x, y)).T).min() < 3.4 or sum(np.hypot(*(P - (x, y)).T).min() < (LARG[t] + .6 if np.hypot(*(P - (x, y)).T).min() > 1.2 else 0) for _, t, P in AXES) > 0
MARQUE = [(b, F["ens:" + b[0]]) for b in B if b[0] in ("siege_gta", "ceet_siege", "ceet_agence", "yas_agence", "cours_lumiere", "cours_lumiere_2", "restaurant", "lounge", "hopital", "banque", "banque_tour", "salle_sport", "siege", "port_siege", "sarakawa", "elfa", "patio", "ambassadors", "harmonie", "bruschetta", "gourmet", "fetiches")]
def cache(x, y): # arbre planté devant l'enseigne d'un grand lieu
    for b, e_ in MARQUE:
        c, s_ = math.cos(b[3]), math.sin(b[3]); u, v = x - b[1], y - b[2]
        if abs(u * c - v * s_ - e_[0]) < e_[3] / 2 + 6 and 0 < u * s_ + v * c + e_[1] < 20: return True
    return False
avant = len(PL); PL = [b for b in PL if not (b[0].split("_")[0] in ("manguier", "flamboyant", "cocotier", "palmier") and cache(b[1], b[2]))]; print("arbres retirés devant les enseignes :", avant - len(PL))
avant = len(PL); PL = [b for b in PL if not (b[0] in ("lampe_double", "palmier_nain", "haie_1") and gene(b[1], b[2]))]; print("gênants retirés :", avant - len(PL))
# ------------------------------------------------------------------ décor en binaire : un modèle = une suite de lignes de 20 nombres, rangées par case de 48 m ; puis le lointain par grands carrés
CASE, LOIN = 48., 640.; lin = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)]; TEINTES = [lin(h) for h in ("#f3e3c3", "#e9c9a0", "#d6e0d4", "#f0cfbf", "#ece8dc", "#cfdce4", "#efe0ac", "#dda68a", "#f7f4ec", "#d8c3a5", "#e8d5c0", "#c9b795")]
REP = "aeroport aero_tour hangar_ligne hangar_jet hangar_bois tour_bceao tour_cedeao banque_lames aerogare lions colombe grue avion cathedrale independance marche hotel_tour siege_gta stade grande_roue palais banque_tour usine cargo mosquee ceet_siege cours_lumiere cours_lumiere_2 ceet_agence yas_agence villa restaurant lounge paillote bar hopital banque siege salle_sport paquebot grue_rouge grue_verte porte_terminal palais_lome port_siege sarakawa elfa patio ambassadors harmonie bruschetta gourmet fetiches cascade".split(); FL = json.load(open(os.path.join(G, "donnees", "loin.json"))); reperes, V, VL, RH = [], {}, {}, random.Random(3)
for groupe, plante_ in ((B, 0), (PL, 1)):
    for b in groupe:
        k, x, y, a = b[:4]; s_ = b[4] if len(b) > 4 else 1.; cx, cy = int((x - X0) // CASE), int((y - Y0) // CASE); te, gr = RH.choice(TEINTES), RH.random(); c, s = math.cos(a), math.sin(a)
        if k in REP: reperes.append(b[:4]); continue
        cu = [b[5] if len(b) > 5 else 0, 0, 0, 0] if k == "feu_tricolore" else [*te, gr]; V.setdefault(k, {}).setdefault((cy, cx), []).append([c * s_, 0, s * s_, x, 0, s_, 0, 0, -s * s_, 0, c * s_, y, 1, 1, 1, 1, *cu])
        if k == "cable": n = b[5]; h = (n / 60) ** 2; V[k][(cy, cx)][-1][:12] = [c, 0, s * n, x, 0, h, 0, 8.32, -s, 0, c * n, y]; continue
        l = FL.get(k); f = k.split("_")[0]; g = (int((x - X0) // LOIN), int((y - Y0) // LOIN))
        if f in ("cocotier", "palmier") and k != "palmier_nain": VL.setdefault((2, *g), []).append([c * s_, 0, s * s_, x, 0, s_, 0, 0, -s * s_, 0, c * s_, y, .16, .24, .05, 1, cx, cy, 4 + gr * .9, 0])
        elif f in ("manguier", "flamboyant"): VL.setdefault((1, *g), []).append([c * s_, 0, s * s_, x, 0, s_, 0, 0, -s * s_, 0, c * s_, y, *((.55, .075, .015) if f == "flamboyant" else (.055, .12, .022)), 1, cx, cy, 3 + gr * .9, 0])
        elif not plante_ and l and l["boite"]:
            q = l["boite"]; mu = te if l["teinte"] else l["mur"]; mu = [.42, .36, .29] if f == "cloture" else mu; u, v = (q[0] + q[2]) / 2, -(q[1] + q[3]) / 2; lx, ly = q[2] - q[0], q[3] - q[1]
            if f == "pirogue": mu, lx, ly, q = RH.choice(([.30, .12, .05], [.05, .16, .30], [.32, .24, .08], [.07, .22, .12])), 1.3, 9.6, [*q[:4], .78] # de loin : une coque basse, sans façade
            VL.setdefault((0, *g), []).append([c * lx, 0, s * ly, x + c * u + s * v, 0, q[4], 0, 0, -s * lx, 0, c * ly, y - s * u + c * v, *mu, 1, cx, cy, (2 if f in ("cloture", "pirogue") else 1 if l["pente"] else 0) + gr * .9, gr])
lignes, idx, n_ = [], {}, 0
for k, v in V.items():
    d0 = []
    for (cy, cx), q in sorted(v.items()): d0 += [cx, cy, len(q)]; lignes += q
    idx[k] = [n_, *d0]; n_ += sum(len(q) for q in v.values())
loin_ = []
for k, q in sorted(VL.items()): # bâtiments : les hauts d'abord, vus de plus loin que les maisons basses et les murs
    q.sort(key=lambda v: v[5] < 11) if k[0] == 0 else None; loin_.append([*k, n_, len(q), sum(v[5] >= 11 for v in q) if k[0] == 0 else len(q)]); lignes += q; n_ += len(q)
T_ = np.array(lignes, "f4"); T_ = np.round(T_ * 512) / 512; open(os.path.join(G, "donnees", "decor.bin"), "wb").write(zlib.compress(T_.astype("<f4").tobytes(), 9)); print("décor :", T_.shape, os.path.getsize(os.path.join(G, "donnees", "decor.bin")) // 1024, "Ko")
# enseignes : les vrais noms, en lettres peintes (aucun logo)
from PIL import ImageDraw, ImageFont
CW, CH = 340, 44; noms_ = sorted({q[7] for q in ENS}); nl = math.ceil(len(noms_) / 6); im = Image.new("L", (2048, nl * CH)); dr = ImageDraw.Draw(im); PO = next(f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.exists(f))
def texte(nom, l, h):
    for ta in range(40, 9, -1):
        fo = ImageFont.truetype(PO, ta); mots = nom.split(); cand = [nom] + (["\n".join((" ".join(mots[:i]), " ".join(mots[i:]))) for i in range(1, len(mots))] if len(nom) > 15 else [])
        for t_ in cand:
            b_ = dr.multiline_textbbox((0, 0), t_, font=fo, spacing=0, align="center")
            if b_[2] - b_[0] <= l and b_[3] - b_[1] <= h: return t_, fo, b_
    return nom, fo, b_
for i, nom in enumerate(noms_): x, y = (i % 6) * CW, i // 6 * CH; t_, fo, b_ = texte(nom, CW - 14, CH - 8); dr.multiline_text((x + CW / 2 - (b_[0] + b_[2]) / 2, y + CH / 2 - (b_[1] + b_[3]) / 2), t_, fill=255, font=fo, spacing=0, align="center")
im.save(os.path.join(G, "textures", "enseignes.png"))
COUL = {"port": ("#fbfbf8", "#1f5a9a"), "hotel_tour": ("#2b2f36", "#ffd98a"), "loisirs": ("#1b1d20", "#ffffff"), "cascade": ("#5a3620", "#f6e7c4"), "ceet_siege": ("#f7f6f1", "#c8202e"), "ceet_agence": ("#f7f6f1", "#c8202e"), "yas_agence": ("#12357f", "#ffd21f"), "cours_lumiere": ("#c8202e", "#ffffff"), "cours_lumiere_2": ("#c8202e", "#ffffff"), "station": ("#c8202e", "#ffffff"), "pharmacie_2": ("#177a42", "#ffffff"), "banque": ("#23405f", "#ffffff"), "hotel": ("#2b2f36", "#ffd98a"), "supermarche": ("#b8361f", "#fff3d8"), "bar": ("#1a1412", "#ffcf5a"), "restaurant": ("#241a14", "#ffd9a0"), "lounge": ("#0e0d12", "#d9a0ff"), "paillote": ("#5a3a22", "#fff0c8"), "ecole": ("#2f6a9a", "#ffffff"), "salle_sport": ("#1c1f24", "#ff8a4a"), "parking": ("#1f4fa0", "#ffffff"), "temple": ("#5a3a7a", "#ffffff"), "eglise": ("#ece4d2", "#5a3420"), "halle": ("#d8d2c4", "#8a2f22"), "marche": ("#e4dbc6", "#8a2f22"), "commissariat": ("#e8e4d8", "#23405f"), "clinique": ("#e8e6de", "#1f6f80"), "hopital": ("#e8e6de", "#1f6f80"), "quartier": ("#1f4f8c", "#ffffff"), "siege": ("#23303c", "#ffffff"), "siege_gta": ("#12357f", "#ffd21f"), "gare": ("#1f7a5c", "#ffffff"), "boutique": ("#22303c", "#ffb43a"), "concession": ("#2b3138", "#ffffff"), "usine": ("#2b4a6a", "#ffffff"), "stade": ("#0b6b45", "#ffe27a"), "stade_petit": ("#0b6b45", "#ffe27a"), "grande_roue": ("#e8443a", "#ffffff"), "hotel_tour": ("#2b2f36", "#ffd98a"), "mosquee": ("#eae6da", "#2f7f5c"), "universite": ("#8c4a34", "#fff3d8"), "cathedrale": ("#e9dfc6", "#7d3a2c"), "independance": ("#d8c6a2", "#4a3a22"), "palais": ("#f0ece2", "#7d3a2c"), "banque_tour": ("#e6dcc4", "#3a3226")}
def ligne_ens(q): i = noms_.index(q[7]); f, t_ = (lin(c) for c in COUL.get(q[6], ("#23303c", "#ffffff"))); return [round(v, 4) for v in (q[0], q[1], q[2], q[3], q[4], q[5], i % 6, i // 6, *f, *t_)]
# plan de poche et grande carte
F2 = 2; im = np.zeros((H // F2, W // F2, 4), "u1"); ii, jj = np.arange(W // F2) * F2, np.arange(H // F2) * F2; e_ = np.minimum.reduce([e[jj + a][:, ii + b] for a in (0, 1) for b in (0, 1)]); ty_ = ty[jj][:, ii]; Z = lambda M_: M_[((jj + 1) * RES / RZ).astype(int).clip(0, h_ - 1)][:, ((ii + 1) * RES / RZ).astype(int).clip(0, w - 1)]
im[Z(herbe) > .5] = (96, 140, 92, 120); im[Z(sable) > .5] = (237, 214, 158, 130); im[Z(eau) < 0] = (76, 140, 204, 190); r_ = e_ < 1; im[r_] = (255, 255, 255, 150); im[r_ & (ty_ == AV)] = (255, 255, 255, 235); im[r_ & (ty_ == BD)] = (255, 214, 120, 255); im[r_ & (ty_ == PI)] = (200, 206, 220, 220); Image.fromarray(im, "RGBA").save(os.path.join(G, "textures", "plan.png"))
json.dump(dict(origine=[X0, Y0], taille=[W, H], resolution=RES, zones=RZ, etendue=[X1 - X0, Y1 - Y0], depart=[round(float(dx[0]), 2), round(float(dx[1]), 2), round(math.atan2(-d[0], -d[1]), 4)], lieux=LIEUX, noeuds=noeuds, troncons=tr, circuit=CI, reperes=reperes, places=[b[:4] for b in B if b[0] in INT], decor=idx, loin=loin_, lignes=n_, enseignes=dict(rangs=nl, h=CH, l=CW, liste=[ligne_ens(q) for q in ENS]), objets=OB, feux=FEUX), open(os.path.join(G, "donnees", "lome.json"), "w"), separators=(",", ":"), ensure_ascii=False)
json.dump(dict(o=[*AE.O], u=[*AE.U], n=[*AE.N], angle=AE.ANGLE, piste=AE.PISTE, voie=AE.VOIE, tarmac=AE.TARMAC, aerogare=AE.AEROGARE, tour=AE.TOUR, hangars=AE.HANGARS, bretelles=AE.BRETELLES, biais=AE.BIAIS, postes=AE.POSTES, aularge=AE.AULARGE), open(os.path.join(G, "donnees", "aeroport.json"), "w"), separators=(",", ":"))
if len(sys.argv) > 1: # aperçu du plan
    im = np.zeros((H, W, 3), "u1"); im[:] = (196, 150, 110); Z = lambda M_: M_[(np.arange(H) * RES / RZ).astype(int).clip(0, h_ - 1)][:, (np.arange(W) * RES / RZ).astype(int).clip(0, w - 1)]
    im[Z(herbe) > .5] = (120, 150, 80); im[Z(sable) > .5] = (235, 214, 160); im[Z(eau) < 0] = (70, 130, 190); im[e < 0] = (60, 60, 64); im[(e < 0) & (ty == PA)] = (130, 120, 110); im[(e < 0) & (ty == SA)] = (216, 176, 130); o = occ[(np.arange(H) * RES).astype(int).clip(0, occ.shape[0] - 1)][:, (np.arange(W) * RES).astype(int).clip(0, occ.shape[1] - 1)]; im[o & (e > 0)] = (240, 236, 226); Image.fromarray(im).save(sys.argv[1])
