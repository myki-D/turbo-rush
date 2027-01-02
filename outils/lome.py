# Lieux et mobilier de Lomé pour le projet Godot, modelés par code d'après des photos (Blender, module bpy)
# Usage : python outils/lome.py              tout refaire
#         python outils/lome.py colombe zem  seulement ces modèles
# Noms, marques et affiches sont inventés. Façade vers -y dans Blender.
import os, sys, math, json, random
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector, noise
from math import sin, cos, pi, radians, hypot
ICI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(ICI, "..", "godot"); KIT = os.path.join(G, "modeles", "kit")
def lin(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)

IDS = {k: i for i, k in enumerate("uni mur mur0 vitre tole carreau brique beton bois tuile galets rideau affiche pierre granit dore toile lumiere tole2 peint phare stop ecorce feuille masse tricolore".split())}
class M:
    """petit atelier : on ajoute des formes, chacune avec sa couleur et sa matière"""
    def __init__(s): s.V, s.F, s.C, s.K, s.U, s.Z, s.N, s.T = [], [], [], [], [], [], [], Matrix()
    def f(s, P, c, k="uni", uv=None, z=0, lisse=False): i = len(s.V); s.V += [s.T @ Vector(p) for p in P]; s.F.append(tuple(range(i, i + len(P)))); s.C.append(c if isinstance(c, tuple) else lin(c)); s.K.append(k); s.U.append(uv or [(0, 0)] * len(P)); s.Z.append(z); s.N.append(lisse)
    def boite(s, a, b, c, k="uni", z=0, uv=None):
        x, y, w = a; X, Y, W = b
        for P in (((x, y, w), (X, y, w), (X, y, W), (x, y, W)), ((X, Y, w), (x, Y, w), (x, Y, W), (X, Y, W)), ((X, y, w), (X, Y, w), (X, Y, W), (X, y, W)), ((x, Y, w), (x, y, w), (x, y, W), (x, Y, W)), ((x, y, W), (X, y, W), (X, Y, W), (x, Y, W)), ((x, Y, w), (X, Y, w), (X, y, w), (x, y, w))): s.f(P, c, k, uv, z)
    def prisme(s, P, z0, z1, c, k="uni", ch=None, dessus=None):
        n = len(P)
        for i in range(n): a, b = P[i], P[(i + 1) % n]; s.f([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], c, k)
        s.f([(*p, z1) for p in P], dessus or c, "uni")
    def tube(s, P, r, c, k="uni", n=8, uv=None, z=0, bouts=True):
        P = [Vector(p) for p in P]; r = r if isinstance(r, list) else [r] * len(P); A = []; d = (P[1] - P[0]).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = (u - d * u.dot(d)).normalized(); w = d.cross(u); rr = r[i] if isinstance(r[i], (tuple, list)) else (r[i], r[i]); A.append([p + u * cos(t * 2 * pi / n) * rr[0] + w * sin(t * 2 * pi / n) * rr[1] for t in range(n)])
        for i in range(len(P) - 1):
            for t in range(n): q = (t + 1) % n; s.f([A[i][t], A[i][q], A[i + 1][q], A[i + 1][t]], c, k, [uv(i), uv(i), uv(i + 1), uv(i + 1)] if uv else None, z, True)
        if bouts:
            s.f(A[0][::-1], c, k, [uv(0)] * n if uv else None, z); s.f(A[-1], c, k, [uv(len(P) - 1)] * n if uv else None, z)
    def boule(s, o, r, c, k="uni", n=12, m=8, uv=None, z=0, demi=False):
        r = r if isinstance(r, tuple) else (r, r, r); g = lambda i, j: (o[0] + r[0] * sin(pi * j / m) * cos(2 * pi * i / n), o[1] + r[1] * sin(pi * j / m) * sin(2 * pi * i / n), o[2] + r[2] * cos(pi * j / m))
        for j in range(m // 2 if demi else m):
            for i in range(n):
                P = [g(i, j + 1), g(i + 1, j + 1), g(i + 1, j), g(i, j)]; P = P[:3] if j == 0 else [P[0]] + P[2:] if j == m - 1 else P; s.f(P, c, k, [uv] * len(P) if uv else None, z, True)
    def baie(s, x, z, l, h, y, cadre="#e9e6df", div=2, grille=False, verre="#1c3340", prof=.05):
        """fenêtre sur une façade tournée vers -y"""
        s.f([(x, y - .015, z), (x + l, y - .015, z), (x + l, y - .015, z + h), (x, y - .015, z + h)], verre, "vitre")
        e = .07
        for a, b in (((x - e, z - e), (x + l + e, z)), ((x - e, z + h), (x + l + e, z + h + e)), ((x - e, z), (x, z + h)), ((x + l, z), (x + l + e, z + h))): s.boite((a[0], y - prof, a[1]), (b[0], y, b[1]), cadre)
        for i in range(1, div): q = x + l * i / div; s.boite((q - .025, y - prof * .8, z), (q + .025, y, z + h), cadre)
        if grille:
            for i in range(1, int(l / .22)): q = x + i * .22; s.boite((q - .008, y - .10, z), (q + .008, y - .085, z + h), "#2a2a2c")
    def rideau(s, x, z, l, h, y, c="#9aa0a5"): s.f([(x, y - .02, z), (x + l, y - .02, z), (x + l, y - .02, z + h), (x, y - .02, z + h)], c, "rideau", [(0, 0), (l, 0), (l, h), (0, h)])
    def affiche(s, P, case): u, v, U, W = case; s.f(P, (1, 1, 1, 1), "affiche", [(u, v), (U, v), (U, W), (u, W)])
    def balcon(s, x, X, y, Y, z, c="#cfe0e2", verre=True, dalle="#e8e4da"):
        s.boite((x, y, z - .18), (X, Y, z), dalle)
        for a, b in (((x, y), (X, y)), ((x, y), (x, Y)), ((X, y), (X, Y))):
            if verre: s.f([(*a, z + .08), (*b, z + .08), (*b, z + .95), (*a, z + .95)], "#5f9aa0", "vitre")
            else:
                L = hypot(b[0] - a[0], b[1] - a[1])
                for i in range(int(L / .28) + 1): t = min(1, i * .28 / L); px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; s.tube([(px, py, z), (px, py, z + .95)], .022, c, n=3, bouts=False)
            s.tube([(*a, z + 1), (*b, z + 1)], .03, c, n=5)
    def en(s, x=0, y=0, a=0, z=0): s.T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z"); return s
    def objet(s, nom, uv2=False):
        me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in s.V], [], s.F); k = "gens" if uv2 else "bati"; me.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k)); bpy.data.materials[k].use_nodes = True # une seule matière : son numéro est dans UV2
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); u = me.uv_layers.new(name="UV"); w = me.uv_layers.new(name="UV2")
        for i, p in enumerate(me.polygons):
            p.use_smooth = s.N[i]; z = s.Z[i] if isinstance(s.Z[i], tuple) else (s.Z[i], 0); q = (z[0] / 8, 1 - z[1] / 8) if uv2 else ((IDS[s.K[i]] + .5) / 32, 1)
            for j, li in enumerate(p.loop_indices): at.data[li].color = s.C[i]; u.data[li].uv = s.U[i][j]; w.data[li].uv = q
        me.color_attributes.active_color = at
        if any(s.N): bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if any(f.smooth for f in v.link_faces)], dist=.0004); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o

