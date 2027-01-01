# Suite de lome.py : bâtiments demandés, modelés d'après les photos de la vidéo du 31 décembre 2026 (CEET, Yas Togo, Cours Lumière). Noms peints en lettres simples, aucun logo copié.
def lettres(m, t, x, z, h, y, c, k="uni"): # texte peint sur une façade tournée vers -y, centré en x, posé sur z
    cu = bpy.data.curves.new("t", "FONT"); cu.body = t; cu.size = h * 1.38; cu.align_x = "CENTER"; cu.resolution_u = 2; cu.offset = h * .035; o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    for p in me.polygons:
        P = [(x + me.vertices[i].co.x, y - .03, z + me.vertices[i].co.y) for i in p.vertices]; s = sum(a[0] * b[2] - b[0] * a[2] for a, b in zip(P, P[1:] + P[:1])); m.f(P if s > 0 else P[::-1], c, k)
def joints(m, x0, x1, z0, z1, y, dx, dz, c="#8b8d8c", ep=.05): # plaques de béton : joints creux
    for i in range(1, int((x1 - x0) / dx + .5)): x = x0 + i * dx; m.f([(x - ep / 2, y - .012, z0), (x + ep / 2, y - .012, z0), (x + ep / 2, y - .012, z1), (x - ep / 2, y - .012, z1)], c)
    for i in range(1, int((z1 - z0) / dz + .5)): z = z0 + i * dz; m.f([(x0, y - .012, z - ep / 2), (x1, y - .012, z - ep / 2), (x1, y - .012, z + ep / 2), (x0, y - .012, z + ep / 2)], c)
def persiennes(m, x0, x1, z0, z1, y, c="#a7a9a8"): # grille de ventilation à lames
    m.f([(x0, y - .02, z0), (x1, y - .02, z0), (x1, y - .02, z1), (x0, y - .02, z1)], "#2c2f31")
    for i in range(int((z1 - z0) / .42)): z = z0 + .1 + i * .42; m.f([(x0, y - .22, z), (x1, y - .22, z), (x1, y - .04, z + .24), (x0, y - .04, z + .24)], c)
def mat_radio(m, x, y, z, h): # pylône rouge et blanc à treillis
    for i in range(int(h / 3)):
        a, b = z + i * 3, z + i * 3 + 3; c = "#c2412d" if i % 2 else "#e8e6e0"
        for u, v in ((-.5, -.4), (.5, -.4), (0, .5)): m.tube([(x + u, y + v, a), (x + u, y + v, b)], .07, c, n=3, bouts=False)
        for (u, v), (p, q) in (((-.5, -.4), (.5, -.4)), ((.5, -.4), (0, .5)), ((0, .5), (-.5, -.4))): m.tube([(x + u, y + v, a), (x + p, y + q, b)], .035, c, n=3, bouts=False)
    m.tube([(x, y, z + int(h / 3) * 3), (x, y, z + h + 2)], .05, "#e8e6e0", n=4); m.boite((x - .12, y - .12, z + h + 2), (x + .12, y + .12, z + h + 2.3), "#ff3020", "lumiere")
def faces(m, x0, x1, y0, y1): # repère de chacun des côtés : droite, arrière, gauche (la façade est à part)
    for T_, l in ((Matrix.Translation((x1, (y0 + y1) / 2, 0)) @ Matrix.Rotation(pi / 2, 4, "Z"), y1 - y0), (Matrix.Translation(((x0 + x1) / 2, y1, 0)) @ Matrix.Rotation(pi, 4, "Z"), x1 - x0), (Matrix.Translation((x0, (y0 + y1) / 2, 0)) @ Matrix.Rotation(-pi / 2, 4, "Z"), y1 - y0)): m.T = T_; yield l / 2
    m.T = Matrix()

