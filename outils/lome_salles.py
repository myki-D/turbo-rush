# Suite de lome_societes.py : bars, restaurants et paillotes où l'on entre, et l'intérieur des agences, du siège et des écoles (photos des vidéos du 1er janvier 2027).
def murs4(m, x0, x1, y0, y1, z0, z1, ext, int_, F=(), D=(), A=(), G=(), **k): # quatre murs ; baies de la façade, de la droite, de l'arrière et de la gauche
    for a, b, q in (((x0, y0), (x1, y0), F), ((x1, y0), (x1, y1), D), ((x1, y1), (x0, y1), A), ((x0, y1), (x0, y0), G)): m.paroi(a, b, z0, z1, ext, int_, q, **k)
def guirlande(m, P, n=16, c=("#ffcf5a",), creux=.35): # ampoules sur un fil
    for a, b in zip(P, P[1:]):
        a, b = Vector(a), Vector(b); Q = [a.lerp(b, i / n) - Vector((0, 0, creux * sin(pi * i / n))) for i in range(n + 1)]; m.tube(Q, .008, "#1b1b1b", n=3, bouts=False); [m.boule(tuple(q - Vector((0, 0, .06))), .045, c[i % len(c)], "phare", 5, 4) for i, q in enumerate(Q[1:-1])]
def porte_(m, x, y, a, h=2.5, l=1.1, c="#5a3a22"): m.i.en(x, y, a); m.i.boite((0, -.03, .01), (l, .03, h), c, "bois"); m.i.tube([(l - .12, -.07, .95), (l - .12, -.07, 1.25)], .014, "#c9ccce", "dore", 5); m.i.en()
def parasol_(m, x, y, h=2.5, r=1.9, c="#e9e2d2"): # parasol carré de terrasse
    m.tube([(x, y, 0), (x, y, h + .5)], .035, "#5a3a22", "bois", 7); P = [(x + r * cos(a), y + r * sin(a), h) for a in [pi / 8 + k * pi / 4 for k in range(8)]]
    for p, q in zip(P, P[1:] + P[:1]): m.f([p, q, (x, y, h + .55)], c, "toile"); m.f([p, (p[0], p[1], h - .18), (q[0], q[1], h - .18), q], c, "toile")
def chaume(m, x, y, z, r, h, c="#a88a52", n=20, couches=5): # toit de paille en couches
    for k in range(couches):
        t0, t1 = k / couches, (k + 1) / couches; r0, r1 = r * (1 - t0) + .05, r * (1 - t1) * .94; z0, z1 = z + h * t0 - .10, z + h * t1 + .04; R_ = random.Random(k)
        for i in range(n): a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; j = [R_.uniform(-.07, .05) for _ in range(2)]; w = R_.uniform(.8, 1.12); m.f([(x + r0 * cos(a), y + r0 * sin(a), z0 + j[0]), (x + r0 * cos(b), y + r0 * sin(b), z0 + j[1]), (x + r1 * cos(b), y + r1 * sin(b), z1), (x + r1 * cos(a), y + r1 * sin(a), z1)], tuple(v * w for v in lin(c)[:3]) + (1,), "bois")
    m.f([(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z - .12) for i in range(n)][::-1], "#6a5432", "bois")

