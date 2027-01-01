# Suite de lome.py : lieux où l'on entre. Chaque lieu a une coque (vue de la rue), des vitrages, un intérieur meublé chargé seulement de près,
# et une fiche (donnees/interieurs.json) : obstacles, sols, lampes, places des gens, gestes possibles. Modelé d'après les photos des vidéos du 1er janvier 2027.
class Place(M):
    def __init__(s): super().__init__(); s.i, s.v, s.p = M(), M(), M(); s.murs, s.sols, s.lampes, s.postes, s.actions, s.entrees, s.plantes, s.parc, s.pelouse, s.genre = [], [], [], [], [], [], [], [], [], ""
    # --- structure
    def bloc(s, a, b, couche=0): s.murs.append([round(v, 2) for v in (*a, *b)] + [couche])
    def paroi(s, a, b, z0, z1, ext, int_, baies=(), ep=.22, kext="mur0", kint="uni", cadre="#22262a", pas=1.5, verre="#1c3340"):
        """mur droit de a vers b, le dehors à droite en avançant ; baies : (début, fin, bas, haut, genre) ; genre v : vitre, p : passage"""
        u = Vector((b[0] - a[0], b[1] - a[1], 0)); L = u.length; an = math.atan2(u.y, u.x); T_ = Matrix.Translation((a[0], a[1], 0)) @ Matrix.Rotation(an, 4, "Z"); e = ep / 2; M0 = s.T; s.T = M0 @ T_; s.i.T = s.v.T = s.T
        def plein(x0, x1, w0, w1, solide=True):
            if x1 - x0 < .01 or w1 - w0 < .01: return
            if ext: s.boite((x0, -e, w0), (x1, e, w1), ext, kext); s.i.f([(x1, e + .008, w0), (x0, e + .008, w0), (x0, e + .008, w1), (x1, e + .008, w1)], int_, kint)
            else: s.i.boite((x0, -e, w0), (x1, e, w1), int_, kint)
            if solide: boite_(x0, x1, w0, w1)
        def boite_(x0, x1, w0, w1): P = [s.T @ Vector((x, y, 0)) for x in (x0, x1) for y in (-e, e)]; s.bloc((min(p.x for p in P), min(p.y for p in P), w0), (max(p.x for p in P), max(p.y for p in P), w1))
        x = 0.; cible = s if ext else s.i
        for s0, s1, w0, w1, g in sorted(baies):
            plein(x, s0, z0, z1); plein(s0, s1, z0, w0); plein(s0, s1, w1, z1); x = s1; c = .05
            for A, B in (((s0, -e - .03, w0), (s0 + c, e + .03, w1)), ((s1 - c, -e - .03, w0), (s1, e + .03, w1)), ((s0, -e - .03, w1 - c), (s1, e + .03, w1))): cible.boite(A, B, cadre)
            if g == "v":
                cible.boite((s0, -e - .03, w0), (s1, e + .03, w0 + c), cadre); n = max(1, round((s1 - s0) / pas))
                for i in range(1, n): q = s0 + (s1 - s0) * i / n; cible.boite((q - .025, -.05, w0), (q + .025, .05, w1), cadre)
                s.v.f([(s0, 0, w0), (s1, 0, w0), (s1, 0, w1), (s0, 0, w1)], verre, "vitre"); boite_(s0, s1, w0, w1)
        plein(x, L, z0, z1); s.T = M0; s.i.T = s.v.T = M0
    def sol(s, x0, y0, x1, y1, z, c, k="carreau", dehors=False, marche=True): (s if dehors else s.i).f([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, k); marche and s.sols.append([x0, y0, x1, y1, z, z, 0])
    def rampe(s, x0, y0, x1, y1, za, zb, axe): s.sols.append([x0, y0, x1, y1, za, zb, 1 if axe == "x" else 2])
    def plafond(s, x0, y0, x1, y1, z, c="#f1efe9", spots=0, temp="#ffe2b8", force=1.): # plafond, dalles lumineuses et lampes
        s.i.f([(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], c); s.bloc((x0, y0, z), (x1, y1, z + .2), 1)
        if spots:
            nx, ny = max(1, round((x1 - x0) / 2.6)), max(1, round((y1 - y0) / 2.6))
            for i in range(nx):
                for j in range(ny): x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny; r = .30 if spots == 2 else .09; s.i.f([(x - r, y + r, z - .012), (x + r, y + r, z - .012), (x + r, y - r, z - .012), (x - r, y - r, z - .012)], "#fff3dc" if spots == 1 else "#f4f7ff", "lumiere")
    def lampe(s, x, y, z, f=1., c="#ffdfb0", r=.10, anime=0): s.lampes.append([x, y, z, f, *[round(v, 3) for v in lin(c)[:3]], r, anime])
    def poste(s, x, y, a, role, groupe=0, z=0., assise=0.): s.postes.append([round(x, 2), round(y, 2), round(z, 2), round(a, 3), role, groupe, round(assise, 2)])
    def geste(s, genre, x, y, a, texte, z=0., extra=0): s.actions.append([genre, round(x, 2), round(y, 2), round(z, 2), round(a, 3), texte, extra])
    def la(s, x, y, a=0, z=0.): s.i.en(x, y, a, z); s._o = (x, y, a, z); return s.i
    def dur(s, x0, y0, x1, y1, h, z=None): # obstacle du meuble en cours (boîte tournée, arrondie aux axes)
        x, y, a, z0 = s._o; P = [(x + cos(a) * u - sin(a) * v, y + sin(a) * u + cos(a) * v) for u in (x0, x1) for v in (y0, y1)]; s.bloc((min(p[0] for p in P), min(p[1] for p in P), z0), (max(p[0] for p in P), max(p[1] for p in P), z0 + h))

def doux_(m, a, b, c, k="uni", r=.05): # coussin : pavé aux bords arrondis
    x, y, z = a; X, Y, Z = b; r = min(r, (X - x) / 2.01, (Y - y) / 2.01, (Z - z) / 2.01)
    def tour(d, w): q = r * .9; x0, x1, y0, y1 = x + d, X - d, y + d, Y - d; q = min(q, (x1 - x0) / 2.1, (y1 - y0) / 2.1); return [(x0 + q, y0, w), (x1 - q, y0, w), (x1, y0 + q, w), (x1, y1 - q, w), (x1 - q, y1, w), (x0 + q, y1, w), (x0, y1 - q, w), (x0, y0 + q, w)]
    A = [tour(r * .6, z), tour(0, z + r * .7), tour(0, Z - r), tour(r * .35, Z - r * .3), tour(r, Z)]
    for P, Q in zip(A, A[1:]):
        for i in range(8): j = (i + 1) % 8; m.f([P[i], P[j], Q[j], Q[i]], c, k, lisse=True)
    m.f(A[-1], c, k, lisse=True); m.f(A[0][::-1], c, k, lisse=True)
def dalle(m, x0, y0, x1, y1, z0, z1, c, k="mur0", dessous=None, bande=None): # toit ou terrasse
    m.boite((x0, y0, z0), (x1, y1, z1), c, k); dessous and m.f([(x0, y1, z0 - .006), (x1, y1, z0 - .006), (x1, y0, z0 - .006), (x0, y0, z0 - .006)], dessous)
    if bande:
        e = .012; z = z0 + .07
        for A, B in (((x0, y0 - e, z), (x1, y0, z + .05)), ((x0, y1, z), (x1, y1 + e, z + .05)), ((x0 - e, y0, z), (x0, y1, z + .05)), ((x1, y0, z), (x1 + e, y1, z + .05))): m.boite(A, B, bande, "phare")
# ------------------------------------------------------------------ meubles (le devant vers +y)
def chaise(s, x, y, a, c="#c8642a", pied="#2a2c2e", role=None, g=0, z=0., h=.46, bois=False):
    m = s.la(x, y, a, z); doux_(m, (-.22, -.20, h - .05), (.22, .22, h), c, r=.03); doux_(m, (-.21, -.25, h + .14), (.21, -.20, h + .44), c, r=.03)
    for u in (-.19, .19): m.tube([(u, -.23, 0), (u, -.21, h), (u * .95, -.245, h + .42)], .014 if not bois else .022, pied, n=5); m.tube([(u, .18, 0), (u, .18, h - .03)], .014 if not bois else .022, pied, n=5)
    if role: s.poste(x, y, a, role, g, z, h)
def tabouret(s, x, y, a, c="#7a4a2c", role=None, g=0, z=0., h=.76):
    m = s.la(x, y, a, z); m.tube([(0, 0, h - .07), (0, 0, h - .02), (0, 0, h)], [.17, .19, .17], c, n=14); m.tube([(0, 0, .02), (0, 0, h - .06)], .028, "#9aa0a4", n=7); m.tube([(0, 0, 0), (0, 0, .03)], [.20, .17], "#8b9094", n=14); m.tube([(.15 * cos(t), .15 * sin(t), .26) for t in [i * pi / 4 for i in range(9)]], .012, "#9aa0a4", n=4, bouts=False)
    if role: s.poste(x, y, a, role, g, z, h)
def table(s, x, y, a, l, p, c="#8a5a34", h=.75, pied="#2a2c2e", nappe=None, rond=False, k="bois", z=0.):
    m = s.la(x, y, a, z)
    if rond:
        m.tube([(0, 0, h - .035), (0, 0, h)], l / 2, nappe or c, "uni" if nappe else k, 22); m.tube([(0, 0, .03), (0, 0, h - .03)], .04, pied, n=8); m.tube([(0, 0, 0), (0, 0, .035)], [l * .28, l * .25], pied, n=16); nappe and m.tube([(0, 0, h - .30), (0, 0, h - .01)], [l / 2 + .05, l / 2 + .005], nappe, n=22, bouts=False); s.dur(-l * .36, -l * .36, l * .36, l * .36, h)
    else:
        m.boite((-l / 2, -p / 2, h - .04), (l / 2, p / 2, h), nappe or c, "uni" if nappe else k); nappe and m.boite((-l / 2 - .02, -p / 2 - .02, h - .28), (l / 2 + .02, p / 2 + .02, h - .003), nappe)
        for u in (-l / 2 + .07, l / 2 - .07):
            for v in (-p / 2 + .07, p / 2 - .07): m.boite((u - .025, v - .025, 0), (u + .025, v + .025, h - .04), pied)
        s.dur(-l / 2, -p / 2, l / 2, p / 2, h)
def couvert(s, x, y, a, z=.75): # assiette, verre, serviette
    m = s.la(x, y, a, z); m.tube([(0, 0, .002), (0, 0, .012), (0, 0, .022)], [.07, .12, .135], "#f4f2ec", n=18); m.tube([(.17, .08, .003), (.17, .08, .11)], [.028, .036], "#cfdde0", n=9); m.boite((-.20, -.09, .002), (-.15, .09, .008), "#c8a24a")
def canape(s, x, y, a, l=2.2, c="#e6ddcb", cous=("#b98a5a", "#7f8a7a"), role=None, g=0, z=0.):
    m = s.la(x, y, a, z); doux_(m, (-l / 2, -.45, .10), (l / 2, .42, .36), c, r=.06); n = max(1, round((l - .4) / .75)); w = (l - .4) / n; doux_(m, (-l / 2, -.50, .12), (l / 2, -.26, .84), c, r=.09)
    for u in (-1, 1): doux_(m, (min(u * l / 2, u * (l / 2 - .2)), -.45, .12), (max(u * l / 2, u * (l / 2 - .2)), .42, .62), c, r=.07)
    for i in range(n): u = -l / 2 + .2 + w * i; doux_(m, (u + .01, -.28, .34), (u + w - .01, .43, .49), c, r=.06); doux_(m, (u + .03, -.30, .46), (u + w - .03, -.16, .80), c, r=.07); role and s.poste(x + cos(a) * (u + w / 2) - sin(a) * .02, y + sin(a) * (u + w / 2) + cos(a) * .02, a, role, g, z, .46)
    for i, q in enumerate(cous): m = s.la(x + cos(a) * (-1) ** i * (l / 2 - .42) + sin(a) * .1, y + sin(a) * (-1) ** i * (l / 2 - .42) - cos(a) * .1, a + .25 * (-1) ** i, z); doux_(m, (-.2, -.08, .50), (.2, .05, .86), q, r=.06)
    s.la(x, y, a, z); s.dur(-l / 2, -.5, l / 2, .15, .8)
def fauteuil(s, x, y, a, c="#f0ede6", role=None, g=0, z=0.):
    m = s.la(x, y, a, z); doux_(m, (-.38, -.38, .14), (.38, .36, .44), c, r=.07); doux_(m, (-.38, -.44, .2), (.38, -.24, .86), c, r=.08); [doux_(m, (min(u * .40, u * .27), -.38, .2), (max(u * .40, u * .27), .34, .62), c, r=.06) for u in (-1, 1)]; [m.tube([(u * .3, v * .3, 0), (u * .3, v * .3, .15)], .02, "#5a3a22", n=5) for u in (-1, 1) for v in (-1, 1)]
    if role: s.poste(x, y, a, role, g, z, .44)
def ecran(m, x, y, z, a=0, l=.56, im="#2f6fb0"): # écran d'ordinateur, face vers -y local de la table
    T0 = m.T; m.T = T0 @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z"); h = l * .58; m.boite((-l / 2, -.012, .14), (l / 2, .018, .14 + h), "#17191b"); m.f([(-l / 2 + .015, -.014, .155), (l / 2 - .015, -.014, .155), (l / 2 - .015, -.014, .125 + h), (-l / 2 + .015, -.014, .125 + h)], im, "lumiere")
    for i in range(4): m.boite((-l / 2 + .04, -.016, .19 + i * h * .19), (-l / 2 + .04 + l * (.3 + .14 * ((i * 7) % 4)), -.0145, .19 + i * h * .19 + .025), "#dcebf5", "lumiere")
    m.boite((-.02, .005, .01), (.02, .03, .16), "#2a2c2e"); m.boite((-.11, -.06, 0), (.11, .08, .012), "#2a2c2e"); m.T = T0
def bureau(s, x, y, a, c="#9a6a3e", role="employe", g=0, l=1.4, siege="#1d2022", z=0., im="#2f6fb0"): # l'occupant regarde vers +y, le bureau est devant lui
    m = s.la(x, y, a, z); m.boite((-l / 2, .25, .71), (l / 2, .95, .745), c, "bois"); [m.boite((u - .02, .28, 0), (u + .02, .92, .71), "#d9d7d0") for u in (-l / 2 + .03, l / 2 - .03)]; m.boite((-l / 2 + .05, .90, .25), (l / 2 - .05, .92, .71), "#d9d7d0"); m.boite((l / 2 - .46, .32, .12), (l / 2 - .06, .86, .70), "#c9c6bd")
    ecran(m, 0, .72, .745, im=im); m.boite((-.21, .34, .747), (.21, .47, .765), "#26282a"); m.boite((.28, .36, .747), (.34, .46, .775), "#26282a"); m.boite((-l / 2 + .08, .40, .747), (-l / 2 + .29, .70, .772), "#f1efe8"); m.tube([(l / 2 - .14, .78, .747), (l / 2 - .14, .78, .84)], .035, "#d8452e", n=9)
    doux_(m, (-.24, -.22, .42), (.24, .24, .50), siege, r=.04); doux_(m, (-.22, -.30, .58), (.22, -.23, 1.08), siege, r=.04); m.tube([(0, 0, .08), (0, 0, .42)], .03, "#3a3d40", n=7); [m.tube([(0, 0, .09), (.27 * cos(t), .27 * sin(t), .04)], .018, "#3a3d40", n=4) for t in [i * 2 * pi / 5 for i in range(5)]]; s.dur(-l / 2, .28, l / 2, .95, .75); role and s.poste(x, y, a, role, g, z, .48)
def plante(s, x, y, h=1.3, pot="#ecebe6", z=0., graine=1):
    R_ = random.Random(graine + int(x * 7 + y * 13)); m = s.la(x, y, 0, z); m.tube([(0, 0, 0), (0, 0, .34)], [.15, .20], pot, n=14); m.tube([(0, 0, .33), (0, 0, .335)], .185, "#3a2c20", n=12)
    for i in range(13):
        a = i * 2.4 + R_.uniform(-.3, .3); e = R_.uniform(.25, .95); d = Vector((cos(a), sin(a), 0)); w = Vector((-sin(a), cos(a), 0)); H_ = h * (1.05 - e * .45); P = [Vector((0, 0, .33)), d * .10 * e + Vector((0, 0, .33 + H_ * .5)), d * .30 * e + Vector((0, 0, .33 + H_ * .85)), d * .55 * e + Vector((0, 0, .33 + H_ * (.95 - .28 * e)))]; L_ = [.012, .045, .06, .0]; c = ("#2f6a35", "#3f8040", "#26582e")[i % 3]
        for (p, q), (u, v) in zip(zip(P, P[1:]), zip(L_, L_[1:])): m.f([p - w * u, p + w * u, q + w * v, q - w * v] if v else [p - w * u, p + w * u, q], c, lisse=True)
    s.dur(-.2, -.2, .2, .2, .8)
def suspension(s, x, y, z, h, c="#d9772a", r=.17, f=.55, lum=True, temp="#ffc98a"): # lampe suspendue
    m = s.la(x, y, 0, 0); m.tube([(0, 0, z), (0, 0, h + .2)], .007, "#222222", n=3, bouts=False); m.tube([(0, 0, h), (0, 0, h + .09), (0, 0, h + .21)], [r, r * .78, r * .18], c, n=14, bouts=False); m.boule((0, 0, h + .03), .055, "#ffe6b8", "lumiere", 8, 5); lum and s.lampe(x, y, h - .05, f, temp)
def bouteilles(m, x0, x1, y, z, n, graine=0): # rangée de bouteilles
    R_ = random.Random(graine)
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; c = R_.choice(["#3c6b34", "#7a3c16", "#c9c4b0", "#2a4f72", "#8c1f22", "#d8a53a", "#1e3a22"]); h = R_.uniform(.22, .30); m.tube([(x, y, z), (x, y, z + h * .62), (x, y, z + h * .78), (x, y, z + h)], [.035, .035, .013, .013], c, n=7)
def etagere_bar(s, x, y, a, l, c="#4a2e1c", fond="#ffb25a", h=2.2, z=0.): # meuble à bouteilles éclairé
    m = s.la(x, y, a, z); m.boite((-l / 2, -.32, 0), (l / 2, 0, .92), c, "bois"); m.f([(l / 2, -.28, .95), (-l / 2, -.28, .95), (-l / 2, -.28, h), (l / 2, -.28, h)], fond, "lumiere")
    for i, w in enumerate((.92, 1.34, 1.76, h)): m.boite((-l / 2, -.30, w), (l / 2, -.02, w + .035), c, "bois"); i < 3 and bouteilles(m, -l / 2 + .08, l / 2 - .08, -.15, w + .035, int(l / .125), i + int(x * 3))
    for i in range(int(l / 1.2) + 1): u = -l / 2 + i * l / int(l / 1.2); m.boite((u - .02, -.30, .92), (u + .02, -.02, h), c, "bois")
    s.dur(-l / 2, -.32, l / 2, 0, h)
def comptoir(s, x, y, a, l, c="#5a3620", dessus="#2a2420", p=.62, h=1.08, z=0., led=None, k="bois", pompes=True): # clients du côté -y, barman du côté +y
    m = s.la(x, y, a, z); m.boite((-l / 2, -p / 2 + .12, 0), (l / 2, p / 2, h - .05), c, k); m.boite((-l / 2 - .05, -p / 2 - .05, h - .05), (l / 2 + .05, p / 2 + .03, h), dessus, "granit"); m.tube([(-l / 2, -p / 2 + .02, .2), (l / 2, -p / 2 + .02, .2)], .022, "#c9a25a", "dore", 6)
    for i in range(int(l / .8)): u = -l / 2 + .06 + i * .8; m.boite((u, -p / 2 + .105, .12), (min(l / 2, u + .68), -p / 2 + .125, h - .16), tuple(v * 1.25 for v in lin(c)[:3]) + (1,), k)
    led and m.boite((-l / 2, -p / 2 + .06, h - .075), (l / 2, -p / 2 + .10, h - .055), led, "lumiere")
    if pompes: [(m.tube([(u, .05, h), (u, .05, h + .34)], .028, "#c9a25a", "dore", 8), m.tube([(u, .05, h + .28), (u, -.09, h + .28), (u, -.09, h + .22)], .014, "#c9a25a", "dore", 6), m.boule((u, .05, h + .38), .035, "#a8231f", n=8, m=6)) for u in (-.12, .06, .24)]
    s.dur(-l / 2, -p / 2, l / 2, p / 2, h)
def tele(s, x, y, a, l=1.6, z=1.25, im="#2c5f9a", fond=None): # écran mural, face vers +y
    m = s.la(x, y, a); h = l * .57; m.boite((-l / 2, 0, z), (l / 2, .05, z + h), "#101214"); m.f([(l / 2 - .02, .053, z + .02), (-l / 2 + .02, .053, z + .02), (-l / 2 + .02, .053, z + h - .02), (l / 2 - .02, .053, z + h - .02)], im, "lumiere"); m.f([(l / 2 - .02, .055, z + .02), (-l / 2 + .02, .055, z + .02), (-l / 2 + .02, .055, z + h * .42), (l / 2 - .02, .055, z + h * .42)], "#3f8a4a", "lumiere")
def cadre(s, x, y, a, l, h, z, c="#b5563a", c2="#e6c25a"): # tableau au mur, face vers +y
    m = s.la(x, y, a); m.boite((-l / 2, 0, z), (l / 2, .03, z + h), "#1c1a18"); g = .05; m.f([(l / 2 - g, .033, z + g), (-l / 2 + g, .033, z + g), (-l / 2 + g, .033, z + h - g), (l / 2 - g, .033, z + h - g)], "#efe9dc")
    R_ = random.Random(int(x * 11 + y * 5 + l * 100)); [m.f([(v + w, .035 + i * .0015, q), (v, .035 + i * .0015, q), (v, .035 + i * .0015, q + t), (v + w, .035 + i * .0015, q + t)], k) for i, k in enumerate((c, c2, "#2c4f6a", c)) for w, t in [(l * R_.uniform(.15, .45), h * R_.uniform(.12, .5))] for v, q in [(R_.uniform(-l / 2 + .1, l / 2 - .1 - w), R_.uniform(z + .1, z + h - .1 - t))]]
def tapis(s, x0, y0, x1, y1, z, c, c2): s.i.T = Matrix(); [s.i.f([(x0 + e, y0 + e, z + .006 + i * .002), (x1 - e, y0 + e, z + .006 + i * .002), (x1 - e, y1 - e, z + .006 + i * .002), (x0 + e, y1 - e, z + .006 + i * .002)], k, "rideau", [(0, 0), (1, 0), (1, 1), (0, 1)]) for i, (e, k) in enumerate(((0, c), (.16, c2), (.24, c)))]
def rideaux(s, a, b, z0, z1, c, n=14): # voilage plissé le long d'un mur
    s.i.T = Matrix(); d = Vector((b[0] - a[0], b[1] - a[1], 0)); w = Vector((-d.y, d.x, 0)).normalized(); P = [Vector((*a, 0)) + d * (i / n) + w * (.05 * (i % 2)) for i in range(n + 1)]; [s.i.f([(*p[:2], z0), (*q[:2], z0), (*q[:2], z1), (*p[:2], z1)], c, lisse=True) for p, q in zip(P, P[1:])]
def table_resto(s, x, y, g, n=4, c="#8a5a34", ch="#3a2a20", nappe=None, rond=False, z=0., a=0., role="table", bois=False):
    table(s, x, y, a, 1.0 if rond else .95 if n == 4 else .8, .95 if n == 4 else .8, c, nappe=nappe, rond=rond, z=z)
    for i in range(n): t = a + i * 2 * pi / n; d = .74 if n == 4 else .66; chaise(s, x + sin(t) * d, y - cos(t) * d, t, ch, role=role, g=g, z=z, bois=bois); couvert(s, x + sin(t) * .32, y - cos(t) * .32, t, z + .75)

# ------------------------------------------------------------------ export
def deplier(P): return [P[0], P[1], P[2]]
def exporter_place(nom, m):
    def groupe(n, M_, mat): # un maillage, une matière
        o = M_.objet(n); mt = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); mt.use_nodes = True; o.data.materials[0] = mt; return o
    O = [m.objet(nom)] + [groupe(nom + "_" + k, x, k) for k, x in (("vitrage", m.v), ("piscine", m.p)) if x.F]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; len(O) > 1 and bpy.ops.object.join(); o = O[0]; glb(os.path.join(KIT, nom + ".glb"), [o]); P = np.array([v.co for v in o.data.vertices])
    if m.i.F: i = m.i.objet("i_" + nom); glb(os.path.join(KIT, "i_" + nom + ".glb"), [i])
    print("%-16s dehors %d faces, dedans %d, %d obstacles, %d places" % (nom, sum(len(p.vertices) - 2 for p in o.data.polygons), sum(len(f) - 2 for f in m.i.F), len(m.murs), len(m.postes)), flush=True)
    r = lambda v: round(v, 2); fi = dict(genre=m.genre, murs=[[r(a[0]), r(a[2]), r(-a[4]), r(a[3]), r(a[5]), r(-a[1]), a[6]] for a in m.murs], sols=[[r(a[0]), r(-a[3]), r(a[2]), r(-a[1]), r(a[4]), r(a[5]), a[6]] for a in m.sols], lampes=[[r(a[0]), r(a[2]), r(-a[1]), *a[3:]] for a in m.lampes], postes=[[a[0], a[2], -a[1], *a[3:]] for a in m.postes], actions=[[a[0], a[1], a[3], -a[2], *a[4:]] for a in m.actions], entrees=[[r(a[0]), r(-a[1])] for a in m.entrees], plantes=m.plantes, parc=[[r(a[0]), r(-a[1]), *a[2:]] for a in m.parc], pelouse=m.pelouse, zone=m.zone if hasattr(m, "zone") else None)
    import fcntl; v = open("/tmp/interieurs.verrou", "w"); fcntl.flock(v, fcntl.LOCK_EX); ch = os.path.join(G, "donnees", "interieurs.json"); T = json.load(open(ch)) if os.path.exists(ch) else {}; T[nom] = fi; json.dump(T, open(ch, "w"), separators=(",", ":")); v.close()
    a, b = P.min(0), P.max(0); return [round(float(x), 2) for x in (*a[:2], *b)]
