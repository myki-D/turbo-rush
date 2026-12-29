# ============================================================================
# LOMÉ DRIVING — les 11 véhicules en 3D, entièrement construits par script (testé sur Blender 4.5 et 5.3)
#
# Dans Blender : onglet « Scripting » > Open > ce fichier > choisir MODELE ci-dessous > Run Script (▶)
# Sans fenêtre : blender -b -P voitures_sapy.py -- --modele tous --sortie dossier [--rendu]
#
# Unités : mètres. X = avant, Y = gauche, Z = haut. Sol à Z = 0.
# Cotes publiées, sauf l’empattement de la Dashing et de la X90 Plus (estimé). Le dessin est une interprétation, pas une copie d'usine.
# ============================================================================
MODELE = "t2"   # t1 t2 x50 x70 x70plus x90plus dashing s05 s06 s07 grandavenue

import bpy, math, sys, os
from math import sin, cos, pi, radians
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- réglages
COULEUR = "#c9b48a"      # peinture (beige du jeu Lomé Driving)
TOIT_NOIR = True         # toit noir ou couleur carrosserie
JANTES = "#2b2d31"       # gris foncé
PLAQUE = "LOMÉ DRIVING"
JANTE = dict(n=6, double=True, larg=1., tordu=0., toutchemin=True)   # dessin des roues
T1 = False               # la T1 partage la base de la T2

EMP = 2.80               # empattement
XAV, XAR = EMP / 2, -EMP / 2
RP, LP = 0.395, 0.255    # pneu : rayon, largeur
YR = 0.845               # centre de roue en Y
HW = 0.955               # demi-largeur de caisse (hors élargisseurs)
ZB, ZC = 0.40, 1.13      # bas de caisse, ceinture de caisse

# ---------------------------------------------------------------- outils
def lin(h):
    c = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)

V = {}                   # cotes du véhicule en cours (vide pour T1 et T2)
MATS = {}
def mat(nom, col, metal=0., rug=.5, vernis=0., emi=0., alpha=1.):
    m = bpy.data.materials.new(nom)
    if m.node_tree is None: m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(col)
    b.inputs["Base Color"].default_value = c
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rug
    b.inputs["Coat Weight"].default_value = vernis
    b.inputs["Coat Roughness"].default_value = .04
    if emi:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emi
    m.diffuse_color = c
    MATS[nom] = m
    return m

COL = None
def objet(nom, verts, faces, materiau, lisse=35):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.materials.append(MATS[materiau])
    me.validate(); me.update()
    o = bpy.data.objects.new(nom, me); COL.objects.link(o)
    normales(o); lisser(o, lisse)
    return o

def normales(o):
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()

def lisser(o, angle):
    me = o.data
    me.polygons.foreach_set("use_smooth", [angle > 0] * len(me.polygons))
    if angle > 0 and hasattr(me, "set_sharp_from_angle"): me.set_sharp_from_angle(angle=radians(angle))
    me.update()

def appliquer(o):
    """remplace le maillage par le résultat de ses modificateurs"""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    vieux = o.data; o.modifiers.clear(); o.data = me; me.name = o.name
    if vieux.users == 0: bpy.data.meshes.remove(vieux)
    return o

def biseau(o, l, seg=2, angle=35, lisse=35):
    m = o.modifiers.new("b", "BEVEL"); m.width = l; m.segments = seg; m.limit_method = "ANGLE"; m.angle_limit = radians(angle)
    appliquer(o); lisser(o, lisse); return o

def couper(o, outils, lisse=35, op="DIFFERENCE"):
    for c in outils:
        n = len(o.data.vertices)
        m = o.modifiers.new("c", "BOOLEAN"); m.operation = op; m.solver = "EXACT"; m.object = c
        if hasattr(m, "material_mode"): m.material_mode = "TRANSFER"
        appliquer(o)
        if op == "DIFFERENCE" and len(o.data.vertices) < n * .5: print("ATTENTION : découpe ratée sur", o.name, "par", c.name)
        bpy.data.objects.remove(c, do_unlink=True)
    lisser(o, lisse); return o

def arrondi(P, r, n=5):
    """polygone fermé aux coins arrondis ; r : un rayon ou un par coin. Nombre de points constant."""
    out = []; N = len(P)
    for i in range(N):
        a, p, b = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % N])
        ri = r[i] if isinstance(r, (list, tuple)) else r
        u, v = (a - p), (b - p); lu, lv = u.length, v.length; u.normalize(); v.normalize()
        t = pi - u.angle(v) if u.length and v.length else 0
        d = min(ri * math.tan(max(t, 1e-6) / 2), lu * .49, lv * .49)
        if d < 1e-4: d = min(lu, lv) * .3     # points alignés : on les répartit pour ne jamais les superposer
        p0, p1 = p + u * d, p + v * d
        for k in range(n + 1):
            s = k / n; out.append(tuple(p0 * (1 - s) ** 2 + p * 2 * s * (1 - s) + p1 * s * s))
    return out

def loft(nom, anneaux, materiau, lisse=35, bouts=True, ferme=False):
    n = len(anneaux[0]); V = [v for a in anneaux for v in a]; F = []
    m = len(anneaux)
    for i in range(m if ferme else m - 1):
        for k in range(n):
            a, b = i * n, ((i + 1) % m) * n
            F.append((a + k, a + (k + 1) % n, b + (k + 1) % n, b + k))
    if bouts and not ferme: F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    return objet(nom, V, F, materiau, lisse)

AXES = {"x": lambda p, h: (h, p[0], p[1]), "y": lambda p, h: (p[0], h, p[1]), "z": lambda p, h: (p[0], p[1], h)}
def prisme(nom, P, axe, h0, h1, materiau, bis=0, lisse=35):
    f = AXES[axe]; o = loft(nom, [[f(p, h0) for p in P], [f(p, h1) for p in P]], materiau, lisse)
    return biseau(o, bis, 2) if bis else o

def boite(nom, c, t, materiau, bis=.006, rot=(0, 0, 0), seg=2):
    x, y, z = (v / 2 for v in t); M = Matrix.Translation(c) @ (Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X"))
    V = [M @ Vector((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    o = objet(nom, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], materiau)
    return biseau(o, bis, seg) if bis else o

def tour(nom, profil, c, materiau, axe="y", seg=64, lisse=35, ferme=True):
    """solide de révolution ; profil : (rayon, position sur l'axe)"""
    A = []
    for i in range(seg):
        a = 2 * pi * i / seg; s, k = sin(a), cos(a)
        A.append([(c[0] + r * k, c[1] + h, c[2] + r * s) if axe == "y" else (c[0] + h, c[1] + r * k, c[2] + r * s) for r, h in profil])
    n = len(profil); F = []
    for i in range(seg):
        for k in range(n if ferme else n - 1):
            a, b = i * n, ((i + 1) % seg) * n; F.append((a + k, a + (k + 1) % n, b + (k + 1) % n, b + k))
    return objet(nom, [v for a in A for v in a], F, materiau, lisse)

def rainure(P, l, axe, h0, h1, materiau="noir"):
    """cadre mince fermé qui suit le contour P : sert à creuser les joints de portes"""
    N = len(P); ext, inn = [], []
    for i in range(N):
        a, p, b = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % N])
        t = ((p - a).normalized() + (b - p).normalized()).normalized(); q = Vector((-t.y, t.x)) * l / 2
        ext.append(tuple(p + q)); inn.append(tuple(p - q))
    f = AXES[axe]
    return loft("rainure", [[f(p, h0) for p in ext], [f(p, h1) for p in ext], [f(p, h1) for p in inn], [f(p, h0) for p in inn]], materiau, ferme=True)

def barre(nom, P, r, materiau, seg=10):
    """tube le long d'une suite de points"""
    A = []
    for i, p in enumerate(P):
        p = Vector(p); t = (Vector(P[min(i + 1, len(P) - 1)]) - Vector(P[max(i - 1, 0)])).normalized()
        u = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((0, 1, 0))).normalized(); v = t.cross(u)
        A.append([p + (u * cos(2 * pi * k / seg) + v * sin(2 * pi * k / seg)) * r for k in range(seg)])
    return loft(nom, A, materiau, 50)

def texte(nom, t, taille, pos, rot, materiau, ep=.004, etire=1., gras=.0):
    cu = bpy.data.curves.new(nom, "FONT"); cu.body = t; cu.size = taille; cu.extrude = ep; cu.offset = gras
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_character = 1.12
    o = bpy.data.objects.new(nom, cu); COL.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o, do_unlink=True)
    me.transform(Matrix.Translation(pos) @ rot @ Matrix.Diagonal((etire, 1, 1, 1)))
    me.materials.clear(); me.materials.append(MATS[materiau])
    o = bpy.data.objects.new(nom, me); COL.objects.link(o); return o

FACE_AV = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # texte lisible de l'avant
FACE_AR = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))    # ... de l'arrière
FACE_G = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # ... du côté gauche (+Y)
FACE_D = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # ... du côté droit (-Y)

def rect(cx, cy, l, h, r=.02, n=4):
    return arrondi([(cx - l / 2, cy - h / 2), (cx + l / 2, cy - h / 2), (cx + l / 2, cy + h / 2), (cx - l / 2, cy + h / 2)], r, n)

def plan(xf, xr, hw, z, rf=.1, rr=.06, bombe=0., n=6):
    """contour vu de dessus : avant xf (bombé), arrière xr"""
    P = arrondi([(xr, hw), (xr, -hw), (xf, -hw), (xf, -hw / 2), (xf, 0), (xf, hw / 2), (xf, hw)], [rr, rr, rf, .3, .3, .3, rf], n)
    return [(x + (bombe * (1 - (y / hw) ** 2) if x > (xf + xr) / 2 else 0), y, z) for x, y in P]

# ---------------------------------------------------------------- scène vide
def vider():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for d in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
        for x in list(d):
            if x.users == 0: d.remove(x)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)

def materiaux():
    mat("peinture", COULEUR, .35, .32, 1.)
    mat("toit", "#0d0e10" if TOIT_NOIR else COULEUR, .2, .25, 1.)
    mat("noir", "#050506", 0, .6)
    mat("plastique", "#17181a", 0, .62)
    mat("laque", "#08090b", .1, .12, 1.)
    mat("vitre", "#0b1014", .0, .04, 1.)
    mat("alu", "#b9bdc2", .9, .32)
    mat("chrome", "#e6e9ee", 1., .08)
    mat("jante", JANTES, .75, .3, .6)
    mat("jante_usinee", "#c3c7cc", .95, .22)
    mat("pneu", "#0f0f10", 0, .82)
    mat("etrier", "#d8551f", .1, .35, .6)
    mat("feu_blanc", "#eef5ff", 0, .2, 0, 5.)
    mat("optique", "#aeb8c4", .6, .08, 1.)
    mat("feu_rouge", "#d8080c", 0, .2, .6, 1.4)
    mat("rouge", "#7c0508", 0, .15, 1.)
    mat("orange", "#ff7a10", 0, .25, .5, .6)
    mat("plaque", "#f1f1ee", 0, .4)

# ---------------------------------------------------------------- caisse
def arche(cx, d=0., bas=-.6, n=28):
    """contour carré-arrondi du passage de roue, de l'avant vers l'arrière"""
    a, b, e = .475 + d, .468 + d, 2 / 2.9; P = [(cx + a, RP + bas)]
    for i in range(n + 1):
        t = pi * i / n; c, s = cos(t), sin(t)
        P.append((cx + a * math.copysign(abs(c) ** e, c), RP + b * max(s, 0) ** e))
    return P + [(cx - a, RP + bas)]

