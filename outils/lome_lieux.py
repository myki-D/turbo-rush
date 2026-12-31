# Suite de lome.py : les lieux importants de Lomé (monuments, services, sociétés). m.ens = (x, y, z, largeur, hauteur) : place de l'enseigne, posée par le jeu avec le vrai nom du lieu.
def vit(m, x, z, l, h, y, c="#1d3642", cadre="#dcd9d0", ap=.10): # fenêtre légère : vitre en retrait visuel, appui et linteau
    m.f([(x, y - .02, z), (x + l, y - .02, z), (x + l, y - .02, z + h), (x, y - .02, z + h)], c, "vitre"); m.boite((x - .08, y - ap, z - .1), (x + l + .08, y, z), cadre); m.boite((x - .08, y - ap, z + h), (x + l + .08, y, z + h + .1), cadre)
    if l > 1.3: m.boite((x + l / 2 - .03, y - .05, z), (x + l / 2 + .03, y, z + h), cadre)
def rangs(m, x0, x1, n, y, zs, l, h, **k): # n fenêtres régulières par étage
    p = (x1 - x0) / n
    for z in zs: [vit(m, x0 + p * (i + .5) - l / 2, z, l, h, y, **k) for i in range(n)]
def tour4(m, cx, cy, w, d, fn): # répète une façade sur les quatre côtés d'un bloc
    for a, L, P in ((0, w, d), (pi, w, d), (pi / 2, d, w), (-pi / 2, d, w)): m.T = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(a, 4, "Z"); fn(L / 2, -P / 2)
    m.T = Matrix()
def arc(m, x, z, l, h, y, c="#241a14", k="uni", n=8, prof=0): # baie en plein cintre
    P = [(x - l / 2, y - .03, z), (x + l / 2, y - .03, z)] + [(x + cos(pi * i / n) * l / 2, y - .03, z + h + sin(pi * i / n) * l / 2) for i in range(n + 1)]; m.f(P, c, k)
def toit2(m, a, b, y0, y1, z, h, c, k="tole", pignon=BLANC, deb=.5): # toit à deux pentes, faîtage le long de x
    q = (y0 + y1) / 2
    for s, (u, v) in ((1, (y0 - deb, q)), (-1, (y1 + deb, q))):
        zz = z - deb * h / (q - y0); P = [(a - deb, u, zz), (b + deb, u, zz), (b + deb, v, z + h), (a - deb, v, z + h)]; U = [(a, 0), (b, 0), (b, abs(v - u)), (a, abs(v - u))]; m.f(P if s > 0 else P[::-1], c, k, U if s > 0 else U[::-1])
    for x, s in ((a, -1), (b, 1)): P = [(x, y0, z), (x, y1, z), (x, q, z + h)]; m.f(P if s > 0 else P[::-1], pignon, "mur0")
def clot(m, x0, x1, y, c=BLANC, h=1.7, porte=3.): # mur de clôture avec portail au milieu
    for a, b in ((x0, -porte), (porte, x1)): m.boite((a, y, 0), (b, y + .2, h), c, "mur0"); m.boite((a, y - .05, h), (b, y + .25, h + .12), "#c9c3b4")
    for x in (-porte, porte): m.boite((x - .3, y - .1, 0), (x + .3, y + .3, h + .7), "#c9c3b4", "beton")
def drapeau(m, x, y, h=9):
    m.tube([(x, y, 0), (x, y, h)], [.07, .04], "#d8d8d4", n=6)
    for s in (1, -1):
        for i in range(5): P = [(x, y, h - 1.7 + i * .3), (x + 1.3, y + .15, h - 1.75 + i * .3), (x + 2.5, y, h - 1.85 + i * .3), (x + 2.5, y, h - 1.55 + i * .3), (x + 1.3, y + .15, h - 1.45 + i * .3), (x, y, h - 1.4 + i * .3)]; m.f(P[::s], ["#0b6b45", "#f4cb12"][i % 2], "toile")
        P = [(x, y - .02 * s, h - 1.1), (x + .9, y + .1 - .02 * s, h - 1.13), (x + .9, y + .1 - .02 * s, h - .23), (x, y - .02 * s, h - .2)]; m.f(P[::s], "#c8102e", "toile")
def croix(m, x, y, z, h=1.6, c="#e8e4d8", k="uni"): m.boite((x - .07, y - .07, z), (x + .07, y + .07, z + h), c, k); m.boite((x - .38 * h, y - .07, z + h * .58), (x + .38 * h, y + .07, z + h * .58 + .14), c, k)

@lieu
def cathedrale(): # Sacré-Cœur : façade claire à deux flèches, rosace, contreforts
    m = M(); b, t, r = "#e9dfc6", "#a5583c", "#7d3a2c"; m.boite((-7, -14, 0), (7, 20, 9.5), b, "mur0"); m.boite((-10.5, -8, 0), (10.5, 20, 5.6), b, "mur0")
    for s in (-1, 1): # bas-côtés, contreforts, tours
        P = [(s * 7, -8, 8), (s * 11, -8, 5.4), (s * 11, 20.4, 5.4), (s * 7, 20.4, 8)]; m.f(P if s < 0 else P[::-1], r, "tuile", [(0, 4), (0, 0), (28, 0), (28, 4)] if s < 0 else [(28, 4), (28, 0), (0, 0), (0, 4)])
        m.T = Matrix.Rotation(-s * pi / 2, 4, "Z") @ Matrix.Identity(4)
        for i in range(6): m.T = Matrix.Translation((s * 10.5, -6 + i * 4.8, 0)) @ Matrix.Rotation(s * pi / 2, 4, "Z"); arc(m, 0, 1.4, 1.1, 1.9, 0, "#2b3f55", "vitre"); m.boite((2.1, -.7, 0), (2.7, 0, 4.8), t, "brique")
        for i in range(6): m.T = Matrix.Translation((s * 7, -6 + i * 4.8, 0)) @ Matrix.Rotation(s * pi / 2, 4, "Z"); arc(m, 0, 8.05, .7, .7, 0, "#2b3f55", "vitre", 6)
        m.T = Matrix(); x = s * 7.6; m.boite((x - 2.1, -16, 0), (x + 2.1, -11.8, 17), b, "mur0")
        for z in (5.4, 11, 16.6): m.boite((x - 2.25, -16.15, z), (x + 2.25, -11.65, z + .35), t)
        for q in (-1, 1): m.boite((x + q * 2.1 - .25, -16.25, 0), (x + q * 2.1 + .25, -15.6, 17), t, "brique")
        arc(m, x, 6.6, 1.1, 2.4, -16, "#2b3f55", "vitre"); [arc(m, x + q, 12.2, .8, 2.4, -16) for q in (-.8, .8)]
        P = [(x - 2.2, -16.1), (x + 2.2, -16.1), (x + 2.2, -11.7), (x - 2.2, -11.7)]; [m.f([(*P[i], 17), (*P[(i + 1) % 4], 17), (x, -13.9, 29)], "#7f8a8c", "tole2") for i in range(4)]; croix(m, x, -13.9, 28.8, 1.5)
    toit2(m, -7, 7, -14, 20, 9.5, 5.2, r, "tuile", b) if False else None
    for s in (-1, 1): P = [(s * 7.4, -14, 9.3), (s * 7.4, 20.4, 9.3), (0, 20.4, 15), (0, -14, 15)]; m.f(P if s > 0 else P[::-1], r, "tuile", [(0, 0), (34, 0), (34, 9), (0, 9)] if s > 0 else [(0, 9), (34, 9), (34, 0), (0, 0)])
    m.f([(-7, -15, 0), (7, -15, 0), (7, -15, 10), (0, -15, 17), (-7, -15, 10)], b, "mur0"); m.f([(7, 20, 9.3), (-7, 20, 9.3), (0, 20, 15)], b, "mur0"); m.boite((-5.6, -15.1, 0), (5.6, -14, 10), b, "mur0")
    m.tube([(0, -15.02, 10.2), (0, -15.3, 10.2)], 1.9, t, n=28); m.tube([(0, -15.3, 10.2), (0, -15.36, 10.2)], 1.55, "#2b3f66", "vitre", 28)
    for i in range(8): a = i * pi / 4; m.tube([(0, -15.4, 10.2), (cos(a) * 1.5, -15.4, 10.2 + sin(a) * 1.5)], .05, b, n=4)
    for x, l, h in ((0, 2.6, 3.1), (-3.6, 1.5, 2.3), (3.6, 1.5, 2.3)): arc(m, x, 0, l + .7, h + .1, -15.12, t); arc(m, x, 0, l, h, -15.16, "#4a2a1c", "bois")
    for i in range(3): m.boite((-7 + i * .3, -18 + i * .8, i * .14), (7 - i * .3, -15, .14 + i * .14), "#b7ae9c", "pierre")
    croix(m, 0, -15, 16.8, 1.8); m.ens = (0, -15.5, 6.3, 7, .7); return m
