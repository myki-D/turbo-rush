# Passants réalistes : vrais corps humains (base et morphologies MakeHuman, CC0), habillés par code, simplifiés, avec poses calculées.
# Usage : python outils/gens.py <dossier makehuman/data>   (Blender en module bpy pour la simplification)
# Écrit godot/donnees/gens.bin : en-tête JSON, puis pour chaque modèle les sommets de deux niveaux de détail et ses poses.
import sys, os, json, math, struct
import numpy as np, bpy
D = sys.argv[-1]; SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "donnees", "gens.bin")
lin = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
V0, G, g = [], {}, None
for l in open(D + "/3dobjs/base.obj"):
    if l[:2] == "v ": V0.append([float(x) for x in l.split()[1:4]])
    elif l[:2] == "g ": g = l[2:].strip()
    elif l[:2] == "f ": G.setdefault(g, []).append([int(x.split("/")[0]) - 1 for x in l.split()[1:]])
V0 = np.array(V0); N = len(V0)
def cible(n):
    d = np.zeros((N, 3))
    for l in open(f"{D}/targets/macrodetails/{n}.target"):
        if l[0] != "#" and l.strip(): a = l.split(); d[int(a[0])] = [float(x) for x in a[1:4]]
    return d
SK = json.load(open(D + "/rigs/default.mhskel")); WB = json.load(open(D + "/rigs/default_weights.mhw"))["weights"]
OS = ["bassin", "ventre", "torse", "tete", "brasG", "brasD", "avantG", "avantD", "mainG", "mainD", "cuisseG", "cuisseD", "jambeG", "jambeD", "piedG", "piedD"]; PARENT = [-1, 0, 1, 2, 2, 2, 4, 5, 6, 7, 0, 0, 10, 11, 12, 13]
def vers(b):
    c = 0 if b.endswith(".L") else 1; p = b.split(".")[0]
    if p in ("root", "pelvis", "spine05"): return 0
    if p in ("spine04", "spine03"): return 1
    if p in ("spine02", "spine01", "breast", "clavicle", "shoulder01"): return 2
    for k, i in (("upperarm", 4), ("lowerarm", 6), ("wrist", 8), ("metacarpal", 8), ("finger", 8), ("upperleg", 10), ("lowerleg", 12), ("foot", 14), ("toe", 14)):
        if p.startswith(k): return i + c
    return 3
P = np.zeros((N, 16))
for b, v in WB.items():
    v = np.array(v); P[v[:, 0].astype(int), vers(b)] += v[:, 1]
LEVRE = np.zeros(N)
for b, v in WB.items():
    if b.startswith("oris"): v = np.array(v); LEVRE[v[:, 0].astype(int)] += v[:, 1]
P /= np.maximum(P.sum(1, keepdims=True), 1e-9)
TETES = {0: "spine05", 1: "spine04", 2: "spine02", 3: "neck01", 4: "upperarm01.L", 5: "upperarm01.R", 6: "lowerarm01.L", 7: "lowerarm01.R", 8: "wrist.L", 9: "wrist.R", 10: "upperleg01.L", 11: "upperleg01.R", 12: "lowerleg01.L", 13: "lowerleg01.R", 14: "foot.L", 15: "foot.R"}
CORPS = np.array(G["body"]); COLL = np.array(G["helper-tights"]); JUPE = np.array(G["helper-skirt"]); YEUX = np.array(G["helper-l-eye"] + G["helper-r-eye"])
def normales(V, F):
    n = np.zeros_like(V); T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for i in range(3): np.add.at(n, T[:, i], c)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def lisser(V, F, k):
    E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); V = V.copy()
    for _ in range(k):
        s = np.zeros_like(V); c = np.zeros(len(V)); np.add.at(s, E[:, 0], V[E[:, 1]]); np.add.at(s, E[:, 1], V[E[:, 0]]); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1); m = c > 0; V[m] = V[m] * .4 + .6 * s[m] / c[m, None]
    return V