@lieu
def ceet_siege(): # siège de la CEET : gros bloc de plaques de béton gris en porte-à-faux, grilles à lames, mur incliné, claustras, deux pylônes
    m = Place(); g, g2 = "#cbcdca", "#b4b6b3"; H = 14.4; v_ = lambda a, b: (a, b, .5, 3.5, "v")
    m.boite((-4, 2, 4.1), (19, 17, 6.2), g2, "beton"); murs4(m, -4, 19, 2, 17, 0, 4.1, g2, "#ece9e0", F=[(2.4, 5.6, 0, 2.8, "p")] + [v_(9 + k * 3.5, 11.6 + k * 3.5) for k in range(4)], D=[v_(1.5, 4.5), v_(6, 8.6)], G=[v_(8, 12)], kext="beton", cadre="#8c8f90"); dedans_siege(m); m.boite((-6, 0, 6.2), (20, 18, H), g, "beton"); m.boite((-6.2, -.2, H), (20.2, 18.2, H + .5), "#cfd0cd", "beton"); joints(m, -6, 20, 6.2, H, 0, 2.6, 1.37)
    persiennes(m, 4.6, 19.6, 6.5, 8.6, -.02); persiennes(m, -3.4, 3.2, 3.1, 5.6, 2)
    for i, l in enumerate(faces(m, -6, 20, 0, 18)): joints(m, -l, l, 6.2, H, 0, 2.6, 1.37); persiennes(m, -l + 1, l - 1, 8.9 if i != 1 else 7, 10.9 if i != 1 else 9, 0)
    # panneau carré à l'angle, comme sur la photo
    m.boite((-5.4, -.5, 10), (-1.4, -.02, 14), "#e39a2c"); m.boite((-5.2, -.56, 10.2), (-1.6, -.4, 13.8), "#f7f6f1"); lettres(m, "CEET", -3.4, 11.5, 1.05, -.57, "#d8232a"); m.boite((-4.9, -.6, 10.75), (-1.9, -.55, 10.95), "#f2c400"); m.boite((-4.9, -.6, 13.05), (-1.9, -.55, 13.25), "#f2c400")
    # aile basse blanche : claustras et bandeau de fenêtres à poteaux
    m.boite((-22, 6, 0), (-6, 17, 9.6), "#dcd8cc", "mur0"); m.boite((-22.3, 5.2, 9.6), (-6, 17.3, 10.1), "#c4c0b4", "beton")
    for i in range(14): m.boite((-14.6 + i * .62, 5.6, 4.9), (-14.35 + i * .62, 6, 8.9), "#e9e6dc")
    m.f([(-14.8, 5.97, 5), (-6.1, 5.97, 5), (-6.1, 5.97, 8.8), (-14.8, 5.97, 8.8)], "#26363f", "vitre"); m.boite((-15, 5.5, 4.6), (-6, 6, 4.9), "#c4c0b4"); rangs(m, -15, -6, 3, 6, (1.2,), 1.7, 1.9)
    m.f([(-21.4, 5.97, 1), (-15.6, 5.97, 1), (-15.6, 5.97, 9), (-21.4, 5.97, 9)], "#4a4a45")
    for i in range(11): z = 1 + i * .74; m.boite((-21.4, 5.86, z), (-15.6, 5.97, z + .2), "#e3dfd3")
    for i in range(9): x = -21.4 + i * .71; m.boite((x, 5.86, 1), (x + .16, 5.97, 9), "#e3dfd3")
    for i, l in enumerate(faces(m, -22, -6, 6, 17)): i and rangs(m, -l, l, 4, 0, (1.3, 5.2), 1.7, 1.8)
    # grand mur de clôture incliné en béton clair, portail
    for x0, x1, z0, z1 in ((-22, -9.5, 2.6, 2.6), (-3.5, 9, 3.4, 4.9), (9, 20.5, 4.9, 4.9)):
        a, b = [(x0, -6, 0), (x1, -6, 0), (x1, -6, z1), (x0, -6, z0)], [(x0, -5.6, 0), (x1, -5.6, 0), (x1, -5.6, z1), (x0, -5.6, z0)]; m.f(a, "#c9c1ac", "beton"); m.f(b[::-1], "#c9c1ac", "beton"); m.f([a[3], a[2], b[2], b[3]], "#a59d8a"); m.f([a[1], b[1], b[2], a[2]], "#c9c1ac", "beton"); m.f([b[0], a[0], a[3], b[3]], "#c9c1ac", "beton")
        for i in range(1, int((x1 - x0) / 3)): x = x0 + i * 3; m.f([(x - .03, -6.015, 0), (x + .03, -6.015, 0), (x + .03, -6.015, min(z0, z1)), (x - .03, -6.015, min(z0, z1))], "#9a927f")
    m.boite((-9.5, -6.2, 0), (-8.6, -5.3, 3.4), "#e6e3d8", "beton"); m.boite((-4.4, -6.2, 0), (-3.5, -5.3, 3.4), "#e6e3d8", "beton"); m.boite((-8.6, -5.8, .1), (-7.6, -5.7, 2.3), "#5a6468", "tole2"); m.boite((-5.4, -5.8, .1), (-4.4, -5.7, 2.3), "#5a6468", "tole2")
    mat_radio(m, 1.5, 12, H, 17); mat_radio(m, 8.5, 14, H, 20); m.boite((12, 8, H + .5), (17, 13, H + 2.6), g2, "beton"); drapeau(m, -12.5, -3.5, 9)
    m.boite((9.6, -6.12, 2.7), (20, -6.02, 4.4), "#f7f6f1"); m.ens = (14.8, -6.18, 2.85, 9.6, 1.4); return m