def caisse():
    A = []
    xs = [-2.275, -2.26, -2.235, -2.20, -2.1, -1.8, -1.4, -1.0, -.5, 0, .5, .9, 1.2, 1.5, 1.75, 1.9, 2.0, 2.08, 2.14, 2.19, 2.225, 2.245, 2.255]
    for x in xs:
        hw, zt, zb = HW, ZC, ZB
        if x > 1.75: hw = HW - .16 * (1 - math.sqrt(max(0, 1 - ((x - 1.75) / .51) ** 2)))   # coins avant arrondis en plan
        if x < -2.1: hw = HW - .07 * (1 - math.sqrt(max(0, 1 - ((-2.1 - x) / .18) ** 2)))
        if x > .8: zt = ZC + .015 - .055 * ((x - .8) / 1.45) ** 2                             # capot presque plat, qui plonge un peu
        if x > 2.2: zt -= .5 * (x - 2.2); zb += .3 * (x - 2.2)
        c = .035 if x > .7 else .0
        P = arrondi([(-hw + .05, zb), (hw - .05, zb), (hw, .84), (hw - .03, zt - .02), (hw - .10, zt + c * .6), (0, zt + c), (-hw + .10, zt + c * .6), (-hw + .03, zt - .02), (-hw, .84)],
                    [.05, .05, .5, .06, .08, 1., .08, .06, .5], 5)
        A.append([(x, y, z) for y, z in P])
    o = loft("Caisse", A, "peinture", 40)
    outils = []
    for s in (1, -1):
        for cx in (XAV, XAR): outils.append(prisme("arche", arche(cx), "y", s * .52, s * 1.3, "noir"))
        h0, h1 = s * (HW - .055), s * 1.2
        av = [(.80, .56), (.80, 1.06), (.80, 1.3), (-.20, 1.3), (-.20, .56)]
        ar = [(-.21, .56), (-.21, 1.3), (-1.13, 1.3), (-1.13, .95), (-1.06, .90), (-.885, .78), (-.86, .56)]
        outils.append(rainure(arrondi(av, .03, 3), .007, "y", h0, h1)); outils.append(rainure(arrondi(ar, .03, 3), .007, "y", h0, h1))
    # joints du capot : dessus et flancs
    outils.append(rainure(rect(1.47, 0, 1.30, 1.60, .05), .007, "z", 1.02, 1.4))
    # trappe à carburant (côté droit) et hayon
    outils.append(rainure(rect(-1.72, .98, .17, .17, .03), .005, "y", -(HW - .04), -1.2))
    outils.append(rainure(rect(0, 1.0, 1.52, .72, .05), .008, "x", -2.25, -2.5))
    outils.append(boite("nez", (2.35, 0, .45), (.52, 2.4, .54), "noir", 0))   # place du pare-chocs avant
    couper(o, outils, 40)
    # bossage central du capot, avec deux nervures
    A = []
    for x in [.92, .96, 1.1, 1.4, 1.7, 1.95, 2.06, 2.09]:
        z = ZC + .015 - .055 * ((x - .8) / 1.45) ** 2 + .035; e = .0 if x in (.92, 2.09) else .022
        P = [(-.60, z - .03), (.60, z - .03), (.58, z - .012 + e), (.53, z - .004 + e), (.47, z - .001 + e * .4), (0, z + .002 + e * .4), (-.47, z - .001 + e * .4), (-.53, z - .004 + e), (-.58, z - .012 + e)]
        A.append([(x, y, zz) for y, zz in P])
    loft("Capot_bossage", A, "peinture", 28)

