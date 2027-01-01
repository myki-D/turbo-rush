# Suite de lome_interieurs.py : la villa du joueur, sur son terrain de 100 x 76 m (rue vers -y). Photos : deux dalles blanches en porte-à-faux, tours de pierre, grandes baies sombres, piscine en L, garage long et bas.
W1, PIERRE, NOIR, BOIS_, SOLB, MUR_I = "#f3f1ec", "#a39786", "#1e2124", "#8a5f3c", "#ecebe7", "#efece5"
def parement(m, x0, y0, x1, y1, z0, z1): # tour habillée de pierres en lits irréguliers
    R_ = random.Random(int(x0 * 10 + y0)); m.boite((x0 + .05, y0 + .05, z0), (x1 - .05, y1 - .05, z1), "#8d8272", "pierre"); z = z0
    while z < z1 - .02:
        h = min(R_.uniform(.14, .34), z1 - z)
        for fx, fy, l, a in ((x0, y0, x1 - x0, 0), (x1, y0, y1 - y0, pi / 2), (x1, y1, x1 - x0, pi), (x0, y1, y1 - y0, -pi / 2)):
            u = 0.
            while u < l - .02: w = min(R_.uniform(.35, .95), l - u); w = l - u if l - u - w < .2 else w; e = R_.uniform(0, .045); g = R_.uniform(.82, 1.16); c = tuple(v * g for v in lin(R_.choice(["#a89b88", "#96897a", "#b3a793", "#8c8173"]))[:3]) + (1,); ca, sa = cos(a), sin(a); P = lambda q, d, w_: (fx + ca * q + sa * d, fy + sa * q - ca * d, w_); m.f([P(u + .008, e, z + .008), P(u + w - .008, e, z + .008), P(u + w - .008, e, z + h - .008), P(u + .008, e, z + h - .008)], c, "pierre"); u += w
        z += h
def garde(s, a, b, z, h=1.02, ext=True): # garde-corps de verre
    u = Vector((b[0] - a[0], b[1] - a[1], 0)); L = u.length; d = u.normalized(); n = max(1, round(L / 1.6)); c = s if ext else s.i; s.v.f([(*a, z + .06), (*b, z + .06), (*b, z + h - .04), (*a, z + h - .04)], "#7fa4a8", "vitre"); c.tube([(*a, z + h), (*b, z + h)], .022, "#c9ccce", "dore", 5)
    for i in range(n + 1): p = Vector((*a, 0)) + d * L * i / n; c.boite((p.x - .018, p.y - .018, z), (p.x + .018, p.y + .018, z + h), "#8f9498")
    s.bloc((min(a[0], b[0]) - .04, min(a[1], b[1]) - .04, z), (max(a[0], b[0]) + .04, max(a[1], b[1]) + .04, z + h))
def lames(m, x0, x1, z0, z1, y, c=BOIS_, e=.16): # bardage de bois vertical
    m.boite((x0, y - .03, z0), (x1, y, z1), "#4a3220"); n = int((x1 - x0) / e)
    for i in range(n): u = x0 + (x1 - x0) * i / n; m.boite((u + .012, y - .07, z0), (u + (x1 - x0) / n - .012, y - .03, z1), c, "bois")
def borne(m, x, y, h=.55): m.tube([(x, y, 0), (x, y, h)], .05, "#1b1d1f", n=7); m.tube([(x, y, h), (x, y, h + .07)], .052, "#ffe2ac", "phare", 7); m.tube([(x, y, h + .07), (x, y, h + .09)], .06, "#1b1d1f", n=7)
def transat(s, x, y, a, z=0., role="bain"):
    m = s.i.en(x, y, a, z); s._o = (x, y, a, z)
    for u in (-.3, .3): m.boite((u - .03, -1.0, .24), (u + .03, .95, .30), BOIS_, "bois"); [m.boite((u - .03, v - .03, 0), (u + .03, v + .03, .26), BOIS_, "bois") for v in (-.85, .8)]
    doux_(m, (-.32, -.35, .29), (.32, .98, .38), "#f3f0e8", r=.04); T0 = m.T; m.T = T0 @ Matrix.Translation((0, -.34, .31)) @ Matrix.Rotation(.75, 4, "X"); doux_(m, (-.32, -.72, 0), (.32, 0, .09), "#f3f0e8", r=.04); m.T = T0; s.dur(-.34, -.9, .34, .95, .36)
def palme(m, x, y, h, graine=0, c="#3d7a3a"): # jeune palmier d'ornement
    R_ = random.Random(graine); m.T = Matrix(); m.tube([(x, y, 0), (x + .03, y, h * .5), (x + .08, y, h)], [.16, .12, .10], "#8a7358", "ecorce", 8)
    for i in range(14):
        a = i * 2.4; l = R_.uniform(1.3, 1.9); up = .9 - .11 * (i % 7); d = Vector((cos(a), sin(a), 0)); w = Vector((-sin(a), cos(a), 0)); P = [Vector((x + .08, y, h)) + d * (l * t) + Vector((0, 0, up * l * t * .9 - l * 1.05 * t * t)) for t in (0, .25, .5, .75, 1)]
        for j, (p, q) in enumerate(zip(P, P[1:])): e0, e1 = (.05, .24, .28, .18, 0)[j], (.05, .24, .28, .18, 0)[j + 1]; dz = Vector((0, 0, -.10)); m.f([p, q, q + w * e1 + dz, p + w * e0 + dz], c, lisse=True); m.f([q, p, p - w * e0 + dz, q - w * e1 + dz], c, lisse=True)
def agave(m, x, y, r=.55, c="#7f9a86"):
    m.T = Matrix()
    for i in range(16): a = i * 2.4; e = .35 + .65 * (i / 16); d = Vector((cos(a), sin(a), 0)); w = Vector((-sin(a), cos(a), 0)) * r * .13; o = Vector((x, y, .02)); t = o + d * r * e + Vector((0, 0, r * (1.25 - .9 * e))); q = o + d * r * e * .5 + Vector((0, 0, r * (.75 - .55 * e))); m.f([o - w * .7, o + w * .7, q + w, q - w], c, lisse=True); m.f([q - w, q + w, t], c, lisse=True)
def graminee(m, x, y, h=1.1, graine=0): # touffe de hautes herbes dorées
    R_ = random.Random(graine); m.T = Matrix()
    for i in range(26): a = R_.uniform(0, 2 * pi); e = R_.uniform(.1, .6); d = Vector((cos(a), sin(a), 0)); w = Vector((-sin(a), cos(a), 0)) * .018; o = Vector((x, y, 0)) + d * .08; H_ = h * R_.uniform(.7, 1.1); p = o + d * e * .35 + Vector((0, 0, H_ * .65)); q = o + d * e * .9 + Vector((0, 0, H_ * (.95 - .25 * e))); c = R_.choice(["#8f9a4e", "#a89a58", "#6f8a45"]); m.f([o - w, o + w, p + w, p - w], c, lisse=True); m.f([p - w, p + w, q], c, lisse=True)
