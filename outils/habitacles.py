# Intérieurs des véhicules, d'après l'étude de plus de 400 photos d'habitacles (aucune image ni marque reprise) :
# planche de bord, écrans, consoles, sièges cousus, contre-portes, plancher, pavillon. Un fichier par véhicule.
#   python3 outils/habitacles.py [clés…]      (et « planche » pour refaire la planche d'écrans et de boutons)
# Repère : x à droite, y en haut, z vers l'arrière ; conducteur en x = -0,38. Couleur : racine du linéaire, alpha = matière / 20.
import sys, os, json, struct, numpy as np
from math import sin, cos, tan, pi, sqrt, exp, radians, atan2
ICI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(ICI, "..", "godot"); DEST = os.path.join(G, "modeles", "habitacles")
LUM, NAV, CPT, MIR, PLAS, TISSU, CARB, METAL, CUIR, LAQUE, BOIS, PERF, PANNEAU, ALC, CHROME, ECRAN, CAOU, MATEL, GRILLE, FIL = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20
lisse = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a)))); mel = lambda a, b, k: a + (b - a) * k
def coul(h): h = h.lstrip("#"); return [sqrt((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)) for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]
CASES = dict(media=(0, 0, 512, 288), passager=(512, 0, 512, 288), clim=(0, 288, 1024, 128), boutons=(0, 416, 256, 256), prnd=(256, 416, 128, 256), vol_g=(384, 416, 192, 128), vol_d=(576, 416, 192, 128), vitres=(768, 416, 256, 128), radio=(384, 544, 384, 128), start=(0, 672, 128, 128), hvac=(128, 672, 384, 192), plafond=(512, 672, 256, 128), portrait=(768, 672, 256, 352), jauges=(0, 864, 512, 160))
def rrect(w, h, r, n=4): return [(sx * (w / 2 - r) + r * cos(t), sy * (h / 2 - r) + r * sin(t)) for sx, sy, a in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)) for t in np.linspace(a, a + pi / 2, n)]
def rot(r): x, y, z = r; X = np.array([[1, 0, 0], [0, cos(x), -sin(x)], [0, sin(x), cos(x)]]); Y = np.array([[cos(y), 0, sin(y)], [0, 1, 0], [-sin(y), 0, cos(y)]]); Z = np.array([[cos(z), -sin(z), 0], [sin(z), cos(z), 0], [0, 0, 1]]); return Y @ X @ Z
class Atelier:
    def __init__(s): s.P = []; s.R = np.eye(3); s.o = np.zeros(3)
    def la(s, o=(0, 0, 0), r=(0, 0, 0)): s.R = rot(r); s.o = np.array(o, float); return s
    def ajoute(s, V, F, c, m, uv=None, ang=42, cf=None):
        """cf : indice de (couleur, matière) par face, pris dans c (liste) et m (liste)"""
        V = np.asarray(V, float) @ s.R.T + s.o; F = np.asarray(F, int); uv = np.zeros((len(V), 2)) if uv is None else np.asarray(uv, float)
        if cf is None: pal = [[*(coul(c) if isinstance(c, str) else c), m / 20]]; cf = np.zeros(len(F), int)
        else: pal = [[*coul(a), b / 20] for a, b in zip(c, m)]
        s.P.append((V, F, np.array(pal)[np.asarray(cf, int)], uv, ang))
    def nappe(s, g, c, m, uv=None, fu=False, fv=False, ang=42, cf=None):
        g = np.asarray(g, float); a, b = g.shape[:2]; F = []; K = []
        for i in range(a if fu else a - 1):
            for j in range(b if fv else b - 1):
                p, q, r_, t = i * b + j, (i + 1) % a * b + j, (i + 1) % a * b + (j + 1) % b, i * b + (j + 1) % b; F += [(p, q, r_), (p, r_, t)]
                if cf: k = cf(i, j); K += [k, k]
        s.ajoute(g.reshape(-1, 3), F, c, m, None if uv is None else np.asarray(uv).reshape(-1, 2), ang, K if cf else None)
    def galet(s, o, t, r, c, m, n=2, r3=(0, 0, 0), bomb=0.): # boîte aux bords arrondis, dessus bombé
        h = np.array(t) / 2; r = min(r, *(h * .999)); Rl = rot(r3); G_ = []
        def axe(k): a = [-(h[k] - r) - r * tan(x) for x in np.linspace(pi / 4, 0, n + 1)]; a = a + ([0.] if bomb else []) + [-v for v in a[::-1]]; return a
        for k in range(3):
            u, v = (k + 1) % 3, (k + 2) % 3; U, W = axe(u), axe(v)
            for sg in (-1, 1):
                g = np.zeros((len(U), len(W), 3)); g[..., k] = sg * h[k]; g[..., u] = np.array(U)[:, None]; g[..., v] = np.array(W)[None, :]; q = np.clip(g, -(h - r), h - r); d = g - q; L = np.linalg.norm(d, axis=-1, keepdims=True); g = q + r * d / np.maximum(L, 1e-9)
                if bomb and k == 1: g[..., 1] += sg * bomb * (1 - (g[..., 0] / h[0]) ** 2) * (1 - (g[..., 2] / h[2]) ** 2)
                G_.append(g @ Rl.T + np.array(o))
        V = np.concatenate([g.reshape(-1, 3) for g in G_]); F = []; d = 0
        for g in G_:
            a, b = g.shape[:2]; F += [f for i in range(a - 1) for j in range(b - 1) for f in ((d + i * b + j, d + (i + 1) * b + j, d + (i + 1) * b + j + 1), (d + i * b + j, d + (i + 1) * b + j + 1, d + i * b + j + 1))]; d += a * b
        V = np.round(V, 5); s.ajoute(V, s.dehors(V, F, o), c, m, None, 75)
    def dehors(s, V, F, o): # faces d'un solide convexe tournées vers l'extérieur
        F = np.array(F); a, b, d = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b - a, d - a); k = ((a + b + d) / 3 - np.array(o) * 1.); mauvais = (n * k).sum(1) < 0; F[mauvais] = F[mauvais][:, ::-1]; return F
    def boite(s, o, t, c, m, r=.004, r3=(0, 0, 0)):
        if r > .002: s.galet(o, t, r, c, m, 1, r3); return
        x, y, z = np.array(t) / 2; V = np.array([(i, j, k) for i in (-x, x) for j in (-y, y) for k in (-z, z)]) @ rot(r3).T + np.array(o); s.ajoute(V, s.dehors(V, [f for a_, b_, c_, d_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)) for f in ((a_, b_, c_), (a_, c_, d_))], o), c, m)
    def plaque(s, P, e, c, m, b=.003, face=None, fc=None, fm=None): # contour dans le plan xy local, face avant vers +z
        P = np.array(P, float); n = len(P); ce = P.mean(0); d = P - ce; L = np.linalg.norm(d, axis=1, keepdims=True); Q = ce + d * (L - b) / L; z = lambda p, h: np.c_[p, np.full(n, h)]
        s.nappe([z(P, -e), z(P, -b), z(Q, 0)], c, m, fv=True, ang=50); mi, ma = Q.min(0), Q.max(0); uv = (Q - mi) / (ma - mi)
        if face: x, y, w, h = CASES[face]; uv = np.c_[(x + uv[:, 0] * w) / 1024, (y + (1 - uv[:, 1]) * h) / 1024]
        s.ajoute(np.r_[z(Q, 0), [[*ce, 0]]], [(i, (i + 1) % n, n) for i in range(n)], fc or c, fm or m, np.r_[uv, [uv.mean(0)]])
    def tour(s, prof, c, m, n=20, cran=0, a0=0, a1=2 * pi): # profil (rayon, hauteur) autour de l'axe y local
        plein = a1 - a0 > 6.28; A = np.linspace(a0, a1, n + (0 if plein else 1), endpoint=not plein); k = lambda i: 1 - (.045 if cran and i % 2 else 0); s.nappe([[(r * k(i) * sin(t), h, r * k(i) * cos(t)) for r, h in prof] for i, t in enumerate(A)], c, m, fu=plein, ang=38)
    def tube(s, P, r, c, m, n=8, ferme=False, bouts=True, plat=1.):
        P = np.array(P, float); k = len(P); D = np.array([P[(i + 1) % k] - P[i - 1] if ferme else P[min(i + 1, k - 1)] - P[max(i - 1, 0)] for i in range(k)]); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); u = np.cross(D[0], (0, 1, 0) if abs(D[0][1]) < .9 else (1, 0, 0)); g = []
        R_ = r if hasattr(r, "__len__") else [r] * k
        for p, d, q in zip(P, D, R_): u = u - d * u.dot(d); u /= np.linalg.norm(u); w = np.cross(d, u); g.append([p + q * (u * cos(t) + w * sin(t) * plat) for t in np.linspace(0, 2 * pi, n, endpoint=False)])
        s.nappe(g, c, m, fu=ferme, fv=True, ang=70)
        if bouts and not ferme:
            for e in (g[0], g[-1]): s.ajoute(e, [(0, i, i + 1) for i in range(1, n - 1)], c, m)
    def ruban(s, P, N, l, c, m=FIL): # fil de couture : bande étroite posée sur une surface
        P = np.array(P, float); N = np.array(N, float); N = np.broadcast_to(N, P.shape); D = np.gradient(P, axis=0); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); w = np.cross(D, N); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        s.nappe(np.stack([P - w * l / 2, P + w * l / 2], 1), c, m, np.stack([np.c_[L, L * 0], np.c_[L, L * 0 + 1]], 1))
    # ---------------------------------------------------------------- sortie : normales adoucies, sommets fusionnés
    def orienter(s, oeil): # volumes fermés : vers le dehors ; feuilles ouvertes : vers l'occupant
        for i, (V, F, C, uv, ang) in enumerate(s.P):
            a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b - a, c - a) / 2; t = np.linalg.norm(n, axis=1).sum(); m = (a + b + c) / 3
            if t < 1e-9: continue
            k = (n * (m - V[np.unique(F)].mean(0))).sum() if np.linalg.norm(n.sum(0)) < .32 * t else (n * (np.array(oeil) - m) / np.maximum(np.linalg.norm(np.array(oeil) - m, axis=1, keepdims=True), 1e-6)).sum()
            if k < 0: s.P[i] = (V, F[:, ::-1], C, uv, ang)
        return s
    def maille(s, f=None):
        VV, NN, CC, UU = [], [], [], []
        for V, F, C, uv, ang in s.P:
            V = f(V) if f else V; a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1); ok = ar > 1e-10; F, C, n, ar = F[ok], C[ok], n[ok], ar[ok]
            if not len(F): continue
            n /= ar[:, None]; co = F.reshape(-1); fa = np.repeat(np.arange(len(F)), 3); _, ide = np.unique(np.round(V[co] * 2e4).astype(np.int64), axis=0, return_inverse=True); ide = ide.reshape(-1); o = np.argsort(ide, kind="stable"); cnt = np.bincount(ide); K = cnt.max(); deb = np.r_[0, np.cumsum(cnt)[:-1]]; rang = np.empty(len(co), int); rang[o] = np.arange(len(co)) - deb[ide[o]]
            T = np.zeros((len(cnt), K, 3)); W = np.zeros((len(cnt), K)); T[ide, rang] = n[fa]; W[ide, rang] = ar[fa]; d = np.einsum("gkj,gj->gk" if False else "ckj,cj->ck", T[ide], n[fa]); N = np.einsum("ck,ck,ckj->cj", (d > cos(radians(ang))).astype(float), W[ide], T[ide]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
            VV.append(V[co]); NN.append(N); CC.append(C[fa]); UU.append(uv[co])
        V, N, C, U = map(np.concatenate, (VV, NN, CC, UU)); k = np.c_[np.round(V * 1e4), np.round(N * 90), np.round(C * 255), np.round(U * 4e3)].astype(np.int32); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return V[i], N[i], C[i], U[i], inv.reshape(-1)
def ombrer(mailles, n=40, portee=.55, pas=.022):
    """Lumière retenue dans les creux : rayons lancés dans une grille serrée, puis mêlés à la couleur de chaque sommet."""
    P = []
    for V, N, C, U, I in mailles: # la grille : des points pris sur toutes les faces
        A, B, D = (V[I.reshape(-1, 3)[:, k]] for k in range(3)); L = np.maximum(np.linalg.norm(B - A, axis=1), np.linalg.norm(D - A, axis=1)); k = np.clip(np.ceil(L / pas).astype(int), 1, 60)
        for q in np.unique(k): s = k == q; u, v = np.meshgrid((np.arange(q) + .5) / q, (np.arange(q) + .5) / q); m = u + v <= 1; u, v = (u[m], v[m]) if m.any() else (np.array([.33]), np.array([.33])); P.append((A[s][:, None] + (B - A)[s][:, None] * u[:, None] + (D - A)[s][:, None] * v[:, None]).reshape(-1, 3))
    P = np.concatenate(P); o = P.min(0) - pas * 2; T = np.ceil((P.max(0) - o) / pas).astype(int) + 3; G_ = np.zeros(T, bool); G_[tuple(((P - o) / pas).astype(int).T)] = True
    f = np.arange(n) + .5; y = 1 - f / n; a = f * 2.39996; R_ = np.c_[np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)]; S_ = []
    for V, N, C, U, I in mailles:
        h = np.where(np.abs(N[:, :1]) < .9, [[1., 0, 0]], [[0, 1., 0]]); t = np.cross(N, h); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); b = np.cross(N, t); ouvert = np.zeros(len(V)); poids = 0
        for d in R_:
            D = t * d[0] + N * d[1] + b * d[2]; libre = np.ones(len(V))
            for e in np.arange(pas * 2.1, portee, pas * 1.25): i = ((V + N * pas * .9 + D * e - o) / pas).astype(int); ok = ((i >= 0) & (i < T)).all(1); i = np.clip(i, 0, T - 1); touche = G_[i[:, 0], i[:, 1], i[:, 2]] & ok; libre = np.where(touche & (libre == 1), e / portee * .85, libre)
            ouvert += libre * d[1]; poids += d[1]
        o_ = np.clip(ouvert / poids, 0, 1); m = np.round(C[:, 3] * 20); k = np.where((m <= 4) & (m > 0) | (m == ECRAN), 1, .46 + .60 * o_ ** .9); C = C.copy(); C[:, :3] = np.clip(C[:, :3] * np.sqrt(k)[:, None], 0, 1); S_.append((V, N, C, U, I))
    return S_