@lieu
def restaurant(): # salle aux tables de bois, mur de briques, comptoir aux lampes de cuivre, terrasse à nappes blanches
    m = Place(); m.genre = "restaurant"; X, Y1, H_ = 9, 13, 3.7; c = "#e9dfcc"
    murs4(m, -X, X, 0, Y1, 0, H_, c, "#efe6d6", F=[(.8, 6.6, .25, 2.9, "v"), (7.7, 10.3, 0, 2.6, "p"), (11.4, 17.2, .25, 2.9, "v")], D=[(1.2, 4.6, .9, 2.9, "v"), (5.6, 8, .9, 2.9, "v")], G=[(8, 11.6, .9, 2.9, "v")], cadre="#3a2a1e")
    dalle(m, -X - .5, -1.6, X + .5, Y1 + .4, H_, H_ + .5, "#3a2a1e", "bois", dessous="#8a5f3c"); lames(m, -X + .1, -2.5, 2.95, H_, -.13, "#8a5a34"); lames(m, 2.5, X - .1, 2.95, H_, -.13, "#8a5a34"); m.boite((-5.2, -1.72, H_ + .5), (5.2, -1.55, H_ + 1.75), "#241a14"); m.ens = (0, -1.73, H_ + .6, 10, 1.0)
    for z in (H_ + 1.9,): [m.tube([(x, -1.5, z - .1), (x, -2.0, z + .05), (x, -2.1, z - .05)], .02, "#1b1b1b", n=4) or m.tube([(x, -2.1, z - .1), (x, -2.1, z + .04)], [.11, .05], "#c9773a", "dore", 8) for x in (-4, -1.4, 1.4, 4)]
    m.sol(-X + .1, .1, X - .1, Y1 - .1, .06, "#7a5233", "bois"); m.plafond(-X + .1, .1, X - .1, Y1 - .1, H_ - .05, "#3a2c22"); m.i.en()
    for k in range(7): m.i.boite((-X + .1, .9 + k * 1.9, H_ - .28), (X - .1, 1.06 + k * 1.9, H_ - .05), "#5a3a22", "bois")
    m.i.f([(-X + .13, .1, .06), (-X + .13, 7.9 - 3, .06), (-X + .13, 4.9, H_ - .05), (-X + .13, .1, H_ - .05)][::-1], "#a5563a", "brique"); m.i.f([(-X + .13, 4.9, .06), (-X + .13, Y1 - .1, .06), (-X + .13, Y1 - .1, .9), (-X + .13, 4.9, .9)][::-1], "#a5563a", "brique")
    g = 1
    for x, y, n, rd in ((-6.9, 2.3, 4, False), (-3.5, 2.5, 4, True), (3.5, 2.5, 4, True), (6.9, 2.3, 4, False), (-6.9, 5.6, 4, False), (-3.3, 5.7, 4, False), (2.6, 5.7, 4, False), (6.9, 5.6, 4, True), (6.9, 8.9, 2, False), (-7.3, 9.2, 2, False)):
        table_resto(m, x, y, g, n, "#9a6a3e", "#3a2a20", rond=rd, z=.06, a=pi / 4 if rd else 0, bois=True); suspension(m, x, y, H_ - .05, 2.05, ("#d9772a", "#c9773a", "#3f5a45")[g % 3], .2, .42, g % 2 == 1); g += 1
    m.geste("table", -3.3, 6.44, 0 + pi, "S'asseoir et commander", .06, .46) if False else None
    comptoir(m, .6, 9.6, 0, 6.4, "#5a3620", "#2a2420", z=.06, led="#ffb25a"); etagere_bar(m, -.6, 12.85, pi, 3.6, z=.06) if False else None
    m.paroi((-4.2, 12.1), (5.6, 12.1), .06, H_ - .05, None, "#4a2e1c", [(6.4, 7.5, .06, 2.3, "p")], ep=.16, kint="bois"); etagere_bar(m, -1.2, 12.0, pi, 5.2, z=.06); [suspension(m, x, 9.5, H_ - .05, 2.1, "#c9773a", .15, .5 if x == .6 else 0, x == .6) for x in (-1.8, .6, 3.0)]
    for x in (-1.8, -.6, .6, 1.8): tabouret(m, x, 8.95, 0, "#7a4a2c", "comptoir", 0, .06)
    m.poste(-.4, 10.7, pi, "barman", 0, .06); m.poste(1.6, 10.7, pi, "barman", 1, .06); m.poste(3.4, 10.5, pi, "caisse", 0, .06); ecran(m.la(3.3, 9.75, pi, .06), 0, 0, 1.09, l=.34)
    m.la(7.3, 12.3, 0, .06); i = m.i; i.boite((-1.5, -.1, 0), (1.5, .6, .9), "#aeb3b6", "dore"); i.boite((-1.5, -.1, .9), (1.5, .6, .93), "#c9ccce", "dore"); [i.tube([(u, .25, .93), (u, .25, 1.12)], .15, "#6a6e72", "dore", 12) for u in (-1, -.3)]; i.boite((.2, .1, .93), (.9, .5, .96), "#ff7a2a", "lumiere"); i.boite((-1.3, .2, 2.0), (1.3, .65, 2.5), "#aeb3b6", "dore"); m.dur(-1.5, -.1, 1.5, .6, 1); m.poste(6.8, 11.7, 0, "cuisine", 0, .06)
    for x, y in ((-8.5, .6), (8.5, .6), (-8.5, 12.4), (-2.1, .55), (2.1, .55)): plante(m, x, y, 1.5, "#b5632f", .06)
    for x in (-5.4, -.2, 5): # plantes qui pendent du plafond
        for q in range(7): a = q * .9; m.i.T = Matrix(); P = [Vector((x, 7.6, H_ - .1)), Vector((x + .16 * cos(a), 7.6 + .16 * sin(a), H_ - .35)), Vector((x + .24 * cos(a), 7.6 + .24 * sin(a), H_ - .75 - .05 * q))]; [m.i.f([p + Vector((-.05, 0, 0)), p + Vector((.05, 0, 0)), r_ + Vector((.05, 0, 0)), r_ + Vector((-.05, 0, 0))], "#3f8040", lisse=True) for p, r_ in zip(P, P[1:])]
    cadre(m, -X + .16, 2.3, -pi / 2, 1.3, .9, 1.5); cadre(m, 4.6, 12.0, pi, .0001, .0001, 1) if False else None; m.lampe(0, 2, 3.3, .6); m.lampe(-.4, 11, 3.0, .7, "#ffc07a"); m.lampe(7, 11.5, 3.0, .6)
    # terrasse
    m.f([(-X - .5, -7.4, .03), (X + .5, -7.4, .03), (X + .5, 0, .03), (-X - .5, 0, .03)], "#b9a58a", "carreau")
    for x, y in ((-6.6, -4.2), (-2.9, -4.4), (2.9, -4.4), (6.6, -4.2)): parasol_(m, x, y, 2.5, 1.75, "#f1ece0"); table_resto(m, x, y, g, 4, "#f4f1ea", "#b5763e", "#f7f5ef", False, .03); g += 1
    for x0, x1 in ((-9.4, -1.6), (1.6, 9.4)): m.boite((x0, -7.3, 0), (x1, -6.95, .5), "#3a2a1e", "bois"); haie(m, x0 + .05, -7.25, x1 - .05, -7.0, .95); m.bloc((x0, -7.35, 0), (x1, -6.9, 1))
    guirlande(m, [(-9.3, -7.1, 3.1), (0, -6.9, 3.1), (9.3, -7.1, 3.1)], 20, ("#ffdf9a",)); [m.tube([(x, -7.1, 0), (x, -7.1, 3.15)], .04, "#3a2a1e", n=5) for x in (-9.3, 0, 9.3)] if False else [m.tube([(x, -7.12, 0), (x, -7.12, 3.15)], .04, "#3a2a1e", n=5) for x in (-9.3, 9.3)]; m.lampe(0, -4, 2.9, .9, "#ffcf8a", .05)
    for k in range(3): m.poste(4.6, 8.4 + k * .1, 0, "serveur", k, .06)
    m.postes[-1][0] = -5.2; m.postes[-1][1] = 8.6
    for x in (-3.0, -4.6, -6.2): m.boite((x - .01, -.9, .03), (x + .01, -.88, .05), "#3a2a1e") if False else None
    m.entrees = [(0, -8.2)]; return m