def protections():
    for s, c in ((1, "G"), (-1, "D")):
        for cx, n in ((XAV, "av"), (XAR, "ar")):   # élargisseurs d'ailes
            I, E = arche(cx, -.004, -.02), arche(cx, .07, -.02); A = []
            for p, q in zip(I, E):
                m = lambda k: (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
                A.append([(p[0], s * .80, p[1]), (p[0], s * .985, p[1]), (*[(m(.12)[0])], s * 1.0, m(.12)[1]), (m(.7)[0], s * 1.003, m(.7)[1]), (m(.95)[0], s * .985, m(.95)[1]), (q[0], s * .93, q[1]), (q[0], s * .80, q[1])])
            loft(f"Elargisseur_{n}_{c}", A, "plastique", 40)
        # bas de caisse, bande de protection et marchepied
        prisme(f"Bas_de_caisse_{c}", [(XAV - .52, .33), (XAR + .52, .33), (XAR + .52, .50), (XAR + .55, .545), (XAV - .55, .545), (XAV - .52, .50)], "y", s * .75, s * .975, "plastique", .012)
        boite(f"Marchepied_{c}", (0, s * .918, .325), (1.66, .17, .045), "plastique", .015)
        boite(f"Marchepied_alu_{c}", (0, s * .930, .349), (1.50, .10, .006), "alu", .002)
        for i in range(9): boite(f"Marchepied_strie_{c}{i}", (-.68 + i * .17, s * .930, .353), (.09, .07, .006), "plastique", .002)

# ---------------------------------------------------------------- habitacle
Z0, Z1 = 1.09, 1.775
def cab(z, d=0.):
    k = (z - 1.13) / (1.76 - 1.13)
    return dict(xf=.93 - .56 * k - d, xr=-2.235 + .055 * k + d, hw=.915 - .105 * k - .012 * k * k - d)
def flanc(z, d=0.): return cab(z, d)["hw"]
INC = math.atan(.117 / .63)

def habitacle():
    zs = [Z0, 1.13, 1.25, 1.4, 1.55, 1.68, Z1]
    o = loft("Habitacle", [plan(**cab(z), z=z, rf=.09, rr=.07, bombe=.07) for z in zs], "peinture", 40)
    v = [z for z in zs]
    loft("Vitrage", [plan(**cab(z, .02), z=z, rf=.08, rr=.06, bombe=.07) for z in v], "vitre", 40)
    outils = []
    zb, zh = 1.185, 1.685
    for s in (1, -1):
        outils.append(prisme("f", arrondi([(-1.10, zb), (.745, zb), (.325, zh), (-1.10, zh)], [.04, .02, .04, .04], 5), "y", s * .55, s * 1.2, "noir"))
        outils.append(prisme("f", arrondi([(-1.93, zb), (-1.24, zb), (-1.24, zh), (-1.93, zh)], .04, 5), "y", s * .55, s * 1.2, "noir"))
    outils.append(prisme("pb", arrondi([(-.80, 1.165), (.80, 1.165), (.725, 1.715), (-.725, 1.715)], .05, 5), "x", .15, 1.4, "noir"))
    outils.append(prisme("lun", arrondi([(-.66, 1.24), (.66, 1.24), (.63, 1.68), (-.63, 1.68)], .05, 5), "x", -1.95, -2.6, "noir"))
    couper(o, outils, 40)
    for s, c in ((1, "G"), (-1, "D")):
        zm = (zb + zh) / 2
        boite(f"Montant_B_{c}", (-.205, s * (flanc(zm) - .006), zm), (.11, .022, .515), "laque", .004, (s * INC, 0, 0))
        boite(f"Joint_vitre_{c}", (-.19, s * (flanc(zb) + .002), zb - .008), (1.84, .014, .018), "laque", .004)
        boite(f"Joint_custode_{c}", (-1.585, s * (flanc(zb) + .002), zb - .008), (.70, .014, .018), "laque", .004)
        # grille noire verticale du montant arrière, dans le prolongement des feux
        g = cab(1.45); boite(f"Grille_arriere_{c}", (g["xr"] - .004, s * (g["hw"] - .088), 1.45), (.030, .095, .50), "laque", .010, (s * INC, .087, 0))
        for i in range(8):
            z = 1.255 + i * .056; g = cab(z)
            boite(f"Grille_lame_{c}{i}", (g["xr"] - .021, s * (g["hw"] - .088), z), (.012, .070, .018), "plastique", .004)
    # essuie-glaces
    for y in (-.42, .22):
        P = [(.955 + .07 * (1 - ((y + t * .5) / .9) ** 2) - .025 - t * .02, y + t * .5, 1.185 + t * .03) for t in (0, .25, .5, .75, 1)]
        barre("Essuie_glace", P, .008, "noir", 6); boite("Essuie_bras", (.985, y + .22, 1.178), (.02, .30, .014), "noir", .004)

def toit():
    A = [plan(cab(1.72)["xf"] + .015, -2.20, flanc(1.72) + .012, 1.722, .09, .08, .07), plan(cab(1.72)["xf"] + .035, -2.25, flanc(1.72) + .02, 1.745, .1, .08, .07),
         plan(.36, -2.25, .815, 1.775, .1, .08, .07), plan(.32, -2.20, .785, 1.802, .1, .08, .07), plan(.22, -2.08, .70, 1.818, .1, .08, .05), plan(.0, -1.7, .4, 1.824, .1, .08, .03)]
    o = loft("Toit", A, "toit", 40)
    couper(o, [rainure(rect(-.62, 0, 1.30, 1.06, .06), .008, "z", 1.79, 1.9)], 40)
    boite("Toit_vitre", (-.62, 0, 1.8165), (1.26, 1.02, .016), "vitre", .005)
    for s, c in ((1, "G"), (-1, "D")):
        y = s * .735
        bt = .037 if T1 else 0
        barre(f"Barre_toit_{c}", [(.12, y, 1.80), (.06, y, 1.838 - bt), (-.02, y, 1.858 - bt), (-.6, y, 1.862 - bt), (-1.3, y, 1.862 - bt), (-1.88, y, 1.858 - bt), (-1.97, y, 1.838 - bt), (-2.03, y, 1.80)], .018, "plastique")
        for x in (-.66, -1.28): boite(f"Pied_barre_{c}", (x, y, 1.832 - bt * .5), (.09, .03, .05 - bt * .6), "plastique", .008)
    boite("Troisieme_feu", (-2.253, 0, 1.752), (.012, .34, .016), "feu_rouge", .003)
    # antenne requin
    loft("Antenne", [[(x0, -w, 1.812), (x0 + l, -w * .5, 1.812), (x0 + l, w * .5, 1.812), (x0, w, 1.812)] if h == 0 else [(x0, -w, 1.812 + h), (x0 + l, -w * .5, 1.812 + h), (x0 + l, w * .5, 1.812 + h), (x0, w, 1.812 + h)]
         for x0, l, w, h in [(-2.02, .17, .032, 0), (-2.025, .12, .022, .03 if not T1 else .016), (-2.03, .05, .008, .058 if not T1 else .031)]], "toit", 40)

# ---------------------------------------------------------------- avant
def avant():
    X = 2.262
    prisme("Calandre", rect(0, .925, 1.62, .245, .055, 6), "x", 2.12, X + .012, "laque", .008)
    prisme("Calandre_contour", rect(0, .925, 1.66, .285, .07, 6), "x", 2.10, X - .006, "plastique", .008)
    for i in range(4): boite(f"Calandre_lame{i}", (X + .014, 0, .845 + i * .053), (.014, 1.02, .010), "plastique", .003)
    for i in range(17): boite(f"Calandre_maille{i}", (X + .011, -.48 + i * .06, .925), (.010, .008, .19), "plastique", .002)
    texte("Lettres_JETOUR", "JETOUR", .135, (X + .026, 0, .925), FACE_AV, "feu_blanc", .006, 1.55, .002)
    if T1: phares_t1(X)
    else: phares_t2(X)
    bouclier(X)

def phares_t1(X):   # T1 : feux en trèfle, quatre pétales par phare
    for s, c in ((1, "G"), (-1, "D")):
        y = s * .665; xp = X + .012
        prisme(f"Phare_{c}", rect(y, .925, .25, .205, .05, 6), "x", 2.15, xp + .008, "noir", .004)
        for k, (dy, dz) in enumerate(((-.056, -.047), (.056, -.047), (.056, .047), (-.056, .047))):
            o = rainure(rect(y + dy, .925 + dz, .088, .074, .030, 5), .013, "x", xp, xp + .016, "feu_blanc"); o.name = f"Petale_{c}{k}"
            tour(f"Optique_{c}{k}", [(0.0001, .010), (.014, .008), (.021, 0), (.021, -.02), (.0001, -.02)], (xp + .010, y + dy, .925 + dz), "optique", "x", 20, 50, False)
        boite(f"Clignotant_{c}", (2.135, s * .862, .925), (.10, .012, .05), "orange", .005, (0, 0, -s * .42))

def phares_t2(X):
    for s, c in ((1, "G"), (-1, "D")):   # phares carrés
        y = s * .665; xp = X + .012
        prisme(f"Phare_{c}", rect(y, .925, .25, .205, .045, 6), "x", 2.15, xp + .010, "noir", .004)
        P = rect(y, .925, .222, .178, .04, 6)
        o = rainure(P, .016, "x", xp + .004, xp + .018, "feu_blanc"); o.name = f"Feu_de_jour_{c}"
        for dz in (.040, -.040):
            for dy in (-.048, .048):
                yy, zz = y + dy, .925 + dz
                tour(f"Optique_{c}", [(0.0001, .012), (.016, .011), (.026, .006), (.030, 0), (.030, -.02), (.0001, -.02)], (xp + .012, yy, zz), "optique", "x", 24, 50, False)
                tour(f"Optique_cercle_{c}", [(.031, -.01), (.031, .012), (.036, .012), (.036, -.01)], (xp + .010, yy, zz), "chrome", "x", 24)
        boite(f"Clignotant_{c}", (2.135, s * .862, .925), (.10, .012, .05), "orange", .005, (0, 0, -s * .42))

def bouclier(X):
    # pare-chocs : bouclier noir, prise d'air, sabot alu
    o = loft("Pare_chocs_av", [plan(xf, 1.885, hw, z, .22, .02, .03) for z, xf, hw in [(.385, 2.16, .90), (.41, 2.215, .94), (.50, 2.262, .965), (.64, 2.272, .968), (.725, 2.262, .96), (.745, 2.235, .945)]], "plastique", 40)
    couper(o, [prisme("p", rect(0, .60, 1.02, .15, .03), "x", 2.21, 2.6, "noir"), *[prisme("p", rect(s * .70, .605, .24, .13, .03), "x", 2.13, 2.6, "noir") for s in (1, -1)]], 40)
    for i in range(3): boite(f"Prise_air_lame{i}", (2.255, 0, .56 + i * .04), (.03, 1.02, .012), "laque", .003)
    for s, c in ((1, "G"), (-1, "D")):
        boite(f"Antibrouillard_{c}", (2.165, s * .70, .605), (.05, .17, .05), "optique", .01); boite(f"Antibrouillard_led_{c}", (2.195, s * .70, .605), (.008, .13, .014), "feu_blanc", .002)
        # crochets de remorquage
        P = [(2.24, s * .40 - .035, .455), (2.285, s * .40 - .035, .455), (2.305, s * .40 - .012, .455), (2.305, s * .40 + .012, .455), (2.285, s * .40 + .035, .455), (2.24, s * .40 + .035, .455)]
        barre(f"Crochet_{c}", P, .012, "etrier")
    prisme("Sabot_av", [(2.10, .30), (2.13, .295), (2.285, .43), (2.295, .515), (2.27, .52), (2.24, .44)], "y", -.33, .33, "alu", .008)
    for y in (-.2, 0, .2): boite("Sabot_nervure", (2.222, y, .367), (.17, .025, .012), "plastique", .004, (0, -radians(41), 0))
    boite("Plaque_av", (2.312, 0, .655), (.012, .50, .105), "plaque", .004); texte("Plaque_av_texte", PLAQUE, .075, (2.319, 0, .655), FACE_AV, "noir", .001, .82)

# ---------------------------------------------------------------- arrière
def arriere():
    for s, c in (((1, "G"), (-1, "D")) if T1 else ()):   # T1 : feux à quatre points, en écho aux phares
        prisme(f"Feu_ar_{c}", rect(s * .80, .985, .20, .20, .045, 5), "x", -2.15, -2.288, "laque", .006)
        for k, (dy, dz) in enumerate(((-.045, -.045), (.045, -.045), (.045, .045), (-.045, .045))):
            o = rainure(rect(s * .80 + dy, .985 + dz, .070, .070, .024, 5), .014, "x", -2.27, -2.296, "feu_rouge"); o.name = f"Feu_ar_led_{c}{k}"
    for s, c in (() if T1 else ((1, "G"), (-1, "D"))):
        prisme(f"Feu_ar_{c}", rect(s * .838, .985, .125, .36, .03, 5), "x", -2.15, -2.290, "laque", .006)
        o = rainure(rect(s * .838, .985, .082, .31, .02, 5), .020, "x", -2.27, -2.300, "feu_rouge"); o.name = f"Feu_ar_led_{c}"
        for i in range(4): boite(f"Feu_ar_bloc_{c}{i}", (-2.291, s * .838, .885 + i * .066), (.012, .046, .046), "rouge" if i else "optique", .004)
    o = loft("Pare_chocs_ar", [plan(-1.885, xr, hw, z, .02, .12) for z, xr, hw in [(.385, -2.24, .90), (.41, -2.29, .94), (.50, -2.335, .965), (.62, -2.342, .968), (.665, -2.33, .955), (.68, -2.30, .94)]], "plastique", 40)
    prisme("Sabot_ar", [(-2.12, .31), (-2.15, .305), (-2.345, .42), (-2.355, .49), (-2.32, .49), (-2.28, .42)], "y", -.36, .36, "alu", .008)
    for s, c in ((1, "G"), (-1, "D")):
        boite(f"Reflecteur_{c}", (-2.343, s * .66, .575), (.010, .16, .035), "rouge", .004)
        o = tour(f"Echappement_{c}", [(.034, -.06), (.034, .07), (.028, .07), (.028, -.06)], (-2.30, s * .52, .385), "chrome", "x", 28)
    boite("Plaque_ar", (-2.346, 0, .575), (.012, .50, .105), "plaque", .004); texte("Plaque_ar_texte", PLAQUE, .075, (-2.353, 0, .575), FACE_AR, "noir", .001, .82)
    boite("Poignee_hayon", (-2.285, -.55, 1.03) if not T1 else (-2.283, 0, .80), (.03, .06, .20) if not T1 else (.02, .30, .03), "laque", .01)
    texte("Badge", "T1" if T1 else "T2", .075, (-2.281, .56, .74), FACE_AR, "chrome", .003, 1.3, .001)
    barre("Essuie_glace_ar", [(-2.262, .0, 1.225), (-2.262, .18, 1.25), (-2.258, .38, 1.28)], .008, "noir", 6)
    if T1:   # pas de roue de secours extérieure : bandeau noir et lettrage
        prisme("Bandeau_hayon", rect(0, .985, 1.36, .16, .03, 5), "x", -2.15, -2.286, "laque", .005)
        texte("Bandeau_JETOUR", "JETOUR", .10, (-2.288, 0, .985), FACE_AR, "alu", .004, 1.7, .001)
        for o in COL.objects:
            if o.name.startswith(("Pare_chocs", "Sabot", "Reflecteur", "Echappement", "Plaque")): o.data.transform(Matrix.Translation((-.030, 0, 0)))
        return
    # roue de secours sous housse rigide
    c = (-2.335, 0, 1.03); r = .372
    tour("Secours_pneu", [(.20, .08), (r - .03, .085), (r, .05), (r, -.05), (r - .03, -.085), (.20, -.08)], c, "pneu", "x", 72)
    tour("Secours_housse", [(.0001, -.128), (.27, -.128), (.296, -.120), (.31, -.10), (.31, .0), (.0001, .0)], c, "peinture", "x", 72, 30, False)
    tour("Secours_cercle", [(.306, -.02), (.306, -.108), (.325, -.112), (r - .012, -.098), (r + .008, -.06), (r + .008, .0), (r - .02, .0)], c, "plastique", "x", 72, 30)
    texte("Secours_JETOUR", "JETOUR", .085, (-2.465, 0, 1.03), FACE_AR, "laque", .003, 1.5, .001)
    boite("Secours_support", (-2.29, 0, 1.03), (.06, .30, .30), "plastique", .02)

# ---------------------------------------------------------------- flancs
def flancs():
    for s, c in ((1, "G"), (-1, "D")):
        for x, n in ((-.05, "av"), (-.99, "ar")):   # poignées
            boite(f"Poignee_fond_{n}_{c}", (x, s * (HW - .012), 1.0), (.19, .012, .055), "noir", .004)
            boite(f"Poignee_{n}_{c}", (x, s * (HW + .014), 1.008), (.215, .022, .034), "laque", .009)
        # rétroviseurs
        boite(f"Retro_pied_{c}", (.70, s * .965, 1.185), (.10, .13, .035), "laque", .012)
        o = loft(f"Retro_{c}", [[(x, s * y, z) for y, z in arrondi([(.985 + d, 1.165 + d), (1.165 - d, 1.175 + d), (1.165 - d, 1.335 - d), (.985 + d, 1.345 - d)], .04, 5)] for x, d in [(.625, .0), (.66, -.004), (.72, .006), (.755, .03), (.768, .055)]], "toit", 40)
        prisme(f"Retro_glace_{c}", [(s * y, z) for y, z in rect(1.075, 1.253, .15, .14, .03)], "x", .628, .620, "chrome")
        boite(f"Retro_clignotant_{c}", (.752, s * 1.10, 1.225), (.012, .09, .010), "orange", .003)
        # sortie d'air d'aile et monogramme
        prisme(f"Ouie_{c}", arrondi([(.865, .93), (1.005, .93), (.985, 1.045), (.865, 1.045)], .012, 3), "y", s * .90, s * (HW + .010), "laque", .004)
        for i in range(3): boite(f"Ouie_lame_{c}{i}", (.928, s * (HW + .011), .957 + i * .031), (.10, .008, .009), "alu", .002)
        texte(f"Monogramme_{c}", "T1" if T1 else "T2", .07, (.70, s * (HW + .002), .93), FACE_G if s > 0 else FACE_D, "chrome", .003, 1.3, .001)
    # charnières de capot apparentes
    for s in (1, -1): boite("Attache_capot", (2.03, s * .70, 1.118), (.085, .035, .016), "plastique", .005)

# ---------------------------------------------------------------- roues
def roue_modele():
    """une roue centrée à l'origine, face extérieure vers +Y ; toutes les pièces sont réunies en un seul objet"""
    avant_ = set(COL.objects); L, r = .1275, .395   # cotes de référence, mises à l'échelle à la fin
    tc = JANTE["toutchemin"]
    p = [(.262, -L + .012), (.30, -L), (.345, -L - .003), (.375, -L + .012), (r - .006, -L + .035)]
    for a, b in ((-.092, -.050), (-.036, -.006), (.006, .036), (.050, .092)): p += [(r - .012, a - .003), (r - .001, a), (r - .001, b), (r - .012, b + .003)]
    p += [(r - .006, L - .035), (.375, L - .012), (.345, L + .003), (.30, L), (.262, L - .012), (.255, 0)]
    tour("Pneu", p, (0, 0, 0), "pneu", seg=96, lisse=30)
    for i in range(44 if tc else 0):                                   # crampons d'épaule
        a = 2 * pi * i / 44
        for s in (1, -1):
            R = Matrix.Rotation(a + (0 if s > 0 else pi / 44), 4, "Y"); o = boite("cr", (0, s * .104, r - .019), (.034, .040, .026), "pneu", .003, (-s * .42, 0, 0), 1); o.data.transform(R)
    for i in range(60 if tc else 0):                                   # pavés du centre
        for y in (-.071, -.021, .021, .071):
            o = boite("pv", (0, y, r - .005), (.026, .034, .010), "pneu", 0, (0, 0, .35)); o.data.transform(Matrix.Rotation(2 * pi * (i + (.5 if y > 0 else 0)) / 60, 4, "Y"))
    # jante : fût, rebord, moyeu
    tour("Fut", [(.262, -.11), (.262, .112), (.250, .118), (.243, .108), (.232, .06), (.228, -.10)], (0, 0, 0), "jante", seg=72)
    tour("Rebord", [(.262, .100), (.264, .120), (.254, .124), (.247, .114)], (0, 0, 0), "jante_usinee", seg=72)
    tour("Moyeu", [(.0001, .088), (.034, .088), (.040, .082), (.075, .078), (.082, .066), (.082, .0), (.0001, .0)], (0, 0, 0), "jante", seg=48, lisse=30, ferme=False)
    tour("Cache_moyeu", [(.0001, .094), (.026, .094), (.031, .088), (.031, .07), (.0001, .07)], (0, 0, 0), "laque", seg=32, ferme=False)
    for i in range(JANTE["n"]):                           # branches simples ou doubles
        R = Matrix.Rotation(2 * pi * i / JANTE["n"], 4, "Y"); T = JANTE["tordu"]; K = JANTE["larg"]
        for s in ((1, -1) if JANTE["double"] else (0,)):
            A = []
            for q, y1, l, e in ((.055, .078, .021, .035), (.12, .082, .018, .034), (.19, .092, .016, .034), (.248, .108, .020, .040)):
                x = s * (.014 + q * .20) + T * (q - .055); l *= K; A.append([(x - l, y1 - e, q), (x + l, y1 - e, q), (x + l, y1 - .006, q), (x + l - .006, y1, q), (x - l + .006, y1, q), (x - l, y1 - .006, q)])
            o = loft("Branche", A, "jante", 30); o.data.transform(R)
            A = [[(s * (.014 + q * .20) + T * (q - .055) + d * .008 * K, y1 + h, q) for d, h in ((-1, -.002), (1, -.002), (1, .0015), (-1, .0015))] for q, y1 in ((.10, .0806), (.19, .092), (.242, .1068))]
            o = loft("Filet", A, "jante_usinee", 30); o.data.transform(R)
    for i in range(5 if not tc else 6):
        o = tour("Ecrou", [(.0001, .088), (.007, .088), (.009, .084), (.009, .07), (.0001, .07)], (0, 0, .056), "chrome", seg=6, lisse=0, ferme=False); o.data.transform(Matrix.Rotation(2 * pi * (i + .5) / (6 if tc else 5), 4, "Y"))
    tour("Disque", [(.07, .012), (.175, .012), (.175, -.012), (.07, -.012)], (0, 0, 0), "alu", seg=64)
    o = joindre([o for o in COL.objects if o not in avant_], "Roue"); k = RP / .395
    o.data.transform(Matrix.Diagonal((k, LP / .255, k, 1))); return o

def joindre(objs, nom):
    import bmesh
    b = bmesh.new(); noms = []; me = bpy.data.meshes.new(nom)
    for o in objs:
        dec = []
        for m in o.data.materials:
            if m.name not in noms: noms.append(m.name); me.materials.append(m)
            dec.append(noms.index(m.name))
        n0 = len(b.faces); o.data.transform(o.matrix_world); b.from_mesh(o.data); b.faces.ensure_lookup_table()
        for f in b.faces[n0:]: f.material_index = dec[min(f.material_index, len(dec) - 1)]
    b.to_mesh(me); b.free()
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    r = bpy.data.objects.new(nom, me); COL.objects.link(r); return r

def roues():
    base = roue_modele()
    for cx, a in ((XAV, "AV"), (XAR, "AR")):
        for s, c in ((1, "G"), (-1, "D")):
            o = base if (a, c) == ("AV", "G") else bpy.data.objects.new("Roue", base.data)   # maillage partagé
            if o is not base: COL.objects.link(o)
            o.name = f"Roue_{a}_{c}"; o.location = (cx, s * YR, RP); o.rotation_euler = (0, 0, 0 if s > 0 else pi)
            P = arrondi([(cx - .19, RP - .02), (cx - .115, RP - .06), (cx - .115, RP + .08), (cx - .19, RP + .10)], .02, 3)
            prisme(f"Etrier_{a}_{c}", P, "y", s * (YR - .03), s * (YR + .035), "etrier", .006)
    if not V: boite("Soubassement", (0, 0, .40), (4.1, 1.36, .22), "noir", .03)
    for cx in (XAV, XAR): barre("Essieu", [(cx, -.80, RP), (cx, .80, RP)], .035, "noir")

# ============================================================================
# CROSSOVERS ET PICK-UP : une même méthode, des cotes et un dessin différents pour chacun
# corps() et cabine() donnent la peau du véhicule ; peau() y découpe les pièces, qui épousent donc les formes.
# ============================================================================
def mel(a, b, k): return a + (b - a) * k
def rond(t, p=.965): return 1 - math.sqrt(max(0, 1 - min(1, max(0, t)) ** 2 * p))

def ceinture(x): return mel(V["zc"], V["zc"] + V["monte"], min(1, max(0, (V["xb"] - x) / (V["xb"] - V["XQ"]))))
def dessus(x):
    if x <= V["xb"]: return ceinture(x)
    k = (x - V["xb"]) / (V["XN"] - V["xb"]); return mel(V["zc"], V["znez"], k ** 1.7)

def corps(d=0., nom="Caisse", materiau="peinture"):
    XN, XQ, hw0 = V["XN"], V["XQ"], V["hw"]; bouts = [0, .006, .02, .045, .08, .13, .19, .26, .34, .42]
    xs = [XQ + b for b in bouts] + [XQ + .42 + (XN - XQ - .84) * i / 16 for i in range(1, 16)] + [XN - b for b in bouts[::-1]]
    A = []; xm = (XN + XQ) / 2
    for x in xs:
        a, q = x - (XN - .42), (XQ + .32) - x
        hw = hw0 - V["coin"] * rond(a / .42) - V["coin_ar"] * rond(q / .32) - .012 * ((x - xm) / 2.3) ** 2 + d
        zt = dessus(x) - V["chute"] * rond((x - (XN - .24)) / .24) - .09 * rond((XQ + .12 - x) / .12) + d
        zb = V["zb"] + .11 * rond((x - (XN - .30)) / .30) + .10 * rond((XQ + .34 - x) / .34) - d
        zs = min(dessus(x), ceinture(x)) - .15 - .04 * rond(a / .42)
        zs = min(zs, zt - .06); capot = min(1, max(0, (x - V["xb"]) / .25)) * (1 - rond(a / .42) * .9); c = .012 + .030 * capot; n = V["nervure"] * capot
        P = [(hw - .07, zb), (hw - .012, zb + .10), (hw - V["creux"], mel(zb + .1, zs, .55)), (hw, zs), (hw - .035, zt - .018), (hw - .11, zt + c * .35), (hw * .56, zt + c * .75 + n), (hw * .50, zt + c * .8), (0, zt + c)]
        R = [.05, .08, .35, V["arete"], .05, .10, .02, .05, .5]
        P = [(-y, z) for y, z in P[:-1]][::-1][::-1] + P[::-1][:0] if False else [(-y, z) for y, z in P[:-1]] + [P[-1]] + P[:-1][::-1]
        R = R[:-1] + [R[-1]] + R[:-1][::-1]
        A.append([(x + d * (x - xm) / 2.3, y, z) for y, z in arrondi(P[::-1], R[::-1], 5)])
    def fond(a):   # les bouts sont fermés par des anneaux de plus en plus petits, pour pouvoir les galber
        cy, cz = 0, (max(p[2] for p in a) + min(p[2] for p in a)) / 2
        return [[(p[0], p[1] * k, cz + (p[2] - cz) * k) for p in a] for k in (.94, .8, .6, .4, .2, .04)]
    A = fond(A[0])[::-1] + A + fond(A[-1])
    def galbe(p):
        x, y, z = p; t = abs(y) / hw0
        w = min(1, max(0, (x - (XN - .8)) / .8)); v = min(1, max(0, (XQ + .5 - x) / .5))
        x -= w * (V["bombe"] * t * t + V["recul"] * max(0, (z - V["zmax"]) / .35) ** 2 + .10 * max(0, (V["zmax"] - .16 - z) / .35) ** 2)
        x += v * (.055 * t * t + .16 * max(0, (z - .72) / .4) ** 1.5 * V["hayon"] + .10 * max(0, (.50 - z) / .3) ** 2)
        return (x, y, z)
    return loft(nom, [[galbe(p) for p in a] for a in A], materiau, 38)

# ---- habitacle : anneaux qui montent de la ceinture au toit
def pavillon(x):
    m = V["xh"]; return V["zt"] - (V["dav"] * max(0, (x - m) / (V["xtf"] - m)) ** 2 if x > m else V["dar"] * max(0, (m - x) / (m - V["xtr"])) ** 2)
def cabx(k): return mel(V["xb"], V["xtf"], k ** 1.06), mel(V["xq"], V["xtr"], k ** 1.25)
def cabz(x, k): return V["z0"] + k * (pavillon(x) - V["z0"])
def cabhw(k): return mel(V["hwb"], V["hwt"], k ** 1.15)
def cabine(d=0., nom="Habitacle", materiau="peinture", toit=True):
    N = 96; A = []
    def anneau(k, ins=0., h=0.):
        xf, xr = cabx(k); hw = cabhw(k) + d - ins; xf += d * 1.4 - ins * 1.3; xr -= d + 0 - ins * 1.2; a, xc = (xf - xr) / 2, (xf + xr) / 2; P = []
        for i in range(N):
            t = 2 * pi * (i + .5) / N; c, s = cos(t), sin(t); p = 6.5; r = (abs(c) ** p + abs(s) ** p) ** (-1 / p); u, v = r * c, r * s
            x = xc + a * u - (.13 * v * v * max(0, u) ** 2 if u > 0 else -.05 * v * v * u * u)
            y = hw * v * (1 - .035 * max(0, -u) ** 2 - .03 * max(0, u) ** 2)
            P.append((x, y, cabz(x, k) + h + (d if k >= 1 else 0)))
        return P
    ks = [0, .15, .3, .45, .6, .75, .87, .95, 1]
    for k in ks: A.append(anneau(k, .012 * max(0, (k - .87) / .13) ** 2))
    nb = len(A)
    for ins, h in ((.045, .010), (.11, .019), (.22, .028), (.40, .036), (.62, .041), (.85, .043), (.97, .044)): A.append(anneau(1, ins * V["hwt"], h))
    o = loft(nom, A, materiau, 38)
    if toit and V["toit_noir"]:
        o.data.materials.append(MATS["toit"])
        for i, p in enumerate(o.data.polygons): p.material_index = 1 if (i >= (nb - 1) * N and i != len(o.data.polygons) - 2) else 0
    return o

def colorer(o, m):
    o.data.materials.clear(); o.data.materials.append(MATS[m]); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons)); return o
