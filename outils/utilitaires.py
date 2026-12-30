# Taxi, bus, camion-benne et moto-taxi que le joueur peut conduire. Mêmes outils et mêmes matières que les voitures (voitures_sapy.py).
# Usage : python outils/utilitaires.py taxi|bus|camion|moto   puis python outils/alleger.py ... ; X = avant, Y = gauche, Z = haut.
import os, sys, json, math
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(ICI, "voitures_sapy.py"), encoding="utf-8").read().split("if __name__ ==")[0])
def extra(): mat("vitre_sombre", "#0a0f13", .35, .06, 1.); mat("jaune", "#e2ad12", .1, .35, 1.); mat("blanc", "#e9e7df", .05, .35, .8); mat("vert", "#1c8a6c", .1, .35, .8); mat("rouille", "#9c5524", .2, .7); mat("sable", "#c08c58", 0, .95); mat("caisse_bas", "#15161a", 0, .8); mat("clignotant", "#e07a10", 0, .3, .6); mat("numero", "#d9a514", 0, .5); mat("encre", "#101012", 0, .6); mat("peau", "#4a2f21", 0, .6); mat("polo", "#d8a01e", 0, .9); mat("jean", "#26303f", 0, .9); mat("casque", "#b3291f", .1, .25, 1.); mat("ombre_visiere", "#0b0c0e", .1, .1, 1.); mat("enseigne", "#ffd98a", 0, .3, 0, 1.5)
def tranches(nom, L, m, n=6, lisse=40): # (x, bas, haut, demi-largeur, rayon bas, rayon haut, resserrement du haut)
    A = []
    for x, zb, zt, hw, rb, rh, k in L: A.append([(x, y, z) for y, z in arrondi([(-hw * .94, zb), (hw * .94, zb), (hw, zb + (zt - zb) * .55), (hw * k, zt), (-hw * k, zt), (-hw, zb + (zt - zb) * .55)], [rb, rb, .10, rh, rh, .10], n)])
    return loft(nom, A, m, lisse)
def etages(nom, L, m, n=6, lisse=40): # (z, avant, arrière, demi-largeur, rayon) : vue de dessus à chaque hauteur
    return loft(nom, [[(x, y, z) for x, y in arrondi([(ar, h), (ar, -h), (av, -h), (av, h)], r, n)] for z, av, ar, h, r in L], m, lisse)
def ailes(o, cx, r, larg): return [tour("a", [(.0001, -larg), (r, -larg), (r, larg), (.0001, larg)], (cx, s * 9 / 9 * hw_, RP), "caisse_bas", seg=40, ferme=False) for s in (1, -1) for hw_ in (HW_,)]
def bosse(o, cx, r): # passages de roues creusés
    out = []
    for s in (1, -1): c = tour("a", [(.001, -.30), (r, -.30), (r, .30), (.001, .30)], (cx, s * HW_, RP), "caisse_bas", seg=40, ferme=False); boucher(c); out.append(c)
    return out
def boucher(o):
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary]); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.002); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
def repeindre(o, test, m): # change la matière des faces choisies
    if MATS[m].name not in [x.name for x in o.data.materials]: o.data.materials.append(MATS[m])
    i = [x.name for x in o.data.materials].index(MATS[m].name)
    for p in o.data.polygons:
        if o.data.materials[p.material_index].name.startswith("peinture") and test(p.center, p.normal): p.material_index = i
def plaque(x, z, s): F = FACE_AV if s > 0 else FACE_AR; boite("pl", (x, 0, z), (.012, .50, .115), "numero", .004); texte("t", "TG 2905 BK", .085, (x + s * .007, 0, z), F, "encre", .001)
def glace(P, axe, a, b, m="vitre_sombre"): return prisme("g", P, axe, a, b, m, .004)
def poser(cx, y, nom, s, base=None):
    global RP
    o = roue_modele() if base is None else bpy.data.objects.new("Roue", base.data)
    if base is not None: COL.objects.link(o)
    o.name = nom; o.location = (cx, s * y, RP); o.rotation_euler = (0, 0, 0 if s > 0 else pi); return o