def glb(chemin, objs):
    os.makedirs(os.path.dirname(chemin), exist_ok=True); bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=chemin, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_animations=False, export_texcoords=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False)

# cases des planches d'images (voir textures_plantes.py et textures_affiches.py)
def ens(i): c, l = i % 2, i // 2; return (c / 2 + .002, 1 - (l + 1) / 16 + .001, (c + 1) / 2 - .002, 1 - l / 16 - .001)     # 16 enseignes, moitié haute
def pub(i): c, l = i % 2, i // 2; return (c / 2 + .002, .5 - (l + 1) / 4 + .002, (c + 1) / 2 - .002, .5 - l / 4 - .002)       # 4 grandes affiches, moitié basse
def enseigne(m, i, x, X, z, y, h=.9): m.boite((x, y - .12, z), (X, y, z + h), "#d8d6d0"); m.affiche([(x + .05, y - .13, z + .05), (X - .05, y - .13, z + .05), (X - .05, y - .13, z + h - .05), (x + .05, y - .13, z + h - .05)], ens(i))

BLANC, GRIS, BETON, OCRE, TERRE = "#eceae4", "#a9a9a6", "#b5afa4", "#dba94e", "#c0763f"
LIEUX = {}; GENS = set()
def lieu(fn): LIEUX[fn.__name__] = fn; return fn

# ------------------------------------------------------------------ monuments
def sculpture(nom, billes, c, res=.11, bosse=.0, faces=9000, mat="pierre"):
    """statue : boules fondues ensemble, puis surface travaillée"""
    mb = bpy.data.metaballs.new(nom); mb.resolution = res; mb.threshold = .25; o = bpy.data.objects.new(nom, mb); bpy.context.scene.collection.objects.link(o)
    for p, r in billes: e = mb.elements.new(); e.co = p; e.radius = r * 1.75; e.stiffness = 2
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return me
def chaine(P, r, n=6): # suite de boules le long d'une ligne
    out = []; r = r if isinstance(r, list) else [r] * len(P)
    for i in range(len(P) - 1):
        for k in range(n): t = k / n; out.append((tuple(P[i][j] + (P[i + 1][j] - P[i][j]) * t for j in range(3)), r[i] + (r[i + 1] - r[i]) * t))
    return out + [(tuple(P[-1]), r[-1])]
def verser(m, me, c, k="pierre", faces=6000):
    o = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(o)
    if len(me.polygons) * 2 > faces: d = o.modifiers.new("d", "DECIMATE"); d.ratio = faces / (len(me.polygons) * 2.); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for p in me.polygons: m.f([me.vertices[i].co for i in p.vertices], c, k, lisse=True)
    bpy.data.objects.remove(o)
@lieu
def lions():
    m = M(); m.tube([(0, 0, 0), (0, 0, .9)], [6.2, 6.2], "#8f9296", "granit", 40); m.tube([(0, 0, .9), (0, 0, 1.0)], 6.35, "#a6a8aa", "granit", 40)
    B = chaine([(-1.2, 0, 4.2), (-1.35, 0, 5.4), (-1.75, 0, 6.8), (-2.0, 0, 7.9)], [1.0, 1.05, 1.2, 1.25]) # torse dressé
    for s in (-1, 1): B += chaine([(-1.3, .62 * s, 4.1), (-1.9, .75 * s, 3.1), (-1.25, .8 * s, 2.1), (-1.5, .8 * s, 1.35)], [.78, .72, .44, .42]) + chaine([(-1.5, .8 * s, 1.35), (-2.2, .8 * s, 1.25)], [.4, .36], 3)
    B += chaine([(-1.9, .75, 7.0), (-3.0, .8, 6.7), (-3.9, .55, 7.6)], [.55, .4, .32]) + chaine([(-1.9, -.75, 6.6), (-3.1, -.75, 6.0), (-4.2, -.4, 5.95)], [.55, .4, .32])
    B += chaine([(-.35, 0, 3.7), (.35, 0, 4.2), (.35, 0, 5.4), (.0, 0, 6.3), (.3, 0, 6.6)], [.26, .17, .15, .17, .26]) # queue
    R = random.Random(3)
    for i in range(70): a, h = R.uniform(0, 2 * pi), R.uniform(0, 1); q = 1.45 - .5 * abs(h - .55); B.append(((-1.75 + cos(a) * q * .95 + .15, sin(a) * q, 7.0 + 3.1 * h), R.uniform(.42, .62))) # crinière
    B += [((-2.3, 0, 9.5), 1.0), ((-2.9, 0, 9.75), .72)] + chaine([(-3.0, 0, 9.85), (-3.9, 0, 10.0)], [.62, .48], 4) + chaine([(-2.9, 0, 9.0), (-3.6, 0, 8.55)], [.42, .30], 4) + [((-3.55, .3, 10.1), .3), ((-3.55, -.3, 10.1), .3), ((-2.1, .8, 10.5), .32), ((-2.1, -.8, 10.5), .32)]
    me = sculpture("lion", B, None, .14)
    for v in me.vertices: # mèches de la crinière, muscles
        p = v.co; k = max(0, min(1, (p.z - 6.6) / 1.2)) * max(0, min(1, (p.x + 3.2) / .5)); q = noise.noise(Vector((p.x * 1.3 + p.y * 1.9, p.y * 2.4, p.z * .75))); v.co = p + v.normal * (k * (abs(q) * .52 - .16) + (1 - k) * noise.noise(p * 1.6) * .07)
    for t in (Matrix(), Matrix.Rotation(pi, 4, "Z")):
        m.T = t @ Matrix.Translation((-.45, 0, -.2)); verser(m, me.copy(), "#d9c6a0", "pierre", 7000)
        for s in (-1, 1): m.tube([(-3.55, .2 * s, 9.62), (-3.62, .2 * s, 9.3)], [.09, .01], "#efe6cf", "pierre", 5)
        arc = [(-4.35 + .95 * (1 - ((z - 6.6) / 3.6) ** 2) * -1 + .9, 0, z) for z in (3.2, 3.9, 4.8, 5.8, 6.8, 7.8, 8.7, 9.6)]; m.tube(arc, [.05, .09, .11, .12, .12, .11, .09, .05], "#7a5d3c", "uni", 6); m.tube([arc[0], (-3.2, 0, 6.3), arc[-1]], .025, "#cfc8b4", "uni", 4)
        m.tube([(-4.9, 0, 4.1), (-4.5, 0, 10.3)], .06, "#7a5d3c", "uni", 5); m.tube([(-4.52, 0, 10.0), (-4.45, 0, 10.9)], [.26, .01], "#7a5d3c", "uni", 4)
    m.T = Matrix(); m.boite((-.5, -.5, 1), (.5, .5, 1.4), "#5f6266", "granit"); m.tube([(0, 0, 1), (0, 0, 17)], [.16, .09], "#d8d8d4", "uni", 8)
    for s in (-1, 1): # drapeaux du Togo
        for i in range(5): m.f([(s * .15, 0, 13.6 + i * .32), (s * 2.1, .25 * s, 13.2 + i * .30), (s * 2.1, .25 * s, 13.5 + i * .30), (s * .15, 0, 13.92 + i * .32)], ["#0b6b45", "#f4cb12"][i % 2])
        m.f([(s * .15, -.03, 14.24), (s * .85, .05 * s - .03, 14.12), (s * .85, .05 * s - .03, 15.05), (s * .15, -.03, 15.2)], "#c8102e"); m.f([(s * .15, .03, 14.24), (s * .85, .05 * s + .03, 14.12), (s * .85, .05 * s + .03, 15.05), (s * .15, .03, 15.2)], "#c8102e")
    return m