def outil(polys, cote, prof=.34):
    x = {"av": ("x", V["XN"] - prof, V["XN"] + .3), "ar": ("x", V["XQ"] + prof, V["XQ"] - .3), "g": ("y", .45, 1.4), "d": ("y", -.45, -1.4)}[cote]
    L = [prisme("outil", P, *x, "noir") for P in polys]; return L[0] if len(L) == 1 else joindre(L, "outil")
def peau(nom, polys, d, materiau, cote, prof=.34, source=None, dans=None):
    """pièce qui épouse la carrosserie : la peau décalée de d, limitée au contour donné"""
    if dans: polys = [q for q in (rogner(dans, P) for P in polys) if q]
    for essai in range(5):   # le calcul exact échoue parfois sur des arêtes confondues : on décale alors d'un dixième de millimètre
        o = (source or corps)(d + essai * .0001); couper(o, [outil(polys, cote, prof + essai * .0013)], 38, "INTERSECT")
        if len(o.data.polygons) > 4: break
        bpy.data.objects.remove(o, do_unlink=True); o = None
    if o is None: raise RuntimeError("pièce vide : " + nom)
    colorer(o, materiau); o.name = nom; return o
def rogner(P, C):
    """partie du contour P située dans le polygone convexe C"""
    n = len(C); sens = 1 if sum(C[i - 1][0] * C[i][1] - C[i][0] * C[i - 1][1] for i in range(n)) > 0 else -1; Q = [Vector(p) for p in P]
    for i in range(n):
        a, b = Vector(C[i - 1]), Vector(C[i]); e = b - a; f = lambda p: sens * (e.x * (p.y - a.y) - e.y * (p.x - a.x)); R = []
        for j in range(len(Q)):
            p, q = Q[j - 1], Q[j]; u, v = f(p), f(q)
            if (u >= 0) != (v >= 0): R.append(p + (q - p) * (u / (u - v)))
            if v >= 0: R.append(q)
        Q = R
        if len(Q) < 3: return None
    S = [q for k, q in enumerate(Q) if (q - Q[k - 1]).length > 2e-4]
    if len(S) < 3 or abs(sum(S[k - 1].x * S[k].y - S[k].x * S[k - 1].y for k in range(len(S)))) < 4e-5: return None
    return [tuple(q) for q in S]
def miroir(P): return [(-y, z) for y, z in P][::-1]
def sym(P):
    """contour complet à partir de sa moitié gauche, sans point en double"""
    Q = []
    for p in list(P) + miroir(P):
        if not Q or (Vector(p) - Vector(Q[-1])).length > 1e-5: Q.append(tuple(p))
    return Q[:-1] if (Vector(Q[0]) - Vector(Q[-1])).length < 1e-5 else Q
