# Découpe la portière du conducteur dans chaque carrosserie (nœud « Porte_G »), donne une épaisseur aux bords
# et retire ce qui remplissait l'habitacle : on voit enfin le vrai intérieur. À relancer après tout nouvel export de voiture.
#   python3 outils/portieres.py [clés…]
import sys, os, json, struct, numpy as np
from habitacles import G, PORTES, environs, largeur, lire_glb, lisse
def contour(cle): z1, z2, yb, ce, zp, yp, zt, yt = PORTES[cle]; return np.array([(z1, yb), (z2, yb), (z2, yt), (zt, yt), (zp, yp), (z1, min(ce, yp - .02))])
def plans(P): # demi-plans intérieurs (normale, constante) du contour convexe, dans le plan (z, y)
    c = P.mean(0); L = []
    for a, b in zip(P, np.roll(P, -1, 0)): n = np.array((-(b - a)[1], (b - a)[0])); n /= np.linalg.norm(n); n *= np.sign(n.dot(c - a)) or 1; L.append((n, n.dot(a)))
    return L
def composantes(V, I): # pièces d'un seul tenant
    _, q = np.unique(np.round(V * 2000).astype(np.int64), axis=0, return_inverse=True); q = q.reshape(-1)[I]; p = np.arange(q.max() + 1)
    while True:
        m = p[q].min(1); n = p.copy(); [np.minimum.at(n, q[:, k], m) for k in range(3)]; n = n[n]
        if (n == p).all(): return p[q[:, 0]]
        p = n
