# Refait seulement les poses de gens.bin (gestes ajoutés dans poses.py), sans refabriquer les corps : il faut les corps gardés par gens.py (GENS_CACHE).
# Usage : python3 outils/gestes.py <dossier du cache>
import sys, os, json, math, struct, pickle
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(ICI, "..", "godot", "donnees", "gens.bin"); PARENT = [-1, 0, 1, 2, 2, 2, 4, 5, 6, 7, 0, 0, 10, 11, 12, 13]
exec(open(os.path.join(ICI, "poses.py"), encoding="utf-8").read())
d = open(F, "rb").read(); n = struct.unpack("<I", d[:4])[0]; t = json.loads(d[4:4 + n]); corps = d[4 + n:]; blobs = b""; t["anim"] = ANIM
for nom, r in t["modeles"].items():
    niv, J, ht, traits, J0_, B_ = pickle.load(open(os.path.join(sys.argv[1], nom + ".pkl"), "rb")); W_ = niv[1][3] / niv[1][3].sum(1, keepdims=True); M, pas_ = poses(J, niv[1][0], W_, J0_, B_)
    a = min(x["debut"] for x in r["niveaux"]); m = corps[a:r["poses"]]; av = np.frombuffer(corps, "<f2", r["rangs"] * 16 * 12, r["poses"]).reshape(r["rangs"], -1); print(nom, "écart avec les anciens gestes :", float(np.abs(av - M.astype("<f2").reshape(len(M), -1)[:len(av)]).max()))
    for x in r["niveaux"]: x["debut"] += len(blobs) - a
    blobs += m; r["foulee"] = pas_; r["poses"] = len(blobs); r["rangs"] = len(M); blobs += M.astype("<f2").tobytes(); blobs += b"\0" * (-len(blobs) % 4)
h = json.dumps(t).encode(); h += b" " * (-len(h) % 4); open(F, "wb").write(struct.pack("<I", len(h)) + h + blobs); print(len(ANIM), "gestes,", len(A), "poses,", len(blobs) // 1024, "ko")