def coller(t, objs, sens, h=0.):
    """plaque un texte à plat sur une surface galbée"""
    x0 = min(v.co.x * sens for v in t.data.vertices)
    for v in t.data.vertices:
        h1 = [q.ray_cast(Vector((sens * 5, v.co.y, v.co.z)), Vector((-sens, 0, 0))) for q in objs]; X = [r[1].x * sens for r in h1 if r[0]]
        if X: v.co.x = sens * (max(X) + h + v.co.x * sens - x0 - .002)
    t.data.update(); return t
def deux(P): return [P, miroir(P)]
def devant(o, y, z, sens=1):
    ok, p, n, i = o.ray_cast(Vector((sens * 5, y, z)), Vector((-sens, 0, 0))); return p.x if ok else sens * 2
def cote(o, x, z, s=1):
    ok, p, n, i = o.ray_cast(Vector((x, s * 3, z)), Vector((0, -s, 0))); return p.y if ok else s * V["hw"]
def cadre(P, l):
    """bande fermée de largeur l à l'intérieur du contour P, coupée en deux moitiés"""
    N = len(P); inn = []
    for i in range(N):
        a, p, b = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % N]); t = ((p - a).normalized() + (b - p).normalized()).normalized(); inn.append(tuple(p + Vector((-t.y, t.x)) * l))
    h = N // 2; return [P[:h + 1] + inn[:h + 1][::-1], P[h:] + [P[0]] + [inn[0]] + inn[h:][::-1]]

def arc(cx, r, bas=-.6, n=30):
    return [(cx + r, RP + bas)] + [(cx + r * cos(pi * i / n), RP + r * sin(pi * i / n)) for i in range(n + 1)] + [(cx - r, RP + bas)]

# ---------------------------------------------------------------- construction
def cv_caisse():
    o = corps(); hw = V["hw"]; T = []; ra = RP + .052; XQ, XN = V["XQ"], V["XN"]; zb = V["zb"]
    for s in (1, -1):
        for cx in (XAV, XAR): T.append(prisme("arche", arc(cx, ra), "y", s * .50, s * 1.3, "noir"))
        h0, h1 = s * (hw - .13), s * 1.2; b, x1, x2, x3 = zb + .19, XAV - ra - .10, V["xbp"], V["xcp"]; hz = 1.5
        T.append(rainure(arrondi([(x1, b), (x1, hz), (x2 + .006, hz), (x2 + .006, b)], .03, 3), .007, "y", h0, h1))
        bas = XAR + ra + .07 if not V.get("benne") else x3 + .02
        T.append(rainure(arrondi([(x2 - .006, b), (x2 - .006, hz), (x3, hz), (x3, .95), (bas - .06 if not V.get("benne") else x3 + .01, .80), (bas, b)], [.03, .03, .03, .06, .12, .03], 3), .007, "y", h0, h1))
    xc = (V["xb"] + XN) / 2
    T.append(rainure(rect(xc - .04, 0, XN - V["xb"] - .10, 2 * hw - .30, .12, 6), .007, "z", V["znez"] - .06, 1.5))
    T.append(rainure(rect(XAR - .02, ceinture(XAR) - .12, .16, .16, .03), .005, "y", -(hw - .12), -1.2))
    if V.get("benne"):
        a, b = V["benne"]; T.append(boite("benne", ((a + b) / 2, 0, 1.5), (b - a, 1.595, 2 * (1.5 - (ceinture(b) - .50))), "plastique", .03))
        T.append(boite("jeu", (b + .055, 0, 1.0), (.018, 2.4, 1.24), "noir", 0))
        T.append(rainure(rect(0, .93, 1.50, .50, .03), .008, "x", XQ + .08, XQ - .3))
    else: T.append(rainure(rect(0, 1.02, 1.30, .76, .10, 6), .007, "x", XQ + .22, XQ - .3))
    couper(o, T, 38); V["o"] = o
    # élargisseurs et bas de caisse noirs, qui épousent les flancs
    if V.get("benne"):   # passages de roue visibles dans la benne
        for s in (1, -1):
            e, i = arc(XAR, ra + .02, -.05), arc(XAR, ra, -.05); prisme("Passage_roue", e + i[::-1], "y", s * .63, s * .82, "plastique"); prisme("Passage_joue", e, "y", s * .62, s * .635, "plastique")
    for s, c in ((1, "G"), (-1, "D")):
        k = c.lower()
        for cx, n in ((XAV, "av"), (XAR, "ar")):
            e, i = arc(cx, ra + V["elarg"], -.09), arc(cx, ra - .003, -.09)
            peau(f"Elargisseur_{n}_{c}", [e + i[::-1]], .012, V["protec"], k)
        P = [(XAV - ra - .02, 0), (XAV - ra - .02, zb + .16), (XAR + ra + .02, zb + .16), (XAR + ra + .02, 0)]
        peau(f"Bas_de_caisse_{c}", [P], .010, V["protec"], k)
        peau(f"Filet_bas_{c}", [[(XAV - ra - .12, zb + .075), (XAV - ra - .12, zb + .09), (XAR + ra + .12, zb + .09), (XAR + ra + .12, zb + .075)]], .014, "alu", k)
    boite("Soubassement", ((XN + XQ) / 2, 0, zb + .10), (XN - XQ - .7, 1.0, .18), "noir", .03)
    boite("Soubassement_centre", (0, 0, zb + .09), (EMP - 2 * ra - .1, 1.6, .16), "noir", .03)

def cv_habitacle():
    o = cabine(); cabine(-.014, "Vitrage", "vitre", False); T = []; z0, zt = V["z0"], V["zt"]
    kz = lambda z: min(1, max(0, (z - z0) / (zt - z0)))
    def vitres(e=0., fin=None):   # contour des vitres latérales ; e : marge
        zb = lambda x: ceinture(x) + .035 - e; F = []
        av0 = cabx(kz(zb(V["xb"])))[0] - .30; top = lambda x: pavillon(x) - .085 + e; xh = V["xtf"] - .10
        ar = V["xvit"] if fin is None else fin; n = 9
        haut = [(mel(xh, ar + V["fuite"], i / n), top(mel(xh, ar + V["fuite"], i / n))) for i in range(n + 1)]
        bas = [(mel(ar, av0, i / n), zb(mel(ar, av0, i / n))) for i in range(n + 1)]
        return arrondi(bas + haut, [.03] + [.0] * (n - 1) + [.02, .05] + [0.] * (n - 1) + [.05], 3)
    P = vitres()
    for s in (1, -1): T.append(prisme("f", P, "y", s * .40, s * 1.3, "noir"))
    xt, zz = V["xtf"], pavillon(V["xtf"]); b, h = V["hwb"] - .085, V["hwt"] - .075
    T.append(prisme("pb", arrondi([(-b, V["zc"] + .02), (0, V["zc"] + .02), (b, V["zc"] + .02), (h, zz - .035), (0, zz - .030), (-h, zz - .035)], [.05, .3, .05, .06, .3, .06], 5), "x", xt - .16, 2.6, "noir"))
    xr, zr = V["xtr"], pavillon(V["xtr"]); zl = ceinture(V["XQ"]) + V["lun"]
    T.append(prisme("lun", arrondi([(-V["hwb"] + .15, zl), (V["hwb"] - .15, zl), (V["hwt"] - .11, zr - .06), (-V["hwt"] + .11, zr - .06)], .06, 5), "x", xr + .22, V["XQ"] - .5, "noir"))
    couper(o, T, 38); V["cab"] = o
    for s, c in ((1, "G"), (-1, "D")):
        k = c.lower(); xs = [V["xbp"]] + ([V["xcp"] + .02] if not V.get("benne") else [])
        for i, x in enumerate(xs):   # montants noirs laqués
            z1, z2 = ceinture(x) + .02, pavillon(x) - .07; l = .045 if i == 0 else .03
            peau(f"Montant_{i}_{c}", [[(x - l, z1), (x + l, z1), (x + l - .015, z2), (x - l - .015, z2)]], -.004, "laque", k, source=cabine)
        # jonc de vitres
        n = 14; a, b = V["xvit"] - .02, cabx(.05)[0] - .28; J = [(mel(a, b, i / n), ceinture(mel(a, b, i / n)) + .022) for i in range(n + 1)]
        peau(f"Jonc_bas_{c}", [J + [(x, z + .016) for x, z in J[::-1]]], .005, V["jonc"], k, source=cabine)
        if V["flottant"]:   # montant arrière noir : toit « flottant »
            x0 = V["xvit"] + V["fuite"]; peau(f"Montant_flottant_{c}", [[(V["xvit"] - .01, ceinture(V["xvit"]) + .10), (x0 - .015, pavillon(x0) - .085), (V["xtr"] - .4, pavillon(x0) - .085), (V["xq"] - .4, ceinture(V["xvit"]) + .10)]], .004, "laque", k, source=cabine)
        # rétroviseur
        x = cabx(.1)[0] - .42; z = ceinture(x) + .10; y0 = cabhw(.1)
        boite(f"Retro_pied_{c}", (x + .03, s * (y0 + .045), z - .055), (.09, .15, .03), "laque", .010)
        o2 = loft(f"Retro_{c}", [[(x + dx, s * (y0 + y), z + zz) for y, zz in arrondi([(.09 + d, -.055 + d), (.265 - d * 1.5, -.045 + d), (.255 - d * 1.5, .075 - d), (.10 + d, .085 - d)], .035, 5)] for dx, d in [(-.045, .0), (0, -.004), (.05, .006), (.085, .025), (.10, .045)]], "toit" if V["toit_noir"] else "peinture", 40)
        prisme(f"Retro_glace_{c}", [(s * (y0 + y), z + zz) for y, zz in rect(.178, .015, .145, .105, .03)], "x", x - .042, x - .049, "chrome")
        boite(f"Retro_clignotant_{c}", (x + .088, s * (y0 + .20), z - .012), (.02, .08, .010), "orange", .003)
        # poignées
        for px, n in ((V["xbp"] + .15, "av"), (V["xcp"] + .17, "ar")):
            zp = ceinture(px) - .095; yp = cote(V["o"], px, zp, s)
            if V["affleurant"]: boite(f"Poignee_{n}_{c}", (px, yp, zp), (.20, .006, .034), "laque", .002)
            else:
                boite(f"Poignee_fond_{n}_{c}", (px, yp - s * .002, zp - .004), (.17, .008, .05), "noir", .003); boite(f"Poignee_{n}_{c}", (px, yp + s * .022, zp), (.20, .018, .026), V["poignee"], .008)
        if V["barres"]:
            y = V["hwt"] - .115; e = .034; X = [mel(V["xtf"] - .28, V["xtr"] + .22, i / 10) for i in range(11)]; hh = V["H"] - .013
            barre(f"Barre_toit_{c}", [(X[0] + .05, s * y, pavillon(X[0]) + .015)] + [(x, s * y, min(hh, pavillon(x) + .028 + e)) for x in X] + [(X[-1] - .05, s * y, pavillon(X[-1]) + .015)], .013, V["barres"])
    # aileron, antenne, essuie-glaces
    if not V.get("benne"):
        z = pavillon(xr); l = V["hwt"] - .13
        A = [[(xr + .10 + r * .02, y, z - .022 + .018 * (1 - (y / l) ** 2) + dz) for dz in (.0, .025)] for y in (0,) for r in (0,)]
        S = []
        for i in range(13):
            y = l * (i / 6 - 1); q = (y / l) ** 2; S.append([(xr + .16, y, z - .03), (xr + .16, y, z + .030 - .022 * q), (xr - .05 + .03 * q, y, z + .020 - .024 * q), (xr - V["aileron"] + .05 * q, y, z + .004 - .022 * q), (xr - V["aileron"] + .012 + .05 * q, y, z - .016 - .02 * q), (xr + .02, y, z - .045)])
        loft("Aileron", S, "toit" if V["toit_noir"] else "peinture", 40)
        boite("Troisieme_feu", (xr - V["aileron"] + .02, 0, z - .017), (.03, .26, .012), "feu_rouge", .003)
        x = xr + .30; z = pavillon(x) + .034
        loft("Antenne", [[(x - a, -w, z + h), (x - a + g, -w * .4, z + h), (x - a + g, w * .4, z + h), (x - a, w, z + h)] for g, w, h, a in ((.15, .028, 0, 0), (.10, .018, .025, .006), (.04, .006, .042, .01))], "toit" if V["toit_noir"] else "peinture", 40)
    vit = bpy.data.objects.get("Vitrage")
    for y in (-.46, .16):
        P = []
        for t in (0, .25, .5, .75, 1):
            yy = y + t * .55; zz = V["zc"] + .030 + t * .035; P.append((devant(vit, yy, zz) + .012, yy, zz))
        barre("Essuie_glace", P, .007, "noir", 6)