def simplifier(V, F, C, W, tris): # Blender : garde couleurs et poids
    u, inv = np.unique(F, return_inverse=True); f = inv.reshape(F.shape); me = bpy.data.meshes.new("m"); me.from_pydata(V[u].tolist(), [], f.tolist()); o = bpy.data.objects.new("m", me); bpy.context.collection.objects.link(o)
    at = me.color_attributes.new("c", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", C[u].astype("f4").ravel())
    for b in range(16):
        g = o.vertex_groups.new(name=str(b)); w = W[u, b]
        for i in np.nonzero(w > .004)[0]: g.add([int(i)], float(w[i]), "REPLACE")
    n = sum(len(q) - 2 for q in f)
    if tris < n: m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / n; m.use_collapse_triangulate = True
    m = o.modifiers.new("t", "TRIANGULATE"); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); k = len(q.vertices); v = np.zeros(k * 3, "f4"); q.vertices.foreach_get("co", v); t = np.zeros(len(q.polygons) * 3, "i4"); q.polygons.foreach_get("vertices", t); c = np.zeros(k * 4, "f4"); q.color_attributes["c"].data.foreach_get("color", c); w = np.zeros((k, 16))
    for i, x in enumerate(q.vertices):
        for y in x.groups: w[i, y.group] = y.weight
    e.to_mesh_clear(); bpy.data.objects.remove(o); return v.reshape(-1, 3).astype(float), t.reshape(-1, 3), c.reshape(-1, 4).astype(float), w
