# Prépare les fichiers du projet Godot (dossier godot/) à partir des mêmes modèles Blender que le jeu web.
# Usage (Python avec bpy 4.5) :
#   python outils/vers_godot.py                 tout refaire
#   python outils/vers_godot.py voitures|voiture:x70|kit|quartier|sons|textures     une seule étape
# Le kit vient de outils/ville.blend (collection KIT) : modifier les modèles là, relancer « kit », c'est à jour dans Godot.
import os, sys, math, json, random, re
import bpy, numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(ICI, "..", "godot")
def source(f): return open(os.path.join(ICI, f), encoding="utf-8").read().split("if __name__ ==")[0]
def glb(chemin, objs, couleurs=False):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=chemin, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_animations=False, export_texcoords=False, export_vertex_color="ACTIVE" if couleurs else "NONE", export_all_vertex_colors=False)

# ------------------------------------------------------------------ voiture : pleine qualité, roues séparées, avant vers -Z dans Godot
def voiture(cle="t2"):
    e = {"__name__": "voitures", "__file__": os.path.join(ICI, "voitures_sapy.py")}; exec(source("voitures_sapy.py"), e); racine = e["construire"](cle); bpy.context.view_layer.update()
    T = Matrix.Rotation(math.pi / 2, 4, "Z"); dg = bpy.context.evaluated_depsgraph_get(); C = bpy.data.collections.new("export"); bpy.context.scene.collection.children.link(C); corps, sortie = [], []
    for o in [o for o in racine.all_objects if o.type == "MESH"]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); roue = o.name.startswith("Roue_"); M = o.matrix_world.copy()
        for m in me.materials: m.name = m.name.split(".")[0]
        if roue: c = M.translation.copy(); M.translation = (0, 0, 0); me.transform(T @ M); n = bpy.data.objects.new(o.name.split(".")[0] + "_g", me); n.location = T @ c; sortie.append(n)
        else: me.transform(T @ M); n = bpy.data.objects.new("c", me); corps.append(n)
        C.objects.link(n)
    bpy.ops.object.select_all(action="DESELECT")
    for o in corps: o.select_set(True)
    bpy.context.view_layer.objects.active = corps[0]; bpy.ops.object.join(); corps[0].name = "Caisse_g"; os.makedirs(os.path.join(G, "modeles", "voitures"), exist_ok=True); glb(os.path.join(G, "modeles", "voitures", cle + ".glb"), [corps[0]] + sortie)
    P = np.array([v.co for v in corps[0].data.vertices]); print("FICHE " + json.dumps(dict(cle=cle, nom=e["NOMS"][cle], boite=[round(float(x), 3) for x in (*P.min(0), *P.max(0))], rayon=round(e["RP"], 3), essieu=round(e["EMP"] / 2, 3), voie=round(e["YR"], 3), faces=len(corps[0].data.polygons))))
def voitures(): # les 11, quatre à la fois, puis la fiche technique reprise du jeu web
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    s = open(os.path.join(ICI, "..", "index.html"), encoding="utf-8").read(); L = re.findall(r'\{ name: "([^"]+)", style: "\w+", body: "(\w+)", color: "(#\w+)".*?vmax: ([\d.]+), accel: ([\d.]+), grip: ([\d.]+), turn: ([\d.]+), mass: ([\d.]+)', s)
    e = {"__name__": "voitures", "__file__": os.path.join(ICI, "voitures_sapy.py")}; exec(source("voitures_sapy.py"), e); cles = {n: c for c, n in e["NOMS"].items()}; L = [x for x in L if x[0] in cles]
    def une(x):
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "voiture:" + cles[x[0]]], capture_output=True, text=True); t = [l for l in r.stdout.splitlines() if l.startswith("FICHE ")]
        if not t: raise RuntimeError(x[0] + "\n" + r.stderr[-1500:])
        k, a = (1.22, 1.2) if x[1] in ("box", "pickup") else (1, 1); return {**json.loads(t[0][6:]), "couleur": x[2], "vmax": round(float(x[3]) * k / 610 * 70, 1), "accel": round(float(x[4]) * a / 474 * 52, 1), "adherence": float(x[5]), "braquage": float(x[6]), "masse": float(x[7])}
    with ThreadPoolExecutor(4) as t: F = list(t.map(une, L))
    json.dump(F, open(os.path.join(G, "donnees", "voitures.json"), "w"), indent=1, ensure_ascii=False)
    for f in F: print(f["nom"], f["faces"], "faces", "%.2f m" % (f["boite"][4] - f["boite"][1]), "%d km/h" % (f["vmax"] * 3.6))

