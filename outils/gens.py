# Passants réalistes : vrais corps humains (base et morphologies MakeHuman, CC0), habillés par code, simplifiés, avec poses calculées.
# Usage : python outils/gens.py <dossier makehuman/data>   (Blender en module bpy pour la simplification)
# Écrit godot/donnees/gens.bin : en-tête JSON, puis pour chaque modèle les sommets de deux niveaux de détail et ses poses.
import sys, os, json, math, struct, pickle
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
DOIGT = {} # poids de chaque phalange et de celles qui la suivent
for c_ in ".L", ".R":
    for d_ in range(1, 6):
        for q_ in (1, 2, 3):
            p_ = np.zeros(N)
            for x_ in range(q_, 4): v = np.array(WB[f"finger{d_}-{x_}{c_}"]); p_[v[:, 0].astype(int)] += v[:, 1]
            DOIGT[d_, q_, c_] = np.minimum(p_, 1)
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
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "poses.py"), encoding="utf-8").read())
# ------------------------------------------------------------------ habillage
def vetir(pieces, X, F, C, s, a, z, n): # découpe nette du tissu là où s = 0, puis ourlet replié vers l'intérieur
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); k = (s[T] > 0).sum(1); dedans = T[k == 3]; nv, nc, nw, nn, neuf, bord, memo = [], [], [], [], [], [], {}
    def coupe(i, j):
        q = (min(i, j), max(i, j))
        if q not in memo: u = s[i] / (s[i] - s[j]); memo[q] = N + len(nv); nv.append(X[i] + (X[j] - X[i]) * u); nc.append(np.append(C[i, :3], C[i, 3])); nw.append(P[i] + (P[j] - P[i]) * u); nn.append(n[i] + (n[j] - n[i]) * u)
        return memo[q]
    for t in T[(k > 0) & (k < 3)]:
        poly, b_ = [], []
        for i, j in zip(t, np.roll(t, -1)):
            if s[i] > 0: poly.append(i)
            if (s[i] > 0) != (s[j] > 0): c = coupe(i, j); poly.append(c); b_.append(c)
        neuf += [(poly[0], poly[q], poly[q + 1]) for q in range(1, len(poly) - 1)]
        if len(b_) == 2 and b_[0] != b_[1]: bord.append(b_)
    if not nv: pieces.append((X, dedans, C, a, z)); return
    X2, C2, W2 = np.r_[X, nv], np.r_[C, nc], np.r_[P, nw]; nn = np.array(nn); nn /= np.linalg.norm(nn, axis=1, keepdims=True); pieces.append((X2, np.r_[dedans, neuf], C2, a, z, W2))
    d = np.zeros((len(nv), 3)); nv = np.array(nv); m = len(nv); b_ = np.array(bord) - N
    h = nv - nn * .010; cc = np.array(nc); cc[:, :3] *= .5; Xo = np.r_[nv + nn * .0015, h]; Fo = np.r_[np.c_[b_, b_[:, 1] + m], np.c_[b_[:, 0], b_[:, 1] + m, b_[:, 0] + m]]; pieces.append((Xo, Fo, np.r_[np.array(nc), cc], 240, 0, np.r_[nw, nw]))