def ecrire(ch, L): # L : {nom: maille}
    J = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=list(range(len(L))))], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[dict(name="habitacle")]); B = b""
    def acc(a, t, comp, cible, **k): nonlocal B; b = a.tobytes(); J["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), target=cible)); B += b + b"\0" * (-len(b) % 4); J["accessors"].append(dict(bufferView=len(J["bufferViews"]) - 1, componentType=comp, count=len(a), type=t, **k)); return len(J["accessors"]) - 1
    for nom, (V, N, C, U, I) in L.items():
        V = V.astype("f4"); at = dict(POSITION=acc(V, "VEC3", 5126, 34962, min=V.min(0).tolist(), max=V.max(0).tolist()), NORMAL=acc(N.astype("f4"), "VEC3", 5126, 34962), TEXCOORD_0=acc(U.astype("f4"), "VEC2", 5126, 34962), COLOR_0=acc(np.round(C * 255).astype("u1"), "VEC4", 5121, 34962, normalized=True)); J["meshes"].append(dict(name=nom, primitives=[dict(attributes=at, indices=acc(I.astype("u4").reshape(-1), "SCALAR", 5125, 34963), material=0)])); J["nodes"].append(dict(name=nom, mesh=len(J["meshes"]) - 1))
    J["buffers"] = [dict(byteLength=len(B))]; j = json.dumps(J, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); os.makedirs(os.path.dirname(ch), exist_ok=True); open(ch, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(B), 0x004E4942) + B)
# ------------------------------------------------------------------ sièges
def coque(a, B, d, n, L, w, e, e2, pal, bol=.05, plis=(), cou=.60, centre=.0, fil=None, losange=False, ns=6, nt=12, coins=8):
    """coussin : d = sens de la longueur, n = face visible, w(t) demi-largeur, plis = positions des coutures en travers ; pal = (bord, centre, dos)"""
    B, d, n = (np.array(v, float) for v in (B, d, n)); d /= np.linalg.norm(d); n -= d * n.dot(d); n /= np.linalg.norm(n); lat = np.array((1., 0, 0)); g_ = .012 / L
    T = sorted({*np.round(np.linspace(0, 1, nt), 4), *(.005, .03, .97, .995), *(round(q + u, 4) for q in plis for u in (-g_, 0, g_))}); S0 = sorted({*np.round(np.linspace(-1, 1, 2 * ns + 1), 4), *(v * k for k in (-1, 1) for v in (cou - .03, cou, cou + .03, .9, .975))})
    def haut(s_, t):
        b = bol * lisse(cou, .88, abs(s_)) * (.55 + .45 * sin(pi * min(1, t * 1.15))) - centre * (1 - (s_ / cou) ** 2 if abs(s_) < cou else 0); f = e + b
        for q in plis: f -= .0075 * exp(-((t - q) / g_ / .55) ** 2) * (1 if abs(s_) < cou else 0)
        f -= .007 * exp(-((abs(s_) - cou) / .013) ** 2); return f
    bo = lambda t: sqrt(max(0, 1 - abs(2 * t - 1) ** (2 * coins))); co = lambda s_: sqrt(max(0, 1 - abs(s_) ** 7)); S1 = [.95, .5, 0, -.5, -.95]; gr = []
    for t in T: p = B + d * L * t; gr.append([p + lat * w(t) * s_ + n * haut(s_, t) * co(s_) * bo(t) for s_ in S0] + [p + lat * w(t) * s_ - n * e2 * co(s_) * bo(t) for s_ in S1])
    k = len(S0); cf = lambda i, j: 2 if j >= k - 1 else (1 if abs((S0[j] + S0[j + 1]) / 2) < cou else 0); a.nappe(gr, [q[0] for q in pal], [q[1] for q in pal], [[(-.25 - s_ * w(t) / 2, -.05 - t * L / 2) if losange and abs(s_) <= cou + .001 else (0, 0) for s_ in S0 + S1] for t in T], fv=True, ang=62, cf=cf)
    if fil:
        for sg in (-1, 1):
            for q in (cou + .045,): a.ruban([B + d * L * t + lat * w(t) * sg * q + n * (haut(sg * q, t) * co(q) * bo(t) + .0012) for t in np.linspace(.06, .95, 24)], n, .0034, fil)
    return lambda s_, t: B + d * L * t + lat * w(t) * s_ + n * haut(s_, t) * co(s_) * bo(t)
def siege(a, x, z, S, sport=0, arriere=False, larg=.25, h=0.): # losange : matelassage dessiné par la matière # z : pied du dossier
    c1, c2, fil = S["cuir"], S["centre"], S["fil"]; m1, m2 = S.get("mc", CUIR), S.get("mc2", PERF) if not S.get("losange") else CUIR; dos = ("#3a3c40", PLAS) if not arriere else (c1, m1); pal = ((c1, m1), (c2, m2), dos); lo = S.get("losange", False); np_ = S.get("plis", 5) if not arriere else 3; plis = () if lo else [.16 + .62 * i / max(1, np_ - 1) for i in range(np_)] if np_ else ()
    bo_ = (.085 if sport else .050) * (.45 if arriere else 1)
    fin = dict(ns=3, nt=7) if arriere else {}
    coque(a, (x, .715 + h, z + .03), (0, .10, -1), (0, 1, 0), .56, lambda t: larg * (1 - .10 * (1 - t) - .05 * lisse(.85, 1, t)), .075, .07, pal, bo_ * .75, [q * .86 + .04 for q in plis][:max(0, np_ - 1)], fil=fil if not arriere else None, losange=lo, centre=.006, **fin)
    L = (.86 if sport == 2 else .66) * (.92 if arriere else 1); an = .25 if not arriere else .32; d = (0, cos(an), sin(an)); n = (0, sin(an), -cos(an)); W = (lambda t: larg * (.93 + .10 * sin(pi * min(1, t * 1.3)) - .30 * lisse(.62, 1, t))) if sport < 2 else (lambda t: larg * (.93 + .12 * sin(pi * min(1, t * 1.5)) - .46 * lisse(.60, .80, t)))
    f = coque(a, (x, .735 + h, z + .01), d, n, L, W, .07, .05, pal, bo_, [q * (.72 if sport == 2 else .92) for q in plis], fil=fil if not arriere else None, losange=lo, centre=.010, **fin)
    if sport < 2: # appuie-tête et ses tiges
        p = np.array((x, .735 + h, z + .01)) + np.array(d) * (L + .035); coque(a, p + np.array(n) * .015, d, n, .17, lambda t: .128 * (1 - .12 * t), .045, .045, ((c1, m1), (c1, m1), (c1, m1)), .008, (), .7, fil=fil if not arriere else None, ns=3, nt=7, coins=3)
        for u in (-.05, .05): a.la(); a.tube([p + np.array((u, 0, 0)) - np.array(d) * .07, p + np.array((u, 0, 0)) + np.array(d) * .03], .0065, "#9aa0a6", CHROME, 8)
    else:
        q = f(0, .84); a.la(q + np.array(n) * .002, (-an, 0, 0)); [a.plaque([(sg * .035 + u, v) for u, v in rrect(.045, .085, .015)], .004, "#0c0c0d", PLAS) for sg in (-1, 1)]; a.la()
    if arriere: return
    for sg in (-1, 1): a.galet((x + sg * larg * .93, .67 + h, z - .20), (.028, .11, .46), .012, "#3a3c40", PLAS); a.boite((x + sg * larg * .72, .565 + h * .5, z - .22), (.035, .03, .50), "#55585d", METAL, .004)
    sg = -1 if x < 0 else 1; [a.boite((x + sg * (larg * .93 + .016), .675 + h, z - .30 + k * .10), (.008, .020, .06 - .02 * k), "#8b9096", METAL, .003) for k in range(2)] # réglages du siège
    bx = x - sg * (larg * .93 + .012); a.boite((bx, .775 + h, z - .03), (.022, .13, .030), "#2b2c2e", PLAS, .006, (.25, 0, 0)); a.boite((bx, .845 + h, z - .014), (.018, .012, .026), "#c0241a", PLAS, .003, (.25, 0, 0)) # boucle de ceinture
    p = np.array((x, .735 + h, z + .01)) + np.array(d) * L * .30 - np.array(n) * .056; a.la(p, (-an, pi, 0)); a.plaque(rrect(larg * 1.25, .24, .03), .006, "#45474b", TISSU); a.la() # vide-poches au dos
    if S.get("ecran_dos"): p = np.array((x, .735 + h, z + .01)) + np.array(d) * L * .78 - np.array(n) * .062; a.la(p, (an, 0, 0)); a.plaque(rrect(.26, .155, .012), .014, "#101012", LAQUE, face="passager", fc="#000000", fm=ECRAN); a.la()
# ------------------------------------------------------------------ petits organes
def aerateur(a, x, y, z, S, l=.15, h=.05, pen=-.05, lacet=0., rond=False):
    a.la((x, y, z), (pen, lacet, 0)); cad = S["jonc"]
    if rond:
        a.la((x, y, z), (pi / 2 + pen, 0, 0)); r = h; a.tour([(r * .84, -.02), (r * .86, .004), (r * .93, .010), (r, .006), (r * 1.02, -.006)], cad, CHROME, 28); a.tour([(0, -.018), (r * .85, -.018)], "#0b0b0c", PLAS, 20); a.tour([(0, .006), (r * .20, .006), (r * .26, .001), (r * .26, -.016)], cad, CHROME, 16)
        for k in range(7): t = 2 * pi * k / 7; u = np.array((sin(t), 0, cos(t))); v = np.array((cos(t), 0, -sin(t))); a.nappe([[u * r * .24 + v * .010 + (0, -.012, 0), u * r * .24 - v * .010 + (0, .002, 0)], [u * r * .84 + v * .020 + (0, -.014, 0), u * r * .84 - v * .012 + (0, .002, 0)]], "#55595f", PLAS)
    else:
        a.plaque(rrect(l, h, min(h, l) * .16), .014, cad, CHROME, .004, fc="#08080a", fm=PLAS); n = max(2, int(h / .013)); nv = max(1, int(l / .05))
        for i in range(n): a.boite((0, -h / 2 + h * (i + 1) / (n + 1), .003), (l * .92, .0026, .011), "#5d6167", PLAS, .001, (.45, 0, 0))
        for i in range(nv): a.boite((-l / 2 + l * (i + 1) / (nv + 1), 0, -.002), (.0024, h * .86, .010), "#4b4f55", PLAS, .001)
        a.boite((0, 0, .010), (.012, h * .34, .006), cad, CHROME, .002)
    a.la()
def ecran(a, o, l, h, pen, case, S, lacet=0., e=.014, m=ECRAN, r=.012): a.la(o, (pen, lacet, 0)); a.plaque(rrect(l + .018, h + .018, r), e, "#18191b", LAQUE, .004); a.la(np.array(o) + rot((pen, lacet, 0)) @ np.array((0, 0, .0012)), (pen, lacet, 0)); a.plaque(rrect(l, h, r * .7), .0005, "#000000", m, .0003, face=case); a.la()
def molette(a, o, r, h, S, rx=0., c=None, repere=True):
    a.la(o, (rx, 0, 0)); a.tour([(r * 1.14, 0), (r * 1.14, .003), (r * 1.06, .004)], S["jonc"], CHROME, 24); a.tour([(r, .003), (r, h * .86), (r * .93, h)], c or "#43464b", PLAS, 48, 1); a.tour([(r * .93, h), (r * .80, h * .97), (0, h * .97)], "#1b1c1f", LAQUE, 24)
    if repere: a.boite((0, h * .99, -r * .62), (.0022, .002, r * .36), "#ffffff", LUM, .0008)
    a.la()
