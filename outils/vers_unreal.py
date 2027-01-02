# La ville pour Unreal Engine 5 : modèles découpés par matière, sol, rues, trottoirs, marquages, eau et placements. Seulement numpy et pillow.
#   python outils/vers_unreal.py [dossier]      puis, dans l'éditeur Unreal : outils/unreal_importer.py
# Repère des fichiers : celui du jeu (x à droite, y en haut, z vers le sud, en mètres).
import json, os, struct, sys, zlib, glob
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(ICI, "..", "godot"); S = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "..", "unreal_export")
GENRES = {0: "uni", 1: "enduit_teinte", 2: "enduit", 3: "vitre", 4: "tole_ondulee", 5: "carreaux", 6: "brique", 7: "beton", 8: "bois", 9: "tuiles", 10: "pierre", 11: "persienne", 12: "affiche", 13: "beton_fonce", 14: "chaume", 15: "metal", 16: "tissu", 17: "lumiere", 18: "bac_acier", 19: "carrosserie", 20: "phare", 21: "feu_stop", 22: "cheveux", 25: "feu_tricolore", 26: "pierre_taille", 27: "pierre_sculptee"}
TYPES = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}; NB = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def lire(f): # -> [(matière, {attribut: tableau})] : tous les morceaux du modèle
    b = open(f, "rb").read(); L = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + L]); D = b[28 + L:]; out = []
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = np.dtype(TYPES[a["componentType"]]); n = NB[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); p = v.get("byteStride", 0) or t.itemsize * n; x = np.ndarray((a["count"], n), t, D, o, (p, t.itemsize)).copy(); return x / float(np.iinfo(t).max) if a.get("normalized") else x
    for me in j["meshes"]:
        for p in me["primitives"]: out.append((j["materials"][p["material"]]["name"] if "material" in p else "bati", {k: acc(i).astype("f4") for k, i in p["attributes"].items()}, acc(p["indices"])[:, 0].astype("u4")))
    return out
def ecrire(f, morceaux, nom, mats=None): # morceaux : [(matière, attributs, indices)]
    j = dict(asset=dict(version="2.0", generator="lome"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=nom)], meshes=[dict(name=nom, primitives=[])], materials=[], accessors=[], bufferViews=[], buffers=[]); B = bytearray()
    def met(x, t, comp, norme=False, bornes=False):
        while len(B) % 4: B.append(0)
        d = x.tobytes(); j["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=len(d))); B.extend(d); a = dict(bufferView=len(j["bufferViews"]) - 1, componentType=comp, count=len(x), type=t)
        if norme: a["normalized"] = True
        if bornes: a["min"] = x.min(0).tolist(); a["max"] = x.max(0).tolist()
        j["accessors"].append(a); return len(j["accessors"]) - 1
    for mat, A, idx in morceaux:
        u, inv = np.unique(idx, return_inverse=True); at = {}
        for k, v in A.items():
            v = v[u]
            at[k] = met(np.round(np.clip(v, 0, 1) * 65535).astype("<u2"), "VEC4", 5123, True) if k == "COLOR_0" else met(v.astype("<f4"), {1: "SCALAR", 2: "VEC2", 3: "VEC3"}[v.shape[1]], 5126, bornes=k == "POSITION")
        noms = [m["name"] for m in j["materials"]]
        if mat not in noms: j["materials"].append((mats or {}).get(mat.removesuffix("_2")) or dict(name=mat, doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.8))); noms.append(mat)
        j["meshes"][0]["primitives"].append(dict(attributes=at, indices=met(inv.astype("<u4"), "SCALAR", 5125), material=noms.index(mat)))
    ext = sorted({e for m in j["materials"] for e in m.get("extensions", {})}); ext and j.update(extensionsUsed=ext)
    while len(B) % 4: B.append(0)
    j["buffers"] = [dict(byteLength=len(B))]; t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(B)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(B), 0x004E4942) + bytes(B))