def quatre(av, ar, y): b = poser(av, y, "Roue_1G", 1); return [b] + [poser(cx, y, n, s, b) for cx, n, s in ((av, "Roue_2D", -1), (ar, "Roue_3G", 1), (ar, "Roue_4D", -1))]
# ------------------------------------------------------------------ taxi : berline des années 90, ailes jaunes
def taxi():
    global RP, LP, JANTE, HW_
    RP, LP, HW_ = .31, .19, .85; JANTE = dict(n=9, double=False, larg=1.5, tordu=0., toutchemin=False); AV, AR = 1.30, -1.28
    c = tranches("Caisse", [(-2.17, .40, .80, .70, .06, .06, .93), (-2.12, .30, .90, .79, .07, .06, .92), (-1.95, .23, .945, .835, .07, .06, .90), (-1.72, .20, .955, .85, .06, .06, .90), (-.86, .19, .95, .86, .06, .05, .90), (.0, .19, .935, .865, .06, .05, .90), (.82, .19, .925, .86, .06, .05, .90), (1.60, .20, .865, .845, .06, .07, .88), (1.98, .23, .79, .81, .07, .07, .87), (2.13, .30, .71, .74, .07, .06, .88), (2.18, .40, .62, .66, .05, .05, .9)], "peinture", 5, 32)
    couper(c, bosse(c, AV, .375) + bosse(c, AR, .375), 32); joints = [[(-.86, .30), (-.10, .30), (-.10, .93), (-.62, .93), (-.86, .74)], [(-.07, .30), (.80, .30), (.80, .93), (-.07, .93)]]
    couper(c, [rainure(arrondi(P, .05, 3), .012, "y", s * .80, s * .90) for P in joints for s in (1, -1)], 32)
    repeindre(c, lambda p, n: (p.x > .81 or p.x < -.87) and abs(p.y) > .60 and p.z < .90 and abs(n.x) < .75, "jaune")
    etages("Vitres", [(.90, 1.02, -1.50, .785, .10), (1.12, .66, -1.24, .735, .10), (1.37, .20, -.94, .625, .10)], "vitre", 5); etages("Toit", [(1.345, .235, -.965, .635, .11), (1.385, .20, -.93, .62, .11), (1.415, .10, -.84, .55, .12), (1.425, -.06, -.68, .36, .10)], "jaune", 5)
    for s in (1, -1):
        for P, r in (([(1.00, .765, .915), (.66, .72, 1.12), (.20, .615, 1.37)], .026), ([(-1.46, .765, .93), (-1.22, .72, 1.13), (-.93, .61, 1.37)], .045), ([(-.085, .792, .92), (-.10, .738, 1.13), (-.12, .632, 1.37)], .026), ([(.98, .79, .925), (.0, .802, .935), (-1.40, .785, .945)], .016)): barre("m", [(x, s * y, z) for x, y, z in P], r, "peinture" if r > .02 else "caisse_bas", 8)
        boite("baguette", (0, s * .872, .52), (1.7, .018, .05), "caisse_bas", .006)
        for x in (.12, -.66): boite("poignee", (x, s * .853, .80), (.17, .022, .030), "chrome", .008)
        boite("retro", (.74, s * .90, .99), (.10, .17, .115), "peinture", .03); boite("retro_g", (.688, s * .905, .99), (.008, .14, .09), "optique", .003)
        boite("phare", (2.085, s * .555, .645), (.13, .30, .135), "optique", .03); boite("ampoule", (2.135, s * .56, .645), (.05, .20, .085), "feu_blanc", .02); boite("clig", (2.05, s * .735, .645), (.11, .06, .12), "clignotant", .015); boite("feu", (-2.125, s * .60, .76), (.09, .33, .145), "feu_rouge", .025); boite("recul", (-2.165, s * .53, .725), (.03, .11, .045), "optique", .008)
    boite("calandre", (2.135, 0, .645), (.07, .74, .125), "noir", .02); [boite("lame", (2.17, 0, .605 + i * .027), (.012, .70, .010), "chrome", 0) for i in range(4)]; boite("pc_av", (2.13, 0, .40), (.19, 1.60, .20), "plastique", .05); boite("pc_ar", (-2.13, 0, .43), (.19, 1.62, .22), "plastique", .05); plaque(2.232, .41, 1); plaque(-2.19, .67, -1)
    boite("lanterne", (-.28, 0, 1.475), (.16, .44, .12), "enseigne", .02); texte("t", "TAXI", .11, (-.195, 0, 1.475), FACE_AV, "encre", .003, 1.2, .003); texte("t", "TAXI", .11, (-.365, 0, 1.475), FACE_AR, "encre", .003, 1.2, .003); boite("socle", (-.28, 0, 1.41), (.13, .40, .03), "noir", .01); barre("pot", [(-1.9, -.45, .25), (-2.24, -.45, .24)], .028, "chrome"); barre("antenne", [(.75, .62, .93), (.45, .66, 1.55)], .004, "noir", 5); boite("dessous", (0, 0, .25), (3.9, 1.2, .16), "caisse_bas", .02)
    quatre(AV, AR, .745); return dict(nom="Taxi", boite=[-.86, -2.24, .19, .86, 2.24, 1.42], rayon=RP, essieu=1.29, voie=.745, demi_l=.84, couleur="#b9c3c4")