PEAU, HAUT, WAX, PANT, CHEV_, CHAUS, FOUL, FIXE, OEIL = range(9)
def fabrique(genre, age="young", manche=.55, jambe=1.04, haut=HAUT, bas=PANT, jupe=None, boubou=False, foulard=False, sac=False, bassine=False, chaussure="#2a221c", gros="averageweight", poing=34, chignon=False, muscle="averagemuscle"):
    V = V0 + cible(f"african-{genre}-{age}") + cible(f"universal-{genre}-{age}-{muscle}-{gros}"); V = V * .1; J = np.array([V[SK["joints"][SK["bones"][TETES[i]]["head"]]].mean(0) for i in range(16)]); V[:, 1] -= V[CORPS].reshape(-1, 3)[:, 1].min(); J = np.array([V[SK["joints"][SK["bones"][TETES[i]]["head"]]].mean(0) for i in range(16)])
    for c_ in ".L", ".R": # doigts repliés : main détendue, ou poing fermé
        for d_ in range(1, 6):
            for q_ in (1, 2, 3):
                o_, e_ = (V[SK["joints"][SK["bones"][f"finger{d_}-{q_}{c_}"][x_]]].mean(0) for x_ in ("head", "tail")); ids_ = np.nonzero(DOIGT[d_, q_, c_])[0]; f_ = (e_ - o_) / np.linalg.norm(e_ - o_); pa = np.array([V[SK["joints"][SK["bones"][f"finger{x_}-1{c_}"]["head"]]].mean(0) for x_ in (2, 5)]); tr_ = (pa[1] - pa[0]) / np.linalg.norm(pa[1] - pa[0]); w_ = DOIGT[d_, q_, c_][ids_, None]; an = math.radians(poing * ((.55, .5, .6) if d_ == 1 else (1, 1.15, .8))[q_ - 1]) * (1 if c_ == ".L" else -1)
                tr_ = tr_ - f_ * (tr_ @ f_); tr_ /= np.linalg.norm(tr_); K_ = np.array([[0, -tr_[2], tr_[1]], [tr_[2], 0, -tr_[0]], [-tr_[1], tr_[0], 0]]); R_ = np.eye(3) + math.sin(an) * K_ + (1 - math.cos(an)) * K_ @ K_; V[ids_] += ((V[ids_] - o_) @ R_.T + o_ - V[ids_]) * w_
    # le corps est modelé bras le long du corps : épaules et aisselles restent justes quand il marche
    J0 = J.copy(); B = matrices({**{c_: 0. for c_ in CLEFS}, "oG": 9., "oD": 9., "eG": 14., "eD": 14., "rG": 14., "rD": 14.}, J); B[10:] = np.eye(4); V = np.einsum("nb,bij,nj->ni", P, B, np.c_[V, np.ones(N)])[:, :3]; J = np.array([(B[i] @ np.append(J[i], 1))[:3] for i in range(16)])
    ma = np.clip(5 * P[:, [4, 5]].sum(1) * P[:, 2], 0, 1)[:, None]
    for Q_ in (CORPS, COLL): ma = np.maximum(ma, lisser(np.tile(ma, 3), Q_, 4)[:, :1]); V = V + (lisser(V, Q_, 7) - V) * np.clip(ma * 1.4, 0, 1)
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
    pp = np.isin(dom, [14, 15]); cp[pp] = np.append(lin(chaussure), CHAUS / 8); lf = lisser(V, CORPS, 22); bas_ = V[pp][:, 1].min(); vb[pp] = lf[pp] + normales(lf, CORPS)[pp] * .015; vb[pp, 1] = np.maximum(vb[pp, 1], bas_)
    pieces += [(vb, CORPS[tete], cp, 2700, 360), (vb, CORPS[vis_bras], cp, 800, 60), (vb, CORPS[vis_jambe | pied], cp, 620, 70)]
    # yeux : blanc, iris sombre
    ce = couleur(lin("#f3eee6"), OEIL)
    for s in (1, -1): q = YEUX[np.sign(V[YEUX[:, 0], 0]) == s]; w = V[q].reshape(-1, 3); o = (w.min(0) + w.max(0)) / 2; r = (w.max(0) - w.min(0))[1] / 2; d = np.hypot(V[:, 0] - o[0], V[:, 1] - o[1]); ii = np.unique(q); ii = ii[(d[ii] < r * .46) & (V[ii, 2] > o[2])]; ce[ii, :3] = lin("#1a0f0a")
    pieces.append((V, YEUX, ce, 260, 0))
    # vêtements : la forme « collant » lissée puis écartée du corps
    L = lisser(V, COLL, 5); c, b, t = lelong(COLL); bras = np.isin(b, [4, 5]); av = np.isin(b, [6, 7]); mb = t * .5 + np.where(av, .5, 0); jb = np.where(np.isin(b, [12, 13]), .5 + t * .5, t * .5); nt = normales(L, COLL); cu = np.isin(b, [10, 11, 12, 13])
    f_haut = ((np.isin(b, [1, 2]) & ((jupe is not None) | (c[:, 1] > y0 + .055))) | ((b == 0) & (c[:, 1] > y0 - .03) & ((jupe is not None) | (c[:, 1] > y0 + .055))) | ((b == 3) & (c[:, 1] < J[3][1] + .018)) | ((bras | av) & (mb < manche))); hh = L + nt * (.017 + (.012 * np.clip((J[2][1] - L[:, 1]) / .3, 0, 1))[:, None])
    bm = P[:, [4, 5, 6, 7]].sum(1)
    def long_v(x, k, e): d = e - J[k]; return ((x - J[k]) @ d) / (d @ d)
    mv = np.where(dom == 4, long_v(V, 4, J[6]), 0) * .5 + np.where(dom == 5, long_v(V, 5, J[7]), 0) * .5 + np.where(dom == 6, .5 + .5 * long_v(V, 6, J[8]), 0) + np.where(dom == 7, .5 + .5 * long_v(V, 7, J[9]), 0) + np.isin(dom, [8, 9]) * 1.05 # le long du bras, 0 épaule, 1 poignet
    jv = np.where(dom == 10, long_v(V, 10, J[12]), 0) * .5 + np.where(dom == 11, long_v(V, 11, J[13]), 0) * .5 + np.where(dom == 12, .5 + .5 * long_v(V, 12, J[14]), 0) + np.where(dom == 13, .5 + .5 * long_v(V, 13, J[15]), 0) + np.isin(dom, [14, 15]) * 1.05
    hh += nt * (.011 * np.clip(mv / max(manche, .1), 0, 1) ** 1.5 * np.isin(dom, [4, 5, 6, 7]))[:, None]; bh = np.clip((y0 + .16 - L[:, 1]) / .06, 0, 1) * (jupe is None); hh -= nt * (.017 * bh)[:, None]
    Y_ = V[:, 1]; tr_h = np.isin(dom, [0, 1, 2, 10, 11, 12, 13]); s_haut = np.where(np.isin(dom, [4, 5, 6, 7, 8, 9]), manche - mv, np.where(dom == 3, (J[3][1] + .018 - Y_) * 3, np.where(dom >= 14, -1., (Y_ - (y0 + .055 if jupe is None else y0 - .03)) * 3)))
    s_bas = np.where(tr_h & (dom >= 10), jambe - jv, np.where(dom >= 14, jambe - jv, np.where(dom <= 1, (y0 + .13 - Y_) * 3, -1.)))
    if boubou: s_haut = np.where(np.isin(dom, [0, 1, 2]), 1., s_haut)
    if boubou: hh = L + nt * (.03 + .03 * bm + .05 * np.clip((J[3][1] - .25 - L[:, 1]) / .8, 0, 1))[:, None]; f_haut |= (b == 0)
    ck = couleur(blanc, haut)
    vetir(pieces, hh, COLL, ck, s_haut, 1500, 210, nt)
    if jupe is None: f_bas = ((b == 0) | (cu & (jb < jambe))); f_bas |= (b == 1) & (c[:, 1] < y0 + .13); ll = L + nt * (.016 + .010 * np.clip(P[:, [12, 13]].sum(1), 0, 1) + .008 * (L[:, 1] > y0 + .05))[:, None]; vetir(pieces, ll, COLL, couleur(blanc if bas != FIXE else lin("#6d5a3a"), bas), s_bas, 1100, 170, nt)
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
        for X, F, C, a, z, *Wp in pieces:
            Wp = Wp[0] if Wp else P
            k = z if lod else a
            if k == 0 or len(F) == 0: continue
            ids = np.round(C[F][:, :, 3] * 8).astype(int); fk = np.sort(ids, 1)[:, 2] # une matière par morceau, pour ne jamais mélanger deux numéros
            for q in np.unique(fk):
                Fq = F[fk == q]; Cq = C.copy(); bon = np.round(C[:, 3] * 8) == q; u = np.unique(Fq); Cq[u[~bon[u]], :3] = C[u[bon[u]], :3].mean(0) if bon[u].any() else 1; Cq[:, 3] = q / 8
                v, f, cc, w = simplifier(X, Fq, Cq, Wp, max(14, int(k * len(Fq) / len(F)))); cc[:, 3] = q / 8; Vs.append(v); Ns.append(normales(v, f)); Cs.append(cc); Ws.append(w); Fs.append(f + base); base += len(v)
        for v, F, cc, w in objs: f = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); Vs.append(v); m = normales(v, f); s = np.sign(((v - v.mean(0)) * m).sum()); Ns.append(m * s); Cs.append(cc); Ws.append(w); Fs.append(f + base); base += len(v)
        niveaux.append([np.concatenate(x) for x in (Vs, Ns, Cs, Ws, Fs)])
    return niveaux, J, ht, TRAITS, J0, B