def haie(m, x0, y0, x1, y1, h=1.4, c="#35602f"): # haie taillée : pavé à feuillage irrégulier
    R_ = random.Random(int(x0 * 3 + y0)); m.T = Matrix(); nx, ny = max(1, round((x1 - x0) / .7)), max(1, round((y1 - y0) / .7)); j = lambda: R_.uniform(-.07, .07); Z = {}
    def p(i, k, w): return Z.setdefault((i, k, w), (x0 + (x1 - x0) * i / nx + j(), y0 + (y1 - y0) * k / ny + j(), 0 if w == 0 else h * w / 2 + j()))
    for w in (0, 1):
        for i in range(nx): m.f([p(i, 0, w), p(i + 1, 0, w), p(i + 1, 0, w + 1), p(i, 0, w + 1)], c, "masse", lisse=True); m.f([p(i + 1, ny, w), p(i, ny, w), p(i, ny, w + 1), p(i + 1, ny, w + 1)], c, "masse", lisse=True)
        for k in range(ny): m.f([p(nx, k, w), p(nx, k + 1, w), p(nx, k + 1, w + 1), p(nx, k, w + 1)], c, "masse", lisse=True); m.f([p(0, k + 1, w), p(0, k, w), p(0, k, w + 1), p(0, k + 1, w + 1)], c, "masse", lisse=True)
    for i in range(nx):
        for k in range(ny): m.f([p(i, k, 2), p(i + 1, k, 2), p(i + 1, k + 1, 2), p(i, k + 1, 2)], c, "masse", lisse=True)
def trait(m, P, e, z, c="#f4f4f0"): # ligne peinte au sol
    for a, b in zip(P, P[1:]): u = Vector((b[0] - a[0], b[1] - a[1], 0)); d = u.normalized(); w = Vector((-d.y, d.x, 0)) * e / 2; A, B = Vector((*a, z)) - d * e / 2, Vector((*b, z)) + d * e / 2; m.f([A - w, B - w, B + w, A + w], c)