# ------------------------------------------------------------------ grand bus de ville
def bus():
    global RP, LP, JANTE, HW_
    RP, LP, HW_ = .50, .28, 1.20; JANTE = dict(n=10, double=False, larg=1.8, tordu=0., toutchemin=False); AV, AR = 3.35, -2.95
    c = tranches("Caisse", [(-5.88, .55, 2.80, 1.10, .10, .22, .94), (-5.80, .42, 2.95, 1.19, .12, .24, .95), (-5.60, .36, 3.02, 1.24, .12, .24, .95), (0, .34, 3.03, 1.25, .10, .24, .95), (5.45, .36, 3.02, 1.24, .12, .24, .95), (5.78, .42, 2.92, 1.18, .14, .26, .94), (5.90, .55, 2.70, 1.06, .12, .24, .93)], "peinture", 5, 40)
    couper(c, bosse(c, AV, .62) + bosse(c, AR, .62), 40); repeindre(c, lambda p, n: False, "vert")
    for s in (1, -1):
        X = [(-5.45, -4.05), (-3.95, -2.55), (-2.45, -1.05), (-.95, .45), (.55, 1.95), (2.05, 3.45), (3.55, 4.55)]
        for a, b in X:
            if s < 0 and (a, b) in (X[6], X[2]): # portes à droite
                for q in (0, 1): u = a + (b - a) * q / 2; w = u + (b - a) / 2 - .03; glace(rect((u + w) / 2, 1.42, w - u, 1.95, .05), "y", -1.268, -1.20)
                boite("cadre", ((a + b) / 2, -1.262, 1.42), (.05, .02, 1.95), "noir", 0); continue
            glace(rect((a + b) / 2, 1.88, b - a, 1.02, .08), "y", s * 1.20, s * 1.262); boite("vantail", ((a + b) / 2, s * 1.265, 2.13), (b - a - .06, .010, .025), "noir", 0)
        for z, h, m in ((1.12, .20, "vert"), (.93, .06, "jaune"), (2.63, .13, "vert")): boite("filet", (-.02, s * (1.252 if z < 2 else 1.232), z), (11.0, .012, h), m, 0)
        texte("t", "LOMÉ  TRANSPORT", .26, (1.0 if s > 0 else -.2, s * 1.262, .68), FACE_G if s > 0 else FACE_D, "vert", .003, 1.1, .003); boite("retro", (5.75, s * 1.42, 2.25), (.13, .20, .42), "noir", .04); barre("bras", [(5.6, s * 1.18, 2.55), (5.8, s * 1.40, 2.55), (5.76, s * 1.42, 2.4)], .02, "noir", 6); boite("glace", (5.682, s * 1.42, 2.25), (.008, .16, .36), "optique", 0)
        boite("phare", (5.845, s * .86, .80), (.13, .36, .19), "optique", .05); boite("ampoule", (5.895, s * .87, .80), (.05, .26, .12), "feu_blanc", .03); boite("clig", (5.80, s * 1.10, .80), (.13, .08, .17), "clignotant", .02); boite("feu", (-5.86, s * .98, 1.05), (.07, .15, .50), "feu_rouge", .02); boite("clig_ar", (-5.86, s * .98, 1.40), (.07, .15, .13), "clignotant", .02)
        boite("joue", (0, s * 1.03, .42), (4.4, .30, .10), "caisse_bas", .02)
    p = glace(rect(0, 1.78, 2.14, 1.42, .14), "x", 5.80, 5.915); p = glace(rect(0, 1.95, 1.86, .80, .10), "x", -5.90, -5.80); boite("girouette", (5.862, 0, 2.70), (.06, 1.62, .24), "noir", .03); texte("t", "12  GTA – PORT", .17, (5.896, 0, 2.70), FACE_AV, "enseigne", .003, 1.1, .003); boite("pc_av", (5.88, 0, .52), (.14, 2.26, .24), "plastique", .05); boite("pc_ar", (-5.88, 0, .55), (.14, 2.26, .24), "plastique", .05); plaque(5.957, .55, 1); plaque(-5.957, .58, -1)
    for q in (-1, 1): barre("essuie", [(5.925, q * .15, 1.08), (5.93, q * .75, 1.62)], .012, "noir", 5)
    boite("clim", (-1.6, 0, 3.10), (2.6, 1.7, .22), "blanc", .08); boite("trappe", (2.6, 0, 3.05), (.8, .8, .08), "blanc", .03); [boite("ouie", (-5.90, 0, 1.15 + i * .06), (.03, 1.2, .025), "noir", 0) for i in range(4)]; boite("dessous", (0, 0, .50), (11.2, 2.0, .2), "caisse_bas", .02)
    quatre(AV, AR, 1.09); return dict(nom="Bus", boite=[-1.26, -5.96, .34, 1.26, 5.96, 3.05], rayon=RP, essieu=3.15, voie=1.09, demi_l=1.24, couleur="#e4e2da", poste=[-.12, .42, -4.35], centre=.2)
