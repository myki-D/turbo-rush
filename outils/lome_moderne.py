# Bâtiments récents de Lomé : immeubles de verre, villas cubiques, chantiers de béton, kiosques. Formes inventées dans l'esprit de la ville. Façade vers -y.
def clim(m, x, z, y): m.boite((x, y - .32, z), (x + .8, y, z + .55), "#d9dad6"); m.tube([(x + .4, y - .33, z + .28), (x + .4, y - .35, z + .28)], .2, "#4a4d50", n=8)
def citerne(m, x, y, z, c="#1f2225"): m.tube([(x, y, z + .9), (x, y, z + 2.1), (x, y, z + 2.4)], [.62, .62, .2], c, n=12); [m.boite((x + a - .05, y + b - .05, z), (x + a + .05, y + b + .05, z + .9), "#6f6a62") for a in (-.5, .5) for b in (-.5, .5)]
def parabole(m, x, y, z): m.tube([(x, y, z), (x, y, z + 1)], .04, "#8d9196", n=5); m.boule((x, y - .1, z + 1.2), (.55, .16, .55), "#d4d6d6", n=10, m=6)
@lieu
def tour_verre(): # bureaux : mur de verre, cadre clair, hall en retrait
    m = M(); W, H = 9.5, 29; m.boite((-W, -5.5, 4.2), (W, 7, H), "#e4e6e6", "mur0"); m.boite((-W + .4, -3.4, 0), (W - .4, 7, 4.2), "#3b4248"); m.baie(-W + 1, .2, 2 * W - 2, 3.6, -3.4, "#c9ccce", 9)
    for x in (-W + .5, -3.1, 3.1, W - .5): m.tube([(x, -5, 0), (x, -5, 4.2)], .32, "#e4e6e6", n=12)
    for i in range(7):
        z = 4.9 + i * 3.4; m.f([(-W + .7, -5.56, z), (W - .7, -5.56, z), (W - .7, -5.56, z + 2.7), (-W + .7, -5.56, z + 2.7)], "#2c5870", "vitre"); m.f([(W + .05, -4.6, z), (W + .05, 6, z), (W + .05, 6, z + 2.7), (W + .05, -4.6, z + 2.7)], "#2c5870", "vitre"); m.f([(-W - .05, 6, z), (-W - .05, -4.6, z), (-W - .05, -4.6, z + 2.7), (-W - .05, 6, z + 2.7)], "#2c5870", "vitre")
        m.boite((-W - .1, -5.95, z + 2.7), (W + .1, -5.5, z + 2.95), "#f0f1f0")
        for j in range(1, 11): x = -W + .7 + j * (2 * W - 1.4) / 11; m.boite((x - .03, -5.64, z), (x + .03, -5.54, z + 2.7), "#c9ccce")
    m.boite((2.2, -6.3, 4.2), (4.4, -5.4, H + 1.8), "#b5482e", "tole2"); m.boite((-W - .2, -6, H), (W + .2, 7.2, H + .8), "#f0f1f0"); m.boite((-4, 1, H + .8), (1.5, 6, H + 3.2), "#cfd2d0", "mur0"); citerne(m, 6, 4, H + .8); m.tube([(-2, 3, H + 3.2), (-2, 3, H + 8)], [.08, .03], "#c4484a", n=5); return m