GARDER = {"affiche", "tuiles", "persienne", "feuillage", "feuille", "avion", "gens", "facade", "cheveux", "uni"} # matières qui gardent leur UV d'origine
def a_plat(A, idx): # coupe les sommets par direction de face et pose l'UV en mètres
    P, n = A["POSITION"], len(A["POSITION"]); T = idx.reshape(-1, 3); N = np.abs(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])); k = np.where(N[:, 1] > .6 * np.linalg.norm(N, axis=1), 0, np.where(N[:, 0] > N[:, 2], 1, 2)).repeat(3)
    u, inv = np.unique(idx.astype("i8") * 3 + k, return_inverse=True); v, k = u // 3, u % 3; B = {a: x[v] for a, x in A.items()}; p = P[v]; uv = np.where((k == 0)[:, None], p[:, [0, 2]], np.where((k == 1)[:, None], np.c_[p[:, 2], -p[:, 1]], np.c_[p[:, 0], -p[:, 1]])); B["TEXCOORD_1"] = A.get("TEXCOORD_0", np.zeros((n, 2), "f4"))[v]; B["TEXCOORD_0"] = uv.astype("f4"); return B, inv.astype("u4")
def modeles():
    bornes = {}
    n = 0; mats = {}
    for f in sorted(glob.glob(os.path.join(G, "modeles", "kit", "*.glb"))):
        nom = os.path.basename(f)[:-4]; out = []
        for mat, A, idx in lire(f):
            if "COLOR_0" in A and A["COLOR_0"].shape[1] == 3: A["COLOR_0"] = np.c_[A["COLOR_0"], np.ones(len(A["COLOR_0"]), "f4")]
            if mat in ("bati", "facade", "vitrage") and "TEXCOORD_1" in A: # une matière Unreal par genre de surface
                g = np.floor(A["TEXCOORD_1"][:, 0] * 32 + 1e-4).astype(int)[idx.reshape(-1, 3)[:, 0]]; g = np.where(g > 27, np.take([1, 2, 7, 6], np.clip(g - 28, 0, 3)), g) # murs aveugles : voir murs_aveugles.py
                for k in np.unique(g): m = "vitre" if mat == "vitrage" else GENRES.get(int(k), "uni"); out.append((m, A, idx.reshape(-1, 3)[g == k].ravel()))
            else: out.append((mat, A, idx))
        for m, _, i in out: mats[m] = mats.get(m, 0) + len(i) // 3
        uni = {}
        for m, A, i in out: uni.setdefault((m, id(A)), [m, A, []])[2].append(i)
        l = [(m, *((A, np.concatenate(i)) if m in GARDER else a_plat(A, np.concatenate(i)))) for m, A, i in uni.values()]; ecrire(os.path.join(S, "modeles", nom + ".glb"), l, nom); q = np.concatenate([A["POSITION"][np.unique(i)] for _, A, i in l]); bornes[nom] = [q.min(0).round(3).tolist(), q.max(0).round(3).tolist()]; n += 1
    print("modèles :", n, "matières :", {k: v for k, v in sorted(mats.items(), key=lambda x: -x[1])}); return bornes
# ------------------------------------------------------------------ sol, rues, eau
def champ(V, d, seuil=0.): # la partie V < seuil d'une grille, bords coupés net (d : pas) ; rend les triangles en coordonnées de grille
    a, b, c, e = V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]; T = []; J, I = np.nonzero(np.minimum.reduce([a, b, c, e]) < seuil); plein = np.maximum.reduce([a, b, c, e])[J, I] < seuil
    J0, I0 = J[plein], I[plein]; p = lambda y, x: np.stack([x, y], -1).astype("f8"); T += [np.stack([p(J0, I0), p(J0 + 1, I0), p(J0 + 1, I0 + 1)], 1), np.stack([p(J0, I0), p(J0 + 1, I0 + 1), p(J0, I0 + 1)], 1)]; bord = []
    for y, x in zip(J[~plein], I[~plein]):
        P = [(x, y), (x, y + 1), (x + 1, y + 1), (x + 1, y)]; W = [V[q[1], q[0]] - seuil for q in P]; L = []
        for k in range(4):
            q, r, u, v = P[k], P[(k + 1) % 4], W[k], W[(k + 1) % 4]
            if u < 0: L.append(q)
            if (u < 0) != (v < 0): t = u / (u - v); L.append((q[0] + (r[0] - q[0]) * t, q[1] + (r[1] - q[1]) * t))
        bord += [(L[0], L[k], L[k + 1]) for k in range(1, len(L) - 1)]
    return np.concatenate(T + ([np.array(bord, "f8")] if bord else []))