@lieu
def lounge(): # boîte de nuit : façade sombre à néons, long bar lumineux, piste à dalles de lumière, salon VIP, cabine du DJ
    m = Place(); m.genre = "lounge"; X, Y1, H_ = 9, 15, 4.2; n_ = "#17161c"; VI, BL, RO = "#a040ff", "#2a7bff", "#ff2f8a"
    murs4(m, -X, X, 0, Y1, 0, H_, n_, "#1b1922", F=[(7.4, 10.6, 0, 2.7, "p"), (1.2, 5.6, 1.0, 2.6, "v"), (12.4, 16.8, 1.0, 2.6, "v")], kext="beton", verre="#2a1c3a"); m.boite((-X - .2, -.2, H_), (X + .2, Y1 + .2, H_ + .9), n_, "beton")
    for z, c in ((H_ + .1, VI), (.18, BL)): [m.boite((a, -.24, z), (b, -.2, z + .07), c, "phare") for a, b in ((-X, -1.7), (1.7, X))]
    m.boite((-1.7, -.24, H_ + .1), (1.7, -.2, H_ + .17), VI, "phare"); [m.boite((x - .04, -.24, .18), (x + .04, -.2, H_ + .15), (VI, RO)[k % 2], "phare") for k, x in enumerate((-X + .1, -1.72, 1.72, X - .1))]; m.boite((-4.8, -.42, 3.0), (4.8, -.15, 4.05), "#0e0d12"); m.ens = (0, -.44, 3.05, 9.2, .95); m.boite((-2.2, -2.2, 2.75), (2.2, 0, 2.95), "#0e0d12"); m.boite((-2.2, -2.24, 2.8), (2.2, -2.2, 2.88), RO, "phare")
    m.f([(-9.3, -3.4, .03), (9.3, -3.4, .03), (9.3, 0, .03), (-9.3, 0, .03)], "#3a383e", "carreau"); m.f([(-1.2, -3.4, .036), (1.2, -3.4, .036), (1.2, 0, .036), (-1.2, 0, .036)], "#8c1f2a"); [m.tube([(s * 1.35, y, 0), (s * 1.35, y, .95)], .035, "#c9a25a", "dore", 7) for s in (-1, 1) for y in (-3, -1.6)]; [m.tube([(s * 1.35, -3, .88), (s * 1.35, -2.3, .7), (s * 1.35, -1.6, .88)], .03, "#8c1f2a", n=5) for s in (-1, 1)]
    m.sol(-X + .1, .1, X - .1, Y1 - .1, .05, "#2a272e", "granit"); m.plafond(-X + .1, .1, X - .1, Y1 - .1, H_ - .05, "#141218")
    # bar à gauche
    comptoir(m, -5.6, 7.6, pi / 2, 9, "#26202e", "#14121a", z=.05, led=VI, k="uni"); [m.i.en(-5.27, 3.4 + k * 1.05, pi / 2, .05) and m.i.boite((-.5, -.01, .18), (.46, .0, .92), (VI, BL, RO)[k % 3], "lumiere") for k in range(0)]; etagere_bar(m, -X + .14, 7.6, -pi / 2, 9, "#1c1824", "#8a4aff", 2.6, .05) if False else etagere_bar(m, -X + .14, 7.6, -pi / 2 + pi, 9, "#1c1824", "#7a5aff", 2.6, .05) if False else None
    M0 = m.la(-X + .15, 7.6, -pi / 2, .05); [M0.boite((-4.5, .0, w), (4.5, .32, w + .04), "#1c1824") for w in (.9, 1.35, 1.8, 2.25)]; M0.f([(4.5, .005, .95), (-4.5, .005, .95), (-4.5, .005, 2.6), (4.5, .005, 2.6)], "#6a4ae0", "lumiere"); [bouteilles(M0, -4.4, 4.4, .17, w + .04, 62, k) for k, w in enumerate((.9, 1.35, 1.8))]; M0.boite((-4.5, 0, 0), (4.5, .45, .9), "#1c1824"); m.dur(-4.5, 0, 4.5, .45, 2)
    for k in range(7): tabouret(m, -4.85, 4.0 + k * 1.2, pi / 2, "#c03a6a", "comptoir", 0, .05)
    for k, y in enumerate((5, 7.8, 10.4)): m.poste(-7.0, y, -pi / 2, "barman", k, .05)
    for k in range(5): suspension(m, -5.6, 4.0 + k * 1.8, H_ - .05, 2.35, "#2a2030", .13, 0, False)
    # piste
    R_ = random.Random(7); m.i.en()
    for a in range(6):
        for b in range(6): x, y = -.4 + a * .9, 5.2 + b * .9; m.i.boite((x + .02, y + .02, .05), (x + .88, y + .88, .085), ("#7a2aff", "#1f5aff", "#ff2f8a", "#12c0d0")[(a * 2 + b * 3) % 4], "lumiere")
    for k in range(16): a = k * 2.4; r = .5 + 1.9 * math.sqrt(k / 16); m.poste(2.3 + r * cos(a), 7.9 + r * sin(a), a + 1.2 + R_.uniform(-.6, .6), "danse", k, .085)
    m.geste("danser", 2.3, 7.9, 0, "Danser", .085); m.geste("danser", 3.6, 6.4, 1, "Danser", .085)
    m.i.en(); m.i.boule((2.3, 7.9, 3.5), .30, "#dfe3ee", "dore", 16, 10); m.i.tube([(2.3, 7.9, 3.7), (2.3, 7.9, H_)], .01, "#111111", n=4)
    for a in range(4): x = .2 + a * 1.4; m.i.tube([(x, 5.0, 3.95), (x, 5.15, 3.75)], [.10, .13], "#101014", n=10); m.i.boule((x, 5.17, 3.72), .09, (VI, BL, RO, "#20d0d0")[a], "lumiere", 8, 5)
    # DJ au fond, sur une estrade
    m.i.boite((-.6, 12.2, .05), (5.2, 14.9, .4), "#1c1a22"); m.sols.append([-.6, 12.2, 5.2, 14.9, .4, .4, 0]); m.i.boite((-.6, 12.17, .30), (5.2, 12.2, .36), VI, "lumiere"); m.la(2.3, 12.9, 0, .4); m.i.boite((-1.2, -.35, 0), (1.2, .35, 1.0), "#101014"); m.i.f([(-1.15, -.355, .12), (1.15, -.355, .12), (1.15, -.355, .88), (-1.15, -.355, .88)], "#2a1a4a", "lumiere"); [m.i.tube([(u, 0, 1.0), (u, 0, 1.03)], .19, "#2c2e33", n=18) for u in (-.7, .7)]; m.i.boite((-.3, -.25, 1.0), (.3, .25, 1.05), "#2c2e33"); m.dur(-1.2, -.35, 1.2, .35, 1.1); m.poste(2.3, 13.6, pi, "dj", 0, .4)
    for x in (-.1, 4.7): m.i.en(x, 13.2, 0, .4); m.i.boite((-.35, -.3, 0), (.35, .3, 1.7), "#0e0e11"); [m.i.tube([(0, -.3, z), (0, -.33, z)], r, "#26272b", n=14) for z, r in ((.45, .26), (1.05, .26), (1.48, .09))]; m.bloc((x - .35, 12.9, 0), (x + .35, 13.5, 2))
    tele(m, 2.3, Y1 - .13, pi, 3.6, 1.6, "#5a2ad0")
    # salons
    for k, (x, y, a, l) in enumerate(((8.2, 3.2, pi / 2, 3.0), (8.2, 7.4, pi / 2, 3.0), (8.2, 11.4, pi / 2, 2.6), (4.3, 1.2, 0, 2.6))): canape(m, x, y, a, l, "#4a1f3a" if k % 2 else "#2a2848", ("#c03a6a", "#8a5aff"), "salon", 20 + k, .05); d = 1.15; table(m, x - d * sin(a), y + d * cos(a), a, 1.0, .55, "#0e0d12", h=.42, k="granit", z=.05); m.i.en(x - d * sin(a), y + d * cos(a), a, .47); m.i.tube([(0, 0, 0), (0, 0, .2)], [.1, .12], "#c9ccce", "dore", 10); bouteilles(m.i, -.06, .06, 0, .05, 1, k); [m.i.tube([(u, .12, 0), (u, .12, .11)], [.026, .034], "#cfdde0", n=8) for u in (-.3, .28)]
    m.geste("asseoir", 4.3, 1.22, 0, "S'asseoir", .05, .46)
    for x, y in ((-8.4, .7), (8.4, 14.3), (-8.4, 14.3)): plante(m, x, y, 1.6, "#26222c", .05)
    for k, (x, y, c) in enumerate(((2.3, 7.4, VI), (.6, 9.4, BL), (4.0, 9.6, RO), (-7.2, 5, VI), (-7.2, 10, BL), (7.6, 3.6, RO), (7.6, 9, VI), (0, 2, "#ff9a5a"))): m.lampe(x, y, 3.5, 1.1, c, .07, 1 + k % 3 if k < 3 else 0)
    m.poste(1.9, -.9, pi, "videur"); m.poste(-1.9, -.9, pi, "videur", 1); m.entrees = [(0, -4.2)]; m.geste("bar", -4.85, 8.8, pi / 2, "Commander au bar", .05, .76); return m