def faire(cle):
    f = os.path.join(G, "modeles", "voitures", cle + ".glb"); j, acc = lire_glb(f); F = {x["cle"]: x for x in json.load(open(os.path.join(G, "donnees", "voitures.json")))}[cle]; hw = largeur(cle); E = environs(cle, F, hw); l, h, dz = E["l"], E["h"], E["dz"]
    nd = {x["name"]: x for x in j["nodes"] if "mesh" in x}; ca = [k for k in nd if k.startswith("Caisse")][0]; lots = {}
    for k in (ca, "Porte_G"):
        if k in nd:
            for p in j["meshes"][nd[k]["mesh"]]["primitives"]: V = acc(p["attributes"]["POSITION"]).astype(float); N = acc(p["attributes"]["NORMAL"]).astype(float); I = acc(p["indices"]).reshape(-1, 3).astype(int); lots.setdefault(p.get("material", -1), []).append((V[I], N[I]))
    ce, yt = PORTES[cle][3], PORTES[cle][7]; xb, xh, wt = E["xb"] * l, E["xh"] * l, E["wt"] * l; fin = E["coffre"] + dz + .02; av = -1.14 if "vue" not in F else F["vue"][2]; sol = max(.30, F["boite"][2] + .12) if h > -.5 else max(.50 + h, F["boite"][2] + .045) - .01; P = contour(cle); PL = plans(P); corps, porte = {}, {}; stats = [0, 0]
    def lim(y): return np.where(y < ce - .1, xb - .0, np.where(y < ce, xh, xh + (wt - xh) * np.clip((y - ce) / (yt - ce), 0, 1))) + .005
    for m, L in lots.items():
        T = np.concatenate([a for a, _ in L]); N = np.concatenate([b for _, b in L]); nom = j["materials"][m]["name"] if m >= 0 else ""; c = T.mean(1)
        if nom != "vitre":
            av_ = np.where(c[:, 1] > ce - .06, av - .30, av); large = np.abs(T[:, :, 0].max(1) - T[:, :, 0].min(1)) > .5; dans = (c[:, 2] > av_) & (c[:, 2] < fin) & (c[:, 1] > sol) & (c[:, 1] < (1.0 if cle == "taxi" else yt + .02)) & ((np.abs(c[:, 0]) < lim(c[:, 1])) | large & (c[:, 1] < ce + .12)); dans |= ((np.abs(T[:, :, 0]) < xb - .07 * l) & (T[:, :, 1] > sol + .03) & (T[:, :, 1] < ce - .05) & (T[:, :, 2] > av + .03) & (T[:, :, 2] < fin - .12)).any(1); stats[0] += dans.sum(); T, N = T[~dans], N[~dans]
        if not len(T): continue
        # petites pièces (rétroviseur, poignée, lettres) : d'un côté ou de l'autre, jamais coupées
        K = composantes(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3)); entier = np.zeros(len(T), int)
        for k in np.unique(K[(T[:, :, 0].max(1) < -.35)]):
            s = K == k; b0, b1 = T[s].reshape(-1, 3).min(0), T[s].reshape(-1, 3).max(0)
            if (b1 - b0).max() < .45 and b1[0] < -.35: o = (b0 + b1)[[2, 1]] / 2; d = min(n.dot(o) - q for n, q in PL); entier[s] = 1 if d > -.11 and (o[1] > PORTES[cle][2] + .02) else -1
        A = T[:, :, [2, 1]]; d = np.stack([A @ n - q for n, q in PL], 2); gauche = T[:, :, 0].mean(1) < -.35; tout = (d > -1e-6).all((1, 2)) & gauche; rien = (d < 1e-6).all(1).any(1) | ~gauche
        oui = tout & (entier == 0) | (entier == 1); non = (rien & ~tout & (entier == 0)) | (entier == -1); Pt, Pn, Ct, Cn = [*T[oui]], [*N[oui]], [*T[non]], [*N[non]]
        def eventail(Q, t, n): [(t.append(np.array([Q[0][0], Q[i][0], Q[i + 1][0]])), n.append(np.array([Q[0][1], Q[i][1], Q[i + 1][1]]))) for i in range(1, len(Q) - 1)]
        bords = []
        for i in np.where(~oui & ~non)[0]:
            Q = [(T[i, k], N[i, k]) for k in range(3)]
            for n, q in PL:
                D = [n.dot(v[[2, 1]]) - q for v, _ in Q]; A_, B_ = [], []; co = []
                for a in range(len(Q)):
                    b = (a + 1) % len(Q); (A_ if D[a] >= 0 else B_).append(Q[a])
                    if (D[a] >= 0) != (D[b] >= 0): t = D[a] / (D[a] - D[b]); x = (Q[a][0] + (Q[b][0] - Q[a][0]) * t, Q[a][1] + (Q[b][1] - Q[a][1]) * t); A_.append(x); B_.append(x); co.append(x[0])
                if len(B_) > 2: eventail(B_, Ct, Cn)
                if len(co) == 2: bords.append((co[0], co[1], n))
                Q = A_
                if len(Q) < 3: break
            if len(Q) > 2: eventail(Q, Pt, Pn)
        if nom != "vitre": # épaisseur : tranche de la porte et feuillure de la caisse
            for a, b, n in bords:
                o = (a + b)[[2, 1]] / 2
                if min(u.dot(o) - q for u, q in PL) < -.004 or np.linalg.norm(a - b) < 1e-5: continue
                for (t, nn, ep, sg) in ((Ct, Cn, .10, 1), (Pt, Pn, .045, -1)):
                    v = np.array((0, n[1], n[0])) * sg; e = np.array((ep, 0, 0)); q = [a, b, b + e, a + e]
                    if np.cross(q[1] - q[0], q[2] - q[0]).dot(v) < 0: q = q[::-1]
                    nv = np.stack([v] * 3); t += [np.array(q[:3]), np.array([q[0], q[2], q[3]])]; nn += [nv, nv]
        if nom != "vitre": # au-dessus de la ceinture, les montants restent à la caisse
            k = [i for i in range(len(Pt)) if (Pt[i][:, 1].mean() > ce + .03 and (i >= oui.sum() or entier[np.where(oui)[0][i]] == 0)) or (Pt[i][:, 1].max() > ce + .07 and Pt[i][:, 2].mean() > PORTES[cle][0] + .5)]; Ct += [Pt[i] for i in k]; Cn += [Pn[i] for i in k]; k = set(k); Pt, Pn = [x for i, x in enumerate(Pt) if i not in k], [x for i, x in enumerate(Pn) if i not in k]
        stats[1] += len(Pt)
        if Ct: corps[m] = (np.array(Ct), np.array(Cn))
        if Pt: porte[m] = (np.array(Pt), np.array(Pn))
    # réécriture : mêmes matières, mêmes autres nœuds
    J = {k: v for k, v in j.items() if k not in ("accessors", "bufferViews", "buffers", "meshes", "nodes")}; J.update(accessors=[], bufferViews=[], meshes=[], nodes=[]); B = bytearray()
    def met(a, t, comp, cible, **k): b = a.tobytes(); J["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), target=cible)); B.extend(b + b"\0" * (-len(b) % 4)); J["accessors"].append(dict(bufferView=len(J["bufferViews"]) - 1, componentType=comp, count=len(a), type=t, **k)); return len(J["accessors"]) - 1
    def prim(V, N, I, m): V = V.astype("f4"); p = dict(attributes=dict(POSITION=met(V, "VEC3", 5126, 34962, min=V.min(0).tolist(), max=V.max(0).tolist()), NORMAL=met(N.astype("f4"), "VEC3", 5126, 34962)), indices=met(I.astype("u4").reshape(-1), "SCALAR", 5125, 34963)); m >= 0 and p.update(material=m); return p
    def souder(T, N): V, N = T.reshape(-1, 3), N.reshape(-1, 3); _, i, inv = np.unique(np.c_[np.round(V * 2e4), np.round(N * 120)].astype(np.int64), axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1, 3); ok = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); return V[i], N[i], I[ok]
    for x in j["nodes"]:
        if x["name"] == "Porte_G": continue
        y = {k: v for k, v in x.items() if k not in ("mesh", "children")}
        if "mesh" in x:
            if x["name"] == ca: pr = [prim(*souder(*corps[m]), m) for m in corps]
            else: pr = [prim(acc(p["attributes"]["POSITION"]), acc(p["attributes"]["NORMAL"]), acc(p["indices"]), p.get("material", -1)) for p in j["meshes"][x["mesh"]]["primitives"]]
            J["meshes"].append(dict(name=x["name"], primitives=pr)); y["mesh"] = len(J["meshes"]) - 1
        J["nodes"].append(y)
    J["meshes"].append(dict(name="Porte_G", primitives=[prim(*souder(*porte[m]), m) for m in porte])); J["nodes"].append({**{k: v for k, v in nd[ca].items() if k not in ("mesh", "name", "children")}, "name": "Porte_G", "mesh": len(J["meshes"]) - 1}); J["scenes"] = [dict(nodes=list(range(len(J["nodes"]))))]; J["scene"] = 0
    J["buffers"] = [dict(byteLength=len(B))]; t = json.dumps(J, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); av_o = os.path.getsize(f); open(f, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(B)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(B), 0x004E4942) + bytes(B)); print("%-12s retiré %6d faces, portière %5d faces, %4d → %4d ko" % (cle, *stats, av_o // 1024, os.path.getsize(f) // 1024), flush=True)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as P: P.map(faire, sys.argv[1:] or list(PORTES), 1)