@lieu
def independance(): # monument de l'Indépendance : grande stèle évidée d'une silhouette, bassins, allégories dorées
    m = M(); p = "#d8c6a2"; m.tube([(0, 0, 0), (0, 0, .4)], [15, 15], "#b9b2a2", "pierre", 48); m.tube([(0, 0, .4), (0, 0, .8)], [11.5, 11.3], "#cfc7b4", "pierre", 48)
    H = [(-.9, 1), (-1.05, 4.5), (-1.5, 6.2), (-1.7, 8.2), (-2.9, 10.6), (-2.5, 11.2), (-1.35, 9.6), (-.75, 9.9), (-.75, 10.9), (0, 11.5), (.75, 10.9), (.75, 9.9), (1.35, 9.6), (2.5, 11.2), (2.9, 10.6), (1.7, 8.2), (1.5, 6.2), (1.05, 4.5), (.9, 1)] # homme aux bras levés, en creux
    G_, D_ = [q for q in H if q[0] <= 0], [q for q in H if q[0] >= 0][::-1]; e = 1.1
    for s, L in ((-1, G_), (1, D_)):
        for (xa, za), (xb, zb) in zip(L[:-1], L[1:]):
            for y, o in ((-e, 1), (e, -1)):
                if zb > za: P = [(s * 4.6, y, za), (xa, y, za), (xb, y, zb), (s * 4.6, y, zb)]; m.f(P if o * s < 0 else P[::-1], p, "pierre")
            P = [(xa, -e, za), (xa, e, za), (xb, e, zb), (xb, -e, zb)]; m.f(P if s < 0 else P[::-1], "#b8a47e", "pierre")
        P = [(s * 4.6, -e, .8), (s * 4.6, e, .8), (s * 4.6, e, 14), (s * 4.6, -e, 14)]; m.f(P if s > 0 else P[::-1], p, "pierre"); m.boite((min(s * .9, s * 4.6), -e, .8), (max(s * .9, s * 4.6), e, 1), p, "pierre")
        m.boite((min(s * 4.6, s * 6.2), -e * .7, .8), (max(s * 4.6, s * 6.2), e * .7, 9.6), "#c9b48c", "pierre")
        for q in (-1, 1): # flammes dorées et lions des bassins
            m.tube([(s * 8.6, q * 5, .8), (s * 8.6, q * 5, 2.2)], [.8, .6], "#8f8874", "pierre", 12); m.boule((s * 8.6, q * 5, 2.7), (.55, .55, .8), "#cf9a2c", "dore", 10, 8); m.tube([(s * 8.6, q * 5, 3.2), (s * 8.6, q * 5, 4.1)], [.35, .02], "#cf9a2c", "dore", 8)
    m.boite((-4.6, -e, 11.5), (4.6, e, 14), p, "pierre"); m.boite((-6.4, -1.3, 14), (6.4, 1.3, 14.7), "#c2ad86", "pierre")
    for a0 in (-.55, pi - .55): # bassins courbes
        for i in range(10): a, b = a0 + i * .11, a0 + (i + 1) * .11; w = lambda r, t: (cos(t + pi / 2 + .55 - .55) * r, sin(t + pi / 2) * r); m.prisme([w(12.2, a), w(14.2, a), w(14.2, b), w(12.2, b)][::1], .4, 1.0, "#a79f8c", "pierre", dessus="#3f8f9c")
    for i in range(5): m.boite((-3, -11.3 + i * .5, .4 + i * .08), (3, -9, .48 + i * .08), "#b0a48c", "pierre")
    for x in (-10, 10): drapeau(m, x, -9.5, 10)
    m.ens = (0, -1.35, 12.2, 7, 1.); return m
@lieu
def marche(): # Grand Marché : bloc de béton à trois niveaux ouverts, étals au pied
    m = M(); c, d = "#cbbd9f", "#8f8672"; W, D = 20, 13
    for z in range(3):
        m.boite((-W, -D, 4.2 * z + 3.7), (W, D, 4.2 * z + 4.2), c, "beton"); m.boite((-W + 1.5, -D + 2.5, 4.2 * z), (W - 1.5, D - 1.5, 4.2 * z + 3.7), ["#5a4a3a", "#6b5a48", "#5a4a3a"][z], "mur0")
        for x in range(-W, W + 1, 5): m.boite((x - .35, -D, 4.2 * z), (x + .35, -D + .7, 4.2 * z + 3.7), c, "beton"); m.boite((x - .35, D - .7, 4.2 * z), (x + .35, D, 4.2 * z + 3.7), c, "beton")
        for y in range(-8, 13, 5):
            for s in (-1, 1): m.boite((s * W - .35, y - .35, 4.2 * z), (s * W + .35, y + .35, 4.2 * z + 3.7), c, "beton")
        if z:
            for i in range(40): x = -W + .5 + i; m.boite((x - .1, -D + .05, 4.2 * z), (x + .12, -D + .2, 4.2 * z + 1.05), d, "beton")
            m.boite((-W, -D, 4.2 * z + 1.05), (W, -D + .25, 4.2 * z + 1.2), c)
    R = random.Random(5)
    for z in range(3): # tissus et marchandises
        for i in range(26): x = -W + 2 + i * 1.42; h = R.uniform(1., 2.2); m.boite((x, -D + 2.2, 4.2 * z + (0 if R.random() < .6 else 1.1)), (x + 1.2, -D + 2.5, 4.2 * z + h + .8), R.choice(["#c8352c", "#e8b43a", "#2f6fb0", "#2f8a55", "#d8d2c4", "#c8612a", "#7a3f8c", "#d85a8a"]), "toile")
    m.boite((-W - .3, -D - .3, 12.6), (W + .3, D + .3, 13.6), c, "beton"); m.boite((-5, -D - .8, 0), (-3.5, -D, 14.8), "#b5563a", "carreau"); m.boite((3.5, -D - .8, 0), (5, -D, 14.8), "#b5563a", "carreau"); m.boite((-5, -D - .8, 13.6), (5, -D, 15.6), "#e4dbc6", "mur0")
    m.ens = (0, -D - .85, 14, 9, 1.2); return m
def halle_(coul): # marché de quartier : grands toits de tôle sur poteaux, étals
    m = M(); R = random.Random(9)
    for k, y in enumerate((-7, 0, 7)):
        toit2(m, -13, 13, y - 3.1, y + 3.1, 3.5, 1.5, ["#9a9488", coul, "#8a7f72"][k], "tole", "#7a705f", .3)
        for s, (u, v) in ((1, (y - 3.3, y)), (-1, (y + 3.3, y))): P = [(-13.2, u, 3.38), (13.2, u, 3.38), (13.2, v, 4.96), (-13.2, v, 4.96)]; m.f(P[::-1] if s > 0 else P, "#5b554a", "tole")
        for x in range(-13, 14, 4): [m.boite((x - .07, y + q - .07, 0), (x + .07, y + q + .07, 3.5), "#6a5a48", "bois") for q in (-3, 3)]
        for i in range(12): # tables chargées
            x = -12.4 + i * 2.1
            for q in (-1.9, 1.5): m.boite((x, y + q, .7), (x + 1.7, y + q + .9, .78), "#8a6a48", "bois"); [m.boite((x + .1 + j * .55, y + q + .15, .78), (x + .5 + j * .55, y + q + .75, .78 + R.uniform(.12, .4)), R.choice(["#c8352c", "#e8b43a", "#5f8f3a", "#d8722a", "#b9a57c", "#7a4a2a", "#d8d2c4"])) for j in range(3)]
    for x in (-3.2, 3.2): m.boite((x - .2, -11.4, 0), (x + .2, -11, 5), "#d8d2c4", "beton")
    m.boite((-3.4, -11.4, 4.2), (3.4, -11, 5.5), "#d8d2c4", "mur0"); m.ens = (0, -11.45, 4.3, 6.4, 1.05); return m