def arc_(c, r, a0, a1, n=18): return [(c[0] + r * cos(a0 + (a1 - a0) * i / n), c[1] + r * sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

@lieu
def villa():
    m = Place(); m.genre = "villa"; i = m.i; S = .3; E1 = 4.1; m.zone = [-50, -76, 50, 0]
    # ---------------------------------------------- clôture, portail, allée
    for a, b in (((-50, 0), (-5.5, 0)), ((5.5, 0), (50, 0)), ((50, 0), (50, 76)), ((50, 76), (-50, 76)), ((-50, 76), (-50, 0))):
        m.paroi(a, b, 0, 2.5, "#eceae3", "#eceae3", ep=.25); u = Vector((b[0] - a[0], b[1] - a[1], 0)); L = u.length; d = u.normalized(); m.boite((min(a[0], b[0]) - .17, min(a[1], b[1]) - .17, 2.5), (max(a[0], b[0]) + .17, max(a[1], b[1]) + .17, 2.58), NOIR)
        if a[1] == b[1] == 0:
            for k in range(int(L / 6)): x = a[0] + 2 + k * 6; lames(m, x, x + 2.6, .35, 2.2, -.13); m.boite((x + 2.9, -.17, 1.7), (x + 3.05, -.12, 2.1), "#ffe2ac", "phare")
    m.i.F and [m.f([m.i.V[j] for j in f], m.i.C[q], m.i.K[q]) for q, f in enumerate(m.i.F)]; m.i.__init__() # la clôture se voit toujours des deux côtés
    for x in (-6.1, 5.5): parement(m, x, -.35, x + .6, .35, 0, 3.1); m.bloc((x, -.35, 0), (x + .6, .35, 3.1)); m.boite((x + .1, -.36, 3.1), (x + .5, .36, 3.2), NOIR)
    for s in (-1, 1): # vantaux ouverts vers l'intérieur
        m.boite((s * 5.35 - .04, .3, .1), (s * 5.35 + .04, 5.4, 2.3), NOIR); [m.boite((s * 5.35 - .05, .4 + k * .34, .2), (s * 5.35 + .05, .62 + k * .34, 2.2), BOIS_, "bois") for k in range(14)]; m.bloc((s * 5.35 - .06, .3, 0), (s * 5.35 + .06, 5.4, 2.3))
    P = [(-5.3, -6.5), (5.3, -6.5), (5.3, 5.2), (9, 7.2), (14.5, 7.2), (14.5, 15), (-24, 15), (-45, 15), (-45, 5.2), (-5.3, 5.2)]; A = [(x, y, .025) for x, y in P]; m.f(A[:3] + [A[9]], "#cfc6b4", "galets"); m.f([A[9], A[2], A[3], A[4], A[5], A[6], A[7], A[8]], "#cfc6b4", "galets")
    for k in range(10): x = -42 + k * 5.6; m.boite((x, 5.02, 0), (x + 5.6, 5.2, .12), "#b9b2a4") if x < -8 else 0
    for x in (-40, -32, -24, -16, -8): borne(m, x, 4.7)
    for y in (2, 7): borne(m, 6.3, y + 1)
    # ---------------------------------------------- terrasse et marches
    for a, b, h in (((-16, 23.5), (15, 41.5), S), ((-16, 41.5), (20, 62.5), S)): pass
    def deck(x0, y0, x1, y1, c=SOLB, k="carreau"): m.boite((x0, y0, 0), (x1, y1, S - .004), "#d9d6cd"); m.sol(x0, y0, x1, y1, S, c, k, True)
    deck(-15, 24, 15, 26); deck(-3, 21.6, 3, 24, "#d9d3c6"); m.boite((-3.4, 21, 0), (3.4, 21.6, .15), "#c9c3b6"); m.sols.append([-3.4, 21, 3.4, 21.6, .15, .15, 0]); deck(-15, 40, 15, 46); deck(13, 26, 15, 40); deck(-15, 26, -13, 40)
    PX0, PX1, PY0, PY1, LX1, LY1 = -11, 9, 47.5, 54.5, -4.5, 61.5; B0 = .9 # piscine en L et sa margelle
    for a in ((-15, 46, 20, PY0), (PX1, PY0, 20, 62.5), (-15, PY0, PX0, 62.5), (LX1, PY1, PX1, 62.5), (PX0, LY1, LX1, 62.5)): deck(*a)
    m.p.f([(PX0, PY0, .20), (PX1, PY0, .20), (PX1, PY1, .20), (PX0, PY1, .20)], "#2fb3b8", "vitre", [(0, 0), (1, 0), (1, 1), (0, 1)]); m.p.f([(PX0, PY1, .20), (LX1, PY1, .20), (LX1, LY1, .20), (PX0, LY1, .20)], "#2fb3b8", "vitre", [(0, 0), (.5, 0), (.5, 1), (0, 1)])
    for a, b in (((PX0, PY0), (PX1, PY0)), ((PX1, PY0), (PX1, PY1)), ((PX1, PY1), (LX1, PY1)), ((LX1, PY1), (LX1, LY1)), ((LX1, LY1), (PX0, LY1)), ((PX0, LY1), (PX0, PY0))): x0, x1, y0, y1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]); m.boite((x0 - .22, y0 - .22, S - .05), (x1 + .22, y1 + .22, S + .03), "#f7f6f2") if x1 - x0 > y1 - y0 and False else None
    for x0, y0, x1, y1 in ((PX0 - .3, PY0 - .3, PX1 + .3, PY0), (PX1, PY0, PX1 + .3, PY1 + .3), (LX1, PY1, PX1, PY1 + .3), (LX1, PY1 + .3, LX1 + .3, LY1 + .3), (PX0 - .3, LY1, LX1, LY1 + .3), (PX0 - .3, PY0, PX0, LY1)): m.boite((x0, y0, .05), (x1, y1, S + .035), "#fbfaf6", "carreau")
    for a in ((PX0 + 2.2, PY0, PX1, PY1), (PX0, PY1, LX1, LY1)): m.sols.append([*a, -1.02, -1.02, 0])
    m.sols.append([PX0, PY0, PX0 + 2.2, PY1, .1, -1.02, 1]) # pente douce à gauche
    for x, y in ((-14.5, 47), (-14.5, 54), (-14.5, 61), (10, 47), (-3.6, 61.8), (4, 56), (10, 56), (19.3, 47), (19.3, 62)): borne(m, x, y, .8)
    # ---------------------------------------------- maison : coque
    V = lambda a, b, z0=.02, z1=2.95: (a, b, S + z0, S + z1, "v"); z0, z1 = S, S + 3.3
    m.paroi((-13, 26), (13, 26), z0, z1, W1, MUR_I, [V(1.0, 7.6), (11.6, 14.4, S, S + 2.6, "p"), V(18.2, 24.2, .9, 2.95)]); m.paroi((13, 26), (13, 40), z0, z1, W1, MUR_I, [V(2, 5.2, .9, 2.95), V(7, 13)]); m.paroi((13, 40), (-13, 40), z0, z1, W1, MUR_I, [V(.6, 7), V(7.6, 11.2), (11.2, 13.6, S, S + 2.95, "p"), V(13.6, 25)]); m.paroi((-13, 40), (-13, 26), z0, z1, W1, MUR_I, [V(.8, 6.4), V(9, 13, 1.6, 2.95)])
    dalle(m, -15.5, 24, 15.5, 27.4, E1 - .5, E1 - .1, W1, dessous="#f6f4ef", bande="#ffe3b4"); dalle(m, -13.2, 27.4, 15.5, 39.8, E1 - .5, E1 - .12, W1); dalle(m, -15.5, 39.8, 15.5, 44.2, E1 - .5, E1 - .1, W1, dessous="#a9784a", bande="#ffe3b4"); dalle(m, -15.5, 27.4, -13.2, 39.8, E1 - .5, E1 - .1, W1)
    for x, y in ((-15, 43.6), (15, 43.6), (-5, 43.6), (5, 43.6)): m.boite((x - .14, y - .14, S), (x + .14, y + .14, E1 - .5), NOIR); m.bloc((x - .14, y - .14, S), (x + .14, y + .14, E1 - .5))
    Z0, Z1 = E1, E1 + 3.2; U = lambda a, b, lo=.1, hi=2.8: (a, b, E1 + lo, E1 + hi, "v") # étage, en retrait derrière ses balcons
    m.paroi((-11.5, 27.4), (13, 27.4), Z0 - .1, Z1, W1, MUR_I, [U(1, 6.5), U(9.5, 15, .9), U(17.5, 23.5)]); m.paroi((13, 27.4), (13, 39), Z0 - .1, Z1, "#5b4a3a", MUR_I, [U(1.5, 4.5, .9), U(7, 10.8)]); m.paroi((13, 39), (-11.5, 39), Z0 - .1, Z1, W1, MUR_I, [U(.8, 7.6), U(9.2, 12), (12, 14.2, E1, E1 + 2.8, "p"), U(14.2, 15.8), U(17, 23.9)]); m.paroi((-11.5, 39), (-11.5, 27.4), Z0 - .1, Z1, W1, MUR_I, [U(1, 5)])
    dalle(m, -14, 25, 15.8, 41.2, Z1, Z1 + .42, W1, dessous="#f6f4ef", bande="#ffe3b4"); dalle(m, -6, 29, 9, 37, Z1 + .42, Z1 + 1.3, NOIR, "tole2"); dalle(m, -7, 28, 10, 38, Z1 + 1.3, Z1 + 1.45, NOIR, "tole2")
    parement(m, -14.6, 25.2, -12.6, 28.2, 0, 8.3); parement(m, 12.4, 25, 15, 27.3, 0, 8.3); m.bloc((-14.6, 25.2, 0), (-12.6, 26, 8)); m.bloc((-14.6, 26, 0), (-13, 28.2, 8)); m.bloc((12.4, 25, 0), (15, 26, 8)); m.bloc((13, 26, 0), (15, 27.3, 8))
    lames(m, -5.3, -1.6, S, S + 3.1, 25.88); lames(m, 1.6, 5.0, S, S + 3.1, 25.88); lames(m, 2.6, 5.7, E1, E1 + 3.15, 27.28); [m.boite((x, 25.72, 2.1), (x + .1, 25.8, 2.6), "#ffe2ac", "phare") for x in (-2.0, 1.95)]
    for x in (-1.38, .0): pass
    m.boite((-1.36, 25.6, S + 2.5), (1.36, 25.9, S + 2.62), "#ffe2ac", "phare")
    # porte pivotante ouverte
    m.i.en(1.32, 26.1, 1.45, S); m.i.boite((-.04, 0, .01), (.04, 1.3, 2.55), "#5a3a22", "bois"); m.i.tube([(-.1, 1.1, .8), (-.1, 1.1, 1.8)], .018, "#c9ccce", "dore", 6); m.i.en()
    for a, b in (((-15.4, 24.1), (15.4, 24.1)), ((-15.4, 24.1), (-15.4, 27.3)), ((15.4, 24.1), (15.4, 27.3)), ((-15.4, 44.1), (15.4, 44.1)), ((-15.4, 39.9), (-15.4, 44.1)), ((15.4, 39.9), (15.4, 44.1))): garde(m, a, b, E1 - .1)
    m.sols += [[-15.5, 24, 15.5, 27.4, E1 - .1, E1 - .1, 0], [-15.5, 39, 15.5, 44.2, E1 - .1, E1 - .1, 0], [-15.5, 27.4, -11.5, 39, E1 - .1, E1 - .1, 0], [13, 27.4, 15.5, 39, E1 - .1, E1 - .1, 0]]; m.bloc((-15.5, 27.38, E1 - .1), (-11.5, 27.42, E1 + 1)); m.bloc((-15.5, 38.98, E1 - .1), (-11.5, 39.02, E1 + 1))
    # ---------------------------------------------- rez-de-chaussée meublé
    m.sol(-12.9, 26.1, 12.9, 39.9, S + .004, "#e9e7e2", "carreau"); TX = (2.25, 3.95, 27.2, 33.5) # trémie de l'escalier : x0 x1 y0 y1
    for a in ((-12.9, 26.1, TX[0], 39.9), (TX[1], 26.1, 12.9, 39.9), (TX[0], 26.1, TX[1], TX[2]), (TX[0], TX[3], TX[1], 39.9)): m.plafond(*a, S + 3.3, spots=1 if a[2] - a[0] > 5 else 0)
    for x in (-8.6, -2.4): m.i.boite((x - .04, 33, S + 3.22), (x + .04, 39, S + 3.29), "#ffe2b8", "phare")
    for x, y, f in ((-8, 29, .9), (0, 29.5, .9), (8.5, 29, .9), (-8.5, 36, 1.1), (-1.5, 37, .9), (8.5, 36.5, .6)): m.lampe(x, y, S + 3.0, f)
    m.lampe(-2, 42, S + 3.1, .6)
    # mur de bois et télévision, salon cinéma au fond à gauche
    m.paroi((-13, 32), (-5.6, 32), z0, z1, None, "#4a3424", ep=.2, kint="bois"); lames(m.i, -12.8, -5.6, S, S + 3.25, 31.9, "#5a3e2a", .22); m.i.en(-9.2, 32.16, 0); m.i.boite((-3.4, -.06, S), (3.4, .02, S + 3.25), "#3a2a1e", "bois"); tele(m, -9.2, 32.12, 0, 2.6, S + 1.1); m.la(-9.2, 32.34, 0, S); m.i.boite((-2, -.2, .25), (2, .22, .55), "#1f1c1a"); m.dur(-2, -.2, 2, .22, .55)
    for k in range(9): a = pi * (.14 + .72 * k / 8); x, y = -9.2 - 2.9 * cos(a), 34.9 + 2.5 * sin(a) + .2; r = math.atan2(-(x + 9.2), -(34.6 - y)) ; doux_(m.la(x, y, math.atan2(x + 9.2, -(y - 34.4)) + pi, S), (-.50, -.42, .10), (.50, .40, .42), "#efe7d8", r=.08) # canapé courbe crème
    for k in range(9): a = pi * (.14 + .72 * k / 8); x, y = -9.2 - 3.3 * cos(a), 34.9 + 2.9 * sin(a) + .2; doux_(m.la(x, y, math.atan2(x + 9.2, -(y - 34.4)) + pi, S), (-.56, -.14, .12), (.56, .14, .82), "#efe7d8", r=.09); m.dur(-.4, -.1, .4, .14, .8)
    for k, c in ((1, "#b5763e"), (3, "#5c6b62"), (5, "#d9c7a4"), (7, "#8c4a2c")): a = pi * (.14 + .72 * k / 8); x, y = -9.2 - 3.0 * cos(a), 34.9 + 2.6 * sin(a) + .2; doux_(m.la(x, y, math.atan2(x + 9.2, -(y - 34.4)) + pi, S), (-.2, -.06, .44), (.2, .06, .82), c, r=.06)
    for k in (2, 4, 6): a = pi * (.14 + .72 * k / 8); x, y = -9.2 - 2.75 * cos(a), 34.9 + 2.35 * sin(a) + .2; r = math.atan2(x + 9.2, -(y - 33.4)) + pi; m.geste("asseoir", x, y, r, "S'asseoir devant la télé", S, .43)
    tapis(m, -11.4, 33.2, -7, 36.6, S, "#cfc8ba", "#b8ad9a"); table(m, -9.2, 35.0, 0, 1.3, .7, "#17181a", h=.36, k="granit", z=S)
    fauteuil(m, -4.6, 34.4, pi / 2 + .3, z=S); fauteuil(m, -4.4, 36.4, pi / 2 - .2, z=S); m.geste("asseoir", -4.6, 34.4, pi / 2 + .3, "S'asseoir", S, .44); table(m, -4.3, 35.4, 0, .5, .5, "#cfcac0", h=.45, rond=True, z=S)
    plante(m, -12.3, 39.3, 1.9, z=S); plante(m, -3.4, 39.2, 1.6, z=S); plante(m, 4.7, 39.2, 1.7, z=S); plante(m, -3.2, 26.8, 1.4, z=S)
    # bureau-bibliothèque à l'avant gauche
    m.paroi((-5.6, 26), (-5.6, 32), z0, z1, None, MUR_I, [(3.6, 5.2, S, S + 2.4, "p")], ep=.14); E = m.la(-12.75, 29.4, -pi / 2, S); E.boite((-2, -.0, 0), (2, .34, 2.6), "#5a3e2a", "bois"); R_ = random.Random(4)
    for k in range(5): E.f([(1.95, .345, .12 + k * .5), (-1.95, .345, .12 + k * .5), (-1.95, .345, .52 + k * .5), (1.95, .345, .52 + k * .5)], "#2a1c12"); [E.boite((u, .345, .13 + k * .5), (u + .05, .40, .13 + k * .5 + R_.uniform(.2, .32)), R_.choice(["#8c2f2a", "#2f4f6a", "#c9a24a", "#3f6a45", "#d9d2c0", "#4a3a5a"])) for u in [-1.9 + .065 * j for j in range(58)] if R_.random() < .8]
    m.dur(-2, 0, 2, .4, 2.6); bureau(m, -9.3, 30.4, pi, "#3a2a1e", None, l=1.9, z=S, im="#2f6fb0"); m.geste("bureau", -9.3, 30.4, pi, "Travailler un peu", S, .48); tapis(m, -11.2, 27.8, -7.2, 31.2, S, "#7a2f28", "#a8503a"); cadre(m, -5.52, 27.8, -pi / 2, 1.1, .8, 1.6 + S)
    # entrée et escalier à marches de bois
    n = 21
    for k in range(n): y = 27.2 + 6.3 * k / n; h = (E1 - S) * (k + 1) / n; i.en(); i.boite((TX[0], y, S + h - .07), (TX[1], y + .36, S + h), "#a9784a", "bois")
    i.f([(3.05, 27.3, S + .1), (3.05, 33.5, E1 - .12), (3.05, 33.5, E1 - .36), (3.05, 27.3, S)], "#22262a"); m.rampe(TX[0], 27.2, TX[1], 33.5, S, E1, "y")
    for k in range(7): y = 27.4 + k * 1.0; h = S + (E1 - S) * (y - 27.2) / 6.3; i.boite((2.20, y - .015, h), (2.23, y + .015, h + .98), "#c9ccce"); k and m.bloc((2.16, y - 1, h - .9), (2.24, y, h + 1)); m.bloc((3.97, y - .2, h - .3), (4.05, y + .8, h + 1))
    i.tube([(2.215, 27.4, S + 1.05), (2.215, 33.5, E1 + 1.0)], .025, "#c9ccce", "dore", 6); m.v.f([(2.215, 27.4, S + .12), (2.215, 33.5, E1 + .08), (2.215, 33.5, E1 + .94), (2.215, 27.4, S + .98)], "#7fa4a8", "vitre"); m.bloc((2.2, 31.6, S), (3.95, 33.4, S + 2.5)); i.f([(4.02, 27, S), (4.02, 33.6, S), (4.02, 33.6, S + 3.3), (4.02, 27, S + 3.3)][::-1], "#a39786", "pierre")
    suspension(m, 0, 29.2, S + 3.3, S + 2.2, "#c9a25a", .22, .0, False); suspension(m, -.45, 29.5, S + 3.3, S + 2.5, "#c9a25a", .16, .0, False); suspension(m, .4, 28.9, S + 3.3, S + 2.35, "#c9a25a", .18, .0, False); tapis(m, -1.6, 27.4, 1.6, 31, S, "#d9d3c4", "#8f8776")
    # cuisine ouverte à droite, îlot de granit
    m.paroi((4.1, 26), (4.1, 32.0), z0, z1, None, MUR_I, [(3.6, 5.6, S, S + 2.5, "p")], ep=.14); i.en(); i.boite((6.0, 26.15, S), (12.8, 26.8, S + .9), "#2a2c2e"); i.boite((6.0, 26.12, S + .9), (12.85, 26.84, S + .95), "#efede8", "granit"); i.boite((12.2, 26.84, S), (12.85, 30.6, S + .9), "#2a2c2e"); i.boite((12.16, 26.84, S + .9), (12.87, 30.6, S + .95), "#efede8", "granit"); m.bloc((6, 26.1, S), (12.9, 26.84, S + .95)); m.bloc((12.16, 26.8, S), (12.9, 30.6, S + .95))
    for k in range(8): i.boite((6.05 + k * .84, 26.80, S + .08), (6.85 + k * .84, 26.82, S + .84), "#8a5f3c", "bois")
    i.boite((4.3, 26.15, S), (5.9, 26.95, S + 2.3), "#c9ccce", "dore"); i.boite((5.08, 26.95, S + .1), (5.10, 26.97, S + 2.2), "#3a3d40"); m.bloc((4.2, 26.1, S), (5.95, 27, S + 2.3)); i.boite((8.4, 26.3, S + .951), (9.2, 26.7, S + .965), "#101214"); i.boite((10.2, 26.35, S + .951), (10.9, 26.7, S + .957), "#aeb3b6", "dore"); i.tube([(10.55, 26.3, S + .95), (10.55, 26.3, S + 1.3), (10.55, 26.5, S + 1.3)], .015, "#c9ccce", "dore", 6)
    i.boite((7, 29.0, S), (10.6, 30.0, S + .9), "#3a2a1e", "bois"); i.boite((6.9, 28.85, S + .9), (10.7, 30.15, S + .96), "#f1efea", "granit"); m.bloc((6.9, 28.85, S), (10.7, 30.15, S + .96)); [tabouret(m, x, 30.55, pi, "#c8642a", z=S) for x in (7.5, 8.5, 9.5)]; m.geste("manger", 8.5, 30.55, pi, "Prendre un repas", S, .76); [suspension(m, x, 29.5, S + 3.3, S + 2.0, "#1e2124", .16, .35 if x == 8.8 else 0, x == 8.8) for x in (7.6, 8.8, 10)]
    # salle à manger : grande table de bois, chaises rouges, baies sur la piscine
    table(m, 8.6, 36.4, 0, 3.6, 1.15, "#8a5a34", z=S); [chaise(m, 8.6 + x, 36.4 + s * .92, 0 if s < 0 else pi, "#b3262a", "#1e2124", z=S) for x in (-1.3, -.43, .43, 1.3) for s in (-1, 1)]; [couvert(m, 8.6 + x, 36.4 + s * .36, 0 if s < 0 else pi, S + .75) for x in (-1.3, -.43, .43, 1.3) for s in (-1, 1)]; [suspension(m, 8.6 + x, 36.4, S + 3.3, S + 1.95, "#d9772a", .2, .55 if x == 0 else 0, x == 0) for x in (-1.1, 0, 1.1)]; tapis(m, 6.2, 34.8, 11, 38, S, "#c4b79e", "#a39274"); i.en(); i.boite((5.2, 32.2, S), (8.2, 32.65, S + .8), "#5a3e2a", "bois"); m.bloc((5.2, 32.1, S), (8.2, 32.65, S + .8)); cadre(m, 6.7, 32.08, 0, 1.8, 1.0, 1.35 + S, "#2c6f8a", "#e0b64a"); m.paroi((4.1, 32), (9, 32), z0, z1, None, MUR_I, ep=.14); m.geste("asseoir", 8.17, 35.48, 0, "S'asseoir à table", S, .46)
    # ---------------------------------------------- étage : palier, chambre du maître, chambre d'amis
    for a in ((-11.4, 27.5, TX[0], 38.9), (TX[1], 27.5, 12.9, 38.9), (TX[0], TX[3], TX[1], 38.9)): m.sol(*a, E1, "#b98f63", "bois")
    m.plafond(-11.4, 27.5, 12.9, 38.9, E1 + 3.1, spots=1)
    garde(m, (TX[0] - .05, 27.5), (TX[0] - .05, TX[3]), E1, ext=False); garde(m, (TX[1] + .05, 27.5), (TX[1] + .05, TX[3]), E1, ext=False)
    for x, y, f in ((-7.5, 33, .9), (0, 33.5, .9), (8.6, 33, .9)): m.lampe(x, y, E1 + 2.8, f)
    m.paroi((-3.6, 27.5), (-3.6, 38.9), Z0, Z1, None, MUR_I, [(6.6, 7.9, E1, E1 + 2.3, "p")], ep=.14); m.paroi((5.0, 27.5), (5.0, 38.9), Z0, Z1, None, MUR_I, [(7.0, 8.3, E1, E1 + 2.3, "p")], ep=.14)
    def lit(x, y, a, l, c, c2, z): # tête contre le mur, pieds vers +y
        q = m.la(x, y, a, z); q.boite((-l / 2 - .5, -.10, 0), (l / 2 + .5, 0, 1.35), "#5a3e2a", "bois"); q.boite((-l / 2, 0, .08), (l / 2, 2.1, .30), "#3a2a1e", "bois"); doux_(q, (-l / 2 + .02, .02, .28), (l / 2 - .02, 2.08, .56), "#f4f2ec", r=.08); doux_(q, (-l / 2 - .03, .75, .36), (l / 2 + .03, 2.12, .62), c, r=.08); doux_(q, (-l / 2 - .04, 1.35, .40), (l / 2 + .04, 1.85, .645), c2, r=.05)
        for u in (-1, 1): doux_(q, (u * l / 4 - .34, .08, .54), (u * l / 4 + .34, .48, .72), "#ffffff", r=.07); q.boite((u * (l / 2 + .3) - .22, .02, 0), (u * (l / 2 + .3) + .22, .42, .48), "#5a3e2a", "bois"); q.tube([(u * (l / 2 + .3), .2, .48), (u * (l / 2 + .3), .2, .72)], .015, "#c9a25a", "dore", 6); q.tube([(u * (l / 2 + .3), .2, .70), (u * (l / 2 + .3), .2, .92)], [.13, .09], "#ffe6bd", "lumiere", 12)
        m.dur(-l / 2, 0, l / 2, 2.1, .6)
    lit(-11.35, 31.2, -pi / 2, 2.0, "#e4dccb", "#8c5a34", E1); m.geste("dormir", -9.0, 32.6, pi, "Dormir jusqu'au matin", E1); tapis(m, -10.6, 29.4, -7.4, 33, E1, "#cfc8ba", "#b8ad9a"); canape(m, -6.6, 37.9, pi, 2.2, "#7f8a7a", z=E1); tele(m, -3.72, 31.4, pi / 2, 1.7, E1 + 1.1); i.en(); i.boite((-11.3, 27.6, E1), (-7, 28.2, E1 + 2.5), "#6b4a30", "bois"); m.bloc((-11.4, 27.5, E1), (-7, 28.2, E1 + 2.5)); [i.boite((-11.3 + k * .72, 28.2, E1 + .05), (-10.62 + k * .72, 28.22, E1 + 2.45), "#7d5a3c", "bois") for k in range(6)]; plante(m, -11, 38.4, 1.5, z=E1); rideaux(m, (-11.2, 38.72), (-9.6, 38.72), E1 + .05, E1 + 2.95, "#f1ede2"); rideaux(m, (-5.6, 38.72), (-4.2, 38.72), E1 + .05, E1 + 2.95, "#f1ede2"); m.lampe(-10.8, 31.2, E1 + 1.0, .35, "#ffc98a")
    lit(12.85, 32.6, pi / 2, 1.8, "#5b7f9a", "#e6dfd0", E1); tapis(m, 8.4, 30.8, 11.6, 34.4, E1, "#c4b79e", "#a39274"); bureau(m, 7.2, 29.3, pi, "#8a5f3c", None, l=1.3, z=E1); cadre(m, 5.08, 32, -pi / 2, 1.2, .9, E1 + 1.3); plante(m, 12.3, 38.3, 1.5, z=E1); canape(m, 1.0, 37.6, pi, 2.4, "#e6ddcb", z=E1); fauteuil(m, -2.6, 36.6, -pi / 2, "#b5763e", z=E1); table(m, 1, 36.3, 0, 1.0, .6, "#17181a", h=.36, k="granit", z=E1); cadre(m, -3.52, 30, -pi / 2, 1.6, 1.1, E1 + 1.3, "#3f6a45"); plante(m, -3, 38.4, 1.7, z=E1)
    m.geste("asseoir", 1.0, 37.6, pi, "S'asseoir", E1, .46); m.geste("regarder", -3.4, 43.4, pi, "Regarder la vue", E1 - .1)
    # ---------------------------------------------- garage : 30 places, allée au milieu
    G0, G1, Y0_, Y1_ = -47, -26.4, 15, 61; H_ = 3.5
    m.paroi((G0, Y0_), (G1, Y0_), 0, H_, "#2b2e31", "#d9d9d6", [(.7, 5.4, .3, 3.0, "v"), (6.1, 14.5, 0, 3.1, "p"), (15.2, 19.9, .3, 3.0, "v")], kext="tole2", pas=2.3); m.paroi((G1, Y0_), (G1, Y1_), 0, H_, "#2b2e31", "#d9d9d6", [(1 + 6 * k, 6.2 + 6 * k, .4, 3.0, "v") for k in range(7)], kext="tole2", pas=2.6); m.paroi((G1, Y1_), (G0, Y1_), 0, H_, "#2b2e31", "#c9c9c6", kext="tole2"); m.paroi((G0, Y1_), (G0, Y0_), 0, H_, "#2b2e31", "#c9c9c6", kext="tole2")
    dalle(m, G0 - .6, Y0_ - 3.4, G1 + 2.2, Y1_ + .6, H_, H_ + .42, "#1d2023", "tole2", dessous="#8a5f3c", bande="#ffe3b4"); [m.boite((x - .09, 12.0, 0), (x + .09, 12.18, H_), "#1d2023") or m.bloc((x - .09, 12.0, 0), (x + .09, 12.18, H_)) for x in (-46.6, -41.2, -32.2, -26.6)]
    m.sol(G0 + .1, Y0_ - .1, G1 - .1, Y1_ - .1, .032, "#8f9294", "granit", marche=False); m.plafond(G0 + .1, Y0_ + .1, G1 - .1, Y1_ - .1, H_ - .02, "#e6e6e3"); AX = (G0 + G1) / 2; i.en()
    for x in (AX - 4.3, AX + 4.3): i.boite((x - .05, Y0_ + .2, .032), (x + .05, Y1_ - .3, .037), "#e8f2ff", "lumiere"); i.boite((x - .06, Y0_ + .2, H_ - .09), (x + .06, Y1_ - .3, H_ - .03), "#f2f6ff", "lumiere")
    for k in range(16): y = Y0_ + .5 + 3 * k; [trait(i, [(x0, y), (x1, y)], .08, .036) for x0, x1 in ((G0 + .2, AX - 4.5), (AX + 4.5, G1 - .2))]; k % 3 == 0 and i.boite((AX - .06 - 4.3, y - .05, H_ - .1), (AX + 4.3, y + .05, H_ - .03), "#f2f6ff", "lumiere")
    for k in range(4): m.lampe(AX, Y0_ + 6 + k * 11.4, H_ - .3, 1.5, "#eaf1ff", .05)
    for k in range(15):
        for s in (-1, 1): m.parc.append([AX + s * 7.25, Y0_ + 2 + 3 * k, -s * pi / 2])
    m.la(AX, Y1_ - .5, pi); [i.boite((-3.6 + u, -.35, 0), (-2.5 + u, .28, 1.0), "#b3262a") for u in (0, 1.2, 5)]; i.boite((-1.1, -.35, 0), (1.2, .28, .9), "#3a3d40"); i.boite((-1.15, -.36, .9), (1.25, .3, .96), BOIS_, "bois"); m.dur(-3.7, -.4, 3.7, .3, 1); [i.tube([(-3.1 + u, .0, 1.02), (-3.1 + u, .0, 1.34)], .33, "#1a1b1d", n=16) for u in (0, 1.2)]
    # ---------------------------------------------- basket (26 x 14) et foot (26 x 40)
    BX, BY = (21, 47), (6, 20); m.f([(BX[0] - 1, BY[0] - 1, .03), (BX[1] + 1, BY[0] - 1, .03), (BX[1] + 1, BY[1] + 1, .03), (BX[0] - 1, BY[1] + 1, .03)], "#2f6f6a"); m.f([(BX[0], BY[0], .034), (BX[1], BY[0], .034), (BX[1], BY[1], .034), (BX[0], BY[1], .034)], "#b9562f"); cx, cy = (BX[0] + BX[1]) / 2, (BY[0] + BY[1]) / 2; t = lambda P: trait(m, P, .06, .04)
    t([(BX[0], BY[0]), (BX[1], BY[0]), (BX[1], BY[1]), (BX[0], BY[1]), (BX[0], BY[0])]); t([(cx, BY[0]), (cx, BY[1])]); t(arc_((cx, cy), 1.8, 0, 2 * pi, 28))
    for s, x in ((1, BX[0]), (-1, BX[1])):
        m.f([(x, cy - 2.45, .037), (x + s * 5.8, cy - 2.45, .037), (x + s * 5.8, cy + 2.45, .037), (x, cy + 2.45, .037)][::s], "#2f6f6a"); t([(x, cy - 2.45), (x + s * 5.8, cy - 2.45), (x + s * 5.8, cy + 2.45), (x, cy + 2.45)]); t(arc_((x + s * 5.8, cy), 1.8, -pi / 2 * s, pi / 2 * s)); t([(x, cy - 6.2)] + [(x + s * 1.57 + s * 6.3 * cos(a) if abs(a) < 1.38 else x + s * 1.4, cy + 6.2 * sin(a)) for a in [-1.38 + 2.76 * k / 20 for k in range(21)]] + [(x, cy + 6.2)])
        m.tube([(x - s * .9, cy, 0), (x - s * .9, cy, 2.6), (x - s * .3, cy, 3.3), (x + s * 1.0, cy, 3.4)], .09, "#23262a", n=8); m.bloc((x - s * .9 - .15, cy - .15, 0), (x - s * .9 + .15, cy + .15, 3)); m.boite((min(x + s * 1.0, x + s * 1.06), cy - .9, 2.9), (max(x + s * 1.0, x + s * 1.06), cy + .9, 3.95), "#f4f6f6"); X_ = x + s * 1.065
        [m.boite((X_ - .004, cy + a, z), (X_ + .004, cy + b, w), "#c8202e") for a, b, z, w in ((-.9, .9, 2.9, 2.95), (-.9, .9, 3.9, 3.95), (-.9, -.85, 2.9, 3.95), (.85, .9, 2.9, 3.95), (-.3, .3, 3.1, 3.14), (-.3, .3, 3.5, 3.54), (-.3, -.26, 3.1, 3.54), (.26, .3, 3.1, 3.54))]
        o = (x + s * 1.38, cy, 3.05); m.tube([(o[0] + .23 * cos(a), o[1] + .23 * sin(a), o[2]) for a in [k * pi / 8 for k in range(17)]], .012, "#e8641e", n=5, bouts=False)
        for k in range(12): a, b = k * pi / 6, (k + 1) * pi / 6; m.tube([(o[0] + .225 * cos(a), o[1] + .225 * sin(a), 3.05), (o[0] + .15 * cos(b), o[1] + .15 * sin(b), 2.82), (o[0] + .11 * cos(a), o[1] + .11 * sin(a), 2.62)], .006, "#f4f4f0", n=3, bouts=False)
        m.geste("panier", x + s * 5.9, cy, pi / 2 * s, "Tirer au panier", .0, [round(o[0], 2), round(o[2], 2), round(-o[1], 2)])
    for x, y in ((BX[0] - 1.4, BY[0] - 1.2), (BX[1] + 1.4, BY[0] - 1.2), (BX[0] - 1.4, BY[1] + 1.2), (BX[1] + 1.4, BY[1] + 1.2), (19.5, 46), (48.4, 46)): m.tube([(x, y, 0), (x, y, 7)], [.09, .06], "#2a2d30", n=8); m.boite((x - .3, y - .12, 6.9), (x + .3, y + .12, 7.15), "#eaf3ff", "phare"); m.bloc((x - .1, y - .1, 0), (x + .1, y + .1, 3))
    FX, FY = (21, 47), (27, 67); m.f([(FX[0] - 1, FY[0] - 1.5, .03), (FX[1] + 1, FY[0] - 1.5, .03), (FX[1] + 1, FY[1] + 1.5, .03), (FX[0] - 1, FY[1] + 1.5, .03)], "#3f7a34", "masse")
    for k in range(10): k % 2 or m.f([(FX[0], FY[0] + 4 * k, .033), (FX[1], FY[0] + 4 * k, .033), (FX[1], FY[0] + 4 * k + 4, .033), (FX[0], FY[0] + 4 * k + 4, .033)], "#4f8d3f", "masse")
    t = lambda P: trait(m, P, .10, .04); cx, cy = 34, 47; t([(FX[0], FY[0]), (FX[1], FY[0]), (FX[1], FY[1]), (FX[0], FY[1]), (FX[0], FY[0])]); t([(FX[0], cy), (FX[1], cy)]); t(arc_((cx, cy), 3.5, 0, 2 * pi, 32)); t(arc_((cx, cy), .12, 0, 2 * pi, 8))
    for s, y in ((1, FY[0]), (-1, FY[1])):
        t([(cx - 6, y), (cx - 6, y + s * 6), (cx + 6, y + s * 6), (cx + 6, y)]); t(arc_((cx, y + s * 7.5), .1, 0, 2 * pi, 8)); t(arc_((cx, y + s * 4.5), 3.2, s * .49, s * (pi - .49), 12))
        for a, b in (((-2, 0, 0), (-2, 0, 2.1)), ((2, 0, 0), (2, 0, 2.1)), ((-2, 0, 2.1), (2, 0, 2.1))): m.tube([(cx + a[0], y, a[2]), (cx + b[0], y, b[2])], .055, "#f6f6f4", n=8)
        for u in (-2, 2): m.tube([(cx + u, y, 2.1), (cx + u, y - s * .8, 2.0), (cx + u, y - s * 1.3, 0)], .025, "#d9d9d6", n=4); m.bloc((cx + u - .08, y - .08, 0), (cx + u + .08, y + .08, 2.1))
        for k in range(14): u = -2 + 4 * k / 13; m.tube([(cx + u, y, 2.1), (cx + u, y - s * .8, 2.0), (cx + u, y - s * 1.3, 0)], .006, "#f4f4f0", n=3, bouts=False)
        for z, d in ((.4, 1.19), (.8, 1.09), (1.2, .99), (1.6, .9), (2.0, .8)): m.tube([(cx - 2, y, z), (cx - 2, y - s * d, z), (cx + 2, y - s * d, z), (cx + 2, y, z)], .006, "#f4f4f0", n=3, bouts=False)
        m.bloc((cx - 2, min(y - s * 1.3, y - s * 1.2), 0), (cx + 2, max(y - s * 1.3, y - s * 1.2), 2)); m.geste("but", cx, y + s * 7.5, pi if s > 0 else 0, "Tirer au but", 0., [cx, round(-y, 2), s])
    # ---------------------------------------------- jardin
    m.pelouse = [[-24, -24, 20, -15.6], [-25.8, -75, -16, -16], [16.2, -25, 48, -22], [-15, -75, 19, -63.5], [-48, -75, -26, -62.5], [16, -46, 19, -26], [7, -14, 19, -2], [-48, -4, -7, -1]]; z_ = .02
    for a in m.pelouse: m.f([(a[0], -a[3], z_), (a[2], -a[3], z_), (a[2], -a[1], z_), (a[0], -a[1], z_)], "#4f7f3a", "masse")
    for k in range(4): m.boite((-1.3, 15.5 + k * 1.45, 0), (1.3, 16.7 + k * 1.45, .05), "#d9d3c6", "carreau")
    for k in range(6): m.boite((-25 + k * 1.75, 34.2, 0), (-23.6 + k * 1.75, 35.8, .05), "#d9d3c6", "carreau")
    haie(m, -49.4, 1, -48.6, 75, 1.9); haie(m, 48.9, 23, 49.6, 75, 1.9); haie(m, -47, 75, 47, 75.7, 2.1); haie(m, -47, .6, -7, 1.2, 1.1); haie(m, 7, .6, 48, 1.2, 1.1); m.bloc((-49.6, 1, 0), (-48.5, 75, 1.9)); m.bloc((48.7, 23, 0), (49.8, 75, 1.9)); m.bloc((-47, 74.9, 0), (47, 75.8, 2)); m.T = Matrix()
    for k, (x, y, h) in enumerate(((-18, 20, 3.4), (-21, 30, 4.2), (-19, 44, 3.6), (18, 23, 3.2), (-12, 66, 4.4), (-4, 68, 3.5), (6, 67, 4.6), (14, 66, 3.8), (-22, 56, 4), (-30, 68, 4.3), (-40, 69, 3.6), (10, 4, 3.6), (16, 11, 4.2), (17.6, 33, 3.4))): palme(m, x, y, h, k); m.bloc((x - .18, y - .18, 0), (x + .18, y + .18, 3))
    for x, y in ((-5, 18), (5, 18), (-8, 22.6), (8, 22.6), (-20, 25), (12, 19), (-16.2, 63.5), (1, 64), (11, 64.2)): agave(m, x, y, .6)
    for k, (x, y) in enumerate(((-10, 23), (-11.5, 23), (10.5, 23), (12, 22.8), (-17, 49), (-17, 52), (-17, 58), (20.4, 50), (20.5, 55), (20.4, 60), (-9, 63.3), (-7.5, 63.5), (3, 63.4), (4.5, 63.6), (17, 64))): graminee(m, x, y, 1.1, k)
    for x0, x1, y0, h in ((-23, -9, 21.3, .55), (9, 17, 21.3, .55)): parement(m, x0, y0, x1, y0 + .4, 0, h); m.bloc((x0, y0, 0), (x1, y0 + .4, h))
    for x in (11.5, 13.2, 14.9): transat(m, x, 51, pi, S); m.geste("bronzer", x, 51, pi, "S'allonger", S, .38)
    table(m, 12.35, 51.4, 0, .4, .4, BOIS_, h=.4, z=S); i.en(); i.boite((10.6, 57.2, S + .0), (17.4, 62, S + .05), BOIS_, "bois") # salon d'extérieur sous pergola
    for x in (10.8, 17.2): [m.boite((x - .07, y - .07, S), (x + .07, y + .07, S + 2.7), NOIR) or m.bloc((x - .07, y - .07, S), (x + .07, y + .07, S + 2.7)) for y in (57.4, 61.8)]
    [m.boite((10.6, 57.2 + k * .33, S + 2.72), (17.4, 57.27 + k * .33, S + 2.9), BOIS_, "bois") for k in range(15)]; [m.boite((x - .06, 57.2, S + 2.6), (x + .06, 62, S + 2.74), NOIR) for x in (10.8, 17.2)]; canape(m, 14, 61.0, pi, 2.8, "#d9d2c2", ("#c8642a", "#3f6a6a"), z=S + .05); canape(m, 11.6, 59.3, -pi / 2, 1.8, "#d9d2c2", ("#c8a24a",), z=S + .05); table(m, 14, 59.3, 0, 1.3, .75, "#5a3e2a", h=.38, z=S + .05); m.geste("asseoir", 14, 61.0, pi, "S'asseoir", S + .05, .46); m.lampe(14, 59.4, S + 2.5, .7, "#ffc98a")
    m.geste("plonger", 5, 47.1, 0, "Plonger", S)
    # ---------------------------------------------- ceux qui vivent ici
    m.poste(4.4, 1.6, pi, "gardien"); m.poste(-13, 20, .5, "jardinier"); m.poste(16.5, 24, 2.2, "jardinier"); m.poste(9.2, 27.3, pi, "cuisine", 0, S)
    for k, (x, y, a) in enumerate(((36, 12.5, -pi / 2), (38, 15, -2.2), (40.5, 11, -1.2), (43, 13.5, -pi / 2))): m.poste(x, y, a, "ami", k)
    for k, (x, y, a) in enumerate(((1.5, 45.4, 0), (-2, 45.2, .4), (-3.2, 45.6, -.5), (16.5, 48.6, 1.2), (17, 50, 2.0), (-13.2, 50, -pi / 2))): m.poste(x, y, a, "fete", k, S)
    m.poste(13.5, 61.0, pi, "fete_assis", 0, S + .05, .46); m.poste(14.6, 61.0, pi, "fete_assis", 1, S + .05, .46); m.poste(11.6, 59.6, -pi / 2, "fete_assis", 2, S + .05, .46)
    m.entrees = [(0, -3)]; return m
