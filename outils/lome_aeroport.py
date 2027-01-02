# Suite de lome_videos.py : l'aéroport de Lomé-Tokoin, d'après la vidéo du 2 janvier 2027 (aérogare au grand toit débordant, colonnes inclinées, hangars, tour, engins).
# Repère de l'aérogare : x le long de la façade (x = -(s - 870)), façade côté ville en y = 0, côté avions en y = 50 ; étage d'embarquement à 5,2 m.
GA, ETA, BL = 50., 5.2, "#f4f5f4"
ROUGE, NAVY, GRIS, VERRE_A = "#c8202a", "#17407f", "#c9cdcf", "#24465a"
def q_(m, P, c, k="uni", lisse=False): m.f(P, c, k, lisse=lisse)
def toit_z(y): # profil du grand toit : la rive côté ville se relève
    return 12.9 + 4.4 * max(0., (18 - y) / 34) ** 1.7 + .5 * max(0., (y - 36) / 22) ** 2
def signal(m, t, x, y, z, h=.5, fond=NAVY, c="#ffffff", dos=False, marge=.35): # panneau suspendu : texte face à -y (et au dos)
    l = len(t) * h * .62 + 2 * marge; m.boite((x - l / 2, y - .06, z), (x + l / 2, y + .06, z + h * 2), fond); T0 = m.T; lettres(m, t, x, z + h * .55, h, y - .065, c, "lumiere")
    if dos: m.T = T0 @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(pi, 4, "Z"); lettres(m, t, 0, z + h * .55, h, -.065, c, "lumiere"); m.T = T0
def banc(s, x, y, a, n, c="#3a4652", z=0., part=.34, graine=0): # rangée de sièges d'attente
    m = s.la(x, y, a, z); p = .62; L = n * p; m.boite((-L / 2, -.06, .30), (L / 2, .06, .37), "#8b9196", "dore"); R_ = random.Random(graine + int(x * 3 + y * 7))
    for u in (-L / 2 + .3, L / 2 - .3): m.boite((u - .04, -.28, 0), (u + .04, .28, .05), "#8b9196", "dore"); m.boite((u - .03, -.03, .05), (u + .03, .03, .3), "#8b9196", "dore")
    for i in range(n):
        u = -L / 2 + p * (i + .5); m.boite((u - .26, -.24, .38), (u + .26, .26, .45), c); m.f([(u - .26, -.24, .46), (u + .26, -.24, .46), (u + .26, -.40, .98), (u - .26, -.40, .98)], c); m.f([(u + .26, -.30, .46), (u - .26, -.30, .46), (u - .26, -.45, .97), (u + .26, -.45, .97)], "#22282e")
        if R_.random() < part: s.poste(x + cos(a) * u, y + sin(a) * u, a, "voyageur", i, z, .46)
        if R_.random() < .22: valise(m, u, .62, R_)
    s.dur(-L / 2, -.35, L / 2, .25, .9)
def valise(m, x, y, R_): h = R_.uniform(.5, .72); c = R_.choice(["#1f2a44", "#8c1f2a", "#2a2c2e", "#3a6a5a", "#c98a2a", "#6a7076"]); m.boite((x - .2, y - .13, .05), (x + .2, y + .13, h), c); m.tube([(x - .12, y + .11, h), (x - .12, y + .11, h + .32), (x + .12, y + .11, h + .32), (x + .12, y + .11, h)], .012, "#8b9196", n=4, bouts=False)
def corde(s, P, z=0.): # potelets et sangles des files d'attente
    m = s.la(0, 0, 0, z)
    for p in P: m.tube([(*p, 0), (*p, .03), (*p, .035), (*p, .95)], [.17, .17, .03, .03], "#b9bec2", "dore", 8)
    for a, b in zip(P, P[1:]): m.f([(*a, .82), (*b, .82), (*b, .88), (*a, .88)], "#1d4f9a")
def guichet_enr(s, x, y, n, ecran_="#f08a1e"): # comptoir d'enregistrement : le voyageur est du côté -y
    m = s.la(x, y, 0); m.boite((-.95, -.35, 0), (.55, .30, 1.02), "#eceeee"); m.boite((-1.0, -.42, 1.02), (.6, .34, 1.08), "#2b2f33", "granit"); m.f([(-.9, -.355, .15), (.5, -.355, .15), (.5, -.355, .9), (-.9, -.355, .9)], "#1c4f8f"); m.f([(-.9, -.36, .9), (.5, -.36, .9), (.5, -.36, .96), (-.9, -.36, .96)], ecran_, "lumiere")
    m.boite((.66, -.5, .1), (1.5, 2.6, .34), "#2a2d30"); m.f([(.72, -.5, .345), (1.44, -.5, .345), (1.44, 2.6, .345), (.72, 2.6, .345)], "#17181a"); m.boite((.6, -.5, 0), (.68, 2.6, .5), "#c9cdcf", "dore"); m.boite((1.48, -.5, 0), (1.56, 2.6, .5), "#c9cdcf", "dore") # tapis et balance
    m.boite((-1.0, -.12, 2.75), (1.56, 0, 3.55), "#16181b"); m.f([(-.92, -.13, 2.82), (1.48, -.13, 2.82), (1.48, -.13, 3.48), (-.92, -.13, 3.48)], "#123a6a", "lumiere"); lettres(m, str(n), -.55, 2.94, .42, -.14, "#ffd23a", "lumiere"); [m.boite((-.1, -.14, 2.96 + i * .2), (-.1 + 1.2 - .25 * i, -.135, 3.05 + i * .2), "#dfeaf5", "lumiere") for i in range(2)]; m.boite((.2, -.1, 3.55), (.3, 0, 4.6), "#c9cdcf")
    ecran(m, -.2, .12, 1.08, pi, .46); s.dur(-1, -.42, 1.56, .34, 1.1)
def tapis_bagages(s, x, y, L, n, G=1.2): # carrousel ovale : bande noire, flancs colorés, valises
    m = s.la(x, y); c = ("#2c7a3c", ROUGE)[n % 2]; r = 2.1; H = [(L / 2 - r + r * cos(t), r * sin(t)) for t in [-pi / 2 + i * pi / 8 for i in range(9)]]; P = H + [(-a, -b) for a, b in H]; e = lambda p, k: (p[0] * (1 - k / (L / 2)) if False else p[0] - k * (1 if p[0] > 0 else -1) * min(1, abs(abs(p[0]) - (L / 2 - r)) / r), p[1] * (1 - k / r))
    for a, b in zip(P, P[1:] + P[:1]):
        A, B = e(a, G), e(b, G); m.f([(*a, 0), (*b, 0), (*b, .40), (*a, .40)], c); m.f([(*a, .40), (*b, .40), (*e(b, .12), .46), (*e(a, .12), .46)], GRIS, "dore"); m.f([(*e(a, .12), .46), (*e(b, .12), .46), (*B, .62), (*A, .62)], "#1b1c1e"); m.f([(*A, .62), (*B, .62), (*e(b, G + .2), .95), (*e(a, G + .2), .95)], GRIS, "dore")
    m.f([(*e(p, G + .2), .95) for p in P], "#dfe2e3"); R_ = random.Random(n)
    for i in range(0, len(P), 2): a, b = P[i], P[(i + 1) % len(P)]; u, v = e(a, .65); m.T = m.T; h = R_.uniform(.18, .3); m.boite((u - .3, v - .22, .54), (u + .3, v + .22, .54 + h), R_.choice(["#1f2a44", "#8c1f2a", "#2a2c2e", "#3a6a5a", "#c98a2a", "#5a4a8a"]))
    for u in [(-L / 2 + r) + k * (L - 2 * r) / 6 for k in range(7)]:
        for w in (-1, 1): h = R_.uniform(.18, .32); R_.random() < .55 and m.boite((u - .32, w * (r - .65) - .2, .54), (u + .32, w * (r - .65) + .2, .54 + h), R_.choice(["#1f2a44", "#8c1f2a", "#2a2c2e", "#3a6a5a", "#c98a2a", "#5a4a8a"]))
    m.boite((-1.1, -.12, .95), (1.1, .12, 2.9), "#16181b"); m.f([(-1, -.125, 2.0), (1, -.125, 2.0), (1, -.125, 2.8), (-1, -.125, 2.8)], "#123a6a", "lumiere"); lettres(m, "Tapis %d" % n, 0, 2.2, .36, -.13, "#ffd23a", "lumiere"); s.dur(-L / 2, -r, L / 2, r, 1.)
def tableau_vols(m, x, y, z, titre, L): # grand tableau des vols, face à -y
    l, h = 8.4, .42; H = h * (len(L) + 1.6); m.boite((x - l / 2 - .15, y - .1, z - .15), (x + l / 2 + .15, y + .1, z + H + .1), "#101214"); m.f([(x - l / 2, y - .105, z), (x + l / 2, y - .105, z), (x + l / 2, y - .105, z + H), (x - l / 2, y - .105, z + H)], "#0d2444", "lumiere"); lettres(m, titre, x, z + H - .62, .4, y - .11, "#ffffff", "lumiere")
    for i, (a, b, c, d) in enumerate(L):
        w = z + H - 1.15 - i * h
        for t, u, k in ((a, -3.45, "#ffd23a"), (b, -.9, "#eef4fa"), (c, 1.75, "#ffd23a"), (d, 3.3, "#7ee08a")): lettres(m, t, x + u, w, .22, y - .11, k, "lumiere")
def boutique_(s, x0, x1, y0, y1, z, nom, genre, c, h=3.4): # boutique vitrée, entrée du côté -y
    m = s.i; m.T = Matrix(); e = .1; bl = "#f0efec"; dx = (x1 - x0); pc = x0 + dx * .5
    for A, B in (((x0, y0, z), (x0 + e, y1, z + h)), ((x1 - e, y0, z), (x1, y1, z + h)), ((x0, y1 - e, z), (x1, y1, z + h))): m.boite(A, B, bl); s.bloc(A, B)
    for a, b in ((x0, pc - 1.3), (pc + 1.3, x1)):
        s.v.T = Matrix(); s.v.f([(a, y0 + .05, z + .1), (b, y0 + .05, z + .1), (b, y0 + .05, z + h - .7), (a, y0 + .05, z + h - .7)], "#4a6a78", "vitre"); m.boite((a, y0, z), (b, y0 + e, z + .1), "#3a3f44"); s.bloc((a, y0, z), (b, y0 + e, z + h))
    m.boite((x0, y0 - .06, z + h - .7), (x1, y0 + .1, z + h), c); lettres(m, nom, (x0 + x1) / 2, z + h - .52, .36, y0 - .07, "#ffffff", "lumiere"); m.f([(x0, y1, z + h), (x1, y1, z + h), (x1, y0, z + h), (x0, y0, z + h)], "#f7f6f2"); n = max(2, int(dx / 2.5))
    for i in range(n): u = x0 + dx * (i + .5) / n; m.f([(u - .5, y0 + 2.2, z + h - .01), (u + .5, y0 + 2.2, z + h - .01), (u + .5, y0 + 1.9, z + h - .01), (u - .5, y0 + 1.9, z + h - .01)], "#fff6e2", "lumiere")
    s.lampe((x0 + x1) / 2, (y0 + y1) / 2, z + h - .5, .9, "#fff0d4"); R_ = random.Random(int(x0 * 3 + y0)); P = {"mode": ["#c8202a", "#17407f", "#e6c25a", "#f4f1ea", "#2a2c2e", "#3a8a5a"], "parfum": ["#e8b8c8", "#c9a24a", "#9ac4d8", "#f0e8d8", "#6a3a6a"], "presse": ["#c8202a", "#f2c21a", "#1f6ab0", "#f4f1ea", "#2a8a4a"], "cafe": ["#5a3620"]}[genre]
    if genre == "cafe":
        m = s.la(pc, y1 - 1.9); comptoir(s, pc, y1 - 1.9, pi, dx - 2.4, "#4a2e1c", z=z, led="#ffb25a", pompes=False) if False else comptoir(s, pc, y1 - 1.9, 0, dx - 2.4, "#4a2e1c", z=z, led="#ffb25a", pompes=False); etagere_bar(s, pc, y1 - .12, 0, min(4.4, dx - 2.6), z=z); s.poste(pc, y1 - 1.1, pi, "barman", 0, z)
        for i in range(max(1, int((dx - 2) / 2.6))): table(s, x0 + 1.5 + i * 2.6, y0 + 1.3, 0, .7, .7, rond=True, z=z); [chaise(s, x0 + 1.5 + i * 2.6 + k * .75, y0 + 1.3, k * pi / 2, role="table", g=i + int(x0), z=z) for k in (-1, 1)]
        s.geste("menu", pc, y1 - 2.7, 0, "Commander", z); return
    m = s.la(0, 0); [m.boite((a, b, z), (A, B, z + 1.9), "#e6e3dc") for a, b, A, B in ()]
    for r, (a, b, y) in enumerate(((x0 + .25, x1 - .25, y1 - .45), (x0 + .9, pc - 1.5, y0 + 2.4), (pc + 1.5, x1 - .9, y0 + 2.4))):
        if b - a < 1: continue
        y = min(y, y1 - 2.2) if r else y; hh = 2.3 if r == 0 else 1.25; m.boite((a, y - .22, z), (b, y + .25, z + .25), "#d8d5cd"); s.bloc((a, y - .25, z), (b, y + .25, z + hh)); m.boite((a, y + .18 if r == 0 else y - .02, z), (b, y + .25 if r == 0 else y + .02, z + hh), "#cfccc4")
        for w in [z + .25 + k * .5 for k in range(int((hh - .2) / .5))]:
            m.boite((a, y - .22, w), (b, y + .22, w + .03), "#c9b48a", "bois"); k = a + .15
            while k < b - .2: l = R_.uniform(.14, .34); g = R_.uniform(.18, .36); m.boite((k, y - .16, w + .03), (k + l, y + .05, w + .03 + g), R_.choice(P)); k += l + R_.uniform(.03, .1)
    m = s.la(x1 - 1.6, y0 + 1.1, 0, z); s.poste(x1 - 1.6, y1 - 1.1, pi, "caisse", 0, z)
