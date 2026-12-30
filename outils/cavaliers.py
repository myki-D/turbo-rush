# Conducteurs et passagers de zem : corps MakeHuman (CC0) de gens.py, assis sur la moto. python outils/cavaliers.py <dossier makehuman/data> -> outils/cavaliers.npz
import os, sys, math, numpy as np
def descendre(cout, q, pas=12.):
    q = np.array(q, float); m = cout(q)
    while pas > .02:
        mieux = False
        for i in range(len(q)):
            for d in (pas, -pas):
                r = q.copy(); r[i] += d; c = cout(r)
                if c < m: q, m, mieux = r, c, True
        if not mieux: pas *= .6
    return q, m
ICI = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(ICI, "gens.py"), encoding="utf-8").read(); src = src[:src.index("MODELES = {")]
for a, b in (("k = z if lod else a", "k = z if lod else a * .42"), ("- 1.5))", "- 1.5 + p.get('j', 0)))"), ("(jb < jambe)", "(jb < jambe)")): assert a in src; src = src.replace(a, b)
exec(src); vb = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]]) # corps (gauche, haut, avant) -> Blender (droite, avant, haut)
def assoir(o, siege, main, pied, tronc, tete):
    trouve = {}
    def poses_(J, V, W): # cherche les angles qui posent les mains et les pieds au bon endroit
        def faire(q): p = pose(hG=q[0], hD=q[0], gG=q[1], gD=q[1], bG=q[3], bD=q[3], eG=q[4], eD=q[4], oG=q[5], oD=q[5], tronc=tronc, tete=tete, racine=-6, cG=q[6], cD=q[6]); p["j"] = q[2]; return matrices(p, J, None)
        def bout(M, i): x = (M[i] @ np.append(J[i], 1))[:3] - J[0]; return vb @ x + siege
        def cout(q): M = faire(q); return np.sum((np.abs(bout(M, 8)) * [1, np.sign(bout(M, 8)[1] or 1), 1] - main) ** 2) + np.sum((np.abs(bout(M, 14)) * [1, np.sign(bout(M, 14)[1] or 1), 1] - pied) ** 2) + 2e-7 * np.sum((np.array(q) - q0) ** 2)
        q0 = np.array([72, 80, 12, 45, 30, 14, 5.]); x, m = descendre(cout, q0); print([round(v, 1) for v in x], "écart %.3f m" % math.sqrt(max(0, m))); trouve["M"] = faire(x); trouve["J"] = J; return np.zeros((1, 16, 3, 4))
    globals()["poses"] = poses_; niv, _, ht = fabrique(**o); v, n, c, w, f = niv[0]; w = w / w.sum(1, keepdims=True); M = np.array(trouve["M"]); J = trouve["J"]
    X = np.einsum("nb,bij,nj->ni", w, M, np.c_[v, np.ones(len(v))])[:, :3] - J[0]; X = X @ vb.T + siege; t = (M[3] @ np.array([0, ht - .10, J[3][2] + .035, 1]))[:3] - J[0]
    return dict(v=X.astype("f4"), f=f.astype("i4"), c=c.astype("f4"), t=(vb @ t + siege).astype("f4"))
S = {}
for nom, o, a in (("pilote", dict(genre="male"), ([0, -.20, .93], [.30, .27, 1.09], [.17, .06, .40], 13, -8)), ("pilote2", dict(genre="male", manche=.95, chaussure="#15110f"), ([0, -.12, .93], [.30, .27, 1.09], [.17, .08, .40], 9, -5)), ("passager", dict(genre="male", manche=.4), ([0, -.55, .97], [.15, -.20, 1.10], [.18, -.33, .44], 4, -3)), ("passagere", dict(genre="female", manche=.28, chignon=False, chaussure="#d8d4cc"), ([0, -.55, .97], [.14, -.22, 1.09], [.18, -.33, .44], 5, -4))):
    for k, x in assoir(o, *map(np.array, a[:3]), *a[3:]).items(): S[f"{nom}_{k}"] = x
    print(nom, len(S[nom + "_f"]), "faces", S[nom + "_t"])
np.savez_compressed(os.path.join(ICI, "cavaliers.npz"), **S)
