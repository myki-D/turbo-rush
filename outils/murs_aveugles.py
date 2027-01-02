# Côtés d'immeubles restés sans fenêtre : on marque leurs sommets, et bati.gdshader y dessine des fenêtres avec leurs pièces, sans un triangle de plus.
# Usage : python outils/murs_aveugles.py   (après grandir.py et ombrer.py ; une seule fois, marque asset.extras.aveugles ; puis sh outils/facades.sh)
# Marque : matière 28 à 31 (enduit teinté, enduit, béton, brique) ; UV = (colonne + 64 x nombre d'étages, étage depuis le sol).
import json, struct, os, sys, numpy as np
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "modeles", "kit"); VERS = {1: 28, 2: 29, 7: 30, 6: 31}
NOMS = "appart_djidjole hotel hotel_brique hotel_grand hotel_petit immeuble_etroit_1 immeuble_etroit_2 immeuble_loggias immeuble_barre commissariat clinique ecole universite tour_verre villa_cube villa_portail maison_anges immeuble_djidjole immeuble_carrele coin_orange boutique".split()
TYPES = {5126: "f4", 5123: "u2", 5121: "u1", 5125: "u4"}; NB = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def faire(nom):
    f = os.path.join(K, nom + ".glb"); b = bytearray(open(f, "rb").read()); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); D = b[28 + n:]; ex = j["asset"].setdefault("extras", {}) or {}; j["asset"]["extras"] = ex
    if "aveugles" in ex: return print(nom, "déjà fait")
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t, c = np.dtype(TYPES[a["componentType"]]), NB[a["type"]]; return np.ndarray((a["count"], c), t, D, v.get("byteOffset", 0) + a.get("byteOffset", 0), (v.get("byteStride") or c * t.itemsize, t.itemsize))
    p, = j["meshes"][0]["primitives"]; A = {k: acc(i) for k, i in p["attributes"].items()}; P, U, U2 = A["POSITION"], A["TEXCOORD_0"], A["TEXCOORD_1"]; T = acc(p["indices"]).astype(int).reshape(-1, 3)
    e = ex.get("etages") or {"h": 3.1, "y": 3.1}; h, y = e["h"], e["y"]; rang = np.floor(U2[:, 1]); ids = np.floor(U2[:, 0] * 32).astype(int); nb = np.round((U2[:, 0] * 32 % 1 - .25) * 64)[rang > 0]; nb = nb.min() if len(nb) else 0
    a, c, d = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; N = np.cross(c - a, d - a); S = np.linalg.norm(N, axis=1); N /= np.maximum(S, 1e-9)[:, None]; S /= 2; N *= np.where((N * A["NORMAL"][T[:, 0]]).sum(1) < 0, -1, 1)[:, None]; m = ids[T[:, 0]]; murs = {}; faits = []
    for t in np.nonzero(np.isin(m, list(VERS)) & (np.abs(N[:, [0, 2]]).max(1) > .999) & (S > .02))[0]: ax = 0 if abs(N[t, 0]) > .5 else 2; s = np.sign(N[t, ax]); murs.setdefault((ax, int(s), round(float(a[t, ax]) / .05), int(m[t])), []).append(t)
    for (ax, s, _, g), L in murs.items():
        u = 2 - ax; V = np.unique(T[L]); u0, u1, z0, z1 = P[V, u].min(), P[V, u].max(), P[V, 1].min(), P[V, 1].max(); aire = S[L].sum()
        if u1 - u0 < 3.2 or z1 - z0 < 5 or aire < .45 * (u1 - u0) * (z1 - z0) or aire < 25: continue
        av = (a[:, ax] - P[V[0], ax]) * s; dans = (av > -.3) & (av < 1.3) & (P[T][:, :, u].min(1) > u0 - .1) & (P[T][:, :, u].max(1) < u1 + .1) & (N[:, ax] * s > .5) & np.isin(m, [3, 12, 17, 20, 23]); pris = S[dans].sum() / aire
        if pris > .02: continue
        nc = max(1, int((u1 - u0) / 3.15)); nt = int((z1 - y) / h + 1.12); U[V, 0] = (P[V, u] - u0) / (u1 - u0) * nc + 64 * nt; U[V, 1] = (P[V, 1] - y) / h + 1; U2[V, 0] = (VERS[g] + .25 + nb / 64) / 32
        faits.append(f"{'xyz'[ax]}{'+' if s > 0 else '-'} {u1 - u0:.0f}x{z1 - z0:.0f}m {nc}x{nt}")
    ex["aveugles"] = len(faits); t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); faits and open(f, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(D)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(D), 0x004E4942) + D); print(nom, faits)
if __name__ == "__main__": [faire(k) for k in sys.argv[1:] or NOMS]