@lieu
def paillote(): # bar-restaurant de plage : grande paillote ronde, tables sous parasols de paille, plancher de danse, transats face à la mer (vers +y)
    m = Place(); m.genre = "paillote"; z = .12
    N = 24; Q = lambda r, h: [(r * cos(2 * pi * i / N), r * sin(2 * pi * i / N), h) for i in range(N)]
    m.f(Q(6.2, z), "#9a7146", "bois"); [m.f([a, b, (b[0], b[1], 0), (a[0], a[1], 0)][::-1], "#5a4028") for a, b in zip(Q(6.2, z), Q(6.2, z)[1:] + Q(6.2, z)[:1])]; m.sols.append([-5.5, -5.5, 5.5, 5.5, z, z, 0]); chaume(m, 0, 0, 3.0, 7.0, 3.6)
    for k in range(8): a = pi / 8 + k * pi / 4; m.tube([(5.4 * cos(a), 5.4 * sin(a), 0), (5.4 * cos(a), 5.4 * sin(a), 3.5)], .12, "#6a4a2c", "bois", 8); m.bloc((5.4 * cos(a) - .12, 5.4 * sin(a) - .12, 0), (5.4 * cos(a) + .12, 5.4 * sin(a) + .12, 3))
    # bar rond au centre
    R1, R0 = 2.5, 1.9; n = 20; A = [pi / 2 + .30 + (2 * pi - .60) * k / n for k in range(n + 1)]
    for a, b in zip(A, A[1:]):
        p = lambda r, t, h: (r * cos(t), r * sin(t), h); m.f([p(R1 - .12, a, z), p(R1 - .12, b, z), p(R1 - .12, b, 1.1), p(R1 - .12, a, 1.1)], "#7a4a2c", "bois"); m.f([p(R1 + .08, a, 1.18), p(R1 + .08, b, 1.18), p(R0, b, 1.18), p(R0, a, 1.18)][::-1] if False else [p(R0, a, 1.18), p(R1 + .08, a, 1.18), p(R1 + .08, b, 1.18), p(R0, b, 1.18)], "#c9a26a", "bois"); m.f([p(R1 + .08, a, 1.1), p(R1 + .08, b, 1.1), p(R1 + .08, b, 1.18), p(R1 + .08, a, 1.18)], "#a5814f", "bois"); m.f([p(R0, b, z), p(R0, a, z), p(R0, a, 1.18), p(R0, b, 1.18)], "#5a3a22", "bois"); c = ((a + b) / 2); m.bloc((2.2 * cos(c) - .3, 2.2 * sin(c) - .3, 0), (2.2 * cos(c) + .3, 2.2 * sin(c) + .3, 1.2))
    m.tube([(0, 0, z), (0, 0, 6)], .16, "#6a4a2c", "bois", 8); m.bloc((-.5, -.5, 0), (.5, .5, 2.4))
    for w, r in ((1.0, .62), (1.5, .55), (1.95, .48)): m.tube([(0, 0, w), (0, 0, w + .04)], r, "#8a5f3c", "bois", 16); [bouteilles(m, r * .8 * cos(a) - .05, r * .8 * cos(a) + .05, r * .8 * sin(a), w + .04, 1, k + int(w * 9)) for k in range(12) for a in [k * pi / 6]]
    m.tube([(0, 0, z), (0, 0, 1.0)], .5, "#5a3a22", "bois", 16)
    for k in range(9): a = pi / 2 + .6 + (2 * pi - 1.2) * k / 8; tabouret(m, 3.05 * cos(a), 3.05 * sin(a), a + pi / 2, "#7a4a2c", "comptoir", 0, z)
    m.poste(1.25, -.2, -pi / 2 - .1, "barman", 0, z); m.poste(-1.2, .3, pi / 2, "barman", 1, z); m.geste("bar", 3.05 * cos(-.3), 3.05 * sin(-.3), -.3 + pi / 2, "Commander au bar", z, .76)
    [m.boule((4.2 * cos(a), 4.2 * sin(a), 2.5), .10, "#ffd28a", "phare", 8, 6) for a in [k * pi / 3 for k in range(6)]]; m.lampe(0, -3, 2.6, .8, "#ffc07a"); m.lampe(-2.6, 2, 2.6, .8, "#ffc07a"); m.lampe(2.6, 2, 2.6, .8, "#ffc07a")
    # tables sous petits parasols de paille
    g = 1
    for x, y in ((-9, -4.5), (-10, .5), (-8.6, 5), (9, -4.5), (10, .5)):
        m.tube([(x, y, 0), (x, y, 2.6)], .06, "#6a4a2c", "bois", 6); chaume(m, x, y, 2.25, 1.75, .95, n=12, couches=3); table_resto(m, x, y, g, 4, "#9a6a3e", ("#c8642a", "#2f7f8a", "#d9a53a")[g % 3], rond=True, a=pi / 4, role="table"); g += 1
    # plancher de danse, musique, guirlandes
    m.boite((-3.6, 7.4, 0), (4.4, 13, z), "#8a6238", "bois"); m.sols.append([-3.6, 7.4, 4.4, 13, z, z, 0]); [m.poste(.4 + r * cos(a), 10 + r * .8 * sin(a), a + 1.4, "danse", k, z) for k in range(12) for a, r in [(k * 2.4, .5 + 2.3 * math.sqrt(k / 12))]]; m.geste("danser", .4, 10, 0, "Danser", z)
    for x, y in ((-4.4, 7.2), (5.2, 7.2), (-4.4, 13.3), (5.2, 13.3)): m.tube([(x, y, 0), (x, y, 3.5)], .06, "#6a4a2c", "bois", 6)
    guirlande(m, [(-4.4, 7.2, 3.4), (5.2, 7.2, 3.4), (5.2, 13.3, 3.4), (-4.4, 13.3, 3.4), (-4.4, 7.2, 3.4)], 12, ("#ffcf5a", "#ff6a4a", "#6ad08a", "#5ab0ff")); guirlande(m, [(-4.4, 7.2, 3.4), (5.2, 13.3, 3.4)], 14, ("#ffcf5a",)); m.lampe(.4, 10, 3.0, 1.1, "#ffb45a", .06, 1)
    m.boite((-7.3, 9.3, 0), (-6.5, 11.5, 1.0), "#5a3a22", "bois"); m.bloc((-7.3, 9.3, 0), (-6.5, 11.5, 1)); [m.boite((-7.3, y - .35, 0), (-6.6, y + .35, 1.5), "#0e0e11") or m.bloc((-7.3, y - .35, 0), (-6.6, y + .35, 1.5)) for y in (8.6, 12.2)]; m.poste(-7.8, 10.4, -pi / 2, "dj")
    for k, x in enumerate((7.2, 9, 10.8)): transat(m, x, 10, pi, 0); m.postes.append([x, 10.0, 0, 0, "bain", k, .38]); m.geste("bronzer", x, 10.0, 0, "S'allonger", 0, .38) if k == 1 else None
    for k in range(3): m.poste(-.4 + k * .4, 4.2, pi, "serveur", k, z)
    m.boite((-3.2, -7.2, 2.3), (3.2, -7.05, 3.25), "#5a3a22", "bois"); [m.tube([(x, -7.1, 0), (x, -7.1, 3.4)], .07, "#6a4a2c", "bois", 6) for x in (-3, 3)]; m.ens = (0, -7.22, 2.33, 6.2, .88); m.entrees = [(0, -9)]; return m