LIEUX["halle"] = lambda: halle_("#a4583c")
@lieu
def station(): # station-service : auvent, pompes, boutique, totem
    m = M(); b, r = "#eceae6", "#c8202e"; m.boite((-8.5, -7.5, 5), (8.5, 2.5, 5.9), b); m.boite((-8.55, -7.55, 5.15), (8.55, 2.55, 5.45), r); m.boite((-8.3, -7.3, 4.96), (8.3, 2.3, 5), "#f7f5ef", "lumiere")
    for x in (-5.5, 5.5):
        for y in (-4.6, -.4): m.boite((x - .25, y - .25, 0), (x + .25, y + .25, 5), "#d6d4ce")
        m.boite((x - 1.1, -6, 0), (x + 1.1, 1, .18), "#c9c4b6", "beton")
        for y in (-3.6, -1.4): m.boite((x - .45, y - .3, .18), (x + .45, y + .3, 1.95), b); m.boite((x - .46, y - .31, 1.5), (x + .46, y + .31, 1.95), r); [m.f([(x - .32, y + q * .32, 1.0), (x + .32, y + q * .32, 1.0), (x + .32, y + q * .32, 1.42), (x - .32, y + q * .32, 1.42)][::-q], "#1a2226", "vitre") for q in (-1, 1)]; [m.tube([(x + q * .47, y, 1.3), (x + q * .62, y - .1, .7), (x + q * .5, y - .05, .5)], .025, "#111111", n=4, bouts=False) for q in (-1, 1)] if False else None
    m.boite((-8, 5, 0), (8, 11, 4), b, "mur0"); m.boite((-8.2, 4.6, 3.4), (8.2, 11.1, 4.3), b); m.boite((-8.22, 4.55, 3.55), (8.22, 4.65, 3.75), r)
    for x in (-7.4, -3.4, .6): m.baie(x, .3, 3.6, 2.7, 5, "#c9ccce", 3, verre="#2a4a58")
    m.rideau(4.9, .1, 2.6, 2.9, 5, "#b8bcc0"); m.boite((-10.6, -8.4, 0), (-10.2, -7.6, 6.4), "#8f9498"); m.boite((-11.6, -8.3, 2.9), (-9.2, -7.7, 6.4), b); m.boite((-11.62, -8.32, 5.3), (-9.18, -7.68, 6.3), r)
    for i, c in enumerate(("#1f6b3a", "#1d3f8c", "#e8b41c")): m.boite((-11.3, -8.34, 3.2 + i * .65), (-9.5, -7.66, 3.65 + i * .65), c)
    m.ens = (0, -7.6, 5.12, 9, .7); return m
@lieu
def pharmacie_2(): # pharmacie de quartier, logement au-dessus
    m = M(); m.boite((-6, -4, 0), (6, 5, 7.2), BLANC, "mur"); m.boite((-6.3, -5.8, 3.2), (6.3, 5.1, 3.55), "#d8d4c8"); m.boite((-6.2, -4.2, 7.2), (6.2, 5.2, 7.7), "#d8d4c8")
    for x in (-5.9, 5.6): m.boite((x, -5.6, 0), (x + .3, -5.3, 3.2), "#d8d4c8")
    m.baie(-5.2, .3, 4.4, 2.5, -4, "#dfe3e4", 3, verre="#1f4a3a"); m.baie(-.4, .1, 1.8, 2.7, -4, "#dfe3e4", 2, verre="#1f4a3a"); m.baie(1.9, .3, 3.3, 2.5, -4, "#dfe3e4", 2, verre="#1f4a3a"); m.boite((-6, -4.06, 0), (6, -4, .28), "#1c8a4c")
    for x in (-4.8, -.9, 3): vit(m, x, 4.7, 1.8, 1.5, -4)
    for a, b in (((6.5, 4.6), (6.9, 6.4)), ((5.8, 5.3), (7.6, 5.7))): m.boite((a[0], -5.2, a[1]), (b[0], -4.9, b[1]), "#17b25e", "lumiere")
    m.boite((6, -5.1, 5.4), (6.5, -5, 5.6), "#777777"); m.boite((-6, -5.95, 3.1), (6, -5.8, 4.2), "#177a42"); m.ens = (0, -6, 3.2, 10.6, .9); return m
@lieu
def clinique():
    m = M(); m.boite((-9, -4, 0), (9, 6, 7.4), "#e6ebe8", "mur0"); m.boite((-9.3, -4.3, 7.4), (9.3, 6.3, 7.9), "#2f7f8c"); m.boite((-3, -7.4, 3.2), (3, -4, 3.6), "#2f7f8c"); [m.boite((x - .15, -7.2, 0), (x + .15, -6.9, 3.2), BLANC) for x in (-2.7, 2.7)]
    rangs(m, -9, -3, 2, -4, (1.1, 4.6), 1.8, 1.6); rangs(m, 3, 9, 2, -4, (1.1, 4.6), 1.8, 1.6); m.baie(-1.6, .1, 3.2, 2.6, -4, "#dfe3e4", 4); vit(m, -1.4, 4.6, 2.8, 1.6, -4)
    m.boite((7, -4.2, 5.2), (7.5, -4, 7), "#c8202e"); m.boite((6.35, -4.2, 5.85), (8.15, -4, 6.35), "#c8202e"); clot(m, -11, 11, -10.5, "#dfe6e2"); m.ens = (0, -7.45, 3.65, 5.8, .8); m.boite((-3, -7.44, 3.6), (3, -7.3, 4.5), BLANC); return m
@lieu
def hopital(): # grand hôpital à deux ailes
    m = M(); c = "#dfe0d8"; b = "#4c8fa8"; m.boite((-7, -6, 0), (7, 8, 17.5), c, "mur0"); m.boite((-24, -2, 0), (-7, 8, 13.5), c, "mur0"); m.boite((7, -2, 0), (24, 8, 13.5), c, "mur0"); m.boite((-7.3, -6.3, 17.5), (7.3, 8.3, 18.2), b); m.boite((-24.3, -2.3, 13.5), (-7, 8.3, 14.1), b); m.boite((7, -2.3, 13.5), (24.3, 8.3, 14.1), b)
    for s in (-1, 1): a, d = sorted((s * 7, s * 24)); rangs(m, a, d, 7, -2, (1, 4.4, 7.8, 11.2), 1.5, 1.6); [m.boite((a, -2.5, z), (d, -2, z + .15), b) for z in (3.4, 6.8, 10.2)]
    rangs(m, -7, 7, 5, -6, (4.8, 8.2, 11.6, 14.6), 1.7, 1.7); m.boite((-6, -11, 3.6), (6, -6, 4.2), b); [m.boite((x - .25, -10.7, 0), (x + .25, -10.2, 3.6), BLANC, "beton") for x in (-5.4, -1.8, 1.8, 5.4)]; m.baie(-4.6, .1, 9.2, 3, -6, "#dfe3e4", 7)
    m.boite((-1, -6.3, 13.6 + 1), (1, -6, 17.2), BLANC); m.boite((-.3, -6.4, 14.9), (.3, -6.3, 16.9), "#c8202e"); m.boite((-1, -6.4, 15.6), (1, -6.3, 16.2), "#c8202e"); clot(m, -25, 25, -16, "#d8d8d0", 1.6, 5); drapeau(m, 9, -13); m.boite((-5.8, -11.1, 4.2), (5.8, -10.9, 5.4), BLANC); m.ens = (0, -11.15, 4.3, 11, 1.); return m
def hotel_(n, c, b, W=9): # hôtel à balcons, n étages
    m = M(); H = 4 + n * 3.2; m.boite((-W, -5, 0), (W, 7, H), c, "mur"); m.boite((-W - .3, -5.3, H), (W + .3, 7.3, H + .7), b); m.boite((-W, -5.05, 3.7), (W, -5, 4), b)
    for i in range(n):
        z = 4.2 + i * 3.2; k = int(W * 2 / 3.6)
        for j in range(k): x = -W + (j + .5) * W * 2 / k; m.balcon(x - 1.4, x + 1.4, -6.1, -5, z, "#c9ccce", j % 2 == 0, b); vit(m, x - 1, z + .1, 2, 2.1, -5, "#24404e", "#eeeae2", .06)
    m.boite((-4, -9, 3.5), (4, -5, 4.1), b); [m.tube([(x, -8.5, 0), (x, -8.5, 3.5)], .2, BLANC, n=10) for x in (-3.4, 3.4)]; m.baie(-3, .1, 6, 3, -5, "#c9b27a", 5, verre="#2a3a40"); [vit(m, x, .6, 2.6, 2.2, -5) for x in ((-W + 1.2), (W - 3.8))]
    m.boite((-4.4, -5.2, H + .7), (4.4, -4.9, H + 2.3), "#2b2f36"); m.ens = (0, -5.25, H + .85, 8.4, 1.3); m.boite((W - 4, 1, H), (W - 1, 5, H + 2.6), c, "mur"); return m