def gobelet(a, o, S, r=.037): a.la(o); a.tour([(r + .006, 0), (r + .005, .004), (r, .003), (r * .97, -.05), (0, -.05)], S["jonc"], CHROME, 24); a.tour([(r * .965, -.002), (r * .94, -.049), (0, -.048)], "#1d1e20", CAOU, 20); a.la()
def haut_parleur(a, o, r, lac, S): a.la(o, (pi / 2, 0, 0) if lac is None else (0, lac, 0)); a.la(o, (0, lac, 0)); P = [(r * cos(t), r * sin(t)) for t in np.linspace(0, 2 * pi, 28, endpoint=False)]; a.plaque(P, .004, S["jonc"], METAL, .004); a.la(np.array(o) + rot((0, lac, 0)) @ np.array((0, 0, .0016)), (0, lac, 0)); a.plaque([(x * .93, y * .93) for x, y in P], .002, "#55585d", GRILLE, .003); a.la()
# ------------------------------------------------------------------ planche de bord
def planche(a, S, E):
    st = S["bord"]; X = np.linspace(-.86, .86, 45); zc, yc = E["zc"], E["yc"]; cu, cb, dec, md, jo = S["haut"], S["bas"], S["decor"], S["mdecor"], S["jonc"]
    court = zc > -1.18; za = -1.24 if court else zc; bord = lambda x: max(zc - .20 + .20 * (abs(x) / .86) ** 2, -1.24) if court else zc # pare-brise avancé : le bord de la planche suit son arrondi
    fond = [(za, yc), (mel(za, -1.1, .35), mel(yc, 1.196, .5)), (mel(za, -1.1, .7), 1.192)]
    if st == "vague": h_ = fond + [(-1.10, 1.190), (-1.03, 1.189), (-.97, 1.180), (-.935, 1.163), (-.912, 1.140), (-.905, 1.118), (-.912, 1.096)]; d_ = [(-.915, 1.096), (-.899, 1.090), (-.892, 1.066), (-.896, 1.040), (-.913, 1.033)]; b_ = [(-.914, 1.034), (-.884, 1.022), (-.866, .995), (-.862, .965), (-.872, .905), (-.915, .840), (-1.02, .760), (-1.10, .60)]
    elif st == "droit": h_ = fond + [(-1.08, 1.194), (-.97, 1.192), (-.925, 1.186), (-.902, 1.172), (-.894, 1.150), (-.900, 1.135)]; d_ = [(-.902, 1.135), (-.886, 1.130), (-.880, 1.120), (-.880, 1.030), (-.888, 1.020), (-.905, 1.016)]; b_ = [(-.906, 1.016), (-.955, 1.006), (-.960, .985), (-.905, .975), (-.878, .962), (-.868, .935), (-.872, .86), (-.91, .80), (-1.02, .74), (-1.10, .60)]
    elif st == "bas": h_ = fond + [(-1.08, 1.198), (-1.00, 1.196), (-.95, 1.184), (-.922, 1.162), (-.915, 1.140), (-.925, 1.122)]; d_ = [(-.926, 1.122), (-.912, 1.112), (-.914, 1.090), (-.930, 1.064), (-.950, 1.050)]; b_ = [(-.951, 1.050), (-.940, 1.030), (-.955, .98), (-1.00, .90), (-1.06, .80), (-1.12, .60)]
    else: h_ = fond + [(-1.06, 1.186), (-.97, 1.184), (-.915, 1.176), (-.893, 1.162), (-.885, 1.145), (-.892, 1.128)]; d_ = [(-.893, 1.128), (-.886, 1.122), (-.884, 1.100), (-.892, 1.086), (-.915, 1.078)]; b_ = [(-.916, 1.078), (-.985, 1.064), (-1.00, 1.03), (-1.00, .92), (-1.03, .80), (-1.10, .60)]
    def tors(x, z, y): # la planche enveloppe les passagers, et s'incurve vers les portes
        if court and z < -1.04: z = -1.04 + (z + 1.04) * max(0., -1.04 - bord(x)) / .20
        k = lisse(-1.25, -.95, z); u = abs(x) / .86; cr = {"vague": .055, "droit": .018, "bas": .07, "mince": .03}[st]; return (x, y - .012 * u ** 4 * k + (.010 * cos(x * 3.6) - .006) * (k if st == "vague" else 0) * (y > 1.12), z + (cr * u ** 4 - (.016 * (1 - min(1, abs(x) / .3) ** 2) if st == "bas" else 0)) * k)
    for P, c, m in ((h_, cu, S.get("mh", CUIR)), (d_, dec, md), (b_, cb, CUIR)): a.nappe([[tors(x, z, y) for z, y in P] for x in X], c, m, ang=40)
    fil = lambda z, y, dy=.0015: a.ruban([np.array(tors(x, z, y)) + (0, dy, dy) for x in np.linspace(-.84, .84, 60)], (0, .8, .6), .0034, S["fil"]); fil(*h_[-5]); fil(b_[3][0] + .001, b_[3][1]); z, y = d_[-1]; a.tube([tors(x, z + .003, y - .001) for x in X[1:-1]], .0016, S["led"], LUM, 5); z, y = d_[1]; a.tube([tors(x, z + .001, y + .003) for x in X[1:-1]], .0016, jo, CHROME, 5)
    a.la((0, 1.194 if court else yc - .004, -1.085 if court else zc + .09), (-pi / 2, 0, 0)); a.plaque(rrect(.7 if court else 1.2, .028, .012), .003, "#1c1d1f", GRILLE); a.la(); a.la((0, 1.1965, -1.16), (-pi / 2, 0, 0)); a.plaque(rrect(.19, .085, .03), .004, "#4b4e53", GRILLE); a.la() # dégivrage, haut-parleur central
    for sg in (-1, 1): x = sg * (E["xb"] - .004); a.nappe([[(x, y, z) for z in np.linspace(zc - .10, E.get("z1", -.90) + .05, 4)] for y in (.50, .8, 1.05, yc + .02)], cb, PLAS); a.nappe([[(sg * u, yc + .004, z) for z in (zc - .08, -1.0, E.get("z1", -.90) + .03)] for u in (.82, abs(x))], cu, S.get("mh", CUIR))
    if "capot" in E: q = list(zip(E["cx"], E["capot"])); a.nappe([[(x, yc - .05, bord(x) - .002) for x, _ in q], [(x, mel(yc - .01, c[1], .15), min(bord(x) - .004, mel(bord(x), c[0], .2))) for x, c in q], [(x, c[1], c[0]) for x, c in q]], "#242528", PLAS)
    zf = d_[2][0] + .004; yf = (d_[1][1] + d_[-2][1]) / 2; zb = b_[3][0]
    # compteurs
    if S["cpt"] == "casque":
        P = [(-1.16, 1.180), (-1.06, 1.262), (-.98, 1.292), (-.915, 1.301), (-.886, 1.297), (-.876, 1.287), (-.884, 1.278), (-.94, 1.276), (-1.00, 1.268)]; a.nappe([[(x, y - .060 * (abs(x + .38) / .255) ** 4, z) for z, y in P] for x in np.linspace(-.635, -.125, 21)], cu, S.get("mh", CUIR), ang=50); a.ruban([(x, 1.3025 - .060 * (abs(x + .38) / .255) ** 4, -.915) for x in np.linspace(-.61, -.15, 30)], (0, 1, 0), .0034, S["fil"])
        for x in (-.632, -.128): a.boite((x, 1.205, -.965), (.014, .12, .17), cu, PLAS, .006, (.12, 0, 0))
        a.la((-.38, 1.226, -.945), (-.30, 0, 0)); a.plaque(rrect(.49, .116, .03), .01, "#202124", PLAS, .004); a.la((-.38, 1.226, -.9437), (-.30, 0, 0)); a.plaque(rrect(.47, .106, .02), .0005, "#000000", CPT, .0003); a.la()
    else: a.la((-.38, 1.222, -.925), (-.26, 0, 0)); a.plaque(rrect(.43, .135, .016), .016, "#161719", LAQUE, .004); a.la((-.38, 1.2224, -.9236), (-.26, 0, 0)); a.plaque(rrect(.41, .114, .010), .0005, "#000000", CPT, .0003); a.la(); a.galet((-.38, 1.145, -.985), (.16, .06, .05), .015, "#26282b", PLAS)
    # écrans
    e = S["ecran"]; yv = None
    if e == "large": a.la((.10, 1.212, -.895), (-.20, -.06, 0)); a.plaque(rrect(.405, .232, .014), .014, "#161719", LAQUE, .004); a.la(np.array((.10, 1.212, -.895)) + rot((-.20, -.06, 0)) @ np.array((0, 0, .0012)), (-.20, -.06, 0)); a.plaque(rrect(.388, .214, .009), .0005, "#000000", NAV, .0003); a.la(); a.galet((.10, 1.14, -.94), (.12, .07, .04), .012, "#26282b", PLAS)
    elif e == "double": a.la((.085, 1.212, -.912), (-.24, -.05, 0)); a.plaque(rrect(.46, .135, .016), .016, "#161719", LAQUE, .004); a.la(np.array((.085, 1.212, -.912)) + rot((-.24, -.05, 0)) @ np.array((0, 0, .0012)), (-.24, -.05, 0)); a.plaque(rrect(.44, .118, .010), .0005, "#000000", NAV, .0003); a.la(); a.galet((.085, 1.145, -.975), (.18, .06, .05), .015, "#26282b", PLAS)
    elif e == "triple": a.la((.08, 1.212, -.915), (-.24, -.03, 0)); a.plaque(rrect(.43, .135, .016), .016, "#161719", LAQUE, .004); a.la(np.array((.08, 1.212, -.915)) + rot((-.24, -.03, 0)) @ np.array((0, 0, .0012)), (-.24, -.03, 0)); a.plaque(rrect(.415, .118, .010), .0005, "#000000", NAV, .0003); a.la(); ecran(a, (.52, 1.205, -.925), .40, .114, -.22, "passager", S, -.05); a.galet((.3, 1.145, -.985), (.5, .05, .05), .015, "#26282b", PLAS)
    elif e == "portrait": ecran(a, (.03, 1.075, -.862), .215, .290, -.32, "portrait", S, -.08, .018); ecran(a, (.03, 1.243, -.945), .0, .0, 0, "media", S) if False else None
    elif e == "encastre": a.la((.06, 1.130, -.872), (-.16, 0, 0)); a.plaque(rrect(.335, .190, .016), .03, dec, md, .006); a.la((.06, 1.131, -.8705), (-.16, 0, 0)); a.plaque(rrect(.285, .160, .008), .001, "#000000", NAV, .0003); a.la(); [molette(a, (.06 + sg * .156, 1.085, -.874), .012, .020, S, pi / 2 - .16, repere=False) for sg in (-1, 1)]
    # aérateurs
    v = S["vent"]; bord_ = lambda x: .055 * (abs(x) / .86) ** 4 if st == "vague" else .018 * (abs(x) / .86) ** 4
    if v == "rect": [aerateur(a, x, yf, zf + bord_(x), S, l, .046) for x, l in ((-.72, .17), (.72, .17), (.43, .16))]; e not in ("portrait", "encastre") and aerateur(a, .09, yf, zf + .004, S, .30, .046)
    elif v == "bloc": [aerateur(a, x, yf + .004, zf + .006, S, .135, .088) for x in (-.73, .73)]; [aerateur(a, x, yf + .004, zf + .006, S, .13, .070) for x in ((.02, .17) if e != "encastre" else ())]; e == "encastre" and [aerateur(a, .06 + sg * .235, 1.085, zf + .006, S, .07, .13) for sg in (-1, 1)]
    elif v == "rond": [aerateur(a, x, yf + .002, zf + .010 + bord_(x), S, 0, r, rond=True) for x, r in ((-.73, .046), (.73, .046), *(((-.035, .038), (.06, .038), (.155, .038)) if e != "portrait" and e != "encastre" else ()), *(((.06 - .225, .040), (.06 + .225, .040)) if e == "encastre" else ()))]
    else: [aerateur(a, x, yf, zf + bord_(x), S, l, .020) for x, l in ((-.62, .34), (.10, .44), (.62, .36))]
    # commandes de climatisation et boutons
    yk = b_[2][1] - .030; zk = b_[3][0] + .012
    if S["clim"] == "barre": a.la((.06, yk, zk), (-.22, 0, 0)); a.plaque(rrect(.40, .050, .010), .012, "#141517", LAQUE, .003, face="clim", fc="#000000", fm=PANNEAU); a.la(); [molette(a, (.06 + sg * .225, yk, zk - .004), .019, .024, S, pi / 2 - .22) for sg in (-1, 1)]
    elif S["clim"] == "molettes": a.la((.06, yk - .02, zk - .006), (-.10, 0, 0)); a.plaque(rrect(.37, .095, .016), .014, dec, md, .004); a.la(); [molette(a, (.06 + k * .115, yk - .02, zk - .004), .030, .024, S, pi / 2 - .10) for k in (-1, 0, 1)]; [a.boite((.06 + k * .0575, yk - .02, zk - .002), (.020, .030, .008), "#1b1c1f", LAQUE, .003, (-.10, 0, 0)) for k in (-1, 1)]
    elif S["clim"] == "vieux": a.la((.06, 1.045, zf + .004)); a.plaque(rrect(.21, .062, .004), .02, "#3a3c40", PLAS, .003, face="radio", fc="#000000", fm=PANNEAU); a.la((.06, .945, zk + .004)); a.plaque(rrect(.25, .115, .010), .016, "#3a3c40", PLAS, .003, face="hvac", fc="#000000", fm=PANNEAU); a.la(); [molette(a, (.06 + k * .082, .948, zk + .004), .021, .022, S, pi / 2) for k in (-1, 0, 1)]
    # bouton de démarrage, boîte à gants, commandes de gauche, colonne et commodos
    a.la((-.165, 1.075 if st != "vague" else 1.000, zf if st != "vague" else zb + .002), (-.1, 0, 0)); a.tour([(0, 0)], jo, CHROME) if False else None; a.plaque([(.021 * cos(t), .021 * sin(t)) for t in np.linspace(0, 2 * pi, 24, endpoint=False)], .008, jo, CHROME, .003, face="start", fc="#000000", fm=PANNEAU); a.la()
    bg = [p for p in b_ if .80 <= p[1] <= b_[3][1] + .001]; Lx = np.linspace(.30, .78, 15); cont = [tors(.30, z + .002, y) for z, y in bg] + [tors(x, bg[-1][0] + .002, bg[-1][1]) for x in Lx] + [tors(.78, z + .002, y) for z, y in bg[::-1]] + [tors(x, bg[0][0] + .002, bg[0][1]) for x in Lx[::-1]]; a.tube(cont, .0022, "#101012", PLAS, 5, True); a.boite((.54, bg[0][1] - .018, bg[0][0] + .006), (.085, .016, .012), jo, CHROME, .004)
    a.la((-.70, b_[3][1] - .02, zb + .012 + bord_(.70)), (-.12, .1, 0)); a.plaque(rrect(.095, .042, .006), .008, "#1b1c1f", LAQUE, .003, face="vitres", fc="#000000", fm=PANNEAU); a.la()
    W = np.array((-.38, 1.170, -.70)); ax = rot((1.15, 0, 0)) @ np.array((0, 1., 0)); a.la(W - ax * .13, (1.15, 0, 0)); a.galet((0, 0, 0), (.105, .17, .095), .03, "#45484d", PLAS); a.la()
    for sg in (-1, 1): p = W - ax * .070 + np.array((sg * .045, 0, 0)); q = p + np.array((sg * .115, .018, .0)); a.tube([p, p * .5 + q * .5, q], [.008, .0075, .009], "#3b3e43", PLAS, 10); a.la(q, (0, 0, pi / 2)); a.tour([(.0105, -.016), (.0115, 0), (.0105, .016), (0, .017)], "#55595f", PLAS, 14); a.la()
    if S.get("poignee"): a.tube([(.47, 1.085, zf), (.475, 1.085, zf + .035), (.50, 1.085, zf + .045), (.74, 1.085, zf + .045), (.765, 1.085, zf + .035), (.77, 1.085, zf)], .012, S["cuir"], CUIR, 10); [a.la((x, 1.085, zf + .022), (pi / 2, 0, 0)) and a.tour([(.019, -.022), (.019, .004), (.014, .01), (0, .01)], jo, CHROME, 16) for x in (.475, .765)]; a.la()