@lieu
def colombe():
    m = M(); m.tube([(0, 0, 0), (0, 0, .35)], [7.4, 7.2], "#d9d4c8", "pierre", 48)
    for i in range(48): # parvis pavé : quartiers clairs et rouge brique, cercles blancs
        a, b = i * pi / 24, (i + 1) * pi / 24
        for r, R_, c, k in ((7.2, 8.6, "#c9b79c", "carreau"), (8.6, 8.95, "#f1efe8", "uni"), (8.95, 11.2, ("#a8482f", "#d9c9ad")[i // 6 % 2], "carreau"), (11.2, 11.55, "#f1efe8", "uni")): m.f([(cos(a) * r, sin(a) * r, .07), (cos(a) * R_, sin(a) * R_, .07), (cos(b) * R_, sin(b) * R_, .07), (cos(b) * r, sin(b) * r, .07)], c, k)
        m.f([(cos(a) * 11.55, sin(a) * 11.55, 0), (cos(b) * 11.55, sin(b) * 11.55, 0), (cos(b) * 11.55, sin(b) * 11.55, .07), (cos(a) * 11.55, sin(a) * 11.55, .07)], "#f1efe8")
    for i in range(14): # pieds de béton courbes
        a = i * 2 * pi / 14; P = []
        for t in (0, .15, .35, .55, .75, .9, 1): r = 4.9 * (1 - t) ** 2.1 + 1.0; P.append((cos(a) * r, sin(a) * r, .3 + 11.2 * t))
        m.T = Matrix(); q = (-sin(a), cos(a))
        for j in range(6):
            e = .20; pr = .55 - .05 * j; A = [Vector(P[j]), Vector(P[j + 1])]; o = Vector((cos(a), sin(a), 0)); w = Vector((*q, 0)) * e; X = [A[0] + w, A[0] - w, A[1] - w, A[1] + w]; Y = [A[0] + w + o * pr, A[0] - w + o * pr, A[1] - w + o * pr, A[1] + w + o * pr]
            for u in ((Y[0], Y[3], Y[2], Y[1]), (X[0], X[1], X[2], X[3]), (X[0], X[3], Y[3], Y[0]), (X[1], Y[1], Y[2], X[2])): m.f(u, "#c9bfae", "pierre")
    m.tube([(0, 0, 11.2), (0, 0, 11.7), (0, 0, 12.0)], [1.9, 2.0, 1.5], "#d9d0c0", "pierre", 24); m.boule((0, 0, 13.2), 1.45, "#dcd6ca", "pierre", 20, 12)
    B = chaine([(1.6, 0, 14.9), (.4, 0, 15.2), (-1.0, 0, 15.9), (-1.7, 0, 16.7)], [.55, .95, .8, .5]) + [((-1.95, 0, 17.1), .5), ((-2.45, 0, 17.0), .22)] + chaine([(1.6, 0, 14.9), (3.3, 0, 15.0)], [.5, .35], 4)
    for s in (-1, 1):
        for j in range(6): t = j / 5; B += chaine([(.4 - t * .5, .6 * s, 15.6), (.5 + t * 1.9 - .6, (1.5 + .5 * (1 - t)) * s, 17.0 + .9 * (1 - t)), (.3 + t * 2.9 - .9, (2.1 + .4 * (1 - t)) * s, 18.4 + 2.2 * (1 - t) ** 1.3)], [.40, .30, .16], 5)
        B += chaine([(1.8, .1 * s, 14.95), (3.8, .9 * s, 15.2)], [.38, .2], 4)
    verser(m, sculpture("colombe", B, None, .12), "#e6e2d8", "pierre", 6000); return m

# ------------------------------------------------------------------ bâtiments des photos
@lieu
def tour_cedeao(): # deux tours de béton reliées par une voile, dôme doré
    m = M(); c, v = "#b9b2a3", "#3a2a22"; a = 7.5; P = [(-a, -a + 2), (-a + 2, -a), (a - 2, -a), (a, -a + 2), (a, a), (-a, a)]; m.en(-22, 0); m.prisme(P, 0, 58, c, "carreau")
    m.prisme([(x * .93, y * .93) for x, y in P], 58, 63, "#8b8478", "carreau")
    for z in range(8, 58, 8): m.prisme([(x * 1.008, y * 1.008) for x, y in P], z, z + .35, "#8e887c")
    for an in (0, pi / 2, pi, -pi / 2):
        m.en(-22, 0, an); m.boite((-2.6, -a - .12, 5), (2.6, -a + .3, 54), v)
        for i in range(17): m.f([(-2.5, -a - .16, 5.3 + i * 2.85), (2.5, -a - .16, 5.3 + i * 2.85), (2.5, -a - .16, 7.8 + i * 2.85), (-2.5, -a - .16, 7.8 + i * 2.85)], "#4a3a30", "vitre")
        for x in (-.9, .9): m.boite((x - .1, -a - .3, 5), (x + .1, -a, 54), v)
        if an in (0, pi):
            for z in (24, 27.4, 30.8):
                for q in range(4): A = [(0, -2.2), (1.9, 0), (0, 2.2), (-1.9, 0)]; p0, p1 = A[q], A[(q + 1) % 4]; m.tube([(p0[0], -a - .4, z + p0[1]), (p1[0], -a - .4, z + p1[1])], .16, BLANC, n=4)
    m.en(-22, 0); m.tube([(5.1, -a - .02, 50), (5.1, -a - .35, 50)], 1.7, "#0f6b4a", n=24); m.tube([(5.1, -a - .3, 50), (5.1, -a - .45, 50)], 1.15, "#d9b544", n=24)
    m.en(); N = 12 # aile courbe à ailettes
    for i in range(N):
        t0, t1 = -.62 + 1.24 * i / N, -.62 + 1.24 * (i + 1) / N; q = lambda t, r: (18 + sin(t) * r, 30 - cos(t) * r); a0, a1, b0, b1 = q(t0, 34), q(t1, 34), q(t0, 20), q(t1, 20)
        m.f([(*a0, 0), (*a1, 0), (*a1, 31), (*a0, 31)], "#5a3428", "uni"); m.f([(*b1, 0), (*b0, 0), (*b0, 31), (*b1, 31)], c, "carreau"); m.f([(*a0, 31), (*a1, 31), (*b1, 31), (*b0, 31)], "#8b8478")
        for z in range(9): p0, p1 = q(t0 + .012, 34.05), q(t1 - .012, 34.05); m.f([(*p0, 2.2 + z * 3.1), (*p1, 2.2 + z * 3.1), (*p1, 4.6 + z * 3.1), (*p0, 4.6 + z * 3.1)], "#51382c", "vitre")
        o0, o1, o2, o3 = q(t0 - .008, 34), q(t0 - .008, 35.2), q(t0 + .008, 35.2), q(t0 + .008, 34); m.prisme([o0, o1, o2, o3], 0, 32, c)
        if i % 2: p0, p1 = q(t0, 34.6), q(t1, 34.6); m.f([(*p0, 31), (*p1, 31), (*p1, 34), (*p0, 34)], "#c9b9a0", "carreau"); m.f([(*p1, 31), (*p0, 31), (*p0, 34), (*p1, 34)], "#c9b9a0", "carreau")
    for s in (-.62, .62): A = [q(s, 34), q(s, 20)]; m.f([(*A[0], 0), (*A[1], 0), (*A[1], 31), (*A[0], 31)][::(1 if s > 0 else -1)], c, "carreau")
    H = [31 - 13 * sin(pi * i / 10) ** .8 + 3 * (1 - i / 10) for i in range(11)] # voile de liaison
    for i in range(10): x0, x1 = -14.6 + 1.45 * i, -14.6 + 1.45 * (i + 1); m.f([(x0, -4.5, H[i]), (x1, -4.5, H[i + 1]), (x1, 7, H[i + 1]), (x0, 7, H[i])], "#7d3a2c", "tole"); m.f([(x0, -4.5, 9), (x1, -4.5, 9), (x1, -4.5, H[i + 1]), (x0, -4.5, H[i])], "#4a3428"); m.boite((x0, -5.1, 9), (x0 + .35, -4.5, H[i]), c)
    m.boule((2, -15, 0), (11, 11, 8.4), "#b98a2e", "dore", 32, 16, demi=True)
    for i in range(16):
        a0 = i * pi / 8
        for s in (-1, 1): p = lambda u, h: (2 + cos(u) * 11.06 * math.sqrt(1 - h * h), -15 + sin(u) * 11.06 * math.sqrt(1 - h * h), 8.46 * h); m.tube([p(a0, .30), p(a0 + s * pi / 16, .55)], .14, "#7a5a20", n=4)
    for x in range(-34, 41, 3): m.boite((x, -31, 0), (x + 2.2, -30.6, 2.0), c); m.boite((x + 2.2, -31.1, 0), (x + 3, -30.5, 2.6), "#8e887c")
    return m
@lieu
def tour_bceao(): # tour dorée à angles coupés
    m = M(); d = "#cdb173"; w = "#6d5b3c"; o = 9.5; k = 4.2; P = [(-o, -k), (-k, -o), (k, -o), (o, -k), (o, k), (k, o), (-k, o), (-o, k)]; m.prisme([(x * .95, y * .95) for x, y in P], 0, 66, "#33261b")
    for q in range(4):
        m.en(0, 0, q * pi / 2)
        for s in (-1, 1): m.boite((s * 4.9 - 2.5, -o - .3, 7), (s * 4.9 + 2.5, -o + 1.4, 68), d, "tole2"); [m.boite((s * 4.9 - 2.52, -o - .35, z), (s * 4.9 + 2.52, -o, z + .5), w) for z in (22, 40, 56)]
        for z in range(20): m.f([(-2.2, -o + .3, 6 + z * 3), (2.2, -o + .3, 6 + z * 3), (2.2, -o + .3, 8.4 + z * 3), (-2.2, -o + .3, 8.4 + z * 3)], "#3c2c1e", "vitre")
        for x in (-1.7, -.6, .6, 1.7): m.boite((x - .16, -o - .5, 4), (x + .16, -o + .4, 63), "#e0d6bd")
        m.boite((-2.6, -o - .4, 60), (2.6, -o + 1.4, 68), d, "tole2"); m.tube([(0, -o - .42, 64), (0, -o - .6, 64)], 1.9, "#4b4438", n=24); m.tube([(0, -o - .55, 64), (0, -o - .72, 64)], 1.35, "#a08c5c", n=24)
    m.en(); m.boule((0, 0, 68), (3, 3, 1.6), "#d8d8d4", n=16, m=6, demi=True); R = 24
    for i in range(14): # mur d'enceinte courbe
        t0, t1 = -pi / 2 - .75 + 1.5 * i / 14, -pi / 2 - .75 + 1.5 * (i + 1) / 14; a, b = (cos(t0) * R, sin(t0) * R + 4), (cos(t1) * R, sin(t1) * R + 4); m.f([(*a, 0), (*b, 0), (*b, 6.5), (*a, 6.5)], "#b99f78", "carreau"); m.f([(*b, 0), (*a, 0), (*a, 6.5), (*b, 6.5)], "#b99f78", "carreau")
    for x in range(-22, 23, 3): m.tube([(x, -22.5, 0), (x, -22.5, 1.1)], [.34, .03], BLANC, n=8)
    return m
@lieu
def banque_lames(): # façade à lames de béton pliées
    m = M(); c = "#cfc19c"; m.boite((-22, -6, 0), (22, 8, 19), "#d8cba6", "mur0"); m.boite((-22.5, -7, 19), (22.5, 8.5, 20.2), "#c6b88e")
    for x in (-22.4, -15, -8, -2.2, 2.2, 8.5, 15, 21.2): m.boite((x, -10.5, 0), (x + 1.2, -5.6, 21), "#9d9484", "beton")
    for a, b, plie in ((-21, -15.4, 1), (-13.6, -8.4, 1), (-6.6, -2.6, 1), (3.6, 8.2, 0), (16.4, 20.8, 0)):
        n = 8
        for i in range(n + 1): x = a + (b - a) * i / n; y0, y1 = (-9.8, -7) if plie else (-7.4, -9.6); L = [(-7.2, 18.8), (-7.4, 12.5), (y0, 5.4), (y0 + 1.1, 5.4), (-6.2, 12.2), (-6.1, 18.8)]; [m.f([(x + e, *p) for p in (L if e else L[::-1])], c, "beton") for e in (0, .16)]; [m.f([(x, *L[j]), (x, *L[(j + 1) % 6]), (x + .16, *L[(j + 1) % 6]), (x + .16, *L[j])], c, "beton") for j in range(6)]
    for z in range(5):
        for a, b in ((-21, -15.4), (-13.6, -8.4), (-6.6, -2.6), (3.6, 8.2), (10, 14.6), (16.4, 20.8)): m.baie(a + .3, 1.2 + z * 3.7, b - a - .6, 1.9, -6, "#efe8d2", 4)
    m.boite((-1, -9, 3.4), (3, -6, 3.7), GRIS); m.boite((-6.5, -7.1, 20.2), (6.5, -6.7, 23), "#e86d1f"); m.affiche([(-6.3, -7.15, 20.4), (6.3, -7.15, 20.4), (6.3, -7.15, 22.8), (-6.3, -7.15, 22.8)], ens(0)); return m
@lieu
def immeuble_djidjole(): # panneaux blancs, creux ocre, bandes de vitres, couleurs du drapeau
    m = M(); W, D = 13, 8; P = [(-W, -D + 4), (-W + 4, -D), (W, -D), (W, D), (-W, D)]; b = "#dfe1e4"; m.prisme([(x * .96, y * .94) for x, y in P], 0, 4.4, OCRE, "mur0"); m.prisme(P, 4.4, 14.6, b, "carreau")
    for x in (-8.9, -3.6, 1.8, 7.2, 12.2): m.boite((x - .4, -D - .05, 0), (x + .4, -D + .8, 4.4), b, "carreau")
    for x in (-8.4, -3.1, 2.3, 7.7): m.rideau(x, .15, 4.3, 3.1, -D * .94)
    m.boite((-W + 3.8, -D - .5, 0), (W, -D + .4, .5), BETON)
    for z in (5.8, 10.3):
        m.boite((-7.4, -D - .02, z), (W - 1.6, -D + .02, z + 3.1), OCRE, "mur0")
        for y0, zz, h in ((-D - .5, z - .5, .5), (-D - .5, z + 3.1, .6)): m.boite((-7.6, y0, zz), (W, -D, zz + h), b, "carreau")
        m.baie(-4.6, z + .5, 13.4, 1.25, -D - .03, "#2c2f33", 8, verre="#1b2a2c"); a, q = Vector((-W, -D + 4)), Vector((-W + 4, -D)); m.T = Matrix.Translation((a.x, a.y, 0)) @ Matrix.Rotation(-pi / 4, 4, "Z"); m.baie(.25, z + .9, 5.1, 1.5, 0, "#2c2f33", 4, verre="#1b2a2c"); m.T = Matrix()
        for i, c in enumerate(("#c8202e", "#e9e6df", "#f4c81e", "#0b5c3c")): m.boite((W - 1.5, -D - .6, z + .2 + i * .68), (W - .1, -D, z + .84 + i * .68), c)
    m.boite((-W, -D, 14.6), (W, D, 14.7), GRIS); return m
@lieu
def villa_portail(): # villa moderne derrière son mur à carreaux orange
    m = M(); o = "#c98438"; bl = "#e6e6e8"; m.boite((-7, -1, 0), (7, 9, 7.2), BLANC, "mur0"); m.boite((-7.2, -2.6, 7.2), (7.2, 9.2, 7.5), BLANC); m.boite((-3, 1.5, 7.5), (7, 9, 10), BLANC, "mur0"); m.boite((-3.3, .6, 10), (7.3, 9.2, 10.35), BLANC)
    m.boite((-7.2, -2.8, 0), (-6.3, -1, 7.4), "#cfccc4"); m.boite((.6, -3, 3.2), (7.4, -1, 7.9), "#8a6a50", "bois"); m.baie(1.4, 4.1, 5.2, 2.9, -3.0, "#dfe3e4", 3, verre="#0f5f73"); m.boite((1.4, -3.06, 5.5), (6.6, -3, 5.58), "#dfe3e4")
    m.balcon(-6.3, .6, -2.7, -1, 3.7); m.balcon(-7, 7, -2.4, 1.4, 7.6); m.baie(-5, 4.2, 1.9, 1.7, -1, "#5c3a2a", 2, True, "#1d4f74"); m.baie(-1.2, 3.8, .9, 2.2, -1, "#5c3a2a", 1, False, "#2f8c94"); m.baie(-2.4, 7.9, 6.5, 1.7, 1.5, "#dfe3e4", 4, verre="#1c6f9c")
    y = -8 # mur de clôture
    for a, b in ((-6.6, -1.6), (1.6, 6.8)):
        m.boite((a, y, 0), (b, y + .25, 2.7), bl, "mur0")
        for x, z, l in ((.15, 1.9, 1.7), (.0, 1.25, 1.4), (.45, .65, 1.8)): m.boite((a + x * (b - a), y - .05, z), (min(b, a + x * (b - a) + l), y, z + .22), o)
    for x in (-10.8, -6.8, 6.8, 10.8): m.boite((x - .25, y - .12, 0), (x + .25, y + .35, 3), o, "carreau")
    m.boite((-1.7, y - .15, 0), (-1.25, y + .35, 3.5), o, "carreau"); m.boite((1.25, y - .15, 0), (1.7, y + .35, 3.5), o, "carreau"); m.boite((-1.7, y - .15, 3.1), (1.7, y + .35, 3.55), o, "carreau"); m.boite((-.6, y + .02, .3), (.6, y + .1, 2.6), "#8c8678"); m.boite((-1.4, y - 1.2, 0), (1.4, y, .3), "#bdb5a4", "carreau")
    for a, b in ((-10.5, -7.1), (7.1, 10.5)): # portails de fer forgé
        m.boite((a, y + .05, .1), (b, y + .12, 1.15), "#8d9094"); m.boite((a, y + .1, 1.15), (b, y + .13, 2.6), "#17171a")
        for i in range(14): x = a + (b - a) * (i + .5) / 14; m.boite((x - .015, y, 1.15), (x + .015, y + .04, 2.3 + .3 * sin(pi * (i + .5) / 14)), "#5d6167")
        for i in range(6): x = a + (b - a) * (i + .5) / 6; m.tube([(x + cos(t * pi / 5) * .2, y, 1.7 + sin(t * pi / 5) * .2) for t in range(11)], .018, "#7b8087", n=4, bouts=False); m.boule((x, y - .01, 1.7), .055, "#d59a22", "dore", 6, 4)
        for x in (.27, .73): m.boule((a + (b - a) * x, y + .03, .62), (.13, .04, .2), "#d59a22", "dore", 8, 6)
        m.f([(a, y, .02), (a, y - 3, .02), (b, y - 3, .02), (b, y, .02)], "#c4511f")
    m.boite((-10.8, y, 0), (-10.55, 9, 2.4), BETON, "mur0"); m.boite((10.55, y, 0), (10.8, 9, 2.4), BETON, "mur0"); m.boite((-10.8, 8.8, 0), (10.8, 9, 2.4), BETON, "mur0")
    for s in (-1, 1): # barbelés
        for i in range(26): x = s * (1.8 + i * .19); m.tube([(x + cos(t * pi / 4) * .16, y + .1 + .03 * t, 2.95 + sin(t * pi / 4) * .16) for t in range(9)], .008, "#a9adb0", n=3, bouts=False)
    return m
@lieu
def maison_anges(): # maison blanche à toit de tuiles orange
    m = M(); t = "#c4572c"; m.boite((-6, -3, 0), (2.5, 6, 6), BLANC, "mur0"); m.boite((2.5, -1.5, 0), (6.5, 6, 5.6), BLANC, "mur0"); m.boite((-1.2, -3.15, 0), (.2, -2.9, 6), "#c99b3d")
    for a, b, y0, y1, z, h in ((-6.6, 2.9, -3.8, 6.7, 5.7, 2.9), (2.5, 7.1, -2.2, 6.7, 5.3, 1.9)):
        c = (y0 + y1) / 2; m.f([(a, y0, z), (b, y0, z), (b, c, z + h), (a, c, z + h)], t, "tuile", [(a, 0), (b, 0), (b, 6), (a, 6)]); m.f([(b, y1, z), (a, y1, z), (a, c, z + h), (b, c, z + h)], t, "tuile", [(b, 0), (a, 0), (a, 6), (b, 6)])
        for x, s in ((a + .5, -1), (b - .5, 1)): P = [(x, y0 + .7, z), (x, y1 - .7, z), (x, c, z + h - .3)]; m.f(P if s > 0 else P[::-1], BLANC, "mur0")
        m.f([(a, y0, z - .12), (a, y1, z - .12), (b, y1, z - .12), (b, y0, z - .12)], "#d9d4c8")
    m.balcon(-5.6, -1.4, -4.3, -3, 3.1, "#4c4f54", False); m.balcon(2.7, 6.4, -2.9, -1.5, 3.0, "#4c4f54", False); m.baie(-4.6, 3.3, 2, 2.1, -3, "#33363a", 2); m.baie(-4.6, .9, 2, 1.4, -3, "#33363a", 2, True); m.baie(3.4, 3.2, 1.9, 2.1, -1.5, "#33363a", 2); m.baie(3.4, .9, 1.9, 1.4, -1.5, "#33363a", 2, True); m.baie(-.9, 1, .8, 4, -3.15, "#33363a", 1)
    y = -7.5; m.boite((-7.5, y, 0), (-3.2, y + .2, 1.9), BLANC, "mur0"); m.boite((3, y, 0), (7.5, y + .2, 1.9), BLANC, "mur0")
    for a, b in ((-3, .8),): m.boite((a, y + .05, .1), (b, y + .12, 2.1), "#6d1f1c"); [m.boite((a + i * .32, y, .1), (a + i * .32 + .05, y + .05, 2.1), "#4d1512") for i in range(12)]
    m.boite((.9, y + .05, .1), (2.8, y + .12, 1.9), "#6d1f1c"); m.boite((-7.5, y, 0), (-7.3, 6.8, 1.8), BLANC, "mur0"); m.boite((7.3, y, 0), (7.5, 6.8, 1.8), BLANC, "mur0"); return m
@lieu
def immeuble_carrele(): # façade carrelée, volume rond, balcons verts, rideaux de fer
    m = M(); c = "#e4d9c6"; m.boite((-12, -5, 0), (12, 6, 11), c, "carreau"); m.boite((-12.2, -5.6, 0), (-9.8, 0, 12.6), c, "carreau"); m.tube([(1.6, -4.4, 0), (1.6, -4.4, 11)], 2.7, c, "carreau", 24)
    for z in (3.7, 7.3): m.boite((-12.05, -5.08, z), (12.05, -5, z + .22), "#9c958a"); m.tube([(1.6, -4.4, z), (1.6, -4.4, z + .22)], 2.78, "#9c958a", n=24)
    for z in (3.9, 7.5): m.boite((-9.6, -5.03, z), (-2.4, -5, z + 3), "#c9b99f"); m.balcon(-9.7, -2.2, -6.5, -5, z, "#5fa67c"); m.baie(-6, z + .2, 1.1, 2.2, -5.04, "#d8d3c8", 1, verre="#4a3a2e")
    for x in (5.2, 9): m.baie(x, 5, 1.4, 1.2, -5, "#dcdad4", 2, verre="#1f7a5c"); m.baie(x, 8.5, 1.4, 1.2, -5, "#dcdad4", 2, verre="#1f7a5c")
    m.baie(.9, 8.7, 1.3, 1, -7.08, "#dcdad4", 2, verre="#1f7a5c"); m.baie(.9, 5, 1.3, 1, -7.08, "#dcdad4", 2, verre="#1f7a5c")
    for x in (4.7, 8.5): m.rideau(x, .1, 3.2, 2.7, -5)
    m.rideau(-8.6, .1, 4.2, 2.6, -5, "#b9ad92"); m.boite((-4, 1, 11), (12, 6, 13.4), c, "carreau"); m.boite((-9.8, -5.8, 12.2), (12.2, 6, 12.5), c); enseigne(m, 9, 4.9, 8.6, 3.0, -5.1, .7); return m
@lieu
def appart_djidjole(): # quatre niveaux blancs, bandes grises, cage en carreaux bruns
    m = M(); c = "#e9e6e0"; g = "#8f8c8a"; m.boite((-4, -5, 0), (14, 6, 13.4), c, "mur0"); m.tube([(-4, -2.4, 0), (-4, -2.4, 13.4)], 2.6, c, "mur0", 24)
    for z in (3.4, 6.7, 10.0, 13.4): m.boite((-4.2, -5.25, z - .25), (14.25, 6.2, z + .15), g); m.tube([(-4, -2.4, z - .25), (-4, -2.4, z + .15)], 2.85, g, n=24)
    m.boite((-8.4, -5.4, 0), (-6.6, 2, 14.4), "#5b3527", "carreau"); m.boite((-14, -3.4, 0), (-8.4, 6, 13.6), c, "mur0"); m.boite((-14.3, -5.2, 0), (-13.6, 6, 6.5), "#cfcac2", "mur0")
    for i in range(4):
        z = .1 + i * 3.35; m.balcon(-13.6, -8.4, -5.0, -3.4, z + (.0 if i else .1)); m.baie(-12.6, z + .3, 1.6, 2.1, -3.4, "#f2f1ee", 2, verre="#2a5f8c")
        for x in (-1.4, 1.6, 5, 8.2, 11.4): m.baie(x, z + 1, 1.0 if x in (1.6, 8.2) else 1.6, 1.3 if x not in (1.6, 8.2) else .9, -5, "#f2f1ee", 2, verre="#2a5f8c")
    return m
@lieu
def hotel_brique(): # briques rouges, arches, kiosques à toit de tuiles
    m = M(); b = "#8c3f30"; m.boite((-7, -6, 0), (7, 6, 13.6), b, "brique"); m.boite((7, -6, 0), (7.6, 6.2, 14.4), BETON, "beton"); m.boite((-7.2, -6.6, 12.6), (7.2, -6, 13.2), "#a9c8d4"); m.boite((-7.2, -6.6, 9.4), (7.2, -6, 9.7), "#a9c8d4")
    for z in (3.6, 6.8, 10):
        for x in (-5.6, 1.0): m.balcon(x, x + 2.2, -7.2, -6, z, "#d8d6d0", False, "#8c3f30"); m.boite((x + .2, -6.04, z), (x + 2, -6, z + 1.7), "#1c1210"); m.f([(x + .2, -6.04, z + 1.7), (x + 2, -6.04, z + 1.7), (x + 1.1, -6.04, z + 2.5)], "#1c1210")
        m.baie(-2.8, z + .6, .9, 1.4, -6, "#5b2a20", 1); m.baie(-1, z + .6, .9, 1.4, -6, "#5b2a20", 1); m.baie(3.8, z + .3, 2.6, 2, -6, "#dfe3e4", 2, verre="#7fa9bb")
    for x in (-6.4, -3.2, 0, 3.2): m.boite((x, -6.05, .1), (x + 2.2, -6, 2.6), "#2a1712")
    m.balcon(-7, 7, -6, 6, 13.8, "#d8d6d0", False)
    for x, y, r, h in ((2.6, -1.6, 4.2, 3), (-3.6, 1.5, 2.8, 2.4)):
        for i in range(8): a = i * pi / 4 + pi / 8; q = a + pi / 4; m.tube([(x + cos(a) * r * .82, y + sin(a) * r * .82, 13.8), (x + cos(a) * r * .82, y + sin(a) * r * .82, 13.8 + h)], .12, "#5b2a20", n=5); A, B = (x + cos(a) * r, y + sin(a) * r, 13.7 + h), (x + cos(q) * r, y + sin(q) * r, 13.7 + h); m.f([A, B, (x, y, 13.7 + h + r * .62)], "#b0583e", "tuile", [(0, 0), (3, 0), (1.5, 3)]); m.f([B, A, (x, y, 13.7 + h)], "#5b2a20")
    return m
@lieu
def coin_orange(): # immeuble d'angle : rez-de-chaussée de pierres, grande affiche sur le toit
    m = M(); c = "#c98246"; m.boite((-11, -6, 3.4), (11, 6, 12), c, "mur0"); m.boite((-11, -6, 0), (11, 6, 3.4), "#c9b48c", "galets"); m.boite((-11.2, -6.2, 3.3), (11.2, 6, 3.6), "#8a5a30"); m.boite((-11.1, -6.1, 12), (11.1, 6, 12.3), "#8a5a30")
    for z in (4.6, 8.4):
        for x in (-9.6, -5.4, -1.2, 3): m.baie(x, z, 2, 1.7, -6, "#efe8dc", 3, verre="#39444c")
    m.boite((7, -6.15, 3.7), (10.6, -6, 11.8), "#eef0f2"); m.affiche([(7.1, -6.17, 5), (10.5, -6.17, 5), (10.5, -6.17, 9), (7.1, -6.17, 9)], pub(2))
    for x in (-10, -3.5, 3.4): m.baie(x, .3, 4.6, 2.5, -6, "#4d5a62", 3); m.f([(x - .5, -6, 3.2), (x - .5, -7.8, 2.6), (x + 5.2, -7.8, 2.6), (x + 5.2, -6, 3.2)], "#1f62b8", "toile"); m.f([(x + 5.2, -6, 3.19), (x + 5.2, -7.8, 2.59), (x - .5, -7.8, 2.59), (x - .5, -6, 3.19)], "#174a8c", "toile")
    enseigne(m, 5, -9.5, -5.4, 2.0, -7.7, .6)
    for x in (-9, -3, 3, 9): m.tube([(x, -5, 12), (x, -5, 13.2)], .08, "#44484c", n=5)
    m.boite((-10.4, -5.4, 13), (10.4, -5, 17.6), "#d8d8d6"); m.affiche([(-10.2, -5.45, 13.2), (10.2, -5.45, 13.2), (10.2, -5.45, 17.4), (-10.2, -5.45, 17.4)], pub(0)); return m
@lieu
def pharmacie():
    m = M(); c = "#d3c7ae"; m.boite((-10, -4, 0), (10, 6, 10.6), c, "mur0"); m.boite((-10.4, -6.6, 3.5), (10.4, -4, 4.1), "#c4b89e")
    for x in (-10.2, -3.4, 3.4, 9.2): m.boite((x, -6.6, 0), (x + 1, -5.6, 10.6), "#c9a98c", "galets")
    m.boite((-10.4, -6.6, 10.4), (10.4, 6, 10.9), "#c4b89e"); m.boite((-10.4, -6.6, 7), (10.4, -4, 7.3), "#c4b89e"); enseigne(m, 1, -9, 9, 2.55, -6.65, 1.1)
    for x in (-9, -2.2, 4.6): m.baie(x, .2, 4.4, 2.4, -4, "#e8e8e6", 4, verre="#234a3c"); m.baie(x + .4, 4.9, 1.8, 1.5, -4, "#e8e4da", 2); m.baie(x + 2.6, 4.9, 1.2, 2, -4, "#e8e4da", 1); m.baie(x + .4, 8, 1.8, 1.5, -4, "#e8e4da", 2)
    for z in (4.15, 7.35): m.balcon(-9.2, 9.2, -6.5, -4, z, "#4a5a52", False, "#c4b89e")
    x, z, y = -11, 4.6, -7 # croix verte
    for a, b in (((x - .3, z - .9), (x + .3, z + .9)), ((x - .9, z - .3), (x + .9, z + .3))): m.boite((a[0], y - .12, a[1]), (b[0], y + .12, b[1]), "#17b25e", "lumiere")
    for q in (-6, 0, 6): m.tube([(q, -7.4, 0), (q, -7.4, 1)], .05, "#c92a26", n=6); m.tube([(q + 1.6, -7.4, 0), (q + 1.6, -7.4, 1)], .05, BLANC, n=6)
    return m
@lieu
def echoppes(): # rangée de boutiques sous tôle
    m = M(); R = random.Random(2); x = -9
    for i, (c, e) in enumerate((("#1f56b0", 2), ("#2a8c8c", 3), ("#c9a23a", 4), ("#1f56b0", 6), ("#8c3a2e", 7))):
        l = 3.6; m.boite((x, -2.4, 0), (x + l, 2.6, 2.7), ["#d8cfb8", "#3f8f92", "#dcc98c", "#c9c4b4", "#d9d2bf"][i], "mur0"); m.boite((x + .3, -2.44, 0), (x + l - .3, -2.4, 2.3), "#17120f")
        for k in (0, 1): m.boite((x + .3 + k * (l - 1.2), -3.0, .05), (x + .36 + k * (l - 1.2), -2.4, 2.3), c)
        for h in range(3): m.boite((x + .5, -2.5, .5 + h * .6), (x + l - .5, -2.2, .54 + h * .6), "#8a6f4c"); [m.boite((x + .6 + q * .3, -2.48, .54 + h * .6), (x + .8 + q * .3, -2.25, .54 + h * .6 + R.uniform(.15, .32)), R.choice(["#c8352c", "#e8c33a", "#2f7fc0", "#3f9a55", "#e9e4d8", "#d8722a"])) for q in range(8)]
        z = 2.75 + (i % 2) * .15; m.f([(x - .15, -4.4, z - .35), (x + l + .15, -4.4, z - .35), (x + l + .15, 2.9, z + .75), (x - .15, 2.9, z + .75)], [c, "#8f8a80", "#7a4a34", c, "#a09a90"][i], "tole"); m.f([(x - .15, 2.9, z + .74), (x + l + .15, 2.9, z + .74), (x + l + .15, -4.4, z - .36), (x - .15, -4.4, z - .36)], "#5b564e", "tole")
        for q in (x, x + l): m.tube([(q, -4.2, 0), (q, -4.2, z - .3)], .045, "#5a4632", n=5)
        enseigne(m, e, x + .1, x + l - .1, z - .3, -4.42, .62); x += l
    return m

# ------------------------------------------------------------------ mobilier de rue
@lieu
def panneau_pub(n=0):
    m = M()
    for x in (-2.4, 2.4): m.tube([(x, 0, 0), (x, 0, 3.4)], .13, "#5a5f64", n=8)
    m.boite((-3.6, -.12, 3), (3.6, .12, 6.4), "#4a4e52"); a = [(-3.5, -.14, 3.1), (3.5, -.14, 3.1), (3.5, -.14, 6.3), (-3.5, -.14, 6.3)]; m.affiche(a, pub(n)); m.affiche([(-x, .14, z) for x, y, z in a], pub((n + 1) % 4)); return m
for _i in range(4): LIEUX["panneau_%d" % (_i + 1)] = lambda n=_i: panneau_pub(n)
LIEUX.pop("panneau_pub")
def parasol(c1, c2, seed):
    m = M(); R = random.Random(seed); m.tube([(0, 0, 0), (0, 0, 2.45)], .03, "#8a6a48", n=5)
    for i in range(8):
        a, b = i * pi / 4, (i + 1) * pi / 4; r = 1.55; A, B, T = (cos(a) * r, sin(a) * r, 1.95), (cos(b) * r, sin(b) * r, 1.95), (0, 0, 2.5); c = c1 if i % 2 else c2; m.f([A, B, T], c, "toile"); m.f([B, A, T], c, "toile"); f = lambda p: (p[0] * 1.01, p[1] * 1.01, 1.78); m.f([f(A), f(B), B, A], c, "toile"); m.f([f(B), f(A), A, B], c, "toile")
    m.boite((-.9, -.55, .62), (.9, .45, .68), "#9a7850", "bois"); [m.boite((x, y, 0), (x + .06, y + .06, .62), "#7a5c3a") for x in (-.88, .82) for y in (-.52, .38)]
    for q in range(5): # cuvettes et tas de fruits
        x = -.7 + q * .35; m.tube([(x, -.05, .68), (x, -.05, .78)], [.12, .17], R.choice(["#c9ccd0", "#3f7fb8", "#c84a3a", "#d8b43a"]), n=10); c = R.choice(["#e07a1c", "#d8b82e", "#8fae3a", "#b8342a", "#6b8f2e"])
        for k in range(6): a = k * 2.4; r = .11 * math.sqrt(k / 6); m.boule((x + cos(a) * r, -.05 + sin(a) * r, .82 + .05 * (1 - k / 6)), .05, c, n=5, m=3)
    m.boite((.2, .75, .38), (.56, 1.1, .42), "#2f9a50"); [m.tube([(x, y, 0), (x, y, .38)], .02, "#2f9a50", n=4) for x in (.23, .53) for y in (.78, 1.07)]; return m
LIEUX["parasol_1"] = lambda: parasol("#e4e0d6", "#d5cfc2", 1); LIEUX["parasol_2"] = lambda: parasol("#c83a34", "#e8c23a", 2); LIEUX["parasol_3"] = lambda: parasol("#23418c", "#2f58b0", 3); LIEUX["parasol_4"] = lambda: parasol("#d9a08c", "#e6ddd0", 4)
@lieu
def feu_tricolore():
    m = M(); m.tube([(0, 0, 0), (0, 0, 5.6)], [.09, .07], "#7d8388", n=8); m.tube([(0, 0, 5.4), (0, -3.6, 5.8)], .05, "#7d8388", n=6)
    for y, z in ((-3.5, 5.1), (-.15, 2.6)):
        m.boite((-.17, y - .1, z), (.17, y + .15, z + .95), "#17181a")
        for i, c in enumerate(("#1fdf6c", "#ffb020", "#ff2a1c")): m.tube([(0, y - .1, z + .17 + i * .3), (0, y - .13, z + .17 + i * .3)], .11, c, "tricolore", 12)
    return m
@lieu
def poteau():
    m = M(); m.tube([(0, 0, 0), (0, 0, 8.6)], [.17, .10], "#a39c90", "beton", 8); m.boite((-1, -.05, 8.0), (1, .05, 8.14), "#8f887c")
    for x in (-.9, 0, .9): m.tube([(x, 0, 8.14), (x, 0, 8.32)], .045, "#4a3a30", n=6)
    m.tube([(.12, 0, 6), (.12, 0, 6.5)], .2, "#6f757a", n=8); return m

def exporter(nom, m, dossier=KIT, fiche=True):
    o = m.objet(nom, nom in GENS) if isinstance(m, M) else m; glb(os.path.join(dossier, nom + ".glb"), [o]); P = [v.co for v in o.data.vertices]; a = [min(p[k] for p in P) for k in range(3)]; b = [max(p[k] for p in P) for k in range(3)]; print("%-18s %6d faces  %.1f x %.1f x %.1f" % (nom, sum(len(p.vertices) - 2 for p in o.data.polygons), b[0] - a[0], b[1] - a[1], b[2]), flush=True)
    return [round(x, 2) for x in (*a[:2], *b)]
if __name__ == "__main__":
    try: vie = open(os.path.join(ICI, "lome_vie.py"), encoding="utf-8").read(); exec(vie)
    except FileNotFoundError: pass
    exec(open(os.path.join(ICI, "lome_lieux.py"), encoding="utf-8").read())
    exec(open(os.path.join(ICI, "lome_moderne.py"), encoding="utf-8").read())
    for f_ in ("lome_interieurs.py", "lome_villa.py", "lome_societes.py", "lome_salles.py", "lome_pieces.py", "lome_immeubles.py", "lome_videos.py", "lome_aeroport.py", "lome_avions.py"): os.path.exists(os.path.join(ICI, f_)) and exec(open(os.path.join(ICI, f_), encoding="utf-8").read())
    bpy.ops.wm.read_factory_settings(use_empty=True); ch = os.path.join(G, "donnees", "lieux.json"); F = json.load(open(ch)) if os.path.exists(ch) else {}
    if sys.argv[1:2] == ["pieces"]: # « pieces » : toutes ; « pieces 0/4 » : un quart ; « pieces cdi coffre » : seulement celles-là
        Q = sys.argv[2:] or list(PIECES); Q = list(PIECES)[int(Q[0][0])::int(Q[0][2])] if "/" in Q[0] else Q; R_ = {n: exporter_piece(n, PIECES[n]()) for n in Q}; import fcntl; v = open("/tmp/pieces.verrou", "w"); fcntl.flock(v, fcntl.LOCK_EX); cp = os.path.join(G, "donnees", "pieces.json"); T = json.load(open(cp)) if os.path.exists(cp) else {}; T.update(R_); json.dump(T, open(cp, "w"), separators=(",", ":")); sys.exit()
    L = sys.argv[1:] or list(LIEUX); k = [x for x in L if "/" in x]; L = list(LIEUX)[int(k[0][0])::int(k[0][2])] if k else L # « 0/4 » : un quart des modèles
    exec(open(os.path.join(ICI, "lome_facades.py"), encoding="utf-8").read())
    for n in L:
        r = LIEUX[n]()
        if n in HABILLES and isinstance(r, M): print("habillé", n, habiller_murs(r, n))
        F[n] = exporter_place(n, r) if isinstance(r, Place) else exporter(n, r)
        F[n] = F[n] + [int(F[n][4] < 11)]
        if hasattr(r, "ens"): F["ens:" + n] = [round(v, 2) for v in r.ens]
        if hasattr(r, "autos"): F["autos:" + n] = r.autos
    import fcntl; v = open("/tmp/lieux.verrou", "w"); fcntl.flock(v, fcntl.LOCK_EX); T = json.load(open(ch)) if os.path.exists(ch) else {}; T.update({k: v for k, v in F.items() if k.split(":")[-1] in L}); json.dump(T, open(ch, "w"), indent=0); v.close()
