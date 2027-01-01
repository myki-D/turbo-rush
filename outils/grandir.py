# Hauteur des bâtiments : ajoute de vrais étages aux modèles du kit, sans étirer portes ni fenêtres.
# Usage : python outils/grandir.py            (après « vers_godot.py kit » et « ville_lome.py », une seule fois : les fichiers déjà traités sont laissés tels quels)
# Principe : on trouve la tranche d'un étage qui se répète, on la recopie, et on remonte le toit. Chaque sommet reçoit dans UV2.y son rang
# depuis le haut (0 : fixe, 1..n : étage ajouté, 99 : toit) et la hauteur d'étage ; bati.gdshader retire quelques étages selon la graine du bâtiment.
import json, struct, os, sys, zlib, math
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(ICI, "..", "godot"); KIT = os.path.join(G, "modeles", "kit")
# hauteur voulue en mètres, part des étages ajoutés qui peut manquer d'un bâtiment à l'autre
BUT = {"hotel_tour": (190, 0), "tour_bceao": (130, 0), "tour_cedeao": (120, 0), "siege_gta": (95, 0), "banque_tour": (100, 0), "tour_verre": (150, .45), "ceet_siege": (80, 0), "hotel_grand": (75, 0), "immeuble_bureaux": (95, .5),
       "immeuble_3": (62, .45), "siege": (72, 0), "immeuble_etroit_2": (52, .55), "immeuble_barre": (62, .5), "immeuble_loggias": (48, .5), "immeuble_2": (44, .5), "hotel": (48, 0), "hotel_brique": (46, .5), "banque_lames": (70, 0),
       "coin_orange": (42, .5), "hopital": (40, 0), "immeuble_djidjole": (40, .5), "appart_djidjole": (38, .5), "immeuble_carrele": (36, .5), "immeuble_1": (34, .55), "immeuble_etroit_1": (33, .55), "hotel_petit": (34, 0), "universite": (32, 0), "chantier": (30, .4), **{f"villa_{i}": (19.6, .99) for i in (1, 2, 3, 4)}, "villa_cube": (16.8, .5), "villa_portail": (17.3, .5), "boutique": (23.3, .7), "commissariat": (19.3, 0)}
ENTRER = {"hotel_tour", "palais_lome", "port_siege", "sarakawa", "elfa", "patio", "ambassadors", "harmonie", "siege_gta", "hopital", "banque", "banque_tour", "siege"} # bâtiments à étages où l'on entre : déjà à leur vraie taille (lome_immeubles.py)
FORCE = {"siege_gta": (27.1, 3.75), "villa_1": (3.4, 3.4), "villa_2": (3.4, 3.4), "villa_3": (3.4, 3.4), "villa_4": (3.4, 3.4), "villa_cube": (3.4, 3.5), "villa_portail": (3.6, 3.4), "boutique": (3.95, 3.2), "commissariat": (4.2, 3.2)} # tranche donnée à la main : bas, hauteur
MONUMENT = {"colombe": (1.6, 1.7), "lions": (1.75, 1.9), "independance": (1.15, 2.0), "palais": (1.0, 1.7), "cathedrale": (1.05, 1.9), "mosquee": (1.0, 1.9), "eglise": (1.0, 1.7), "temple": (1.0, 1.5), "marche": (1.0, 1.8), "stade": (1.0, 1.6), "grande_roue": (1.7, 1.9), "banque": (1.0, 1.6), "aerogare": (1.0, 1.5), "maison_anges": (1.0, 1.3), "halle": (1.0, 1.35), "supermarche": (1.0, 1.35)} # largeur, hauteur
T = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}; C = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def lire(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; return np.frombuffer(d, T[a["componentType"]], a["count"] * C[a["type"]], v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], -1)
    AA, II, n = [], [], 0 # toutes les matières du modèle ensemble ; « _m » dit de laquelle vient chaque sommet
    for m, p in enumerate(j["meshes"][0]["primitives"]):
        A = {k: acc(i).copy() for k, i in p["attributes"].items()}; A["_m"] = np.full((len(A["POSITION"]), 1), m, "f4"); AA.append(A); II.append(acc(p["indices"]).reshape(-1, 3).astype(int) + n); n += len(A["_m"])
    return j, {k: np.concatenate([a[k] for a in AA]) for k in AA[0]}, np.concatenate(II)
