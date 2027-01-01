# Contrôle : dans les lieux où l'on entre, chaque obstacle doit correspondre à quelque chose de visible. Usage : python outils/murs_vus.py [lieux]
import sys, json, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import solides as S
T = json.load(open(os.path.join(S.G, "donnees", "interieurs.json")))
for nom in sys.argv[1:] or T:
    X, Z, Y = [], [], []
    for pre in ("", "i_"):
        f = os.path.join(S.KIT, pre + nom + ".glb")
        if os.path.exists(f):
            _, A, I = S.lire(f); P = A["POSITION"].astype(float); q, y = S.coupes(P, I, np.arange(.1, 16 if nom not in ("villa",) else 9, .25)); x, z, y = S.points(q, y, .12); X.append(x); Z.append(z); Y.append(y)
    C = set(map(tuple, np.stack([np.concatenate(v) // .3 for v in (X, Y, Z)], 1).astype(int))); n = 0
    vu = lambda x, y, z: any((int(x // .3) + a, int(y // .3) + b, int(z // .3) + c) in C for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1))
    for m in T[nom]["murs"]:
        if m[6] == 1 or m[4] - m[1] < .3 : continue
        xs, zs = np.arange(m[0], m[3] + .01, max(.3, (m[3] - m[0]) / 12)), np.arange(m[2], m[5] + .01, max(.3, (m[5] - m[2]) / 12)); y = (m[1] + min(m[4], m[1] + 1.6)) / 2; B = [(x, z) for x in xs for z in (m[2], m[5])] + [(x, z) for z in zs for x in (m[0], m[3])]; r = np.mean([vu(x, y, z) for x, z in B])
        if r < .55: n += 1; print("  %-16s obstacle %s : %d %% visible" % (nom, [round(v, 1) for v in m[:6]], r * 100))
    print(nom, len(T[nom]["murs"]), "obstacles,", n, "douteux", flush=True)