MODELES = {"homme": dict(genre="male"), "chemise": dict(genre="male", manche=.95, chaussure="#15110f"), "costaud": dict(genre="male", muscle="maxmuscle", poing=68, manche=.30, chaussure="#e8e6e0"), "gaillard": dict(genre="male", muscle="maxmuscle", poing=60, gros="maxweight", manche=.5, chaussure="#15110f"), "rond": dict(genre="male", gros="maxweight", manche=.5, jambe=.55, chaussure="#6b4a2c"), "boubou": dict(genre="male", manche=.9, boubou=True, jupe="longue", chaussure="#5b3d24"), "femme": dict(genre="female", manche=.3, haut=WAX, jupe="longue", foulard=True, chaussure="#5a3a28"), "tresses": dict(genre="female", manche=.28, chignon=True, chaussure="#d8d4cc"), "vendeuse": dict(genre="female", manche=.42, jupe="longue", foulard=True, bassine=True, chaussure="#5a3a28"), "ecolier": dict(genre="male", age="child", manche=.4, jambe=.5, haut=FIXE, bas=FIXE, sac=True)}
tete, blobs = {"os": 16, "anim": ANIM, "modeles": {}}, b""
for nom, o in MODELES.items():
    if os.environ.get("GENS_SEUL") and nom not in os.environ["GENS_SEUL"].split(","): continue # fabrication en parallèle, chaque corps dans son cache
    ca = os.path.join(os.environ.get("GENS_CACHE", "/nulle/part"), nom + ".pkl"); neuf = not os.path.exists(ca); K_ = fabrique(**o) if neuf else pickle.load(open(ca, "rb"))
    if neuf and os.path.isdir(os.path.dirname(ca)): pickle.dump(K_, open(ca, "wb"))
    niv, J, ht, traits, J0_, B_ = K_; W_ = niv[1][3] / niv[1][3].sum(1, keepdims=True); M, pas_ = poses(J, niv[1][0], W_, J0_, B_)
    r = {"haut": round(float(ht), 3), "foulee": pas_, "os": [[round(float(-q[0]), 4), round(float(q[1]), 4), round(float(-q[2]), 4)] for q in J], "traits": [round(float(x), 4) for x in traits], "niveaux": []}
    for v, n, c, w, f in niv:
        if nom == "ecolier": c[np.abs(c[:, 3] * 8 - FIXE) < .5, :3] = np.where((c[np.abs(c[:, 3] * 8 - FIXE) < .5, :3] > .9).all(1, keepdims=True), lin("#b08d57"), c[np.abs(c[:, 3] * 8 - FIXE) < .5, :3])
        o2 = np.argsort(-w, 1)[:, :2]; w2 = np.take_along_axis(w, o2, 1); w2 /= np.maximum(w2.sum(1, keepdims=True), 1e-9); D8 = np.array([-1, 1, -1]); f = f[:, ::-1] # Godot : faces dans le sens horaire
        r["niveaux"].append({"sommets": len(v), "indices": f.size, "debut": len(blobs)}); blobs += (v * D8).astype("<f4").tobytes() + (n * D8).astype("<f4").tobytes() + np.c_[np.clip(c[:, :3], 0, 1), c[:, 3]].astype("<f4").tobytes() + np.c_[o2[:, 0] + 16 * o2[:, 1], w2[:, 0]].astype("<f4").tobytes() + f.astype("<i4").tobytes()
    r["poses"] = len(blobs); r["rangs"] = len(M); blobs += M.astype("<f2").tobytes(); blobs += b"\0" * (-len(blobs) % 4); tete["modeles"][nom] = r; print(nom, "%.2f m" % ht, [(x["sommets"], x["indices"] // 3) for x in r["niveaux"]])
h = json.dumps(tete).encode(); h += b" " * (-len(h) % 4); open(SORTIE, "wb").write(struct.pack("<I", len(h)) + h + blobs); print(len(blobs) // 1024, "ko")