@lieu
def immeuble_loggias(): # cinq niveaux, loggias encadrées de couleur, climatiseurs, commerces au pied
    m = M(); W, H = 8.5, 17.2; m.boite((-W, -5, 0), (W, 6, H), (1, 1, 1, 1), "mur"); m.boite((-W - .05, -5.1, 0), (W + .05, -4.9, 3.5), "#dedbd3", "mur0")
    for k, x in enumerate((-7.6, -2.4, 2.8)): m.rideau(x, .12, 4.6, 2.7, -5.1, ("#aeb3b7", "#3f6f9c", "#aeb3b7")[k])
    m.boite((-W - .3, -6.6, 3.25), (W + .3, -5, 3.5), "#e9e6e0")
    for i in range(4):
        z = 3.9 + i * 3.35
        for k, x in enumerate((-7.7, 2.9)): c = "#c9682c" if (i + k) % 2 else "#e6e3dc"; m.boite((x - .15, -5.9, z - .2), (x + 4.95, -5, z), c); m.boite((x - .15, -5.9, z + 2.6), (x + 4.95, -5, z + 2.8), c); m.boite((x - .15, -5.9, z), (x, -5, z + 2.6), c); m.boite((x + 4.8, -5.9, z), (x + 4.95, -5, z + 2.6), c); m.f([(x, -5.85, z), (x + 4.8, -5.85, z), (x + 4.8, -5.85, z + .95), (x, -5.85, z + .95)], "#5b8f96", "vitre"); m.baie(x + .5, z + .1, 1.7, 2.2, -5, "#f2f1ee", 2); m.baie(x + 2.8, z + .1, 1.4, 2.2, -5, "#f2f1ee", 2)
        m.baie(-1.1, z + .8, 2, 1.3, -5, "#f2f1ee", 2); clim(m, -.4, z + .05, -5)
        for s in (-1, 1): m.T = Matrix.Translation((s * W, .5, 0)) @ Matrix.Rotation(s * pi / 2, 4, "Z"); m.baie(-3.6, z + .8, 1.4, 1.3, 0, "#f2f1ee", 2); m.baie(1.6, z + .8, 1.4, 1.3, 0, "#f2f1ee", 2); clim(m, -.3, z + .4, 0); m.T = Matrix()
    m.boite((-W - .15, -5.2, H), (W + .15, 6.2, H + .9), "#e9e6e0"); m.boite((-2.5, 1, H + .9), (2.5, 5.5, H + 3.2), (1, 1, 1, 1), "mur"); citerne(m, 5.5, 3, H + .9); citerne(m, 7, 3.2, H + .9, "#2a4f7c"); parabole(m, -6, 0, H + .9); parabole(m, -7.2, 2, H + .9); return m
@lieu
def villa_cube(): # villa récente : deux cubes blancs, lames de bois, garde-corps de verre, portail plein
    m = M(); m.boite((-6.5, -3.5, 0), (3, 6, 3.4), "#f0eee9", "mur0"); m.boite((-3.6, -4.8, 3.4), (6.5, 5, 6.9), "#f0eee9", "mur0"); m.boite((3, -2.6, 0), (6.4, 5.4, 3.4), "#6d6a66", "pierre"); m.boite((-3.9, -5, 6.9), (6.8, 5.2, 7.3), "#3b3e42"); m.boite((-6.8, -3.8, 3.4), (-3.6, 6.2, 3.7), "#3b3e42")
    m.boite((-3.3, -4.92, 3.7), (-.4, -4.8, 6.6), "#7c4f2c", "bois"); m.baie(.4, 3.8, 5.4, 2.6, -4.8, "#33363a", 3); m.baie(-5.9, .3, 4.6, 2.6, -3.5, "#33363a", 3); m.boite((-.6, -3.62, 0), (.7, -3.5, 2.5), "#5a3a22", "bois"); m.baie(3.5, .9, 2.4, 1.5, -2.6, "#33363a", 2); m.balcon(-6.4, -3.6, -3.6, 1, 3.75, "#c9ccce")
    for s, x in ((1, 6.5), (-1, -6.5)): m.T = Matrix.Translation((x, 1, 0)) @ Matrix.Rotation(s * pi / 2, 4, "Z"); m.baie(-1.5, 4.4 if s > 0 else 1, 1.5, 1.4, 0, "#33363a", 2); clim(m, 1.2, 4.4 if s > 0 else 2.3, 0); m.T = Matrix()
    y = -8; m.boite((-7.5, y, 0), (-3, y + .22, 2.1), "#f0eee9", "mur0"); m.boite((2, y, 0), (7.5, y + .22, 2.1), "#f0eee9", "mur0"); m.boite((-7.5, y - .02, 2.1), (-3, y + .26, 2.2), "#3b3e42"); m.boite((2, y - .02, 2.1), (7.5, y + .26, 2.2), "#3b3e42"); m.boite((-3, y + .05, .08), (.8, y + .12, 2.1), "#2e3236", "tole2"); m.boite((1, y + .05, .08), (1.9, y + .12, 2.1), "#2e3236", "tole2")
    m.boite((-7.5, y, 0), (-7.3, 6.4, 2), "#f0eee9", "mur0"); m.boite((7.3, y, 0), (7.5, 6.4, 2), "#f0eee9", "mur0"); citerne(m, 4.6, 3.4, 7.3); m.boite((3.4, y - .06, 1.3), (4.2, y, 1.7), "#e9c37a", "lumiere"); return m