def colonne_(s, x, y, z0, z1, r=.42, arbre=True): # grande colonne blanche, quatre branches en haut
    m = s.la(x, y); m.tube([(0, 0, z0), (0, 0, z1 - (2.4 if arbre else 0))], r, "#fafaf8", n=18, bouts=False); m.tube([(0, 0, z0), (0, 0, z0 + .25)], r + .04, "#b9bec2", "dore", 18); s.bloc((x - r, y - r, z0), (x + r, y + r, z1))
    if arbre: [m.tube([(0, 0, z1 - 2.5), (u * 2.3, v * 2.3, z1 + .1)], [.2, .12], "#fafaf8", n=7, bouts=False) for u in (-1, 1) for v in (-1, 1)]
def escalator(s, x0, x1, y0, y1, za, zb): # deux escaliers mécaniques et un escalier, montée le long de x
    m = s.i; m.T = Matrix(); n = 22; up = zb > za; f = lambda x: za + (zb - za) * (x - x0) / (x1 - x0); s.rampe(x0, y0, x1, y1, za, zb, "x"); w = (y1 - y0) / 3
    for j in range(3):
        a, b = y0 + j * w, y0 + (j + 1) * w; c = "#8f959a" if j < 2 else "#dcdedd"
        for i in range(n): u, v = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; lo, hi = sorted((f(u), f(v))); k = hi if up else hi; m.f([(u, a + .1, k), (v, a + .1, k), (v, b - .1, k), (u, b - .1, k)], c, "dore" if j < 2 else "granit"); xx = u if up else v; m.f([(xx, a + .1, lo), (xx, b - .1, lo), (xx, b - .1, hi), (xx, a + .1, hi)], "#5a6066" if j < 2 else "#b9bbb9")
    for j in range(4):
        y = y0 + j * w; P = [(x0 - .6, y, za + .05), (x0, y, za + .05), (x1, y, zb + .05), (x1 + .6, y, zb + .05)]; m.f([(x0, y, za - .4), (x1, y, zb - .4), (x1, y, zb + .02), (x0, y, za + .02)], "#c9cdcf", "dore"); s.v.T = Matrix(); s.v.f([(x0, y, za + .05), (x1, y, zb + .05), (x1, y, zb + .9), (x0, y, za + .9)], "#6a8a98", "vitre"); m.tube([(p[0], p[1], p[2] + .92) for p in P], .05, "#17181a", n=6)
def garde_(s, a, b, z): # garde-corps de verre
    s.v.T = Matrix(); s.v.f([(*a, z + .05), (*b, z + .05), (*b, z + 1.05), (*a, z + 1.05)], "#6a8a98", "vitre"); m = s.la(0, 0); m.tube([(*a, z + 1.08), (*b, z + 1.08)], .035, "#c9cdcf", "dore", 6); s.bloc((min(a[0], b[0]) - .05, min(a[1], b[1]) - .05, z), (max(a[0], b[0]) + .05, max(a[1], b[1]) + .05, z + 1.1))