# ------------------------------------------------------------------ console centrale
def console(a, S, E):
    k = S["console"]; c, dec, md, jo = S["bas"], S["decor"], S["mdecor"], S["jonc"]
    if k == "pont": # passerelle inclinée, vide dessous
        P = [(-1.00, 1.040), (-.93, 1.030), (-.80, .975), (-.62, .905), (-.45, .868), (-.20, .855)]; g = [[(u * w, y + dy, z) for u, dy in ((-1, -.045), (-1, -.008), (-.93, .004), (-.5, .008), (0, .009), (.5, .008), (.93, .004), (1, -.008), (1, -.045))] for (z, y), w in zip(P, (.105, .105, .108, .112, .115, .118))]; a.nappe(g, dec, md, ang=40); a.nappe([[(-w * .98, y - .043, z), (w * .98, y - .043, z)] for (z, y), w in zip(P, (.105, .105, .108, .112, .115, .118))], c, ALC)
        for sg in (-1, 1): a.tube([(sg * w * 1.01, y - .002, z) for (z, y), w in zip(P, (.105, .105, .108, .112, .115, .118))], .004, jo, CHROME, 8)
        a.galet((0, .70, -.10), (.235, .30, .62), .05, c, CUIR, 3); a.ruban([(-.085, .8515, z) for z in np.linspace(-.36, .16, 20)], (0, 1, 0), .0034, S["fil"]); a.ruban([(.085, .8515, z) for z in np.linspace(-.36, .16, 20)], (0, 1, 0), .0034, S["fil"]); pen = .36; o = np.array((0, .953, -.72))
        for i in range(5): q = o + np.array(((i - 2) * .036, .012 if False else .0, 0)); a.la(q, (pen, 0, 0)); a.boite((0, .012, 0), (.016, .020, .010), "#b9bfc6", METAL, .004, (.5 if i % 2 else -.3, 0, 0)); [a.boite((sg * .0125, .014, 0), (.003, .026, .020), jo, CHROME, .0012) for sg in (-1, 1)]; a.la()
        a.la((0, .897, -.565), (.18, 0, 0)); a.tour([(.036, 0), (.036, .006), (.030, .012), (.024, .012)], "#b01a12", PLAS, 28); a.tour([(.0235, .008), (.022, .014), (0, .014)], "#c9261a", LAQUE, 24); a.la()
        [a.la((u, .874, -.44), (.10, 0, 0)) and a.galet((0, .010, 0), (.034, .018, .040), .006, "#2a2c2f", LAQUE) for u in (-.07, -.023, .023, .07)]; a.la(); return
    yt = .905; larg = .24 if k != "basse" else .19; a.galet((0, .715, -.44), (larg, .37, 1.02), .035, c, CUIR, 3)
    for sg in (-1, 1): a.ruban([(sg * (larg / 2 + .0012), .872, z) for z in np.linspace(-.90, .02, 30)], (sg, 0, 0), .0034, S["fil"]); a.nappe([[(sg * (larg / 2 + .002), y, z) for y in (.60, .80)] for z in (-.9, .0)], c, CUIR) if False else None
    if k == "basse": # taxi, pick-up d'entrée : levier à soufflet
        a.la((0, .900, -.60)); a.plaque([(x, z) for x, z in rrect(.13, .16, .03)], .004, dec, md) if False else None; a.tour([(.060, 0), (.055, .012), (.046, .016), (.049, .026), (.038, .032), (.041, .042), (.028, .050), (.030, .058), (.012, .070)], "#2b2c2e", CAOU, 22); a.tube([(0, .06, 0), (0, .15, .012)], .0065, "#aab0b6", CHROME, 10); a.la((0, 1.052, -.586), (.1, 0, 0)); a.tour([(0, -.012), (.014, -.010), (.023, .012), (.024, .028), (.016, .044), (0, .048)], "#1d1e20", LAQUE, 20); a.la()
        a.tube([(.045, .905, -.10), (.045, .935, -.20), (.045, .975, -.34)], [.016, .015, .013], "#3b3e43", PLAS, 10); gobelet(a, (-.035, .902, -.42), S, .034); a.galet((0, .88, .04), (.17, .05, .26), .02, S["cuir"], S.get("mc", CUIR), 2); return
    a.la((0, yt + .006, -.60), (-pi / 2, 0, 0)); a.plaque(rrect(larg * .90, .60, .03), .012, dec, md, .004); a.la()
    if S.get("rails"):
        for sg in (-1, 1): a.tube([(sg * (larg / 2 + .004), .885, -.93), (sg * (larg / 2 + .012), .945, -.86), (sg * (larg / 2 + .012), .955, -.70), (sg * (larg / 2 + .010), .945, -.50), (sg * (larg / 2 + .004), .890, -.43)], .013, S["cuir"], CUIR, 10); [a.boite((sg * (larg / 2 + .005), .895, z), (.030, .04, .03), jo, METAL, .006) for z in (-.91, -.45)]
    else: [a.tube([(sg * larg * .46, yt + .010, z) for z in (-.89, -.6, -.31)], .004, jo, CHROME, 8) for sg in (-1, 1)]
    # recharge du téléphone, sélecteur, boutons, porte-gobelets
    a.la((0, yt + .0085, -.825), (-pi / 2, 0, 0)); a.plaque(rrect(larg * .72, .125, .014), .004, "#26282a", CAOU, .003); a.la(); [a.boite((0, yt + .010, -.865 + i * .016), (larg * .60, .002, .004), "#33363a", CAOU, .001) for i in range(6)]; a.la((.015, yt + .016, -.825), (0, .12, 0)); a.boite((0, 0, 0), (.072, .008, .112), "#0d0e10", LAQUE, .004); a.la()
    sel = S["selecteur"]; zs = -.635
    if sel == "aviation": a.la((-.04, yt + .008, zs)); a.tour([(.036, 0), (.033, .010), (.022, .016), (.018, .045)], jo, CHROME, 22); a.galet((0, .078, -.006), (.046, .060, .088), .02, S["cuir"], CUIR, 3); a.boite((0, .109, -.014), (.026, .006, .044), jo, CHROME, .003); a.boite((-.024, .082, -.02), (.004, .018, .026), jo, CHROME, .002); a.la()
    elif sel == "levier": a.la((-.04, yt + .008, zs)); a.galet((0, .004, 0), (.075, .012, .13), .006, "#17181a", LAQUE); a.tube([(0, .01, .01), (0, .05, .0), (0, .085, -.006)], [.017, .012, .014], jo, CHROME, 12); a.galet((0, .108, -.008), (.040, .046, .062), .018, S["cuir"], CUIR, 3); a.boite((0, .1315, -.008), (.022, .004, .036), jo, CHROME, .002); a.la()
    elif sel == "molette": molette(a, (-.04, yt + .008, zs), .032, .028, S, 0, "#9aa0a7")
    else: a.la((-.04, yt + .008, zs)); a.galet((0, .008, 0), (.05, .018, .085), .008, "#1a1b1d", LAQUE); a.galet((0, .026, -.008), (.036, .026, .046), .010, jo, METAL); a.la()
    a.la((.052, yt + .0095, zs), (-pi / 2, 0, 0)); a.plaque(rrect(.040, .125, .006), .004, "#101113", LAQUE, .002, face="prnd", fc="#000000", fm=PANNEAU); a.la(); a.la((0, yt + .0095, -.505), (-pi / 2, 0, 0)); a.plaque(rrect(larg * .78, .085, .010), .004, "#101113", LAQUE, .002, face="boutons", fc="#000000", fm=PANNEAU); a.la()
    if S["clim"] != "molettes": molette(a, (.0, yt + .010, -.505), .021, .018, S, 0, jo, False)
    [gobelet(a, (sg * .047, yt + .010, -.385), S) for sg in (-1, 1)]
    a.galet((0, .905, -.085), (larg * .96, .085, .40), .030, S["cuir"], S.get("mc", CUIR), 3, bomb=.008); [a.ruban([(sg * larg * .33, .9535, z) for z in np.linspace(-.25, .08, 20)], (0, 1, 0), .0034, S["fil"]) for sg in (-1, 1)]; a.boite((0, .935, -.283), (.05, .010, .008), jo, CHROME, .003)
    a.boite((0, .80, .085), (larg * .8, .11, .03), "#3a3c40", PLAS, .01); aerateur(a, 0, .835, .103, S, .15, .04); a.la((0, .765, .104)); a.plaque(rrect(.14, .05, .006), .004, "#101113", LAQUE, .002, face="vitres", fc="#000000", fm=PANNEAU); a.la() # aérateurs arrière