@lieu
def chantier(): # immeuble en construction : dalles, poteaux, parpaings, fers en attente, étais
    m = M(); c = "#a39a8c"; W, D = 7.6, 5.4
    for i in range(1, 4): m.boite((-W - .4, -D - .4, i * 3.1 - .22), (W + .4, D + .4, i * 3.1), c, "beton")
    for i in range(4):
        z = i * 3.1
        for x in (-W, -W / 3, W / 3, W):
            for y in (-D, 0, D):
                if i < 3: m.boite((x - .16, y - .16, z), (x + .16, y + .16, z + 2.9), c, "beton")
                else: [m.tube([(x + a, y + b, z), (x + a * 1.3, y + b * 1.3, z + 1.1)], .018, "#6b3a22", n=3, bouts=False) for a in (-.1, .1) for b in (-.1, .1)]
    for z, L_ in ((0, ((-W, D, W, D), (-W, -D, -W, D), (W, -D, W, D), (-W, -D, -W / 3, -D))), (3.1, ((-W, D, W, D), (W, 0, W, D), (W / 3, -D, W, -D))), (6.2, ((-W, D, 0, D),))):
        for x, y, X, Y in L_: h = 2.88 if z < 6 else 1.6; m.boite((min(x, X) - .08, min(y, Y) - .08, z), (max(x, X) + .08, max(y, Y) + .08, z + h), "#8f887b", "carreau")
    for x in (-5, -3.6, -1, .8, 4.4, 6): m.tube([(x, -D + .7, 3.1), (x, -D + .7, 5.9)], .05, "#8a6a42", n=5); m.tube([(x, -D + 2.4, 0), (x, -D + 2.4, 2.88)], .05, "#8a6a42", n=5)
    m.boite((-1.6, -D - 2.6, 0), (.6, -D - 1.3, .75), "#8f887b", "carreau"); m.boule((3.6, -D - 2.2, 0), (1.7, 1.2, .95), "#c79a63", "uni", 12, 6, demi=True)
    for i in range(6): m.f([(-1.6 + i * .5, -1.6, 0 + i * .5), (-1.1 + i * .5, -1.6, 0 + i * .5), (-1.1 + i * .5, -.5, 0 + i * .5), (-1.6 + i * .5, -.5, 0 + i * .5)], c, "beton")
    return m
@lieu
def kiosque_1(): # kiosque de transfert d'argent, sans marque
    m = M(); c = "#e6b41e"; m.boite((-.95, -.8, .1), (.95, .8, 2.2), c, "tole2"); m.boite((-1.15, -1.2, 2.2), (1.15, .95, 2.32), "#23418c"); m.boite((-.7, -.82, 1.0), (.7, -.79, 1.9), "#14181c"); m.boite((-.8, -1.12, .94), (.8, -.8, 1.0), "#8a6a48", "bois"); m.boite((-.95, -1.22, 2.32), (.95, -1.16, 2.75), "#23418c"); m.boite((-.75, -1.24, 2.45), (.75, -1.21, 2.6), "#f2efe6"); m.boite((-1, -.85, 0), (1, .85, .1), "#8f8c84"); return m
@lieu
def kiosque_2():
    m = M(); c = "#2f8a4c"; m.boite((-.95, -.8, .1), (.95, .8, 2.2), c, "tole2"); m.boite((-1.15, -1.2, 2.2), (1.15, .95, 2.32), "#e8e4da"); m.boite((-.7, -.82, 1.0), (.7, -.79, 1.9), "#14181c"); m.boite((-.8, -1.12, .94), (.8, -.8, 1.0), "#8a6a48", "bois"); m.boite((-.95, -1.22, 2.32), (.95, -1.16, 2.75), "#c83a34"); m.boite((-.75, -1.24, 2.45), (.75, -1.21, 2.6), "#f2efe6"); m.boite((-1, -.85, 0), (1, .85, .1), "#8f8c84"); return m