# ------------------------------------------------------------------ camion-benne chargé de sable
def camion():
    global RP, LP, JANTE, HW_
    RP, LP, HW_ = .50, .30, 1.15; JANTE = dict(n=8, double=False, larg=2., tordu=0., toutchemin=True); AV, AR = 2.95, -2.05
    c = tranches("Cabine", [(2.02, .95, 2.78, 1.16, .05, .10, .93), (2.10, .75, 2.86, 1.20, .06, .12, .93), (2.60, .62, 2.90, 1.215, .06, .13, .93), (3.30, .60, 2.88, 1.215, .06, .13, .93), (3.62, .60, 2.82, 1.205, .07, .14, .92)], "peinture", 5, 40)
    etages("Nez", [(.58, 3.98, 3.40, 1.20, .13), (.70, 4.05, 3.40, 1.215, .13), (1.80, 4.05, 3.40, 1.215, .15), (1.95, 3.98, 3.40, 1.205, .16), (2.70, 3.74, 3.40, 1.15, .16), (2.80, 3.66, 3.40, 1.12, .14)], "peinture", 5, 40)
    couper(c, bosse(c, AV, .64), 40)
    for s in (1, -1):
        glace(arrondi([(2.62, 1.88), (3.62, 1.88), (3.44, 2.62), (2.62, 2.62)], .06, 4), "y", s * 1.10, s * 1.222); couper(c, [rainure(arrondi([(2.52, .72), (3.55, .72), (3.55, 1.8), (3.42, 2.70), (2.52, 2.70)], .06, 3), .014, "y", s * 1.0, s * 1.3)], 40) if s else None
        boite("aile", (AV, s * 1.17, 1.13), (1.40, .16, .05), "plastique", .02); boite("marche", (AV - .02, s * 1.13, .42), (.46, .2, .05), "alu", .01) if False else None; boite("poignee", (2.66, s * 1.226, 1.66), (.17, .02, .035), "noir", .006); boite("retro", (3.72, s * 1.42, 2.18), (.08, .20, .44), "noir", .03); boite("glace", (3.676, s * 1.42, 2.18), (.008, .16, .38), "optique", 0); barre("bras", [(3.55, s * 1.15, 2.45), (3.72, s * 1.40, 2.42)], .018, "noir", 6)
        boite("phare", (4.05, s * .88, .98), (.08, .36, .20), "optique", .04); boite("ampoule", (4.085, s * .88, .98), (.03, .25, .12), "feu_blanc", .02); boite("clig", (4.0, s * 1.12, .98), (.10, .09, .18), "clignotant", .015); boite("feu", (-4.42, s * .95, .82), (.05, .34, .14), "feu_rouge", .01); boite("longeron", (-.9, s * .40, .80), (6.2, .10, .24), "caisse_bas", .01); boite("reservoir", (.95, s * .92, .72), (.95, .50, .50), "alu" if s > 0 else "plastique", .10)
        boite("ridelle", (-1.25, s * 1.215, 1.72), (6.25, .06, 1.12), "rouille", .01); [boite("raidisseur", (-4.1 + i * .95, s * 1.262, 1.68), (.10, .06, 1.10), "rouille", .01) for i in range(7)]; boite("lisse", (-1.25, s * 1.245, 2.30), (6.3, .11, .09), "rouille", .015); [boite("bavette", (x, s * .98, .52), (.02, .42, .50), "caisse_bas", 0) for x in (-3.95,)]
        for i in range(12): boite("bande", (-4.2 + i * .52, s * 1.297, 1.17), (.26, .006, .05), "rouge" if i % 2 else "blanc", 0)
    boite("plancher", (-1.25, 0, 1.12), (6.25, 2.46, .12), "rouille", .01); boite("avant_b", (1.88, 0, 1.88), (.07, 2.46, 1.52), "rouille", .015); boite("casquette", (2.35, 0, 2.98), (.95, 2.3, .05), "rouille", .01); boite("porte_b", (-4.38, 0, 1.70), (.07, 2.46, 1.08), "rouille", .015); [boite("raid_ar", (-4.43, y, 1.70), (.05, .09, 1.0), "rouille", .01) for y in (-.8, 0, .8)]
    R = __import__("random").Random(3); nx, ny = 16, 8; h = lambda i, j: 2.10 + .62 * (sin(pi * i / nx) ** .7) * (sin(pi * j / ny) ** .8) + R.uniform(-.03, .03) * (0 < i < nx) * (0 < j < ny); objet("Sable", [(-4.33 + 6.17 * i / nx, -1.18 + 2.36 * j / ny, h(i, j)) for i in range(nx + 1) for j in range(ny + 1)], [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)], "sable", 60)
    sab = COL.objects["Sable"]
    if sum(p.normal.z for p in sab.data.polygons) < 0: sab.data.flip_normals()
    boite("parebrise", (3.835, 0, 2.27), (.03, 2.02, .72), "vitre_sombre", .01, (0, -math.atan(.24 / .75), 0)); boite("calandre", (4.045, 0, 1.42), (.04, 1.7, .50), "noir", .04); [boite("lame", (4.072, 0, 1.24 + i * .09), (.02, 1.60, .035), "chrome", .005) for i in range(5)]; texte("t", "DIEU MERCI", .20, (3.93, 0, 1.80), FACE_AV, "blanc", .004, 1.15, .004); boite("pc_av", (4.08, 0, .62), (.16, 2.42, .28), "plastique", .05); boite("pc_ar", (-4.40, 0, .62), (.08, 2.2, .12), "blanc", .01); plaque(4.168, .62, 1); plaque(-4.446, .82, -1)
    for q in (-1, 1): barre("essuie", [(3.985, q * .1, 1.93), (3.90, q * .62, 2.25)], .010, "noir", 5)
    barre("echapp", [(1.95, -1.05, .8), (1.95, -1.05, 3.05), (1.85, -1.05, 3.15)], .055, "chrome", 10); [barre("Essieu", [(cx, -.9, RP), (cx, .9, RP)], .06, "noir") for cx in (AV, AR, AR - 1.12)]; boite("Moteur", (2.9, 0, .85), (1.6, .9, .5), "caisse_bas", .03)
    quatre(AV, AR, 1.03); return dict(nom="Camion", boite=[-1.27, -4.46, .30, 1.27, 4.17, 2.95], rayon=RP, essieu=2.5, voie=1.03, demi_l=1.22, couleur="#2f6fa3", tandem=1.12, poste=[-.10, .52, -2.55], centre=.45)