# ------------------------------------------------------------------ contre-portes
def contre_porte(a, S, sg, z0, z1, top, arriere=False, xb=.90, fond=.58, xh=None):
    """sg : côté ; z0 avant, z1 arrière ; top : hauteur du bas de vitre"""
    L = z1 - z0; c1, c2, dec, md, jo = S["haut"], S["centre"], S["decor"], S["mdecor"], S["jonc"]; bas = S["bas"]; rc = top - .165; Z = np.linspace(0, 1, 23)
    vag = lambda u: {"vague": .045 * sin(pi * (u * 1.1 + .1)), "droit": 0, "bas": .06 * u - .03, "mince": .02 * u}[S["bord"]]
    yac = min(.965, top - .16); bo = lambda u: lisse(.16, .36, u) * (1 - lisse(.84, .99, u))
    xh = xb if xh is None else xh
    def ligne(u): return [(x - (xb - xh) * lisse(top - .16, top - .01, y), y, k) for x, y, k in ligne_(u)]
    def ligne_(u): # (x, y, zone) du haut vers le bas
        v = vag(u); b = .062 * bo(u); y1 = max(yac + .050, top - .085 + v * .5); p = .012 * lisse(.25, .4, u) * (1 - lisse(.8, .95, u))
        return [(xb, top, 0), (xb - .035, top + .004, 0), (xb - .075, top - .004, 0), (xb - .098, top - .022, 0), (xb - .106, top - .050, 0), (xb - .104, y1 + .016, 1), (xb - .097, y1 + .008, 1), (xb - .103, y1 - .006, 1), (xb - .100, y1 - .028, 2), (xb - .090, (y1 + yac) / 2, 2), (xb - .094, yac + .020, 3), (xb - .110 - b * .8, yac + .006, 3), (xb - .118 - b, yac - .012, 3), (xb - .114 - b * .8, yac - .036, 3), (xb - .102, yac - .060, 4), (xb - .096, yac - .12, 4), (xb - .100 - p, (yac + fond) / 2 - .06, 4), (xb - .104 - p * 2.6, (yac + fond) / 2 - .09, 4), (xb - .098, fond + .07, 4), (xb - .080, fond, 4), (xb - .02, fond - .01, 4)]
    R = [ligne(u) for u in Z]; a.nappe([[(sg * x, y, z0 + L * u) for x, y, _ in r] for u, r in zip(Z, R)], [c1, dec, c2, S["cuir"], bas], [S.get("mh", CUIR), md, S.get("mc2", CUIR), S.get("mc", CUIR), PLAS], ang=45, cf=lambda i, j: R[0][j + 1][2])
    P = lambda u, j, dx=.0015: np.array((sg * (ligne(u)[j][0] - dx), ligne(u)[j][1], z0 + L * u)); a.ruban([P(u, 3, .001) + (0, .002, 0) for u in np.linspace(.03, .97, 40)], (-sg, .6, 0), .0034, S["fil"]); a.ruban([P(u, 11) + (0, .0015, 0) for u in np.linspace(.30, .86, 30)], (-sg * .3, 1, 0), .0034, S["fil"]); a.tube([P(u, 7, .001) for u in np.linspace(.04, .96, 24)], .0018, S["led"], LUM, 5); a.tube([P(u, 5, .0) for u in np.linspace(.03, .97, 24)], .0018, jo, CHROME, 5)
    u = .30 if not arriere else .25; p = P(u, 9); a.la(p + np.array((-sg * .002, .004, 0)), (0, -sg * pi / 2, 0)); a.plaque(rrect(.125, .046, .016), .006, "#17181a", LAQUE, .004); a.la(); a.galet(p + np.array((-sg * .012, .006, .004)), (.012, .020, .092), .005, jo, CHROME, 2) # poignée d'ouverture
    q0, q1 = P(.50, 9), P(.78, 9); a.tube([q0, q0 + np.array((-sg * .030, -.002, .012)), (q0 + q1) / 2 + np.array((-sg * .040, .002, 0)), q1 + np.array((-sg * .030, .002, -.012)), q1], .0095, jo if S["bord"] != "bas" else S["cuir"], CHROME if S["bord"] != "bas" else CUIR, 10)
    p = P(.44 if not arriere else .5, 12); a.la(p + np.array((sg * .030, .0165, 0)), (-pi / 2, 0, 0)); a.plaque(rrect(.050, .125 if not arriere else .06, .008), .006, "#17181a", LAQUE, .003); a.la(); [a.galet(p + np.array((sg * (.018 + .022 * (k % 2)), .021, -.030 + .040 * (k // 2))), (.014, .008, .026), .003, "#3f4247", PLAS, 1, (.18, 0, 0)) for k in range(4 if not arriere else 1)] # lève-vitres
    fh = (yac + fond) / 2 - .015; L > .5 and haut_parleur(a, (sg * (xb - .101), fh - .03, z0 + L * .20), min(.075, (yac - fond) * .26), -sg * pi / 2, S)
    if not arriere: haut_parleur(a, (sg * (xh - .112), top - .042, z0 + .055), .018, -sg * pi / 2, S)
# ------------------------------------------------------------------ plancher, pavillon, montants, ceintures
def enveloppe(a, S, E):
    mo = S["moquette"]; ci = S["ciel"]; zf = E["fin"]; xs = (-.84, -.80, -.30, -.16, -.115, -.05, .05, .115, .16, .30, .80, .84); tun = lambda x: .13 * (1 - lisse(.10, .22, abs(x))) if not E.get("plat") else 0
    Zs = [(-1.14, .78), (-1.10, .66), (-1.02, .545), (-.94, .51), (-.5, .50), (.20, .50), (.42, .50), (.62, .50), (min(1.0, zf - .1), .50), (min(1.25, zf), .50)]; a.nappe([[(x, y + tun(x) + (.10 if abs(x) > .82 else 0), z) for x in xs] for z, y in Zs], mo, MATEL, ang=40)
    for x in (-.44, .44): a.la((x, .512, -.66), (0, 0, 0)); a.galet((0, 0, 0), (.46, .012, .56), .005, S.get("tapis", "#2e2f33"), MATEL, 1); a.tube([(u, .006, v) for u, v in rrect(.46, .56, .03)], .005, S["fil"], PLAS, 5, True); a.la()
    for x, l, h in ((-.46, .075, .060), (-.325, .050, .125)): a.la((x, .665, -1.02), (.55, 0, 0)); a.boite((0, 0, 0), (l, h, .012), "#9aa0a6", METAL, .004); [a.boite((0, -h / 2 + h * (i + .5) / max(3, int(h / .018)), .008), (l * .78, .006, .006), "#222325", CAOU, .002) for i in range(max(3, int(h / .018)))]; a.la(); a.tube([(x, .68, -1.03), (x, .80, -1.10)], .007, "#2a2b2e", PLAS, 8)
    a.boite((-.66, .62, -1.02), (.075, .16, .012), "#5c6066", METAL, .004, (-.5, 0, 0)) # repose-pied
    for sg in (-1, 1): # seuils
        a.galet((sg * .845, .555, -.38), (.10, .11, 1.05), .02, S["bas"], PLAS, 2); a.la((sg * .842, .6115, -.38), (-pi / 2, 0, pi / 2)); a.plaque(rrect(.62, .040, .010), .003, "#aab0b6", METAL, .002); a.la(); E["portes"] > 2 and a.galet((sg * .845, .555, .62), (.10, .11, .85), .02, S["bas"], PLAS, 2)
    # pavillon bombé, toit vitré ou ciel cousu
    zt = E["z_t"]; yt = E["y_t"]; w = lambda z: E["wt"]; Zs = np.linspace(zt - .04, E["fin_t"], 12); Xs = np.linspace(-1, 1, 13); H = lambda u, k: yt + .045 - .050 * abs(u) ** 3 - E.get("chute", .05) * lisse(.55, 1, k); a.nappe([[(u * w(z), H(u, k / 11), z) for u in Xs] for k, z in enumerate(Zs)], ci, TISSU, ang=60)
    if S.get("toit_verre"): a.la((0, yt + .036, mel(zt, E["fin_t"], .42)), (pi / 2, 0, 0)); a.plaque(rrect(.86, (E["fin_t"] - zt) * .55, .05), .004, "#26303c", LAQUE, .006); a.la(); a.la((0, yt + .034, mel(zt, E["fin_t"], .42)), (pi / 2, 0, 0)); a.tube([(x, y, 0) for x, y in rrect(.88, (E["fin_t"] - zt) * .56, .05)], .008, ci, TISSU, 6, True); a.la()
    for sg in (-1, 1): a.la((sg * .33, yt + .012, zt + .030), (.20, 0, 0)); a.galet((0, 0, 0), (.36, .018, .15), .008, ci, TISSU, 2); a.la() # pare-soleil
    a.galet((0, yt + .018, zt + .05), (.17, .030, .15), .012, S["bas"] if S["bord"] == "bas" else ci, PLAS, 2); a.la((0, yt + .0015, zt + .055), (pi / 2, 0, 0)); a.plaque(rrect(.135, .10, .012), .003, "#2a2c2f", LAQUE, .002, face="plafond", fc="#000000", fm=PANNEAU); a.la()
    yr = yt - .085; zr = zt - .075; a.tube([(0, yt + .010, zt - .01), (0, yr + .03, zr + .01)], .010, "#2c2e31", PLAS, 8); a.la((0, yr, zr), (.15, .25, 0)); a.plaque(rrect(.245, .070, .024, 6), .030, "#26282b", PLAS, .008); a.la(np.array((0, yr, zr)) + rot((.15, .25, 0)) @ np.array((0, 0, .0012)), (.15, .25, 0)); a.plaque(rrect(.222, .054, .018, 6), .0006, "#000000", MIR, .0004); a.la() # rétroviseur
    for sg in (-1, 1):
        b = np.array((sg * (E.get("xh", E["xb"]) - .045), E["yc"] + .03, E["z_b"] - .10)); h = np.array((sg * w(0) * .985, yt - .005, zt - .05)); P = [b * (1 - k) + h * k + np.array((sg * .030 * sin(pi * k), .010 * sin(pi * k), 0)) for k in np.linspace(0, 1, 9)]; a.tube(P, [.050, .048, .045, .042, .040, .040, .040, .042, .046], S["montant"], TISSU if S["montant"] != "#2c2e31" else PLAS, 12, plat=.7); haut_parleur(a, P[1] + np.array((-sg * .034, 0, .03)), .020, -sg * pi / 2 * .55, S)
        a.tube([(sg * w(z) * .985, yt - .006 - (E.get("chute", .05) * lisse(.55, 1, k / 9)), z) for k, z in enumerate(np.linspace(zt - .05, E["fin_t"], 10))], .032, ci, TISSU, 10, plat=.8)
        for z in ((E["mil"] - .42,) if E["portes"] <= 2 else (E["mil"] - .38, E["mil"] + .42)) if sg > 0 or E["portes"] > 2 else (): x = sg * (w(z) * .95); a.tube([(x, yt - .020, z - .085), (x - sg * .030, yt - .052, z - .07), (x - sg * .034, yt - .056, z), (x - sg * .030, yt - .052, z + .07), (x, yt - .020, z + .085)], .010, ci, PLAS, 8) # poignées de maintien
        z = E["mil"] + .045; xb = E["xb"] - .03; P = [(sg * mel(xb, w(0) * .99, k ** 1.2), mel(.56, yt - .01, k), z + .02 * k) for k in np.linspace(0, 1, 10)]; a.nappe([[np.array(p) + np.array((-sg * dx, 0, dz)) for dx, dz in ((0, -.085), (.022, -.070), (.034, -.03), (.034, .03), (.022, .070), (0, .085))] for p in P], S["montant"] if S["montant"] != "#2c2e31" else "#2c2e31", PLAS, ang=60) # montant central
        k = .80; p = np.array((sg * (mel(xb, w(0) * .99, k ** 1.2) - .042), mel(.56, yt - .01, k), z)); a.boite(p, (.018, .09, .050), "#26282b", PLAS, .006); q = p + np.array((-sg * .012, -.02, -.01)); a.nappe([[q + np.array((0, 0, -.024)), q + np.array((0, 0, .024))], [(sg * (xb - .060), .62, z - .045), (sg * (xb - .060), .62, z + .003)]], "#2d2e31", TISSU) # ceinture
        if E["portes"] > 2: vb, vt = E.get("v_b", E["fin"]) + .10, E.get("v_t", E["fin_t"] - .2) + .08; P = [(sg * mel(E["xb"] - .03, w(0) * .97, k ** 1.2), mel(.80, yt - E.get("chute", .05), k), mel(vb, vt, k)) for k in np.linspace(0, 1, 8)]; a.nappe([[np.array(p) + np.array((-sg * dx, 0, dz)) for dx, dz in ((0, -.13), (.03, -.10), (.045, 0), (.03, .10), (0, .13))] for p in P], S["montant"], PLAS, ang=60)
def volant(S):
    a = Atelier(); D = S["volant"]; c, jo = S["haut"] if S.get("mc") != TISSU else "#45474b", S["jonc"]; mg = {"alc": ALC, "bois": CUIR}.get(S.get("jante"), CUIR); N = 72; R = .175
    def pt(t): x, z = R * sin(t), -R * cos(t); return np.array((x, 0, min(z, mel(z, .138, .88) if D == "d" and z > .138 else z)))
    th = np.linspace(0, 2 * pi, N, endpoint=False); ep = [.0165 * (1 + .18 * (exp(-((abs(atan2(sin(t), cos(t))) - 1.0) / .22) ** 2)) + (.05 if abs(sin(t)) > .8 else 0)) * (.82 if D == "fin" else 1) for t in th]
    g = []; P = [pt(t) for t in th]
    for i, t in enumerate(th): d = P[(i + 1) % N] - P[i - 1]; d /= np.linalg.norm(d); u = np.cross(d, (0, 1, 0)); g.append([P[i] + ep[i] * (u * cos(f) * 1.0 + np.array((0, 1, 0)) * sin(f) * 1.12) for f in np.linspace(0, 2 * pi, 12, endpoint=False)])
    def zone(i, j):
        t = atan2(sin(th[i] + pi / N), cos(th[i] + pi / N)); u = abs(t)
        if S.get("jante") == "bois" and (u < .62 or u > 2.35): return 1
        if D == "d" and u < .055: return 2
        return 3 if 1.15 < u < 2.0 else 0
    a.nappe(g, [c, S["decor"], S["accent"], c], [mg, BOIS if S.get("jante") == "bois" else CARB, CUIR, PERF if mg == CUIR and S.get("mc") != TISSU else mg], fu=True, fv=True, ang=70, cf=zone); a.tube([p + (0, -.012, 0) if False else p * (1 - .0155 / R) + np.array((0, .004, 0)) for p in P], .0011, S["fil"], PLAS, 4, True)
    # moyeu, coussin gonflable, branches
    w = {"rond": .062, "d": .056, "deux": .072, "fin": .070}[D]; cu = [(-w, -.040), (-w * .6, -.050), (0, -.053), (w * .6, -.050), (w, -.040), (w * 1.02, 0), (w * .80, .042), (w * .45, .058), (0, .062), (-w * .45, .058), (-w * .80, .042), (-w * 1.02, 0)]
    Q = [[(x * k, h, z * k) for x, z in cu] for k, h in ((.90, -.030), (1.02, -.014), (1.02, .004), (.96, .016), (.80, .024), (.5, .029), (.02, .031))]; a.nappe(Q, c if S.get("mc") != TISSU else "#3a3c40", CUIR if D != "fin" else PLAS, fv=True, ang=60); a.ruban([(x * .88, .0212, z * .88) for x, z in cu + cu[:1]], (0, 1, 0), .003, S["fil"]) if D != "fin" else None
    a.la((0, .0285, 0)); a.tour([(.0145, 0), (.0155, .003), (.0185, .003), (.0195, -.001)], jo, CHROME, 26); a.tour([(0, .0015), (.0145, .0015)], S["accent"], LAQUE, 20); a.la()
    def branche(P, l, e=.016): # P : points du moyeu à la jante
        P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); u = np.cross(d, (0, 1, 0)); n = len(P); a.nappe([[p + k * u_ * l_ + np.array((0, h, 0)) for k, h in ((-1, -e), (-1, 0), (-.8, .004), (.8, .004), (1, 0), (1, -e))] for p, u_, l_ in zip(P, u, np.linspace(l, l * .78, n))], "#33363a", PLAS, fv=True, ang=45); a.nappe([[p + k * u_ * l_ + np.array((0, h, 0)) for k, h in ((-.95, .0042), (-.80, .0062), (-.62, .0062), (-.5, .0042))] for p, u_, l_ in zip(P, u, np.linspace(l, l * .78, n))], jo, CHROME); a.nappe([[p + k * u_ * l_ + np.array((0, h, 0)) for k, h in ((.5, .0042), (.62, .0062), (.80, .0062), (.95, .0042))] for p, u_, l_ in zip(P, u, np.linspace(l, l * .78, n))], jo, CHROME)
    for sg in (-1, 1): branche([(sg * .050, .004, -.002), (sg * .085, .003, -.004), (sg * .125, .000, -.005), (sg * .165, -.002, -.004)], .024 if D != "fin" else .015); D != "fin" and (a.la((sg * .094, .0092, -.003), (-pi / 2, 0, 0)), a.plaque(rrect(.056, .034, .008), .006, "#141517", LAQUE, .002, face="vol_g" if sg < 0 else "vol_d", fc="#000000", fm=PANNEAU), a.la())
    if D in ("rond", "fin"): branche([(0, .004, .050), (0, .002, .09), (0, -.002, .165)], .020 if D == "rond" else .014)
    elif D == "d": [branche([(sg * .020, .004, .046), (sg * .030, .002, .085), (sg * .044, -.002, .136)], .011) for sg in (-1, 1)]
    if S.get("palettes", True) and D != "fin": [a.la((sg * .118, -.026, -.030), (-pi / 2 + .05, 0, 0)) and a.plaque([(sg * x, y) for x, y in ((0, -.045), (.030, -.040), (.040, .01), (.030, .062), (.012, .072), (0, .045))], .004, S["decor"] if S["mdecor"] == CARB else "#6c7177", S["mdecor"] if S["mdecor"] == CARB else METAL, .002) for sg in (-1, 1)]; a.la()
    return a

# ------------------------------------------------------------------ arrière : banquettes, coffre, salle du bus
def arriere(a, S, E):
    k = E["arr"]; Sb = dict(S, plis=S.get("plis", 5)); mo = S["moquette"]; top = E["yc"]
    if k in ("suv", "trois", "pickup", "berline", "taxi"):
        z = {"suv": .98, "trois": .86, "pickup": .58, "berline": .88, "taxi": .74}[k]; [siege(a, x, z, Sb, 0, True, l, .02) for x, l in ((-.44, .235), (.44, .235))]
        if k == "trois": [a.galet((.44 - .26 * 1 if sg < 0 else .44 + .26, .97, z - .16), (.05, .06, .34), .02, S["cuir"], CUIR) for sg in (-1, 1)]; [a.galet((sg * .18, .97, z - .16), (.05, .06, .34), .02, S["cuir"], CUIR) for sg in (-1, 1)]; [siege(a, x, 1.62, dict(Sb, plis=3), 0, True, .22, .05) for x in (-.33, .33)]
        else: siege(a, 0, z + .01, Sb, 0, True, .185, .03)
        if k in ("suv", "trois"): # coffre garni
            zc = z + .36 if k == "suv" else 1.95; zf = E["coffre"]; a.nappe([[(x, .80, v) for v in np.linspace(zc, zf, 4)] for x in (-.80, .80)], mo, MATEL); [a.nappe([[(sg * .80, y, v) for v in (.35, 1.0, zf)] for y in (.50, .8, top)], S["bas"], PLAS) for sg in (-1, 1)]; a.nappe([[(x, y, zf) for x in (-.80, .80)] for y in (.6, top)], S["bas"], PLAS); k == "suv" and a.galet((0, top - .03, (zc + zf) / 2 + .03), (1.5, .012, zf - zc - .05), .005, "#2c2d30", MATEL, 1)
        elif k in ("berline", "taxi"): zf = E["coffre"]; a.nappe([[(x, top - .025 + (.03 if v == zf else 0), v) for v in (z + .22, zf)] for x in (-.78, .78)], mo, MATEL); a.nappe([[(x, y, z + .24) for x in (-.80, .80)] for y in (.5, top - .02)], mo, MATEL); [a.galet((sg * .42, top - .015, z + .42), (.20, .018, .13), .006, "#3a3c40", GRILLE) for sg in (-1, 1)]; [a.nappe([[(sg * .80, y, v) for v in (.35, z + .24)] for y in (.50, top)], S["bas"], PLAS) for sg in (-1, 1)]
        else: zf = E["coffre"]; a.nappe([[(x, y, zf - .05 * (y < 1)) for x in np.linspace(-.80, .80, 5)] for y in (.5, .9, 1.0, top)], S["bas"], TISSU); [a.nappe([[(sg * .80, y, v) for v in (.1, zf)] for y in (.50, top)], S["bas"], PLAS) for sg in (-1, 1)]
    elif k == "deux": # hypercars : cloison, lunette du moteur, filets
        zf = E["coffre"]; a.nappe([[(x * (1 - .1 * (y > 1.2)), y, zf - .22 * lisse(1.3, .5, y)) for x in np.linspace(-.80, .80, 9)] for y in (.5, .8, 1.1, top - .05, top + .02)], S["bas"], S.get("mh", CUIR)); [a.galet((sg * .30, top - .17, zf - .06), (.30, .12, .03), .02, S["decor"], S["mdecor"]) for sg in (-1, 1)]; [a.nappe([[(sg * .64, y, v) for v in (.12, zf)] for y in (.50, top - .03)], S["bas"], CUIR) for sg in (-1, 1)]
    elif k == "cabine": # camion : couchette, rideaux, cloison
        zf = E["coffre"]; a.nappe([[(x, y, zf) for x in (-.84, .84)] for y in (.5, 1.95)], "#6a5a48", TISSU); a.galet((0, .80, zf - .10), (1.6, .16, .22), .05, S["cuir"], TISSU, 2); [a.nappe([[(sg * .83 + .015 * sin(u * 9), y, zf - .05 - .22 * u) for u in np.linspace(0, 1, 15)] for y in (1.0, 1.9)], "#7a2a24", TISSU) for sg in (-1, 1)]; a.galet((0, 1.86, E["z_t"] + .02), (1.5, .11, .16), .03, "#4a4c51", PLAS); [a.boite((x, 1.86, E["z_t"] + .102), (.42, .07, .004), "#26282b", TISSU, .002) for x in (-.5, 0, .5)]
    elif k == "bus": # rangées, barres, porte-bagages, montants et vitres
        zf = E["coffre"]; c, c2 = S["cuir"], S["centre"]
        for i in range(12):
            z = .55 + i * .74
            for x in (-.72, -.30, .36, .76):
                if x > 0 and i in (0, 5): continue
                a.galet((x, .86, z), (.39, .10, .40), .035, c, TISSU, 2); a.galet((x, 1.20, z + .215), (.39, .66, .085), .04, c2, TISSU, 2, (-.16, 0, 0)); a.galet((x, 1.20, z + .245), (.36, .60, .05), .02, "#55585d", PLAS, 1, (-.16, 0, 0))
            [a.tube([(u, .5, z + .1), (u, .82, z + .1)], .016, "#9aa0a6", METAL, 6) for u in (-.5, .56)]; i % 2 == 0 and [a.tube([(u, .5, z + .27), (u, 2.25, z + .27)], .016, "#c8a21e", METAL, 8) for u in (-.10, .15)]
        [a.tube([(u, 2.10, v) for v in np.linspace(.3, zf - .2, 6)], .015, "#c8a21e", METAL, 8) for u in (-.10, .15)]
        for sg in (-1, 1):
            a.nappe([[(sg * 1.10, y, v) for v in (-1.3, zf)] for y in (.48, .98)], S["bas"], PLAS); a.nappe([[(sg * 1.10, y, v) for v in (-1.3, zf)] for y in (2.12, 2.36)], S["ciel"], PLAS); [a.boite((sg * 1.095, 1.55, v), (.03, 1.2, .07), S["bas"], PLAS, .006) for v in np.arange(-.9, zf, 1.36)]
        a.nappe([[(x, .495, v) for v in (-1.3, zf)] for x in (-1.1, 1.1)], "#3a3b3e", CAOU); a.nappe([[(x, 2.36 + .05 * (1 - (x / 1.1) ** 2), v) for v in (-1.35, zf)] for x in np.linspace(-1.1, 1.1, 7)], S["ciel"], PLAS); a.nappe([[(x, y, zf) for x in (-1.1, 1.1)] for y in (.48, 2.4)], S["bas"], PLAS); [a.boite((x, 2.345, v), (.10, .012, 1.0), "#fff6e0", LUM, .004) for x in (-.55, .55) for v in np.arange(.4, zf - .5, 1.5)]; a.tube([(-.05, .5, .30), (-.05, 1.5, .30), (-1.08, 1.5, .30)], .016, "#9aa0a6", METAL, 8); a.nappe([[(x, y, .30) for x in (-1.08, -.05)] for y in (.5, 1.5)], "#3a3c40", PLAS)
def extras(a, S, E): # ce qui rend chaque voiture personnelle
    yt, zt = E["y_t"], E["z_t"]; x = S.get("extra", ())
    if "perles" in x: # couvre-siège en billes de bois
        for j in range(13):
            for i in range(9): t = .10 + j * .058; u = (i - 4) * .046; p = np.array((-.38 + u, .735 + .655 * t * cos(.25) + .078 * sin(.25), .01 + .655 * t * sin(.25) - .078 * cos(.25) - .012 * (1 - (u / .2) ** 2) + .010)); a.la(p); a.tour([(0, -.017), (.015, -.008), (.015, .008), (0, .017)], "#8a5a2e", BOIS, 6)
        a.la()
    if "franges" in x: # napperon brodé sur la planche de bord
        a.nappe([[(u, 1.200 - .004 * (v == -.95), v) for v in (-1.30, -1.1, -.95)] for u in np.linspace(.15, .78, 8)], "#8c2f2a", TISSU); [a.boite((u, 1.172, -.936), (.006, .045, .004), "#d8b24a", TISSU, .001) for u in np.linspace(.15, .78, 30)]
    if "pendentif" in x: a.tube([(0, yt - .10, zt - .05), (.006, yt - .20, zt - .05)], .0015, "#d8b24a", METAL, 4); a.la((.006, yt - .222, zt - .05)); [a.galet((0, -.016 * k, 0), (.030, .013, .006), .003, c, PLAS, 1) for k, c in enumerate(("#1f7a3a", "#e6b820", "#b3261e"))]; a.la()
    if "jauges" in x: a.la((.14, 1.15, -.885), (-.15, -.1, 0)); a.plaque(rrect(.44, .135, .012), .03, S["decor"], S["mdecor"], .004, face="jauges", fc="#000000", fm=ECRAN); a.la(); a.galet((.52, yt - .10, zt + .04), (.20, .055, .14), .01, "#26282b", PLAS); a.tube([(.45, yt - .12, zt + .1)] + [(.45 - .03 * k, yt - .2 - .05 * sin(k * .6) - .02 * k, zt + .1 + .012 * sin(k * 5)) for k in range(9)], .005, "#1a1b1d", CAOU, 6)
# ------------------------------------------------------------------ un style par véhicule
NOIR, GRIS, ALU, CARBONE = "#47494e", "#5b5e63", "#8f959b", "#2c3036"
BASE = dict(bord="vague", haut=NOIR, bas="#3f4146", decor=ALU, mdecor=METAL, jonc="#a9aeb4", led="#ffb060", accent="#8a3526", cuir="#6e5a45", centre="#7c6750", fil="#cfc4b2", cpt="ecran", ecran="double", vent="rect", clim="barre", console="haute", selecteur="aviation", volant="rond", moquette="#2f3034", tapis="#2a2b2e", ciel="#8d8880", montant="#7c7770", sport=0, plis=5)
STYLES = dict(
    t1=dict(bord="droit", haut="#4a4d49", bas="#43463f", cuir="#4f4136", centre="#6b5440", fil="#c8742a", ecran="large", vent="bloc", decor="#7d8280", poignee=True, rails=True, selecteur="aviation", led="#ff9a3a", clim="barre", plis=6, montant="#4a4b4d", ciel="#6c6a66"),
    t2=dict(bord="droit", haut="#494440", bas="#5e4a38", cuir="#7a5636", centre="#8a6540", fil="#e0d2b8", ecran="large", vent="bloc", decor="#8a8f92", poignee=True, rails=True, selecteur="aviation", led="#ffb060", plis=6, toit_verre=True, montant="#77726a"),
    x70=dict(haut="#45474b", bas="#5a4636", cuir="#5f4836", centre="#6f5742", decor="#5a3822", mdecor=BOIS, ecran="double", selecteur="levier", led="#ffc890", plis=4),
    x70plus=dict(haut="#434549", bas="#43292a", cuir="#54282a", centre="#6a3032", fil="#d8b0a0", decor=ALU, ecran="triple", selecteur="touches", led="#ff6a4a", toit_verre=True, losange=True, volant="d"),
    x90plus=dict(haut="#5a4e42", bas="#8c8272", cuir="#a0957f", centre="#aca18b", fil="#7c5a3a", decor="#6a452a", mdecor=BOIS, ecran="triple", vent="fente", selecteur="touches", led="#ffe0b0", losange=True, toit_verre=True, jante="bois", ecran_dos=True, moquette="#6b6253", tapis="#5f5648", ciel="#a09a8e", montant="#9a9488", mc2=CUIR),
    dashing=dict(bord="bas", haut="#404247", bas="#3a3c40", cuir="#3c3e43", centre="#8a7420", fil="#e8c020", accent="#e0b81a", decor=CARBONE, mdecor=CARB, ecran="portrait", vent="fente", selecteur="touches", led="#ffd23a", volant="d", sport=2, ciel="#333438", montant="#35363a", plis=5),
    s05=dict(haut="#45484e", bas="#6d7278", cuir="#7a7f85", centre="#868b91", fil="#3a7ac0", accent="#2a5a9a", ecran="large", vent="fente", selecteur="molette", led="#58b8ff", bord="mince", decor="#9aa0a6", mc2=TISSU, ciel="#9a9ca0", montant="#8d9094"),
    s06=dict(bord="vague", haut="#434549", bas="#6a3a1e", cuir="#8a4c26", centre="#96562e", fil="#f0e0c8", ecran="large", vent="rect", selecteur="levier", led="#ff8a3a", volant="d", sport=1, decor=CARBONE, mdecor=LAQUE, toit_verre=True),
    s07=dict(bord="mince", haut="#2f3a4c", bas="#a39a88", cuir="#a89e8c", centre="#b0a694", fil="#2f3a4c", ecran="triple", vent="fente", selecteur="touches", led="#a8d0ff", decor="#5f4a38", mdecor=BOIS, toit_verre=True, ecran_dos=True, moquette="#4c4a48", ciel="#a09a8e", montant="#9a9488", mc2=CUIR, plis=4),
    grandavenue=dict(bord="droit", haut="#46484d", bas="#4a4c51", cuir="#5a4a3a", centre="#6a5a48", fil="#c89a5a", ecran="encastre", vent="rond", clim="molettes", cpt="casque", console="haute", selecteur="levier", poignee=True, decor="#7b8084", led="#ffb060", tapis="#1f2022", plis=5, ciel="#85827c", montant="#4a4b4e"),
    x50=dict(bord="bas", haut="#424448", bas="#4a1f20", cuir="#424448", centre="#8c2a28", fil="#e04a3a", accent="#b02a22", ecran="double", vent="rond", selecteur="levier", volant="d", sport=1, led="#ff4a3a", decor=CARBONE, mdecor=CARB, ciel="#4a4b4e", montant="#45474a"),
    agou=dict(haut="#4a3c32", bas="#7c5a3e", cuir="#8a6444", centre="#96704e", fil="#e8dcc4", decor="#5e3820", mdecor=BOIS, ecran="double", vent="rond", selecteur="levier", led="#ffd090", plis=6, ciel="#958e82", montant="#8a8276"),
    fazao=dict(haut="#3c3a3a", bas="#9c9280", cuir="#aaa08c", centre="#b2a894", fil="#5a4632", decor="#4e2c1a", mdecor=BOIS, ecran="triple", vent="rond", selecteur="touches", led="#ffe6c0", losange=True, jante="bois", toit_verre=True, ecran_dos=True, moquette="#6e6658", tapis="#625a4c", ciel="#a8a294", montant="#a09a8c", mc2=CUIR),
    kara=dict(bord="bas", haut="#414347", bas="#3a3c40", cuir="#8a2622", centre="#962c26", fil="#e8e0d8", accent="#b02a22", decor=CARBONE, mdecor=CARB, ecran="double", vent="rond", selecteur="levier", volant="d", sport=1, led="#ff5a3a", cpt="casque", ciel="#3c3d41", montant="#3c3d41", plis=7),
    harmattan=dict(bord="bas", haut="#3a3b3f", mh=ALC, bas="#38393d", cuir="#3b3c40", mc=ALC, centre="#9a2018", mc2=ALC, fil="#e04030", accent="#c02a1a", decor=CARBONE, mdecor=CARB, ecran="aucun", vent="rond", clim="aucune", console="pont", volant="d", jante="alc", sport=2, led="#ff3a2a", ciel="#303135", montant="#2c2e31", moquette="#26272a", plis=6, cpt="casque"),
    keran=dict(bord="bas", haut="#3c3d41", mh=ALC, bas="#9a5424", cuir="#a85c26", centre="#b0642c", fil="#f0e6d4", accent="#d0701e", decor=CARBONE, mdecor=CARB, ecran="aucun", vent="fente", clim="aucune", console="pont", volant="d", sport=2, led="#ff9a3a", ciel="#36373b", montant="#2c2e31", moquette="#2a2b2e", losange=True, mc2=CUIR),
    oti=dict(bord="mince", haut="#8f9296", bas="#a5a7a8", cuir="#aaaaa6", centre="#b2b2ae", fil="#4aa0c0", accent="#2a8ab0", decor="#9aa0a4", ecran="large", vent="fente", clim="aucune", console="haute", selecteur="molette", volant="d", sport=2, led="#58e0ff", ciel="#9c9ea0", montant="#90939a" , moquette="#5c5e62", tapis="#505256", mc2=PERF, palettes=False, plis=4),
    taxi=dict(bord="droit", haut="#55524c", mh=PLAS, bas="#5f5b53", decor="#4a4843", mdecor=PLAS, jonc="#8a8c8e", cuir="#5a5650", mc=TISSU, centre="#6c6456", mc2=TISSU, fil="#8a8272", ecran="aucun", cpt="casque", vent="rect", clim="vieux", console="basse", volant="fin", led="#3a3833", palettes=False, extra=("perles", "franges", "pendentif"), ciel="#8d867a", montant="#77736a", moquette="#3c3a36", plis=4),
    bus=dict(bord="droit", haut="#4b4e53", mh=PLAS, bas="#5d6166", decor="#6c7076", mdecor=PLAS, cuir="#2f4a6a", mc=TISSU, centre="#3a5a80", mc2=TISSU, fil="#9aa4b0", ecran="aucun", cpt="casque", vent="rond", clim="molettes", console="aucune", volant="fin", led="#4a4d52", palettes=False, extra=("jauges", "pendentif"), ciel="#9a9c9e", montant="#6a6e73", plis=4),
    camion=dict(bord="droit", haut="#4a4846", mh=PLAS, bas="#56524c", decor="#5d5a55", mdecor=PLAS, cuir="#6a3a2a", mc=TISSU, centre="#7a4a34", mc2=TISSU, fil="#b8a890", ecran="aucun", cpt="casque", vent="rect", clim="molettes", console="basse", volant="fin", led="#4a4640", palettes=False, extra=("jauges", "pendentif", "franges"), ciel="#8a7c68", montant="#5f5a52", plis=4))
# portière : charnière z1, fin z2, bas, hauteur de ceinture, pied du montant (z, y), haut du montant (z, y) — en mètres, dans le repère de la voiture
PORTES = dict(t1=(-.87, .13, .575, 1.15, -.80, 1.20, -.44, 1.705), t2=(-.87, .13, .575, 1.15, -.80, 1.20, -.44, 1.705), x70=(-.875, .070, .415, 1.085, -.79, 1.11, -.26, 1.555), x70plus=(-.875, .070, .415, 1.085, -.79, 1.11, -.26, 1.58), x90plus=(-.925, .018, .415, 1.12, -.84, 1.14, -.315, 1.635), dashing=(-.86, .083, .415, 1.08, -.78, 1.10, -.25, 1.575), s05=(-.845, .142, .415, 1.06, -.72, 1.08, -.19, 1.515), s06=(-.86, .083, .415, 1.08, -.78, 1.10, -.25, 1.575), s07=(-.86, .083, .415, 1.10, -.78, 1.12, -.25, 1.575), x50=(-.845, .142, .415, 1.06, -.72, 1.08, -.19, 1.515), grandavenue=(-1.115, -.127, .570, 1.24, -.89, 1.26, -.47, 1.755), agou=(-.905, .0, .335, .955, -.74, .98, -.32, 1.36), fazao=(-1.015, -.08, .335, .99, -.79, 1.02, -.35, 1.385), kara=(-.92, .0, .325, .94, -.75, .965, -.32, 1.32), harmattan=(-.915, .345, .275, .76, -.71, .79, -.11, 1.06), keran=(-.915, .36, .275, .77, -.71, .80, -.09, 1.055), oti=(-.93, .385, .275, .78, -.72, .81, -.13, 1.085), taxi=(-.87, .075, .305, .925, -.80, .945, -.23, 1.385))
def environs(cle, F, hw):
    b = F["boite"]; vu = F.get("vue", [0, 0]); S3 = F.get("siege", [0, b[5] - 1.88 + vu[0], vu[1]]); l = F.get("large", b[3] / 1.169); h, dz = S3[1], S3[2]; E = dict(l=l, h=h, dz=dz, portes=4, chute=.05)
    if cle == "bus": E.update(zc=-1.50, yc=1.02, z_b=-1.45, z_t=-1.25, y_t=2.28, fin=.4, fin_t=-.2, mil=.3, wt=.98, xb=1.0, arr="bus", coffre=10.1, portes=0, fac=1.); return E
    if cle == "camion": E.update(zc=-1.45, yc=1.08, z_b=-1.35, z_t=-1.02, y_t=1.93, fin=.40, fin_t=.42, mil=.02, wt=.90, xb=.96, arr="cabine", coffre=.45, portes=2, fac=1., chute=0, haut=True); return E
    z1, z2, yb, ce, zp, yp, zt, yt = PORTES[cle]; hyper = F["genre"] in ("hypercar", "electrique"); sol = max(.50 + h, b[2] + .045); E["fac"] = min(1., (1.05 - (sol - h)) / .55)
    E.update(zc=zp - .17 - dz, yc=ce - h - .005, z_b=zp - dz, z_t=zt - dz + .01, y_t=yt - h + .030, mil=z2 - dz, wt=(hw(yt) - .045) / l, xh=min(.93, (hw(ce - .03) - .025) / l), xb=min(.93, (max(hw(ce - .03), hw(ce - .16)) - .045) / l), z1=z1 - dz, z2=z2 - dz)
    if hyper: E.update(portes=2, arr="deux", coffre=.50, fin=.30, fin_t=.50)
    elif F["genre"] == "pickup": E.update(arr="pickup", coffre=.98 - dz, v_b=.86 - dz, v_t=.80 - dz, fin=.9, fin_t=.88)
    elif F["genre"] == "berline": E.update(arr="berline", coffre=1.50, fin=.95, fin_t=1.05, chute=.10)
    elif cle == "taxi": E.update(arr="taxi", coffre=1.25, fin=.8, fin_t=.88, chute=.03, y_t=yt - h - .068)
    else: E.update(arr="trois" if cle == "x90plus" else "suv", coffre=1.90 if cle != "dashing" else 1.72, fin=1.1, fin_t=1.70 if cle != "dashing" else 1.35)
    return E
def lire_glb(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]; c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; return np.frombuffer(B, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    return j, acc
def largeur(cle): # demi-largeur de la carrosserie à une hauteur donnée, au milieu de la portière
    j, acc = lire_glb(os.path.join(G, "modeles", "voitures", cle + ".glb")); nd = [x for x in j["nodes"] if x["name"].startswith("Caisse")][0]; P = []
    for p in j["meshes"][nd["mesh"]]["primitives"]:
        if "material" in p and j["materials"][p["material"]]["name"] in ("peinture", "vitre", "toit", "plastique", "jaune", "vert", "blanc"): V = acc(p["attributes"]["POSITION"]); I = acc(p["indices"]).reshape(-1, 3); T = V[I]; P.append(T)
    T = np.concatenate(P); z0 = -.3 if cle == "taxi" else .15 if PORTES[cle][1] > .3 else -.15
    def hw(y, z0=z0, bas=0): # les triangles coupés par la droite (y, z0)
        m = -9.; A = T[(T[:, :, 1].min(1) <= y) & (T[:, :, 1].max(1) >= y) & (T[:, :, 2].min(1) <= z0) & (T[:, :, 2].max(1) >= z0) & (T[:, :, 0].mean(1) > .3)]
        for t in A:
            M = np.array([[t[1, 1] - t[0, 1], t[2, 1] - t[0, 1]], [t[1, 2] - t[0, 2], t[2, 2] - t[0, 2]]])
            if abs(np.linalg.det(M)) < 1e-9: continue
            u, v = np.linalg.solve(M, [y - t[0, 1], z0 - t[0, 2]])
            if u >= -.01 and v >= -.01 and u + v <= 1.01: m = max(m, t[0, 0] + u * (t[1, 0] - t[0, 0]) + v * (t[2, 0] - t[0, 0]))
        return m if m > 0 else hw(y - .02, z0, bas + 1) if bas < 5 else .8
    return hw
def chant(p, S, E, cle, hw):
    z1, z2, yb, ce = PORTES[cle][:4]; l, h, dz = E["l"], E["h"], E["dz"]; Y = np.linspace(yb + .012, ce - .012, 9); z = z2 - .006 - dz; can = lambda y: 1.05 - (1.05 - (y - h)) / E["fac"] if y - h < 1.05 else y - h
    ext = [-(hw(y, z2 - .02) - .006) / l for y in Y]; it = [-(E["xb"] - (.10 if can(y) < E["yc"] - .03 else .05)) for y in Y]; p.nappe([[(mel(a_, b_, u), can(y), z) for u in (0, .5, 1)] for a_, b_, y in zip(ext, it, Y)], "#26282c", PLAS); p.nappe([[(mel(a_, b_, u), can(y), z - .045 * u) for u in (0, 1)] for a_, b_, y in zip(ext, it, Y)], "#26282c", PLAS)
    p.tube([(mel(a_, b_, .62), can(y), z + .006) for a_, b_, y in zip(ext, it, Y)], .009, "#151618", CAOU, 6); k = 5; p.boite((mel(ext[k], it[k], .32), can(Y[k]), z + .004), (.045, .11, .012), "#a9afb5", METAL, .004); p.boite((mel(ext[k], it[k], .32), can(Y[k]), z + .010), (.016, .05, .008), "#131416", PLAS, .002)
    Zs = np.linspace(z1 - dz + .02, z, 5); p.nappe([[(x, can(yb + .010), v) for x in (-(hw(yb + .02, v + dz) - .01) / l, -(E["xb"] - .10))] for v in Zs], "#26282c", PLAS)
def releve(cle, E): # ce que montre la carrosserie : hauteur du capot au pied du pare-brise, fin des vitres latérales
    j, acc = lire_glb(os.path.join(G, "modeles", "voitures", cle + ".glb")); P, W = [], []; l, h, dz = E["l"], E["h"], E["dz"]
    for nd in j["nodes"]:
        if "mesh" in nd and nd["name"].startswith(("Caisse", "Porte")):
            for p in j["meshes"][nd["mesh"]]["primitives"]: (W if "material" in p and j["materials"][p["material"]]["name"] == "vitre" else P).append(acc(p["attributes"]["POSITION"])[acc(p["indices"]).reshape(-1, 3).astype(int)].astype(float))
    T = np.concatenate(P); T = T[(T[:, :, 2].max(1) > E["zc"] + dz - .75) & (T[:, :, 2].min(1) < E["zc"] + dz)]; E["cx"] = np.linspace(-.90, .90, 19); E["capot"] = []
    def dessus(x, z):
        m = -9.
        for t in T[(T[:, :, 0].min(1) <= x) & (T[:, :, 0].max(1) >= x) & (T[:, :, 2].min(1) <= z) & (T[:, :, 2].max(1) >= z)]:
            M = np.array([[t[1, 0] - t[0, 0], t[2, 0] - t[0, 0]], [t[1, 2] - t[0, 2], t[2, 2] - t[0, 2]]])
            if abs(np.linalg.det(M)) < 1e-9: continue
            u, v = np.linalg.solve(M, [x - t[0, 0], z - t[0, 2]])
            if u >= -.01 and v >= -.01 and u + v <= 1.01: m = max(m, t[0, 1] + u * (t[1, 1] - t[0, 1]) + v * (t[2, 1] - t[0, 1]))
        return m - h
    for x in E["cx"]:
        q = [(z, dessus(x * l, z + dz)) for z in np.arange(E["zc"] - .04, E["zc"] - .60, -.03)]; q = [v for v in q if E["yc"] - .16 < v[1] < E["yc"] + .16] or [(E["zc"] - .09, E["yc"] - .03)]; E["capot"].append((q[0][0] - .012, q[0][1] - .004))
    if E["portes"] > 2 and W and "v_b" not in E: # arrière des vitres de côté, en bas et en haut
        V = np.concatenate(W).reshape(-1, 3); V = V[np.abs(V[:, 0]) > .52]; ce, yt = PORTES[cle][3], PORTES[cle][7]; b = V[(V[:, 1] < ce + .10)][:, 2]; t = V[(V[:, 1] > yt - .16)][:, 2]
        if len(b) and len(t): E["v_b"], E["v_t"] = float(b.max()) - dz, float(t.max()) - dz
    return E
def rentrer(cle, V): # rien de l'habitacle ne dépasse de la carrosserie ni des vitres, à l'arrière
    j, acc = lire_glb(os.path.join(G, "modeles", "voitures", cle + ".glb")); P = []; pas = .03
    for nd in j["nodes"]:
        if "mesh" in nd and nd["name"].startswith(("Caisse", "Porte")):
            for p in j["meshes"][nd["mesh"]]["primitives"]: P.append(acc(p["attributes"]["POSITION"])[acc(p["indices"]).reshape(-1, 3).astype(int)].astype(float))
    T = np.concatenate(P); T = T[T[:, :, 2].max(1) > .1]; t = T; Q = []
    for _ in range(7): # on coupe les grandes faces jusqu'à la taille d'une case
        d = np.stack([np.linalg.norm(t[:, i] - t[:, (i + 1) % 3], axis=1) for i in range(3)], 1); g = d.max(1) > pas * .8; Q.append(t[~g].reshape(-1, 3)); t = t[g]; k = d[g].argmax(1); n = np.arange(len(t)); A, B, C = t[n, k], t[n, (k + 1) % 3], t[n, (k + 2) % 3]; M = (A + B) / 2; t = np.concatenate([np.stack([A, M, C], 1), np.stack([M, B, C], 1)])
    Q = np.concatenate(Q + [t.reshape(-1, 3)]); ij = lambda a, b: (np.clip((a / pas + 120).astype(int), 0, 239), np.clip((b / pas + 120).astype(int), 0, 239))
    X = np.full((240, 240), -9.); np.maximum.at(X, ij(Q[:, 1], Q[:, 2]), np.abs(Q[:, 0])); Y = np.full((240, 240), -9.); np.maximum.at(Y, ij(Q[:, 0], Q[:, 2]), Q[:, 1]); Z = np.full((240, 240), -9.); np.maximum.at(Z, ij(Q[:, 0], Q[:, 1]), Q[:, 2])
    V = V.copy(); ou = (V[:, 2] > .15) & (V[:, 1] > .45); tot = 0
    for m, i, a, b in ((Z, 2, 0, 1), (X, 0, 1, 2), (Y, 1, 0, 2)):
        b_ = m[ij(V[:, a], V[:, b])]; v = np.abs(V[:, i]) if i == 0 else V[:, i]; f = ou & (b_ > (.55 if i == 0 else .9 if i == 1 else 1.0)) & (v > b_ - .022); tot += f.sum(); V[f, i] = (np.sign(V[f, i]) if i == 0 else 1) * (b_[f] - .022)
    return V, tot
def construire(cle):
    F = {f["cle"]: f for f in json.load(open(os.path.join(G, "donnees", "voitures.json")))}[cle]; S = {**BASE, **STYLES[cle]}; E = environs(cle, F, largeur(cle) if cle in PORTES else None); cle in PORTES and releve(cle, E); a = Atelier(); p = Atelier(); oe = (-.15, 1.50, .05); sp = S["sport"]
    planche(a, S, E); S["console"] != "aucune" and console(a, S, E); [siege(a, x, 0., S, sp) for x in ((-.38, .38) if cle != "bus" else (-.38,))]; enveloppe(a, S, E) if cle != "bus" else None; arriere(a, S, E); extras(a, S, E)
    if cle in PORTES:
        t = E["yc"] - .004; contre_porte(a, S, 1, E["z1"] + .02, E["z2"] - .03, t, xb=E["xb"], xh=E["xh"]); contre_porte(p, S, -1, E["z1"] + .02, E["z2"] - .03, t, xb=E["xb"], xh=E["xh"]); chant(p, S, E, cle, largeur(cle))
        if E["portes"] > 2: [contre_porte(a, S, sg, E["z2"] + .06, min(E["z2"] + .88, E["coffre"] - .1), t, True, xb=E["xb"], xh=E["xh"]) for sg in (-1, 1)]
    elif cle == "camion": [contre_porte(a, S, sg, -1.05, -.05, 1.10, xb=.93) for sg in (-1, 1)]
    f = lambda V: np.c_[V[:, 0] * E["l"], np.where(V[:, 1] < 1.05, 1.05 - (1.05 - V[:, 1]) * E["fac"], V[:, 1]) + E["h"], V[:, 2] + E["dz"]]
    L = dict(Habitacle=a.orienter(oe).maille(f), Volant=volant(S).orienter((0, 3, 0)).maille()); p.P and L.update(Porte=p.orienter(oe).maille(f)); nb = 0
    if cle in PORTES: V, nb = rentrer(cle, L["Habitacle"][0]); L["Habitacle"] = (V.astype(L["Habitacle"][0].dtype),) + tuple(L["Habitacle"][1:])
    q = [k for k in L if k != "Volant"]; L.update(zip(q, ombrer([L[k] for k in q]))); ecrire(os.path.join(DEST, cle + ".glb"), L); print("%-12s rentrés %d, %6d faces, %6d sommets, %4d ko" % (cle, nb, sum(len(m[4]) // 3 for m in L.values()), sum(len(m[0]) for m in L.values()), os.path.getsize(os.path.join(DEST, cle + ".glb")) // 1024), {k: round(v, 3) for k, v in E.items() if k in ("wt", "xb", "h", "v_b", "v_t")}, flush=True)
if __name__ == "__main__":
    A = sys.argv[1:]
    if A == ["planche"] or not A: import habitacles_ecrans
    if A != ["planche"]:
        from multiprocessing import Pool
        with Pool(4) as P: P.map(construire, A or list(STYLES), 1)
        import re; ch = os.path.join(G, "donnees", "voitures.json"); t = open(ch).read()
        for c, q in PORTES.items(): x = largeur(c)(q[3] - .15) - .03; t = re.sub(r'("cle": "%s")(, "porte": \[[^\]]*\])?' % c, r'\1, "porte": [%.3f, %.3f, %.3f]' % (-x, q[3] - .25, q[0]), t)
        json.loads(t); open(ch, "w").write(t)