DALLES = {}
def dalles(mat, A, idx): # range les triangles dans la dalle de leur centre
    P = A["POSITION"]; T = idx.reshape(-1, 3).copy(); dos = (np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) * A["NORMAL"][T[:, 0]]).sum(1) < 0; T[dos] = T[dos][:, ::-1]; c = np.floor(P[T].mean(1)[:, [0, 2]] / 256).astype(int)
    for k in np.unique(c, axis=0):
        i = T[(c == k).all(1)].ravel(); u, inv = np.unique(i, return_inverse=True); B = {a: x[u].copy() for a, x in A.items()}; B["POSITION"] -= np.array([(k[0] + .5) * 256, 0, (k[1] + .5) * 256], "f4"); DALLES.setdefault(tuple(int(x) for x in k), []).append((mat, B, inv.astype("u4")))
def nappe(mat, T, y, coul=None): # triangles (n,3,2) en mètres -> morceau ; l'UV est la position en mètres ; coul : fonction des points
    P = T.reshape(-1, 2); U, inv = np.unique(np.round(P, 3), axis=0, return_inverse=True); h = y(U) if callable(y) else np.full(len(U), y)
    return mat, dict(POSITION=np.c_[U[:, 0], h, U[:, 1]].astype("f4"), NORMAL=np.tile(np.array([[0, 1, 0]], "f4"), (len(U), 1)), TEXCOORD_0=U.astype("f4"), COLOR_0=(coul(U) if coul else np.ones((len(U), 4))).astype("f4")), inv.ravel().astype("u4")