# ------------------------------------------------------------------ kit : un fichier par modèle, couleurs dans les sommets, une surface par nature de matière
NATURE = ["uni", "mur", "feuille", "vitre", "tole", "masse"]
def ouvrir_kit():
    e = {"__name__": "ville", "__file__": os.path.join(ICI, "ville_procedurale.py")}; exec(source("ville_procedurale.py"), e); bpy.ops.wm.open_mainfile(filepath=os.path.join(ICI, "ville.blend")); return e["MAT"], [o for o in bpy.data.collections["KIT"].objects if o.type == "MESH" and "_" in o.name]
def kit():
    MAT, objs = ouvrir_kit(); dg = bpy.context.evaluated_depsgraph_get(); C = bpy.data.collections.new("export"); bpy.context.scene.collection.children.link(C); fiches = {}
    for m in list(bpy.data.materials): m.name = "src_" + m.name # libère les noms « mur », « vitre »…
    nat = [bpy.data.materials.new("nature_" + n) for n in NATURE]
    for m, n in zip(nat, NATURE): m.name = n; m.use_nodes = True
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(Matrix.Translation(-o.matrix_basis.translation) @ o.matrix_basis); cols, ks = [], []
        for m in me.materials:
            nm = m.name[4:].split(".")[0]
            if nm in MAT: h, k = MAT[nm]; c = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]
            else: b = m.node_tree and m.node_tree.nodes.get("Principled BSDF"); c = list(b.inputs["Base Color"].default_value if b else m.diffuse_color)[:3]; k = 0
            cols.append(c + [1]); ks.append(k)
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); idx = [p.material_index for p in me.polygons]
        for p in me.polygons:
            for li in p.loop_indices: at.data[li].color = cols[p.material_index] if cols else (1, 1, 1, 1)
        me.color_attributes.active_color = at; pres = sorted(set(ks[i] for i in idx)); me.materials.clear()
        for k in pres: me.materials.append(nat[k])
        for p, i in zip(me.polygons, idx): p.material_index = pres.index(ks[i])
        n = bpy.data.objects.new(o.name + "_g", me); C.objects.link(n); glb(os.path.join(G, "modeles", "kit", o.name + ".glb"), [n], True)
        P = np.array([v.co for v in me.vertices]); em = list(o["emprise"]) if "emprise" in o else [float(np.ptp(P[:, 0])), float(np.ptp(P[:, 1])), float(P[:, 2].max())]; fiches[o.name] = [round(x, 2) for x in em]
    json.dump(fiches, open(os.path.join(G, "donnees", "kit.json"), "w"), indent=0); print(len(fiches), "modèles")

