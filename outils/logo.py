# Le logo du jeu : le texte LOMÉ DRIVING en lettres 3D biseautées, une seule police, cerné de bleu nuit. On entre dans le jeu par le D.
# Usage : python3 outils/logo.py   -> godot/web/logo.bin (besoin : pip install fonttools shapely mapbox_earcut numpy). Police : Boldonse (licence OFL, outils/polices).
# Fichier : N sommets, N triangles, centre du trou du D, puis x,y,z (int16, /8192), brillance et ordre de la lettre (2 octets), normale (3 octets signés), couleur (3 octets) ; indices uint16.
import os, struct, math, numpy as np, mapbox_earcut as ec
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely.ops import unary_union
from shapely import affinity as af
ICI = os.path.dirname(os.path.abspath(__file__)); F = TTFont(os.path.join(ICI, "polices", "Boldonse-Regular.ttf")); G = F.getGlyphSet(); CM = F.getBestCmap(); PENTE = .13
def glyphe(c):
    p = DecomposingRecordingPen(G); G[CM[ord(c)]].draw(p); R = []; r = []
    for op, a in p.value:
        if op == "moveTo": r = [a[0]]
        elif op == "lineTo": r.append(a[0])
        elif op == "qCurveTo":
            P = list(a); Q = []
            for i in range(len(P) - 1): Q.append((P[i], P[i + 1] if i == len(P) - 2 else ((P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2)))
            for b, e in Q:
                s = r[-1]
                for k in range(1, 7): t = k / 6; r.append(tuple((1 - t) ** 2 * s[i] + 2 * t * (1 - t) * b[i] + t * t * e[i] for i in (0, 1)))
        elif op == "curveTo":
            s = r[-1]; b, d, e = a
            for k in range(1, 10): t = k / 9; r.append(tuple((1 - t) ** 3 * s[i] + 3 * t * (1 - t) ** 2 * b[i] + 3 * t * t * (1 - t) * d[i] + t ** 3 * e[i] for i in (0, 1)))
        elif op in ("closePath", "endPath"): R.append(r)
    aire = lambda r: sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1])) / 2
    R.sort(key=lambda r: -abs(aire(r))); sens = aire(R[0]) > 0; plein = unary_union([Polygon(r).buffer(0) for r in R if (aire(r) > 0) == sens]); vide = [Polygon(r).buffer(0) for r in R if (aire(r) > 0) != sens]
    return plein.difference(unary_union(vide)) if vide else plein
CAP = glyphe("I").bounds[3]; V, T = [], []; cle = {}
def sommet(p, n, c, m, o):
    k = (*(round(x * 8192) for x in p), m, o, *(max(-127, min(127, round(x * 127))) for x in n), *(max(0, min(255, round(x * 255))) for x in c))
    if k not in cle: cle[k] = len(V); V.append(k)
    return cle[k]
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def relief(poly, z0, z1, b, face, flanc, m=0, mf=None, o=0, pas=4, sortie=None, dos=True): # face : couleur ou fonction(x, y)
    sortie = T if sortie is None else sortie; mf = m if mf is None else mf; fc = face if callable(face) else (lambda x, y: face)
    for P in getattr(poly, "geoms", [poly]):
        if P.area < 1e-4: continue
        P = P.simplify(.0012); anneaux = [np.array(P.exterior.coords[:-1])] + [np.array(r.coords[:-1]) for r in P.interiors]; A = []
        for i, r in enumerate(anneaux):
            a = (r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]).sum(); A.append(r[::-1] if (a < 0) == (i == 0) else r)
        fins = []
        for r in A:
            n = len(r); e = np.roll(r, -1, 0) - r; e /= np.linalg.norm(e, axis=1)[:, None]; ne = np.c_[e[:, 1], -e[:, 0]]; av = np.roll(ne, 1, 0); dot = (ne * av).sum(1); mi = ne + av; mi /= np.maximum((mi * ne).sum(1), .35)[:, None]
            lisse = dot > .80; nn = (ne + av) / np.linalg.norm(ne + av, axis=1)[:, None]; prof = [(0, z0, 0.), (0, z1 - b, 0.)] + [(b * (1 - math.cos(k / pas * math.pi / 2)), z1 - b + b * math.sin(k / pas * math.pi / 2), k / pas * math.pi / 2) for k in range(1, pas + 1)]
            for i in range(n):
                j = (i + 1) % n; na = nn[i] if lisse[i] else ne[i]; nb = nn[j] if lisse[j] else ne[i]
                for k, ((d0, h0, a0), (d1, h1, a1)) in enumerate(zip(prof, prof[1:])):
                    q = []
                    for s, nx, d, h, a in ((i, na, d0, h0, a0), (j, nb, d0, h0, a0), (j, nb, d1, h1, a1), (i, na, d1, h1, a1)):
                        x, y = r[s] - mi[s] * d; c = flanc if k == 0 else fc(x, y) * 1.08 if a > .5 else fc(x, y) * .96; q.append(sommet((x, y, h), (nx[0] * math.cos(a), nx[1] * math.cos(a), math.sin(a)), c, m if k == 0 else mf, o))
                    sortie += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            fins.append(r - mi * b)
        for pts, z, s, c_, mm in ((fins, z1, 1, fc, mf),) + (((A, z0, -1, lambda x, y: flanc * .8, m),) if dos else ()):
            X = np.vstack(pts); fin = np.cumsum([len(r) for r in pts]).astype("u4"); I = ec.triangulate_float64(X, fin).reshape(-1, 3); ids = [sommet((x, y, z), (0, 0, s), c_(x, y), mm, o) for x, y in X]
            for t in I:
                a, b_, c = X[t]; k = (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0]); t = t if k * s > 0 else t[::-1]; sortie.append(tuple(ids[i] for i in t))
