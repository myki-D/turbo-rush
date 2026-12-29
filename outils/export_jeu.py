# Version légère des voitures pour le jeu : faces cachées retirées, maillage simplifié, données compactes
# Usage (module bpy) : python outils/export_jeu.py t2 x50 ...   (sans argument : toutes) ; met à jour index.html
import os, re
ICI = os.path.dirname(os.path.abspath(__file__)); ORDRE = ["t1", "t2", "x70", "x70plus", "x90plus", "dashing", "s05", "s06", "s07", "grandavenue", "x50"]   # ordre de CARS
import sys, json, base64
import numpy as np
src = open(os.path.join(ICI, 'voitures_sapy.py')).read().split('if __name__ ==')[0]
src = src.replace('cu.extrude = ep', 'cu.extrude = ep; cu.resolution_u = 2').replace('seg=96, lisse=30', 'seg=28, lisse=30').replace('seg=72', 'seg=28').replace('seg=64)', 'seg=24)').replace('seg=48', 'seg=16')
src = src.replace('c, "pneu", "x", 72)', 'c, "pneu", "x", 32)').replace('"peinture", "x", 72, 30', '"peinture", "x", 32, 30').replace('"plastique", "x", 72, 30', '"plastique", "x", 32, 30')
exec(src)
import bmesh
from mathutils.bvhtree import BVHTree
GROUPE = dict(peinture="paint", toit="glass", laque="glass", vitre="glass", noir="dark", plastique="dark", pneu="dark", alu="chrome", chrome="chrome", optique="chrome", jante="chrome", jante_usinee="chrome")
LUM = dict(feu_blanc="#fff7e6", feu_rouge="#ff1c1c", rouge="#8a0c10", orange="#ff8a1e", plaque="#eeeee9", etrier="#b8481c", texte="#101012", lettre="#f4f8ff")
ROUE = dict(pneu="#151516", noir="#0c0c0d", laque="#101114", alu="#8d9197", chrome="#c8ccd4", jante_usinee="#c8ccd4", etrier="#b8481c")
BUDGET = dict(paint=1900, glass=900, dark=1150, chrome=850, lights=1000, wheel=650)
DIRS = [Vector((cos(a) * math.sqrt(1 - z * z), sin(a) * math.sqrt(1 - z * z), z)) for i in range(48) for z in [1 - (2 * i + 1) / 48] for a in [i * 2.399963]]

def tri(o, vis=None):
    """triangles (points, matériau) d'un objet"""
    me = o.data; me.calc_loop_triangles(); M = o.matrix_world; P = [M @ v.co for v in me.vertices]; ms = [m.name.split(".")[0] for m in me.materials]
    return [([P[i] for i in t.vertices], ms[min(me.polygons[t.polygon_index].material_index, len(ms) - 1)]) for t in me.loop_triangles]

def visibles(T, tout):
    V_, F = [], []
    for p, m in tout: n = len(V_); V_ += p; F.append((n, n + 1, n + 2))
    b = BVHTree.FromPolygons(V_, F); out = []
    for p, m in T:
        n = (p[1] - p[0]).cross(p[2] - p[0]); A = n.length
        if A < 1e-9: continue
        n /= A; c = (p[0] + p[1] + p[2]) / 3; pts = [c] if A < 2e-3 else [c] + [c * .4 + q * .6 for q in p] + [(p[0]+p[1])*.45 + c*.1, (p[1]+p[2])*.45 + c*.1, (p[0]+p[2])*.45 + c*.1]
        if any(d.dot(n) > .08 and b.ray_cast(q + n * .0006, d)[0] is None for q in pts for d in DIRS): out.append((p, m))
    return out