# ------------------------------------------------------------------ poses : angles en degrés, avant = +z du corps d'origine
def rot(ax, a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
def courbe(t, K): x, y = zip(*K); return float(np.interp(t % 1, x, y))
def pose(hG=0, hD=0, gG=0, gD=0, cG=0, cD=0, bG=0, bD=0, eG=12, eD=12, oG=0, oD=0, tronc=0, tourne=0, tete=0, racine=0, haut=None, aG=0, aD=0, mG=0, mD=0, roule=0): return dict(roule=roule, hG=hG, hD=hD, gG=gG, gD=gD, cG=cG, cD=cD, bG=bG, bD=bD, eG=eG, eD=eD, oG=oG, oD=oD, tronc=tronc, tourne=tourne, tete=tete, racine=racine, haut=haut, aG=aG, aD=aD)
def mele(a, b, t): return {k: (a[k] if a[k] is None or b[k] is None else a[k] * (1 - t) + b[k] * t) for k in a}
GENOU = [(0, 4), (.12, 17), (.3, 5), (.45, 10), (.6, 38), (.73, 62), (.9, 14), (1, 4)]; CHEV = [(0, 0), (.08, -8), (.45, 11), (.62, -20), (.8, 3), (1, 0)]
A = []
for i in range(20): t = i / 20; s = math.cos(2 * math.pi * t); A.append(pose(hG=6 + 24 * s, hD=6 - 24 * s, gG=courbe(t, GENOU), gD=courbe(t + .5, GENOU), cG=courbe(t, CHEV), cD=courbe(t + .5, CHEV), bG=-3 - 23 * s, bD=-3 + 23 * s, eG=22 - 13 * s, eD=22 + 13 * s, oG=3, oD=3, tronc=4 + 1.2 * math.cos(4 * math.pi * t), tourne=-8 * s, roule=3.2 * math.sin(2 * math.pi * t + .5), tete=1.5 * math.cos(4 * math.pi * t + .8)))
for i in range(16): t = i / 16; s = math.cos(2 * math.pi * t); A.append(pose(hG=20 + 40 * s, hD=20 - 40 * s, gG=22 + 62 * max(0, math.sin(2 * math.pi * (t - .42))), gD=22 + 62 * max(0, math.sin(2 * math.pi * (t + .08))), cG=-6, cD=-6, bG=-42 * s, bD=42 * s, eG=85, eD=85, tronc=12, tourne=-8 * s))
for i in range(8): s = math.sin(2 * math.pi * i / 8); A.append(pose(hG=1, hD=-2, gG=2, gD=5, bG=2 + s, bD=3 - s, eG=14, eD=20, tronc=1 + .8 * s, tourne=2 * s, tete=2 * s))
for i in range(16): t = 2 * math.pi * i / 16; A.append(pose(hG=35 + 30 * math.sin(t), hD=20 + 35 * math.sin(t + 2), gG=45 + 25 * math.sin(t + 1), gD=50 + 30 * math.sin(t + 3), bG=60 + 50 * math.sin(t + .6), bD=70 + 50 * math.sin(t + 2.5), eG=35, eD=45, oG=55, oD=60, tronc=14 + 10 * math.sin(t), tete=10 * math.sin(t + 1), haut=0))
DOS = pose(hG=8, hD=22, gG=10, gD=38, bG=-6, bD=-10, eG=28, eD=40, oG=38, oD=46, tete=-4, racine=-90, haut=.11); ASSIS = pose(hG=80, hD=88, gG=60, gD=75, bG=-30, bD=-34, eG=8, eD=8, oG=16, oD=16, tronc=14, tete=12, racine=-8, haut=.12); ACC = pose(hG=112, hD=70, gG=122, gD=112, cG=16, cD=-24, bG=48, bD=22, eG=30, eD=40, tronc=34, tete=-18, racine=12); DEBOUT = pose(gG=3, gD=3, eG=14, eD=16, tronc=2)
CLES = [(0, DOS), (.38, ASSIS), (.70, ACC), (1, DEBOUT)]
for i in range(24):
    t = i / 23; k = next(j for j in range(3) if t <= CLES[j + 1][0] + 1e-9); u = (t - CLES[k][0]) / (CLES[k + 1][0] - CLES[k][0]); u = u * u * (3 - 2 * u); a, b = dict(CLES[k][1]), dict(CLES[k + 1][1]); A.append((a, b, u))
for i in range(12): s = math.sin(2 * math.pi * i / 12); A.append(pose(hG=4, hD=-6, gG=4, gD=6, bG=22, bD=118 + 14 * s, eG=70, eD=62 + 26 * s, oG=12, oD=22, tronc=7 + 2 * s, tete=-4, tourne=9))
# --- à pied et bagarre : garde, coup de poing, coup de pied, coup reçu, esquive, porte secouée, insulte à deux bras
GARDE = dict(hG=16, hD=-12, gG=16, gD=20, cG=0, cD=-6, bG=52, bD=40, eG=108, eD=118, oG=10, oD=12, tronc=7, tourne=16, tete=-2)
def cle(n, *K): # images clés adoucies : (instant, écarts à la garde)
    for i in range(n):
        t = i / (n - 1); k = next(j for j in range(len(K) - 1) if t <= K[j + 1][0] + 1e-9); u = (t - K[k][0]) / (K[k + 1][0] - K[k][0]); u = u * u * (3 - 2 * u); A.append(mele(pose(**{**GARDE, **K[k][1]}), pose(**{**GARDE, **K[k + 1][1]}), u))
for i in range(8): s = math.sin(2 * math.pi * i / 8); A.append(pose(**{**GARDE, "gG": 17 + 4 * s, "gD": 21 + 4 * s, "bG": 52 + 3 * s, "bD": 40 - 3 * s, "tronc": 7 + 1.5 * s}))
DROIT = dict(bD=92, eD=4, oD=6, tourne=-34, tronc=13, hG=26, gG=30, hD=-22, gD=10, bG=44, eG=120); cle(14, (0, {}), (.18, dict(bD=22, eD=128, tourne=30)), (.42, DROIT), (.56, DROIT), (1, {}))
GAUCHE = dict(bG=94, eG=4, oG=5, tourne=38, tronc=12, hG=24, gG=26, hD=-18, bD=42, eD=122); cle(12, (0, {}), (.40, GAUCHE), (.55, GAUCHE), (1, {}))
PIED = dict(hD=92, gD=12, cD=10, hG=-4, gG=12, tronc=-14, bG=30, bD=-16, eD=60, oG=30, oD=34, tourne=-14); cle(16, (0, {}), (.25, dict(hD=70, gD=105, tronc=-4)), (.45, PIED), (.58, PIED), (1, {}))
cle(12, (0, {}), (.25, dict(tronc=-16, tete=-20, tourne=-20, bG=24, bD=16, eG=60, eD=66, oG=30, oD=34, hG=-6, gG=24)), (1, {}))
cle(12, (0, {}), (.35, dict(tronc=34, tete=-18, tourne=-24, hG=44, hD=20, gG=66, gD=58, roule=16)), (.6, dict(tronc=30, tete=-14, tourne=20, hG=40, hD=22, gG=60, gD=58, roule=-14)), (1, {}))
for i in range(12): s = math.sin(2 * math.pi * i / 12); A.append(pose(hG=18, hD=-10, gG=16 - 5 * s, gD=10 + 6 * s, bG=36 + 8 * s, bD=42 + 9 * s, eG=62 - 26 * s, eD=58 - 28 * s, oG=8, oD=8, tronc=8 - 13 * s, tete=-4 + 3 * s))
for i in range(16): t = 2 * math.pi * i / 16; s, c = math.sin(t), math.sin(2 * t); A.append(pose(hG=6, hD=-5, gG=5, gD=6, bG=54 + 20 * s, bD=60 - 20 * s, eG=58 + 22 * c, eD=56 - 22 * c, oG=26 + 10 * s, oD=28 - 10 * s, tronc=9 + 4 * c, tete=-5 + 5 * s, tourne=7 * s))
ANIM = {"marche": [0, 20], "course": [20, 16], "repos": [36, 8], "vol": [44, 16], "leve": [60, 24], "fache": [84, 12], "garde": [96, 8], "droit": [104, 14], "gauche": [118, 12], "pied": [130, 16], "touche": [146, 12], "esquive": [158, 12], "porte": [170, 12], "insulte": [182, 16]}
def matrices(p, J, bas): # une matrice 3x4 par os
    R = [np.eye(3)] * 16; x = lambda a: rot("x", a)
    R[0] = x(p["racine"]) @ rot("y", p["tourne"] * -.9) @ rot("z", p["roule"]); R[1] = x(p["tronc"] * .5) @ rot("z", -p["roule"] * 1.1) @ rot("y", p["tourne"] * .7); R[2] = x(p["tronc"] * .5) @ rot("y", p["tourne"]); R[3] = x(p["tete"] - p["tronc"] * .5) @ rot("y", -p["tourne"] * .5)
    for c, k in ((0, "G"), (1, "D")):
        s = 1 if c == 0 else -1; d = J[6 + c] - J[4 + c]; a0 = math.degrees(math.atan2(abs(d[0]), -d[1])) - 5; av = lambda q: math.degrees(math.atan2(q[2], math.hypot(q[0], q[1]))); u0, f0 = av(d), av(J[8 + c] - J[6 + c]); R[4 + c] = rot("z", s * p["o" + k]) @ x(-p["b" + k] + u0) @ rot("z", -s * a0); d2 = rot("z", -s * a0) @ (J[8 + c] - J[6 + c]); lat = np.array([1, 0, 0]) @ rot("z", s * a0).T; an = -p["e" + k] + f0 - u0; an = math.radians(an); K = np.array([[0, -lat[2], lat[1]], [lat[2], 0, -lat[0]], [-lat[1], lat[0], 0]]); R[6 + c] = np.eye(3) + math.sin(an) * K + (1 - math.cos(an)) * K @ K
        dj = J[14 + c] - J[10 + c]; R[10 + c] = x(-p["h" + k]) @ rot("z", -s * (math.degrees(math.atan2(abs(dj[0]), -dj[1])) - 1.5)); R[12 + c] = x(p["g" + k]); R[14 + c] = x(-p["c" + k])
    M = []
    for i in range(16):
        L = np.eye(4); L[:3, :3] = R[i]; L[:3, 3] = J[i] - R[i] @ J[i]; M.append(L if PARENT[i] < 0 else M[PARENT[i]] @ L)
    return M
def poses(J, V, W):
    out = []
    for q in A:
        def un(p):
            M = matrices(p, J, None); X = np.einsum("nb,bij,nj->ni", W, np.array(M), np.c_[V, np.ones(len(V))])[:, :3]
            dy = -X[:, 1].min() if p["haut"] is None else (p["haut"] - (M[0] @ np.append(J[0], 1))[1] if p["haut"] > 0 else 0); return dy
        if isinstance(q, tuple): a, b, u = q; dy = un(a) * (1 - u) + un(b) * u; a, b = dict(a), dict(b); p = mele(a, b, u); M = matrices(p, J, None); X = np.einsum("nb,bij,nj->ni", W, np.array(M), np.c_[V, np.ones(len(V))])[:, :3]; dy = max(dy, -X[:, 1].min())
        else: dy = un(q); M = matrices(q, J, None)
        T = np.eye(4); T[1, 3] = dy; S = np.diag([-1., 1, -1, 1]); out.append([(S @ T @ m @ S)[:3] for m in M]) # demi-tour : l'avant du jeu est -z
    return np.array(out) # poses, os, 3, 4
# ------------------------------------------------------------------ habillage
PEAU, HAUT, WAX, PANT, CHEV_, CHAUS, FOUL, FIXE, OEIL = range(9)
def fabrique(genre, age="young", manche=.55, jambe=.93, haut=HAUT, bas=PANT, jupe=None, boubou=False, foulard=False, sac=False, bassine=False, chaussure="#2a221c", gros="averageweight", chignon=False, muscle="averagemuscle"):
    V = V0 + cible(f"african-{genre}-{age}") + cible(f"universal-{genre}-{age}-{muscle}-{gros}"); V = V * .1; J = np.array([V[SK["joints"][SK["bones"][TETES[i]]["head"]]].mean(0) for i in range(16)]); V[:, 1] -= V[CORPS].reshape(-1, 3)[:, 1].min(); J = np.array([V[SK["joints"][SK["bones"][TETES[i]]["head"]]].mean(0) for i in range(16)])
    BOUT = {4: J[6], 5: J[7], 6: J[8], 7: J[9], 10: J[12], 11: J[13], 12: J[14], 13: J[15]}; dom = P.argmax(1)
    def lelong(F): # os dominant et position le long du membre, au centre des faces
        c = V[F].mean(1); b = P[F].sum(1).argmax(1); t = np.zeros(len(F))
        for k, e in BOUT.items(): m = b == k; d = e - J[k]; t[m] = ((c[m] - J[k]) @ d) / (d @ d)
        return c, b, t
    y0 = J[10][1]; pieces = []; couleur = lambda c, k: np.tile(np.append(c, k / 8), (N, 1)).astype(float); blanc = np.ones(3)
    # corps visible
    c, b, t = lelong(CORPS); bras = np.isin(b, [4, 5]); av = np.isin(b, [6, 7]); mb = t * .5 + np.where(av, .5, 0); jb = np.where(np.isin(b, [12, 13]), .5 + t * .5, t * .5)
    vis_bras = (np.isin(b, [8, 9])) | ((bras | av) & (mb > manche - .06)); vis_jambe = np.isin(b, [10, 11, 12, 13]) & (jb > jambe - .05); tete = (b == 3); pied = np.isin(b, [14, 15])
    n = normales(V, CORPS); cp = couleur(lin("#8f6248"), PEAU); vb = V.copy(); oeil = V[YEUX].reshape(-1, 3); oy = oeil[:, 1].mean(); oz = oeil[:, 2].max(); crane = V[CORPS[tete]].reshape(-1, 3); ht = crane[:, 1].max(); arr = crane[:, 2].min()
    # cheveux : tout ce qui est au-dessus d'une ligne qui descend vers la nuque
    lig = oy + .062 - .115 * np.clip((oz - .03 - V[:, 2]) / (oz - arr), 0, 1) ** 1.0; ch = (dom == 3) & (V[:, 1] > lig); cote = np.abs(V[:, 0]) > .058; ch &= ~(cote & (V[:, 1] < oy + .028) & (V[:, 2] > oz - .10)); bord = np.clip((V[:, 1] - lig) / .02, 0, 1)[:, None]; vb[ch] += (n * bord)[ch] * (.024 if foulard else .013)
    lv = V[(LEVRE > .55) & (V[:, 2] > oz - .05)]; ex = np.abs(oeil[:, 0]).mean(); nez = crane[(crane[:, 1] > oy - .06) & (crane[:, 1] < oy - .01)]; nz_ = nez[nez[:, 2].argmax()]
    TRAITS = [ex, oy, oz, arr, lv[:, 1].mean(), np.abs(lv[:, 0]).max(), (lv[:, 1].max() - lv[:, 1].min()) / 2, nz_[1], J[3][1] + .02, 1. if foulard else 0., ht] # les traits du visage sont peints par la matière, au pixel près
    pm = P[:, [8, 9]].sum(1) > .5; paume = pm & (n[:, 1] < -.25); cp[paume, :3] = lin("#c08d70")
    pp = np.isin(dom, [14, 15]); cp[pp] = np.append(lin(chaussure), CHAUS / 8); lf = lisser(V, CORPS, 9); bas_ = V[pp][:, 1].min(); vb[pp] = lf[pp] + normales(lf, CORPS)[pp] * .011; vb[pp, 1] = np.maximum(vb[pp, 1], bas_)
    pieces += [(vb, CORPS[tete], cp, 2300, 360), (vb, CORPS[vis_bras], cp, 520, 60), (vb, CORPS[vis_jambe | pied], cp, 420, 70)]
    # yeux : blanc, iris sombre
    ce = couleur(lin("#f3eee6"), OEIL)
    for s in (1, -1): q = YEUX[np.sign(V[YEUX[:, 0], 0]) == s]; w = V[q].reshape(-1, 3); o = (w.min(0) + w.max(0)) / 2; r = (w.max(0) - w.min(0))[1] / 2; d = np.hypot(V[:, 0] - o[0], V[:, 1] - o[1]); ii = np.unique(q); ii = ii[(d[ii] < r * .46) & (V[ii, 2] > o[2])]; ce[ii, :3] = lin("#1a0f0a")
    pieces.append((V, YEUX, ce, 260, 0))
    # vêtements : la forme « collant » lissée puis écartée du corps
    L = lisser(V, COLL, 5); c, b, t = lelong(COLL); bras = np.isin(b, [4, 5]); av = np.isin(b, [6, 7]); mb = t * .5 + np.where(av, .5, 0); jb = np.where(np.isin(b, [12, 13]), .5 + t * .5, t * .5); nt = normales(L, COLL); cu = np.isin(b, [10, 11, 12, 13])
    f_haut = ((np.isin(b, [1, 2]) & ((jupe is not None) | (c[:, 1] > y0 + .055))) | ((b == 0) & (c[:, 1] > y0 - .03) & ((jupe is not None) | (c[:, 1] > y0 + .055))) | ((b == 3) & (c[:, 1] < J[3][1] + .018)) | ((bras | av) & (mb < manche))); hh = L + nt * (.017 + (.012 * np.clip((J[2][1] - L[:, 1]) / .3, 0, 1))[:, None])
    bm = P[:, [4, 5, 6, 7]].sum(1); hh += nt * (.004 * bm)[:, None]; bh = np.clip((y0 + .16 - L[:, 1]) / .06, 0, 1) * (jupe is None); hh -= nt * (.017 * bh)[:, None]
    if boubou: hh = L + nt * (.03 + .03 * bm + .05 * np.clip((J[3][1] - .25 - L[:, 1]) / .8, 0, 1))[:, None]; f_haut |= (b == 0)
    ck = couleur(blanc, haut)
    pieces.append((hh, COLL[f_haut], ck, 760, 210))
    if jupe is None: f_bas = ((b == 0) | (cu & (jb < jambe))); f_bas |= (b == 1) & (c[:, 1] < y0 + .13); ll = L + nt * (.016 + .010 * np.clip(P[:, [12, 13]].sum(1), 0, 1) + .008 * (L[:, 1] > y0 + .05))[:, None]; pieces.append((ll, COLL[f_bas], couleur(blanc if bas != FIXE else lin("#6d5a3a"), bas), 560, 170))
    else:
        Jp = lisser(V, JUPE, 3); q = Jp[JUPE].mean(1); nj = normales(Jp, JUPE); bas_y = J[14][1] * .4 + .03 if jupe == "longue" else J[12][1] - .06; k = q[:, 1] > bas_y - .02; pieces.append((Jp + nj * (.05 if boubou else .012), JUPE[k], couleur(blanc, WAX if not boubou else haut), 420, 110))
    objs = []
    def boule(o, r, c, k, n=10, w=3, coupe=None): # petites formes rigides attachées à un os
        S_, F_ = [], []
        for j in range(n // 2 + 1):
            for i in range(n): a, e = 2 * math.pi * i / n, math.pi * j / (n // 2); S_.append([o[0] + r[0] * math.sin(e) * math.cos(a), o[1] + r[1] * math.cos(e), o[2] + r[2] * math.sin(e) * math.sin(a)])
        for j in range(n // 2):
            for i in range(n): F_.append([j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i])
        W = np.zeros((len(S_), 16)); W[:, w] = 1; objs.append((np.array(S_), np.array(F_), np.tile(np.append(c, k / 8), (len(S_), 1)), W))
    if chignon: boule((0, ht - .015, arr + .035), (.055, .05, .055), lin("#171211"), CHEV_)
    if foulard: boule((.02, ht - .02, oz - .06), (.05, .04, .035), blanc, FOUL); boule((-.045, ht - .005, oz - .065), (.035, .028, .03), blanc, FOUL)
    if bassine: boule((0, ht + .085, (oz + arr) / 2), (.25, .075, .25), lin("#b9c0c4"), FIXE, 16); [boule((.11 * math.cos(a), ht + .155, (oz + arr) / 2 + .11 * math.sin(a)), (.075, .06, .075), lin(k), FIXE, 8) for a, k in ((0, "#c8401f"), (1.6, "#d99a1c"), (3.1, "#5d8a2c"), (4.7, "#c8401f"))]
    if sac: boule((0, J[2][1] + .02, V[COLL].reshape(-1, 3)[:, 2].min() - .035), (.14, .18, .075), lin("#23407a"), FIXE, 10, 2)
    niveaux = []
    for lod in (0, 1):
        Vs, Ns, Cs, Ws, Fs = [], [], [], [], []; base = 0
        for X, F, C, a, z in pieces:
            k = z if lod else a
            if k == 0 or len(F) == 0: continue
            ids = np.round(C[F][:, :, 3] * 8).astype(int); fk = np.sort(ids, 1)[:, 2] # une matière par morceau, pour ne jamais mélanger deux numéros
            for q in np.unique(fk):
                Fq = F[fk == q]; Cq = C.copy(); bon = np.round(C[:, 3] * 8) == q; u = np.unique(Fq); Cq[u[~bon[u]], :3] = C[u[bon[u]], :3].mean(0) if bon[u].any() else 1; Cq[:, 3] = q / 8
                v, f, cc, w = simplifier(X, Fq, Cq, P, max(14, int(k * len(Fq) / len(F)))); cc[:, 3] = q / 8; Vs.append(v); Ns.append(normales(v, f)); Cs.append(cc); Ws.append(w); Fs.append(f + base); base += len(v)
        for v, F, cc, w in objs: f = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); Vs.append(v); m = normales(v, f); s = np.sign(((v - v.mean(0)) * m).sum()); Ns.append(m * s); Cs.append(cc); Ws.append(w); Fs.append(f + base); base += len(v)
        niveaux.append([np.concatenate(x) for x in (Vs, Ns, Cs, Ws, Fs)])
    Ref = niveaux[1]; W = Ref[3] / Ref[3].sum(1, keepdims=True); M = poses(J, Ref[0], W); return niveaux, M, ht, TRAITS
MODELES = {"homme": dict(genre="male"), "chemise": dict(genre="male", manche=.95, chaussure="#15110f"), "costaud": dict(genre="male", muscle="maxmuscle", manche=.30, chaussure="#e8e6e0"), "gaillard": dict(genre="male", muscle="maxmuscle", gros="maxweight", manche=.5, chaussure="#15110f"), "rond": dict(genre="male", gros="maxweight", manche=.5, jambe=.55, chaussure="#6b4a2c"), "boubou": dict(genre="male", manche=.9, boubou=True, jupe="longue", chaussure="#5b3d24"), "femme": dict(genre="female", manche=.3, haut=WAX, jupe="longue", foulard=True, chaussure="#5a3a28"), "tresses": dict(genre="female", manche=.28, chignon=True, chaussure="#d8d4cc"), "vendeuse": dict(genre="female", manche=.42, jupe="longue", foulard=True, bassine=True, chaussure="#5a3a28"), "ecolier": dict(genre="male", age="child", manche=.4, jambe=.5, haut=FIXE, bas=FIXE, sac=True)}
tete, blobs = {"os": 16, "anim": ANIM, "modeles": {}}, b""
for nom, o in MODELES.items():
    niv, M, ht, traits = fabrique(**o); r = {"haut": round(float(ht), 3), "traits": [round(float(x), 4) for x in traits], "niveaux": []}
    for v, n, c, w, f in niv:
        if nom == "ecolier": c[np.abs(c[:, 3] * 8 - FIXE) < .5, :3] = np.where((c[np.abs(c[:, 3] * 8 - FIXE) < .5, :3] > .9).all(1, keepdims=True), lin("#b08d57"), c[np.abs(c[:, 3] * 8 - FIXE) < .5, :3])
        o2 = np.argsort(-w, 1)[:, :2]; w2 = np.take_along_axis(w, o2, 1); w2 /= np.maximum(w2.sum(1, keepdims=True), 1e-9); D8 = np.array([-1, 1, -1]); f = f[:, ::-1] # Godot : faces dans le sens horaire
        r["niveaux"].append({"sommets": len(v), "indices": f.size, "debut": len(blobs)}); blobs += (v * D8).astype("<f4").tobytes() + (n * D8).astype("<f4").tobytes() + np.c_[np.clip(c[:, :3], 0, 1), c[:, 3]].astype("<f4").tobytes() + np.c_[o2[:, 0] + 16 * o2[:, 1], w2[:, 0]].astype("<f4").tobytes() + f.astype("<i4").tobytes()
    r["poses"] = len(blobs); r["rangs"] = len(M); blobs += M.astype("<f2").tobytes(); blobs += b"\0" * (-len(blobs) % 4); tete["modeles"][nom] = r; print(nom, "%.2f m" % ht, [(x["sommets"], x["indices"] // 3) for x in r["niveaux"]])
h = json.dumps(tete).encode(); h += b" " * (-len(h) % 4); open(SORTIE, "wb").write(struct.pack("<I", len(h)) + h + blobs); print(len(blobs) // 1024, "ko")
