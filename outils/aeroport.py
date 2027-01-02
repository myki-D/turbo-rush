# L'aéroport de Lomé-Tokoin : géométrie partagée par ville_lome.py (sol, rues), lome_aeroport.py (modèles) et le jeu (donnees/aeroport.json).
# Repère de la piste : s le long de la piste (vers le nord-est), w vers l'ouest, du côté de l'aérogare ; w = 0 au milieu de la piste. En mètres de jeu.
import json, math, os
import numpy as np
U = np.array([.6203, -.7843]); U /= np.hypot(*U); N = np.array([U[1], -U[0]]); O = np.array([285., -245.]) + 15 * N
M = lambda s, w: O + s * U + w * N # repère de la piste -> monde (x, z)
def sw(p): q = np.asarray(p, float) - O; return float(q @ U), float(q @ N)
ANGLE = math.atan2(N[0], N[1]) # façade tournée vers l'ouest (côté ville) ; + pi : vers la piste
PISTE = (90., 1500., 30.); VOIE = (309., 1491., 120., 12.); TARMAC = (345., 1340., 132., 285.); BRETELLES = (322., 690., 1090., 1478.); BIAIS = ((470., 610.), (1290., 1150.)) # bretelles droites, et sorties rapides (départ sur la piste, arrivée sur la voie)
AEROGARE = (870., 335.); TOUR = (648., 318.); HANGARS = ((600., 285.), (512., 285.), (385., 285.)); POSTES = [(s, 244.3) for s in (714, 766, 818, 870, 922, 974, 1026)]; AULARGE = [(s, 205.) for s in (1105, 1160, 1215, 1275)]
# le tour du terrain, par les rues qui le bordent : tout ce qui est dedans disparaît
TOUR_Z = [(-56, -36), (-75, 19), (81, 107), (270, 107), (270, 334), (417, 446), (611, 478), (700, 489), (812, 505), (853, 519), (896, 536), (930, 578), (1125, 578), (1200, 538), (1290, 505), (1450, 390), (1555, 210), (1592, 20), (1570, -140), (1450, -198), (1250, -190), (1015, -182), (888, -100), (782, -77), (707, -122), (440, -172), (88, -77), (20, -46)]
ANNEAU = [(896, 544), (1000, 553), (1100, 552), (1200, 535), (1290, 505), (1375, 456), (1450, 390), (1510, 306), (1555, 210), (1583, 115), (1592, 20), (1588, -65), (1570, -140), (1520, -184), (1450, -198), (1350, -196), (1250, -190), (1130, -185), (1015, -182)] # la voie express contourne la piste
LIAISON = [(1015, -182), (950, -146), (888, -100)]
ACCES = [(896, 544), (892, 500), (890, 455)]
BOUCLE_A = [(890, 455), (820, 455), (740, 453), (684, 440), (660, 411), (684, 382), (740, 369), (805, 367), (870, 367)]; BOUCLE_B = [(890, 455), (960, 455), (1020, 453), (1070, 440), (1094, 411), (1070, 382), (1014, 369), (935, 367), (870, 367)]
SERVICE = [(452, 465), (452, 400), (452, 330), (452, 292)]
CLOTURE = [(58, -44), (1535, -44), (1535, 60), (1500, 190), (1405, 300), (1340, 322), (1110, 322), (1110, 300), (1052, 300), None, (688, 300), (672, 300), (672, 336), (560, 336), (466, 336), None, (438, 336), (330, 336), (300, 300), (300, 88), (150, 70), (58, 60), (58, -44)] # None : passage
ENCEINTE = [(52, -50), (1541, -50), (1541, 62), (1506, 194), (1408, 306), (1342, 330), (1120, 330), (1120, 480), (640, 480), (640, 342), (322, 342), (292, 302), (292, 94), (148, 76), (52, 66)] # rien de la ville ne pousse ici
def dedans(P, x, y): # points dans un polygone
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]): c = (ay > y) != (by > y); r ^= c & (x < (bx - ax) * (y - ay) / ((by - ay) or 1e-9) + ax)
    return r