def motif(P, sorte, d, m):
    """remplissage de calandre : barres, lames, points"""
    y1 = max(y for y, z in P); z0, z1 = min(z for y, z in P), max(z for y, z in P); H = z1 - z0; Q = []
    if sorte[0] == "h":
        n = sorte[1]; Q = [[(-1, z), (1, z), (1, z + sorte[2]), (-1, z + sorte[2])] for z in (z0 + H * (i + 1) / (n + 1) - sorte[2] / 2 for i in range(n))]
    if sorte[0] == "v":
        n = sorte[1]; l = sorte[2]; Q = [[(y - l / 2, z0 - .05), (y + l / 2, z0 - .05), (y + l / 2, z1 + .05), (y - l / 2, z1 + .05)] for y in (-y1 + 2 * y1 * (i + .5) / n for i in range(n))]
    if sorte[0] in ("points", "traits"):
        nz, pas, t = sorte[1], sorte[2], sorte[3]
        for i in range(nz):
            z = z0 + H * (i + .5) / nz; k = int(y1 / pas) + 1
            for j in range(-k, k + 1):
                y = (j + (.5 if i % 2 else 0)) * pas; e = t * (1 - .55 * abs(y) / y1)
                Q.append([(y - e, z), (y, z - e), (y + e, z), (y, z + e)] if sorte[0] == "points" else [(y - pas * .36, z - t * .3), (y + pas * .30, z - t * .3), (y + pas * .36, z + t * .3), (y - pas * .30, z + t * .3)])
    peau("Calandre_motif", Q, d, m, "av", dans=P)

def cv_avant():
    f = V["face"]; XN = V["XN"]; o = V["o"]
    G = arrondi(sym(f["calandre"]), f.get("rayon", .03), 4)
    if f.get("cadre"): peau("Calandre_cadre", [G], .010, f["cadre"], "av")
    dedans = [tuple(p) for p in G]
    if f.get("cadre"):
        cy, cz = 0, (min(z for y, z in G) + max(z for y, z in G)) / 2; yy = max(y for y, z in G); hh = max(z for y, z in G) - cz
        dedans = [(y * (1 - .022 / yy), cz + (z - cz) * (1 - .022 / hh)) for y, z in G]
    peau("Calandre", [dedans], .0125 if f.get("cadre") else .004, "noir" if f.get("cadre") else "laque", "av")
    motif(dedans, f["motif"], .018 if f.get("cadre") else .010, f.get("motif_mat", "chrome"))
    for i, (nom, P, d, m, r) in enumerate(f["pieces"]):   # pièces symétriques : phares, feux de jour, prises d'air
        for Q, c in zip(deux(arrondi(P, r, 4)), "GD"): peau(f"{nom}_{c}", [Q], d, m, "av", f.get("prof", .34))
    for nom, P, d, m, r in f.get("centre", ()): peau(nom, [arrondi(sym(P), r, 4)], d, m, "av")
    t, taille, z, m, etire = f["lettres"]; dans = min(p[1] for p in G) < z < max(p[1] for p in G); cal = bpy.data.objects["Calandre"]
    coller(texte("Lettres_avant", t, taille, (3, 0, z), FACE_AV, m, .005, etire, .001), [cal] if dans else [o], 1, .010 if dans else 0)
    zp = f.get("plaque", .46); x = max(devant(o, y, zp + e) for y in (0, .24) for e in (-.05, .05))
    boite("Plaque_av", (x + .026, 0, zp), (.014, .50, .105), "plaque", .004); texte("Plaque_av_texte", PLAQUE, .075, (x + .0345, 0, zp), FACE_AV, "noir", .001, .82)

def cv_arriere():
    f = V["dos"]; XQ = V["XQ"]; o = V["o"]
    for nom, P, d, m, r in f["pieces"]:
        for Q, c in zip(deux(arrondi(P, r, 4)), "GD"): peau(f"{nom}_{c}", [Q], d, m, "ar", f.get("prof", .30))
    for nom, P, d, m, r in f["centre"]: peau(nom, [arrondi(sym(P), r, 4)], d, m, "ar", .4)
    for s in (1, -1):
        if f.get("echap", True): tour("Echappement", [(.038, -.05), (.038, .05), (.031, .05), (.031, -.05)], (XQ + .10, s * .56, V["zb"] + .075), "chrome", "x", 28)
    t, taille, z, m, etire = f["lettres"]; S = [o] + [b for b in COL.objects if b.name.startswith("Bandeau")]
    coller(texte("Lettres_arriere", t, taille, (-3, 0, z), FACE_AR, m, .004, etire, .001), S, -1)
    t, y, z = f["badge"]; coller(texte("Badge", t, .06, (-3, y, z), FACE_AR, "chrome", .003, 1.25, .001), [o], -1)
    zp = f.get("plaque", .50); x = min(devant(q, y, zp + e, -1) for y in (0, .24) for e in (-.05, .05) for q in list(COL.objects) + [o] if q.type == "MESH" and q.name.startswith(("Bouclier", "Caisse")))
    boite("Plaque_ar", (x - .008, 0, zp), (.014, .50, .105), "plaque", .004); texte("Plaque_ar_texte", PLAQUE, .075, (x - .0165, 0, zp), FACE_AR, "noir", .001, .82)
    if V.get("benne"):   # fond de benne nervuré, arceau
        a, b = V["benne"]; z = ceinture(b) - .50
        for i in range(9): boite("Fond_benne", ((a + b) / 2, -.6 + i * .15, z + .006), (b - a - .08, .05, .014), "plastique", .004)
        boite("Poignee_hayon", (devant(o, 0, 1.10, -1) - .004, 0, 1.10), (.02, .24, .05), "laque", .006)
        boite("Marchepied_ar", (XQ + .035, 0, .52), (.09, 1.0, .02), "alu", .005)

# ============================================================================
# LES VÉHICULES : cotes en mètres, dessin des faces avant et arrière
# Chaque contour est donné pour la moitié gauche (y, z) ; l'autre côté est son miroir.
# ============================================================================
BASE = dict(zc=1.06, monte=.07, znez=1.0, chute=.12, zb=.215, coin=.20, coin_ar=.13, creux=.022, arete=.03, nervure=.006, bombe=.10, recul=.07, zmax=.66, hayon=.55,
            fuite=.05, flottant=False, toit_noir=False, barres="alu", jonc="alu", poignee="peinture", affleurant=False, protec="plastique", elarg=.048, aileron=.12, dav=.05, dar=.07, lun=.10, xh=-.25)
def feuille(y0, z0, y1, z1): return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
R5 = dict(n=5, double=True, larg=1.1, tordu=0., toutchemin=False)
R10 = dict(n=10, double=False, larg=.95, tordu=0., toutchemin=False)
R7 = dict(n=7, double=True, larg=.75, tordu=.12, toutchemin=False)
R5T = dict(n=5, double=True, larg=1.35, tordu=.22, toutchemin=False)
R8 = dict(n=8, double=False, larg=1.5, tordu=.18, toutchemin=False)
R6 = dict(n=6, double=True, larg=1.25, tordu=0., toutchemin=True)
CHROME_H = ("h", 6, .014)