LIEUX["hotel"] = lambda: hotel_(4, "#eee7da", "#a5643c"); LIEUX["hotel_petit"] = lambda: hotel_(2, "#eee7da", "#4c6f8c", 8); LIEUX["hotel_grand"] = lambda: hotel_(8, "#e6e2d8", "#3f5a6e", 13)
@lieu
def hotel_tour(): # tour du 2 Février : 36 niveaux de verre et de béton
    m = M(); W, D, H = 15, 8, 102; m.boite((-W, -D, 6), (W, D, H), "#6f94a4", "mur0"); g = "#c9ccc8"
    def f(l, y):
        for i in range(30): z = 8 + i * 3.1; m.f([(-l + .6, y - .04, z), (l - .6, y - .04, z), (l - .6, y - .04, z + 2.1), (-l + .6, y - .04, z + 2.1)], "#2b4c60", "vitre")
        k = int(l * 2 / 3)
        for j in range(k + 1): x = -l + j * 2 * l / k; m.boite((x - .16, y - .35, 5), (x + .16, y, H), g)
    tour4(m, 0, 0, 2 * W, 2 * D, f)
    for s in (-1, 1): m.boite((s * W - 1.6, -D - .9, 0), (s * W + 1.6, D + .9, H + 3), g, "beton")
    m.boite((-W, -D, H), (W, D, H + 1.5), g, "beton"); m.boite((-6, -4, H + 1.5), (6, 4, H + 6), "#b5b8b4", "beton"); m.tube([(0, 0, H + 6), (0, 0, H + 17)], [.3, .05], "#c8352c", n=6)
    m.boite((-26, -15, 0), (26, 12, 6), "#d6d2c6", "mur0"); m.boite((-26.4, -15.4, 6), (26.4, 12.4, 6.8), g, "beton"); [m.boite((x - .3, -15.6, 0), (x + .3, -15, 6), g, "beton") for x in range(-24, 25, 6)]; [vit(m, x + .8, .5, 4.4, 4.6, -15, "#24404e", g) for x in range(-24, 24, 6)]
    m.boite((-7, -21, 4.4), (7, -15, 5.2), g); [m.boite((x - .3, -20.6, 0), (x + .3, -20, 4.4), g) for x in (-6, 6)]; m.ens = (0, -21.1, 5.3, 12, 1.4); m.boite((-6.4, -21, 5.2), (6.4, -20.8, 6.8), "#2b2f36"); return m
@lieu
def banque(): # agence moderne : verre et panneaux
    m = M(); m.boite((-8, -5, 0), (8, 6, 11.4), "#dcdedd", "mur0"); m.boite((-8.3, -5.5, 11.4), (8.3, 6.3, 12.1), "#23405f"); m.boite((-8.2, -5.4, 0), (-5.4, -4.6, 12.1), "#23405f", "tole2"); m.boite((-5.4, -5.12, 3.9), (8, -5, 11), "#2f5a72", "vitre")
    for i in range(1, 8): m.boite((-5.4 + i * 1.68 - .04, -5.2, 3.9), (-5.4 + i * 1.68 + .04, -5.1, 11), "#c9ccce")
    for z in (6.2, 8.6): m.boite((-5.4, -5.22, z), (8, -5.1, z + .1), "#c9ccce")
    m.baie(-4.9, .2, 8, 3, -5, "#c9ccce", 6); m.boite((4.2, -5.6, .2), (6.4, -5, 2.8), "#23405f"); m.f([(4.6, -5.62, 1.3), (6, -5.62, 1.3), (6, -5.62, 2.2), (4.6, -5.62, 2.2)], "#9fd0e8", "lumiere"); m.boite((-8.4, -6.9, 3.3), (8.4, -5, 3.8), "#dcdedd"); [m.boite((x - .1, -6.7, 0), (x + .1, -6.5, 3.3), "#c9ccce") for x in (-8, -2, 8)]
    m.boite((-8.4, -6.98, 3.3), (8.4, -6.9, 4.5), "#23405f"); m.ens = (0, -7.02, 3.45, 13, .9); return m
@lieu
def siege(): # siège de société : dalle de verre, joues claires, cage carrelée
    m = M(); W, H = 11, 21.5; m.boite((-W, -6, 0), (W, 7, H), "#cfd2d0", "mur0")
    for i in range(5): z = 4.6 + i * 3.3; m.f([(-W + 2.4, -6.05, z), (W - 1, -6.05, z), (W - 1, -6.05, z + 2.6), (-W + 2.4, -6.05, z + 2.6)], "#355e78", "vitre"); m.boite((-W + 2.4, -6.5, z + 2.6), (W - .4, -6, z + 2.85), "#e6e6e2"); [m.boite((-W + 2.4 + j * 1.76 - .04, -6.15, z), (-W + 2.4 + j * 1.76 + .04, -6, z + 2.6), "#e6e6e2") for j in range(1, 11)]
    for s in (-1, 1): m.T = Matrix.Translation((s * W, .5, 0)) @ Matrix.Rotation(s * pi / 2, 4, "Z"); rangs(m, -6, 6, 4, 0, [4.9 + i * 3.3 for i in range(5)], 1.5, 1.7)
    m.T = Matrix(); m.boite((-W - .3, -7, 0), (-W + 2.4, -1, H + 2.4), "#8c4a34", "carreau"); m.boite((-W, -6.3, H), (W + .3, 7.3, H + .9), "#e6e6e2"); m.boite((-W + 2.4, -8.5, 3.6), (W, -6, 4.1), "#e6e6e2"); m.baie(-6, .1, 14, 3.3, -6, "#c9ccce", 9); [m.boite((x - .2, -8.2, 0), (x + .2, -7.8, 3.6), "#c9ccce") for x in (-5, 1, 7)]
    m.boite((-W + 2.6, -6.4, H + .9), (W - .2, -6.1, H + 2.7), "#23303c"); m.ens = (1.3, -6.45, H + 1, 16, 1.5); return m
@lieu
def siege_gta(): # grand siège du carrefour GTA : façade de verre inclinée, socle à frise de losanges, liserés bleus la nuit (d'après photo)
    m = M(); W, H = 25, 27; b = "#c9b089"
    m.boite((-42, -4, 0), (42, 12, 6.6), "#cdb793", "mur0"); m.boite((-42.4, -4.5, 5.2), (42.4, -4, 7.2), "#d9c39c", "carreau")
    for i in range(42): x = -41 + i * 2; m.f([(x - .8, -4.55, 6.2), (x, -4.55, 5.4), (x + .8, -4.55, 6.2), (x, -4.55, 7)], "#a4774a" if i % 2 else "#b98f5c")
    for s in (-1, 1): [m.baie(s * (9.5 + j * 4.3) - 1.7, 1, 3.4, 3.4, -4, "#b89c72", 3) for j in range(8)]
    F = lambda x, z: (x * (1 - .11 * (z - 7) / (H - 7)), 1 - 3.6 * (H - z) / (H - 7) + 2.4, z) # pan incliné
    n, k = 24, 9
    for y0, inv in ((0, 1), (1, -1)):
        for i in range(n):
            for j in range(k):
                x0, x1 = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n; z0, z1 = 7 + (H - 7) * j / k, 7 + (H - 7) * (j + 1) / k; P = [F(x0, z0), F(x1, z0), F(x1, z1), F(x0, z1)]
                if y0: P = [(x, 13 - y, z) for x, y, z in P][::-1]
                m.f(P, "#5a9ad6" if (i * 7 + j * 5) % 11 else "#7db6e6", "vitre")
    for i in list(range(0, n + 1, 1)): x = -W + 2 * W * i / n; a, c = F(x, 7), F(x, H); m.tube([(a[0], a[1] - .06, a[2]), (c[0], c[1] - .06, c[2])], .09 if i not in (8, 10, 16, 18) else .35, b, n=4, bouts=False)
    for j in range(1, k): z = 7 + (H - 7) * j / k; a, c = F(-W, z), F(W, z); m.tube([(a[0], a[1] - .05, z), (c[0], c[1] - .05, z)], .06, b, n=4, bouts=False)
    for s in (-1, 1): a, c = F(s * W, 7), F(s * W, H); P = [a, (a[0], 13 - a[1], 7), (c[0], 13 - c[1], H), c]; m.f(P if s > 0 else P[::-1], b, "mur0")
    m.boite((-2.2, -2.2, 0), (2.2, 4, H + 1.5), "#c9a568", "mur0"); y = F(0, H)[1]; m.boite((-W * .92, y - 1.6, H), (W * .92, 13, H + 2.2), "#a87f5c", "mur0"); m.boite((-W * .92 - .1, y - 1.75, H + 1.9), (W * .92 + .1, y - 1.6, H + 2.15), "#3f4dff", "lumiere")
    m.tube([(1, 6, H + 2), (1, 6, H + 14)], [.2, .04], "#b8babd", n=6); m.f([(-7, -12, 5.2), (0, -12, 7.4), (7, -12, 5.2), (7, -12, 4.6), (-7, -12, 4.6)], "#8f8f88"); toit2(m, -7, 7, -12, -3.8, 5.2, .1, "#8f8f88", "uni") if False else None
    m.f([(-7, -12, 5.2), (-7, -4, 5.2), (0, -4, 7.4), (0, -12, 7.4)][::-1], "#7c7c76"); m.f([(7, -12, 5.2), (7, -4, 5.2), (0, -4, 7.4), (0, -12, 7.4)], "#7c7c76"); m.f([(-7, -12, 4.6), (-7, -4, 4.6), (7, -4, 4.6), (7, -12, 4.6)], "#e6dcc4", "lumiere")
    m.boite((12, y - 1.2, H + 3.2), (20, y - .8, H + 7), "#ffcf1c"); lettres(m, "yas", 16, H + 4.3, 2, y - 1.21, "#12357f"); [m.tube([(x, y - .6, H + 2), (x, y - .6, H + 7)], .09, "#5a5e62", n=4) for x in (13, 19)]
    m.boite((-19, -4.62, 2.2), (-13, -4.5, 5), "#ffcf1c"); lettres(m, "yas TOGO", -16, 3.2, .85, -4.63, "#12357f") # nom peint sur le socle
    for x in (-6, 6): m.boite((x - .35, -11.6, 0), (x + .35, -10.9, 4.6), "#7a5a3c")
    for i in range(6): m.boite((-4, -7 + i * .5, 0), (4, -4, .18 + i * .16), "#b0a48c", "pierre")
    m.boite((-4, -4.3, .9), (4, -4.05, 4.6), "#8fb4c8", "vitre"); m.ens = (0, -12.1, 4.55, 7, .8); m.boite((-3.8, -12.08, 4.45), (3.8, -11.9, 5.45), "#23303c"); return m
