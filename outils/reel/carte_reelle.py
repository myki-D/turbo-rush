# Lomé réelle -> plan du jeu : rues, eau et lieux. Données Overture Maps 2026-12-16 (rues et eau : © contributeurs OpenStreetMap, ODbL).
# Usage : python carte_reelle.py <dossier des .parquet>   (pyarrow, shapely, scipy, scikit-image) ; écrit lome_reel.json et eau.npz à côté, lus par ville_lome.py
import sys, os, json, math, re, collections, numpy as np, pyarrow.parquet as pq, shapely
from shapely.ops import linemerge
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize
from PIL import Image, ImageDraw
B = sys.argv[1]; ICI = os.path.dirname(os.path.abspath(__file__)); K, LO, LA, KY = 6252.336848626471, 1.2091722529292885, 6.194609072886606, 1.0056
def gps(P): # latitude et longitude -> plan du jeu ; la périphérie est resserrée
    P = np.asarray(P, float); x, y = (P[..., 0] - LO) * K + 478, -(P[..., 1] - LA) * K * KY + 414
    return np.stack([np.where(x < 425, 231 + (x - 425) * 1.4, np.where(x <= 927, 597 + 2 * (x - 608), 1235 + (x - 927) * 1.4)), np.where(y < 525, 252 + (y - 525) * 1.4, 582 + 2 * (y - 690))], -1)
X0, Y0, X1, Y1 = -300, -420, 1560, 1075; W, H = X1 - X0, Y1 - Y0; lire = lambda f: pq.read_table(os.path.join(B, f + ".parquet")).to_pylist()
togo = lambda p: (p[..., 0] > 226) | (p[..., 1] < 338 + (p[..., 0] > 100) * 30) # frontière
RANG = dict(trunk=0, primary=0, secondary=1, tertiary=2, unclassified=3, residential=4); ECART = {0: 0, 1: 12, 2: 24, 3: 36, 4: 50}
def dens(P, pas=3.):
    o = [P[0]]
    for a, b in zip(P[:-1], P[1:]): n = max(1, int(np.hypot(*(b - a)) / pas)); o += [a + (b - a) * (t + 1) / n for t in range(n)]
    return np.array(o)
G = collections.defaultdict(list)
for x in lire("routes"):
    if x["class"] in RANG: P = gps(np.array(shapely.from_wkb(x["geometry"]).coords)[:, :2]); G[RANG[x["class"]]].append(((x["names"] or {}).get("primary"), P))
acc, noms = [], [] # rues retenues, de la plus grande à la plus petite
def dedans(P): return togo(P) & (P[:, 0] > X0 + 4) & (P[:, 0] < X1 - 4) & (P[:, 1] > Y0 + 4) & (P[:, 1] < Y1 - 4)
def traits(L): # morceaux mis bout à bout tant que la rue continue tout droit, même à travers un carrefour
    c = collections.defaultdict(list); k = lambda p: (round(p[0], 1), round(p[1], 1)); [(c[k(P[0])].append(i), c[k(P[-1])].append(i)) for i, P in enumerate(L)]; lib, out = set(range(len(L))), []
    for i in sorted(lib, key=lambda i: -len(L[i])):
        if i not in lib: continue
        lib.discard(i); P = L[i]
        for _ in (0, 1):
            while True:
                v = P[-1] - P[-2]; v = v / max(1e-9, np.hypot(*v)); m = (.55, None)
                for j in c[k(P[-1])]:
                    if j in lib:
                        Q = L[j] if k(L[j][0]) == k(P[-1]) else L[j][::-1]; w = Q[1] - Q[0]; q = float(v @ w) / max(1e-9, np.hypot(*w))
                        if q > m[0]: m = (q, j, Q)
                if m[1] is None: break
                lib.discard(m[1]); P = np.vstack([P, m[2][1:]])
            P = P[::-1]
        out.append(P)
    return out
EAU = np.zeros((H, W), bool); _i = Image.new("L", (W, H)); _d = ImageDraw.Draw(_i)
for x in lire("eau"):
    g = shapely.from_wkb(x["geometry"])
    for q in getattr(g, "geoms", [g]):
        if q.geom_type == "Polygon" and 1.2e-6 < q.area < 1: _d.polygon([tuple(p) for p in gps(np.array(q.exterior.coords)[:, :2]) - (X0, Y0)], fill=255)