def maquis(ancien=LIEUX["bar"]): # le petit bar de rue déjà modelé : on y ajoute ses clients
    q = ancien(); m = Place(); [setattr(m, k, getattr(q, k)) for k in ("V", "F", "C", "K", "U", "Z", "N")]; m.ens = q.ens; m.genre = "maquis"; m.bloc((-5.5, 2, 0), (5.5, 6, 3.4)); m.bloc((-3.9, 1.1, 0), (3.9, 1.9, 1.2))
    for g, x in ((1, -3.4), (2, 3.4)):
        m.bloc((x - .45, -2.85, 0), (x + .45, -1.95, .8))
        for a in (0, 1.57, 3.14, 4.71): m.poste(x + cos(a) * 1.05, -2.4 + sin(a) * 1.05, a + pi / 2, "table", g, 0, .46)
    m.poste(-1, 2.0, pi, "barman") if False else None; m.poste(0, .7, 0, "debout", 0); m.poste(1.4, .7, 0, "debout", 1); m.poste(5, -.2, 2.2, "serveur", 0); [m.poste(x, y, a, "danse", k) for k, (x, y, a) in enumerate(((-.6, -4.4, .4), (.7, -4.2, -.7), (.1, -3.4, 3.0)))]; m.geste("bar", -1.6, .75, 0, "Commander à boire", 0, 0); m.geste("danser", 0, -4, 0, "Danser"); m.lampe(-3.4, -2.4, 2.4, .7, "#ffcf8a"); m.lampe(3.4, -2.4, 2.4, .7, "#ffcf8a"); m.entrees = [(0, -6.4)]; return m
LIEUX["bar"] = maquis

# ------------------------------------------------------------------ intérieurs des bâtiments de lome_societes.py
def banc_double(s, x, y, a, g, z=0., role="eleve"): # table-banc d'écolier : bois rouge, cadre noir, deux places
    m = s.la(x, y, a, z); m.boite((-.58, .30, .70), (.58, .74, .735), "#8a4a2a", "bois"); m.boite((-.56, .70, .52), (.56, .73, .70), "#8a4a2a", "bois"); m.boite((-.56, .34, .56), (.56, .72, .58), "#6a3a22", "bois"); m.boite((-.58, -.22, .42), (.58, .16, .455), "#8a4a2a", "bois"); m.boite((-.58, -.25, .66), (.58, -.22, .86), "#8a4a2a", "bois")
    for u in (-.54, .54): [m.tube([(u, v, 0), (u, v, h)], .016, "#1e2022", n=5) for v, h in ((.68, .7), (-.23, .86))]; m.tube([(u, .68, .05), (u, -.23, .05)], .016, "#1e2022", n=5); m.tube([(u, .34, .7), (u, .1, .42)], .014, "#1e2022", n=5)
    for u in (-.28, .28): m.boite((u - .12, .42, .737), (u + .10, .60, .745), "#f4f2ea"); s.poste(x + cos(a) * u, y + sin(a) * u, a, role, g, z, .46)
    s.dur(-.58, .3, .58, .72, .75)
def classe(s, x0, y0, x1, y1, z, H_, g, sens, rideau=None): # tableau du côté « sens » (+1 : vers +x)
    a = -pi / 2 * sens; xb = x1 - .03 if sens > 0 else x0 + .03; cy = (y0 + y1) / 2; b = s.la(xb, cy, a + pi, z); b.boite((-2.0, 0, .95), (2.0, .04, 2.2), "#8a5a34", "bois"); b.f([(1.95, .045, 1.0), (-1.95, .045, 1.0), (-1.95, .045, 2.15), (1.95, .045, 2.15)], "#1f3b30"); b.boite((-1.95, .04, .93), (1.95, .12, .96), "#8a5a34", "bois")
    T0 = b.T; b.T = T0 @ Matrix.Rotation(pi, 4, "Z"); lettres(b, ("Lundi : la fraction", "L'eau et la vie", "Le Togo", "x + 3 = 7")[g % 4], 0, 1.72, .18, -.02, "#f4f2ea"); [lettres(b, t, 0, 1.45 - .2 * k, .11, -.02, "#dfe6dc") for k, t in enumerate(("1. Je lis la consigne", "2. Je réponds dans mon cahier"))]; b.T = T0
    s.la(xb - sens * 1.15, cy + 1.7, a + pi, z); s.i.boite((-.65, -.3, .72), (.65, .3, .76), "#8a5a34", "bois"); [s.i.boite((u - .03, v - .03, 0), (u + .03, v + .03, .72), "#6a4328", "bois") for u in (-.6, .6) for v in (-.26, .26)]; s.dur(-.65, -.3, .65, .3, .76); s.i.boite((-.3, -.12, .762), (-.05, .14, .82), "#b3262a"); s.i.boite((.1, -.1, .762), (.35, .12, .785), "#f4f2ea"); s.poste(xb - sens * .95, cy - .3, a + pi, "prof", g, z)
    n = int((abs(x1 - x0) - 3.0) / 1.25); q = 3 if y1 - y0 > 5.6 else 2
    for i in range(n):
        for j in range(q): banc_double(s, xb - sens * (2.75 + i * 1.25), y0 + (y1 - y0) * (j + .5) / q + (.0 if q == 3 else 0), a, g, z)
    for i in range(2): x = x0 + (x1 - x0) * (i + .5) / 2; s.lampe(x, cy, z + H_ - .35, .95, "#f4f6ff")
    s.geste("classe", xb - sens * (2.75 + (n - 1) * 1.25), y0 + (y1 - y0) * .5 / q + .28 * (1 if sens < 0 else -1), a, "Suivre le cours", z, .46); s.geste("tableau", xb - sens * .7, cy + .6, a, "Écrire au tableau", z)
def dalles_(s, x0, y0, x1, y1, z): # faux plafond à carrés lumineux
    s.plafond(x0, y0, x1, y1, z, "#eef0ee", 2); s.i.T = Matrix(); [s.i.f([(x - .012, y1, z - .006), (x + .012, y1, z - .006), (x + .012, y0, z - .006), (x - .012, y0, z - .006)], "#c9cccb") for x in [x0 + .6 * k for k in range(1, int((x1 - x0) / .6))]]; [s.i.f([(x0, y + .012, z - .006), (x1, y + .012, z - .006), (x1, y - .012, z - .006), (x0, y - .012, z - .006)], "#c9cccb") for y in [y0 + .6 * k for k in range(1, int((y1 - y0) / .6))]]