@lieu
def banque_tour(): # siège régional : béton clair, trame profonde
    m = M(); W, D, H = 14, 8, 38; m.boite((-W, -D, 0), (W, D, H), "#d6cbb2", "mur0")
    def f(l, y):
        n = int(l * 2 / 2.8)
        for j in range(n + 1): x = -l + 2 * l * j / n; m.boite((x - .22, y - .75, 4), (x + .22, y, H), "#e6dcc4", "beton")
        for i in range(10): z = 4.6 + i * 3.3; m.f([(-l, y - .04, z), (l, y - .04, z), (l, y - .04, z + 2.2), (-l, y - .04, z + 2.2)], "#2f4450", "vitre"); m.boite((-l, y - .55, z + 2.3), (l, y, z + 2.75), "#cdbf9f", "beton")
    tour4(m, 0, 0, 2 * W, 2 * D, f); m.boite((-W - .8, -D - .8, H), (W + .8, D + .8, H + 2.4), "#e6dcc4", "beton"); m.boite((-6, -D - 5, 3.6), (6, -D, 4.4), "#8c5a34", "beton"); [m.boite((x - .4, -D - 4.6, 0), (x + .4, -D - 3.8, 3.6), "#8c5a34", "beton") for x in (-5, 5)]; m.baie(-5, .1, 10, 3.3, -D, "#b89c72", 7)
    clot(m, -19, 19, -D - 9, "#d6cbb2", 1.6, 5); m.ens = (0, -D - .9, H + .4, 15, 1.6); return m
@lieu
def commissariat(): # administration à colonnade
    m = M(); c = "#e6dcc2"; m.boite((-11, -4, 0), (11, 7, 7.6), c, "mur0"); m.boite((-11.4, -6.4, 7.6), (11.4, 7.4, 8.3), "#b8a47e"); m.boite((-11.2, -6.2, 3.6), (11.2, -4, 3.95), "#b8a47e"); [m.boite((x - .25, -6.1, 0), (x + .25, -5.6, 7.6), BLANC) for x in (-11, -7.4, -3.8, 3.8, 7.4, 11)]
    rangs(m, -11, -2.6, 3, -4, (1, 4.8), 1.5, 1.6); rangs(m, 2.6, 11, 3, -4, (1, 4.8), 1.5, 1.6); m.baie(-1.5, .1, 3, 2.9, -4, "#5c3a2a", 2); vit(m, -1.2, 4.8, 2.4, 1.9, -4); clot(m, -13, 13, -11, c); drapeau(m, 5.4, -9.2); m.boite((-4.6, -6.5, 8.3), (4.6, -6.2, 9.6), BLANC); m.ens = (0, -6.55, 8.4, 9, 1.1); return m
@lieu
def eglise(): # église de paroisse : clocher, vitraux, toit de tuiles
    m = M(); b = "#ece4d2"
    m.boite((-5.5, -7, 0), (5.5, 13, 6), b, "mur0")
    for s in (-1, 1): P = [(s * 6.2, -7.4, 5.6), (s * 6.2, 13.4, 5.6), (0, 13.4, 9.6), (0, -7.4, 9.6)]; m.f(P if s > 0 else P[::-1], "#9a4a34", "tuile", [(0, 0), (20, 0), (20, 7), (0, 7)] if s > 0 else [(0, 7), (20, 7), (20, 0), (0, 0)]); [(m.__setattr__("T", Matrix.Translation((s * 5.5, -4.6 + i * 3.7, 0)) @ Matrix.Rotation(s * pi / 2, 4, "Z")), arc(m, 0, 1.5, 1., 2, 0, ["#2f5a8c", "#8c3a3a", "#2f7a5a", "#b98a2c", "#5a3a7a"][i], "vitre", 6)) for i in range(5)]; m.T = Matrix()
    for y in (-7, 13): P = [(-5.5, y, 6), (5.5, y, 6), (0, y, 9.5)]; m.f(P if y < 0 else P[::-1], b, "mur0")
    m.boite((-1.9, -9.6, 0), (1.9, -6.2, 12.5), b, "mur0"); m.boite((-2.1, -9.8, 9), (2.1, -6, 9.3), "#b5794c"); arc(m, 0, 0, 1.9, 2.4, -9.62, "#5a3420", "bois"); arc(m, 0, 9.9, 1.3, 1.1, -9.62); P = [(-2.2, -9.9), (2.2, -9.9), (2.2, -5.9), (-2.2, -5.9)]; [m.f([(*P[i], 12.5), (*P[(i + 1) % 4], 12.5), (0, -7.9, 17)], "#9a4a34", "tuile", [(0, 0), (4, 0), (2, 5)]) for i in range(4)]
    m.boite((-.09, -7.99, 16.8), (.09, -7.81, 18.8), "#f0ead8", "lumiere"); m.boite((-.6, -7.99, 17.9), (.6, -7.81, 18.08), "#f0ead8", "lumiere"); clot(m, -10, 10, -13.5, b, 1.3, 2.6); [vit(m, x, 1.4, 1.2, 1.8, -7) for x in (-4.6, 3.4)]; m.ens = (0, -9.75, 4.3, 3.7, .7); return m
@lieu
def temple(): # grande salle de culte moderne
    m = M(); b = "#e4e0ea"; m.boite((-9, -6, 0), (9, 12, 7), b, "mur0"); m.f([(-9.4, -6.6, 7), (9.4, -6.6, 7), (9.4, -6.6, 8.4), (0, -6.6, 11.4), (-9.4, -6.6, 8.4)], b, "mur0"); m.boite((-9.4, -6.6, 6.6), (9.4, -6, 7.1), "#5a3a7a")
    for s in (-1, 1): P = [(s * 9.4, -6.4, 7), (s * 9.4, 12.4, 7), (0, 12.4, 10.2), (0, -6.4, 10.2)]; m.f(P if s > 0 else P[::-1], "#7f8a94", "tole")
    m.f([(9, 12, 7), (-9, 12, 7), (0, 12, 10)], b, "mur0"); [m.boite((x - .3, -6.7, 0), (x + .3, -6, 7), "#5a3a7a") for x in (-9, -4.5, 4.5, 9)]; m.baie(-3.6, .1, 7.2, 3.2, -6, "#dfe3e4", 6); [arc(m, x, 1, 1.8, 3.2, -6, "#3a5a8c", "vitre") for x in (-6.8, 6.8)]; m.f([(-4, -6.65, 5), (4, -6.65, 5), (4, -6.65, 6.4), (-4, -6.65, 6.4)], "#5a3a7a"); m.boite((-.16, -6.75, 7.6), (.16, -6.6, 10.4), "#f4f0e4", "lumiere"); m.boite((-.95, -6.75, 9), (.95, -6.6, 9.3), "#f4f0e4", "lumiere"); m.ens = (0, -6.72, 5.15, 7.8, 1.05); return m
@lieu
def mosquee():
    m = M(); b, v = "#eae6da", "#2f7f5c"; m.boite((-8, -6, 0), (8, 9, 7), b, "mur0"); m.boite((-8.3, -6.3, 7), (8.3, 9.3, 7.6), v)
    for i in range(16): x = -8 + i * 1.066; m.prisme([(x + .1, -6.3), (x + .7, -6.3), (x + .7, -6), (x + .1, -6)], 7.6, 8.3, b)
    m.tube([(0, 2, 7.4), (0, 2, 9.4)], 3.9, b, "mur0", 20); m.boule((0, 2, 9.4), (4.2, 4.2, 4.4), v, "tole2", 24, 14, demi=True); m.tube([(0, 2, 13.6), (0, 2, 15.4)], [.12, .04], "#cf9a2c", "dore", 6)
    for x in (-5.4, 0, 5.4): arc(m, x, 0, 2.8, 2.9, -6.02, v); arc(m, x, 0, 2.3, 2.8, -6.06, "#2a1c14", "bois")
    for x in (-10, 10):
        m.boite((x - 1.2, -6.4, 0), (x + 1.2, -4, 12), b, "mur0"); m.boite((x - 1.6, -6.8, 12), (x + 1.6, -3.6, 12.5), v); m.tube([(x, -5.2, 12.5), (x, -5.2, 18)], .95, b, "mur0", 12); m.tube([(x, -5.2, 18), (x, -5.2, 18.4)], 1.3, v, n=12); m.boule((x, -5.2, 18.4), (1, 1, 1.5), v, "tole2", 12, 8, demi=True); m.tube([(x, -5.2, 19.8), (x, -5.2, 21)], [.07, .02], "#cf9a2c", "dore", 5); [arc(m, x, z, .7, 1.6, -6.42) for z in (3, 8)]
    m.ens = (0, -6.35, 5.7, 8, .9); return m