EAU = np.array(_i) > 0; lac = lambda q: EAU[(q[:, 1] - Y0).astype(int).clip(0, H - 1), (q[:, 0] - X0).astype(int).clip(0, W - 1)].any()
for r in range(5):
    L = [(n, P) for n, P in G[r] if len(P) > 1]
    noms += [(n, dens(P)) for n, P in L if n and r < 4]
    if L: # morceaux recollés ; les petites rues ne servent qu'à remplir les vides
        L = [(None, P) for P in traits([P for _, P in L])]; L = sorted(L, key=lambda q: -shapely.LineString(q[1]).length)
    T = cKDTree(np.concatenate([p for _, p, _ in acc])) if acc else None; neuf = []
    for n, P in L:
        P = dens(P); v = dedans(P); seg = np.split(P, np.where(np.diff(v.astype(int)))[0] + 1); seg = [s for s in seg if len(s) > 1 and dedans(s).all()]
        for s in seg:
            if r >= 1 and ECART[r]:
                d, _ = T.query(s); ok = d > ECART[r]
                if r < 3: # on garde les morceaux éloignés des grandes rues, et leur raccord
                    ok = nd.binary_dilation(ok, iterations=int(ECART[r] / 3) + 2); bl = np.split(np.arange(len(s)), np.where(np.diff(ok.astype(int)))[0] + 1); neuf += [s[b] for b in bl if ok[b[0]] and len(b) > 2]; continue
                for b in np.split(np.arange(len(s)), np.where(np.diff((d > ECART[r]).astype(int)))[0] + 1): # traverse un vide : prolongée jusqu'aux rues voisines
                    if d[b[0]] <= ECART[r] or len(b) * 3 < 34: continue
                    i, j = b[0], b[-1]
                    while i > 0 and d[i] > 3 and b[0] - i < 34: i -= 1
                    while j < len(s) - 1 and d[j] > 3 and j - b[-1] < 34: j += 1
                    q = s[i:j + 1]; k0, k1 = T.query(q[[0, -1]])[1]; bout = [np.hypot(*(T.data[k] - q[z])) for k, z in ((k0, 0), (k1, -1))]
                    if min(bout) > 62 or lac(q): continue
                    if bout[0] < 62: q = np.vstack([T.data[k0], q])
                    if bout[1] < 62: q = np.vstack([q, T.data[k1]])
                    neuf.append(dens(q)); T = cKDTree(np.vstack([T.data, neuf[-1]])); break
                continue
            neuf.append(s)
    acc += [(r, p, None) for p in neuf]; print("rang", r, len(neuf), round(sum(len(p) for p in neuf) * 3 * 1.9 / 1000, 1), "km", flush=True)
# dessin épais puis squelette : les doubles chaussées et les ronds-points se fondent en une seule ligne
Z = 2; im = Image.new("L", (W * Z, H * Z)); d = ImageDraw.Draw(im); cl = np.full((H * Z, W * Z), 9, "u1")
for r, p, _ in sorted(acc, key=lambda q: -q[0]):
    q = [((x - X0) * Z, (y - Y0) * Z) for x, y in p]; e = 11 if r < 2 else 7; d.line(q, fill=255, width=e, joint="curve"); [d.ellipse((x - e / 2, y - e / 2, x + e / 2, y + e / 2), fill=255) for x, y in (q[0], q[-1])]
m = nd.binary_fill_holes(np.array(im) > 0) & ~nd.binary_opening(nd.binary_fill_holes(np.array(im) > 0) & ~(np.array(im) > 0), iterations=9); sk = skeletonize(m)
vois = nd.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") - 1; pt = sk & (vois != 2); lab, nn = nd.label(pt, np.ones((3, 3))); cen = np.array(nd.center_of_mass(pt, lab, range(1, nn + 1)))
seg = sk & ~pt; ls, ns = nd.label(seg, np.ones((3, 3))); arêtes = []; ij = np.argwhere(seg); par = collections.defaultdict(list); [par[ls[i, j]].append((i, j)) for i, j in ij]
for k, L in par.items():
    S = set(L); deb = next((p for p in L if sum((p[0] + a, p[1] + b) in S for a in (-1, 0, 1) for b in (-1, 0, 1)) <= 2), L[0]); ch = [deb]; S.discard(deb)
    while True:
        p = ch[-1]; n = next(((p[0] + a, p[1] + b) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)) if (p[0] + a, p[1] + b) in S), None)
        if n is None: break
        ch.append(n); S.discard(n)
    def nd_(p): z = lab[max(0, p[0] - 1):p[0] + 2, max(0, p[1] - 1):p[1] + 2]; z = z[z > 0]; return int(z[0]) - 1 if len(z) else None
    a, b = nd_(ch[0]), nd_(ch[-1]); 
    if a is None or b is None: continue
    arêtes.append([a, b, np.array([cen[a]] + ch + [cen[b]], float)[:, ::-1] / Z + (X0, Y0)])