def penche(p, y0=0): return af.affine_transform(p, [1, PENTE, 0, 1, -PENTE * y0, 0])
def mot(txt, k, x, y, perso={}, serre=.045): # lettres posées une à une, même écart entre elles
    L = []
    for c in txt:
        g = perso.get(c) or af.scale(glyphe(c), 1 / CAP, 1 / CAP, origin=(0, 0)); g = penche(g); g = af.scale(g, k, k, origin=(0, 0)); g = af.translate(g, 0, y)
        if L: # écart réel entre les deux dessins, pas entre leurs boîtes
            d = 0; g = af.translate(g, L[-1].bounds[2] + .5 - g.bounds[0], 0); d = L[-1].distance(g); lo, hi = -1.5 * k, .5
            for _ in range(24): mid = (lo + hi) / 2; h = af.translate(g, mid, 0); lo, hi = (lo, mid) if h.distance(L[-1]) > serre * k and not h.intersects(L[-1]) and h.centroid.x > L[-1].centroid.x else (mid, hi)
            g = af.translate(g, hi, 0)
        else: g = af.translate(g, x - g.bounds[0], 0)
        L.append(g)
    return L
# le D : une grande porte ronde, la caméra y passe
D = unary_union([box(0, 0, .50, 1), Point(.50, .5).buffer(.5, 40)]).buffer(-.05).buffer(.05); TROU = unary_union([box(.25, .2, .50, .8), Point(.50, .5).buffer(.30, 40)]).intersection(box(.25, 0, 1, 1)).buffer(-.05, 24).buffer(.05, 24); D = D.difference(TROU)
bas = mot("DRIVING", 1.18, 0, 0, {"D": D}); l = bas[-1].bounds[2] - bas[0].bounds[0]; haut = mot("LOMÉ", 1, 0, 0); k = (l * .985) / (haut[-1].bounds[2] - haut[0].bounds[0]); haut = mot("LOMÉ", k, 0, 1.18 + .17); haut = [af.translate(g, .22, 0) for g in haut]
cx, cy = (bas[0].bounds[0] + bas[-1].bounds[2]) / 2, 1.42; pose = lambda g: af.translate(g, -cx, -cy); bas = [pose(g) for g in bas]; haut = [pose(g) for g in haut]
h = penche(af.scale(TROU, 1.18, 1.18, origin=(0, 0))); h = pose(h); trou = af.translate(h, bas[0].bounds[0] - min(h.bounds[0], 9) + (penche(af.scale(TROU, 1.18, 1.18, origin=(0, 0))).bounds[0] - penche(af.scale(D, 1.18, 1.18, origin=(0, 0))).bounds[0]), 0)
def contour(g): p = unary_union([Polygon(q.exterior) for q in getattr(g, "geoms", [g])]); return p.difference(trou.buffer(-.03))
fond = contour(unary_union(haut + bas).buffer(.10, 8).buffer(.06).buffer(-.06)); nuit = hexa("#0c2036"); relief(fond, -.24, -.03, .03, nuit, hexa("#1f4f7c"), 0, pas=2)
def degrade(a, b_, y0, y1): a, b_ = hexa(a), hexa(b_); return lambda x, y: a + (b_ - a) * min(1, max(0, (y - y0) / (y1 - y0)))
for L, c, flanc, e, b, o in ((haut, ("#f2571a", "#ffd640"), "#8f2a10", .32, .045, 1), (bas, ("#ffcf9a", "#fffaf0"), "#b8481c", .28, .035, 5)):
    y0, y1 = L[0].bounds[1], L[0].bounds[3]
    for i, g in enumerate(L): relief(g, -.05, e, b, degrade(*c, y0, y1), hexa(flanc), 0, 1, o=i + o, dos=False)
B = np.array([v[:3] for v in V]) / 8192; f = b"".join(struct.pack("<3h2B3b3B", *v) + b"" for v in V); c = trou.centroid
assert len(V) < 65536; open(os.path.join(ICI, "..", "godot", "web", "logo.bin"), "wb").write(struct.pack("<2I2f", len(V), len(T), c.x, c.y) + f + b"\0" * (-len(f) % 4) + np.array(T, "u2").tobytes())
print(len(V), "sommets", len(T), "triangles", B.min(0).round(2), B.max(0).round(2), "trou du D", [round(x, 2) for x in trou.bounds])
