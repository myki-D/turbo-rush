# Version très simple de chaque modèle pour le lointain : gabarit, couleurs moyennes des murs et du toit. Écrit godot/donnees/loin.json (à lancer après lome.py, avant ville_lome.py).
import json, struct, glob, os, numpy as np
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot"); F = json.load(open(G + "/donnees/lieux.json")); R = {}
TY = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NB = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
for p in glob.glob(G + "/modeles/kit/*.glb"):
    k = os.path.basename(p)[:-4]; f = open(p, "rb").read(); n = struct.unpack("<I", f[12:16])[0]; j = json.loads(f[20:20 + n]); b = f[28 + n:]
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = np.dtype(TY[a["componentType"]]); c = NB[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride") or t.itemsize * c; x = np.ndarray((a["count"], c), t, b, o, (s, t.itemsize)).astype(float)
        return x / {"u1": 255, "<u2": 65535}.get(TY[a["componentType"]], 1) if a.get("normalized") else x
    mur, toit, am, at, teinte, tole, feu = np.zeros(3), np.zeros(3), 1e-9, 1e-9, 0, 0, None
    for q in j["meshes"][0]["primitives"]:
        A = q["attributes"]; V = acc(A["POSITION"]); I = acc(q["indices"]).astype(int).reshape(-1, 3); 
        if "COLOR_0" not in A or "TEXCOORD_1" not in A: continue
        C = acc(A["COLOR_0"])[:, :3]; m = np.floor(acc(A["TEXCOORD_1"])[:, 0] * 32).astype(int); c = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); s = np.linalg.norm(c, axis=1) / 2 + 1e-12; ny = c[:, 1] / s / 2; cc = C[I].mean(1); mm = m[I[:, 0]]
        x = np.abs(ny) < .4; x &= mm != 3; mur += (cc[x] * s[x, None]).sum(0); am += s[x].sum(); teinte += s[x & (mm == 1)].sum(); x = ny > .25; toit += (cc[x] * s[x, None]).sum(0); at += s[x].sum(); tole += s[x & np.isin(mm, [4, 9, 18])].sum()
    R[k] = {"mur": [round(float(v), 4) for v in mur / am], "toit": [round(float(v), 4) for v in toit / at], "teinte": int(teinte > am * .35), "pente": int(tole > at * .4), "boite": F.get(k)}
json.dump(R, open(G + "/donnees/loin.json", "w"), separators=(",", ":")); print(len(R), {k: (v["teinte"], v["pente"]) for k, v in list(R.items())[:12]})