# ------------------------------------------------------------------ quartier : carte des routes et scène Godot modifiable
def quartier(nom="Tokoin", graine=4):
    s = open(os.path.join(ICI, "..", "index.html"), encoding="utf-8").read(); pts = json.loads(re.search(r'name: "%s".*?pts: (\[\[.*?\]\])' % nom, s, re.S).group(1)); fiches = json.load(open(os.path.join(G, "donnees", "kit.json"))); R = random.Random(graine)
    P = np.array(pts, float) * .21; P -= (P.max(0) + P.min(0)) / 2; n = len(P); L = []
    for i in range(n): # courbe lissée, comme dans le jeu web
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        for t in np.arange(0, 1, 1 / 80): L.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    L = np.array(L); seg = np.linalg.norm(np.roll(L, -1, 0) - L, axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); tot = cum[-1]; N = int(tot); u = np.arange(N) * tot / N; LL = np.vstack([L, L[:1]]); S = np.stack([np.interp(u, cum, LL[:, k]) for k in (0, 1)], 1); D = np.roll(S, -1, 0) - np.roll(S, 1, 0); D /= np.linalg.norm(D, axis=1)[:, None]; pas = tot / N
    RL, AV, RU = 12.5, 9.5, 7.; m = 85; x0, y0 = P.min(0) - m; x1, y1 = P.max(0) + m; bord = 40
    rues = [(x0, y0, x1, y0, AV), (x0, y1, x1, y1, AV), (x0, y0, x0, y1, AV), (x1, y0, x1, y1, AV)]
    for ax, val, sg in ((0, x0, -1), (0, x1, 1), (1, y0, -1), (1, y1, 1)):
        best = None
        for i in range(0, N, 2):
            ln = abs(S[i][ax] - val); cr = abs(D[i][1 - ax])
            if cr < .75: continue
            q = S[i].copy(); q[ax] = val; pas_libre = any(np.min(np.linalg.norm(S - (S[i] + (q - S[i]) * t), axis=1)) < RL + RU + 6 for t in np.linspace(42 / max(ln, 43), 1, 12))
            if not pas_libre and (best is None or ln + (1 - cr) * 300 < best[0]): best = (ln + (1 - cr) * 300, *S[i], *q)
        if best: rues.append((*best[1:], RU))
    # carte : R écart au milieu du circuit, V distance le long du circuit, B distance au bord de la rue la plus proche, A écart au milieu de cette rue
    res = .5; ox, oy = x0 - bord, y0 - bord; w, h = int((x1 - x0 + 2 * bord) / res), int((y1 - y0 + 2 * bord) / res); X, Y = np.meshgrid(ox + (np.arange(w) + .5) * res, oy + (np.arange(h) + .5) * res); d2 = np.full((h, w), 1e9); lat = np.full((h, w), 99.); arc = np.zeros((h, w))
    for i in range(N):
        cx, cy = S[i]; a, b = int((cx - ox) / res), int((cy - oy) / res); k = 64; sl = np.s_[max(0, b - k):b + k, max(0, a - k):a + k]; dx, dy = X[sl] - cx, Y[sl] - cy; q = dx * dx + dy * dy; t = q < d2[sl]; d2[sl] = np.where(t, q, d2[sl]); lat[sl] = np.where(t, -dx * D[i][1] + dy * D[i][0], lat[sl]); arc[sl] = np.where(t, i * pas + dx * D[i][0] + dy * D[i][1], arc[sl])
    lat = np.where(d2 > 31 ** 2, np.where(lat < 0, -99, 99), np.sign(lat) * np.maximum(np.abs(lat), np.sqrt(d2) * (np.sqrt(d2) > 25))); br = np.full((h, w), 99.); mi = np.full((h, w), 99.)
    for ax, ay, bx, by, hw in rues:
        ln = math.hypot(bx - ax, by - ay); c, si = (bx - ax) / ln, (by - ay) / ln; U = (X - ax) * c + (Y - ay) * si; W = -(X - ax) * si + (Y - ay) * c; e = np.maximum(np.abs(W) - hw, np.maximum(-U - hw, U - ln - hw)); t = e < br; br = np.where(t, e, br); mi = np.where(t, W, mi)
    croise = np.zeros((h, w), int)
    for ax, ay, bx, by, hw in rues[:4] + rues[4:]: # pas de lignes peintes dans les carrefours
        ln = math.hypot(bx - ax, by - ay); c, si = (bx - ax) / ln, (by - ay) / ln; U = (X - ax) * c + (Y - ay) * si; W = -(X - ax) * si + (Y - ay) * c; croise += (np.abs(W) < hw + 2) & (U > -hw - 2) & (U < ln + hw + 2)
    mi = np.where(croise > 1, 50, mi); import zlib; open(os.path.join(G, "donnees", nom.lower() + ".bin"), "wb").write(zlib.compress(np.stack([lat, arc, br, mi], -1).astype("<f2").tobytes(), 9))
    # bâtiments et plantes
    B, V = [], []; Sx = S[::3]
    def bord_route(x, y): return min(float(np.min(np.hypot(Sx[:, 0] - x, Sx[:, 1] - y))) - RL, *(max(abs(-(x - a) * (d - b) + (y - b) * (c - a)) / math.hypot(c - a, d - b) - hw, -((x - a) * (c - a) + (y - b) * (d - b)) / math.hypot(c - a, d - b) - hw, ((x - a) * (c - a) + (y - b) * (d - b)) / math.hypot(c - a, d - b) - math.hypot(c - a, d - b) - hw) for a, b, c, d, hw in rues))
    def fam(f): return R.choice([k for k in fiches if k.rsplit("_", 1)[0] == f])
    def coins(x, y, a, lx, ly, g=0): c, si = math.cos(a), math.sin(a); return [(x + c * i * (lx / 2 + g) + si * j * (ly / 2 + g), y - si * i * (lx / 2 + g) + c * j * (ly / 2 + g)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, -1), (0, 1), (-1, 0), (1, 0))]
    def pose(k, x, y, a, ecart): # a : façade tournée vers (sin a, cos a)
        lx, ly, hh = fiches[k]; r = math.hypot(lx, ly) / 2
        if not (x0 - 32 < x < x1 + 32 and y0 - 32 < y < y1 + 32) or any(bord_route(*q) < ecart for q in coins(x, y, a, lx, ly)): return False
        for bx, by, ba, bl, bp, br_ in B:
            if math.hypot(bx - x, by - y) > r + br_: continue
            for A1, A2 in (((x, y, a, lx, ly), (bx, by, ba, bl, bp)), ((bx, by, ba, bl, bp), (x, y, a, lx, ly))):
                Q, O = coins(*A1, .6), coins(*A2); c, si = math.cos(A1[2]), math.sin(A1[2])
                if any(max(c * (q[k_][0] - A1[0]) * 1 - si * (q[k_][1] - A1[1]) for k_ in range(4)) < -A1[3] / 2 - .6 or min(c * (q[k_][0] - A1[0]) - si * (q[k_][1] - A1[1]) for k_ in range(4)) > A1[3] / 2 + .6 or max(si * (q[k_][0] - A1[0]) + c * (q[k_][1] - A1[1]) for k_ in range(4)) < -A1[4] / 2 - .6 or min(si * (q[k_][0] - A1[0]) + c * (q[k_][1] - A1[1]) for k_ in range(4)) > A1[4] / 2 + .6 for q in (O,)): break
            else: return False
        B.append((x, y, a, lx, ly, r)); V.append((k, x, y, a, 1)); return True
    def rang(f, ln, hw, cotes, fams, trou, recul=4.2):
        for sd in cotes:
            p = 14.
            while p < ln - 8:
                k = fam(R.choice(fams)); lx, ly, _ = fiches[k]; x, y, c, si = f(p + lx / 2); nx, ny = -si * sd, c * sd; o = hw + recul + ly / 2; ok = pose(k, x + nx * o, y + ny * o, math.atan2(-nx, -ny), recul - 1.2); p += lx + R.uniform(*trou) if ok else 4
    def droite(q): ln = math.hypot(q[2] - q[0], q[3] - q[1]); c, si = (q[2] - q[0]) / ln, (q[3] - q[1]) / ln; return lambda p: (q[0] + c * p, q[1] + si * p, c, si), ln
    VILLE = ["immeuble"] * 4 + ["boutique"] * 3 + ["villa"] * 2 + ["tour"] * 2
    for q in rues: f, ln = droite(q); rang(f, ln, q[4], (-1, 1), VILLE, (1.5, 7))
    rang(lambda p: (*S[int(p / pas) % N], *D[int(p / pas) % N]), tot, RL, (-1, 1), VILLE + ["maison", "etal", "boutique"], (2, 16), 6.5)
    for _ in range(260): pose(fam(R.choice(["maison", "maison", "villa", "villa", "immeuble", "tour"])), R.uniform(x0, x1), R.uniform(y0, y1), R.choice([0, 1, 2, 3]) * math.pi / 2, 9)
    nb = len(V); T = []
    def plante(k, x, y, sc, ecart, a=None):
        r = 1.2 if "lamp" in k else 2.2
        if bord_route(x, y) < ecart or any(math.hypot(x - q[0], y - q[1]) < 5 for q in T) or any(abs(math.cos(b[2]) * (x - b[0]) - math.sin(b[2]) * (y - b[1])) < b[3] / 2 + r and abs(math.sin(b[2]) * (x - b[0]) + math.cos(b[2]) * (y - b[1])) < b[4] / 2 + r for b in B): return
        T.append((x, y)); V.append((k, x, y, R.uniform(0, 6.28) if a is None else a, sc))
    for q in rues: # lampadaires et arbres d'alignement
        f, ln = droite(q)
        for i in range(int(ln / 13)):
            for sd in (-1, 1): x, y, c, si = f(10 + i * 13); nx, ny = -si * sd, c * sd; lampe = (i + (sd > 0)) % 3 == 0; plante("lampadaire_1" if lampe else fam(R.choice(["palmier", "palmier", "arbre"])), x + nx * (q[4] + 1.5), y + ny * (q[4] + 1.5), 1 if lampe else R.uniform(.7, 1), .9, math.atan2(-nx, -ny) if lampe else None)
    for i in range(int(tot / 13)): # le circuit aussi
        q = S[int(i * 13 / pas) % N]; c, si = D[int(i * 13 / pas) % N]
        for sd in (-1, 1): nx, ny = -si * sd, c * sd; lampe = (i + (sd > 0)) % 3 == 0; plante("lampadaire_1" if lampe else fam(R.choice(["palmier", "palmier", "arbre"])), q[0] + nx * (RL + 2.6), q[1] + ny * (RL + 2.6), 1 if lampe else R.uniform(.7, 1.05), 1.9, math.atan2(-nx, -ny) if lampe else None)
    nT = len(T)
    for _ in range(2600):
        if len(T) > nT + 170: break
        k = fam(R.choice(["arbre"] * 5 + ["palmier"] * 3 + ["buisson"] * 4)); plante(k, R.uniform(x0 - 30, x1 + 30), R.uniform(y0 - 30, y1 + 30), R.uniform(.8, 1.35), 5)
    # tremplins : au milieu des boulevards
    tremplins = [((x0 + x1) / 2 - 60, y0, math.pi / 2), ((x0 + x1) / 2 + 60, y1, -math.pi / 2), (x0, (y0 + y1) / 2, 0.)]
    noms = sorted({v[0] for v in V}); t = ['[gd_scene load_steps=%d format=3]\n' % (len(noms) + 2), '[ext_resource type="Script" path="res://scripts/quartier.gd" id="q"]'] + ['[ext_resource type="PackedScene" path="res://modeles/kit/%s.glb" id="%s"]' % (k, k) for k in noms]
    i0 = int(np.argmin([abs(np.cross(D[i], D[(i + 40) % N])) + abs(np.cross(D[i - 20], D[i])) for i in range(N)])); dep = S[i0]; da = math.atan2(-D[i0][0], -D[i0][1])
    t.append('\n[node name="%s" type="Node3D"]\nscript = ExtResource("q")\nnom = "%s"\ncarte = "res://donnees/%s.bin"\ntaille = Vector2i(%d, %d)\norigine = Vector2(%.2f, %.2f)\nresolution = %s\ndepart = Vector3(%.2f, 0, %.2f)\nangle_depart = %.4f\nlongueur = %.2f\n' % (nom, nom, nom.lower(), w, h, ox, oy, res, *dep, da, tot))
    for g_, (a, b) in (("Batiments", (0, nb)), ("Plantes", (nb, len(V)))):
        t.append('[node name="%s" type="Node3D" parent="."]\n' % g_)
        for j, (k, x, y, a_, sc) in enumerate(V[a:b]): c, si = math.cos(a_) * sc, math.sin(a_) * sc; t.append('[node name="%s_%d" parent="%s" instance=ExtResource("%s")]\ntransform = Transform3D(%.4f, 0, %.4f, 0, %.4f, 0, %.4f, 0, %.4f, %.2f, 0, %.2f)\n' % (k, j, g_, k, c, si, sc, -si, c, x, y))
    t.append('[node name="Tremplins" type="Node3D" parent="."]\n')
    for j, (x, y, a_) in enumerate(tremplins): t.append('[node name="Tremplin_%d" type="Marker3D" parent="Tremplins"]\ntransform = Transform3D(%.4f, 0, %.4f, 0, 1, 0, %.4f, 0, %.4f, %.2f, 0, %.2f)\n' % (j, math.cos(a_), math.sin(a_), -math.sin(a_), math.cos(a_), x, y))
    os.makedirs(os.path.join(G, "quartiers"), exist_ok=True); open(os.path.join(G, "quartiers", nom.lower() + ".tscn"), "w").write("\n".join(t)); print(nom, "circuit %.0f m" % tot, "carte", w, h, nb, "bâtiments", len(V) - nb, "plantes", "rues", len(rues))
    json.dump(dict(circuit=[[round(float(a), 2), round(float(b), 2)] for a, b in S[::4]], rues=[[round(float(v), 2) for v in q] for q in rues]), open(os.path.join(G, "donnees", nom.lower() + ".json"), "w"))

