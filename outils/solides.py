# Obstacles fidèles aux modèles : chaque bâtiment du kit est coupé à hauteur de voiture et de piéton, ce qu'on peut vraiment atteindre reste libre
# (auvents, parvis, porches, marches, arcades), et le reste devient quelques boîtes. Écrit donnees/solides.json, lu par quartier.gd.
# Usage : python outils/solides.py              (après toute modification d'un modèle du kit)
import json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); G = os.path.join(ICI, "..", "godot"); KIT = os.path.join(G, "modeles", "kit")
import ast
src = open(os.path.join(ICI, "grandir.py"), encoding="utf8").read(); arbre = ast.parse(src); import struct, math, zlib
T = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}; C = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
exec(compile(ast.Module([n for n in arbre.body if isinstance(n, ast.FunctionDef) and n.name == "lire"], []), "grandir", "exec"))
PAS = .25
LIBRES = ("herbe", "haie", "pirogue", "cable", "lampe", "feu", "poteau", "manguier", "flamboyant", "cocotier", "palmier", "v", "p", "o", "g", "av", "t", "c", "ballon", "moto") # gérés à part
def coupes(P, I, hauteurs): # segments (x0, z0, x1, z1) des triangles coupés par des plans horizontaux
    S, Y = [], []; t = P[I]
    for h in hauteurs:
        d = t[:, :, 1] - h; m = (d.max(1) > 0) & (d.min(1) < 0); q, d = t[m], d[m]
        if not len(q): continue
        pts = np.full((len(q), 3, 2), np.nan)
        for i in range(3):
            j = (i + 1) % 3; c = (d[:, i] > 0) != (d[:, j] > 0); u = d[c, i] / (d[c, i] - d[c, j]); pts[c, i] = q[c][:, i][:, [0, 2]] * (1 - u[:, None]) + q[c][:, j][:, [0, 2]] * u[:, None]
        ok = ~np.isnan(pts[:, :, 0]); deux = ok.sum(1) == 2; pts, ok = pts[deux], ok[deux]; S.append(pts[ok].reshape(-1, 4)); Y.append(np.full(len(S[-1]), h))
    return (np.concatenate(S), np.concatenate(Y)) if S else (np.zeros((0, 4)), np.zeros(0))
def points(S, Y, pas=.08):
    n = np.maximum(2, np.ceil(np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]) / pas).astype(int) + 1); i = np.repeat(np.arange(len(S)), n); k = np.concatenate([np.linspace(0, 1, v) for v in n]) if len(n) else np.zeros(0)
    return S[i, 0] * (1 - k) + S[i, 2] * k, S[i, 1] * (1 - k) + S[i, 3] * k, Y[i]
def voisins(M): Z = np.pad(M, 1); return Z[1:-1, 1:-1] | Z[:-2, 1:-1] | Z[2:, 1:-1] | Z[1:-1, :-2] | Z[1:-1, 2:]
def dilate(M, n):
    for _ in range(n): Z = np.pad(M, 1); M = np.logical_or.reduce([Z[1 + a:Z.shape[0] - 1 + a, 1 + b:Z.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    return M
def rectangles(M, limite, part=.985): # le plus grand rectangle, encore et encore
    R, tot, M = [], M.sum(), M.copy(); reste = tot
    while reste > tot * (1 - part) and len(R) < limite and reste:
        h = np.zeros(M.shape[1], int); best = (0,)
        for y in range(M.shape[0]):
            h = np.where(M[y], h + 1, 0); pile = []
            for x in range(M.shape[1] + 1):
                v = h[x] if x < M.shape[1] else 0; d = x
                while pile and pile[-1][1] >= v:
                    d, w = pile.pop(); a = w * (x - d)
                    if a > best[0]: best = (a, d, y - w + 1, x, y + 1)
                if v: pile.append((d, v))
        a, x0, y0, x1, y1 = best; M[y0:y1, x0:x1] = False; reste -= a; R.append((x0, y0, x1, y1))
    return R
def solides(nom, limite=26, bas=.45, haut=2.3):
    _, A, I = lire(os.path.join(KIT, nom + ".glb")); P = A["POSITION"].astype(float)
    S, Y = coupes(P, I, np.arange(bas, haut, .23)); 
    if not len(S): return []
    x, z, y = points(S, Y); x0, z0 = x.min() - 1.5, z.min() - 1.5; nx, nz = int((x.max() + 1.5 - x0) / PAS) + 2, int((z.max() + 1.5 - z0) / PAS) + 2
    mur = np.zeros((nz, nx), bool); mur[((z - z0) / PAS).astype(int), ((x - x0) / PAS).astype(int)] = True
    libre = ~dilate(mur, 1); dehors = np.zeros_like(libre); dehors[0] = dehors[-1] = True; dehors[:, 0] = dehors[:, -1] = True; dehors &= libre # un passant de 50 cm de large fait le tour
    while True:
        n = voisins(dehors) & libre
        if (n == dehors).all(): break
        dehors = n
    plein = ~dilate(dehors, 1) | mur; R = rectangles(plein, limite); ymax = P[:, 1].max(); D = []
    S2, Y2 = coupes(P, I, np.arange(2.5, min(ymax, 40), 1.2)) if ymax > 2.6 else (S[:0], Y[:0]); X2, Z2, H2 = points(S2, Y2, .2); X2, Z2, H2 = np.concatenate([X2, x]), np.concatenate([Z2, z]), np.concatenate([H2, y])
    for a, b, c, d in R:
        q = (X2 > x0 + a * PAS - .05) & (X2 < x0 + c * PAS + .05) & (Z2 > z0 + b * PAS - .05) & (Z2 < z0 + d * PAS + .05); h = float(H2[q].max()) + .25 if q.any() else 1.
        D.append([round(v, 2) for v in (x0 + a * PAS, z0 + b * PAS, x0 + c * PAS, z0 + d * PAS, min(h, ymax))])
    return D
if __name__ == "__main__":
    F = json.load(open(os.path.join(G, "donnees", "lieux.json"))); INT = json.load(open(os.path.join(G, "donnees", "interieurs.json"))); D = {}; seuls = sys.argv[1:]; ch = os.path.join(G, "donnees", "solides.json")
    if seuls and os.path.exists(ch): D = json.load(open(ch))
    for k in F:
        if ":" in k or k in INT or k.split("_")[0] in LIBRES or seuls and k not in seuls: continue
        D[k] = solides(k)
    json.dump(D, open(ch, "w"), separators=(",", ":"))
    for k, v in D.items():
        f = F[k]; s = sum((r[2] - r[0]) * (r[3] - r[1]) for r in v); b = (f[2] - f[0]) * (f[3] - f[1]); print("%-18s %2d boîtes, %4d m² sur %4d (%d %%)" % (k, len(v), s, b, 100 * s / max(b, 1)))