@lieu
def ceet_agence(): # agence CEET : mur blanc, gros pilier au panneau cerclé d'orange, cour pavée, bâtiment blanc à un étage
    m = Place(); b = "#eeeae0"; m.boite((-11, 1, 3.55), (11, 10, 7.4), b, "mur0"); v_ = lambda a, l=1.9: (a, a + l, 1.1, 2.8, "v"); murs4(m, -11, 11, 1, 10, 0, 3.55, b, "#f1ece0", F=[v_(.8), v_(4), v_(7.2), (10.4, 14, 0, 2.8, "p"), v_(15.4, 2), v_(18.6, 2)], D=[v_(1), v_(5)], A=[v_(3), v_(8), v_(14)], G=[v_(5)], cadre="#4a5258"); dedans_ceet(m); m.boite((-11.3, .6, 7.4), (11.3, 10.3, 7.9), "#d9d4c6", "beton"); m.boite((-11, .3, 3.55), (11, 1, 3.75), "#d9d4c6"); [m.boite(p, q, "#c98a3c", "mur0") for p, q in (((-11.13, .84, 0), (-.62, .9, .7)), ((3.02, .84, 0), (11.13, .9, .7)), ((-11.13, 10.1, 0), (11.13, 10.16, .7)), ((-11.17, .84, 0), (-11.1, 10.16, .7)), ((11.1, .84, 0), (11.17, 10.16, .7)))]
    rangs(m, -11, -1, 3, 1, (4.7,), 1.9, 1.7, cadre="#4a5258"); rangs(m, 3.4, 11, 2, 1, (4.7,), 2, 1.7, cadre="#4a5258"); porte_(m, -.5, 1.2, 1.3, 2.7, 1.2, "#e07a24"); porte_(m, 2.9, 1.2, 1.85, 2.7, 1.2, "#e07a24"); m.boite((-1.2, -1, 3), (3.8, 1, 3.3), "#e07a24")
    for i in range(3): m.boite((-.9 + i * 1.75, .8, 4.4), (-.7 + i * 1.75, 1, 7.4), "#e07a24")
    for l in faces(m, -11, 11, 1, 10): rangs(m, -l, l, 3, 0, (4.7,), 1.4, 1.4, cadre="#4a5258")
    m.f([(-11.5, -7, .03), (11.5, -7, .03), (11.5, 1, .03), (-11.5, 1, .03)], "#a88a72", "galets")
    for x0, x1 in ((-12, -8.4), (4, 12)): m.boite((x0, -8, 0), (x1, -7.6, 2.7), b, "mur0"); m.boite((x0, -8.05, 0), (x1, -7.55, .45), "#c98a3c", "mur0"); m.boite((x0 - .05, -8.1, 2.7), (x1 + .05, -7.5, 2.85), "#d9d4c6")
    m.boite((-7.2, -8.3, 0), (-4, -7.3, 3.2), b, "mur0"); m.boite((-7.25, -8.35, 0), (-3.95, -7.25, .5), "#c98a3c", "mur0") # pilier
    P = [(-7.7, 3.2), (-3.5, 3.2), (-3.5, 6.1)] + [(-5.6 + 2.1 * cos(a), 6.1 + .55 * sin(a)) for a in (.5, 1.1, 1.57, 2.04, 2.64)] + [(-7.7, 6.1)]
    for y, c, q in ((-8.45, "#d9762a", 0), (-8.5, "#f7f6f1", .16)): C = [(x + (q if x < -5.6 else -q if x > -5.6 else 0), z + (q if z < 4 else -q)) for x, z in P]; m.f([(x, y, z) for x, z in C], c)
    m.f([(x, -7.15, z) for x, z in P][::-1], "#d9762a"); [m.f([(P[i][0], -8.45, P[i][1]), (P[i][0], -7.15, P[i][1]), (P[(i + 1) % len(P)][0], -7.15, P[(i + 1) % len(P)][1]), (P[(i + 1) % len(P)][0], -8.45, P[(i + 1) % len(P)][1])], "#d9762a") for i in range(len(P))]
    lettres(m, "CEET", -5.6, 5.15, .85, -8.51, "#d8232a"); m.boite((-6.9, -8.54, 4.85), (-4.3, -8.5, 4.95), "#f2c400")
    for x in (3.4, -8.4): m.boite((x, -8.1, 0), (x + .6, -7.5, 3.1), b, "mur0")
    m.boite((1.2, -7.85, .1), (3.4, -7.75, 2.5), "#b98f4e", "tole2"); citerne(m, 7, 7, 7.9); m.ens = (-5.6, -8.58, 3.45, 3.7, 1.25); return m