# ------------------------------------------------------------------ moto-taxi (zémidjan) et son pilote
def moto():
    global RP, HW_
    RP = .31; AV, AR = .66, -.63; A = set(COL.objects)
    tour("Pneu", [(.245, -.026), (.27, -.040), (.292, -.036), (.306, -.018), (.31, 0), (.306, .018), (.292, .036), (.27, .040), (.245, .026)], (0, 0, 0), "pneu", seg=48); tour("Jante", [(.225, -.024), (.250, -.028), (.250, .028), (.225, .024)], (0, 0, 0), "chrome", seg=40); tour("Moyeu", [(.0001, -.05), (.045, -.05), (.055, -.02), (.055, .02), (.045, .05), (.0001, .05)], (0, 0, 0), "alu", seg=20, ferme=False); tour("Tambour", [(.06, .018), (.085, .018), (.085, .040), (.06, .044)], (0, 0, 0), "alu", seg=24)
    for i in range(18): a = 2 * pi * i / 18; s = 1 if i % 2 else -1; barre("ray", [(sin(a) * .05, s * .035, cos(a) * .05), (sin(a + .5 * s) * .235, 0, cos(a + .5 * s) * .235)], .0022, "chrome", 3)
    r = joindre([o for o in COL.objects if o not in A], "Roue_1G"); r.location = (AV, 0, RP); q = bpy.data.objects.new("Roue_3G", r.data); COL.objects.link(q); q.location = (AR, 0, RP)
    for n, x in (("Roue_2D", AV), ("Roue_4D", AR)): o = objet(n, [(0, 0, 0), (.001, 0, 0), (0, 0, .001)], [(0, 1, 2)], "noir", 0); o.location = (x, 0, RP)
    for s in (1, -1):
        barre("fourche", [(AV, s * .075, RP), (.52, s * .075, .72), (.42, s * .075, .97)], .019, "chrome", 10); barre("fourreau", [(AV, s * .075, RP - .02), (.575, s * .075, .56)], .028, "noir", 10); barre("bras", [(-.12, s * .07, .40), (AR, s * .07, RP)], .020, "noir", 8); barre("ressort", [(-.55, s * .10, .36), (-.42, s * .10, .72)], .030, "chrome", 10); [tour("spire", [(.034, i * .024), (.040, i * .024 + .006), (.034, i * .024 + .012)], (0, 0, 0), "noir", "x", 10) and None for i in range(0)]
        barre("guidon", [(.40, 0, 1.0), (.39, s * .12, 1.02), (.30, s * .28, 1.07), (.25, s * .37, 1.06)], .012, "noir", 8); barre("poignee", [(.29, s * .285, 1.07), (.245, s * .385, 1.058)], .018, "caisse_bas", 10); barre("levier", [(.33, s * .24, 1.075), (.345, s * .37, 1.05)], .006, "chrome", 5); barre("tige", [(.33, s * .24, 1.07), (.37, s * .30, 1.24)], .005, "noir", 5); boite("retro", (.37, s * .325, 1.265), (.02, .125, .078), "noir", .018); boite("glace", (.358, s * .325, 1.265), (.004, .105, .06), "optique", .002)
        boite("clig_av", (.47, s * .16, .93), (.05, .06, .045), "clignotant", .015); boite("clig_ar", (-.86, s * .14, .78), (.05, .06, .045), "clignotant", .015); barre("reposepied", [(.02, s * .06, .30), (.02, s * .22, .30)], .013, "noir", 7); barre("porte", [(-.55, s * .10, .84), (-.98, s * .10, .88), (-1.0, 0, .88)], .010, "chrome", 6); boite("flanc", (-.24, s * .115, .64), (.30, .03, .20), "peinture", .03)
    tranches("Reservoir", [(-.10, .72, .80, .07, .03, .03, .8), (.0, .69, .87, .115, .04, .05, .75), (.18, .68, .93, .15, .05, .06, .7), (.34, .72, .91, .13, .05, .06, .7), (.43, .78, .86, .06, .03, .03, .8)], "peinture", 4, 50); tranches("Selle", [(-.98, .85, .90, .08, .02, .02, .9), (-.90, .82, .92, .13, .03, .03, .9), (-.50, .79, .885, .135, .03, .03, .9), (-.15, .765, .84, .115, .03, .03, .9), (-.02, .77, .83, .07, .02, .02, .9)], "noir", 4, 50)
    boite("Moteur", (.06, 0, .42), (.30, .20, .22), "alu", .04); [boite("ailette", (.14, 0, .53 + i * .022), (.17, .17, .010), "noir", .003) for i in range(7)]; barre("cadre", [(.42, 0, .92), (.24, 0, .62), (.20, 0, .30), (-.10, 0, .27)], .020, "noir", 8); barre("cadre2", [(.40, 0, .80), (-.10, 0, .72), (-.90, 0, .82)], .020, "noir", 8); barre("echap", [(.20, -.05, .52), (.30, -.10, .40), (.20, -.13, .27), (-.20, -.14, .27), (-.45, -.15, .31)], .020, "chrome", 10); barre("silencieux", [(-.42, -.15, .30), (-.50, -.15, .315), (-1.0, -.155, .40)], .043, "chrome", 14)
    A2 = [(AR + .355 * cos(t), .355 * sin(t) + RP) for t in [radians(a) for a in range(20, 165, 12)]]; barre("garde_ar", [(x, 0, z) for x, z in A2], .045, "chrome", 8); barre("garde_av", [(AV + .345 * cos(t), 0, .345 * sin(t) + RP) for t in [radians(a) for a in range(35, 175, 12)]], .042, "peinture", 8)
    tour("Phare", [(.0001, .06), (.07, .06), (.085, .05), (.088, 0), (.06, -.07), (.0001, -.09)], (0, 0, 0), "noir", "x", 24, ferme=False).location = (.52, 0, .93); tour("Optique", [(.0001, .075), (.05, .070), (.076, .058), (.0001, .055)], (0, 0, 0), "feu_blanc", "x", 24, ferme=False).location = (.52, 0, .93); boite("compteurs", (.42, 0, 1.06), (.05, .20, .08), "noir", .02, (0, -.5, 0)); boite("stop", (-.965, 0, .80), (.05, .13, .07), "feu_rouge", .015); boite("num", (-.985, 0, .66), (.008, .19, .13), "numero", .002); texte("t", "TG 77", .055, (-.990, 0, .66), FACE_AR, "encre", .001); boite("chaine", (-.32, .085, .345), (.58, .016, .05), "caisse_bas", .01)
    C = np.load(os.path.join(ICI, "cavaliers.npz")); W, F, K, t = (C["pilote_" + k] for k in "vfct"); k = np.round(K[F][:, :, 3] * 8).astype(int); k = np.sort(k, 1)[:, 1]; T = []
    for n, m in ((0, "peau"), (1, "polo"), (3, "jean"), (4, "encre"), (5, "encre")):
        f = F[k == n]
        if len(f): u, inv = np.unique(f, return_inverse=True); T.append(objet("p", [(float(v[1]), -float(v[0]), float(v[2])) for v in W[u]], inv.reshape(-1, 3).tolist(), m, 60))
    x, z = float(t[1]), float(t[2]); A3 = set(COL.objects); tour("Casque", [(.0001, .165)] + [(.152 * cos(a), .165 * sin(a)) for a in [radians(q) for q in range(75, -31, -15)]] + [(.12, -.10)], (0, 0, 0), "casque", "z", 28, 60, False); o = COL.objects["Casque"]
    P = [(.0001, .165)] + [(.152 * cos(radians(q)), .165 * sin(radians(q))) for q in range(75, -31, -15)] + [(.125, -.10)]; o.data.vertices.foreach_set("co", [c for i in range(28) for r_, h_ in P for c in (x - .015 + r_ * 1.08 * cos(2 * pi * i / 28), r_ * sin(2 * pi * i / 28), z + .035 + h_)]); o.data.update(); normales(o); T.append(o); T.append(boite("Visiere", (x + .115, 0, z + .03), (.09, .21, .085), "ombre_visiere", .035))
    joindre(T, "Pilote"); return dict(nom="Moto-taxi", boite=[-.40, -1.0, .24, .40, 1.0, 1.25], rayon=RP, essieu=.645, voie=0., demi_l=.32, couleur="#a3161c", penche=1, poste=[.0, 0, 0])