MODELES = {
 "x50": dict(nom="Jetour X50", couleur="#7FB2D9", L=4.397, W=1.841, H=1.654, E=2.601, pav=.880, rp=.357, lp=.225, jante=R7, toit_noir=True, flottant=True, barres="laque", zc=1.03, znez=.975, monte=.085,
   face=dict(calandre=[(.0, .40), (.50, .40), (.60, .50), (.62, .72), (.52, .76), (0, .76)], motif=("traits", 7, .115, .030), motif_mat="alu", lettres=("JETOUR", .085, .835, "chrome", 1.7),
     pieces=[("Phare", [(.60, .60), (.86, .56), (.90, .72), (.63, .725)], .007, "laque", .02), ("Optique", [(.66, .635), (.80, .615), (.81, .665), (.67, .68)], .012, "optique", .01),
             ("Feu_de_jour", [(.44, .800), (.90, .845), (.90, .868), (.44, .822)], .010, "feu_blanc", .006), ("Prise_air", [(.68, .34), (.86, .36), (.86, .50), (.72, .48)], .005, "noir", .02)]),
   dos=dict(pieces=[("Feu", [(.40, .90), (.93, .88), (.93, .98), (.46, .975)], .010, "rouge", .02), ("Feu_led", [(.46, .925), (.93, .925), (.93, .942), (.46, .942)], .015, "feu_rouge", .004)],
     centre=[("Bandeau", [(0, .915), (.41, .915), (.44, .965), (0, .965)], .008, "laque", .01), ("Bouclier", [(0, .2), (.95, .2), (.95, .42), (.62, .44), (.55, .52), (0, .52)], .010, "plastique", .02), ("Diffuseur", feuille(0, .24, .42, .31), .016, "alu", .02)], lettres=("JETOUR", .045, .94, "chrome", 1.6), badge=("X50", -.55, .80), plaque=.70)),
 "x70": dict(nom="Jetour X70", couleur="#c8102e", L=4.720, W=1.900, H=1.695, E=2.745, pav=.920, rp=.366, lp=.225, jante=R5,
   face=dict(calandre=[(0, .52), (.40, .52), (.53, .68), (.46, .85), (0, .85)], cadre="chrome", motif=CHROME_H, lettres=("JETOUR", .075, .685, "chrome", 1.7), plaque=.41,
     pieces=[("Phare", [(.52, .72), (.93, .77), (.93, .885), (.52, .845)], .008, "laque", .025), ("Optique", [(.57, .755), (.70, .770), (.70, .835), (.57, .822)], .013, "optique", .02), ("Optique2", [(.73, .778), (.83, .79), (.83, .846), (.73, .838)], .013, "optique", .02),
             ("Feu_de_jour", [(.53, .728), (.93, .776), (.93, .790), (.53, .742)], .014, "feu_blanc", .004), ("Prise_air", [(.60, .34), (.87, .36), (.87, .54), (.66, .50)], .006, "noir", .03), ("Antibrouillard", [(.70, .40), (.82, .41), (.82, .45), (.70, .44)], .012, "optique", .01), ("Jonc_bas_av", [(.60, .315), (.88, .335), (.88, .35), (.60, .33)], .012, "chrome", .004)],
     centre=[("Prise_basse", feuille(0, .30, .52, .47), .006, "noir", .03)]),
   dos=dict(pieces=[("Feu", [(.50, .86), (.95, .86), (.95, 1.0), (.55, .985)], .010, "rouge", .03), ("Feu_led", [(.56, .885), (.93, .885), (.93, .965), (.60, .955)], .014, "feu_rouge", .02), ("Feu_coeur", [(.60, .90), (.90, .90), (.90, .948), (.63, .94)], .017, "rouge", .015), ("Embout", feuille(.45, .275, .70, .335), .016, "chrome", .02)],
     centre=[("Bandeau", feuille(0, .905, .52, .935), .012, "chrome", .006), ("Bouclier", [(0, .2), (.95, .2), (.95, .40), (.60, .42), (.55, .47), (0, .47)], .010, "plastique", .02)], lettres=("JETOUR", .05, .965, "chrome", 1.6), badge=("X70", -.58, .78), plaque=.68, echap=False)),
 "x70plus": dict(nom="Jetour X70 Plus", couleur="#1f4fa0", L=4.749, W=1.900, H=1.720, E=2.745, pav=.930, rp=.370, lp=.235, jante=R10, znez=1.01,
   face=dict(calandre=[(0, .40), (.42, .40), (.60, .52), (.62, .72), (.52, .84), (0, .84)], cadre="chrome", motif=("v", 23, .018), lettres=("JETOUR", .07, .895, "chrome", 1.8), plaque=.44,
     pieces=[("Phare", [(.60, .765), (.94, .80), (.94, .880), (.56, .855)], .009, "laque", .015), ("Optique", [(.64, .785), (.80, .802), (.80, .840), (.64, .828)], .013, "optique", .01), ("Feu_de_jour", [(.57, .842), (.94, .868), (.94, .882), (.57, .856)], .014, "feu_blanc", .004),
             ("Prise_air", [(.72, .36), (.88, .38), (.88, .62), (.78, .60)], .006, "noir", .03), ("Feu_vertical", [(.80, .42), (.825, .42), (.845, .58), (.82, .58)], .012, "feu_blanc", .006)],
     centre=[("Lame_basse", feuille(0, .285, .70, .305), .014, "chrome", .006)]),
   dos=dict(pieces=[("Feu", [(.42, .905), (.95, .885), (.95, .985), (.48, .975)], .010, "rouge", .015), ("Feu_led", [(.42, .945), (.95, .945), (.95, .962), (.44, .962)], .015, "feu_rouge", .004), ("Embout", feuille(.48, .27, .74, .34), .016, "chrome", .01)],
     centre=[("Bandeau", [(0, .925), (.43, .925), (.46, .97), (0, .97)], .010, "laque", .01), ("Bandeau_led", feuille(0, .945, .43, .962), .015, "feu_rouge", .004), ("Bouclier", [(0, .2), (.95, .2), (.95, .42), (.62, .44), (.55, .50), (0, .50)], .010, "plastique", .02)], lettres=("JETOUR", .05, .875, "chrome", 1.7), badge=("X70 PLUS", -.55, .78), plaque=.68, echap=False)),
 "x90plus": dict(nom="Jetour X90 Plus", couleur="#17181c", L=4.858, W=1.925, H=1.780, E=2.850, pav=.930, rp=.376, lp=.235, jante=R10, zc=1.09, znez=1.03, xh=-.45, dar=.055,
   face=dict(calandre=[(0, .42), (.50, .42), (.66, .56), (.60, .84), (0, .84)], cadre="chrome", motif=("traits", 9, .10, .030), lettres=("JETOUR", .075, .90, "chrome", 1.8), plaque=.45, rayon=.05,
     pieces=[("Phare", [(.62, .79), (.95, .82), (.95, .895), (.605, .865)], .009, "laque", .012), ("Optique", [(.66, .805), (.88, .826), (.88, .855), (.66, .838)], .013, "optique", .008), ("Feu_de_jour", [(.61, .855), (.95, .884), (.95, .898), (.61, .869)], .014, "feu_blanc", .004),
             ("Prise_air", [(.73, .37), (.90, .39), (.90, .56), (.80, .54)], .006, "noir", .03), ("Jonc_air", [(.72, .345), (.92, .365), (.92, .382), (.72, .362)], .013, "chrome", .005)]),
   dos=dict(pieces=[("Feu", [(.45, .93), (.96, .91), (.96, 1.02), (.45, 1.0)], .010, "rouge", .012), ("Feu_led", [(.45, .945), (.96, .93), (.96, .948), (.45, .962)], .015, "feu_rouge", .004), ("Feu_led2", [(.45, .975), (.96, .985), (.96, .998), (.45, .988)], .015, "feu_rouge", .004), ("Embout", feuille(.46, .275, .74, .345), .016, "chrome", .015)],
     centre=[("Bandeau", feuille(0, .945, .46, .985), .012, "chrome", .006), ("Bouclier", [(0, .2), (.96, .2), (.96, .42), (.62, .43), (.55, .48), (0, .48)], .010, "plastique", .02)], lettres=("JETOUR", .055, .885, "chrome", 1.7), badge=("X90 PLUS", -.58, .80), plaque=.70, echap=False)),
 "dashing": dict(nom="Jetour Dashing", couleur="#f2f2f2", L=4.590, W=1.900, H=1.690, E=2.720, pav=.915, rp=.374, lp=.245, jante=R5T, toit_noir=True, barres=None, affleurant=True, jonc="laque", zc=1.05, znez=.98, monte=.12, dar=.15, fuite=-.02, xtr=-1.66, xh=-.15, aileron=.20, arete=.02, creux=.032, nervure=.014, lun=.09, 
   face=dict(calandre=[(0, .44), (.56, .42), (.68, .62), (.62, .76), (0, .73)], motif=("traits", 6, .16, .036), motif_mat="peinture", lettres=("JETOUR", .075, .835, "noir", 1.8), plaque=.45,
     pieces=[("Feu_de_jour", [(.42, .845), (.93, .880), (.93, .897), (.42, .862)], .010, "feu_blanc", .004), ("Phare", [(.68, .66), (.90, .66), (.90, .79), (.66, .77)], .007, "laque", .015), ("Optique", [(.71, .685), (.84, .685), (.84, .725), (.71, .725)], .012, "optique", .008), ("Optique2", [(.71, .74), (.84, .745), (.84, .765), (.71, .76)], .012, "feu_blanc", .004),
             ("Prise_air", [(.74, .33), (.88, .33), (.88, .60), (.80, .60)], .006, "noir", .02), ("Aileron_air", [(.77, .40), (.88, .43), (.88, .45), (.77, .42)], .014, "laque", .004)],
     centre=[("Lame", [(0, .29), (.70, .29), (.76, .35), (.70, .37), (0, .33)], .014, "laque", .01)]),
   dos=dict(pieces=[("Feu", [(.36, .93), (.95, .90), (.95, 1.0), (.42, .985)], .010, "laque", .012), *[(f"Feu_led{i}{j}", feuille(.47 + i * .072 + (j % 2) * .036, .921 + j * .024, .503 + i * .072 + (j % 2) * .036, .942 + j * .024), .015, "feu_rouge", .002) for i in range(6) for j in range(2)]],
     centre=[("Bouclier", [(0, .2), (.95, .2), (.95, .40), (.70, .42), (.60, .54), (0, .54)], .010, "plastique", .015), ("Diffuseur", feuille(0, .24, .36, .33), .016, "alu", .01), ("Bandeau", feuille(0, .955, .37, .96), .006, "laque", .001)], lettres=("JETOUR", .060, .90, "noir", 1.9), badge=("DASHING", -.55, .80), plaque=.70)),
 "s05": dict(nom="Soueast S05", couleur="#e86a10", L=4.397, W=1.841, H=1.654, E=2.601, pav=.880, rp=.357, lp=.225, jante=R5T, toit_noir=True, barres="alu", zc=1.03, znez=.975, monte=.085, nervure=.012,
   face=dict(calandre=[(0, .44), (.46, .44), (.58, .58), (.64, .76), (0, .74)], motif=("h", 3, .012), motif_mat="alu", lettres=("SOUEAST", .062, .80, "chrome", 1.8), plaque=.45,
     pieces=[("Phare", [(.52, .775), (.92, .83), (.92, .880), (.60, .835)], .009, "laque", .008), ("Feu_de_jour", [(.53, .785), (.92, .842), (.92, .856), (.53, .799)], .014, "feu_blanc", .004), ("Projecteur", [(.68, .60), (.87, .62), (.87, .74), (.71, .72)], .007, "laque", .02), ("Optique", [(.72, .640), (.83, .652), (.83, .710), (.73, .70)], .012, "optique", .012),
             *[(f"Aile_argent{i}", [(.30 - i * .03, .50 + i * .075), (.68 - i * .015, .565 + i * .065), (.68 - i * .015, .580 + i * .065), (.30 - i * .03, .512 + i * .075)], .012, "alu", .003) for i in range(3)], ("Prise_air", [(.66, .34), (.87, .34), (.87, .50), (.72, .50)], .006, "noir", .02)]),
   dos=dict(pieces=[("Feu", [(.44, .885), (.93, .865), (.93, .985), (.60, .97)], .010, "rouge", .012), ("Feu_led", [(.44, .888), (.93, .872), (.93, .888), (.44, .904)], .015, "feu_rouge", .004), ("Feu_led2", [(.70, .905), (.72, .905), (.74, .972), (.72, .972)], .015, "feu_rouge", .003)],
     centre=[("Bandeau", feuille(0, .888, .45, .904), .012, "chrome", .004), ("Bouclier", [(0, .2), (.95, .2), (.95, .42), (.62, .44), (.55, .52), (0, .52)], .010, "plastique", .02), ("Diffuseur", feuille(0, .24, .42, .31), .016, "alu", .02)], lettres=("SOUEAST", .05, .945, "chrome", 1.8), badge=("S05", -.55, .78), plaque=.68)),
 "s06": dict(nom="Soueast S06", couleur="#8fa3ad", L=4.616, W=1.910, H=1.690, E=2.720, pav=.915, rp=.378, lp=.245, jante=R8, toit_noir=True, barres=None, flottant=True, affleurant=True, jonc="laque", zc=1.05, znez=.985, monte=.10, dar=.11, xtr=-1.74, xh=-.20, aileron=.17, arete=.02, creux=.028,
   face=dict(calandre=[(0, .46), (.60, .46), (.60, .74), (0, .74)], rayon=.025, cadre="laque", motif=("v", 27, .016), motif_mat="alu", lettres=("SOUEAST", .062, .81, "chrome", 1.8), plaque=.48,
     pieces=[("Phare", [(.62, .80), (.94, .825), (.94, .873), (.62, .845)], .009, "laque", .008), ("Feu_de_jour", [(.62, .828), (.94, .857), (.94, .871), (.62, .842)], .014, "feu_blanc", .003), ("Optique", [(.66, .806), (.86, .822), (.86, .842), (.66, .826)], .012, "optique", .004),
             ("Prise_air", [(.68, .33), (.90, .33), (.90, .70), (.68, .70)], .006, "noir", .025), ("Feu_bas", [(.72, .60), (.86, .60), (.86, .655), (.72, .655)], .011, "optique", .01), ("Lame_air", [(.68, .50), (.90, .52), (.90, .54), (.68, .52)], .012, "alu", .004)],
     centre=[("Prise_basse", feuille(0, .28, .58, .40), .006, "noir", .02)]),
   dos=dict(pieces=[("Feu", [(.40, .935), (.95, .915), (.95, .99), (.40, .98)], .010, "rouge", .008), ("Feu_led", [(.40, .950), (.95, .935), (.95, .952), (.40, .966)], .015, "feu_rouge", .003), ("Feu_retour", [(.80, .82), (.95, .82), (.95, .925), (.86, .925)], .012, "rouge", .01)],
     centre=[("Bandeau", feuille(0, .938, .41, .978), .010, "laque", .004), ("Bandeau_led", feuille(0, .950, .41, .966), .015, "feu_rouge", .003), ("Bouclier", [(0, .2), (.95, .2), (.95, .42), (.66, .44), (.60, .54), (0, .54)], .010, "plastique", .015), ("Diffuseur", feuille(0, .24, .50, .32), .016, "alu", .01)], lettres=("SOUEAST", .055, .87, "chrome", 1.9), badge=("S06", -.55, .77), plaque=.67)),
 "s07": dict(nom="Soueast S07", couleur="#0f2b4c", L=4.724, W=1.900, H=1.720, E=2.720, pav=.925, rp=.370, lp=.235, jante=R7, zc=1.07, znez=1.01, xh=-.40, dar=.06,
   face=dict(calandre=[(0, .44), (.52, .44), (.66, .56), (.60, .77), (0, .77)], motif=("points", 11, .062, .014), motif_mat="chrome", rayon=.05, lettres=("SOUEAST", .048, .806, "chrome", 2.0), plaque=.45,
     pieces=[("Phare", [(.68, .62), (.90, .64), (.90, .76), (.66, .74)], .008, "laque", .02), ("Optique", [(.71, .655), (.84, .668), (.84, .728), (.705, .716)], .012, "optique", .012), ("Feu_de_jour", [(.40, .842), (.94, .862), (.94, .878), (.40, .858)], .010, "feu_blanc", .003), ("Prise_air", [(.70, .34), (.89, .35), (.89, .50), (.77, .49)], .006, "noir", .02), ("Jonc_air", [(.69, .315), (.90, .325), (.90, .34), (.69, .33)], .013, "chrome", .004)],
     centre=[("Feu_bandeau", feuille(0, .842, .41, .858), .010, "feu_blanc", .003)]),
   dos=dict(pieces=[("Feu", [(.42, .925), (.95, .905), (.95, 1.0), (.42, .985)], .010, "rouge", .012), ("Feu_led", [(.42, .947), (.95, .947), (.95, .964), (.42, .964)], .015, "feu_rouge", .003), ("Embout", feuille(.46, .275, .74, .335), .016, "chrome", .015)],
     centre=[("Bandeau", feuille(0, .928, .43, .985), .010, "rouge", .004), ("Bandeau_led", feuille(0, .947, .43, .964), .015, "feu_rouge", .003), ("Bouclier", [(0, .2), (.95, .2), (.95, .40), (.62, .42), (.55, .48), (0, .48)], .010, "plastique", .02)], lettres=("SOUEAST", .055, .875, "chrome", 1.9), badge=("S07", -.55, .78), plaque=.68, echap=False)),
 "grandavenue": dict(nom="JMC Grand Avenue", couleur="#a9adb3", L=5.450, W=1.935, H=1.890, E=3.270, pav=.920, rp=.386, lp=.255, jante=R6, zc=1.21, monte=.03, znez=1.16, chute=.09, zb=.36, coin=.13, coin_ar=.05, bombe=.05, recul=.03, zmax=.80, hayon=.05, creux=.012, nervure=.016, elarg=.06,
   xb=1.14, xtf=.52, xtr=-1.02, xq=-1.16, xvit=-.98, fuite=.02, xbp=.13, xcp=-.80, xh=-.10, dar=.02, dav=.045, hwt=.68, barres="alu", jonc="noir", poignee="laque", lun=.10, benne=1.546,
   face=dict(calandre=[(0, .72), (.60, .72), (.60, 1.05), (0, 1.05)], rayon=.05, cadre="laque", motif=("h", 5, .022), motif_mat="plastique", lettres=("JMC", .16, .885, "alu", 1.9), plaque=.58,
     pieces=[("Phare", [(.625, .80), (.95, .80), (.95, 1.03), (.625, 1.03)], .008, "laque", .025), ("Optique", feuille(.66, .925, .75, 1.0), .013, "optique", .012), ("Optique2", feuille(.78, .925, .87, 1.0), .013, "optique", .012), ("Feu_de_jour", [(.635, .81), (.90, .81), (.90, .832), (.657, .832), (.657, 1.02), (.635, 1.02)], .014, "feu_blanc", .004), ("Optique_bas", feuille(.68, .855, .86, .90), .013, "optique", .008),
             ("Antibrouillard_fond", feuille(.66, .50, .88, .62), .016, "noir", .02), ("Antibrouillard", feuille(.71, .535, .83, .585), .020, "optique", .01)],
     centre=[("Bouclier_av", [(0, .30), (.97, .30), (.97, .70), (0, .70)], .010, "plastique", .02), ("Prise_basse", feuille(0, .49, .52, .66), .014, "noir", .02), ("Sabot_av", feuille(0, .33, .44, .44), .018, "alu", .02)]),
   dos=dict(prof=.16, pieces=[("Feu", [(.80, .78), (.99, .78), (.99, 1.12), (.80, 1.12)], .010, "laque", .015), ("Feu_led", [(.815, .80), (.95, .80), (.95, .825), (.84, .825), (.84, 1.075), (.95, 1.075), (.95, 1.10), (.815, 1.10)], .015, "feu_rouge", .003), ("Feu_bloc", feuille(.855, .88, .95, 1.02), .013, "rouge", .01)],
     centre=[("Bouclier", [(0, .34), (.98, .34), (.98, .66), (0, .66)], .012, "plastique", .02)], lettres=("JMC", .15, .93, "laque", 2.0), badge=("GRAND AVENUE", -.50, .74), plaque=.58, echap=False)),
}