def reduire(T, budget, nom):
    """soude, fusionne les faces planes, puis simplifie jusqu'au budget"""
    mats = sorted({m for p, m in T}); bm = bmesh.new(); 
    for p, m in T:
        f = bm.faces.new([bm.verts.new(q) for q in p]); f.material_index = mats.index(m)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bmesh.ops.dissolve_degenerate(bm, dist=.0008, edges=bm.edges)
    bmesh.ops.dissolve_limit(bm, angle_limit=radians(2.5), verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"}); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); n0 = len(me.polygons); bm.free(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    for m in mats: me.materials.append(MATS.get(m) or bpy.data.materials.new(m))
    if n0 > budget: d = o.modifiers.new("d", "DECIMATE"); d.ratio = budget / n0; appliquer(o)
    lisser(o, 38); me = o.data; me.calc_loop_triangles(); return o, me, mats, n0

def ajouter(me, mats, L):
    """ajoute des triangles tels quels au maillage simplifié"""
    b = bmesh.new(); b.from_mesh(me); mats = list(mats)
    for p, m in L:
        if m not in mats: mats.append(m)
        f = b.faces.new([b.verts.new(q) for q in p]); f.material_index = mats.index(m)
    n = bpy.data.meshes.new("m")
    for m in mats: n.materials.append(MATS.get(m) or bpy.data.materials.new(m))
    bmesh.ops.remove_doubles(b, verts=[v for v in b.verts if len(v.link_faces) == 1], dist=.00005); b.to_mesh(n); b.free()
    o = bpy.data.objects.new("m", n); lisser(o, 38); n.calc_loop_triangles(); return n, mats

def exporter(cle):
    racine = construire(cle); bpy.context.view_layer.update(); objs = [o for o in racine.all_objects if o.type == "MESH"]
    r0 = next(o for o in objs if o.name.startswith("Roue_AV_G")); corps_ = [o for o in objs if not o.name.startswith("Roue_") and not o.name.startswith(("Badge", "Monogramme", "Essieu"))]
    T = []; LETTRES = []
    for o in corps_:
        t = tri(o)
        if o.name.startswith("Plaque") and "texte" in o.name: t = [(p, "texte") for p, m in t]
        if "texte" in o.name or "JETOUR" in o.name or o.name.startswith("Lettres"):   # lettres : face seule, sans simplification, pour rester lisibles
            av = 1 if sum(p[0].x for p, m in t) > 0 else -1; LETTRES += [(p, "lettre" if m == "feu_blanc" else m) for p, m in t if (p[1] - p[0]).cross(p[2] - p[0]).normalized().x * av > .6]
        else: T += t
    xs = [q.x for p, m in T for q in p]; cx = (min(xs) + max(xs)) / 2; L = max(xs) - min(xs); top = max(q.z for p, m in T for q in p); W = V["W"] if V else (1.967 if T1 else 2.006)
    T = visibles(T, T); G = {}; LET = {}
    for p, m in LETTRES: LET.setdefault("lights" if m in LUM or m == "lettre" else GROUPE[m], []).append((p, m))
    for p, m in T: G.setdefault("lights" if m in LUM else GROUPE[m], []).append((p, m))
    loc = r0.matrix_world.translation.copy(); G["wheel"] = visibles([([q - loc for q in p], m) for p, m in tri(r0)], [([q - loc for q in p], m) for p, m in tri(r0)])
    blob, groupes, off = b"", {}, 0; pal = []; info = []
    for g, t in G.items():
        o, me, mats, n0 = reduire(t, BUDGET[g], g)
        if g in LET: me, mats = ajouter(me, mats, LET[g])
        N = me.corner_normals; idx, uniq, P, Q, C = [], {}, [], [], []; dx = 0 if g == "wheel" else cx
        for lt in me.loop_triangles:
            c = 0
            if g in ("lights", "wheel"):
                m = mats[me.polygons[lt.polygon_index].material_index]; h = (LUM if g == "lights" else {**ROUE, "jante": JANTES}).get(m, "#777777"); c = pal.index(h) if h in pal else (pal.append(h) or len(pal) - 1)
            for li, vi in zip(lt.loops, lt.vertices):
                v = me.vertices[vi].co; n = N[li].vector
                k = (round((v.x - dx) * 1000), round(v.z * 1000), round(-v.y * 1000), round(n.x * 24), round(n.z * 24), round(-n.y * 24), c)   # repère du jeu : y en haut
                if k not in uniq: uniq[k] = len(P); P.append(k[:3]); Q.append([max(-127, min(127, x * 5)) for x in k[3:6]]); C.append(c)
                idx.append(uniq[k])
        assert len(P) < 65536
        b = np.array(P, "<i2").T.tobytes() + np.array(idx, "<u2").tobytes() + np.array(Q, "i1").T.tobytes() + (np.array(C, "u1").tobytes() if g in ("lights", "wheel") else b""); b += b"\0" * (len(b) % 2)
        groupes[g] = [off, len(P), len(idx)]; off += len(b); blob += b; info.append(f"{g} {n0}>{len(idx) // 3}")
    d = dict(L=round(L, 3), W=W, top=round(top, 3), r=RP, tw=LP, av=round(XAV - cx, 3), ar=round(XAR - cx, 3), wy=round(abs(loc.y), 3), pal=pal, g=groupes, d=base64.b64encode(blob).decode())
    MODELES_JS[cle] = json.dumps(d, separators=(",", ":")); print(cle, "%.0f Ko" % (len(d["d"]) / 1024), " ".join(info), flush=True)
MODELES_JS = {}
for c in sys.argv[1:] or ORDRE: exporter(c)
page = os.path.join(ICI, "..", "index.html"); s = open(page, encoding="utf-8").read()
a, b = re.search(r"const MODELES3D = \[\n(.*?)\n\];", s, re.S).span(1); lignes = s[a:b].split(",\n")
for c, j in MODELES_JS.items(): lignes[ORDRE.index(c)] = j
open(page, "w", encoding="utf-8").write(s[:a] + ",\n".join(lignes) + s[b:])