lon = lambda P: float(np.hypot(*np.diff(P, axis=0).T).sum())
pos = cen[:, ::-1] / Z + (X0, Y0); par_ = list(range(len(pos)))
def rac(i):
    while par_[i] != i: i = par_[i]
    return i
for a, b, P in sorted(arêtes, key=lambda q: lon(q[2])): # carrefours trop proches : fondus
    if rac(a) != rac(b) and lon(P) < 13: par_[rac(a)] = rac(b)
gr = collections.defaultdict(list); [gr[rac(i)].append(i) for i in range(len(pos))]; ctr = {k: pos[v].mean(0) for k, v in gr.items()}
E = [[rac(a), rac(b), P] for a, b, P in arêtes if not (rac(a) == rac(b) and lon(P) < 60)]
while True: # petites impasses
    dg = collections.Counter(); [dg.update((a, b)) for a, b, _ in E]; n = len(E); E = [e for e in E if not (min(dg[e[0]], dg[e[1]]) == 1 and lon(e[2]) < 32)]
    if len(E) == n: break
vu, E2 = set(), []
for a, b, P in sorted(E, key=lambda q: lon(q[2])): # doublons entre les deux mêmes carrefours
    if (min(a, b), max(a, b)) in vu and lon(P) < 120: continue
    vu.add((min(a, b), max(a, b))); E2.append((a, b, P))
E = E2; adj = collections.defaultdict(list); [(adj[a].append(b), adj[b].append(a)) for a, b, _ in E]; comp = {}
for s in adj:
    if s in comp: continue
    pile = [s]; comp[s] = s
    while pile:
        for v in adj[pile.pop()]:
            if v not in comp: comp[v] = s; pile.append(v)
gros = collections.Counter(comp.values()).most_common(1)[0][0]; E = [e for e in E if comp[e[0]] == gros]
Tr = {r: cKDTree(np.concatenate([p for q, p, _ in acc if q == r])) for r in range(5)}; Tn = cKDTree(np.concatenate([p for n, p in noms if n])); Nn = [n for n, p in noms if n for _ in p]
def lisse(P, a, b):
    P = P.copy(); P[0], P[-1] = ctr[a], ctr[b]; Q = nd.gaussian_filter1d(P, 9, axis=0, mode="nearest"); u = np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 24.; u = np.clip(u, 0, 1)[:, None]; dr = np.linspace(P[0], P[-1], len(P)) if len(P) < 30 else P; Q = Q * u + dr * (1 - u)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); n = max(2, int(s[-1] / 20) + 1); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, Q[:, 0]), np.interp(t, s, Q[:, 1])], 1)
AR = []
for a, b, P in E:
    Q = lisse(P, a, b); mi = dens(Q)[1:-1] if len(Q) > 2 else Q.mean(0)[None]; r = next((r for r in range(5) if np.mean(Tr[r].query(mi)[0] < 6.5) > .55), 3); dn, i = Tn.query(mi); ok = [Nn[j] for q, j in zip(dn, i) if q < 6]; nom = collections.Counter(ok).most_common(1); nom = nom[0][0] if nom and nom[0][1] > len(mi) * .4 else None; AR.append(dict(a=a, b=b, r=r, n=nom, p=Q))
# rues : arêtes mises bout à bout quand elles continuent tout droit
lib = set(range(len(AR))); inc = collections.defaultdict(list); [(inc[e["a"]].append(i), inc[e["b"]].append(i)) for i, e in enumerate(AR)]; RU = []
def suite(n, d, r, nom):
    c = []
    for j in inc[n]:
        if j not in lib or AR[j]["r"] != r or (nom and AR[j]["n"] and AR[j]["n"] != nom): continue
        P = AR[j]["p"] if AR[j]["a"] == n else AR[j]["p"][::-1]; v = P[1] - P[0]; k = float(v @ d / np.hypot(*v)); c.append((k, j, P, AR[j]["b"] if AR[j]["a"] == n else AR[j]["a"]))
    return max(c, key=lambda q: q[0]) if c and max(q[0] for q in c) > .6 else None