def sortir(cle):
    global COL, V
    vider(); V = {}; MATS.clear(); materiaux(); extra(); COL = bpy.data.collections.new(cle); bpy.context.scene.collection.children.link(COL); f = {"taxi": taxi, "bus": bus, "camion": camion, "moto": moto}[cle](); bpy.context.view_layer.update()
    T = Matrix.Rotation(pi / 2, 4, "Z"); G = [o for o in COL.objects if o.type == "MESH" and not o.name.startswith(("Roue", "Pilote"))]; c = joindre(G, "Caisse_g"); c.data.transform(T); R = []
    for o in [o for o in COL.objects if o.name.startswith(("Roue", "Pilote"))]:
        M = o.matrix_world.copy(); d = M.translation.copy(); M.translation = (0, 0, 0); me = o.data.copy(); me.transform(T @ M); n = bpy.data.objects.new(o.name + "_g", me); n.location = T @ d; COL.objects.link(n); R.append(n)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [c] + R: o.select_set(True)
    # le dessin se fait après coup : normales lissées par angle, comme les voitures
    s = sys.argv[2]; bpy.ops.export_scene.gltf(filepath=s, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_animations=False, export_texcoords=False)
    f["cle"] = cle; f["faces"] = len(c.data.polygons); print("FICHE " + json.dumps(f, ensure_ascii=False))
if __name__ == "__main__": sortir(sys.argv[1])