def goudron(s, w): # distance signée au bord du goudron : piste, raquettes, voies, tarmac
    def rect(s0, s1, w0, w1): a, b = np.maximum(s0 - s, s - s1), np.maximum(w0 - w, w - w1); return np.where((a > 0) & (b > 0), np.hypot(a, b), np.maximum(a, b))
    def barre(a, b, r): d = np.array(b, float) - a; t = np.clip(((s - a[0]) * d[0] + (w - a[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(s - a[0] - t * d[0], w - a[1] - t * d[1]) - r
    D = [rect(PISTE[0], PISTE[1], -34, 34), rect(PISTE[0] - 22, PISTE[1] + 22, -26, 26), barre((PISTE[0] + 42, 14), (PISTE[0] + 42.1, 14), 46), barre((PISTE[1] - 42, 14), (PISTE[1] - 42.1, 14), 46), rect(VOIE[0], VOIE[1], VOIE[2] - VOIE[3], VOIE[2] + VOIE[3]), rect(TARMAC[0], TARMAC[1], 126, TARMAC[3]), rect(660, 1085, 280, 299)]
    D += [rect(b - 13, b + 13, 0, 125) for b in BRETELLES] + [barre((a, 20), (b, 118), 11) for a, b in BIAIS]
    for b in BRETELLES: # virages arrondis
        for sg in (-1, 1):
            for w0, sw_ in ((34, 1), (108, -1)): cx, cy = b + sg * 29, w0 + sw_ * 16; q = (sg * (s - b) > 12) & (sg * (s - b) < 29) & (sw_ * (w - w0) > -1) & (sw_ * (w - w0) < 16); D.append(np.where(q, 16 - np.hypot(s - cx, w - cy), 50.))
    return np.minimum.reduce(D)
def rues(R, T, E, OX, OY, BD, AV, PA, PI): # R : (nom, type, points du plan). Coupe les rues au bord du terrain et ajoute les nouvelles, avec des points communs exacts
    Z = TOUR_Z; plan = lambda q: (round(float(q[0] / E + OX), 2), round(float(q[1] / E + OY), 2)); neuves = [["Voie express de la CEDEAO", BD, [M(*q) for q in ANNEAU]], ["Boulevard de l'Aéroport", AV, [M(*q) for q in LIAISON]], ["Avenue de l'Aérogare", AV, [M(*q) for q in ACCES]], ["Boucle de l'Aérogare", AV, [M(*q) for q in BOUCLE_A]], ["Boucle de l'Aérogare", AV, [M(*q) for q in BOUCLE_B]], ["Rue des Hangars", PA, [M(*q) for q in SERVICE]]]
    fixes = [np.array(T(p)) for _, t, P in R if t != PI for p in P]
    for n_ in neuves: # un point tout près d'un carrefour existant prend sa place exacte
        for i, q in enumerate(n_[2]): d = [np.hypot(*(f - q)) for f in fixes]; j = int(np.argmin(d)); n_[2][i] = fixes[j] if d[j] < 9 and i in (0, len(n_[2]) - 1) else q
    def inserer(ligne, p): # ajoute un point à une ligne, ou renvoie celui qui est tout près
        L = ligne[2]; d = [np.hypot(*(a - p)) for a in L]; j = int(np.argmin(d))
        if d[j] < 12: return L[j]
        best = min(range(len(L) - 1), key=lambda i: np.hypot(*(L[i] + np.clip((p - L[i]) @ (L[i + 1] - L[i]) / ((L[i + 1] - L[i]) @ (L[i + 1] - L[i])), 0, 1) * (L[i + 1] - L[i]) - p))); L.insert(best + 1, p); return p
    bord = [M(*q) for q in Z]; sortie = []; coupes = 0; vieilles = []
    marge = [(s, w) for s, w in Z]
    for n, t, P in R:
        if t == PI: continue
        Q = [np.array(T(p)) for p in P]; A = [sw(q) for q in Q]; ins = [bool(dedans(marge, a, b)) and min(ecart(Z, a, b), 99) > 7 for a, b in A]
        if not any(ins) and not any(traverse(Z, a, b) for a, b in zip(A, A[1:])): vieilles.append([n, t, Q]); continue
        cour = []; coupes += 1
        for i, q in enumerate(Q):
            if i and ins[i] != ins[i - 1]:
                a, b = A[i - 1], A[i]; k = np.linspace(0, 1, 400); d_ = np.array([bool(dedans(Z, a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v)) for v in k]); j = int(np.argmax(d_ != d_[0])) if (d_ != d_[0]).any() else (0 if ins[i] else 399); p = Q[i - 1] + (q - Q[i - 1]) * k[j]
                c = min(neuves[:2], key=lambda l: min(np.hypot(*(x + np.clip((p - x) @ (y - x) / ((y - x) @ (y - x)), 0, 1) * (y - x) - p)) for x, y in zip(l[2], l[2][1:]))); dist = min(np.hypot(*(x + np.clip((p - x) @ (y - x) / ((y - x) @ (y - x)), 0, 1) * (y - x) - p)) for x, y in zip(c[2], c[2][1:]))
                if dist < 32: # le bout de la rue rejoint le nouveau tracé
                    pr = [x + np.clip((p - x) @ (y - x) / ((y - x) @ (y - x)), 0, 1) * (y - x) for x, y in zip(c[2], c[2][1:])]; p = inserer(c, min(pr, key=lambda v: np.hypot(*(v - p))))
                elif min(np.hypot(*(p - v)) for v in (Q[i - 1], q)) < 22: p = Q[i - 1] if ins[i] else q
                if ins[i]: (np.hypot(*(cour[-1] - p)) > 1 if cour else True) and cour.append(p); len(cour) > 1 and vieilles.append([n, t, cour]); cour = []
                else: cour = [p]
            if not ins[i]: (not cour or np.hypot(*(cour[-1] - q)) > 1) and cour.append(q)
        len(cour) > 1 and vieilles.append([n, t, cour])
    h = next(l for l in vieilles if l[0] and any(np.hypot(*(q - M(417, 460))) < 12 for q in l[2]) and any(np.hypot(*(q - M(611, 487))) < 12 for q in l[2])); neuves[5][2][0] = inserer(h, neuves[5][2][0])
    print("aéroport : %d rues coupées ou retirées" % coupes); return [(n, t, [plan(q) for q in P]) for n, t, P in vieilles + neuves]
def ecart(Z, s, w): # distance au bord du polygone
    d = 1e9
    for a, b in zip(Z, Z[1:] + Z[:1]): a, b = np.array(a, float), np.array(b, float); p = np.array([s, w]); k = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d = min(d, float(np.hypot(*(a + k * (b - a) - p))))
    return d
def traverse(Z, a, b): # le segment passe-t-il franchement dedans, entre deux points qui sont au bord ou dehors ?
    return any(dedans(Z, a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k) and ecart(Z, a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k) > 9 for k in (.25, .5, .75))
