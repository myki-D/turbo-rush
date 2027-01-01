# Monuments : pierre propre à eux, arêtes affinées et ombres douces dans les creux, calculées une fois pour toutes dans les couleurs des sommets.
# Usage : python outils/ombrer.py   (après grandir.py ; Blender en module bpy pour les rayons ; appliqué une seule fois, marque asset.extras.ombre)
import os, sys, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils.bvhtree import BVHTree
from grandir import lire, ecrire
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "modeles", "kit")
FAIRE = {"colombe": .0, "lions": .0, "independance": 1.9, "cathedrale": 2.8, "mosquee": 1.9, "palais": 3.2} # longueur des côtés au-delà de laquelle un triangle est coupé
def affiner(A, I, L): # coupe les longs côtés en deux, pareil des deux côtés d'une arête : pas de fente
    for _ in range(6):
        P = A["POSITION"]; E = np.sort(I[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1); long = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) > L
        if not long.any(): break
        u, inv = np.unique(E[long], axis=0, return_inverse=True); n = len(P); mil = np.full(len(E), -1); mil[long] = n + inv.ravel(); mil = mil.reshape(-1, 3)
        for k, v in A.items():
            m = (v[u[:, 0]].astype(float) + v[u[:, 1]].astype(float)) / 2
            if k == "NORMAL": m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
            A[k] = np.r_[v, (m.round() if v.dtype.kind == "u" else m).astype(v.dtype)]
        J = []
        for t, (a, b, c) in zip(I, mil):
            x, y, z = t; q = [x] + [a] * (a >= 0) + [y] + [b] * (b >= 0) + [z] + [c] * (c >= 0)
            if len(q) == 6: J += [(x, a, c), (a, y, b), (c, b, z), (a, b, c)]
            elif len(q) == 3: J.append((x, y, z))
            else:
                k = next(i for i, e in enumerate(q) if e >= n); q = q[k:] + q[:k]; J += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
        I = np.array(J)
    return A, I
def ombres(P, N, I, portee, rayons=72):
    T = P[I]; ok = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-7; b = BVHTree.FromPolygons(P.tolist(), I[ok].tolist()); g = math.pi * (3 - 5 ** .5)
    z = np.sqrt((np.arange(rayons) + .5) / rayons); r = np.sqrt(1 - z * z); D = np.c_[r * np.cos(g * np.arange(rayons)), r * np.sin(g * np.arange(rayons)), z]; out = {}; a = np.ones(len(P))
    for i, (p, n) in enumerate(zip(P, N)):
        k = tuple(np.round(np.r_[p * 100, n * 8]).astype(int))
        if k not in out:
            t = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); t /= np.linalg.norm(t); s = np.cross(n, t); o = p + n * .03; v = 0.
            for d in D[:, :1] * t + D[:, 1:2] * s + D[:, 2:] * n:
                h = b.ray_cast(o.tolist(), d.tolist(), portee)
                if h[0] is not None: v += 1 - (h[3] / portee) ** .7
            out[k] = 1 - v / rayons
        a[i] = out[k]
    return a
for nom in (sys.argv[1:] or FAIRE):
    f = f"{KIT}/{nom}.glb"; j, A, I = lire(f); x = j["asset"].setdefault("extras", {})
    if x.get("ombre"): print(nom, "déjà fait"); continue
    u = A["TEXCOORD_1"][:, 0]; k = np.floor(u * 32); sculpte = k == 13; mur = np.isin(k, [1, 2, 7]) if nom not in ("colombe", "lions") else k == 7
    u[sculpte] += 14 / 32; u[mur] += (26 - k[mur]) / 32 # 27 : pierre sculptée, 26 : murs en pierre de taille
    if FAIRE[nom] > 0: A, I = affiner(A, I, FAIRE[nom])
    P = A["POSITION"].astype(float); N = A["NORMAL"].astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); H = np.ptp(P[:, 1]); a = np.clip(ombres(P, N, I, min(6., H * .18)), 0, 1)
    C = A["COLOR_0"]; lum = np.isin(np.floor(A["TEXCOORD_1"][:, 0] * 32), [3, 12, 17, 20, 21]); f_ = np.where(lum, 1, .22 + .78 * a ** 1.25)[:, None]; C[:, :3] = (C[:, :3] * f_).round().astype(C.dtype) if C.dtype.kind == "u" else C[:, :3] * f_
    x["ombre"] = 1; ecrire(f, j, A, I); print(nom, len(P), "sommets", len(I), "triangles, ombre moyenne %.2f" % a.mean(), flush=True)