def dedans_cours(m): # hall rond, couloir, quatre classes et la salle des professeurs
    m.genre = "ecole"; C, H_, z = "#ece3cf", 4.25, .06; cl = "#d9c08a"
    m.sol(-16.9, .1, 16.9, 14.9, z, cl, "carreau"); [m.i.en() and m.sol(x, y, X, .1, z, cl, "carreau") for x, X, y in ((-5, 5, -1.6), (-4.2, 4.2, -3), (-2.8, 2.8, -4.5))]; dalles_(m, -16.9, .1, 16.9, 14.9, H_); m.plafond(-5, -4.6, 5, .1, H_, "#eef0ee")
    par = dict(ep=.15, cadre="#5a3a22"); P = lambda a, b, B=(): m.paroi(a, b, z, H_, None, C, B, **par); d = lambda s: (s, s + 1.1, z, 2.35, "p"); f = lambda a, b: (a, b, 1.2, 2.5, "v")
    P((-17, 6), (-5.6, 6), [d(1.2), f(3.6, 5.6), f(6.4, 8.4), d(9.3)]); P((5.4, 6), (17, 6), [d(1.2), f(3.4, 5.4), f(6.2, 8.2), d(9.4)]); P((-5.6, 0), (-5.6, 6)); P((5.4, 0), (5.4, 6)); P((-17, 8.6), (17, 8.6), [d(1.2), f(3.6, 5.6), f(6.4, 8.4), d(9.3), d(12.2), f(14.4, 16.4), f(17.2, 19.2), d(20.3), d(24.4), f(27, 30)]); P((-5.6, 8.6), (-5.6, 15)); P((5.4, 8.6), (5.4, 15))
    [m.i.boite((x, 5.9 if y < 7 else 8.49, z), (x + .9, 5.95 if y < 7 else 8.54, 2.3), "#4a2a1c", "bois") for x, y in ()]
    classe(m, -16.9, .1, -5.7, 5.9, z, H_, 1, -1); classe(m, 5.5, .1, 16.9, 5.9, z, H_, 2, 1); classe(m, -16.9, 8.7, -5.7, 14.9, z, H_, 3, -1); classe(m, -5.5, 8.7, 5.3, 14.9, z, H_, 4, 1)
    for k, (x, y, a) in enumerate(((7.6, 11.3, 0), (10.4, 11.3, 0), (13.4, 11.3, 0))): bureau(m, x, y, a, "#8a5a34", "employe", 1, siege="#c8642a", z=z)
    table(m, 11, 13.4, 0, 3.2, 1.0, "#9a6a3e", z=z) if False else None; i = m.la(16.7, 11.8, pi / 2, z); i.boite((-2.6, 0, 0), (2.6, .4, 2.1), "#6a4328", "bois"); [i.boite((-2.5 + k * .09, .41, .2 + w * .48), (-2.43 + k * .09, .46, .5 + w * .48), ("#8c2f2a", "#2f4f6a", "#c9a24a", "#3f6a45", "#d9d2c0")[(k * 3 + w) % 5]) for w in range(4) for k in range(55)]; m.dur(-2.6, 0, 2.6, .45, 2.1); m.lampe(11, 11.5, H_ - .4, 1.0, "#f4f6ff")
    for x in (-13, -6.5, 0, 6.5, 13): m.lampe(x, 7.3, H_ - .4, .55, "#f4f6ff")
    m.lampe(0, 2, H_ - .4, 1.0, "#fff0d8"); comptoir(m, -3.4, 3.2, -pi / 2 + pi, 2.6, "#8a5a34", "#e9e4d8", pompes=False, z=z); m.poste(-4.3, 3.2, -pi / 2, "accueil", 0, z); ecran(m.la(-3.6, 3.7, -pi / 2, z), 0, 0, 1.09, l=.4); [plante(m, x, y, 1.5, "#ecebe6", z) for x, y in ((4.8, .6), (4.8, 5.3), (-4.9, 5.4), (16.2, 7.3))]; [chaise(m, 4.9, 1.8 + k * .62, pi / 2, "#c8642a", "#1e2022", "attente", k, z) for k in range(5)]; cadre(m, 5.3, 3.1, pi / 2, 1.8, 1.0, 1.6, "#2c4f6a", "#c8202e")
    m.i.en(-1.0, 8.5, 0, z); lettres(m.i, "Cours Lumière", 0, 2.75, .36, -.02, "#c8202e"); m.i.en(); [m.poste(x, 7.3 + .5 * (-1) ** k, (-1) ** k * pi / 2, "couloir", k, z) for k, x in enumerate((-12, -8, -3, 3.5, 8.5, 12.5))]; [m.poste(x, y, a, "cour", k) for k, (x, y, a) in enumerate(((-13, -4, 0), (-12.2, -4.8, 1.2), (-11, -3.2, -2), (-7.4, -5, .5), (-6.6, -4.2, 2.4), (7, -4.4, 0), (8, -4.8, 1), (11.4, -3.4, -1), (12.2, -4, 2), (13.8, -5, -.4)))]; m.entrees = [(0, -12.6)]
def dedans_ceet(m): # agence : guichets vitrés, rangées d'attente, bureaux derrière
    m.genre = "ceet"; z, H_, O = .06, 3.45, "#e07a24"; m.sol(-10.9, 1.1, 10.9, 9.9, z, "#dcd6c8", "carreau"); dalles_(m, -10.9, 1.1, 10.9, 9.9, H_); m.i.en(); m.i.boite((-10.88, 1.1, z), (-10.84, 9.9, 1.0), O)
    for k, x in enumerate((-7.6, -4.9, -2.2)): comptoir(m, x, 5.5, 0, 2.5, "#e9e4d8", "#6a7074", h=1.02, pompes=False, k="uni", z=z); m.i.boite((-1.25, -.15, .1), (1.25, -.18, .22), O); m.v.en(x, 5.5, 0, z); m.v.f([(-1.2, 0, 1.3), (1.2, 0, 1.3), (1.2, 0, 2.1), (-1.2, 0, 2.1)], "#7fa4a8", "vitre"); m.v.en(); [m.i.boite((u - .02, -.02, 1.0), (u + .02, .02, 2.12), "#8f9498") for u in (-1.22, 1.22)]; ecran(m.i, .55, .12, 1.03, pi, l=.38); T0 = m.i.T; lettres(m.i, "Guichet %d" % (k + 1), 0, 2.2, .2, 0, "#c8202e"); m.poste(x, 6.25, pi, "guichet", k, z); m.poste(x + .1, 4.75, 0, "client", k, z); k == 1 and m.geste("facture", x - .7, 4.7, 0, "Payer sa facture", z)
    for r, y in enumerate((2.0, 3.0)): [chaise(m, -8.6 + k * .62, y, 0, "#c8642a", "#3a3d40", "attente", r * 10 + k, z) for k in range(8)]
    m.paroi((-10.9, 7.4), (4.2, 7.4), z, H_, None, "#efe9dc", [(.8, 1.8, z, 2.3, "p"), (3, 6, 1.1, 2.3, "v"), (8, 11, 1.1, 2.3, "v"), (12.9, 13.9, z, 2.3, "p")], ep=.14); m.paroi((4.2, 1.1), (4.2, 7.4), z, H_, None, "#efe9dc", [(.4, 2.2, .9, 2.4, "v"), (2.5, 3.6, z, 2.3, "p"), (4, 5.8, .9, 2.4, "v")], ep=.14) if False else m.paroi((4.4, 1.1), (4.4, 7.4), z, H_, None, "#efe9dc", [(.4, 2.2, .9, 2.4, "v"), (2.5, 3.6, z, 2.3, "p"), (4, 5.8, .9, 2.4, "v")], ep=.14)
    for k, x in enumerate((-8.4, -5.6, -2.8, 0)): bureau(m, x, 8.3, 0, "#b9a07a", "employe", 1, z=z)
    for k, (x, y) in enumerate(((7.4, 3.6), (7.4, 7.9))): bureau(m, x, y, pi, "#9a6a3e", "employe", 2, l=1.7, z=z); chaise(m, x - .4, y - 1.6, 0, "#c8642a", "#3a3d40", "visiteur", k, z); chaise(m, x + .4, y - 1.6, 0, "#c8642a", "#3a3d40", "visiteur", k + 4, z)
    for x, y in ((-10.3, 1.7), (3.7, 1.7), (10.3, 1.7), (3.6, 6.8)): plante(m, x, y, 1.4, z=z)
    m.la(3.7, 4.4, pi / 2, z); m.i.boite((-.25, -.2, 0), (.25, .15, 1.35), "#3a3d40"); m.i.f([(.2, .155, .95), (-.2, .155, .95), (-.2, .155, 1.25), (.2, .155, 1.25)], "#4fa0d8", "lumiere"); m.dur(-.25, -.2, .25, .2, 1.3); tele(m, -10.84, 3.4, -pi / 2, 1.4, 1.5); m.i.en(-3.4, 7.3, 0, 0); m.i.T = Matrix.Translation((-4.9, 7.32, 0)); m.i.en()
    for x, y in ((-7, 3.2), (-1.5, 3.2), (-5, 8.7), (1.5, 8.7), (7.5, 3), (7.5, 7.6)): m.lampe(x, y, H_ - .35, .9, "#f4f6ff")
    m.entrees = [(1.2, -9)]