def sol(d):
    w, h = map(int, d["taille"]); O = np.array(d["origine"]); r = d["resolution"]; C = np.frombuffer(zlib.decompress(open(os.path.join(G, "donnees", "lome.bin"), "rb").read()), "<f2").reshape(h, w, 4).astype("f4"); pas = 2; C2 = C[::pas, ::pas]; D = C2[..., 0]; ty = np.floor(C2[..., 3] / 32).astype(int); M = lambda T: T * r * pas + O + r / 2
    def centre(T): q = T.mean(1).astype(int); return ty[np.clip(q[:, 1], 0, ty.shape[0] - 1), np.clip(q[:, 0], 0, ty.shape[1] - 1)]
    T = champ(D, r); t = centre(T); out = []
    for noms, ks in (("bitume", (0, 1, 2)), ("latérite", (3,)), ("piste", (4,))): q = T[np.isin(t, ks)]; len(q) and out.append((noms.replace("é", "e"), q))
    [dalles(*nappe(n, M(q), .02 if n != "laterite" else .015)) for n, q in out]; print("rues :", {n: len(q) for n, q in out})
    V = np.maximum(-D + .0, D - 2.3); V[ty > 2] = 9; T = champ(V, r); dalles(*nappe("trottoir", M(T), .15)); dalles(*bordure(D, ty, M)); print("trottoirs :", len(T))
    z = np.array(Image.open(os.path.join(G, "textures", "zones.png")).convert("RGB")).astype("f4"); zp = d["zones"]; zh, zw = z.shape[:2]; k = 2; gx, gy = np.meshgrid(np.arange(0, zw, k), np.arange(0, zh, k)); pts = np.stack([gx, gy], -1) * zp + O + zp / 2; rive = (128 - z[gy, gx, 0]) / 4 # négatif dans l'eau
    route = C[np.clip(((pts[..., 1] - O[1]) / r).astype(int), 0, h - 1), np.clip(((pts[..., 0] - O[0]) / r).astype(int), 0, w - 1), 0]; haut = np.where(route < 4, -.06, np.clip(rive * .16 - .35, -6, 0) - .0); haut = np.where((route >= 4) & (rive > 6), -.0, haut); H_, W_ = gx.shape; idx = np.arange(H_ * W_).reshape(H_, W_)
    q = np.concatenate([np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:]], -1).reshape(-1, 3), np.stack([idx[:-1, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 3)]); n = np.stack([-np.gradient(haut, axis=1) / (zp * k), np.ones_like(haut), -np.gradient(haut, axis=0) / (zp * k)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    A = dict(POSITION=np.stack([pts[..., 0], haut, pts[..., 1]], -1).reshape(-1, 3).astype("f4"), NORMAL=n.reshape(-1, 3).astype("f4"), TEXCOORD_0=pts.reshape(-1, 2).astype("f4"), COLOR_0=np.stack([z[gy, gx, 1] / 255, z[gy, gx, 2] / 255, (rive < 0) * 1., np.ones_like(rive)], -1).reshape(-1, 4).astype("f4"))
    dalles("terrain", A, q.ravel().astype("u4")); print("terrain :", len(q)) # couleur : R sable, V herbe, B fond de l'eau
def bordure(D, ty, M): # la face verticale du trottoir, côté chaussée
    V = np.where(ty > 2, 9., D); a, b, c, e = V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]; mn, mx = np.minimum.reduce([a, b, c, e]), np.maximum.reduce([a, b, c, e]); J, I = np.nonzero((mn < 0) & (mx >= 0) & (mx < 8)); P = []; N = []; X = []
    for y, x in zip(J, I):
        K = [(x, y), (x, y + 1), (x + 1, y + 1), (x + 1, y)]; W = [V[q[1], q[0]] for q in K]; L = []
        for k in range(4):
            u, v = W[k], W[(k + 1) % 4]
            if (u < 0) != (v < 0): t = u / (u - v); q, s = K[k], K[(k + 1) % 4]; L.append((q[0] + (s[0] - q[0]) * t, q[1] + (s[1] - q[1]) * t))
        if len(L) == 2:
            p, q = M(np.array(L[0])), M(np.array(L[1])); dn = -np.array([W[3] + W[2] - W[0] - W[1], W[1] + W[2] - W[0] - W[3]]); dn /= np.hypot(*dn) + 1e-9; i = len(P); P += [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], .15, q[1]), (p[0], .15, p[1])]; N += [(dn[0], 0, dn[1])] * 4; X += [i, i + 1, i + 2, i, i + 2, i + 3]
    P = np.array(P, "f4"); return "bordure", dict(POSITION=P, NORMAL=np.array(N, "f4"), TEXCOORD_0=np.c_[P[:, 0] + P[:, 2], P[:, 1]].astype("f4"), COLOR_0=np.ones((len(P), 4), "f4")), np.array(X, "u4")