@lieu
def ecole(): # école : bâtiment à galerie, cour, mur peint
    m = M(); c = "#e3d2a2"; r = "#8c4a34"
    for z in (0, 3.6): m.boite((-13, 1, z), (13, 7, z + 3.4), c, "mur0"); m.boite((-13.2, -1.2, z + 3.4), (13.2, 7.2, z + 3.65), r); [m.boite((x - .15, -1, z), (x + .15, -.7, z + 3.4), BLANC) for x in range(-13, 14, 4)]; [(vit(m, -12.4 + i * 5.2, z + 1.1, 1.3, 1.3, 1, "#3a3a34"), vit(m, -10.4 + i * 5.2, z + 1.1, 1.3, 1.3, 1, "#3a3a34"), m.boite((-8.8 + i * 5.2, .94, z), (-7.9 + i * 5.2, 1, z + 2.2), "#2f5a7a")) for i in range(5)]
    [m.boite((-13 + i * .9, -1.1, 3.65), (-12.92 + i * .9, -1.0, 4.6), r) for i in range(29)]; m.boite((-13, -1.15, 4.6), (13, -.98, 4.7), r); toit2(m, -13, 13, -1, 7, 7.25, 1.6, "#a59a8a", "tole", c, .5)
    clot(m, -14.5, 14.5, -9, "#d8c48c", 1.8, 2.2); [m.boite((s * 8.4 - 5.8, -9.04, .2), (s * 8.4 + 5.8, -9, .9), "#2f6a9a") for s in (-1, 1)]; drapeau(m, 0, -4.5, 7); m.boite((-2.6, -9.1, 2.6), (2.6, -8.8, 3.8), "#2f6a9a"); m.ens = (0, -9.15, 2.7, 5, .95); return m
@lieu
def universite(): # bâtiment central à portique et auvent courbe
    m = M(); c = "#ded3bb"; m.boite((-22, -4, 0), (22, 8, 11.5), c, "mur0"); m.boite((-22.4, -4.5, 11.5), (22.4, 8.4, 12.3), "#8c4a34"); rangs(m, -22, -7, 5, -4, (1, 4.8, 8.4), 1.9, 1.7); rangs(m, 7, 22, 5, -4, (1, 4.8, 8.4), 1.9, 1.7); m.boite((-7, -6, 0), (7, 9, 14.5), "#eae2cf", "mur0"); m.boite((-7.4, -10, 13.4), (7.4, 9.3, 14.8), "#8c4a34")
    [m.boite((x - .35, -9.7, 0), (x + .35, -9, 13.4), BLANC, "beton") for x in (-6.6, -2.4, 2.4, 6.6)]; m.baie(-5.5, .1, 11, 4, -6, "#b89c72", 7); [vit(m, x, 6, 2.6, 5.6, -6, "#2f5a72") for x in (-5.3, -1.3, 2.7)]; [m.boite((-7.5, -12 + i * .5, 0), (7.5, -9, .15 + i * .15), "#b0a48c", "pierre") for i in range(5)]
    clot(m, -24, 24, -17, c, 1.2, 6); drapeau(m, 11, -12); drapeau(m, -13.5, -12); m.ens = (0, -10.05, 13.5, 13.5, 1.1); return m
@lieu
def supermarche():
    m = M(); m.boite((-12, -5, 0), (12, 10, 6.6), "#e4e2dc", "mur0"); m.boite((-12.4, -5.6, 4.1), (12.4, 10.3, 7.6), "#d8452a", "tole2"); m.baie(-10.4, .15, 8.6, 3.4, -5, "#dfe3e4", 6); m.baie(1.8, .15, 8.6, 3.4, -5, "#dfe3e4", 6); m.boite((-1.5, -5.05, 0), (1.5, -5, 3.4), "#22343c", "vitre")
    m.boite((-12.4, -8, 3.6), (12.4, -5, 3.9), "#c9c9c4"); [m.boite((x - .12, -7.8, 0), (x + .12, -7.56, 3.6), "#c9c9c4") for x in (-12, -6, 6, 12)]; m.ens = (0, -5.65, 4.7, 17, 2.1)
    for i in range(6): x = 8 + i * .28; m.boite((x, -6.8, .35), (x + .22, -6, .95), "#9aa0a5", "tole2"); m.boite((x, -6.9, .9), (x + .22, -6.85, 1.05), "#c8202e")
    return m
@lieu
def boutique(): # magasin d'électronique, vitrines
    m = M(); m.boite((-6, -4, 0), (6, 5, 8), BLANC, "mur"); m.boite((-6.2, -4.6, 3.1), (6.2, -4, 4.5), "#22303c"); m.baie(-5.4, .2, 4.8, 2.7, -4, "#c9ccce", 3); m.baie(.6, .2, 4.8, 2.7, -4, "#c9ccce", 3); [vit(m, x, 5.4, 2, 1.6, -4) for x in (-4.8, -1, 2.8)]; m.boite((-6.2, -4.2, 8), (6.2, 5.2, 8.5), "#b8b4a8"); m.ens = (0, -4.65, 3.25, 11, 1.1); return m
@lieu
def concession(): # hall d'exposition automobile
    m = M(); m.boite((-12, 2, 0), (12, 9, 7), "#d6d8d8", "mur0"); m.f([(-12, -6, 0), (12, -6, 0), (12, -6, 5.4), (-12, -6, 5.4)], "#5a7f90", "vitre"); [m.f([(s * 12, -6, 0), (s * 12, 2, 0), (s * 12, 2, 5.4), (s * 12, -6, 5.4)][::s], "#5a7f90", "vitre") for s in (-1, 1)]; [m.boite((x - .06, -6.1, 0), (x + .06, -5.95, 5.4), "#dfe3e4") for x in range(-12, 13, 3)]; m.boite((-12.6, -7.2, 5.4), (12.6, 9.4, 7.4), "#2b3138", "tole2"); m.boite((-12, -6, 0), (12, 2, .12), "#c9c9c4", "carreau"); m.ens = (0, -7.25, 5.7, 15, 1.4); return m
@lieu
def bar(): # maquis : paillote, comptoir, tables, guirlande
    m = M(); R = random.Random(3); m.boite((-5.5, 2, 0), (5.5, 6, 3.4), "#b5563a", "mur"); m.boite((-4, 1.9, 0), (4, 2, 2.5), "#1a1412"); m.boite((-3.8, 1.2, 0), (3.8, 1.8, 1.1), "#7a4a2c", "bois"); m.boite((-4, 1.1, 1.1), (4, 1.9, 1.18), "#c9a26a", "bois"); m.f([(-6.2, 1, 3), (6.2, 1, 3), (6.2, 6.4, 4.4), (-6.2, 6.4, 4.4)], "#8f8a80", "tole"); m.f([(-6.2, 6.4, 4.38), (6.2, 6.4, 4.38), (6.2, 1, 2.98), (-6.2, 1, 2.98)], "#5b554a", "tole")
    for x in (-3.4, 3.4):
        for i in range(10): a, b = i * pi / 5, (i + 1) * pi / 5; A, B = (x + cos(a) * 2.7, -2.4 + sin(a) * 2.7, 2.3), (x + cos(b) * 2.7, -2.4 + sin(b) * 2.7, 2.3); m.f([A, B, (x, -2.4, 4)], "#a88a52", "bois"); m.f([B, A, (x, -2.4, 3.95)], "#6a5432", "bois")
        [m.tube([(x + cos(a) * 2.2, -2.4 + sin(a) * 2.2, 0), (x + cos(a) * 2.2, -2.4 + sin(a) * 2.2, 2.5)], .06, "#6a4a2c", n=5) for a in (.8, 2.4, 3.9, 5.5)]; m.tube([(x, -2.4, .7), (x, -2.4, .76)], .55, "#c8202e", n=12); m.tube([(x, -2.4, 0), (x, -2.4, .7)], .05, "#dddddd", n=5)
        for a in (0, 1.57, 3.14, 4.71): u, v = x + cos(a) * 1.05, -2.4 + sin(a) * 1.05; k = R.choice(["#c8202e", "#e8e4da", "#1f5fae"]); m.boite((u - .22, v - .22, .4), (u + .22, v + .22, .46), k); m.boite((u + cos(a) * .2 - .2, v + sin(a) * .2 - .03, .46), (u + cos(a) * .2 + .2, v + sin(a) * .2 + .03, .9), k); [m.boite((u + p - .02, v + q - .02, 0), (u + p + .02, v + q + .02, .4), k) for p in (-.19, .19) for q in (-.19, .19)]
    for i in range(18): x = -6 + i * .7; z = 3.6 - .35 * sin(pi * (i % 6) / 6); m.boule((x, -5.2, z), .07, ["#ffcf5a", "#ff6a4a", "#6ad08a", "#5ab0ff"][i % 4], "lumiere", 5, 4)
    [m.tube([(x, -5.2, 0), (x, -5.2, 3.8)], .06, "#6a4a2c", n=5) for x in (-6, -1.8, 2.4, 6)]; m.boite((-3.4, .9, 3.3), (3.4, 1.05, 4.3), "#1a1412"); m.ens = (0, .85, 3.4, 6.4, .8); return m