# ---- Immeubles étroits qui comblent les rues : peu de faces, silhouettes variées
def cote(m, W, y0, y1, z, h=1.3, n=2): # fenêtres simples sur les deux pignons
    l = (y1 - y0) / n
    for s in (-1, 1):
        for i in range(n):
            a, b = y0 + l * i + l * .3, y0 + l * i + l * .7; q = [(s * (W + .03), a, z), (s * (W + .03), b, z), (s * (W + .03), b, z + h), (s * (W + .03), a, z + h)]; m.f(q if s > 0 else q[::-1], "#2c3f4c", "vitre")
def vitrine(m, x, l, z, h, y, cadre="#f0eee9"): # une fenêtre : cadre en saillie et verre
    m.boite((x - .08, y - .07, z - .08), (x + l + .08, y, z), cadre); m.boite((x - .08, y - .07, z + h), (x + l + .08, y, z + h + .08), cadre); m.f([(x, y - .04, z), (x + l, y - .04, z), (x + l, y - .04, z + h), (x, y - .04, z + h)], "#2c4a5a", "vitre"); m.boite((x + l / 2 - .03, y - .07, z), (x + l / 2 + .03, y - .03, z + h), cadre)
@lieu
def immeuble_etroit_1(): # R+2 : deux boutiques au pied, balcons filants, toit-terrasse avec citerne
    m = M(); W, H = 4.4, 10.1; m.boite((-W, -4, 0), (W, 5, H), (1, 1, 1, 1), "mur"); m.boite((-W - .04, -4.08, 0), (W + .04, -3.95, 3.2), "#d9d3c4", "mur0")
    for x, c in ((-3.9, "#3f6f9c"), (.35, "#b5482e")): m.rideau(x, .1, 3.5, 2.5, -4.1, c); m.boite((x - .1, -4.16, 2.68), (x + 3.6, -4.06, 3.14), c)
    for i in range(2):
        z = 3.3 + i * 3.3; m.boite((-W, -5.25, z), (W, -4, z + .16), "#e9e6e0"); m.boite((-W, -5.25, z + .16), (W, -5.15, z + .95), (1, 1, 1, 1), "mur"); m.boite((-W, -5.32, z + .95), (W, -5.08, z + 1.03), "#e9e6e0")
        for x in (-3.5, .9): vitrine(m, x, 1.5, z + .3, 2.2, -4)
        vitrine(m, -1.2, 1.0, z + 1.1, 1.1, -4); cote(m, W, -3.6, 4.6, z + 1.0)
    for x in (-W + .12, W - .12): m.boite((x - .12, -5.25, 3.3), (x + .12, -5.05, H), "#e9e6e0")
    m.boite((-W - .1, -5.35, H - .1), (W + .1, 5.1, H + .1), "#e9e6e0"); m.boite((-W, -4, H + .1), (W, -3.85, H + .8), (1, 1, 1, 1), "mur"); m.boite((-W, 4.85, H + .1), (W, 5, H + .8), (1, 1, 1, 1), "mur"); m.boite((1, 1.8, H), (W, 4.8, H + 2.5), (1, 1, 1, 1), "mur"); citerne(m, -2.6, 3, H + .1); parabole(m, -3.4, -2, H + .1); return m
@lieu
def immeuble_etroit_2(): # R+4 : lame de couleur verticale, bandes de fenêtres
    m = M(); W, H = 4.6, 16.6; m.boite((-W, -4, 0), (W, 5.4, H), (1, 1, 1, 1), "mur"); m.boite((-W - .04, -4.1, 0), (W + .04, -3.95, 3.3), "#4a4d52", "pierre"); m.rideau(-4.1, .1, 4.4, 2.7, -4.12, "#aeb3b7"); vitrine(m, 1.0, 3.0, .3, 2.5, -4.1, "#c9ccce"); m.boite((-W - .1, -5.2, 3.2), (W + .1, -4, 3.42), "#e9e6e0")
    m.boite((2.2, -4.6, 3.42), (3.3, -4, H + 1.6), "#b5482e", "mur0")
    for i in range(4):
        z = 3.9 + i * 3.2; m.boite((-W + .3, -4.9, z - .35), (1.9, -4, z - .2), "#e9e6e0"); m.boite((-W + .3, -4.9, z - .2), (1.9, -4.82, z + .65), "#5b8f96", "vitre"); vitrine(m, -3.9, 2.1, z, 2.1, -4); vitrine(m, -1.0, 2.1, z, 2.1, -4); cote(m, W, -3.6, 5, z + .5, 1.4)
        if i % 2: clim(m, 3.5, z + .3, -4)
    m.boite((-W - .12, -4.2, H), (W + .12, 5.5, H + .7), "#e9e6e0"); m.boite((-3.5, .5, H + .7), (.5, 4.5, H + 3), (1, 1, 1, 1), "mur"); citerne(m, 2.8, 2.6, H + .7, "#2a4f7c"); m.tube([(-2, 2.5, H + 3), (-2, 2.5, H + 6.5)], [.06, .03], "#c4484a", n=4); return m