@lieu
def yas_agence(): # agence Yas : trois niveaux blancs et orangés à l'angle arrondi, bas jaune et portes bleues, grands panneaux sur le toit
    m = Place(); J, O, B, W_ = "#f6bd12", "#f0a030", "#12357f", "#f2efe8"
    def plan(d): # contour élargi de d, coin avant droit arrondi
        r = 4.2 + d; return [(-11.5 - d, -d), (7.3, -d)] + [(7.3 + r * sin(a), 4.2 - r * cos(a)) for a in (.39, .79, 1.18)] + [(11.5 + d, 4.2), (11.5 + d, 12 + d), (-11.5 - d, 12 + d)]
    def bande(d, z0, z1, c, k="mur0", dessus=None): m.prisme(plan(d), z0, z1, c, k, dessus=dessus); m.f([(*p, z0) for p in plan(d)][::-1], c)
    Q = plan(0); v_ = lambda a, b, z=.9: (a, b, z, 3.2, "v"); w_ = dict(cadre="#e9ecef", verre="#2f6f78"); m.paroi(Q[0], Q[1], 0, 4, J, "#f7e3a0", [v_(.5, 3.1), (3.7, 7.3, 0, 3.2, "p"), v_(7.9, 11.5), (12.1, 15.3, 0, 3.2, "p"), v_(15.9, 18.6)], **w_)
    for p, q in zip(Q[1:5], Q[2:6]): m.paroi(p, q, 0, 4, J, "#f7e3a0", [v_(.15, math.dist(p, q) - .15)], **w_)
    m.paroi(Q[5], (11.5, 12), 0, 4, J, "#f7e3a0", [v_(.4, 6.3, .3)], **w_); m.paroi((11.5, 12), (-11.5, 12), 0, 4, J, "#f4f1ea", [v_(3, 6), v_(14, 18)], **w_); m.paroi((-11.5, 12), (-11.5, 0), 0, 4, J, "#f4f1ea", **w_); dedans_yas(m); bande(.55, 3.9, 5, O); bande(.1, 5, 13.2, O); bande(.45, 5, 5.9, W_); bande(.45, 7.6, 9.3, W_); bande(.45, 11, 13.6, W_, dessus="#b9b4a8")
    [m.boite((a, -.19, 0), (b, -.11, .5), B) for a, b in ((-11.6, -7.95), (-4.05, .45), (3.95, 7.3))]
    for x, l, p in ((-11, 2.6, 0), (-7.8, 3.6, 1), (-3.6, 3.6, 0), (.6, 3.2, 1), (4.4, 2.7, 0)): [m.boite(a, b, B) for a, b in (((x - .15, -.18, .4), (x, -.11, 3.4)), ((x + l, -.18, .4), (x + l + .15, -.11, 3.4)), ((x - .15, -.18, 3.2), (x + l + .15, -.11, 3.4)))]; p and (porte_(m, x + .08, .15, 1.35, 3.0, 1.2, B), porte_(m, x + l - .08, .15, 1.8, 3.0, 1.2, B))
    for z in (6.05, 9.45):
        for x in (-10.8, -6.9, -3, .9): m.baie(x, z, 3, 1.4, -.1, "#dfe5e6", 3, verre="#2f6f78")
        m.baie(4.8, z, 2.2, 1.4, -.1, "#dfe5e6", 2, verre="#2f6f78")
        for x in (-11.2, -7.35, -3.45, .45, 4.35): m.boite((x - .16, -.42, z - .2), (x + .2, -.1, z + 1.6), O, "mur0")
        for a0, a1 in ((.06, .36), (.43, .75), (.82, 1.14), (1.21, 1.51)): r = 4.36; P = [(7.3 + r * sin(a), 4.2 - r * cos(a)) for a in (a0, a1)]; m.f([(*P[0], z), (*P[1], z), (*P[1], z + 1.4), (*P[0], z + 1.4)], "#2f6f78", "vitre")
    for i, l in enumerate(faces(m, -11.6, 11.6, -.1, 12.1)):
        for z in (6.05, 9.45): rangs(m, -l + (4.6 if i == 0 else .4), l - .4, 2 if i != 1 else 5, 0, (z,), 2.4, 1.3, c="#2f6f78")
    # bandeaux bleus au-dessus des portes, nom en lettres simples
    for x, l in ((-7.4, 5.2), (3, 4.4)): m.boite((x - l / 2, -.75, 3.75), (x + l / 2, -.5, 5.1), B); lettres(m, "yas", x, 4.05, .8, -.76, "#ffd21f")
    m.boite((-1.9, -.62, 11.7), (6.2, -.4, 13.3), J); lettres(m, "yas TOGO", 2.1, 12.05, .95, -.63, B)
    for x0, x1, y, c, t, ct in ((-8.5, 1.5, 2.2, "#ffcf1c", "yas", B), (4.5, 10.5, 4, B, "yas", "#ffd21f")): # panneaux du toit sur leur charpente
        m.boite((x0, y, 14.7), (x1, y + .25, 18), c); m.boite((x0 - .1, y - .05, 14.6), (x1 + .1, y + .3, 14.75), "#5a5e62"); lettres(m, t, (x0 + x1) / 2, 15.6, 1.7, y - .02, ct); n = 4
        for i in range(n): x = x0 + .4 + (x1 - x0 - .8) * i / (n - 1); m.tube([(x, y + .4, 13.6), (x, y + .4, 18)], .06, "#5a5e62", n=4); m.tube([(x, y + 2.2, 13.6), (x, y + .4, 16.6)], .05, "#5a5e62", n=4)
    citerne(m, -6, 8.5, 13.6); m.f([(-12, -4, .03), (12, -4, .03), (12, 0, .03), (-12, 0, .03)], "#b7a48c", "galets"); m.ens = (-2.3, -.78, 3.85, 4.8, 1.15); return m