@lieu
def gare(): # gare routière : quais couverts, guichet
    m = M(); m.boite((-13, 4, 0), (-4, 9, 3.6), "#e8d9a8", "mur0"); [m.boite((-12.4 + i * 2.8, 3.95, 1.1), (-10.6 + i * 2.8, 4, 2.3), "#241c16") for i in range(3)]; m.boite((-13.4, 2.8, 3.6), (-3.6, 9.2, 3.95), "#1f7a5c")
    for x0 in (-2.5, 6.5): m.f([(x0, -5, 3.7), (x0 + 6.6, -5, 3.7), (x0 + 6.6, 9, 4.5), (x0, 9, 4.5)], "#3f8f6a", "tole"); m.f([(x0, 9, 4.48), (x0 + 6.6, 9, 4.48), (x0 + 6.6, -5, 3.68), (x0, -5, 3.68)], "#6a6a62", "tole"); [m.boite((x - .08, y - .08, 0), (x + .08, y + .08, 4), "#8f9498") for x in (x0 + .3, x0 + 6.3) for y in (-4.6, 0, 4.4, 8.6)]; m.boite((x0 + 2.8, -4, 0), (x0 + 3.8, 8, .45), "#c9c0aa", "beton")
    [m.boite((x - .2, -8.6, 0), (x + .2, -8.2, 5), "#1f7a5c") for x in (-9, -1)]; m.boite((-9.4, -8.7, 4), (-.6, -8.1, 5.4), "#1f7a5c"); m.ens = (-5, -8.75, 4.15, 8.4, 1.1); return m