VILLES = ["Accra", "Abidjan", "Cotonou", "Lagos", "Dakar", "Paris", "Bruxelles", "Niamey", "Ouagadougou", "Addis-Abeba", "Libreville", "Casablanca", "Kara", "Bamako"]
PASSERELLES = [9 - (s - 870) for s in (714, 766, 818, 870, 922, 974, 1026)]
def aeroport():
    s = Place(); s.genre = "aeroport"; W = 180.; m = s; f0, f1 = .08, ETA
    # --- trottoir, sol brillant
    s.sol(-W - 6, -23, W + 6, 0, .06, "#c9c4b8", "carreau", dehors=True); s.boite((-W - 6, -23.3, 0), (W + 6, -23, .16), "#e2ded2", "beton"); [s.boite((x, -23.32, 0), (x + 1.5, -22.98, .165), ROUGE) for x in range(-180, 180, 3)]
    for x0 in range(-180, 180, 30): s.sol(x0, 0, x0 + 30, GA, f0, "#eef0ef", "carreau", marche=False)
    s.sols.append([-W, 0, W, GA, f0, f0, 0])
    # --- le grand toit : tôle claire à joints debout, rive épaisse, dessous blanc, bande vitrée
    Y = [-16, -12, -8, -4, 0, 6, 12, 20, 28, 36, 44, 50, 56]; X0, X1 = -W - 9, W + 9
    for a, b in zip(Y, Y[1:]):
        za, zb = toit_z(a), toit_z(b)
        for x0, x1 in zip(range(-189, 189, 54), range(-135, 243, 54)): s.f([(x0, a, za + .55), (x1, a, za + .55), (x1, b, zb + .55), (x0, b, zb + .55)], "#d3d7d9", "tole2", lisse=True)
        s.f([(X1, a, za), (X0, a, za), (X0, b, zb), (X1, b, zb)], "#f1f2f0"); [s.f([(x, a, za), (x, b, zb), (x, b, zb + .6), (x, a, za + .6)][::g], "#e9ebeb") for x, g in ((X1, 1), (X0, -1))]
    for y, g in ((Y[0], -1), (Y[-1], 1)): z = toit_z(y); s.boite((X0, y - .15, z - .25), (X1, y + .15, z + .75), "#eceeee"); s.boite((X0, y + g * .16 - .02, z + .1), (X1, y + g * .16 + .02, z + .22), "#9fd0e0", "phare")
    for x in range(-162, 180, 36): za, zb = toit_z(20) + 1.0, toit_z(36) + .9; s.f([(x, 20, za), (x + 18, 20, za), (x + 18, 36, zb), (x, 36, zb)], "#3a6478", "vitre"); [s.boite((u - .1, 20, za - .6), (u + .1, 36, za + .06), "#f4f5f4") for u in (x, x + 6, x + 12, x + 18)]; s.boite((x, 19.8, za - .6), (x + 18, 20.05, za + .06), "#f4f5f4"); s.boite((x, 35.9, zb - .6), (x + 18, 36.1, zb + .1), "#f4f5f4")
    for x in range(-150, 181, 50): s.boite((x - 2, 41, 12.8), (x + 2, 46, 15.0), "#c2c6c8", "tole")
    nom = "AÉROPORT INTERNATIONAL GNASSINGBÉ EYADÉMA"; z = toit_z(-16) + 1.0; s.boite((-62, -15.95, z - .25), (62, -15.8, z - .1), "#8b9196"); lettres(s, nom, 0, z, 2.5, -15.9, ROUGE); [s.boite((x - .05, -15.95, z - .3), (x + .05, -15.2, z + .05), "#8b9196") for x in range(-60, 61, 6)]
    s.T = Matrix.Translation((0, 56, 0)) @ Matrix.Rotation(pi, 4, "Z"); z = toit_z(56) + 1.0; lettres(s, "AÉROPORT INTERNATIONAL GNASSINGBÉ EYADÉMA", 0, z, 2.3, 0, ROUGE); s.T = Matrix()
    # --- colonnes inclinées de la façade
    for i in range(25):
        x = -W + 12 + i * (2 * W - 24) / 24; s.tube([(x, -8.6, 0), (x, -12.6, toit_z(-12.6) + .1)], [.34, .26], "#fbfbf9", n=14, bouts=False); s.tube([(x, -8.6, 0), (x, -8.63, .5)], .42, "#9aa0a4", "dore", 14, bouts=False); s.bloc((x - .35, -9.3, 0), (x + .35, -8.2, 3)); s.tube([(x, -10.6, 8.6), (x, -5.4, toit_z(-5) - .1)], .12, "#fbfbf9", n=8, bouts=False)
    # --- façade côté ville : rez-de-chaussée vitré et portes, puis la grande verrière penchée
    dep, arr = [-130, -100, -70, -40, -10], [75, 105, 135]; portes = sorted(dep + arr); B = []; u = 0.
    for p in portes:
        a, b = p + W - 2.6, p + W + 2.6; B += [(u + .3, a - .3, .25, 4.1, "v"), (a, b, 0, 3.3, "p"), (a, b, 3.35, 4.1, "v")]; u = b
    B.append((u + .3, 2 * W - .3, .25, 4.1, "v")); s.paroi((-W, 0), (W, 0), 0, 4.6, "#e8eaea", "#f1f2f0", B, pas=3.0, verre=VERRE_A, cadre="#23282c")
    Z = [4.6, 7.4, 10.2, toit_z(-4.5)]; yp = lambda z: -(z - 4.6) * .46; s.v.T = Matrix()
    for a, b in zip(Z, Z[1:]):
        for k in range(24): x0, x1 = -W + k * 15, -W + (k + 1) * 15; s.v.f([(x0, yp(a), a), (x1, yp(a), a), (x1, yp(b), b), (x0, yp(b), b)], VERRE_A, "vitre")
        s.boite((-W, yp(a) - .16, a - .09), (W, yp(a) + .12, a + .09), "#23282c")
    for k in range(121): x = -W + k * 3; e = .09 if k % 5 == 0 else .045; P = [(x, yp(4.6), 4.6), (x, yp(Z[-1]), Z[-1])]; s.boite((x - e, P[0][1] - .14, 4.55), (x + e, P[0][1] + .1, 4.65), "#23282c"); s.f([(x - e, P[0][1] - .14, P[0][2]), (x + e, P[0][1] - .14, P[0][2]), (x + e, P[1][1] - .14, P[1][2]), (x - e, P[1][1] - .14, P[1][2])], "#23282c"); [s.f([(x + g * e, P[0][1] - .14, P[0][2]), (x + g * e, P[0][1] + .1, P[0][2]), (x + g * e, P[1][1] + .1, P[1][2]), (x + g * e, P[1][1] - .14, P[1][2])], "#23282c") for g in (-1, 1)]
    s.bloc((-W, -2.5, 4.7), (W, .2, 13))
    for L, t, c1, c2 in ((dep, "DÉPART", NAVY, "#ffffff"), (arr, "ARRIVÉE", ROUGE, "#ffffff")): # auvents des portes
        for p in L:
            s.boite((p - 6, -5.4, 3.5), (p + 6, -.1, 3.72), "#f4f5f4"); s.boite((p - 6.05, -5.5, 3.45), (p + 6.05, -5.4, 4.15), c1); lettres(s, t, p, 3.6, .42, -5.51, c2, "phare"); [s.tube([(p + u, -5.0, 0), (p + u, -5.0, 3.5)], .08, "#d8dbdc", "dore", 8) for u in (-5.5, 5.5)]; [s.bloc((p + u - .1, -5.1, 0), (p + u + .1, -4.9, 3.4)) for u in (-5.5, 5.5)]; s.boite((p - 5.6, -3, 3.46), (p + 5.6, -2.8, 3.5), "#fff2d0", "phare")
    for i in range(6): a = 62 + i * 18.; c = (ROUGE, "#f4f5f4")[i % 2]; s.f([(a, -14, 4.3), (a + 9, -14, 5.0), (a + 9, -6.2, 5.0), (a, -6.2, 4.3)], c, "toile"); s.f([(a + 9, -14, 5.0), (a + 18, -14, 4.3), (a + 18, -6.2, 4.3), (a + 9, -6.2, 5.0)], (ROUGE, "#f4f5f4")[(i + 1) % 2], "toile"); [(s.tube([(a, y, 0), (a, y, 4.3)], .07, "#8b9196", n=7), s.bloc((a - .1, y - .1, 0), (a + .1, y + .1, 3))) for y in (-13.8, -6.4)]
    # --- pignons
    for x, a, b in ((-W, (-W, GA), (-W, 0)), (W, (W, 0), (W, GA))):
        s.paroi(a, b, 0, 12.6, "#eceeee", "#f1f2f0", [(4, 22, 1, 4.2, "v"), (28, 46, 1, 4.2, "v"), (4, 46, 6.2, 11.4, "v")], pas=2.4, verre=VERRE_A, cadre="#23282c"); s.f([(x, yp(4.6), 4.6), (x, 0, 4.6), (x, 0, 12.6), (x, -4.5, toit_z(-4.5))], "#eceeee"); s.f([(x, -4.5, toit_z(-4.5)), (x, 0, 12.6), (x, GA, 12.6), (x, GA, toit_z(GA)), (x, 0, toit_z(0))], "#eceeee")
    # --- côté avions : socle technique, bande bleue, longue baie penchée vers la piste
    B = [(a, b, 0, 3.2, "p") for a, b in ((24, 29), (W - 2.5, W + 2.5), (2 * W - 29, 2 * W - 24))]; s.paroi((W, GA), (-W, GA), 0, 4.5, "#dfe3e4", "#f1f2f0", B, cadre="#2a2f33"); s.boite((-W, GA - .2, 4.5), (W, GA + .35, 5.9), "#1f8fa0")
    for x in range(-168, 170, 12): abs(x) > 6 and abs(abs(x) - 153) > 5 and (s.boite((x - 2.4, GA + .1, 0), (x + 2.4, GA + .17, 3.6), "#8f979b", "rideau", 0, [(0, 0), (4.8, 0), (4.8, 3.6), (0, 3.6)]))
    za, zb = 5.9, 11.6; gates = PASSERELLES; u = -W
    for p in sorted(gates) + [None]:
        a, b = (p - 1.7, p + 1.7) if p is not None else (W, W); k = max(1, round((a - u) / 12))
        for i in range(k): x0, x1 = u + (a - u) * i / k, u + (a - u) * (i + 1) / k; s.v.f([(x1, GA, za), (x0, GA, za), (x0, GA + 1.6, zb), (x1, GA + 1.6, zb)], VERRE_A, "vitre")
        s.bloc((u, GA - .1, ETA), (a, GA + 1.2, 12)); u = b
        if p is not None: s.bloc((a, GA - .1, 8.2), (b, GA + 1.2, 12)); s.boite((a - .1, GA - .1, ETA), (a, GA + 1.5, 8.3), "#23282c"); s.boite((b, GA - .1, ETA), (b + .1, GA + 1.5, 8.3), "#23282c"); s.boite((a, GA - .1, 8.1), (b, GA + 1.6, zb), "#eceeee")
    for k in range(121): x = W - k * 3; any(abs(x - p) < 1.7 for p in gates) or s.f([(x + .06, GA + .1, za), (x - .06, GA + .1, za), (x - .06, GA + 1.72, zb), (x + .06, GA + 1.72, zb)], "#23282c")
    for a, b in ((5.9, 0.), (8.7, .79), (11.6, 1.6)): s.boite((-W, GA + b - .08, a - .07), (W, GA + b + .14, a + .07), "#23282c") if a > 8.3 else None
    s.boite((-W, GA + 1.4, 11.6), (W, GA + 1.75, toit_z(GA) + .1), "#f4f5f4")
    for i in range(13): x = -168 + i * 28; s.tube([(x, GA + 3.2, 0), (x, GA + 5.0, toit_z(55) + .1)], [.3, .22], "#fbfbf9", n=12, bouts=False); s.bloc((x - .3, GA + 2.9, 0), (x + .3, GA + 3.6, 3)); s.boite((x - .5, GA + 4.9, 11.2), (x + .5, GA + 5.5, 11.5), "#fff6e0", "phare")
    # --- passerelles télescopiques : couloir en pente, tête contre la porte avant gauche
    for n, p in enumerate(gates):
        y1, y2, zf = 72., 79.6, 3.55; G_ = "#b4babd"; zc = lambda y: ETA + (zf - ETA) * max(0, min(1, (y - 54) / (y1 - 54)))
        for a, b in ((GA + .2, 54.), (54., y1)):
            A, B_ = zc(a), zc(b); q = 1.7 if a < 55 else 1.55
            for g in (-1, 1): s.f([(p + g * q, a, A - .25), (p + g * q, b, B_ - .25), (p + g * q, b, B_ + .5), (p + g * q, a, A + .5)], G_, "tole"); s.v.f([(p + g * q, a, A + .5), (p + g * q, b, B_ + .5), (p + g * q, b, B_ + 2.2), (p + g * q, a, A + 2.2)], VERRE_A, "vitre"); s.f([(p + g * q, a, A + 2.2), (p + g * q, b, B_ + 2.2), (p + g * q, b, B_ + 2.75), (p + g * q, a, A + 2.75)], G_, "tole"); [s.boite((p + g * q - .06, v - .06, zc(v) - .2), (p + g * q + .06, v + .06, zc(v) + 2.7), "#8b9196") for v in [a + (b - a) * i / 5 for i in range(6)]]
            s.f([(p - q, a, A + 2.75), (p + q, a, A + 2.75), (p + q, b, B_ + 2.75), (p - q, b, B_ + 2.75)], "#d3d7d9", "tole"); s.f([(p - q, a, A - .25), (p + q, a, A - .25), (p + q, b, B_ - .25), (p - q, b, B_ - .25)][::-1], "#7f868a"); s.i.T = Matrix(); s.i.f([(p - q, a, A), (p + q, a, A), (p + q, b, B_), (p - q, b, B_)], "#3f5a78"); s.rampe(p - q, a, p + q, b, A, B_, "y")
            for g in (-1, 1): [s.bloc((p + g * q - .1, a + (b - a) * i / 4, min(zc(a + (b - a) * i / 4), zc(a + (b - a) * (i + 1) / 4))), (p + g * q + .1, a + (b - a) * (i + 1) / 4, zc(a + (b - a) * i / 4) + 2.6)) for i in range(4)]
        # tête : rotonde, couloir vers l'avion (du côté -x), soufflet noir
        x0, x1 = p - 6.7, p + 1.9; z = zf; s.boite((x0, y1, z - .3), (x1, y1 + 4., z), G_, "tole"); s.boite((x0, y1, z + 2.75), (x1, y1 + 4., z + 2.95), "#d3d7d9", "tole"); s.boite((x0, y1 + 3.9, z), (x1, y1 + 4., z + 2.8), G_, "tole"); s.boite((x1 - .1, y1, z), (x1, y1 + 4, z + 2.8), G_, "tole"); s.boite((x0, y1, z), (p - 1.55, y1 + .1, z + 2.8), G_, "tole"); s.v.f([(x1 + .01, y1 + .5, z + 1), (x1 + .01, y1 + 3.5, z + 1), (x1 + .01, y1 + 3.5, z + 2.2), (x1 + .01, y1 + .5, z + 2.2)], VERRE_A, "vitre"); s.i.boite((x0, y1, z), (x1, y1 + 4, z + .02), "#3f5a78"); s.sols.append([x0 - .4, y1, x1, y1 + 4, z + .02, z + .02, 0])
        s.bloc((x0, y1 + 3.9, z), (x1, y1 + 4.1, z + 2.7)); s.bloc((x1 - .1, y1, z), (x1 + .1, y1 + 4, z + 2.7)); s.bloc((x0, y1 - .1, z), (p - 1.55, y1 + .1, z + 2.7)); [s.boite((x0 - .5 + i * .17, y1 + .35 - .0, z - .1), (x0 - .4 + i * .17, y1 + .55, z + 2.6), "#1c1d1f") for i in range(3)]; [s.boite((x0 - .5 + i * .17, y1 + 3.45, z - .1), (x0 - .4 + i * .17, y1 + 3.65, z + 2.6), "#1c1d1f") for i in range(3)]; s.boite((x0 - .5, y1 + .35, z + 2.4), (x0, y1 + 3.65, z + 2.75), "#1c1d1f")
        s.tube([(p, 63, 0), (p, 63, zc(63) - .3)], .38, "#8f979b", n=12); s.bloc((p - .4, 62.6, 0), (p + .4, 63.4, 4)); [s.boite((p + u - .18, y1 - .2, 0), (p + u + .18, y1 + .4, z - .3), "#8f979b") for u in (-1.5, 1.5)]; s.boite((p - 1.8, y1 - .35, .9), (p + 1.8, y1 + .55, 1.3), "#8f979b"); [s.tube([(p + u - .2, y1 + .1, .55), (p + u + .2, y1 + .1, .55)], .55, "#1b1c1e", n=14) for u in (-1.5, 1.5)]; s.bloc((p - 1.9, y1 - .5, 0), (p + 1.9, y1 + .7, 3))
        for i in range(10): a = y1 + .4 + i * .42; zz = z * (1 - i / 10); s.boite((x1 + .15, a, zz - .06), (x1 + 1.25, a + .42, zz), "#8b9196", "dore") # escalier de service
        s.rampe(x1, y1 + .2, x1 + 1.3, y1 + 4.6, z, 0., "y"); s.tube([(x1 + 1.25, y1 + .4, z + 1), (x1 + 1.25, y1 + 4.6, 1)], .03, "#f2c21a", n=5); s.T = Matrix.Translation((p, 0, 0)) @ Matrix.Rotation(pi, 4, "Z"); s.boite((-1.5, -73 + .2, 7.0 - .55), (1.5, -73 + .35, 8.2), "#1a1c1e") if False else None; s.T = Matrix()
        s.T = Matrix.Translation((p, y1 + 4.05, 0)) @ Matrix.Rotation(pi, 4, "Z"); s.boite((-1.1, -.12, z + 3.0), (1.1, .02, z + 4.5), "#141617"); lettres(s, str(n + 21), 0, z + 3.25, .95, -.13, "#ffd21a", "phare"); s.T = Matrix()
    # --- étage d'embarquement : dalle avec deux trémies, garde-corps
    trous = [(-60., 41., -44., 47.), (70., 41., 86., 47.)]; M0 = s.i; M0.T = Matrix()
    for a, b, c, d in ((-W, 30, -60, GA), (-60, 30, -44, 41), (-60, 47, -44, GA), (-44, 30, 70, GA), (70, 30, 86, 41), (70, 47, 86, GA), (86, 30, W, GA)): s.sol(a, b, c, d, f1, "#eef0ef", "carreau"); M0.f([(a, d, f1 - .4), (c, d, f1 - .4), (c, b, f1 - .4), (a, b, f1 - .4)], "#f4f3ef"); s.bloc((a, b, f1 - .38), (c, d, f1 - .1), 1)
    M0.boite((-W, 29.8, f1 - .5), (W, 30., f1 + .06), "#f4f5f4"); garde_(s, (-W, 30), (W, 30), f1)
    for a, b, c, d in trous: garde_(s, (a, b), (c, b), f1); garde_(s, (a, d), (c, d), f1); garde_(s, ((a, b) if a < 0 else (a, b)), (a, d), f1) if a < 0 else garde_(s, (c, b), (c, d), f1)
    escalator(s, -60, -44, 41, 47, f0, f1); escalator(s, 70, 86, 41, 47, f1, f0)
    # --- charpente blanche : treillis dans l'espace, sous le toit, et plafond
    M0.T = Matrix(); z_ = lambda y: toit_z(y) - .05
    for a, b in zip(Y[3:-1], Y[4:-1]): M0.f([(W, a, z_(a)), (-W, a, z_(a)), (-W, b, z_(b)), (W, b, z_(b))], "#eceeec")
    gx, gy = 7.5, 7.1; nx, ny = 48, 7; H_ = lambda y: z_(y) - .25; R1 = "#fbfbfa"
    for j in range(ny + 1):
        y = min(GA - .2, j * gy); M0.boite((-W, y - .05, H_(y) - .05), (W, y + .05, H_(y) + .05), R1)
        if j < ny: yb = y + gy / 2; M0.boite((-W, yb - .05, H_(yb) - 1.5), (W, yb + .05, H_(yb) - 1.4), R1)
    for i in range(nx + 1):
        x = -W + i * gx
        for j in range(ny): a, b = j * gy, min(GA - .2, (j + 1) * gy); M0.f([(x - .05, a, H_(a)), (x + .05, a, H_(a)), (x + .05, b, H_(b)), (x - .05, b, H_(b))], R1); i < nx and [M0.tube([(x + u * gx, v, H_(v)), (x + gx / 2, (a + b) / 2, H_((a + b) / 2) - 1.45)], .045, R1, n=3, bouts=False) for u in (0, 1) for v in (a, b)]
        if i < nx: xb = x + gx / 2; [M0.f([(xb - .05, (j + .5) * gy, H_((j + .5) * gy) - 1.45), (xb + .05, (j + .5) * gy, H_((j + .5) * gy) - 1.45), (xb + .05, (j + 1.5) * gy, H_((j + 1.5) * gy) - 1.45), (xb - .05, (j + 1.5) * gy, H_((j + 1.5) * gy) - 1.45)], R1) for j in range(ny - 1)]
    for i in range(24):
        for y in (10.6, 24.8, 39.): x = -W + 7.5 + i * 15; z = H_(y) - 1.6; M0.f([(x - 1.6, y + .16, z), (x + 1.6, y + .16, z), (x + 1.6, y - .16, z), (x - 1.6, y - .16, z)], "#fdfaf0", "lumiere")
    for i in range(17):
        x = -W + 18 + i * 20.25
        for y in (4, 15, 26): s.lampe(x, y, 6.2, 2.0, "#fff4e2", r=.16)
        for y in (35, 45): s.lampe(x, y, f1 + 4.4, 1.5, "#fff2dc", r=.14); s.lampe(x, y, 3.6, 1.1, "#fff0d8", r=.10)
    for i in range(19):
        x = -W + 9 + i * 20.1
        for y, z0 in ((12, f0), (30.9, f0)): any(abs(x - q) < 3.5 for q in portes) and y < 1 or colonne_(s, x, y, z0, H_(y) - 1.0)
    # --- hall des départs : enregistrement, files, bornes, tableau des vols, accueil
    n = 1
    for x0, k in ((-142, 14), (-84, 14), (-26, 9)):
        for i in range(k): x = x0 + i * 2.75; guichet_enr(s, x, 22.5, n, ("#f08a1e", "#1e9a5a", "#c8202a")[(n // 8) % 3]); i % 2 == 0 and s.poste(x - .2, 23.2, pi, "guichet", 0, f0); i % 3 == 0 and s.poste(x - .2, 21.3, 0., "voyageur", 1, f0); n += 1
        L = k * 2.75; M0.T = Matrix(); M0.boite((x0 - 1.2, 25.1, 0), (x0 + L - 1, 25.3, 3.6), "#f4f5f4"); s.bloc((x0 - 1.2, 25.1, 0), (x0 + L - 1, 25.3, 3.6)); M0.boite((x0 - 1, 24.4, .1), (x0 + L - 1.2, 25.05, .5), "#1b1c1e"); signal(M0, "Enregistrement  Check-in", x0 + L / 2 - 1, 22.3, 4.7, .6)
        for i in range(int(L / 9)): a = x0 + i * 9; corde(s, [(a, 20), (a, 16.5), (a + 2, 16.5), (a + 2, 19), (a + 4, 19), (a + 4, 16.5), (a + 6, 16.5), (a + 6, 20)], f0); [s.poste(a + 1 + 2 * (j % 3), 18 - .9 * (j // 3), 0., "voyageur", 1, f0) for j in range(3)]
    for x in (-118, -92, -58, -32): # bornes libre-service
        for k in range(3): m_ = s.la(x + k * 1.3, 10); m_.boite((-.28, -.2, 0), (.28, .2, 1.05), "#17407f"); m_.f([(-.24, -.21, 1.05), (.24, -.21, 1.05), (.24, .12, 1.62), (-.24, .12, 1.62)], "#2c8ad0", "lumiere"); m_.boite((-.28, .1, 1.05), (.28, .2, 1.65), "#e8eaea"); s.dur(-.3, -.2, .3, .2, 1.6)
        s.poste(x, 9.2, 0., "voyageur", 1, f0)
    R_ = random.Random(4); V = [("%02d:%02d" % (6 + i * 2 % 17, R_.choice([5, 20, 35, 50])), VILLES[i], "LA %d" % R_.randint(101, 989), ("À l'heure", "Embarquement", "À l'heure", "Porte 2%d" % (i % 7 + 1))[i % 4]) for i in range(14)]
    for x in (-100, -44): M0.T = Matrix(); tableau_vols(M0, x, 13.5, 5.0, "DÉPARTS  DEPARTURES", V[:7] if x < -50 else V[7:]); [M0.boite((x + u - .05, 13.45, 8.6), (x + u + .05, 13.55, 11.5), "#c9cdcf") for u in (-3.5, 3.5)]
    def accueil_(x, y, t): # grand comptoir rond bleu
        m_ = s.la(x, y); m_.tube([(0, 0, 0), (0, 0, 1.0)], 2.6, NAVY, n=28, bouts=False); m_.tube([(0, 0, 1.0), (0, 0, 1.06), (0, 0, 1.06)], [2.75, 2.75, 2.1], "#f4f5f4", n=28, bouts=False); m_.tube([(0, 0, .12), (0, 0, .18)], 2.63, "#7ac8ff", "lumiere", 28, bouts=False); m_.tube([(0, 0, 0), (0, 0, 4.2)], .25, "#f4f5f4", n=12); m_.tube([(0, 0, 3.2), (0, 0, 4.2)], 2.2, NAVY, n=28); [(m_.en(x, y, a), lettres(m_, t, 0, 3.5, .36, -2.22, "#ffffff", "lumiere")) for a in (0, pi / 2, pi, -pi / 2)]; s.la(x, y); s.dur(-2.2, -2.2, 2.2, 2.2, 1.1); [s.poste(x + 1.3 * cos(a), y + 1.3 * sin(a), a - pi / 2, "accueil", 0, f0) for a in (-pi / 2, .6)]
    accueil_(8, 10, "Accueil Information"); accueil_(104, 9, "Information"); s.geste("renseigner", 8, 6.8, 0., "Demander le prochain vol", f0); s.geste("renseigner", 104, 5.8, 0., "Demander le prochain vol", f0)
    for x in range(-150, 40, 27): banc(s, x + 4, 5.2, 0, 5, z=f0, graine=x); banc(s, x + 4, 6.3, pi, 5, z=f0, graine=x + 1); plante(s, x + 9, 5.7, 1.7, z=f0); s.poste(x + 12, 7.5, 0., "marcheur", 22, f0) if x % 2 else s.poste(x + 12, 13, pi / 2, "marcheur", 30, f0)
    for x, nom_, g, c in ((20, "Café du Golfe", "cafe", "#4a2e1c"), (33, "Change · Banque", "presse", "#1a6a4a")): boutique_(s, x, x + 12, 24, 29.6, f0, nom_, g, c)
    # --- derrière : sûreté, police, pièces de service (sous l'étage)
    def cloison(a, b, portes_=(), z1=ETA - .4, c="#eef0ee", v=()): s.paroi(a, b, f0 - .08, z1, None, c, [(u - 1.3, u + 1.3, 0, 2.6, "p") for u in portes_] + [(p, q, .9, 2.7, "v") for p, q in v], cadre="#8b9196", verre="#4a6a78")
    cloison((-W, 30), (-104, 30), (12, 25, 37, 50, 63, 72)); cloison((-104, 30), (-30, 30), (), v=()) if False else None; cloison((-104, 30), (-96, 30)); cloison((-64, 30), (52, 30), (10, 22, 34, 46, 60, 74, 88, 102)); cloison((-W, 41), (-104, 41)); cloison((-64, 30), (-64, 38)); cloison((-44, 40), (52, 40), (88,)); cloison((-44, 40), (-44, 41)); cloison((-44, 47), (-44, GA)); cloison((-104, 30), (-104, GA), (16,))
    noms = ["Police aux frontières", "Douane", "Infirmerie", "Prière", "Toilettes", "Escale"]; X_ = [-180, -161.5, -149, -136.5, -123.5, -112, -104]
    for i, t in enumerate(noms):
        a, b = X_[i], X_[i + 1]; i and cloison((a, 30), (a, 41)); M0.T = Matrix(); xp = (-168, -155, -143, -130, -117, -108)[i]; signal(M0, t, xp, 29.7, 3.0, .28); cx = (a + b) / 2
        if t in ("Police aux frontières", "Douane", "Escale"): bureau(s, cx - 1.4, 36, pi, z=f0); bureau(s, cx + 1.4, 36, pi, z=f0); [chaise(s, cx + u, 33.6, 0, "#2a4a6a", role="attente_", z=f0) if False else chaise(s, cx + u, 33.4, 0, "#2a4a6a", z=f0) for u in (-1.4, 1.4)]; M0.T = Matrix(); M0.boite((a + .3, 40.3, 0), (a + 2.5, 40.85, 2.1), "#9aa4aa"); cadre(s, cx, 40.85, pi, 1.6, 1.0, 1.5)
        elif t == "Infirmerie": m_ = s.la(cx - 2, 37.5, 0, f0); doux_(m_, (-.45, -1, .55), (.45, 1, .72), "#dfeef2"); m_.boite((-.42, -.95, .1), (.42, .95, .55), "#e8eaea"); s.dur(-.45, -1, .45, 1, .8); bureau(s, cx + 2, 36.5, pi, z=f0); M0.T = Matrix(); croix(M0, cx, 40.8, 1.4, 1.1, "#1e9a5a")
        elif t == "Prière": [tapis(s, cx - 4 + k * 1.6, 33 + j * 2.6, cx - 2.9 + k * 1.6, 35 + j * 2.6, f0 + .01, ("#7a2230", "#1f5a48")[(k + j) % 2], "#e6c25a") for k in range(6) for j in range(2)]
        else:
            for k in range(4): m_ = s.la(a + 1.4 + k * 2.4, 39.8, 0, f0); m_.boite((-.25, -.5, 0), (.25, .2, .42), "#f6f7f6"); m_.boite((-.25, .2, 0), (.25, .5, .85), "#f6f7f6"); M0.T = Matrix(); M0.boite((a + .2 + k * 2.4, 38.2, .15), (a + .25 + k * 2.4, 41, 2.2), "#3a6a8a"); s.bloc((a + .2 + k * 2.4, 38.2, 0), (a + .25 + k * 2.4, 41, 2.2))
            M0.boite((a + .3, 31, .75), (a + .9, 36, .9), "#2b2f33", "granit"); s.bloc((a + .3, 31, 0), (a + .9, 36, .9)); M0.f([(a + .13, 31, 1.1), (a + .13, 36, 1.1), (a + .13, 36, 2.1), (a + .13, 31, 2.1)], "#9ab8c4", "vitre")
    M0.T = Matrix(); signal(M0, "Départ  Departure", -80, 29.6, 3.3, .6, dos=True); s.poste(-94, 29, pi, "gardien", 0, f0); s.poste(-66.5, 29, pi, "gardien", 0, f0)
    for k in range(5): # portiques et machines à rayons X
        x = -99 + k * 7.4; m_ = s.la(x, 35, 0, f0); m_.boite((-.7, -2.6, 0), (.7, 2.6, .78), "#8f979b"); m_.boite((-.62, -2.6, .78), (.62, 2.6, .81), "#17181a"); m_.boite((-.78, -.9, .78), (.78, .9, 1.75), "#dfe3e4"); m_.boite((-.5, -.95, .82), (.5, -.9, 1.45), "#101112"); m_.boite((-.78, -.2, 1.75), (.0, .3, 2.2), "#2b2f33"); [m_.boite((-.4, y, .82), (.3, y + .5, .95), "#7a8288") for y in (-2.3, 1.5)]; s.dur(-.78, -2.6, .78, 2.6, 1.75)
        m_ = s.la(x + 2.6, 35, 0, f0); [m_.boite((u, -.35, 0), (u + .16, .35, 2.15), "#d8dcde") for u in (-.62, .46)]; m_.boite((-.62, -.35, 2.15), (.62, .35, 2.42), "#d8dcde"); m_.f([(-.3, -.36, 2.2), (.3, -.36, 2.2), (.3, -.36, 2.36), (-.3, -.36, 2.36)], "#3ad86a", "lumiere"); s.dur(-.62, -.35, -.46, .35, 2.2); s.dur(.46, -.35, .62, .35, 2.2); s.poste(x + 1.5, 37.2, pi, "gardien" if k % 2 else "controle_", 0, f0)
        k < 4 and (M0.__setattr__("T", Matrix()), M0.boite((x + 4.2, 34.6, 0), (x + 6.4, 34.7, 1.9), "#c9cdcf"), s.bloc((x + 4.2, 34.6, 0), (x + 6.4, 34.7, 1.9)))
    for k in range(6): x = -98 + k * 5.2; m_ = s.la(x, 42, 0, f0); m_.boite((-.9, -.9, 0), (.9, .9, 1.05), "#dfe3e4"); m_.boite((-.95, -.95, 1.05), (.95, -.55, 1.12), "#2b2f33", "granit"); [m_.boite((u - .04, -.9, 1.1), (u + .04, .9, 2.3), "#8b9196") for u in (-.9, .9)]; m_.boite((-1, -1, 2.3), (1, 1, 2.42), NAVY); m_.T = m_.T; s.dur(-.9, -.9, .9, .9, 2.3); s.poste(x, 42.0, pi, "guichet", 0, f0) # guérites des passeports
    M0.T = Matrix(); signal(M0, "Contrôle des passeports", -82, 40.6, 3.2, .4); signal(M0, "Embarquement", -52, 40.4, 3.4, .4, "#d8a01a", "#17181a")
    for i, (a, b, t) in enumerate(((-64, -44, "Objets trouvés"), (-44, -32, "Compagnies"), (-32, -20, "Agence de voyage"), (-20, -6, "Location de voitures"), (-6, 8, "Direction"), (8, 22, "Réunion"), (22, 36, "Météo"), (36, 52, "Chef d'escale"))):
        i and cloison((a, 30), (a, 40 if a > -45 else 38)); xp = -64 + (10, 22, 34, 46, 60, 74, 88, 102)[i]; M0.T = Matrix(); signal(M0, t, xp, 29.7, 3.0, .28); cx = (a + b) / 2
        if t == "Réunion": table(s, cx, 35.5, 0, 5, 1.5, z=f0); [chaise(s, cx - 1.8 + k * 1.2, 35.5 + g * 1.2, 0 if g < 0 else pi, "#2a4a6a", role="reunion", g=7, z=f0) for k in range(4) for g in (-1, 1)]
        else: [bureau(s, cx + u, 36.2, pi, z=f0, role="employe" if k % 2 == i % 2 else "employe") for k, u in enumerate((-3, 0, 3) if b - a > 13 else (-1.6, 1.6))]; plante(s, a + .9, 31.2, 1.2, z=f0)
    # --- arrivées : hall, tapis à bagages, douane
    cloison((52, 0), (52, 30), (16,), z1=7.0); cloison((52, 30), (52, GA), ()); cloison((52, 22), (W, 22), (20, 52, 84, 112), z1=4.8); M0.T = Matrix(); [signal(M0, "Sortie  Exit", 52 + u, 21.7, 3.0, .36, "#1e8a4a", dos=True) for u in (20, 52, 84, 112)]
    for k, x in enumerate((72, 100, 128, 156)): tapis_bagages(s, x, 31.5 if k not in (0,) else 31.5, 20, k + 1); [s.poste(x - 8 + j * 4, 28.6 - (j % 2) * .5, 0., "voyageur", 1, f0) for j in range(5)]
    for x in (62, 90, 146): m_ = s.la(x, 25, 0, f0); [(m_.boite((-.3 + .0, -.45 + j * .32, .12), (.3, -.42 + j * .32 + .5, .2), "#9aa4aa", "dore"), m_.tube([(-.28, .1 + j * .32, .2), (-.28, .15 + j * .32, 1.0), (.28, .15 + j * .32, 1.0), (.28, .1 + j * .32, .2)], .02, "#9aa4aa", "dore", 4, bouts=False)) for j in range(7)]; s.dur(-.35, -.5, .35, 2.6, 1)
    for x in (120, 150): m_ = s.la(x, 46, 0, f0); m_.boite((-3, -.5, 0), (3, .5, .95), "#dfe3e4"); m_.boite((-3.05, -.55, .95), (3.05, .55, 1.0), "#2b2f33"); s.dur(-3, -.5, 3, .5, 1); s.poste(x, 47, pi, "gardien", 0, f0)
    M0.T = Matrix(); signal(M0, "Douane  Customs", 135, 45, 3.3, .4); signal(M0, "Bagages  Baggage", 90, 26, 3.4, .4)
    for x in range(64, 172, 22): banc(s, x, 14, 0, 6, "#8a2230", f0, graine=x); banc(s, x, 15.1, pi, 6, "#8a2230", f0, graine=x + 1); plante(s, x + 6, 14.5, 1.8, z=f0); s.poste(x + 9, 18.5, pi / 2, "marcheur", 14, f0); s.poste(x - 2, 19.6, 0., "voyageur", 1, f0)
    corde(s, [(60 + k * 4, 18) for k in range(5)], f0); V2 = [(a, b, c.replace("LA", "LA"), ("Atterri", "À l'heure", "Bagages 2", "Atterri")[i % 4]) for i, (a, b, c, d) in enumerate(V[3:10])]; M0.T = Matrix(); tableau_vols(M0, 120, 21.6, 5.0, "ARRIVÉES  ARRIVALS", V2)
    # --- salle d'embarquement : boutiques hors taxes, portes, sièges, salon
    x = -172 # les vitrines donnent sur le couloir (côté +y) : on les pose retournées
    for t, l, g, c in (("Saveurs du Togo", 14, "presse", "#2a7a3a"), ("Duty Free", 26, "parfum", "#17181a"), ("Pagne & Mode", 14, "mode", "#8a2230"), ("Café Embarquement", 16, "cafe", "#4a2e1c"), None or ("", 10, "", ""), ("Presse", 12, "presse", "#c8202a"), ("Duty Free", 26, "parfum", "#17181a"), ("", 10, "", ""), ("Artisanat", 14, "mode", "#b0602a"), ("Restaurant Le Baobab", 26, "cafe", "#3a5a2a"), ("Valises", 14, "mode", "#1f4fa0"), ("", 8, "", ""), ("Bijoux", 12, "parfum", "#8a6a1a")):
        t and retourner(s, lambda p, a=x, b=x + l, t=t, g=g, c=c: boutique_(p, a, b, 30.6, 36.4, f1, t, g, c), x + l / 2, 33.5); x += l
    for n_, p in enumerate(gates): # une porte d'embarquement tous les 52 m
        M0.T = Matrix(); signal(M0, "Porte %d" % (n_ + 21), p, GA - .8, ETA + 3.1, .5, "#d8a01a", "#17181a"); m_ = s.la(p - 3, GA - 2, 0, f1); m_.boite((-1, -.35, 0), (1, .35, 1.1), NAVY); m_.boite((-1.05, -.4, 1.1), (1.05, .4, 1.15), "#f4f5f4"); ecran(m_, .3, .05, 1.15, pi, .46); s.dur(-1, -.35, 1, .35, 1.1); s.poste(p - 3, GA - 1.2, pi, "accueil", 0, f1); s.geste("embarquer", p, GA - 1.4, 0., "Embarquer · porte %d" % (n_ + 21), f1, n_)
        for u in (-15, -9.5, 9, 14.5):
            if abs(p + u) < 172: [banc(s, p + u, y, a, 7, ("#3a4652", "#1f4f7a")[n_ % 2], f1, .34, n_ * 9 + int(y)) for y, a in ((43.2, 0), (44.3, pi), (47.2, 0), (48.3, pi)) if not any(a_ - 3 < p + u < c_ + 3 for a_, _, c_, _ in trous) or y > 99]
        p + 22 < 170 and plante(s, p + 21, 44, 1.9, z=f1); s.poste(p + 4, 39, pi / 2, "marcheur", 26, f1)
    s.entrees = [(p, -6) for p in portes]; s.postes = [q for q in s.postes if not q[4].endswith("_")]; return s
def retourner(s, fn, cx, cy): # pose un aménagement tourné d'un demi-tour autour de (cx, cy)
    p = Place(); fn(p); D = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(pi, 4, "Z") @ Matrix.Translation((-cx, -cy, 0)); g = lambda x, y: (2 * cx - x, 2 * cy - y)
    for a, b in ((s, p), (s.i, p.i), (s.v, p.v)): n = len(a.V); a.V += [D @ v for v in b.V]; a.F += [tuple(i + n for i in f) for f in b.F]; a.C += b.C; a.K += b.K; a.U += b.U; a.Z += b.Z; a.N += b.N
    for w in p.murs: x, y = g(w[3], w[4]); X, Y = g(w[0], w[1]); s.murs.append([round(x, 2), round(y, 2), w[2], round(X, 2), round(Y, 2), w[5], *w[6:]])
    for w in p.lampes: s.lampes.append([*g(w[0], w[1]), *w[2:]])
    for w in p.postes: x, y = g(w[0], w[1]); s.postes.append([round(x, 2), round(y, 2), w[2], round(w[3] + pi, 3), *w[4:]])
    for w in p.actions: x, y = g(w[1], w[2]); s.actions.append([w[0], round(x, 2), round(y, 2), w[3], round(w[4] + pi, 3), *w[5:]])
def chez_place(nom): LIEUX[nom.__name__] = nom
chez_place(aeroport)

# ------------------------------------------------------------------ hangars (x de -35 à 35, portes en y = 0, fond en y = 50)
def servante(s, x, y, a, c=ROUGE): m = s.la(x, y, a); m.boite((-.45, -.25, .12), (.45, .25, 1.0), c); [m.boite((-.41, -.26, .2 + i * .13), (.41, -.25, .31 + i * .13), "#d8dcde") for i in range(6)]; [m.tube([(u - .03, v, .06), (u + .03, v, .06)], .06, "#17181a", n=8) for u in (-.36, .36) for v in (-.18, .18)]; s.dur(-.45, -.25, .45, .25, 1)
def plateforme(s, x, y, a, h=4.2, l=3.2): # échafaudage roulant avec escalier
    m = s.la(x, y, a); c = "#f2c21a"; [m.boite((u - .05, v - .05, 0), (u + .05, v + .05, h + 1.05), c) for u in (-l / 2, l / 2) for v in (-.9, .9)]; m.boite((-l / 2, -.9, h - .08), (l / 2, .9, h), "#8f979b", "dore"); [m.boite((-l / 2, v - .03, h + w), (l / 2, v + .03, h + w + .05), c) for v in (-.9, .9) for w in (.5, 1.0)]; n = int(h / .28)
    for i in range(n): m.boite((l / 2 + .05 + i * .24, -.45, h - .28 - i * .28), (l / 2 + .33 + i * .24, .45, h - .24 - i * .28), "#8f979b", "dore")
    for v in (-.47, .47): m.f([(l / 2, v, h - .25), (l / 2 + n * .24, v, -.02), (l / 2 + n * .24, v, .2), (l / 2, v, h)], c)
    for v in (-.9, .9): m.f([(-l / 2, v, .3), (-l / 2, v, .38), (l / 2, v, h - .3), (l / 2, v, h - .38)], c)
    s.dur(-l / 2, -.9, l / 2, .9, h)
def hangar_(nom, style, c, c2, hmur, fleche, portes):
    s = Place(); s.genre = "hangar"; L, D = 35., 50.; m = s.i; m.T = Matrix(); z = lambda x: hmur + fleche * ((1 - (x / L) ** 2) if style == "arc" else (1 - abs(x) / L)); xs = [-L + 2 * L * i / 14 for i in range(15)]; fer = {"arc": "#f4f5f4", "portique": "#f4f5f4", "bois": "#b9834a"}[style]; kf = "bois" if style == "bois" else "uni"
    [s.sol(x, 0, x + 17.5, D, .05, "#dfe3e4" if style != "bois" else "#c9c7c0", "carreau" if False else "granit", marche=False) for x in (-35, -17.5, 0, 17.5)]; s.sols.append([-L, 0, L, D, .05, .05, 0]); [m.f([(u - .08, 2, .055), (u + .08, 2, .055), (u + .08, D - 6, .055), (u - .08, D - 6, .055)], "#f2c21a") for u in (-24, 0, 24)]
    s.f([(-L - 1, -7, .03), (L + 1, -7, .03), (L + 1, 0, .03), (-L - 1, 0, .03)], "#a9aaa6", "beton")
    # murs de tôle, bandeau vitré, fond
    for g in (-1, 1):
        x = g * L; s.boite((min(x, x + g * .3), 0, 0), (max(x, x + g * .3), D, hmur), c, "tole"); s.boite((min(x, x + g * .36), 0, 0), (max(x, x + g * .36), D, 1.1), "#b9b6ac", "beton"); s.bloc((min(x, x + g * .4), 0, 0), (max(x, x + g * .4), D, hmur)); m.f([(x - g * .01, 0, 0), (x - g * .01, D, 0), (x - g * .01, D, hmur), (x - g * .01, 0, hmur)][::g], "#eceeed", "tole")
        s.v.T = Matrix(); s.v.f([(x + g * .38, 3, hmur - 3.4), (x + g * .38, D - 3, hmur - 3.4), (x + g * .38, D - 3, hmur - 1.6), (x + g * .38, 3, hmur - 1.6)], "#7f9aa4", "vitre"); [s.boite((min(x, x + g * .42), y - .05, hmur - 3.5), (max(x, x + g * .42), y + .05, hmur - 1.5), c2) for y in range(3, 48, 4)]
    for a, b in zip(xs, xs[1:]):
        s.f([(a, 0 if False else -2.2, z(a) + .35), (b, -2.2, z(b) + .35), (b, D + .8, z(b) + .35), (a, D + .8, z(a) + .35)], "#d3d7d9" if style != "bois" else "#8a8f8a", "tole2", lisse=style == "arc"); m.f([(b, 0, z(b)), (a, 0, z(a)), (a, D, z(a)), (b, D, z(b))], "#e9ebea" if style != "bois" else "#c9a06a", "tole" if style != "bois" else "bois"); s.f([(a, D + .3, 0), (a, D + .3, z(a) + .3), (b, D + .3, z(b) + .3), (b, D + .3, 0)], c, "tole"); m.f([(a, D, 0), (b, D, 0), (b, D, z(b)), (a, D, z(a))], "#e4e7e6", "tole")
        s.f([(a, -2.2, z(a) + .35), (b, -2.2, z(b) + .35), (b, -2.2, z(b) - .5), (a, -2.2, z(a) - .5)][::-1], c2); s.f([(a, 0, max(hmur - 1.5, 0)), (b, 0, max(hmur - 1.5, 0)), (b, 0, z(b)), (a, 0, z(a))], c, "tole"); s.f([(a, .1, max(hmur - 1.5, 0)), (b, .1, max(hmur - 1.5, 0)), (b, .1, z(b)), (a, .1, z(a))][::-1], "#dfe2e1", "tole"); s.bloc((a, D, 0), (b, D + .4, 14)); s.bloc((a, 0, min(z(a), z(b))), (b, D, max(z(a), z(b)) + .3), 1)
    lettres(s, nom, 0, hmur + (.6 if fleche > 4 else -.9), 1.5, -2.25 if False else -.03, "#ffffff" if c not in ("#eef0ef",) else NAVY)
    # portes coulissantes ouvertes, rangées de chaque côté
    for g in (-1, 1):
        for k in range(3): w = 7.; x0 = g * L - (0 if g > 0 else 0); a = L - w - .25 * k; y = -.5 - k * .45; s.boite((min(g * a, g * (a + w)), y - .15, .05), (max(g * a, g * (a + w)), y + .15, hmur - 1.4), portes, "tole"); [s.boite((min(g * (a + u), g * (a + u + 1.6)), y - .17, hmur * .55), (max(g * (a + u), g * (a + u + 1.6)), y - .15, hmur * .55 + 1.8), "#24465a", "vitre") for u in (.9, 4.4)]
        s.bloc((min(g * (L - 7.6), g * L), -1.7, 0), (max(g * (L - 7.6), g * L), 0, hmur))
    s.boite((-L, -2.0, .0), (L, -.3, .035), "#7f8588", "dore"); s.boite((-L, -2.1, hmur - 1.5), (L, 0, hmur - 1.1), c2)
    # charpente : fermes, pannes, rangées de projecteurs
    for j in range(9):
        y = .6 + j * 6.1
        if style == "bois":
            for a, b in zip(xs[::2], xs[2::2]): q = (Vector((a, y, z(a) - .7)), Vector((b, y, z(b) - .7))); m.tube([*q], .32, fer, kf, 4); m.tube([(a, y, z(a) - .7), ((a + b) / 2, y, min(z(a), z(b)) - 3.0)], .15, fer, kf, 4); m.tube([(b, y, z(b) - .7), ((a + b) / 2, y, min(z(a), z(b)) - 3.0)], .15, fer, kf, 4)
            m.boite((-L + .2, y - .25, 0), (-L + .8, y + .25, hmur), fer, kf); m.boite((L - .8, y - .25, 0), (L - .2, y + .25, hmur), fer, kf); m.tube([(-L + 5, y, hmur - .6), (L - 5, y, hmur - .6)], .18, fer, kf, 4)
        else:
            for k, (a, b) in enumerate(zip(xs, xs[1:])):
                m.tube([(a, y, z(a) - .25), (b, y, z(b) - .25)], .10, fer, n=4, bouts=False); m.tube([(a, y, z(a) - 1.9), (b, y, z(b) - 1.9)], .10, fer, n=4, bouts=False); m.tube([(a, y, z(a) - (.25 if k % 2 else 1.9)), (b, y, z(b) - (1.9 if k % 2 else .25))], .06, fer, n=3, bouts=False); m.tube([(a, y, z(a) - .25), (a, y, z(a) - 1.9)], .05, fer, n=3, bouts=False)
            for g in (-1, 1): m.boite((min(g * (L - .9), g * (L - .3)), y - .2, 0), (max(g * (L - .9), g * (L - .3)), y + .2, hmur), fer); s.bloc((min(g * (L - .9), g * (L - .3)), y - .2, 0), (max(g * (L - .9), g * (L - .3)), y + .2, hmur))
    for x in xs[1:-1]: m.boite((x - .06, 0, z(x) - .2), (x + .06, D, z(x) - .05), fer, kf)
    for x in (-24, -8, 8, 24):
        for y in (6, 18, 30, 42): zz = z(x) - 2.2; m.boite((x - .9, y - .22, zz), (x + .9, y + .22, zz + .1), "#e9ebea"); m.f([(x - .85, y + .2, zz - .01), (x + .85, y + .2, zz - .01), (x + .85, y - .2, zz - .01), (x - .85, y - .2, zz - .01)], "#fbfbff", "lumiere")
    for x in (-22, 0, 22):
        for y in (8, 24, 40): s.lampe(x, y, 7.0, 2.4, "#f4f8ff", r=.2)
    return s
def atelier_(s, D=50.): # bureaux vitrés au fond à gauche, établis, étagères, extincteurs, pont roulant
    m = s.la(0, 0); m.boite((-34.6, D - 8.2, 0), (-20, D - 8, 3.2), "#eef0ef"); s.bloc((-34.6, D - 8.2, 0), (-22.6, D - 8, 3.2)); m.boite((-20.2, D - 8.2, 0), (-20, D, 3.2), "#eef0ef"); s.bloc((-20.2, D - 8.2, 0), (-20, D, 3.2)); m.f([(-34, D - 8.22, 1), (-23, D - 8.22, 1), (-23, D - 8.22, 2.6), (-34, D - 8.22, 2.6)], "#4a6a78", "vitre"); m.boite((-22.5, D - 8.24, 0), (-20.3, D - 7.96, 2.5), "#24384a"); m.boite((-34.6, D - 8.2, 3.2), (-20, D, 3.35), "#dfe2e1"); signal(m, "Bureau technique", -28, D - 8.3, 3.3, .4); bureau(s, -31, D - 3.5, pi); bureau(s, -26, D - 3.5, pi)
    for x in (-14, -8, 8, 14): m = s.la(x, D - 1.2, 0); m.boite((-2, -.5, .85), (2, .5, .95), "#8a5a34", "bois"); [m.boite((u - .05, -.45, 0), (u + .05, .45, .85), "#4a5258") for u in (-1.9, 1.9)]; m.boite((-2, .5, 1.2), (2, .55, 2.4), "#3a5a78"); [m.boite((-1.7 + k * .42, .44, 1.4 + (k % 3) * .25), (-1.6 + k * .42, .5, 1.75 + (k % 3) * .25), ("#c9cdcf", "#c8202a", "#f2c21a")[k % 3]) for k in range(9)]; s.dur(-2, -.5, 2, .55, 1)
    for k in range(4): x = 21 + k * 3.3; m = s.la(x, D - 1.0, 0); [m.boite((-1.5, -.5, h), (1.5, .5, h + .06), "#e07a1a") for h in (.1, 1.2, 2.3, 3.4)]; [m.boite((u - .05, v - .05, 0), (u + .05, v + .05, 4.2), "#1f4f9a") for u in (-1.5, 1.5) for v in (-.45, .45)]; R_ = random.Random(k); [m.boite((-1.3 + j * .9, -.4, h + .06), (-.6 + j * .9, .4, h + R_.uniform(.4, .95)), R_.choice(["#b98a5a", "#c9a87a", "#8f979b", "#d8dcde", "#3a6a8a"])) for h in (.1, 1.2, 2.3) for j in range(3)]; s.dur(-1.5, -.5, 1.5, .5, 3)
    m = s.la(0, 0); [servante(s, x, y, a, c) for x, y, a, c in ((-19, 22, .3, ROUGE), (19, 16, -.4, NAVY), (-14, 36, 1.2, ROUGE), (26, 30, 1.6, "#2b2f33"))]; [(m_ := s.la(x, y)).boite((-.5, -.5, 0), (.5, .5, 1.1), "#1f4f9a") or s.dur(-.5, -.5, .5, .5, 1.1) for x, y in ((31, 8), (32.2, 9.4), (31, 11))]
    for g in (-1, 1): m = s.la(g * 33.8, 14); m.tube([(0, 0, 1.0), (0, 0, 1.5), (0, 0, 1.6)], [.09, .09, .04], ROUGE, n=10)
def pont_roulant(s, z, L=33.): m = s.la(0, 0); y = 27.; m.boite((-L, y - .8, z), (L, y - .35, z + .8), "#f2b81a"); m.boite((-L, y + .35, z), (L, y + .8, z + .8), "#f2b81a"); m.boite((7, y - 1, z + .8), (10, y + 1, z + 1.6), "#3a3f44"); m.tube([(8.5, y, z), (8.5, y, z - 3.5)], .03, "#17181a", n=4); m.boite((8.2, y - .2, z - 4.1), (8.8, y + .2, z - 3.5), "#f2b81a"); lettres(m, "20 T", -6, z + .15, .5, y - .81, "#17181a"); [m.boite((min(g * L, g * (L + 1.2)), 1, z - .5), (max(g * L, g * (L + 1.2)), 49, z), "#dfe2e1") for g in (-1, 1)]
def hangar_ligne(): # maintenance des avions de ligne : voûte blanche, bardage bleu
    s = hangar_("LOMÉ AIRWAYS  TECHNICS", "arc", "#1f5fa8", "#f4f5f4", 15.5, 5.5, "#eef0ef"); atelier_(s); pont_roulant(s, 14.0); plateforme(s, -12, 30, 0, 3.4); plateforme(s, 12.5, 24, pi, 3.4); plateforme(s, 7, 45, pi / 2, 6.6)
    [s.poste(x, y, a, "technicien", 0, .05) for x, y, a in ((-9, 20, 1.2), (10, 18, -1), (-15, 38, 2), (16, 40, 0), (-4, 8, 3))]; s.entrees = [(0, -6)]; return s
def hangar_jet(): # jets privés : portiques blancs, bardage rouge orangé, sol brillant, salon d'attente
    s = hangar_("LOMÉ JET CENTER", "portique", "#c2461f", "#f4f5f4", 11.5, 3.4, "#d8dbdb"); atelier_(s); m = s.la(0, 0); tapis(s, 20, 30, 33, 39, .055, "#2a3a4a", "#c9a24a"); canape(s, 26.5, 31.6, 0, 3, "#e9e4d8", role="salon", g=3); canape(s, 26.5, 37.4, pi, 3, "#e9e4d8", role="salon", g=3); table(s, 26.5, 34.5, 0, 1.6, .9, "#2a2420", .42); [plante(s, x, y, 1.8) for x, y in ((21, 31), (21, 38), (33.4, 30.5))]; s.la(0, 0); s.i.boite((19.8, 39.4, 0), (34.7, 39.6, 3.2), "#3a2a20", "bois"); s.bloc((19.8, 39.4, 0), (34.7, 39.6, 3.2)); tele(s, 27, 39.38, pi, 2.4)
    s.poste(22, 35, pi / 2, "accueil", 0, .05); [s.poste(x, y, a, "technicien", 0, .05) for x, y, a in ((-14, 15, 1.2), (6, 30, -2))]; s.entrees = [(0, -6)]; return s
def hangar_bois(): # aéro-club : grandes poutres de bois lamellé, bardage clair
    s = hangar_("AÉRO-CLUB DU GOLFE", "bois", "#eef0ef", "#7a4a2c", 11.0, 4.2, "#9a6a3e"); atelier_(s); plateforme(s, -16, 20, .4, 2.6, 2.4); [s.poste(x, y, a, "technicien", 0, .05) for x, y, a in ((-10, 15, 1.2), (12, 28, -2))]; table(s, 27, 20, 0, 2.2, .9, "#8a5a34"); [chaise(s, 27 + k * .8, 20 + g * .9, 0 if g < 0 else pi, role="reunion", g=3, bois=True) for k in (-.7, .7) for g in (-1, 1)]; s.entrees = [(0, -6)]; return s
# ------------------------------------------------------------------ tour de contrôle : on monte à la vigie par l'ascenseur
def aero_tour():
    s = Place(); s.genre = "tour"; m = s.i; H = 38.; oc = lambda r, z, a0=pi / 8: [(r * cos(a0 + k * pi / 4), r * sin(a0 + k * pi / 4) + 10, z) for k in range(8)]
    # base : bâtiment blanc de deux niveaux
    s.paroi((-14, 0), (14, 0), 0, 7.2, "#eceeed", "#f1f2f0", [(2, 11.5, .9, 3, "v"), (12.6, 15.4, 0, 3, "p"), (16.5, 26, .9, 3, "v"), (2, 26, 4.6, 6.4, "v")], cadre="#23282c"); s.paroi((14, 0), (14, 20), 0, 7.2, "#eceeed", "#f1f2f0", [(2, 18, 4.6, 6.4, "v")]); s.paroi((14, 20), (-14, 20), 0, 7.2, "#eceeed", "#f1f2f0", [(4, 24, 4.6, 6.4, "v")]); s.paroi((-14, 20), (-14, 0), 0, 7.2, "#eceeed", "#f1f2f0", [(2, 18, 4.6, 6.4, "v")]); s.boite((-14.4, -.4, 7.2), (14.4, 20.4, 7.7), "#c9cdcf"); s.sol(-14, 0, 14, 20, .06, "#d8dad6"); s.sol(-15, -5, 15, 0, .05, "#c9c4b8", "carreau", dehors=True); s.plafond(-14, 0, 14, 20, 3.7, spots=2); [s.lampe(x, y, 3.2, 1.) for x in (-8, 0, 8) for y in (5, 15)]
    s.boite((-2.6, -3.6, 3.2), (2.6, 0, 3.5), NAVY); lettres(s, "TOUR DE CONTRÔLE", 0, 5.9 - 2.2, .55, -.2, NAVY) if False else lettres(s, "TOUR DE CONTRÔLE", 0, 6.5, .5, -.16, NAVY)
    # fût octogonal, évasé sous la vigie
    R = [(7.7, 3.6), (30, 3.3), (34.4, 5.6), (37.6, 6.4)]
    for (a, ra), (b, rb) in zip(R, R[1:]):
        A, B_ = oc(ra, a), oc(rb, b)
        for k in range(8): j = (k + 1) % 8; s.f([A[k], A[j], B_[j], B_[k]], "#f4f5f4" if a != 30 else "#e4e7e6", "mur0")
    for k in range(8): P = oc(3.34, 0); a, b = Vector(P[k]), Vector(P[(k + 1) % 8]); c_ = (a + b) / 2; d = (c_ - Vector((0, 10, 0))).normalized(); w = (b - a).normalized() * .45; k % 2 == 0 and s.f([tuple(c_ - w + d * .28 + Vector((0, 0, 9))), tuple(c_ + w + d * .28 + Vector((0, 0, 9))), tuple(c_ + w + d * .06 + Vector((0, 0, 29))), tuple(c_ - w + d * .06 + Vector((0, 0, 29)))], "#24465a", "vitre")
    for k in range(8): # bandeau rouge, balcon, vitres penchées de la vigie, toit
        j = (k + 1) % 8; A, B_, C_, D_ = oc(6.5, 37.0), oc(6.5, 37.9), oc(5.7, 38.9), oc(6.6, 41.6); s.f([A[k], A[j], B_[j], B_[k]], ROUGE); s.f([oc(6.5, 37.9)[k], oc(6.5, 37.9)[j], oc(5.7, 37.9)[j], oc(5.7, 37.9)[k]], "#c9cdcf"); s.f([oc(5.7, 37.9)[k], oc(5.7, 37.9)[j], C_[j], C_[k]], "#f4f5f4"); s.v.T = Matrix(); s.v.f([C_[k], C_[j], D_[j], D_[k]], "#1f6a6a", "vitre"); s.tube([C_[k], D_[k]], .09, "#f4f5f4", n=6); s.f([D_[k], D_[j], oc(7.1, 41.9)[j], oc(7.1, 41.9)[k]], "#f4f5f4"); s.f([oc(7.1, 41.9)[k], oc(7.1, 41.9)[j], oc(7.1, 42.5)[j], oc(7.1, 42.5)[k]], "#dfe3e4"); s.tube([oc(6.4, 38.9)[k], oc(6.4, 38.9)[j]], .04, "#c9cdcf", "dore", 5)
        a, b = Vector(oc(5.55, 0)[k]), Vector(oc(5.55, 0)[j]); c_ = (a + b) / 2; an = math.atan2(b.y - a.y, b.x - a.x); m.T = Matrix.Translation((c_.x, c_.y, H)) @ Matrix.Rotation(an + pi, 4, "Z")
        if k not in (1, 2): m.boite((-1.9, .1, .68), (1.9, .95, .76), "#2b2f33"); m.boite((-1.9, .1, 0), (1.9, .2, .7), "#c9cdcf"); [ecran(m, u, .45, .76, pi, .62, im) for u, im in ((-1.1, "#0f3a2a"), (-.35, "#123a6a"), (.4, "#0f3a2a"), (1.1, "#3a2a10"))]; q = m.T @ Vector((0, 1.55, 0)); s.poste(q.x, q.y, an, "employe", 0, H, .48); w = m.T @ Vector((0, .5, 0)); s.bloc((w.x - .6, w.y - .6, H), (w.x + .6, w.y + .6, H + .8)); m.T = Matrix.Translation((q.x, q.y, H)) @ Matrix.Rotation(an, 4, "Z"); doux_(m, (-.24, -.22, .42), (.24, .24, .50), "#1d2022", r=.04); doux_(m, (-.22, -.30, .58), (.22, -.23, 1.12), "#1d2022", r=.04); m.tube([(0, 0, .05), (0, 0, .42)], .05, "#3a3d40", n=7)
        s.bloc((c_.x - .9 - abs(b.x - a.x) * .25, c_.y - .9 + .5 if False else c_.y - .3 - abs(b.y - a.y) * .3, H), (c_.x + .9 + abs(b.x - a.x) * .25, c_.y + .3 + abs(b.y - a.y) * .3, H + .9)) if k in (1, 2) else None
    s.f([(x, y, 42.5) for x, y, _ in oc(7.1, 0)], "#c9cdcf"); s.tube([(0, 10, 42.5), (0, 10, 45.5)], .7, "#f4f5f4", n=12); s.tube([(0, 10, 45.5), (0, 10, 52)], [.12, .04], ROUGE, n=6); s.boule((0, 10, 52), .22, "#ff3a2a", "phare", 8, 6); s.boite((-2.2, 9.7, 45.6), (2.2, 10.0, 46.6), ROUGE); [s.tube([(u, 10 + v, 42.5), (u, 10 + v, 46)], .03, "#dfe3e4", n=4) for u in (-4, 4) for v in (-3, 3)]
    m.T = Matrix(); m.f([(x, y, H) for x, y, _ in oc(5.7, 0)], "#3a444c", "rideau"); m.f([(x, y, 41.6) for x, y, _ in oc(6.5, 0)][::-1], "#f1f2f0"); s.sols.append([-5.2, 4.8, 5.2, 15.2, H, H, 0]); s.bloc((-6.5, 3.5, 41.6), (6.5, 16.5, 42), 1); s.lampe(0, 10, 41, .7, "#cfe0ff"); s.lampe(3, 12, 40.8, .5, "#cfe0ff")
    for x, y, X, Y in ((-5.6, 4, -5.2, 16), (5.2, 4, 5.6, 16), (-5.6, 4, 5.6, 4.9), (-5.6, 15.1, 5.6, 16)): s.bloc((x, y, H), (X, Y, H + 3.4))
    for z_, t in ((.06, "up"), (H, "down")): m.boite((-1.3, 11.6, z_), (1.3, 13.8, z_ + 2.9 + (.7 if z_ < 1 else 0)), "#e4e7e6"); m.boite((-.9, 11.55, z_), (.9, 11.6, z_ + 2.3), "#a9b0b4", "dore"); m.boite((-.01, 11.54, z_), (.01, 11.56, z_ + 2.3), "#2b2f33"); m.boite((1.02, 11.56, z_ + 1.1), (1.14, 11.6, z_ + 1.35), "#7ac8ff", "lumiere"); s.bloc((-1.3, 11.6, z_), (1.3, 13.8, z_ + 2.9))
    s.geste("monter", 0, 10.9, 0., "Monter à la vigie", .06, [0, H, 0, -9.6]); s.geste("monter", 0, 10.6, 0., "Descendre", H, [0, .06, 0, -9.6]); s.poste(-7, 5, pi, "accueil", 0, .06); comptoir(s, -7, 4, 0, 3, "#dfe3e4", z=.06, k="uni", pompes=False); [bureau(s, x, 14, pi, z=.06) for x in (-10, -6, 6, 10)]; banc(s, 8, 3, 0, 5, z=.06); s.poste(3, 8, 0, "gardien", 0, .06)
    s.entrees = [(0, -4)]; return s
# ------------------------------------------------------------------ parking, jardin et drapeaux dans la boucle
def aero_parking(): # même repère que l'aérogare, centré sur (870, 411)
    m = M(); m.f([(-196, -31, .035), (196, -31, .035), (196, 31, .035), (-196, 31, .035)], "#4b8a3c", "masse") if False else None
    for g in (-1, 1):
        x0, x1 = (31, 168) if g > 0 else (-190 + 0, -71); x0, x1 = (34, 166) if g > 0 else (-190, -72); m.f([(x0, -27, .04), (x1, -27, .04), (x1, 27, .04), (x0, 27, .04)], "#3b3c3e", "beton")
        for w in (23, 12, -13, -24): # rangées : w = 388, 399, 424, 435
            y = -(411 + 0 - 411) + w
            for i in range(int((x1 - x0 - 4) / 4) + 1): x = x0 + 2 + i * 4; m.f([(x - .07, y - 2.6, .05), (x + .07, y - 2.6, .05), (x + .07, y + 2.6, .05), (x - .07, y + 2.6, .05)], "#e9e8e2")
        for x in (x0 + 8, x1 - 8): place_libre(m, "P", x, -28)
    m.f([(-70, -27, .04), (32, -27, .04), (32, 27, .04), (-70, 27, .04)], "#4f8a3e", "masse"); [m.f([(x - 1.8, -30, .055), (x + 1.8, -30, .055), (x + 1.8, 30, .055), (x - 1.8, 30, .055)], "#d8cbb0", "carreau") for x in (-50, -19, 12)]; m.f([(-70, -1.6, .05), (32, -1.6, .05), (32, 1.6, .05), (-70, 1.6, .05)], "#d8cbb0", "carreau")
    m.tube([(-19, 0, 0), (-19, 0, .6)], 7.2, "#e2ded2", "granit", 28); m.tube([(-19, 0, .61), (-19, 0, .62)], 6.6, "#3a8a9a", "vitre", 28); m.tube([(-19, 0, .6), (-19, 0, 5.5), (-19, 0, 5.8)], [.9, .35, .5], "#f4f5f4", "pierre", 14); m.boule((-19, 0, 7.0), 1.5, "#d8b04a", "dore", 20, 14)
    for i in range(14): drapeau(m, -66 + i * 7.4, -25.5, 9.5)
    for x in range(-66, 32, 14): massif_(m, x, 20); massif_(m, x + 6, -18)
    return m
def massif_(m, x, y): R_ = random.Random(int(x * 7 + y)); [m.boule((x + R_.uniform(-1.6, 1.6), y + R_.uniform(-.8, .8), .35), R_.uniform(.45, .7), "#3a7a34", "masse", 7, 4) for _ in range(6)]; [m.boule((x + R_.uniform(-2, 2), y + R_.uniform(-1, 1), R_.uniform(.7, 1.0)), .14, R_.choice(["#d8347a", "#f2c21a", "#e8452e", "#f2f0ea"]), "uni", 5, 3) for _ in range(18)]
def grillage(): # clôture de sécurité : panneau de huit mètres, barbelés
    m = M(); c = "#8f979b"
    for x in (-4, 0): m.boite((x - .05, -.05, 0), (x + .05, .05, 2.5), c); m.tube([(x, 0, 2.5), (x, -.35, 2.9)], .035, c, n=4)
    for z in (.1, 1.25, 2.42): m.boite((-4, -.02, z), (4, .02, z + .04), c)
    for i in range(27): x = -4 + i * .3; m.boite((x - .012, -.012, .1), (x + .012, .012, 2.45), c)
    for k in (.1, .22, .34): m.tube([(-4, -k, 2.5 + k * 1.15), (4, -k, 2.5 + k * 1.15)], .012, "#5a6066", n=3, bouts=False)
    return m
def mat_lum(): # grand mât d'éclairage du tarmac
    m = M(); m.tube([(0, 0, 0), (0, 0, 24)], [.42, .2], "#c9cdcf", "dore", 12); m.tube([(0, 0, 0), (0, 0, .9)], .8, "#f2c21a", n=14); m.tube([(0, 0, 23.4), (0, 0, 23.7)], 1.5, "#8f979b", n=14); [(m.en(1.6 * cos(a), 1.6 * sin(a), a - pi / 2, 0), m.boite((-.45, -.2, 23.2), (.45, .2, 23.95), "#3a3f44"), m.f([(-.4, .21, 23.25), (-.4, .21, 23.9), (.4, .21, 23.9), (.4, .21, 23.25)], "#fff6e0", "phare")) for a in [k * pi / 4 for k in range(8)]]; m.en(); return m
# ------------------------------------------------------------------ engins de piste (l'avant vers -y)
def roues_(m, L, r=.36, l=.24, c="#16171a"): [(m.tube([(x - l / 2, y, r), (x + l / 2, y, r)], r, c, n=14), m.tube([(x - l / 2 - .01, y, r), (x + l / 2 + .01, y, r)], r * .5, "#b9bec2", n=10)) for x, y in L]
def e_bus(): # bus de piste large et bas
    m = M(); m.boite((-1.5, -6.6, .35), (1.5, 6.6, 1.15), "#f4f5f4"); m.boite((-1.5, -6.6, 1.15), (1.5, 6.6, 2.5), "#1f2c34", "vitre"); m.boite((-1.5, -6.6, 2.5), (1.5, 6.6, 3.0), "#f4f5f4"); m.boite((-1.515, -6.4, .75), (1.515, 6.4, .95), "#1f8fa0"); [m.boite((g * 1.51 - .01, y - .06, 1.15), (g * 1.51 + .01, y + .06, 2.5), "#f4f5f4") for g in (-1, 1) for y in (-5, -2.9, -1, 1, 2.9, 5)]; roues_(m, [(g * 1.3, y) for g in (-1, 1) for y in (-4.6, 4.4)], .42, .3); [m.boite((g * 1.1 - .2, -6.63, .6), (g * 1.1 + .2, -6.6, .8), "#fff6e0", "phare") for g in (-1, 1)]; lettres(m, "AÉROPORT DE LOMÉ", 0, 2.58, .26, -6.6, NAVY); return m
def e_tracteur(): # tracteur de repoussage
    m = M(); c = "#f2b81a"; m.boite((-1.35, -3.2, .4), (1.35, 3.2, 1.05), c); m.boite((-1.2, .2, 1.05), (1.2, 2.9, 1.25), "#2b2f33"); m.boite((-.95, -2.6, 1.05), (.95, -.6, 2.1), "#24465a", "vitre"); m.boite((-1.02, -2.7, 2.1), (1.02, -.5, 2.2), c); [m.boite((u - .05, y - .05, 1.05), (u + .05, y + .05, 2.1), "#17181a") for u in (-.96, .96) for y in (-2.6, -.6)]; m.boule((0, -1.6, 2.28), .12, "#ff9a1a", "phare", 8, 5); roues_(m, [(g * 1.15, y) for g in (-1, 1) for y in (-2.1, 2.1)], .5, .4); m.tube([(0, 3.2, .6), (0, 7.2, .5)], .07, ROUGE, n=7); return m
def e_bagages(): # petit tracteur et trois chariots de valises
    m = M(); m.boite((-.65, -5.6, .3), (.65, -3.4, .85), "#f4f5f4"); m.boite((-.6, -4.4, .85), (.6, -3.5, 1.2), "#f4f5f4"); m.tube([(0, -4.9, .85), (0, -4.7, 1.2)], .03, "#17181a", n=5); [m.boite((u - .03, y - .03, .85), (u + .03, y + .03, 1.9), "#17181a") for u in (-.6, .6) for y in (-5.3, -3.5)]; m.boite((-.66, -5.5, 1.9), (.66, -3.4, 1.96), "#1f8fa0"); roues_(m, [(g * .55, y) for g in (-1, 1) for y in (-5, -3.9)], .28, .18); R_ = random.Random(3)
    for k in range(3):
        y = -2.6 + k * 2.9; m.boite((-.75, y, .42), (.75, y + 2.4, .52), "#8f979b"); [m.boite((u - .03, v - .03, .5), (u + .03, v + .03, 1.75), "#8f979b") for u in (-.72, .72) for v in (y + .05, y + 2.35)]; m.boite((-.78, y, 1.75), (.78, y + 2.4, 1.8), "#1f4f9a"); roues_(m, [(g * .6, v) for g in (-1, 1) for v in (y + .4, y + 2)], .2, .14); m.tube([(0, y - .5, .4), (0, y, .4)], .03, "#17181a", n=4)
        for i in range(4):
            for j in range(2): h = R_.uniform(.25, .5); m.boite((-.66 + j * .68, y + .1 + i * .56, .52), (-.06 + j * .68, y + .6 + i * .56, .52 + h), R_.choice(["#1f2a44", "#8c1f2a", "#2a2c2e", "#3a6a5a", "#c98a2a", "#5a4a8a"])); R_.random() < .6 and m.boite((-.62 + j * .68, y + .14 + i * .56, .52 + h), (-.1 + j * .68, y + .55 + i * .56, .52 + h + .25), R_.choice(["#6a7076", "#8c1f2a", "#c98a2a"]))
    return m
def e_escabeau(h=3.45): # escalier mobile sur camionnette, l'avion est du côté +y
    m = M(); n = 15; c = "#f4f5f4"; m.boite((-1, -4.6, .35), (1, 1.6, .7), "#1f4f9a"); m.boite((-1, -4.6, .7), (-.05, -3.2, 1.9), "#1f4f9a"); m.f([(-.95, -4.61, 1.2), (-.1, -4.61, 1.2), (-.1, -4.61, 1.8), (-.95, -4.61, 1.8)], "#24465a", "vitre"); roues_(m, [(g * .85, y) for g in (-1, 1) for y in (-3.6, 1)], .36, .24)
    for i in range(n): y = -3.0 + i * .33; z = .55 + (h - .55) * (i + 1) / n; m.boite((-.05 if False else -.7, y, z - .05), (.7, y + .34, z), "#9aa2a6", "dore")
    for g in (-1, 1): m.f([(g * .75, -3.0, .35), (g * .75, 2.0, h - .3), (g * .75, 2.0, h + .15), (g * .75, -3.0, .8)], c); m.tube([(g * .75, -3.0, 1.55), (g * .75, 2.0, h + 1), (g * .75, 3.3, h + 1)], .035, ROUGE, n=6); [m.tube([(g * .75, -3 + k * 1.25, .7 + (h - .55) * k / 4), (g * .75, -3 + k * 1.25, 1.55 + (h - .55) * k / 4)], .025, c, n=4) for k in range(5)]
    m.boite((-.85, 1.95, h - .1), (.85, 3.35, h), "#9aa2a6", "dore"); m.tube([(0, 1.2, .7), (0, 1.9, h - .3)], .12, "#8f979b", n=8); return m
def e_citerne(): # camion avitailleur
    m = M(); m.boite((-1.25, -5.4, .6), (1.25, -3.4, 2.6), "#f4f5f4"); m.f([(-1.1, -5.42, 1.5), (1.1, -5.42, 1.5), (1.1, -5.42, 2.4), (-1.1, -5.42, 2.4)], "#24465a", "vitre"); [m.f([(g * 1.26, -5.2, 1.5), (g * 1.26, -3.8, 1.5), (g * 1.26, -3.8, 2.35), (g * 1.26, -5.2, 2.35)], "#24465a", "vitre") for g in (-1, 1)]; m.boite((-1.1, -3.3, .6), (1.1, 5.2, .9), "#2b2f33"); m.tube([(0, -3.0, 2.0), (0, -2.8, 2.0), (0, 4.8, 2.0), (0, 5.0, 2.0)], [.9, 1.15, 1.15, .9], "#dfe3e4", n=20); m.boite((-1.16, -2.6, 1.9), (1.16, 4.6, 2.15), ROUGE); m.T = Matrix.Translation((1.17, 1, 0)) @ Matrix.Rotation(pi / 2, 4, "Z"); lettres(m, "CARBURANT JET A-1", 0, 2.25, .4, 0, NAVY); m.T = Matrix.Translation((-1.17, 1, 0)) @ Matrix.Rotation(-pi / 2, 4, "Z"); lettres(m, "CARBURANT JET A-1", 0, 2.25, .4, 0, NAVY); m.T = Matrix(); roues_(m, [(g * 1.05, y) for g in (-1, 1) for y in (-4.4, 2.2, 3.6)], .5, .34); m.boule((0, -4.4, 2.7), .1, "#ff9a1a", "phare", 8, 5); return m
def e_pompier(): # camion de pompiers d'aéroport
    m = M(); c = "#d8281e"; m.boite((-1.5, -5.6, .8), (1.5, 5.6, 2.2), c); m.boite((-1.5, -5.6, 2.2), (1.5, -2.6, 3.3), "#1f2c34", "vitre"); m.boite((-1.52, -5.7, 3.3), (1.52, -2.5, 3.5), c); m.boite((-1.5, -2.6, 2.2), (1.5, 5.6, 3.3), c); m.boite((-1.52, -5.5, 1.35), (1.52, 5.5, 1.6), "#f4f5f4"); [m.boite((g * 1.51 - .01, y, 1.75), (g * 1.51 + .01, y + 1.7, 3.1), "#c9cdcf", "rideau") for g in (-1, 1) for y in (-2.2, -.2, 1.8, 3.6)]; m.tube([(0, -3.2, 3.5), (0, -3.2, 3.9), (0, -4.6, 4.1)], .1, "#c9cdcf", "dore", 8); [m.boite((g * 1.1 - .25, -5, 3.5), (g * 1.1 + .25, -4.7, 3.72), "#2a6aff", "phare") for g in (-1, 1)]; roues_(m, [(g * 1.25, y) for g in (-1, 1) for y in (-3.9, 2.2, 3.9)], .68, .45); return m
for f_ in (hangar_ligne, hangar_jet, hangar_bois, aero_tour, aero_parking, grillage, mat_lum, e_bus, e_tracteur, e_bagages, e_escabeau, e_citerne, e_pompier): chez_place(f_)