def cotes(cle):
    """prépare toutes les cotes d'un véhicule"""
    global V, EMP, XAV, XAR, RP, LP, YR, JANTE, COULEUR, TOIT_NOIR, JANTES
    m = MODELES[cle]; V = {**BASE, **m}; E, L, W, H = V["E"], V["L"], V["W"], V["H"]
    EMP, XAV, XAR, RP, LP, JANTE, COULEUR = E, E / 2, -E / 2, V["rp"], V["lp"], V["jante"], V["couleur"]
    V["XN"] = XAV + V["pav"]; V["XQ"] = V["XN"] - L + (.047 if not V.get("benne") else .055); V["hw"] = W / 2 - (.0165 if not V["affleurant"] else .005); YR = W / 2 - LP / 2 - .020
    x = lambda n, v: V.setdefault(n, v)
    x("xb", XAV - .33); x("xtf", XAV - 1.06); x("xq", V["XQ"] + .075); x("xtr", V["XQ"] + .33); x("hwb", V["hw"] - .035); x("hwt", V["hw"] - .28)
    x("xbp", XAV - 1.44); x("xcp", XAV - 2.33); x("xvit", V["XQ"] + .55); V["z0"] = V["zc"] - .05
    V["zt"] = H - (.040 if V["barres"] is None else .070)
    if V.get("benne"): V["benne"] = (V["XQ"] + .075, V["XQ"] + .075 + V["benne"])
    TOIT_NOIR = True; JANTES = "#5b5f66" if cle in ("x70", "x70plus", "x90plus", "s07") else "#2b2d31"

# ---------------------------------------------------------------- assemblage
def construire(cle):
    global COL, V, T1, COULEUR, EMP, XAV, XAR, RP, LP, YR, JANTE, TOIT_NOIR, JANTES
    vider(); V = {}; carre = cle in ("t1", "t2")
    if carre:
        T1 = cle == "t1"; COULEUR = "#3d5a45" if T1 else "#c9b48a"; EMP, XAV, XAR, RP, LP, YR, TOIT_NOIR, JANTES = 2.8, 1.4, -1.4, .395, .255, .845 * (.9806 if T1 else 1.), True, "#2b2d31"
        JANTE = dict(n=6 if not T1 else 8, double=not T1, larg=1. if not T1 else 1.3, tordu=0., toutchemin=True); etapes = (("Carrosserie", (caisse, protections, habitacle, toit)), ("Avant", (avant,)), ("Arriere", (arriere,)), ("Flancs", (flancs,)), ("Roues", (roues,)))
    else:
        cotes(cle); etapes = (("Carrosserie", (cv_caisse, cv_habitacle)), ("Avant", (cv_avant,)), ("Arriere", (cv_arriere,)), ("Roues", (roues,)))
    MATS.clear(); materiaux(); sc = bpy.context.scene; nom = NOMS[cle].replace(" ", "_")
    racine = bpy.data.collections.new(nom); sc.collection.children.link(racine)
    for n, fs in etapes:
        COL = bpy.data.collections.new(n); racine.children.link(COL)
        for f in fs: f()
    if carre and T1:   # la T1 est 4 cm plus étroite que la T2
        for o in racine.all_objects:
            if not o.name.startswith(("Roue", "Etrier")): o.data.transform(Matrix.Diagonal((1, .9806, 1, 1)))
    COL = racine; vide = bpy.data.objects.new(nom.upper(), None); racine.objects.link(vide)
    for o in racine.all_objects:
        if o is not vide: o.parent = vide
    return racine
NOMS = {"t1": "Jetour T1", "t2": "Jetour T2", **{k: v["nom"] for k, v in MODELES.items()}}

# ---------------------------------------------------------------- studio et rendu
def studio():
    global COL
    sc = bpy.context.scene; COL = bpy.data.collections.new("Studio"); sc.collection.children.link(COL)
    mat("sol", "#8d9196", 0, .35)
    tour("Sol", [(.001, 0), (12, 0)] + [(12 + 3 * sin(t * pi / 16), 3 - 3 * cos(t * pi / 16)) for t in range(1, 9)] + [(15, 9)], (0, 0, 0), "sol", ferme=False, lisse=60)
    s = COL.objects["Sol"]; s.data.transform(Matrix.Rotation(pi / 2, 4, "X"))
    for n, pos, cible, t, e in (("Plafond", (0, 0, 5.2), (0, 0, 0), (6, 3), 330), ("Cle", (5, 5, 3.6), (0, 0, .8), (3, 2), 330), ("Contre", (-5.5, -4.5, 3.2), (0, 0, .9), (3, 1.6), 300), ("Avant", (6.5, -4, 2.2), (1, 0, .8), (2.4, 1.4), 150)):
        l = bpy.data.lights.new(n, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = t; l.energy = e
        o = bpy.data.objects.new(n, l); COL.objects.link(o); o.location = pos; o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        o.visible_glossy = n not in ("Cle", "Avant")   # pas de grand reflet blanc dans les vitres
    w = sc.world or bpy.data.worlds.new("Monde"); sc.world = w
    if w.node_tree is None: w.use_nodes = True
    for n in w.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[0].default_value = (.55, .6, .68, 1); n.inputs[1].default_value = .35
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); COL.objects.link(cam); sc.camera = cam
    viser((5.6, 4.3, 1.75), (0, 0, .82), 50)

def viser(pos, cible, focale):
    c = bpy.context.scene.camera; c.location = pos; c.data.lens = focale
    c.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()

VUES = {"avant": ((5.6, 4.3, 1.75), (0, 0, .82), 50), "arriere": ((-5.7, 4.1, 1.9), (-.05, 0, .82), 50), "profil": ((0, 9.5, 1.2), (0, 0, .88), 62), "face": ((8.5, 0, 1.25), (0, 0, .88), 75)}
def rendre(dossier, vues, larg=1280, haut=720, ech=48):
    sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = ech; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
    r.resolution_x, r.resolution_y, r.resolution_percentage = larg, haut, 100; r.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    for v in vues:
        p, c, f = VUES[v]; k = (V["L"] / 4.785 if V else 1.) if v != "face" else 1.; mx = (V["XN"] + V["XQ"]) / 2 if V else 0.
        viser((p[0] * k + mx, p[1] * k, p[2]), (c[0] + mx, c[1], c[2]), f); r.filepath = f"{dossier}_{v}.png"; bpy.ops.render.render(write_still=True)


def mesurer(racine):
    bpy.context.view_layer.update(); tri = 0; B = {}
    for o in racine.all_objects:
        if o.type != "MESH": continue
        o.data.calc_loop_triangles(); tri += len(o.data.loop_triangles); g = "retro" if o.name.startswith("Retro") else "corps"
        mn, mx = B.setdefault(g, (Vector((9, 9, 9)), Vector((-9, -9, -9))))
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            for i in range(3): mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    mn, mx = B["corps"]; return tri, mx - mn, mn.z

def principal():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    val = lambda n, d: a[a.index(n) + 1] if n in a and len(a) > a.index(n) + 1 and not a[a.index(n) + 1].startswith("--") else d
    cles = val("--modele", MODELE); cles = list(NOMS) if cles == "tous" else cles.split(",")
    for cle in cles:
        racine = construire(cle); tri, d, z = mesurer(racine)
        print("%s : %d objets, %d triangles, %.3f x %.3f x %.3f m sans rétroviseurs (sol %.3f)" % (NOMS[cle], len(racine.all_objects), tri, *d, z), flush=True)
        if "--sortie" not in a: studio(); continue
        dos = os.path.abspath(val("--sortie", ".")); os.makedirs(dos, exist_ok=True); base = os.path.join(dos, NOMS[cle].lower().replace(" ", "_"))
        if "--sans-export" not in a:
            noms = {o.name for o in racine.all_objects}
            for o in bpy.context.scene.objects: o.select_set(o.name in noms)
            bpy.ops.export_scene.gltf(filepath=base + ".glb", use_selection=True, export_apply=True)
        studio()
        if "--sans-export" not in a: bpy.ops.wm.save_as_mainfile(filepath=base + ".blend", compress=True)
        if "--rendu" in a:
            l = int(val("--largeur", 1280)); rendre(base, val("--rendu", ",".join(VUES)).split(","), l, l * 9 // 16, int(val("--qualite", 48)))

if __name__ == "__main__": principal()