def marquages(d): # axes, lignes de bord et pointillés, le long de chaque rue, arrêtés avant les carrefours ; puis la piste
    T = {"marquage": [], "marquage_jaune": []}
    def bande(P, s, dec, l, a, b, mat): # trait de largeur l, décalé de dec, entre les abscisses a et b
        m = np.concatenate([[a], s[(s > a) & (s < b)], [b]]); x = np.stack([np.interp(m, s, P[:, 0]), np.interp(m, s, P[:, 1])], 1); t = np.gradient(x, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = np.c_[-t[:, 1], t[:, 0]]; g, r = x + n * (dec - l / 2), x + n * (dec + l / 2)
        for i in range(len(m) - 1): T[mat] += [(g[i], g[i + 1], r[i + 1]), (g[i], r[i + 1], r[i])]
    for t in d["troncons"]:
        if t["t"] > 1: continue
        P = np.array(t["p"]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; l = t["l"]; a, b = l + 5, s[-1] - l - 5
        if b - a < 8: continue
        if t["t"] == 0: [bande(P, s, g * .35, .14, a, b, "marquage_jaune") for g in (-1, 1)]
        for x in np.arange(a, b - 3, 9): [bande(P, s, g * l * .5, .13, x, x + 3, "marquage") for g in ((-1, 1) if t["t"] == 0 else (0,))]
        [bande(P, s, g * (l - .35), .13, a, b, "marquage") for g in (-1, 1)]
    A = json.load(open(os.path.join(G, "donnees", "aeroport.json"))); O, U, N = (np.array(A[k]) for k in "oun"); s0, s1, lg = A["piste"]; L = lambda a, b, dec, l, mat="marquage": bande(np.array([O + U * a + N * dec, O + U * b + N * dec]), np.array([0., b - a]), 0, l, 0., b - a, mat)
    for a in np.arange(s0 + 90, s1 - 110, 50): L(a, a + 30, 0, .9)
    for g in (-1, 1): L(s0, s1, g * (lg - .9), .9)
    for a in (s0 + 8, s1 - 38): [L(a, a + 30, g * (3 + k * 3.6), 1.8) for g in (-1, 1) for k in range(7)]
    for a in (s0 + 240, s1 - 285): [L(a, a + 45, g * 11, 6) for g in (-1, 1)]
    v0, v1, vw, _ = A["voie"]; L(v0, v1, vw, .3, "marquage_jaune")
    for b in A["bretelles"]: P = np.array([O + U * b + N * 30, O + U * b + N * vw]); bande(P, np.array([0., vw - 30]), 0, .3, 0., vw - 30, "marquage_jaune")
    for s_, w_ in A["postes"] + A["aularge"]: P = np.array([O + U * s_ + N * vw, O + U * s_ + N * (w_ + 18)]); bande(P, np.array([0., w_ + 18 - vw]), 0, .25, 0., w_ + 18 - vw, "marquage_jaune")
    [dalles(*nappe(m, np.array(q), .035)) for m, q in T.items()]; print("marquages :", {m: len(q) for m, q in T.items()})
def placements(d, bornes): # modèle -> [x, y, z, lacet (radians, sens du jeu), échelles x y z, teinte r v b, hasard]
    B = np.frombuffer(zlib.decompress(open(os.path.join(G, "donnees", "decor.bin"), "rb").read()), "<f4").reshape(-1, 20); out = {}
    for m, l in d["decor"].items():
        n = sum(l[3::3]); q = B[l[0]:l[0] + n]; x, y, z = q[:, [0, 4, 8]], q[:, [1, 5, 9]], q[:, [2, 6, 10]]; out[m] = np.c_[q[:, 3], q[:, 7], q[:, 11], np.arctan2(q[:, 2], q[:, 0]), np.linalg.norm(x, axis=1), np.linalg.norm(y, axis=1), np.linalg.norm(z, axis=1), q[:, 16:20]].round(4).tolist()
    for m, x, z, a in d["reperes"]: out.setdefault(m, []).append([x, 0, z, a, 1, 1, 1, .9, .87, .8, .5])
    for m, x, z, a in d["objets"]: out.setdefault(m, []).append([x, 0, z, a, 1, 1, 1, .9, .87, .8, .5])
    for m, x, z, a in d["places"]: os.path.exists(os.path.join(S, "modeles", "i_" + m + ".glb")) and out.setdefault("i_" + m, []).append([x, 0, z, a, 1, 1, 1, .9, .87, .8, .5])
    A = json.load(open(os.path.join(G, "donnees", "aeroport.json"))); O, U, N = (np.array(A[k]) for k in "oun")
    def avion(t, s, w, g): p = O + U * s + N * w; n = N * g; a = float(np.arctan2(-n[0], -n[1])); [out.setdefault(k + t, []).append([p[0], 0, p[1], a, 1, 1, 1, .9, .9, .9, .5]) for k in ("av_", "t_")]
    [avion("ligne", *A["postes"][i], 1) for i in (0, 1, 2, 4, 5)]; avion("jet", *A["aularge"][0], 1); avion("helice", *A["aularge"][2], 1)
    manque = [m for m in out if not os.path.exists(os.path.join(S, "modeles", m + ".glb"))]; sol_ = {}
    for (i, j), l in sorted(DALLES.items()): n = f"sol_{i + 20}_{j + 20}"; ecrire(os.path.join(S, "sol", n + ".glb"), l, n); sol_[n] = [(i + .5) * 256, (j + .5) * 256]
    print("dalles :", len(sol_)); json.dump(dict(bornes=bornes, sol=sol_, modeles=out, depart=d["depart"], lieux=d["lieux"]), open(os.path.join(S, "placements.json"), "w"), ensure_ascii=False, separators=(",", ":")); print("placements :", len(out), "modèles,", sum(map(len, out.values())), "exemplaires ; sans modèle :", manque)
def voitures(): # caisse et roues à part, avant vers +X dans Unreal ; les roues se posent sur les os d'un véhicule Chaos (voiture.py)
    o = os.path.join(S, "voitures"); os.makedirs(o, exist_ok=True); fiche = {}; T = lambda v: np.c_[-v[:, 2], v[:, 1], v[:, 0]].astype("f4")
    for f in sorted(glob.glob(os.path.join(G, "modeles", "voitures", "*.glb"))):
        b = open(f, "rb").read(); j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]]); nom = os.path.basename(f)[:-4]; l = lire(f); k = 0; M = []; mats = {m["name"]: m for m in j["materials"]}
        for me in j["meshes"]: M.append(l[k:k + len(me["primitives"])]); k += len(me["primitives"])
        N = {n["name"]: n for n in j["nodes"] if "mesh" in n}; roues = [n for a, n in N.items() if a.startswith("Roue")]
        if len(roues) != 4 or any(n.get("rotation") or n.get("scale") for n in N.values()): print("voiture laissée :", nom); continue
        def morceaux(ns, place): r = []; [r.append((m, {a: (T(x + (np.array(n.get("translation", [0, 0, 0])) if place else 0)) if a == "POSITION" else T(x) if a == "NORMAL" else x) for a, x in A.items() if a in ("POSITION", "NORMAL", "TEXCOORD_0")}, i)) for n in ns for m, A, i in M[n["mesh"]]]; return r
        def joindre(l): # une seule partie par matière
            o_ = {}
            for m, A, i in l:
                if m in o_ and set(o_[m][0]) == set(A): B, k_ = o_[m]; o_[m] = ({a: np.concatenate([B[a], A[a]]) for a in A}, np.concatenate([k_, i + len(B["POSITION"])]))
                else: o_[m if m not in o_ else m + "_2"] = (A, i)
            return [(m, *x) for m, x in o_.items()]
        ecrire(os.path.join(o, nom + "_caisse.glb"), joindre(morceaux([n for a, n in N.items() if not a.startswith(("Roue", "Ombre"))], True)), nom + "_caisse", mats); av = sorted((n for n in roues if n["translation"][2] < 0), key=lambda n: n["translation"][0]); ray = max(float(A["POSITION"][:, 1].max()) for _, A, _ in M[av[0]["mesh"]])
        for c, n in zip("gd", av): ecrire(os.path.join(o, f"{nom}_roue_{c}.glb"), joindre(morceaux([n], False)), f"{nom}_roue_{c}", mats)
        fiche[nom] = dict(rayon=round(ray, 3), roues=[[round(-n["translation"][2], 3), round(n["translation"][0], 3), round(n["translation"][1], 3)] for n in roues])
    json.dump(fiche, open(os.path.join(o, "voitures.json"), "w"), indent=0); print("voitures :", len(fiche), fiche.get("t2"))