@lieu
def stade(): # stade de Kégué : tribunes ovales, tribune couverte, pylônes
    m = M(); A, B_ = 42, 31; n = 36; p = lambda t, k: (cos(t) * (A + k), sin(t) * (B_ + k)); C_ = ["#c8c2b2", "#2f8a55", "#e8c23a", "#c8352c"]
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
        for j in range(6): k0, k1, z0, z1 = j * 2.2, (j + 1) * 2.2, 1.2 + j * 1.5, 1.2 + (j + 1) * 1.5; c = C_[(i // 3) % 4] if j not in (2,) else "#b8b2a2"; m.f([(*p(a, k0), z1), (*p(a, k1), z1), (*p(b, k1), z1), (*p(b, k0), z1)], c); m.f([(*p(b, k0), z0), (*p(b, k0), z1), (*p(a, k0), z1), (*p(a, k0), z0)][::1], "#a8a292", "beton")
        m.f([(*p(a, 13.2), 0), (*p(b, 13.2), 0), (*p(b, 13.2), 11.4), (*p(a, 13.2), 11.4)], "#d6cfbd", "beton"); q = p(a, 13.2); u = p(a, 15); w = 2 * pi / n * .07; m.prisme([p(a - w, 13.1), p(a - w, 15.2), p(a + w, 15.2), p(a + w, 13.1)][::1], 0, 12, "#bdb5a2", "beton")
        if 21 <= i <= 32: m.f([(*p(a, 15.5), 17.5), (*p(a, 1), 19.5), (*p(b, 1), 19.5), (*p(b, 15.5), 17.5)][::-1], "#dfe3e4", "tole2"); m.f([(*p(a, 15.5), 17.4), (*p(a, 1), 19.4), (*p(b, 1), 19.4), (*p(b, 15.5), 17.4)], "#9aa0a5", "tole2"); m.tube([(*p(a, 14), 11), (*p(a, 14), 17.6)], .25, "#e6e6e2", n=6)
    m.f([(-34, -23, .1), (34, -23, .1), (34, 23, .1), (-34, 23, .1)], "#3f7a34", "masse")
    for x in (-34, 0, 34): m.boite((x - .1, -23, .1), (x + .1, 23, .13), "#f0f0ea")
    for y in (-23, 23): m.boite((-34, y - .1, .1), (34, y + .1, .13), "#f0f0ea")
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx * 48, sy * 40; m.tube([(x, y, 0), (x, y, 33)], [.7, .35], "#c9ccce", n=8); m.boite((x - 2.6, y - .4, 32), (x + 2.6, y + .4, 36), "#8f9498"); [m.boite((x - 2.3 + i * 1.2, y - sy * .7 - .1, 32.4 + j * 1.2), (x - 1.5 + i * 1.2, y - sy * .7 + .1, 33.2 + j * 1.2), "#f4f6ff", "lumiere") for i in range(4) for j in range(3)]
    y = -B_ - 16; m.boite((-9, y, 0), (9, y + 3, 7), "#d6cfbd", "mur0"); [m.boite((x - 1.3, y - .05, 0), (x + 1.3, y, 3.4), "#2a2622") for x in (-6, -2, 2, 6)]; m.boite((-9.3, y - .4, 5), (9.3, y + 3, 7.6), "#0b6b45"); m.ens = (0, y - .45, 5.3, 16, 1.7); return m
@lieu
def stade_petit():
    m = M(); m.f([(-24, -14, .08), (24, -14, .08), (24, 16, .08), (-24, 16, .08)], "#4a7a38", "masse"); [m.boite((x - .08, -14, .08), (x + .08, 16, .11), "#f0f0ea") for x in (-24, 0, 24)]; [m.boite((-24, y - .08, .08), (24, y + .08, .11), "#f0f0ea") for y in (-14, 16)]
    for j in range(5): m.boite((-15, 18 + j, 0), (15, 19 + j, .6 + j * .5), ["#b8b2a2", "#2f8a55", "#b8b2a2", "#e8c23a", "#b8b2a2"][j], "beton")
    for x in (-24, 24): [m.tube([(x, y, 0), (x, y, 2.4)], .07, BLANC, n=5) for y in (-2.6, 4.6)]; m.tube([(x, -2.6, 2.4), (x, 4.6, 2.4)], .07, BLANC, n=5)
    clot(m, -27, 27, -18, "#d8c48c", 1.9, 2.6); m.boite((-4, -18.2, 2.8), (4, -17.9, 4.1), "#0b6b45"); m.ens = (0, -18.25, 2.9, 7.6, 1.); return m
@lieu
def grande_roue(): # parc d'attractions : roue, manège, entrée
    m = M(); R_ = 11; o = 13; K_ = ["#e8443a", "#f0b429", "#2f9a5a", "#2f6fc0", "#b04ac0", "#f07a2a"]
    for y in (-1.3, 1.3):
        m.tube([(cos(i * pi / 15) * R_, y + 3, o + sin(i * pi / 15) * R_) for i in range(31)], .13, "#e8e6e0", n=5, bouts=False); [m.tube([(0, y + 3, o), (cos(i * pi / 6) * R_, y + 3, o + sin(i * pi / 6) * R_)], .06, "#c9ccd0", n=4, bouts=False) for i in range(12)]
        for s in (-1, 1): m.tube([(s * 6, y * 1.6 + 3, 0), (0, y * 1.2 + 3, o)], .22, "#2f6fc0", n=6)
    for i in range(12): a = i * pi / 6; x, z = cos(a) * R_, o + sin(a) * R_; c = K_[i % 6]; m.boite((x - .8, 2.2, z - 1.9), (x + .8, 3.8, z - .9), c); m.boite((x - .9, 2.1, z - .35), (x + .9, 3.9, z - .2), c); [m.boite((x + p - .04, 3 + q - .04, z - .9), (x + p + .04, 3 + q + .04, z - .3), "#e8e6e0") for p in (-.7, .7) for q in (-.7, .7)]
    for i in range(30): a = i * pi / 15; m.boule((cos(a) * R_, 1.55, o + sin(a) * R_), .16, ["#ffd76a", "#ff7a5a"][i % 2], "lumiere", 5, 4)
    x0, y0 = 12, -4 # manège
    for i in range(12): a, b = i * pi / 6, (i + 1) * pi / 6; A, B = (x0 + cos(a) * 4, y0 + sin(a) * 4, 3.2), (x0 + cos(b) * 4, y0 + sin(b) * 4, 3.2); m.f([A, B, (x0, y0, 5)], K_[i % 2 * 1], "toile"); m.f([B, A, (x0, y0, 4.9)], "#e8dcc4", "toile"); (i % 2 == 0) and m.tube([(x0 + cos(a) * 3, y0 + sin(a) * 3, .4), (x0 + cos(a) * 3, y0 + sin(a) * 3, 3.4)], .05, "#d8b44a", n=4); (i % 2 == 0) and m.boite((x0 + cos(a) * 3 - .5, y0 + sin(a) * 3 - .2, 1), (x0 + cos(a) * 3 + .5, y0 + sin(a) * 3 + .2, 1.8), K_[i % 6])
    m.tube([(x0, y0, 0), (x0, y0, .4)], 4, "#c84a5a", n=20); m.tube([(x0, y0, .4), (x0, y0, 4)], .5, "#e8dcc4", n=10); [m.boite((x - .35, -10, 0), (x + .35, -9.3, 5), K_[3]) for x in (-5, 5)]; m.boite((-5.6, -10.1, 4.4), (5.6, -9.2, 6.4), K_[0]); m.ens = (0, -10.15, 4.7, 10, 1.4)
    for a, b in ((-15, -5.4), (5.4, 17)): m.boite((a, -9.8, 0), (b, -9.6, 1.6), K_[1], "mur0")
    return m
@lieu
def palais(): # palais des gouverneurs : blanc, arcades à deux niveaux, toit rouge
    m = M(); b = "#f0ece2"; W, D = 18, 9; m.boite((-W, -D + 3, .8), (W, D - 3, 11), b, "mur0"); m.boite((-W - 3, -D, 0), (W + 3, D, .8), "#c9c0aa", "pierre")
    def f(l, y):
        n = int(l * 2 / 3)
        for z in (.8, 5.9):
            for i in range(n):
                x = -l + (i + .5) * 2 * l / n; w = 2 * l / n; r = w * .36; Q = [(x - r + 2 * r * j / 6, z + 3.2 + math.sqrt(max(0, r * r - (-r + 2 * r * j / 6) ** 2))) for j in range(7)]
                for (u, h), (v, g_) in zip(Q[:-1], Q[1:]): m.f([(u, y, h), (v, y, g_), (v, y, z + 5.1), (u, y, z + 5.1)], b, "mur0")
                for u, v in ((x - w / 2, x - r), (x + r, x + w / 2)): m.boite((u, y, z), (v, y + .35, z + 5.1), b, "mur0")
                m.boite((x - r, y + .1, z), (x + r, y + .2, z + .9), "#dcd6c6")
            m.boite((-l, y, z + 4.9), (l, y + 2.9, z + 5.1), "#d8d2c2")
    tour4(m, 0, 0, 2 * W + 4, 2 * D - 1, f); [vit(m, -16 + i * 4, z, 1.4, 2.6, -D + 3, "#3a2c22", "#7a4a34") for i in range(9) for z in (1, 6.4)]
    P = [(-W - 2.8, -D - .2), (W + 2.8, -D - .2), (W + 2.8, D + .2), (-W - 2.8, D + .2)]; Q = [(-W + 5, 0), (W - 5, 0)]; z, h = 11, 5.2; U = lambda l: [(0, 0), (l, 0), (l - 8, 9), (8, 9)]
    m.f([(*P[0], z), (*P[1], z), (*Q[1], z + h), (*Q[0], z + h)], "#a4452f", "tuile", U(41)); m.f([(*P[2], z), (*P[3], z), (*Q[0], z + h), (*Q[1], z + h)], "#a4452f", "tuile", U(41)); m.f([(*P[1], z), (*P[2], z), (*Q[1], z + h)], "#a4452f", "tuile", [(0, 0), (18, 0), (9, 9)]); m.f([(*P[3], z), (*P[0], z), (*Q[0], z + h)], "#a4452f", "tuile", [(0, 0), (18, 0), (9, 9)])
    [m.boite((-5, -D - 3 + i * .5, 0), (5, -D, .15 + i * .13), "#c9c0aa", "pierre") for i in range(5)]; clot(m, -24, 24, -19, b, 1.3, 4); drapeau(m, 0, -14, 11); m.boite((-4, -19.1, 1.5), (4, -18.9, 2.6), "#0b6b45") if False else None; m.ens = (0, -D + .4 - .5, 10.0, 9, .8); return m
@lieu
def usine(): # halle industrielle, cuves et cheminée
    m = M(); m.boite((-16, 0, 0), (6, 12, 8), "#a8b0b2", "tole2"); [m.f([(-16.2 + i * 5.55, 0, 8), (-10.65 + i * 5.55, 0, 8), (-10.65 + i * 5.55, 0, 10.6)], "#a8b0b2") or m.f([(-16.2 + i * 5.55, -.2, 8), (-10.65 + i * 5.55, -.2, 10.6), (-10.65 + i * 5.55, 12.2, 10.6), (-16.2 + i * 5.55, 12.2, 8)], "#7f8a8c", "tole") or m.f([(-10.65 + i * 5.55, -.2, 8), (-10.65 + i * 5.55, 12.2, 8), (-10.65 + i * 5.55, 12.2, 10.6), (-10.65 + i * 5.55, -.2, 10.6)], "#46606c", "vitre") for i in range(4)]
    m.rideau(-13, .1, 5, 5, 0); m.rideau(-4, .1, 5, 5, 0)
    for x, y, r, h in ((11, 3, 3.4, 13), (11, 10, 3.4, 13), (18, 5, 2.6, 9)): m.tube([(x, y, 0), (x, y, h)], r, "#d8d6d0", "tole2", 20); m.boule((x, y, h), (r, r, 1.1), "#c9c7c0", "tole2", 20, 6, demi=True); m.tube([(x + r, y, 0), (x + r, y, h)], .1, "#8f9498", n=4)
    m.tube([(-19, 8, 0), (-19, 8, 30)], [1.5, .95], "#c9beac", "beton", 14); [m.tube([(-19, 8, z), (-19, 8, z + 2)], 1.25 - z * .012 + .25, "#c8352c", n=14) for z in (22, 26.5)]; m.tube([(5, 5, 10), (11, 3, 13.6)], .5, "#8f9498", n=8); clot(m, -21, 21, -8, "#b8b2a4", 2.2, 4); m.boite((-6, -8.2, 3), (6, -7.8, 4.6), "#2b4a6a"); m.ens = (0, -8.25, 3.2, 11, 1.2); return m
@lieu
def cargo(): # porte-conteneurs à quai (l'étrave vers -y)
    m = M(); R = random.Random(8); P = [(-9, 45), (-9, -38), (-5, -50), (0, -56), (5, -50), (9, -38), (9, 45)]; m.prisme(P[::1], -1, 1.2, "#8c2f28"); m.prisme(P[::1], 1.2, 8.5, "#1f3a55"); m.boite((-8, 30, 8.5), (8, 40, 24), "#e6e6e0"); [m.f([(-7.5, 29.95, z), (7.5, 29.95, z), (7.5, 29.95, z + 1.3), (-7.5, 29.95, z + 1.3)], "#22343c", "vitre") for z in (12, 15, 18, 21.6)]; m.boite((-10, 30, 21), (10, 34, 24.2), "#e6e6e0"); m.boite((-2, 36, 24), (2, 40, 29), "#c8612a")
    for i in range(10):
        for j in range(6):
            for k in range(R.randint(1, 4)): y = -40 + i * 6.9; x = -8.6 + j * 2.9; m.boite((x, y, 8.5 + k * 2.6), (x + 2.7, y + 6.5, 11 + k * 2.6), R.choice(["#a4452f", "#2f5a8c", "#c98a2c", "#3f7a5a", "#8f9498", "#7a2f3a", "#d8d2c4"]), "tole2")
    return m
@lieu
def passerelle(): # passerelle piétonne au-dessus du boulevard
    m = M(); L_ = 17; g = "#c9c3b4"; b = "#2f6a9a"; m.boite((-L_, -1.4, 5.6), (L_, 1.4, 6), g, "beton")
    for y in (-1.4, 1.4): [m.boite((-L_ + i * 1.7 - .04, y - .04, 6), (-L_ + i * 1.7 + .04, y + .04, 7.2), b) for i in range(21)]; m.boite((-L_, y - .05, 7.15), (L_, y + .05, 7.27), b); m.boite((-L_, y - .05, 6.5), (L_, y + .05, 6.58), b)
    for s in (-1, 1): m.boite((s * 15.7 - .5, -.9, 0), (s * 15.7 + .5, .9, 5.6), g, "beton"); [m.boite((s * L_ - 1.2, 1.4 + i * .42, 5.7 - i * .3), (s * L_ + 1.2, 1.9 + i * .42, 5.95 - i * .3), g, "beton") for i in range(20)]; [m.tube([(s * L_ + q * 1.2, 1.4, 7.1), (s * L_ + q * 1.2, 9.9, 1.1)], .05, b, n=4) for q in (-1, 1)]
    m.boite((-.5, -.5, 0), (.5, .5, 5.6), g, "beton"); m.ens = (0, -1.5, 6.1, 12, .9); return m