for i in sorted(lib, key=lambda i: (AR[i]["r"], -lon(AR[i]["p"]))):
    if i not in lib: continue
    lib.discard(i); e = AR[i]; P = e["p"]; nm = collections.Counter({e["n"]: lon(P)}) if e["n"] else collections.Counter(); deb, fin = e["a"], e["b"]
    for sens in (1, -1):
        n = fin if sens > 0 else deb
        while True:
            d_ = P[-1] - P[-2] if sens > 0 else P[0] - P[1]; s = suite(n, d_ / np.hypot(*d_), e["r"], e["n"])
            if not s: break
            _, j, Q, n = s; lib.discard(j); P = np.vstack([P, Q[1:]]) if sens > 0 else np.vstack([Q[::-1][:-1], P]); AR[j]["n"] and nm.update({AR[j]["n"]: lon(Q)})
    RU.append([nm.most_common(1)[0][0] if nm else None, e["r"], [[round(float(x), 1), round(float(y), 1)] for x, y in P]])
deg = collections.Counter(); [deg.update((e["a"], e["b"])) for e in AR]; print("réseau", len(deg), "carrefours", len(AR), "tronçons", len(RU), "rues", round(sum(lon(np.array(q[2])) for q in RU) * 1.9 / 1000, 1), "km ; impasses", sum(v == 1 for v in deg.values()))
# ------------------------------------------------------------------ eau : distance signée en unités du plan
im = Image.new("L", (W * Z, H * Z)); d = ImageDraw.Draw(im); mer = Image.new("L", (W * Z, H * Z)); dm = ImageDraw.Draw(mer); xy = lambda P: [tuple(p) for p in (gps(np.array(P)[:, :2]) - (X0, Y0)) * Z]
for x in lire("eau"):
    g = shapely.from_wkb(x["geometry"])
    for q in getattr(g, "geoms", [g]):
        if q.geom_type == "Polygon":
            oc = x["class"] in ("ocean", "sea") or x["subtype"] == "ocean"
            if q.area < 1.2e-6 and not oc: continue
            t = dm if oc else d; c = shapely.box(1.0, 6.0, 1.5, 6.4).intersection(q)
            for u in getattr(c, "geoms", [c]):
                if u.geom_type == "Polygon": t.polygon(xy(u.exterior.coords), fill=255); [t.polygon(xy(h.coords), fill=0) for h in u.interiors]
        elif x["class"] in ("canal",) and q.geom_type == "LineString" and 1.19 < q.centroid.x < 1.24 and 6.13 < q.centroid.y < 6.17: d.line(xy(q.coords), fill=255, width=int(7 * Z))
sg = lambda a: (nd.distance_transform_edt(~a) - nd.distance_transform_edt(a)) / Z
np.savez_compressed(os.path.join(ICI, "eau.npz"), lac=sg(np.array(im) > 0)[::3, ::3].astype("f2"), mer=sg(np.array(mer) > 0)[::3, ::3].astype("f2"))
LX = []
for x in lire("lieux"):
    g = shapely.from_wkb(x["geometry"]); p = gps((g.x, g.y)); n = (x["names"] or {}).get("primary")
    if n and X0 < p[0] < X1 and Y0 < p[1] < Y1 and togo(p): LX.append([n, x["basic_category"], round(x["confidence"] or 0, 2), round(float(p[0]), 1), round(float(p[1]), 1)])
for x in lire("usage") + lire("infra"):
    n = (x["names"] or {}).get("primary"); g = shapely.from_wkb(x["geometry"]).centroid; p = gps((g.x, g.y))
    if n and X0 < p[0] < X1 and Y0 < p[1] < Y1 and togo(p): LX.append([n, "@" + x["class"], 1, round(float(p[0]), 1), round(float(p[1]), 1)])
json.dump(dict(rues=RU, cadre=[X0, Y0, X1, Y1]), open(os.path.join(ICI, "lome_reel.json"), "w"), ensure_ascii=False, separators=(",", ":")); json.dump(LX, open(os.path.join(B, "lieux_plan.json"), "w"), ensure_ascii=False, indent=0); print(len(LX), "lieux")
if len(sys.argv) > 2:
    v = Image.new("RGB", (W, H), "white"); dv = ImageDraw.Draw(v); a = np.array(im.resize((W, H))) > 0; b = np.array(mer.resize((W, H))) > 0; u = np.array(v); u[a] = (120, 190, 240); u[b] = (150, 210, 250); v = Image.fromarray(u); dv = ImageDraw.Draw(v)
    for n, r, P in sorted(RU, key=lambda q: -q[1]): dv.line([(x - X0, y - Y0) for x, y in P], fill=["#d00000", "#e09000", "#208040", "#4060c0", "#b0a080"][r], width=[7, 5, 4, 3, 2][r])
    for k, p in ctr.items():
        if deg[k] > 2: dv.ellipse((p[0] - X0 - 3, p[1] - Y0 - 3, p[0] - X0 + 3, p[1] - Y0 + 3), fill="black")
    v.save(sys.argv[2])