def routes(d): # rues et lieux pour le code du jeu (unreal/Source) : Content/Donnees/routes.json
    o = os.path.join(ICI, "..", "unreal", "Content", "Donnees"); os.makedirs(o, exist_ok=True); L = [[l[0], round(l[1], 1), round(l[2], 1)] for l in d["lieux"]]
    json.dump(dict(rues=[dict(a=t["a"], b=t["b"], t=t["t"], l=t["l"], n=t["n"], p=[round(c, 2) for q in t["p"] for c in q]) for t in d["troncons"]], lieux=L), open(os.path.join(o, "routes.json"), "w", encoding="utf-8"), separators=(",", ":")); print("routes :", len(d["troncons"]), os.path.getsize(os.path.join(o, "routes.json")) // 1024, "Ko")
def textures(N=1024): # matières qui se répètent sans couture : couleur et relief, calculées ici
    o = os.path.join(S, "textures"); os.makedirs(o, exist_ok=True); R = np.random.default_rng(7); fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.rfftfreq(N) * N, indexing="ij"); F = np.hypot(fx, fy); F[0, 0] = 1
    def bruit(a, b=1e9, p=1.0, ex=1., ey=1.): # bruit périodique entre a et b ondes par carreau, étiré
        k = np.hypot(fx * ex, fy * ey); k[0, 0] = 1; x = np.fft.irfft2(np.fft.rfft2(R.normal(size=(N, N))) * (k >= a) * (k <= b) / k ** p, s=(N, N)); return (x - x.mean()) / (x.std() + 1e-9)
    s = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); Y, X = np.mgrid[0:N, 0:N] / N
    def pose(nom, coul, h, force): # h : hauteur ; force : pente
        gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * force, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * force; n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) # relief au sens DirectX
        Image.fromarray((np.clip(coul, 0, 1) * 255).astype("u1")).save(os.path.join(o, f"T_{nom}_C.png"), optimize=True); Image.fromarray(((n * .5 + .5) * 255).round().astype("u1")).save(os.path.join(o, f"T_{nom}_N.png"), optimize=True)
    def cases(nb): # cailloux : distance au plus proche point et au suivant
        p = R.random((nb * nb, 2)); gi, gj = np.meshgrid(range(nb), range(nb)); p = (np.stack([gi.ravel(), gj.ravel()], 1) + p) / nb; d1 = np.full((N, N), 9.); d2 = d1.copy(); idn = np.zeros((N, N), int); ci, cj = (X * nb).astype(int), (Y * nb).astype(int)
        for a in range(-1, 2):
            for b in range(-1, 2): k = ((cj + b) % nb) * nb + (ci + a) % nb; dx = (X - p[k, 0] + .5) % 1 - .5; dy = (Y - p[k, 1] + .5) % 1 - .5; d = np.hypot(dx, dy) * nb; m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idn = np.where(m, k, idn); d1 = np.where(m, d, d1)
        return d1, d2 - d1, R.random(nb * nb)[idn]
    c = lambda *k: np.array(k); G_ = lambda x: x[..., None]; g, tache, fin = bruit(2, 40, 1.4), bruit(1, 8, 1.2), bruit(60, 400, .3)
    d1, dd, i = cases(90); cail = s(dd, .05, .35); fiss = s(-np.abs(bruit(2, 30, 1.3)), -.035, 0) * s(bruit(1, 5, 1), .3, 1.2); v = .17 + .010 * tache + .10 * (i - .4) * cail - .05 * (1 - cail) + .012 * fin; pose("bitume", G_(v * (1 - .55 * fiss)) * c(1, .985, .96), cail * (.4 + .6 * i) + .15 * fin - 1.5 * fiss, 1.1)
    d1, dd, i = cases(36); cail = s(dd, .08, .3) * (i > .72); v = 1 + .05 * tache + .07 * g + .05 * fin; pose("laterite", G_(v) * c(.50, .25, .135) * (1 - G_(cail) * .25) + G_(cail * i) * .06, cail * .9 + .35 * g + .25 * fin, 1.3)
    onde = np.sin(2 * np.pi * (14 * Y + .6 * bruit(1, 5, 1.6) * .5)); pose("sable", G_(1 + .05 * tache + .05 * fin + .03 * onde) * c(.72, .60, .42), .8 * onde + .5 * g + .3 * fin, .5)
    br = sum(bruit(30, 500, .6, *e) for e in ((1, .18), (.18, 1))) / 1.6; h = br + .5 * bruit(6, 30, 1); seche = .45 * s(g + .5 * bruit(4, 30, 1), .2, 2.2); pose("herbe", (1 + .28 * G_(h)) * (c(.13, .21, .055) * (1 - G_(seche)) + c(.33, .28, .13) * G_(seche)), h, .9)
    coul = s(-np.abs(bruit(1, 12, 1.5, .25, 1.6)), -.25, 0); pose("enduit", np.repeat(G_(.74 + .012 * tache + .012 * g + .018 * fin - .05 * coul * s(tache, 0, 1.5)), 3, 2), .25 * g + .5 * fin, .25)
    bulle = s(-cases(26)[0], -.13, -.07) * (cases(26)[2] > .6); pose("beton", np.repeat(G_(.60 + .02 * tache + .025 * g + .025 * fin - .2 * bulle), 3, 2), .5 * g + .4 * fin - 1.5 * bulle, .5)
    vn = np.sin(2 * np.pi * (6 * X + .35 * bruit(1, 5, 2.2, 1, .2))) * .5 + .5; fib = bruit(20, 500, .5, 1, .03); pose("bois", np.repeat(G_(.55 + .16 * (vn - .5) + .07 * fib + .05 * tache), 3, 2), .5 * vn + .5 * fib, .6)
    def appareil(nx, ny, e, dec): yy = Y * ny; r_ = np.floor(yy); xx = X * nx + dec * (r_ % 2); q = np.floor(xx) % nx + r_ * nx; bx, by = np.minimum(xx % 1, 1 - xx % 1) / nx, np.minimum(yy % 1, 1 - yy % 1) / ny; return s(np.minimum(bx, by), e * .5, e * 1.3), R.random(nx * ny)[q.astype(int)]
    for nom, nx, ny, e, dec, a, b in (("brique", 4, 12, .006, .5, .75, .22), ("carreaux", 8, 8, .003, 0, .78, .05), ("pierre", 4, 8, .005, .5, .72, .14), ("paves", 10, 10, .004, .5, .62, .16)): m, q = appareil(nx, ny, e, dec); v = (a + b * (q - .5) + .04 * g + .03 * fin + .015 * tache) * m + .45 * (1 - m); pose(nom, np.repeat(G_(v), 3, 2), m * 2.2 + .25 * g * m + .12 * fin * (nom != "carreaux"), .9)
    rou = s(tache + .5 * g, 1.3, 2.3); v = .72 + .03 * g - .2 * rou; pose("tole", G_(v) * (1 - G_(rou) * (1 - c(.75, .48, .32))), np.cos(2 * np.pi * 10 * X) * 9 + .3 * rou * fin, .35)
    # feuillage : couleur et transparence du jeu
    import shutil; [shutil.copy(os.path.join(G, "textures", f + ".png"), os.path.join(o, "T_" + f + ".png")) for f in ("feuillage", "affiches", "enseignes")]; print("textures :", len(os.listdir(o)))
if __name__ == "__main__":
    d = json.load(open(os.path.join(G, "donnees", "lome.json"), encoding="utf-8")); os.makedirs(S, exist_ok=True); b = modeles(); voitures(); routes(d); sol(d); marquages(d); placements(d, b); textures(); print("écrit dans", os.path.abspath(S))