def dedans_yas(m): # boutique jaune et bleue : comptoirs ronds orange, tables de téléphones, murs d'écrans, bureaux au fond
    m.genre = "yas"; z, H_, J, B, O = .06, 3.82, "#f6bd12", "#12357f", "#e8862a"; m.sol(-11.4, .1, 11.3, 11.9, z, "#e4e1da", "carreau"); m.plafond(-11.4, .1, 11.3, 11.9, H_, "#f4f2ec", 2)
    for x, y in ((-3.4, 4.9), (.6, 4.9), (4.6, 4.9)): # comptoirs ronds
        m.la(x, y, 0, z); i = m.i
        for k in range(14): a, b = pi * 1.0 + pi * k / 14, pi + pi * (k + 1) / 14; q = lambda r, t, h: (r * cos(t), .1 + r * .75 * sin(t), h); i.f([q(1.15, a, 0), q(1.15, b, 0), q(1.15, b, 1.02), q(1.15, a, 1.02)], O, lisse=True); i.f([q(1.22, a, 1.02), q(1.22, b, 1.02), q(.75, b, 1.02), q(.75, a, 1.02)], "#f4f1ea"); i.f([q(1.16, a, .1), q(1.16, b, .1), q(1.16, b, .2), q(1.16, a, .2)], "#ffe08a", "lumiere")
        m.dur(-1.15, -.8, 1.15, -.15, 1.05); ecran(i, .35, -.35, 1.03, pi, l=.4); m.poste(x, y + .3, pi, "guichet", int(x * 3) + 20, z); m.poste(x - .1, y - 1.15, 0, "client", int(x * 3) + 20, z)
    m.geste("credit", 1.3, 3.75, 0, "Acheter du crédit", z)
    for k, (x, y) in enumerate(((-8.6, 2.9), (-8.6, 6.0), (8.0, 6.6), (6.9, 2.6))): # tables rondes d'exposition
        m.la(x, y, 0, z); m.i.tube([(0, 0, 0), (0, 0, .9)], .55, "#f4f1ea", n=22); m.i.tube([(0, 0, .9), (0, 0, .96)], .72, J, n=24); m.dur(-.6, -.6, .6, .6, 1); [m.i.boite((.45 * cos(a) - .04, .45 * sin(a) - .08, .965), (.45 * cos(a) + .04, .45 * sin(a) + .08, .98), "#15171b") for a in [j * pi / 3 for j in range(6)]]; m.i.boite((-.12, -.02, .96), (.12, .02, 1.22), B); m.poste(x + .95, y - .5, .9 + pi / 2, "curieux", k, z)
    m.i.en(); [m.i.boite((-11.36, y, .5), (-11.28, y + 1.5, 2.6), c) for y, c in ((1.0, B), (2.7, J), (4.4, B), (6.1, J))]; [tele(m, -11.26, y + .75, -pi / 2, 1.3, 1.5, im) for y, im in ((1.0, "#ffd21f"), (4.4, "#2f8ad8"))]
    m.paroi((-11.4, 8.2), (11.3, 8.2), z, H_, None, J, [(1, 2.1, z, 2.4, "p"), (3.4, 7.2, .9, 2.5, "v"), (15, 19.5, .9, 2.5, "v"), (20.4, 21.5, z, 2.4, "p")], ep=.16); m.i.en(0.2, 8.1, 0, 0); lettres(m.i, "yas", 0, 1.9, 1.0, -.02, B); m.i.en(); m.i.boite((-11.3, 8.08, z), (11.2, 8.11, .5), B)
    for x in (-9.6, -7.6, -5.6, -3.4): bureau(m, x, 9.6, 0, "#9a6a3e", "employe", 1, l=1.5, siege="#e0a81a", z=z)
    table(m, 4.5, 10.2, 0, 3.4, 1.2, "#f4f1ea", z=z, k="uni"); [chaise(m, 4.5 + u, 10.2 + s * .95, 0 if s < 0 else pi, B if k % 2 else "#e0a81a", "#c9ccce", "reunion", k, z) for k, (u, s) in enumerate([(u, s) for u in (-1.2, 0, 1.2) for s in (-1, 1)])]; tele(m, 4.5, 11.85, pi, 1.7, 1.4, "#2f6fb0")
    for x, y, a in ((9.6, 7.5, pi), (8.9, 7.5, pi), (10.3, 7.5, pi)): chaise(m, x, y, a, "#f4f1ea", "#c9ccce", "attente", int(x * 5), z)
    for x, y in ((-10.8, .7), (7.2, .8), (10.8, 5), (-10.7, 11.3), (10.6, 11.3)): plante(m, x, y, 1.6, "#f4f1ea", z)
    for x, y in ((-8.5, 4), (-2.5, 3), (3.5, 3), (8.5, 5), (-7, 10), (0, 10), (6, 10)): m.lampe(x, y, H_ - .35, .95, "#fff4e0")
    m.entrees = [(-6, -5)]