def ecrire(f, j, A, I):
    d, bv, ac = b"", [], []
    for q, p in enumerate(j["meshes"][0]["primitives"]):
        B, J = tasser(A, I[A["_m"][I[:, 0], 0].round() == q]); B.pop("_m")
        for k, v in list(B.items()) + [("i", J.reshape(-1, 1).astype("<u4" if len(B["POSITION"]) > 65535 else "<u2"))]:
            b = v.tobytes(); a = dict(bufferView=len(bv), componentType={"f4": 5126, "u2": 5123, "u4": 5125, "u1": 5121}[v.dtype.str[1:]], count=len(v), type={1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4"}[v.shape[1]])
            if k == "POSITION": a["min"], a["max"] = [[float(x) for x in q_] for q_ in (v.min(0), v.max(0))]
            if k == "COLOR_0": a["normalized"] = True
            bv.append(dict(buffer=0, byteOffset=len(d), byteLength=len(b), target=34963 if k == "i" else 34962)); ac.append(a); d += b + b"\0" * (-len(b) % 4)
            if k == "i": p["indices"] = len(ac) - 1
            else: p["attributes"][k] = len(ac) - 1
    j["accessors"], j["bufferViews"], j["buffers"] = ac, bv, [dict(byteLength=len(d))]; h = json.dumps(j, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4)
    open(f, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(h) + len(d)) + struct.pack("<I4s", len(h), b"JSON") + h + struct.pack("<I4s", len(d), b"BIN\0") + d)
def etage(P, I): # tranche [y1, y1 + h] dont le contenu est identique à l'étage voisin
    V = np.unique(np.round(P, 2), axis=0); y = V[:, 1]; top = y.max(); best = (0, 0, 0); cle = lambda q: {tuple(x) for x in np.round(q * 20).astype(int)}
    K = np.round(V * 20).astype(int); S = {tuple(x) for x in K}; S |= {(a + i, b + k, c + l) for a, b, c in S for i, k, l in ((0, 1, 0), (0, -1, 0))}
    for h in np.arange(2.6, 4.81, .05):
        ok = np.array([(a, b + int(round(h * 20)), c) in S for a, b, c in K]) # ce sommet existe-t-il un étage plus haut ?
        for y1 in np.arange(1.5, top - 2 * h + .6, .1):
            m = (y >= y1) & (y < y1 + h)
            if m.sum() < 12: continue
            s = ok[m].mean(); d = np.abs(y - y1).min() + np.abs(y - y1 - h).min(); s += .04 * min(d, .25) / .25 # couper là où il n'y a pas de sommet
            if s > best[0] + 1e-6: best = (s, round(float(y1), 2), round(float(h), 2))
    return best
def couper(A, I, y, garder_haut): # découpe les triangles par un plan horizontal et ne garde qu'un côté
    P = A["POSITION"]; s = (P[:, 1] - y) * (1 if garder_haut else -1); d = s[I]; tous = (d >= -1e-4).all(1); rien = (d <= 1e-4).all(1) & ~tous; J = [I[tous]]; N = {k: [v] for k, v in A.items()}; n = len(P); neuf = []
    for t in I[~tous & ~rien]:
        poly = []
        for a, b in zip(t, np.roll(t, -1)):
            if s[a] >= 0: poly.append(a)
            if (s[a] >= 0) != (s[b] >= 0):
                u = s[a] / (s[a] - s[b])
                for k, v in A.items(): N[k].append((v[a] * (1 - u) + v[b] * u).astype(v.dtype)[None])
                poly.append(n); n += 1
        neuf += [(poly[0], poly[q], poly[q + 1]) for q in range(1, len(poly) - 1)]
    A = {k: np.concatenate(v) for k, v in N.items()}; I = np.concatenate([J[0], np.array(neuf, int).reshape(-1, 3)]); return tasser(A, I)
def tasser(A, I): u, inv = np.unique(I, return_inverse=True); return {k: v[u] for k, v in A.items()}, inv.reshape(-1, 3)
def joindre(L):
    n, J = 0, []
    for A, I in L: J.append(I + n); n += len(A["POSITION"])
    return {k: np.concatenate([A[k] for A, _ in L]) for k in L[0][0]}, np.concatenate(J)
def pieces(P, I): # morceaux d'un seul tenant
    _, w = np.unique(np.round(P, 3), axis=0, return_inverse=True); w = w.ravel(); par = np.arange(w.max() + 1)
    while True:
        m = np.minimum.reduce(par[w[I]], axis=1); q = par.copy(); [np.minimum.at(q, w[I[:, c]], m) for c in range(3)]; q = q[q]
        if (q == par).all(): return par[w[I[:, 0]]]
        par = q
def grandir(k, but, part):
    f = os.path.join(KIT, k + ".glb"); j, A, I = lire(f); P = A["POSITION"]; haut = float(P[:, 1].max())
    if j["asset"].get("extras", {}).get("etages"): return j["asset"]["extras"]["etages"]
    y1, h = FORCE[k] if k in FORCE else etage(P, I)[1:]; n = max(1, round((but - haut) / h)); y2 = y1 + h
    h = round(h / .05) * .05; lot = pieces(P, I); bas, tranche, toit, long_ = [], [], [], []
    for l in np.unique(lot):
        J = I[lot == l]; y = P[np.unique(J), 1]; a, b = y.min(), y.max(); m = (a + b) / 2
        if a < y1 - .02 and b > y2 + .02: long_.append(J)
        elif m < y1: bas.append(J)
        elif m < y2: tranche.append(J)
        else: toit.append(J)
    vide = np.zeros((0, 3), int); g = lambda L: np.concatenate(L) if L else vide; out = []
    R = round(part * n)
    def marquer(A_, r): # UV2.y : rang depuis le haut + hauteur d'étage ; UV2.x : nature + nombre d'étages qui peuvent manquer
        u = A_["TEXCOORD_1"]; u[:, 0] = np.where(r > 0, (np.floor(u[:, 0] * 32) + .25 + R / 64) / 32, u[:, 0]); u[:, 1] = np.where(r > 0, r + round(h / .05) / 160, 0)
    def mettre(A_, I_, dy, r):
        if not len(I_): return
        A_, I_ = tasser(A_, I_); A_ = {q: v.copy() for q, v in A_.items()}; A_["POSITION"][:, 1] += dy; marquer(A_, np.full(len(A_["POSITION"]), r if part else 0)); out.append((A_, I_))
    Al, Il = tasser(A, g(long_)) if long_ else (A, vide)
    mettre(A, g(bas), 0, 0); mettre(A, g(toit), n * h, 99)
    if len(Il): mettre(*couper(Al, Il, y1, False), 0, 0); mettre(*couper(Al, Il, y1, True), n * h, 99); ml = couper(*couper(Al, Il, y1, True), y2, False)
    if len(Il): # un mur nu entre les deux planchers s'étire d'un seul tenant ; le reste se recopie
        Am, Im = ml; lm = pieces(Am["POSITION"], Im); rep = []
        for l in np.unique(lm):
            J = Im[lm == l]; y = Am["POSITION"][np.unique(J), 1]
            if (np.minimum(np.abs(y - y1), np.abs(y - y2)) < .012).all():
                B, J = tasser(Am, J); B = {q: v.copy() for q, v in B.items()}; c = B["POSITION"][:, 1] > y1 + h / 2; B["POSITION"][c, 1] += (n - 1) * h; marquer(B, np.where(c & bool(part), 99, 0)); out.append((B, J))
            else: rep.append(J)
        Il = g(rep); ml = (Am, Il)
    petit = lambda J: np.ptp(P[np.unique(J)], axis=0).max() < .55
    def leger(J): # dans les étages hauts : sans la tranche des cadres de fenêtre ni les bouts de barreaux, invisibles d'en bas
        t = np.sort(np.ptp(P[np.unique(J)], axis=0)); c = np.cross(P[J[:, 1]] - P[J[:, 0]], P[J[:, 2]] - P[J[:, 0]]); q = np.linalg.norm(c, axis=1) + 1e-12
        if t[0] < .09 and t[1] > .3 and len(J) > 6: return J[np.abs(c[:, np.argmin(np.ptp(P[np.unique(J)], axis=0))]) / q > .5]
        return J[q > .009] if len(J) >= 12 else J
    fins = [leger(J) for J in tranche]
    for e in range(n + 1): # n étages ajoutés, et celui d'origine sous le toit
        y0 = y1 + e * h; L = g([F if y0 > 13 else J for J, F in zip(tranche, fins) if y0 < 34 or not petit(J)]); mettre(A, L, e * h, n - e if e < n else 99)
        if len(Il) and e < n: mettre(*ml, e * h, n - e)
    B, J = joindre(out); j["asset"].setdefault("extras", {})["etages"] = r = dict(comble=1, n=n, h=round(h, 2), y=y1, part=part, avant=round(haut, 2), haut=round(float(B["POSITION"][:, 1].max()), 2)); ecrire(f, j, B, J); print("%-18s %5.1f -> %5.1f m, %2d étages de %.2f, %d -> %d faces" % (k, haut, r["haut"], n, h, len(I), len(J))); return r
def combler(k): # modèles agrandis avant cette correction : l'étage juste sous le toit n'avait ni fenêtres ni balcons
    f = os.path.join(KIT, k + ".glb"); j, A, I = lire(f); e = j["asset"]["extras"]["etages"]
    if e.get("comble"): return
    n, y1 = e["n"], e["y"]; h = round(e["h"] / .05) * .05; P = A["POSITION"]; u = A["TEXCOORD_1"]; lot = pieces(P, I); a, b = y1 + (n - 1) * h, y1 + n * h; L = []
    for l in np.unique(lot):
        J = I[lot == l]; y = P[np.unique(J), 1]; m = (y.min() + y.max()) / 2
        if a <= m < b and np.ptp(y) < h + .05: L.append(J)
    e["comble"] = 1
    if L:
        B, J = tasser(A, np.concatenate(L)); B = {q: v.copy() for q, v in B.items()}; B["POSITION"][:, 1] += h
        if e["part"]: B["TEXCOORD_1"][:, 1] = 99 + round(h / .05) / 160
        A, I = joindre([(A, I), (B, J)])
    ecrire(f, j, A, I); print("%-18s étage sous le toit : %d faces" % (k, sum(map(len, L))))
def monument(k, l, h):
    f = os.path.join(KIT, k + ".glb"); j, A, I = lire(f)
    if "taille" in j["asset"].get("extras", {}): return
    A["POSITION"] = (A["POSITION"] * np.array([l, h, l])).astype("f4"); n = A["NORMAL"] / np.array([l, h, l]); A["NORMAL"] = (n / np.linalg.norm(n, axis=1, keepdims=True).clip(1e-9)).astype("f4"); j["asset"].setdefault("extras", {})["taille"] = [l, h]; ecrire(f, j, A, I)
def retrait(R, graine): return np.floor(graine * (R + .999)) # étages en moins, même calcul que dans bati.gdshader
def donnees(E): # gabarits, enseignes, boîtes lointaines
    ch = lambda n: os.path.join(G, "donnees", n); F = json.load(open(ch("lieux.json"))); D = json.load(open(ch("lome.json")))
    if D.get("grandi"): return print("données déjà faites")
    av = {k: list(v) for k, v in F.items()}
    deja = F["immeuble_1"][4] > 30 # gabarits déjà agrandis : on ne regarde plus que le décor
    if not deja:
        for k, e in E.items():
            F[k][4] = e["haut"]; q = F.get("ens:" + k)
            if q and q[2] > e["y"]: q[2] = round(q[2] + e["n"] * e["h"], 2)
        for k, (l, h) in MONUMENT.items():
            F[k][:4] = [round(v * l, 2) for v in F[k][:4]]; F[k][4] = round(F[k][4] * h, 2); q = F.get("ens:" + k)
            if q: q[:3] = [q[0] * l, q[1] * l, round(q[2] * h, 2)]
    for k in F:
        if len(F[k]) == 5 and ":" not in k: F[k].append(int(av[k][4] < 11))
    L = np.frombuffer(zlib.decompress(open(ch("decor.bin"), "rb").read()), "<f4").reshape(-1, 20).copy(); dec = {k: (v[0], sum(v[3::3])) for k, v in D["decor"].items()}
    lieu = {}; [lieu.setdefault((round(r[1], 1), round(r[2], 1)), r) for r in D["reperes"]]
    M = [(k, r[1], r[2], r[3]) for r in D["reperes"] for k in [r[0]]]; 
    for k, (o, n) in dec.items(): M += [(k, L[i, 3], L[i, 11], math.atan2(L[i, 2], L[i, 0])) for i in range(o, o + n)] if "ens:" + k in F else []
    nb = 0
    for q in D["enseignes"]["liste"]: # chaque enseigne retrouve son bâtiment
        for k, x, y, a in M:
            z, w = av.get("ens:" + k), F.get("ens:" + k)
            if not z or z[2] == w[2] and z[1] == w[1] or abs(x - q[0]) > 60 or abs(y - q[2]) > 60: continue
            P = lambda z_: (x + math.cos(a) * z_[0] + math.sin(a) * (.06 - z_[1]), z_[2] + z_[4] / 2, y - math.sin(a) * z_[0] + math.cos(a) * (.06 - z_[1]))
            if math.dist(P(z), q[:3]) < .25: q[:3] = [round(float(v), 4) for v in P(w)]; nb += 1; break
    # la moitié des maisons basses deviennent des villas à étages, au même endroit
    V = {}; R = np.random.default_rng(5)
    for k, v in D["decor"].items():
        o = v[0]
        for i in range(1, len(v), 3): V.setdefault(k, {})[(v[i], v[i + 1])] = L[o:o + v[i + 2]]; o += v[i + 2]
    for i in range(1, 7):
        k = f"maison_{i}"; cs = V[k]
        for c, q in list(cs.items()):
            m = R.random(len(q)) < .55; t = f"villa_{1 + (i + c[0] + c[1]) % 4}"
            if m.any(): a = V[t].get(c); V[t][c] = np.concatenate([a, q[m]]) if a is not None else q[m]; cs[c] = q[~m]
            if not len(cs[c]): del cs[c]
    S, idx, n_, cen = [], {}, 0, {}
    FL = json.load(open(ch("loin.json"))); NOMS = sorted(k for k in V if FL.get(k) and FL[k]["boite"] and not F[k][4] < 1 and k.split("_")[0] not in ("cloture", "cocotier", "palmier", "manguier", "flamboyant", "lampe", "poteau", "cable", "feu", "kiosque", "v", "herbe", "haie", "moto", "panneau", "parasol", "etal", "pirogue", "conteneurs", "o", "p")) # façades peintes des boîtes lointaines (essai « facades »)
    for k, cs in V.items():
        d0 = []
        for c in sorted(cs, key=lambda c: (c[1], c[0])):
            q = cs[c]; d0 += [*c, len(q)]; S.append(q); n_ += len(q); l = FL.get(k)
            if l and l["boite"] and not F[k][4] < 1:
                b = av[k]; u, v = (b[0] + b[2]) / 2, -(b[1] + b[3]) / 2; ca, sa = q[:, 0], q[:, 2]
                for x, y, c_, s_, g, *te in zip(q[:, 3], q[:, 11], ca, sa, q[:, 19], q[:, 16], q[:, 17], q[:, 18]): cen.setdefault((round((x + c_ * u + s_ * v) * 2), round((y - s_ * u + c_ * v) * 2)), []).append((x, y, k, g, c_, s_, te))
        idx[k] = [n_ - sum(len(cs[c]) for c in cs), *d0]
    loin, perdu = [], 0
    for g in D["loin"]:
        q = L[g[3]:g[3] + g[4]].copy()
        if g[0] == 0:
            for r in q:
                a, b = round(r[3] * 2), round(r[11] * 2); t = [z for i in range(-5, 6) for j in range(-5, 6) for z in cen.get((a + i, b + j), ()) if abs(z[3] - r[19]) < .003]
                if not t: perdu += 1; continue
                x, y, k, gr, c_, s_, te = t[0]; f = F[k]; h = f[4]; e = E.get(k)
                if e and e["part"]: h -= retrait(round(e["part"] * e["n"]), gr) * e["h"]
                u, v, lx, ly = (f[0] + f[2]) / 2, -(f[1] + f[3]) / 2, f[2] - f[0], f[3] - f[1]; lx, ly, h = (1.3, 9.6, .78) if k == "pirogue" else (lx, ly, h); r[[0, 2, 3, 5, 8, 10, 11]] = [c_ * lx, s_ * ly, x + c_ * u + s_ * v, h, -s_ * lx, c_ * ly, y - s_ * u + c_ * v]
                r[15] = 0 if F[k][5] else 1 # petits bâtiments : vrais modèles seulement de près
                if k in NOMS: r[15] += 2 * (1 + NOMS.index(k)); r[12:15] = te # numéro de façade, et la teinte propre à ce bâtiment
                if k.startswith("villa_") and int(r[18]) == 1: r[18] -= 1
            q = q[np.argsort(q[:, 5] < 11, kind="stable")]
        loin.append([*g[:3], n_, len(q), int((q[:, 5] >= 11).sum()) if g[0] == 0 else len(q)]); S.append(q); n_ += len(q)
    X = np.round(np.concatenate(S) * 512) / 512; open(ch("decor.bin"), "wb").write(zlib.compress(X.astype("<f4").tobytes(), 9)); D.update(facades=NOMS, decor=idx, loin=loin, lignes=n_, grandi=1)
    json.dump(D, open(ch("lome.json"), "w"), separators=(",", ":"), ensure_ascii=False); json.dump(F, open(ch("lieux.json"), "w"), separators=(",", ":"), ensure_ascii=False); print("lignes", n_, "enseignes déplacées", nb, "boîtes sans bâtiment", perdu)
if __name__ == "__main__":
    E = {k: grandir(k, b, p) for k, (b, p) in BUT.items() if k not in ENTRER}
    for k in E: combler(k)
    for k, v in MONUMENT.items(): k in ENTRER or monument(k, *v)
    donnees(E)