@lieu
def immeuble_bureaux(): # R+6 : trame de béton clair, verre sombre, rez-de-chaussée en retrait
    m = M(); W, H = 6.6, 23.2; m.boite((-W + .5, -3, 0), (W - .5, 6, 3.8), "#3b4248"); m.boite((-W, -4.6, 3.8), (W, 6.2, H), "#33505f", "vitre")
    for x in (-W + .4, -W / 3, W / 3, W - .4): m.boite((x - .25, -4.6, 0), (x + .25, -4.1, 3.8), "#e6e2d8", "mur0")
    for i in range(7): z = 3.8 + i * 3.2; m.boite((-W - .22, -4.95, z - .35), (W + .22, 6.4, z + .55), "#e6e2d8" if i % 3 else "#c98a4a", "mur0")
    for k in range(7): x = -W + k * W / 3; m.boite((x - .14, -4.9, 3.8), (x + .14, -4.55, H), "#e6e2d8", "mur0")
    m.boite((-W - .25, -5, H), (W + .25, 6.45, H + .9), "#e6e2d8", "mur0"); m.boite((-3, 1, H + .9), (3, 5.6, H + 3.6), "#cfd2d0", "mur0"); citerne(m, 4.8, 3.6, H + .9); parabole(m, -5, 0, H + .9); return m
@lieu
def immeuble_barre(): # logements : R+5 long, loggias régulières, cages d'escalier colorées
    m = M(); W, H = 11, 18.6; m.boite((-W, -4.4, 0), (W, 5, H), (1, 1, 1, 1), "mur")
    for x in (-5.5, 5.5): m.boite((x - 1.3, -4.9, 0), (x + 1.3, -4.4, H + 1.4), "#c9682c", "mur0"); m.boite((x - .7, -4.95, .1), (x + .7, -4.88, 2.4), "#2e3236", "tole2")
    for i in range(6):
        z = .6 + i * 3.05
        for x in (-10.4, -3.7, .7, 7.3): m.boite((x, -5.3, z - .2), (x + 3, -4.4, z), "#e9e6e0"); m.boite((x, -5.3, z), (x + 3, -5.2, z + .9), "#e9e6e0"); m.f([(x + .3, -4.44, z + .05), (x + 2.7, -4.44, z + .05), (x + 2.7, -4.44, z + 2.2), (x + .3, -4.44, z + 2.2)], "#2c4a5a", "vitre")
        for x in (-9.6, -6, -2.4, 1.2, 4.8, 8.4): m.f([(x + 1.3, 5.04, z + .7), (x, 5.04, z + .7), (x, 5.04, z + 2), (x + 1.3, 5.04, z + 2)], "#2c3f4c", "vitre")
        for x in (-5.5, 5.5): m.f([(x - .4, -4.94, z + 1.9), (x + .4, -4.94, z + 1.9), (x + .4, -4.94, z + 2.6), (x - .4, -4.94, z + 2.6)], "#2c3f4c", "vitre")
        cote(m, W, -3.6, 4.4, z + .7)
    m.boite((-W - .15, -4.55, H), (W + .15, 5.15, H + .7), "#e9e6e0"); [citerne(m, x, 2.5, H + .7, c) for x, c in ((-8, "#1f2225"), (-1, "#2a4f7c"), (8, "#1f2225"))]; parabole(m, -4, 0, H + .7); parabole(m, 3, 1, H + .7); return m