# ------------------------------------------------------------------ sons fabriqués par calcul : moteur 4 cylindres, crissement, vent, choc
def sons():
    import wave
    sr = 32000; g = np.random.default_rng(3)
    def ecrire(n, x): x = np.clip(x / np.abs(x).max() * .85, -1, 1); w = wave.open(os.path.join(G, "sons", n + ".wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
    def boucle(x, f): k = np.linspace(0, 1, f); y = x[:-f].copy(); y[:f] = x[:f] * np.sqrt(k) + x[-f:] * np.sqrt(1 - k); return y
    def filtre(x, a, b): F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F *= 1 / (1 + (fr / b) ** 4) * (fr / a) ** 2 / (1 + (fr / a) ** 2); return np.fft.irfft(F, len(x))
    n = sr * 2; t = np.arange(n) / sr; f0 = 50.; x = np.zeros(n) # 3000 tr/min, longueur exacte de cycles : la boucle est parfaite
    for k in range(1, 60): x += np.sin(2 * np.pi * f0 * k / 2 * t + g.uniform(0, 6.28)) * (1.6 if k % 4 == 0 else .8 if k % 2 == 0 else .28) / (1 + (k / 11) ** 1.7)
    ecrire("moteur", np.tanh(x * .5) + .05 * filtre(g.standard_normal(n), 300, 2500) * (1 + np.sin(2 * np.pi * f0 * 2 * t)))
    n = sr * 2; f = sr // 4; b = g.standard_normal(n + f); ecrire("pneus", boucle(filtre(b, 700, 1500) + .5 * np.sin(2 * np.pi * np.cumsum(930 + 25 * filtre(g.standard_normal(n + f), 2, 9) / .02) / sr) * .3, f)); ecrire("vent", boucle(filtre(b, 90, 500), f))
    n = sr // 2; t = np.arange(n) / sr; ecrire("choc", filtre(g.standard_normal(n), 60, 1400) * np.exp(-t * 14) + 1.2 * np.sin(2 * np.pi * 62 * t) * np.exp(-t * 11)); print("sons ok")

# ------------------------------------------------------------------ textures qui se répètent sans raccord (bruit filtré par Fourier)
def textures():
    g = np.random.default_rng(7); os.makedirs(os.path.join(G, "textures"), exist_ok=True)
    def png(n, a): h, w = a.shape[:2]; im = bpy.data.images.new(n, w, h, alpha=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.clip(a[::-1], 0, 1).astype("f4").ravel()); im.filepath_raw = os.path.join(G, "textures", n + ".png"); im.file_format = "PNG"; im.save()
    def bruit(n, a, b, p=0): fx, fy = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n); f = np.hypot(fx, fy); f[0, 0] = 1; H = np.fft.fft2(g.standard_normal((n, n))) * np.exp(-(f / b) ** 2) * (1 - np.exp(-(f / a) ** 2)) * f ** p; x = np.fft.ifft2(H).real; return (x - x.mean()) / x.std()
    def nor(h, k): return np.stack([(np.roll(h, 1, 1) - np.roll(h, -1, 1)) * k + .5, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k + .5], -1)
    c = np.maximum(bruit(512, 50, 110), -.6); f = bruit(512, 110, 240); h = c * .7 + f * .3; png("bitume", np.concatenate([nor(h, .16), (h * .16 + .45)[..., None], (bruit(512, 2, 14) * .16 + .5)[..., None]], -1))
    h = bruit(512, 3, 60, -.6) * .7 + bruit(512, 60, 200) * .3; png("terre", np.concatenate([nor(h, .22), (h * .17 + .5)[..., None], (bruit(512, 30, 200) * .2 + .5)[..., None]], -1))
    png("bruit", g.random((256, 256, 4))); print("textures ok")

if __name__ == "__main__":
    F = dict(textures=textures, voitures=voitures, kit=kit, quartier=quartier, sons=sons)
    for k in sys.argv[1:] or F: voiture(k[8:]) if k.startswith("voiture:") else F[k]()