def cours_(n): # lycée Cours Lumière : portique gris sombre, façade de verre bleu, tour ronde vitrée, ailes beiges à piliers, nom rouge sur le toit
    m = Place(); H = 1 + 3.5 * n; b, g, v, v2 = "#d6c5a6", "#8d9196", "#3f86d6", "#62a6ea"
    m.boite((-17, 0, 4.4), (17, 15, H), b, "mur0"); v_ = lambda a, l=2.3: (a, a + l, 1.5, 3.3, "v"); w_ = dict(cadre="#e2dccd", verre="#25405e"); C_ = "#ece3cf"
    m.paroi((-17, 0), (-5.3, 0), 0, 4.4, b, C_, [v_(4.7, 5.3)], **w_); m.paroi((5.2, 0), (17, 0), 0, 4.4, b, C_, [v_(1.4), v_(5), v_(8.8)], **w_); m.paroi((17, 0), (17, 15), 0, 4.4, b, C_, [v_(1.6, 2.6), v_(9.5, 3)], **w_); m.paroi((17, 15), (-17, 15), 0, 4.4, b, C_, [v_(k, 2.6) for k in (1.5, 5.5, 13, 17, 24, 28.5)], **w_); m.paroi((-17, 15), (-17, 0), 0, 4.4, b, C_, [(6.8, 8.6, 1.2, 3.2, "v")], **w_); dedans_cours(m); m.boite((-17.2, -.2, H), (17.2, 15.2, H + .9), "#777b7f", "beton")
    # portique : deux montants et une poutre qui dépassent du toit
    m.boite((-17.6, -1.6, 4.4), (-15.7, 5, H + 3.4), g, "beton"); m.boite((-6.9, -1.6, 4.4), (-5.3, 3, H + 3.4), g, "beton"); [m.boite(p, q, g, "beton") for p, q in (((-17.6, -1.6, 0), (-15.7, -.13, 4.4)), ((-17.6, -.13, 0), (-17.13, 5, 4.4)), ((-6.9, -1.6, 0), (-5.3, -.13, 4.4)))]; [m.bloc((x, -1.6, 0), (X, 0, 4.4)) for x, X in ((-17.6, -15.7), (-6.9, -5.3))]; m.boite((-17.6, -1.6, H + 1.6), (-5.3, 5, H + 3.4), g, "beton"); joints(m, -17.6, -15.7, 0, H + 3.4, -1.6, 3, 1.75, "#63676b"); joints(m, -6.9, -5.3, 0, H + 3.4, -1.6, 3, 1.75, "#63676b"); joints(m, -15.7, -6.9, H + 1.6, H + 3.4, -1.6, 1.5, 3, "#63676b")
    m.boite((-15.7, -.9, 0), (-12.4, 0, H + 1.6), b, "mur0"); m.boite((-12.4, -1.1, 3.9), (-6.9, 0, H + 1.6), "#1d3d66")
    for i in range(n): # verre bleu par panneaux, fenêtres de la bande beige
        z = 1 + 3.5 * i; i and [m.f([(-12.4 + j * 1.1 + .04, -1.13, z + q * 1.75 + .05), (-11.3 + j * 1.1 - .04, -1.13, z + q * 1.75 + .05), (-11.3 + j * 1.1 - .04, -1.13, z + q * 1.75 + 1.7), (-12.4 + j * 1.1 + .04, -1.13, z + q * 1.75 + 1.7)], v if (i * 3 + j + q) % 4 else v2, "vitre") for j in range(5) for q in (0, 1)]
        vit(m, -15.2, z + .9, 2.3, 1.7, -.9, "#25405e", "#a9b0b6"); m.boite((-15.7, -1.15, z + 3), (-12.4, -.9, z + 3.3), g)
        for x in (6.4, 10.2, 14): i and vit(m, x, z + .9, 2.3, 1.7, 0, "#25405e", "#a9b0b6"); m.boite((x - .3, -.35, z + 2.8), (x + 2.6, 0, z + 3), "#a99a7f")
    for x in (5, 9, 12.8, 16.5): m.boite((x, -1.1, 0), (x + 1, 0, H + 1.6), g, "beton"); joints(m, x, x + 1, 0, H + 1.6, -1.1, 3, 1.75, "#63676b")
    r = 5.2; N = 14; A = [pi + pi * i / N for i in range(N + 1)]; Q = [(r * cos(a), .6 + r * sin(a)) for a in A] # tour ronde
    for i in range(N):
        p, q = Q[i], Q[i + 1]; ou = abs(p[0] + q[0]) < 3.2; m.paroi(p, q, 2.9 if ou else 0, 4.4, "#3a3f46", C_, [] if ou or i in (0, N - 1) else [(.12, math.dist(p, q) - .12, .9, 3.1, "v")], ep=.14, **w_); m.f([(*p, H + .4), (*q, H + .4), (*q, H + 2.2), (*p, H + 2.2)], g, "beton"); m.f([(*p, H + 2.2), (*q, H + 2.2), (0, .6, H + 2.2)], "#777b7f")
        for k in range(2 * (n - 1)): z = 4.1 + k * (H - 3.9) / (2 * n - 2); m.f([(*p, z), (*q, z), (*q, z + (H - 3.9) / (2 * n - 2)), (*p, z + (H - 3.9) / (2 * n - 2))], v if (i * 2 + k * 3) % 5 else v2, "vitre")
        m.tube([(p[0] * 1.006, p[1] - .02, 3.9), (p[0] * 1.006, p[1] - .02, H + .4)], .055, "#1a3558", n=3, bouts=False)
    for k in range(n): z = 3.95 + k * (H - 3.6) / (n - 1); z < H + .3 and m.tube([(x * 1.008, y - .03, z) for x, y in Q], .06, "#1a3558", n=3, bouts=False)
    m.boite((-3.4, -7, 3.2), (3.4, -4, 3.6), g, "beton"); [m.tube([(x, -6.6, 0), (x, -6.6, 3.2)], .14, "#d8d8d4", n=8) for x in (-3, 3)]
    for i, l in enumerate(faces(m, -17, 17, 0, 15)): # côtés et arrière : grille régulière de fenêtres
        rangs(m, -l + .6, l - .6, 4 if i != 1 else 8, 0, [1.9 + 3.5 * k for k in range(1, n)], 2 if i != 1 else 2.4, 1.6, c="#25405e", cadre="#e2dccd"); m.boite((-l - .1, -.3, 0), (-l + .9, 0, H + .9), g, "beton"); m.boite((l - .9, -.3, 0), (l + .1, 0, H + .9), g, "beton")
        if i == 1: m.boite((-8.5, -.5, H + 1), (3.5, -.2, H + 2.9), "#f4f1ea"); lettres(m, "Cours Lumière", -2.5, H + 1.5, 1.05, -.51, "#c8202e")
    m.boite((6, 4, H + .9), (13, 11, H + 3.6), b, "mur0"); citerne(m, -10, 11, H + .9); m.boite((5.4, -1.35, H + 1.7), (17.2, -1.1, H + 3.7), "#f4f1ea"); lettres(m, "Cours Lumière", 11.3, H + 2.25, 1.08, -1.36, "#c8202e"); [m.tube([(x, -1.1, H + 2.6), (x, 1.5, H + .9)], .06, "#5a5e62", n=4) for x in (6, 11, 16.8)]
    # clôture de tôle rayée, portail, plots orange et blancs
    for x0, x1 in ((-18, -4), (4, 18)):
        m.boite((x0, -10, 0), (x1, -9.8, .5), "#8d8579", "beton"); k = int((x1 - x0) / .5)
        for i in range(k): x = x0 + i * .5; m.boite((x + .05, -9.95, .5), (x + .36, -9.88, 2.5), "#5e554e" if i % 2 else "#7a7068")
        for i in range(5): x = x0 + .8 + i * (x1 - x0 - 1.8) / 4; m.boite((x - .7, -11.6, 0), (x + .7, -10.8, .95), ("#ea7a2c", "#e9e6de")[i % 2], "beton")
    for x in (-4.4, 4): m.boite((x, -10.2, 0), (x + .5, -9.6, 3.2), "#e9e6de", "mur0")
    m.boite((-4.4, -10.25, 3.2), (4.5, -9.55, 4.7), "#c8202e"); drapeau(m, -9, -6.5, 8); drapeau(m, 9, -6.5, 8); m.ens = (0, -10.32, 3.35, 8.4, 1.2); return m
LIEUX["cours_lumiere"] = lambda: cours_(7); LIEUX["cours_lumiere_2"] = lambda: cours_(4)