def dedans_siege(m): # siège de la CEET : accueil, plateau de bureaux, salle de contrôle aux grands écrans, salle de réunion vitrée
    m.genre = "ceet"; z, H_ = .06, 3.9; m.sol(-3.9, 2.1, 18.9, 16.9, z, "#d4d2cb", "granit"); dalles_(m, -3.9, 2.1, 18.9, 16.9, H_)
    comptoir(m, .2, 6.6, 0, 3.4, "#8a5a34", "#e9e4d8", pompes=False, z=z); m.i.boite((-1.5, -.2, .25), (1.5, -.23, .8), "#f7f6f1"); lettres(m.i, "CEET", 0, .33, .4, -.24, "#d8232a"); m.poste(-.5, 7.4, pi, "accueil", 0, z); m.poste(.9, 7.4, pi, "accueil", 1, z); ecran(m.i, -.6, .15, 1.09, pi, l=.4); m.geste("facture", 1.1, 5.8, 0, "Demander un raccordement", z)
    canape(m, -3.3, 5.2, -pi / 2, 2.2, "#c8642a", ("#f4f1ea",), "attente", 30, z); table(m, -2.1, 5.2, 0, .7, .7, "#17181a", h=.4, k="granit", z=z)
    for r, y in enumerate((3.6, 6.0, 8.4)): [bureau(m, 6.8 + k * 1.9, y, (0, pi)[r % 2] if False else 0, "#c9b28a", "employe", 1, l=1.6, z=z) for k in range(6)]
    m.paroi((4.4, 11), (18.9, 11), z, H_, None, "#e4e1d8", [(.6, 1.8, z, 2.4, "p"), (2.4, 6.4, .9, 2.8, "v"), (7.2, 13.6, .9, 2.8, "v")], ep=.14); m.paroi((4.4, 11), (4.4, 17), z, H_, None, "#e4e1d8", ep=.14); m.paroi((-3.9, 10), (4.4, 10), z, H_, None, "#e4e1d8", [(.5, 3.2, .3, 2.9, "v"), (3.6, 4.7, z, 2.4, "p"), (5.1, 7.9, .3, 2.9, "v")], ep=.12)
    for k in range(5): tele(m, 6.3 + k * 2.55, 16.85, pi, 2.4, 1.5, ("#14406a", "#1a5a4a", "#123a5f", "#5a3a14", "#14406a")[k])
    for x in (7.2, 9.4, 11.6, 13.8, 16): bureau(m, x, 13.3, 0, "#3a3d40", "controle", 1, l=1.9, z=z)
    table(m, .3, 13.5, 0, 4.2, 1.4, "#8a5a34", z=z); [chaise(m, .3 + u, 13.5 + s * 1.05, 0 if s < 0 else pi, "#1d2022", "#8f9498", "reunion", k, z) for k, (u, s) in enumerate([(u, s) for u in (-1.5, -.5, .5, 1.5) for s in (-1, 1)])]; tele(m, .3, 16.85, pi, 2.2, 1.3)
    for x, y in ((-3.3, 2.8), (3.8, 2.8), (18.3, 2.8), (18.3, 10.3), (-3.3, 9.4), (3.8, 16.3)): plante(m, x, y, 1.7, z=z)
    for x, y in ((0, 5), (7.5, 4.5), (12, 4.5), (16.5, 4.5), (8, 9), (14, 9), (0, 13.5), (8, 14), (14, 14)): m.lampe(x, y, H_ - .4, 1.0, "#f4f6ff")
    m.entrees = [(-6.5, -7)]
# ------------------------------------------------------------------ petits objets tenus ou posés, et voitures du garage
@lieu
def p_plat():
    m = M(); m.tube([(0, 0, 0), (0, 0, .012), (0, 0, .024)], [.07, .125, .135], "#f4f2ec", "carreau", 16); m.boule((-.03, .01, .03), .055, "#f3ead2", n=8, m=5); m.boule((.045, -.015, .03), .045, "#a8481c", n=8, m=5); m.boule((.02, .055, .028), .03, "#3f7a34", n=6, m=4); return m
@lieu
def p_verre():
    m = M(); m.tube([(0, 0, 0), (0, 0, .085)], [.026, .032], "#d9841c", n=9); m.tube([(0, 0, .085), (0, 0, .125)], [.033, .034], "#e9f1f2", n=9); return m
@lieu
def ballon_b(): m = M(); m.boule((0, 0, 0), .123, "#c8642a", n=16, m=12); [m.tube([(.1235 * cos(t) * (1 if k else cos(0)), .1235 * sin(t) * (0 if k else 1), .1235 * sin(t) if k else 0) for t in [i * pi / 10 for i in range(21)]], .003, "#1b1411", n=3) for k in (0, 1)]; return m
@lieu
def ballon_f():
    m = M(); m.boule((0, 0, 0), .11, "#f2f2ee", n=16, m=12); g = (1 + 5 ** .5) / 2
    for p in [(0, s * 1, t * g) for s in (-1, 1) for t in (-1, 1)] + [(s * 1, t * g, 0) for s in (-1, 1) for t in (-1, 1)] + [(t * g, 0, s * 1) for s in (-1, 1) for t in (-1, 1)]: v = Vector(p).normalized(); q = v.orthogonal().normalized(); w = v.cross(q); m.f([tuple(v * .1115 + q * .034 * cos(a) + w * .034 * sin(a)) for a in [2 * pi * i / 5 for i in range(5)]], "#17181b")
    return m
CAISSE = {"peinture": ("#ffffff", "laque"), "noir": ("#101113", "uni"), "plastique": ("#1a1b1d", "uni"), "laque": ("#0b0c0e", "granit"), "toit": ("#0b0c0e", "granit"), "pneu": ("#151516", "uni"), "vitre": ("#10181c", "vitre"), "vitre_sombre": ("#10181c", "vitre"), "chrome": ("#d9dde2", "dore"), "alu": ("#b4b8bc", "dore"), "jante": ("#8f9498", "dore"), "jante_usinee": ("#c9ccd0", "dore"), "optique": ("#c3ccd6", "dore"), "feu_blanc": ("#f2f6ff", "uni"), "feu_rouge": ("#a80f14", "granit"), "rouge": ("#a80f14", "uni"), "orange": ("#e8791c", "uni"), "clignotant": ("#e8791c", "uni"), "etrier": ("#b3141a", "uni"), "plaque": ("#f2d21a", "uni"), "jaune": ("#f2c21a", "uni"), "enseigne": ("#f2c21a", "uni"), "numero": ("#f4f4f0", "uni"), "encre": ("#101113", "uni"), "caisse_bas": ("#2b2d30", "uni"), "peau": ("#5a3a28", "uni"), "casque": ("#a3161c", "uni")}
def garee(cle, but=9000): # version allégée d'une voiture du joueur, dans la matière commune de la ville
    def fn():
        av = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(G, "modeles", "voitures", cle + ".glb")); O = [o for o in set(bpy.data.objects) - av]; T_ = [o for o in O if o.type == "MESH" and not o.name.startswith(("Ombre", "Pilote"))]; n = sum(len(o.data.polygons) for o in T_); m = M(); bpy.context.view_layer.update()
        for o in T_:
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bm.to_mesh(o.data); bm.free(); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, but / n); d.use_collapse_triangulate = True; me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = o.matrix_world
            for p in me.polygons: c, k = CAISSE.get(me.materials[p.material_index].name.split(".")[0], ("#2b2d30", "uni")); m.f([tuple(W @ me.vertices[i].co) for i in p.vertices], c, "peint" if k == "laque" else k, lisse=p.use_smooth)
        for o in O: bpy.data.objects.remove(o)
        return m
    return fn
for _c in "t1 t2 x70 x70plus x90plus dashing s05 s06 s07 grandavenue x50 agou fazao kara harmattan keran oti taxi moto".split(): LIEUX["g_" + _c] = garee(_c, 3500 if _c == "moto" else 9000)
