# Suite de lome_salles.py : les pièces meublées, modelées une seule fois et posées autant de fois qu'il faut dans les bâtiments à étages (école, Yas, hôpitaux, banques, salles de sport).
# Repère d'une pièce : la porte donne sur le couloir, du côté y = 0 ; les fenêtres sont au fond, à y = D. Largeur 7 ou 14 m. Écrit modeles/kit/q_*.glb et donnees/pieces.json.
PIECES = {}; ZS, HP, DP = .05, 3.2, 9.
def piece(fn): PIECES[fn.__name__] = fn; return fn
class Piece(Place):
    def __init__(s): super().__init__(); s.ecrans = []; s.W = 7.; s.D = DP
    def ecr(s, x, y, a, l, h, z, mode=0): s.ecrans.append([round(x, 2), round(y, 2), round(z, 2), round(a, 3), l, h, mode]) # image animée, face vers +y
def salle(W=7., mur="#ece7dc", sol="#d8d1c3", ks="carreau", porte=None, fen=None, bas=None, D=DP, cor=(), plaf="dalles", H=HP, kp="#4a5258"):
    m = Piece(); m.W, m.D = W, D; X = W / 2; z = ZS; m.sol(-X, 0, X, D, z, sol, ks, marche=False); p = W - 1.25 if porte is None else porte; fen = int(W // 3.4) if fen is None else fen
    if plaf == "dalles": dalles_(m, -X, 0, X, D, H)
    else: m.plafond(-X, 0, X, D, H, plaf, 0)
    w_ = dict(ep=.12, cadre=kp, verre="#8fb0b8"); m.paroi((-X, .06), (X, .06), z, H, None, mur, ([(p - .55, p + .55, z, 2.3, "p")] if p > 0 else []) + [(a, b, 1.1, 2.4, "v") for a, b in cor], **w_)
    l = (W - .8) / max(fen, 1); m.paroi((X, D - .06), (-X, D - .06), z, H, None, mur, [(.4 + i * l + .2, .4 + (i + 1) * l - .2, .95, 2.75, "v") for i in range(fen)], **w_)
    for x in (X - .05, -X + .05): m.paroi((x, 0), (x, D), z, H, None, mur, ep=.1)
    m.i.en()
    if bas: # soubassement de couleur, comme dans les écoles et les hôpitaux
        for x, s_ in ((-X + .105, 1), (X - .105, -1)): P = [(x, .12, z), (x, D - .12, z), (x, D - .12, 1.1), (x, .12, 1.1)]; m.i.f(P[::-1] if s_ > 0 else P, bas)
    for x in (-X + .1, X - .12): m.i.boite((x, .12, z), (x + .02, D - .12, z + .1), "#5a544c")
    if p > 0: porte_(m, -X + p + .55, .14, pi / 2 - .12, 2.24, 1.06, "#8a5a34")
    for i in range(max(1, int(W // 6))):
        for y in (2.6, 6.6): m.lampe(-X + W * (i + .5) / max(1, int(W // 6)), y, H - .35, .8, "#f4f6ff")
    return m
# ------------------------------------------------------------------ meubles
def pieds(m, x0, y0, x1, y1, h, c="#3a3d40", e=.03): [m.boite((u, v, 0), (u + e, v + e, h), c) for u in (x0, x1 - e) for v in (y0, y1 - e)]
def siege_(m, c="#2f5f8a", h=.45, x=0, y=0): # chaise légère, l'assis regarde vers +y
    m.boite((x - .2, y - .2, h - .03), (x + .2, y + .2, h), c); m.boite((x - .19, y - .22, h + .18), (x + .19, y - .195, h + .44), c); [m.tube([(x + u, y + v, 0), (x + u * .92, y + v * .95, h + (.44 if v < 0 else 0))], .012, "#9aa0a4", n=3, bouts=False) for u in (-.18, .18) for v in (-.2, .18)]
def pupitre(s, x, y, a, g, c="#2f5f8a", role="eleve", z=ZS, k=0):
    m = s.la(x, y, a, z); m.boite((-.36, .30, .71), (.36, .80, .735), "#c9a878", "bois"); pieds(m, -.34, .32, .34, .78, .71); m.boite((-.33, .36, .58), (.33, .76, .60), "#8f9498"); siege_(m, c); k % 3 and m.boite((-.15, .42, .737), (.13, .62, .747), ("#f4f2ea", "#2c6fb0", "#c8402e")[k % 3]); k % 2 and m.boite((.16, .45, .737), (.30, .68, .75), "#1a1c1f"); role and s.poste(x, y, a, role, g, z, .45); s.dur(-.36, .3, .36, .8, .74)
def tableau_ecran(s, x, y, a, l=3.6, h=1.8, z=.95, mode=0): # écran tactile géant : on y écrit au feutre, on y regarde des films
    m = s.la(x, y, a, ZS); m.boite((-l / 2 - .07, 0, z - .07), (l / 2 + .07, .07, z + h + .07), "#15171a"); m.boite((-l / 2 - .07, .07, z - .16), (l / 2 + .07, .13, z - .1), "#c9ccce"); [m.boite((u, .085, z - .1), (u + .13, .11, z - .08), c) for u, c in ((-.5, "#1f5fc0"), (-.3, "#c8202e"), (-.1, "#1f8f4a"), (.1, "#15171a"))]; [m.boite((u - .1, 0, z), (u + .1, .09, z + h), "#26292d") for u in (-l / 2 - .2, l / 2 + .2)]; s.ecr(x - sin(a) * .078, y + cos(a) * .078, a, l, h, ZS + z + h / 2, mode)
def poste_(s, x, y, a, role="employe", g=1, l=1.4, c="#d9c8a6", sg="#23262b", z=ZS, bord=None, im="#2f6fb0"): # bureau léger avec ordinateur
    m = s.la(x, y, a, z); m.boite((-l / 2, .28, .715), (l / 2, .98, .745), c, "bois"); [m.boite((u, .3, 0), (u + .03, .96, .715), "#e6e4de") for u in (-l / 2 + .02, l / 2 - .05)]; m.boite((l / 2 - .42, .5, .12), (l / 2 - .06, .94, .66), "#c9ccce"); [m.boite((l / 2 - .40, .49, .14 + k * .17), (l / 2 - .08, .5, .28 + k * .17), "#dfe1e2") for k in range(3)]
    ecran(m, 0, .74, .745, l=.58, im=im); m.boite((-.2, .36, .747), (.2, .49, .762), "#26282a"); m.boite((.27, .38, .747), (.33, .47, .775), "#26282a"); m.boite((-l / 2 + .08, .42, .747), (-l / 2 + .3, .72, .77), "#f4f2ea"); m.tube([(-l / 2 + .16, .86, .747), (-l / 2 + .16, .86, .84)], .035, "#c8402e", n=6)
    if bord: m.boite((-l / 2, .98, .5), (l / 2, 1.01, 1.18), bord)
    m.boite((-.23, -.22, .43), (.23, .22, .5), sg); m.boite((-.21, -.27, .56), (.21, -.21, 1.05), sg); m.tube([(0, 0, .07), (0, 0, .43)], .03, "#3a3d40", n=5, bouts=False); [m.tube([(0, 0, .08), (.26 * cos(t), .26 * sin(t), .04)], .018, "#3a3d40", n=3) for t in [i * 2 * pi / 5 for i in range(5)]]; s.dur(-l / 2, .28, l / 2, .98, .75); role and s.poste(x, y, a, role, g, z, .48)
def classeurs(s, x, y, a, l=2., h=2.1, c="#d9d2c4", graine=0, livres=False): # meuble plein de classeurs ou de livres, face vers +y
    m = s.la(x, y, a, ZS); m.boite((-l / 2, 0, 0), (l / 2, .04, h), c); [m.boite((u, 0, 0), (u + .03, .36, h), c) for u in [-l / 2 + k * (l - .03) / max(1, round(l)) for k in range(max(1, round(l)) + 1)]]; n = int(h / .42); R_ = random.Random(graine + int(x * 7 + y * 3))
    for i in range(n + 1): m.boite((-l / 2, 0, min(h - .03, i * h / n)), (l / 2, .36, min(h, i * h / n + .03)), c)
    for i in range(n):
        u = -l / 2 + .05
        while u < l / 2 - .2: w = R_.uniform(.14, .34) if livres else .07 * R_.randint(2, 5); w = min(w, l / 2 - .06 - u); R_.random() < .88 and m.boite((u, .06, i * h / n + .03), (u + w - .012, .30, i * h / n + .03 + (R_.uniform(.24, .33))), R_.choice(["#8c2f2a", "#2f4f6a", "#c9a24a", "#3f6a45", "#d9d2c0", "#5a3a6a"] if livres else ["#1f4f8c", "#22262b", "#c8402e", "#2f7f5c", "#e0a81a"])); u += w
    s.dur(-l / 2, 0, l / 2, .38, h)
def frigo(s, x, y, a, petit=True, c="#e9ebec"): m = s.la(x, y, a, ZS); h = .85 if petit else 1.8; m.boite((-.27, 0, .03), (.27, .55, h), c, "granit"); m.boite((-.27, .55, .05), (.27, .565, h - .02), "#dfe2e4"); m.tube([(.2, .6, h * .5), (.2, .6, h * .85)], .012, "#8f9498", "dore", 5); petit and m.boite((-.2, .08, h), (.16, .42, h + .26), "#26292d"); petit and m.boite((-.17, .42, h + .04), (.05, .425, h + .22), "#12161a"); s.dur(-.27, 0, .27, .57, h)
def casiers(s, x, y, a, n=5, c="#4c6f8c"): # armoires de vestiaire
    m = s.la(x, y, a, ZS); m.boite((-n * .2, 0, 0), (n * .2, .5, 1.85), c); [(m.boite((-n * .2 + k * .4 + .015, .5, .06), (-n * .2 + k * .4 + .385, .515, 1.8), c), m.boite((-n * .2 + k * .4 + .30, .515, .95), (-n * .2 + k * .4 + .33, .53, 1.08), "#c9ccce"), [m.boite((-n * .2 + k * .4 + .1, .515, 1.5 + j * .06), (-n * .2 + k * .4 + .28, .519, 1.52 + j * .06), "#22262b") for j in range(3)]) for k in range(n)]; s.dur(-n * .2, 0, n * .2, .52, 1.85)
def copieur(s, x, y, a): m = s.la(x, y, a, ZS); m.boite((-.35, 0, 0), (.35, .6, .9), "#dfe1e2"); m.boite((-.36, .02, .9), (.36, .6, 1.08), "#3a3d40"); m.boite((-.1, .6, .78), (.3, .8, .8), "#f4f2ea"); m.f([(.02, .605, .95), (-.28, .605, .95), (-.28, .605, 1.05), (.02, .605, 1.05)], "#4fa0d8", "lumiere"); [m.boite((-.33, .6, .08 + k * .2), (.33, .61, .25 + k * .2), "#c9ccce") for k in range(3)]; s.dur(-.36, 0, .36, .62, 1.08)
def fontaine(s, x, y, a): m = s.la(x, y, a, ZS); m.boite((-.16, 0, 0), (.16, .32, .95), "#e9ebec"); m.tube([(0, .16, .95), (0, .16, 1.0), (0, .16, 1.3)], [.06, .13, .13], "#8fc4e0", "vitre", 10); m.boite((-.1, .32, .6), (.1, .34, .8), "#26292d"); s.dur(-.16, 0, .16, .34, 1.3)
def lit_(s, x, y, a, drap="#f4f6f8", c="#7fb4c8", role=None, g=0): # lit médical, la tête vers -y
    m = s.la(x, y, a, ZS); m.boite((-.45, -1.0, .35), (.45, 1.0, .45), "#c9ced2"); doux_(m, (-.43, -.98, .45), (.43, .98, .60), drap, r=.05); doux_(m, (-.3, -.95, .60), (.3, -.55, .70), "#ffffff", r=.05); doux_(m, (-.44, -.1, .57), (.44, .99, .64), c, r=.03); m.boite((-.46, -1.05, .2), (.46, -1.0, 1.0), "#e6e9ea"); m.boite((-.46, 1.0, .2), (.46, 1.04, .8), "#e6e9ea"); [m.tube([(u, v, 0), (u, v, .35)], .03, "#8f9498", n=5, bouts=False) for u in (-.4, .4) for v in (-.85, .85)]; [m.tube([(u, -.6, .72), (u, .3, .72)], .014, "#b9bfc4", n=4) for u in (-.47, .47)]; s.dur(-.47, -1.05, .47, 1.05, .65); role and s.poste(x + sin(a) * .0, y, a, role, g, ZS, .62)
def moniteur(s, x, y, a): m = s.la(x, y, a, ZS); m.tube([(0, 0, 0), (0, 0, 1.25)], .02, "#b9bfc4", n=6); [m.tube([(0, 0, .05), (.24 * cos(t), .24 * sin(t), .03)], .015, "#b9bfc4", n=3) for t in (0, 2.1, 4.2)]; m.boite((-.19, -.05, 1.2), (.19, .03, 1.5), "#dfe3e6"); s.ecr(x - sin(a) * .035, y + cos(a) * .035, a, .34, .24, ZS + 1.35, 4)
def perfusion(s, x, y): m = s.la(x, y, 0, ZS); m.tube([(0, 0, 0), (0, 0, 1.95)], .013, "#c9ced2", n=5); m.tube([(-.12, 0, 1.93), (.12, 0, 1.93)], .01, "#c9ced2", n=4); m.boite((-.17, -.02, 1.6), (-.07, .02, 1.88), "#cfe6ee"); [m.tube([(0, 0, .05), (.22 * cos(t), .22 * sin(t), .03)], .014, "#c9ced2", n=3) for t in (0, 1.57, 3.14, 4.71)]
def rideau_med(s, x, y0, y1): rideaux(s, (x, y0), (x, y1), .35, 2.3, "#9ccbd0", 16); s.i.en(); s.i.tube([(x, y0, 2.32), (x, y1, 2.32)], .015, "#c9ced2", n=4)
def evier(s, x, y, a, l=2.4, c="#e9ebec", haut=True): # paillasse avec évier et placards
    m = s.la(x, y, a, ZS); m.boite((-l / 2, 0, .08), (l / 2, .55, .86), c); m.boite((-l / 2 - .02, 0, .86), (l / 2 + .02, .6, .9), "#3a3f44", "granit"); m.boite((-.25, .12, .88), (.25, .48, .905), "#c9ced2", "dore"); m.tube([(0, .08, .9), (0, .08, 1.15), (0, .24, 1.15), (0, .24, 1.08)], .014, "#c9ced2", "dore", 6); n = max(1, round(l / .6)); [m.boite((-l / 2 + k * l / n + .46 * l / n, .55, .65), (-l / 2 + k * l / n + .54 * l / n, .565, .67), "#8f9498") for k in range(n)]; haut and m.boite((-l / 2, 0, 1.45), (l / 2, .34, 2.1), c); haut and [m.boite((-l / 2 + k * l / n - .004, .34, 1.45), (-l / 2 + k * l / n + .004, .343, 2.1), "#8f9498") for k in range(1, n)]; s.dur(-l / 2, 0, l / 2, .58, .9)
def rangee_attente(s, x, y, a, n=4, c="#2f6f9a", g=0): # sièges d'attente sur poutre
    m = s.la(x, y, a, ZS); m.boite((-n * .29, -.05, .30), (n * .29, .05, .36), "#8f9498"); [m.boite((u - .03, -.25, 0), (u + .03, .25, .05), "#8f9498") or m.boite((u - .03, -.04, 0), (u + .03, .04, .3), "#8f9498") for u in (-n * .22, n * .22)]
    for k in range(n): u = (k - (n - 1) / 2) * .58; m.boite((u - .25, -.2, .40), (u + .25, .24, .45), c); m.boite((u - .25, -.26, .45), (u + .25, -.2, .88), c); s.poste(x + cos(a) * u, y + sin(a) * u, a, "attente", g + k, ZS, .45)
    s.dur(-n * .29, -.26, n * .29, .0, .8)
def affiche_(s, x, y, a, l, h, z, c, t=None, ct="#ffffff"): # panneau mural avec un mot
    m = s.la(x, y, a, ZS); m.boite((-l / 2, 0, z), (l / 2, .02, z + h), c)
    if t: T0 = m.T; m.T = T0 @ Matrix.Translation((0, .02, 0)) @ Matrix.Rotation(pi, 4, "Z"); lettres(m, t, 0, z + h * .32, h * .36, .0, ct); m.T = T0
def gradins_salle(s): pass
# ------------------------------------------------------------------ école
def classe_(c, sg, ms):
    def fn():
        m = salle(14, ms, "#d9cdb4", bas=c, porte=12.6); X = 7; tableau_ecran(m, -X + .12, 4.5, -pi / 2, 4.2, 2.0, .9, 0)
        for i in range(5):
            for j in range(6): pupitre(m, -2.6 + i * 1.62, .95 + j * 1.42, pi / 2, 1, sg, "eleve" if (i * 5 + j * 3) % 7 < 5 else None, k=i * 3 + j)
        m.boite((0, 0, 0), (0, 0, 0), c) if False else None; poste_(m, -5.5, 7.6, -pi / 2, None, 1, 1.6, "#9a6a3e"); m.poste(-5.9, 4.1, -pi / 2, "prof", 1, ZS)
        classeurs(m, 2.2, 8.84, pi, 2.4, 1.0, "#d9c8a6", 3, True); classeurs(m, 6.86, 6.6, pi / 2, 2.6, 2.0, "#d9c8a6", 5, True); casiers(m, 6.86, 3.3, pi / 2, 7, c); cadre(m, 6.88, 1.0 + .6, pi / 2, .9, .7, 1.5); affiche_(m, 6.86, 7.6 + .55, pi / 2, .9, .6, 2.3, "#2f6a9a", "TOGO"); plante(m, -6.5, .6, 1.2, "#b5632f", ZS)
        m.geste("classe", -2.6 + 2 * 1.62, .95, pi / 2, "Suivre le cours", ZS, .45); m.geste("tableau", -6.1, 5.4, pi / 2, "Écrire sur l'écran", ZS); m.geste("film", -6.0, 3.2, pi / 2, "Lancer un film", ZS); return m
    return fn
PIECES["classe_a"] = classe_("#2f6a9a", "#2f5f8a", "#f1ead9"); PIECES["classe_b"] = classe_("#c8742a", "#c8642a", "#f3ecd8"); PIECES["classe_c"] = classe_("#3f7f5a", "#3f7a5a", "#eef0e2")
@piece
def cantine(): # self, tables de huit, cuisine ouverte
    m = salle(14, "#f3eedd", "#cfc6b2", bas="#e0a24a", porte=12.6); m.la(-6.0, 4.6, -pi / 2, ZS); i = m.i; i.boite((-3.2, .5, 0), (3.2, 1.2, .88), "#aeb3b6", "dore"); i.boite((-3.2, 1.2, .78), (3.2, 1.5, .82), "#c9ccce", "dore"); [i.boite((-3 + k * .95, .58, .88), (-3 + k * .95 + .8, 1.1, .93), c) for k, c in enumerate(("#e8d9a8", "#b5502a", "#3f7a34", "#d98a2c", "#f0e6c8", "#8c2f22"))]; i.f([(-3.2, 1.1, 1.3), (3.2, 1.1, 1.3), (3.2, .8, 1.6), (-3.2, .8, 1.6)], "#cfe0e4"); [i.tube([(u, .9, .88), (u, .9, 1.5)], .015, "#8f9498", n=4) for u in (-3.1, 0, 3.1)]; m.dur(-3.2, .5, 3.2, 1.5, .9); [m.poste(-6.35, 2.9 + k * 2.6, -pi / 2, "guichet", 10 + k, ZS) for k in range(2)]; m.geste("repas", -4.1, 4.6, pi / 2, "Prendre un plateau", ZS)
    frigo(m, -6.6, 8.1, -pi / 2, False); frigo(m, -6.6, .8, -pi / 2, False)
    for a in range(3):
        for b in range(2):
            x, y = -1.6 + a * 3.0, 2.5 + b * 4.0; m.la(x, y, 0, ZS); m.i.boite((-.45, -1.25, .71), (.45, 1.25, .75), "#e9e1cf", "bois"); m.i.boite((-.05, -.9, 0), (.05, .9, .71), "#5a6066"); m.dur(-.45, -1.25, .45, 1.25, .75)
            for s_ in (-1, 1):
                for k in range(4): yy = y - .93 + k * .62; n_ = m.la(x + s_ * .72, yy, s_ * pi / 2, ZS); siege_(n_, ("#c8642a", "#3f7a5a", "#2f6a9a")[a]); (k + a + b) % 3 and m.poste(x + s_ * .72, yy, s_ * pi / 2, "repas", 20 + a * 2 + b, ZS, .45)
    affiche_(m, 3, 8.82, pi, 2.4, .8, 1.9, "#3f7a5a", "CANTINE"); plante(m, 6.5, 8.4, 1.5, z=ZS); return m
@piece
def cdi(): # centre de documentation : rayonnages, tables de lecture, ordinateurs, coin canapé
    m = salle(14, "#f1ead9", "#a9855a", "bois", bas="#3f5f6a", porte=12.6, cor=((3, 6), (7, 10)))
    for k in range(3): x = -6.1 + k * 1.75; classeurs(m, x, 4.9, -pi / 2, 5.6, 1.9, "#9a6a3e", k, True); classeurs(m, x - .02, 4.9, pi / 2, 5.6, 1.9, "#9a6a3e", k + 9, True)
    for k, (x, y) in enumerate(((1.0, 3.0), (1.0, 6.3), (4.0, 6.3))):
        table(m, x, y, 0, 2.0, 1.1, "#c9a878", z=ZS); m.la(x, y, 0, ZS); m.i.boite((-.5, -.2, .75), (-.1, .1, .765), "#f4f2ea"); m.i.tube([(.6, 0, .75), (.6, 0, 1.05)], .012, "#2a2c2e", n=4); m.i.tube([(.6, 0, 1.03), (.6, 0, 1.15)], [.12, .05], "#3f7a5a", n=10)
        for s_ in (-1, 1):
            for u in (-.5, .5): n_ = m.la(x + u, y + s_ * .85, 0 if s_ < 0 else pi, ZS); siege_(n_, "#b5632f"); (k + (u > 0) + (s_ > 0)) % 2 and m.poste(x + u, y + s_ * .85, 0 if s_ < 0 else pi, "eleve", 2, ZS, .45)
    for k in range(3): poste_(m, 6.0, 4.2 + k * 1.5, -pi / 2, "eleve" if k < 2 else None, 3, 1.3)
    canape(m, 4.4, 1.3, 0, 1.9, "#c8742a", ("#2f6a9a", "#f1ead9"), None, z=ZS); comptoir(m, .6, .95, pi, 1.8, "#9a6a3e", "#e9e4d8", h=1.0, pompes=False, z=ZS) if False else None; affiche_(m, -3.5, 8.82, pi, 2.0, .6, 2.2, "#3f5f6a", "CDI"); [plante(m, x, y, 1.4, "#ecebe6", ZS) for x, y in ((6.5, .6), (-1.0, 8.4), (2.6, 8.4))]; m.geste("lire", 1.5, 2.15, 0, "Lire un livre", ZS, .45); return m
@piece
def profs(): # grande salle des professeurs : un box, un bureau et un ordinateur chacun, coin café
    m = salle(14, "#efe9dc", "#cabfa8", "bois", bas="#5a6a7a", porte=12.6, cor=((3, 6), (7, 10))); q = 0
    for a in range(4):
        for b in range(3): x, y = -6.0 + a * 2.05, 1.6 + b * 2.75; poste_(m, x, y, 0, "employe" if q % 3 else None, 1, 1.7, "#d9c8a6", bord="#7f95a8"); m.la(x, y, 0, ZS); [m.i.boite((u - .015, .1, 0), (u + .015, 1.01, 1.3), "#8fa3b4") for u in (-.95, .95)]; q += 1
    table(m, 4.2, 3.6, 0, 2.6, 1.1, "#9a6a3e", z=ZS); [siege_(m.la(4.2 + u, 3.6 + s_ * .85, 0 if s_ < 0 else pi, ZS), "#5a6a7a") or m.poste(4.2 + u, 3.6 + s_ * .85, 0 if s_ < 0 else pi, "reunion", 2, ZS, .45) for u in (-.8, 0, .8) for s_ in (-1, 1)]
    evier(m, 4.4, 8.86, pi, 2.4); frigo(m, 6.2, 8.84, pi); m.la(3.7, 8.5, pi, ZS + .9); m.i.boite((-.16, -.1, 0), (.16, .2, .34), "#26292d"); canape(m, 6.4, 5.6, pi / 2, 2.0, "#3f5f6a", ("#c8742a",), None, z=ZS); casiers(m, 6.86, 2.4, pi / 2, 5, "#7f95a8"); copieur(m, 2.3, 8.84, pi); fontaine(m, 2.3, .16, 0); return m
def bureaux3(c, t, mur="#ece7dc"): # bureau de service à trois postes : comptabilité, ressources humaines…
    def fn():
        m = salle(7, mur, "#cfc8ba", bas=None, cor=((.6, 4.4),)); [poste_(m, x, y, a, "employe", 1, 1.6) for x, y, a in ((-2.2, 5.9, pi), (.6, 5.9, pi), (-2.2, 2.9, pi))]; classeurs(m, -1.6, 8.5, pi, 3.4, 1.0, c="#d9d2c4", graine=2) if False else None; classeurs(m, -3.36, 7.0, -pi / 2, 2.6, 2.1, "#e6e1d4", 1); classeurs(m, 3.36, 6.6, pi / 2, 3.4, 2.1, "#e6e1d4", 4); copieur(m, 3.3, 3.6, pi / 2); [siege_(m.la(x, 3.95, 0, ZS), c) or m.poste(x, 3.95, 0, "visiteur", 5 + k, ZS, .45) for k, x in enumerate((.2, 1.0))]; affiche_(m, -3.38, 3.0, -pi / 2, 1.5, .5, 1.7, c, t); plante(m, 2.9, 8.3, 1.3, z=ZS); return m
    return fn
PIECES["compta"] = bureaux3("#2f7f5c", "COMPTA"); PIECES["rh"] = bureaux3("#2f6a9a", "RH"); PIECES["service"] = bureaux3("#c8742a", "SERVICES")
@piece
def secretariat():
    m = salle(7, "#efeadf", "#cabfa8", "bois", cor=((.6, 4.4),)); comptoir(m, -.6, 3.3, 0, 3.4, "#9a6a3e", "#e9e4d8", h=1.0, pompes=False, z=ZS); [poste_(m, x, 5.4, pi, "employe", 1, 1.5) for x in (-1.6, .6)]; classeurs(m, -3.36, 6.3, -pi / 2, 3.6, 2.1, "#d9c8a6", 2); classeurs(m, 3.36, 6.3, pi / 2, 3.6, 2.1, "#d9c8a6", 7); copieur(m, 2.3, 8.8, pi); rangee_attente(m, -3.0, 1.9, -pi / 2, 3, "#9a6a3e", 10); fontaine(m, 1.2, 8.82, pi); frigo(m, -1.0, 8.84, pi); return m
@piece
def direction(): # grand bureau : proviseur, PDG, directeur
    m = salle(7, "#e9e0cf", "#7a5233", "bois"); tapis(m, -2.6, 2.4, 2.4, 6.9, ZS, "#5a2a2a", "#a88a5a"); m.la(0, 7.1, pi, ZS); i = m.i; i.boite((-1.2, .35, .72), (1.2, 1.25, .78), "#4a2a1a", "bois"); i.boite((-1.1, .45, 0), (-.5, 1.15, .72), "#5a3420", "bois"); i.boite((.5, .45, 0), (1.1, 1.15, .72), "#5a3420", "bois"); i.boite((-.5, 1.1, .15), (.5, 1.15, .72), "#5a3420", "bois"); ecran(i, -.35, .9, .78, l=.62); i.boite((.35, .6, .785), (.75, .95, .80), "#f4f2ea"); i.tube([(.95, 1.0, .78), (.95, 1.0, 1.1)], .012, "#c9a25a", "dore", 5); i.tube([(.95, 1.0, 1.08), (.95, 1.0, 1.24)], [.15, .08], "#2f6a4a", n=12); doux_(i, (-.3, -.3, .42), (.3, .28, .54), "#1a1412"); doux_(i, (-.3, -.4, .55), (.3, -.26, 1.28), "#1a1412"); [doux_(i, (u - .05, -.26, .56), (u + .05, .2, .70), "#1a1412", r=.03) for u in (-.34, .34)]; i.tube([(0, 0, .05), (0, 0, .42)], .04, "#c9ccce", "dore", 7); m.dur(-1.2, .35, 1.2, 1.25, .78); m.poste(0, 7.1, pi, "employe", 1, ZS, .52); m.geste("bureau", 0, 7.1, pi, "Travailler une heure", ZS, .52)
    [fauteuil(m, x, 4.9, 0, "#5a2f22", "visiteur", 3 + k, ZS) for k, x in enumerate((-.7, .7))]; canape(m, -2.85, 3.0, -pi / 2, 2.2, "#5a2f22", ("#c9a25a",), None, z=ZS); table(m, -1.7, 3.0, pi / 2, 1.1, .6, "#3a2418", h=.42, z=ZS); classeurs(m, 3.36, 5.6, pi / 2, 4.2, 2.3, "#5a3420", 3, True); cadre(m, -3.38, 3.0, -pi / 2, 1.5, .9, 1.5); frigo(m, 3.3, 2.7, pi / 2); m.la(-2.7, 8.4, 0, ZS); i = m.i; i.tube([(0, 0, 0), (0, 0, 2.2)], .018, "#c9a25a", "dore", 6); [i.f([(0, 0, 2.15 - k * .14), (.75, .1, 2.05 - k * .14), (.75, .1, 1.91 - k * .14), (0, 0, 2.01 - k * .14)], c) for k, c in enumerate(("#1f7a4a", "#ffd21f", "#1f7a4a", "#ffd21f", "#1f7a4a"))]; i.f([(0, -.004, 2.15), (.32, .04, 2.10), (.32, .04, 1.69), (0, -.004, 1.73)], "#c8202e"); plante(m, 2.9, 8.3, 1.7, "#1d1a18", ZS); return m
@piece
def reunion():
    m = salle(7, "#e9ecee", "#8f9aa4", "rideau", cor=((.5, 5.0),)); table(m, 0, 4.9, pi / 2, 4.4, 1.5, "#5a3a22", z=ZS); q = 0
    for s_ in (-1, 1):
        for k in range(5): n_ = m.la(s_ * 1.2, 3.1 + k * .9, s_ * pi / 2, ZS); siege_(n_, "#23262b"); m.poste(s_ * 1.2, 3.1 + k * .9, s_ * pi / 2, "reunion", 1, ZS, .45); m.la(s_ * .45, 3.1 + k * .9, 0, ZS + .75); k % 2 and m.i.boite((-.12, -.09, 0), (.12, .09, .012), "#23262b")
    tableau_ecran(m, -3.37, 4.9, -pi / 2, 2.6, 1.4, 1.1, 2) if False else tableau_ecran(m, 0, .16, 0, 2.4, 1.35, 1.1, 2) if False else tableau_ecran(m, 0, 8.84, pi, 2.8, 1.5, 1.05, 2); m.geste("place", 0, 2.2, 0, "S'asseoir", ZS) if False else None; plante(m, -3.0, 8.3, 1.5, z=ZS); plante(m, 3.0, 8.3, 1.5, z=ZS); m.la(3.3, 4.9, pi / 2, ZS); m.i.boite((-.8, 0, 0), (.8, .4, .8), "#d9d2c4", "bois"); m.i.boite((-.5, .08, .8), (-.2, .3, 1.05), "#26292d"); m.dur(-.8, 0, .8, .4, .8); return m
@piece
def conference(): # salle de conférences : estrade, pupitre, quarante places
    m = salle(14, "#3f4a55", "#4a3a52", "rideau", fen=0, plaf="#2a2f36", porte=12.7); m.i.boite((-6.9, .9, ZS), (-4.6, 8.1, .35), "#8a5f3c", "bois"); m.sols.append([-6.9, .9, -4.6, 8.1, .35, .35, 0]); tableau_ecran(m, -6.88, 4.5, -pi / 2, 5.0, 2.3, .75, 2); m.la(-5.1, 1.9, -pi / 2, .35); m.i.boite((-.35, .1, 0), (.35, .5, 1.1), "#5a3a22", "bois"); m.i.tube([(0, .3, 1.1), (0, .2, 1.35)], .01, "#15171a", n=4); m.dur(-.35, .1, .35, .5, 1.1); m.poste(-5.3, 1.9, -pi / 2, "employe_debout", 9, .35); m.geste("discours", -5.3, 1.9, -pi / 2, "Prendre la parole", .35)
    for r in range(6):
        for k in range(7):
            if k == 3: continue
            x, y = -2.9 + r * 1.35, 1.35 + k * 1.05; n_ = m.la(x, y, pi / 2, ZS); doux_(n_, (-.25, -.2, .36), (.25, .25, .46), "#7a2f3a", r=.04); doux_(n_, (-.25, -.28, .44), (.25, -.2, .98), "#7a2f3a", r=.04); [n_.boite((u - .03, -.24, .1), (u + .03, .2, .62), "#1d2022") for u in (-.29, .29)]; (r * 3 + k * 5) % 4 < 2 and m.poste(x, y, pi / 2, "reunion", 1, ZS, .46)
        [(m.la(-2.9 + r * 1.35, y, pi / 2, ZS), m.dur(-1.45, -.28, 1.45, .2, .9)) for y in (2.4, 6.6)]
    for y in (1.5, 4.5, 7.5): m.lampe(-5.4, y, 2.9, .9, "#ffe8c0")
    return m
@piece
def cinema(): # petite salle de cinéma : gradins, fauteuils rouges, grand écran
    m = salle(14, "#2a1c22", "#3a2028", "rideau", fen=0, plaf="#17141a", porte=1.3); m.la(-6.88, 4.5, -pi / 2, ZS); m.i.boite((-3.4, 0, .6), (3.4, .05, 3.05), "#0c0c0e"); m.ecr(-6.82, 4.5, -pi / 2, 6.4, 2.25, 1.9, 1)
    for s_ in (.14, 8.86): rideaux(m, (-6.6, s_), (-5.2, s_), .1, 3.1, "#8c1f2a", 12)
    for r in range(6):
        x = -2.6 + r * 1.45; h = r * .18
        if r: m.i.en(); m.i.boite((x - .55, .12, ZS), (x + .9, 7.6, ZS + h), "#3a2028", "rideau"); m.i.boite((x - .56, .12, ZS + h - .03), (x - .55, 7.6, ZS + h), "#ffb060", "lumiere"); m.sols.append([x - .55, 0, x + .9, 9, ZS + h, ZS + h, 0]); m.i.boite((x - .55, 7.6, ZS), (x + .9, 8.88, ZS + h), "#3a2028", "rideau")
        for k in range(8):
            y = .75 + k * .85; n_ = m.la(x, y, pi / 2, ZS + h); doux_(n_, (-.3, -.24, .34), (.3, .28, .48), "#a01f2c", r=.05); doux_(n_, (-.3, -.34, .44), (.3, -.22, 1.08), "#a01f2c", r=.05); [n_.boite((u - .035, -.28, .05), (u + .035, .24, .64), "#17141a") for u in (-.37, .37)]; (r * 5 + k * 3) % 5 < 2 and m.poste(x, y, pi / 2, "film", 1, ZS + h, .48)
        m.la(x, 3.72, pi / 2, ZS + h); m.dur(-3.35, -.34, 3.35, .1, 1.0)
    m.geste("cinema", -2.6 + 2 * 1.45, 7.55, pi / 2, "Regarder le film", ZS + .36, .48); m.lampes = []; m.lampe(-4.6, 4.5, 2.2, 1.0, "#a8c4ea", .2); [m.lampe(x, y, 2.6, .5, "#ffb060") for x in (-3, 1.5, 5.5) for y in (.9, 8.2)]; return m
@piece
def toilettes():
    m = salle(7, "#e6edee", "#b9c6ca", bas="#4c8fa8", fen=1)
    for k in range(4): # cabines
        y = 1.3 + k * 1.75; x0 = .9; m.i.en(); m.i.boite((x0, y + .8, .15), (3.4, y + .84, 2.1), "#4c8fa8"); m.bloc((x0, y + .8, 0), (3.4, y + .84, 2.1)); m.i.boite((x0, y - .9, .15), (x0 + .04, y - .05, 2.1), "#4c8fa8"); m.bloc((x0, y - .9, 0), (x0 + .04, y - .05, 2.1)); n_ = m.la(2.75, y, pi / 2, ZS); n_.tube([(0, .1, 0), (0, .1, .3), (0, .12, .40)], [(.12, .16), (.14, .2), (.19, .24)], "#f7f8f8", "granit", 14); n_.tube([(0, .12, .40), (0, .12, .42)], [(.17, .22), (.17, .22)], "#dfe3e4", n=14); n_.boite((-.2, -.3, .38), (.2, -.12, .78), "#f7f8f8", "granit"); m.dur(-.2, -.3, .2, .34, .5)
    m.i.en(); m.i.boite((-3.4, .9, .78), (-2.85, 7.6, .86), "#3a3f44", "granit"); m.bloc((-3.4, .9, 0), (-2.85, 7.6, .9)); m.i.f([(-3.385, 7.6, 1.1), (-3.385, .9, 1.1), (-3.385, .9, 2.1), (-3.385, 7.6, 2.1)][::-1], "#a9c4cc", "granit")
    for k in range(5): y = 1.6 + k * 1.3; n_ = m.la(-3.1, y, -pi / 2, .86); n_.tube([(0, .05, 0), (0, .05, .09), (0, .05, .11)], [.13, .21, .22], "#f7f8f8", "granit", 14); n_.tube([(0, -.2, 0), (0, -.2, .28), (0, -.04, .28), (0, -.04, .22)], .013, "#c9ced2", "dore", 6)
    m.geste("laver", -2.5, 2.9, pi / 2, "Se laver les mains", ZS); return m
@piece
def informatique(): # service informatique : baies de serveurs, établi
    m = salle(7, "#dfe3e6", "#9aa4ac", cor=((.6, 4.4),))
    for k in range(3): n_ = m.la(-3.3, 3.0 + k * .85, -pi / 2, ZS); n_.boite((-.38, 0, 0), (.38, .85, 2.1), "#17191c"); [n_.boite((-.33, .85, .15 + j * .13), (.33, .86, .25 + j * .13), "#2a2e33") for j in range(14)]; [n_.boite((-.28 + (j * 7 % 5) * .11, .86, .19 + j * .13), (-.25 + (j * 7 % 5) * .11, .864, .21 + j * .13), ("#39e07a", "#3fa0ff", "#ffb020")[j % 3], "lumiere") for j in range(14)]; m.dur(-.38, 0, .38, .86, 2.1)
    [poste_(m, x, 6.2, 0, "controle", 1, 1.7, "#3a3d40", im=c) for x, c in ((-1.2, "#123a2f"), (.9, "#1a2a4a"))]; m.la(3.3, 5.0, pi / 2, ZS); i = m.i; i.boite((-1.6, 0, .85), (1.6, .7, .9), "#9a6a3e", "bois"); [i.boite((u, .05, 0), (u + .06, .65, .85), "#3a3d40") for u in (-1.55, 1.49)]; [i.boite((-1.2 + k * .8, .15, .9), (-.8 + k * .8, .5, .98), "#26292d") for k in range(3)]; m.dur(-1.6, 0, 1.6, .7, .9); casiers(m, 2.0, 8.84, pi, 5, "#5a6066"); return m
def garde_(c, t, n): # surveillants, vigiles, sécurité : murs de caméras
    def fn():
        m = salle(7, "#e4e4de", "#a9a59a", cor=((.6, 4.4),)); [poste_(m, -2.0 + k * 1.9, 6.4, 0, "controle", 1, 1.7, "#5a6066", im="#14406a") for k in range(n)]; m.la(0, 8.84, pi, ZS); m.i.boite((-2.6, 0, 1.15), (2.6, .05, 2.7), "#15171a"); [m.ecr(-1.72 + j * 1.72, 8.78, pi, 1.64, .70, ZS + 1.55 + i * .75, 3) for i in (0, 1) for j in range(3)]; casiers(m, 3.36, 3.4, pi / 2, 6, c); rangee_attente(m, -3.0, 2.6, -pi / 2, 3, c, 10); frigo(m, 3.3, 6.0, pi / 2); affiche_(m, -3.38, 5.6, -pi / 2, 1.8, .5, 1.8, c, t); m.poste(1.6, 2.2, 0, "gardien", 3, ZS); return m
    return fn
PIECES["surveillants"] = garde_("#3f7a5a", "VIE SCOLAIRE", 2); PIECES["vigiles"] = garde_("#23405f", "SECURITE", 3)
@piece
def entretien(): # local des dames d'entretien : chariots, produits, casiers, coin repos
    m = salle(7, "#e9ead9", "#a9a598", bas="#7fa46a", fen=1); classeurs(m, -3.36, 5.6, -pi / 2, 4.0, 2.0, "#8f9498", 5)
    for k, x in enumerate((-1.2, .6)): n_ = m.la(x, 7.9, 0, ZS); n_.boite((-.25, -.45, .2), (.25, .45, .26), "#3a3d40"); n_.boite((-.22, -.4, .26), (.22, .0, .62), "#2f6a9a"); n_.tube([(0, .2, .26), (0, .2, .6)], [.16, .2], "#e0a81a", n=12); n_.tube([(.1, .2, .4), (.18, -.1, 1.6)], .013, "#9a6a3e", n=5); [n_.tube([(u, v, 0), (u, v, .2)], .05, "#17191c", n=8) for u in (-.2, .2) for v in (-.4, .4)]; n_.boite((-.2, -.42, .7), (.2, -.1, .95), "#f2c21a"); m.dur(-.25, -.45, .25, .45, .95)
    for k in range(4): n_ = m.la(3.25, 7.3 - k * .25, 0, ZS); n_.tube([(0, 0, 0), (0, 0, 1.45)], .012, "#9a6a3e", n=5); n_.boite((-.05, -.1, 0), (.05, .1, .12), ("#c8402e", "#2f6a9a", "#3f7a5a", "#e0a81a")[k])
    evier(m, 2.6, 4.2, pi / 2, 1.6); casiers(m, 3.36, 2.2, pi / 2, 4, "#7fa46a"); table(m, -.6, 4.2, 0, 1.1, .8, "#c9a878", z=ZS); [siege_(m.la(-.6 + u, 4.2, a, ZS), "#7fa46a") or m.poste(-.6 + u, 4.2, a, "reunion", 2, ZS, .45) for u, a in ((-.85, -pi / 2), (.85, pi / 2))]; frigo(m, .9, 8.84, pi); return m
@piece
def terrasse(): # terrasse du dernier étage : bancs, parasols, plantes, garde-corps de verre
    m = Piece(); m.W = 14; X = 7; m.sol(-X, 0, X, 9, ZS, "#b58a5c", "bois", marche=False); m.i.en()
    for a, b in (((-X, 8.9), (X, 8.9)),): m.i.boite((a[0], 8.86, ZS), (b[0], 8.92, .2), "#8f9498"); m.v.f([(a[0], 8.9, .2), (b[0], 8.9, .2), (b[0], 8.9, 1.15), (a[0], 8.9, 1.15)], "#8fb0b8", "vitre"); m.i.boite((a[0], 8.85, 1.15), (b[0], 8.95, 1.2), "#c9ccce", "dore"); m.bloc((a[0], 8.85, 0), (b[0], 8.95, 1.3))
    for x in (-4.2, 1.0): parasol_(m.i, x, 5.6, 2.4, 1.7, "#f1ece0"); table_resto(m, x, 5.6, 1 + int(x > 0), 4, "#c9a878", "#c8742a", None, True, ZS, role="recre")
    for x in (-5.6, 5.4): m.la(x, 2.0, 0, ZS); m.i.boite((-.8, -.2, .4), (.8, .2, .46), "#8a5f3c", "bois"); [m.i.boite((u - .05, -.18, 0), (u + .05, .18, .4), "#8f9498") for u in (-.6, .6)]; m.dur(-.8, -.2, .8, .2, .46); m.poste(x, 2.0, 0, "recre", 5, ZS, .46)
    for x in (-6.4, -1.6, 3.6, 6.4): plante(m, x, 8.3, 1.6, "#ecebe6", ZS)
    table(m, 5.0, 5.6, 0, 1.53, 2.74, "#1f5f9a", h=.76, k="uni", z=ZS); m.la(5.0, 5.6, 0, ZS); m.i.boite((-.9, -.01, .76), (.9, .01, .91), "#f4f2ea"); [m.poste(x, y, a, "recre", 6 + k, ZS) for k, (x, y, a) in enumerate(((5.0, 3.8, 0), (5.0, 7.5, pi), (-1.8, 3.0, 1.0), (-1.0, 3.3, 2.6)))]; guirlande(m.i, [(-X, .3, 2.9), (0, 5, 3.0), (X, .3, 2.9)], 18, ("#ffdf9a",)); m.lampe(-3, 5, 2.8, .7, "#ffd8a0"); m.lampe(4, 5, 2.8, .7, "#ffd8a0"); return m
# ------------------------------------------------------------------ bureaux de société, accueil, circulation
def plateau_(acc, acc2): # plateau de bureaux : douze postes, cloisons basses, coin détente
    def fn():
        m = salle(14, "#eef0f1", "#8f99a4", "rideau", porte=12.7, cor=((1, 4.5), (5.5, 9))); q = 0
        for a in range(3):
            for b in range(2):
                x, y = -4.9 + a * 3.5, 2.9 + b * 3.6
                for s_ in (-1, 1):
                    for u in (-.75, .75): poste_(m, x + u, y + s_ * .98, 0 if s_ < 0 else pi, "employe" if q % 4 else None, 1, 1.45, "#e9e4d8", acc if q % 2 else "#23262b", bord=acc2 if s_ < 0 else None); q += 1
        canape(m, 6.35, 5.6, pi / 2, 2.0, acc, ("#f4f1ea",), None, z=ZS); frigo(m, 6.2, 8.84, pi); copieur(m, 6.84, 3.4, pi / 2); fontaine(m, 5.5, 8.84, pi); [plante(m, x, 8.4, 1.5, "#f4f1ea", ZS) for x in (-6.5, 4.6)]; return m
    return fn
PIECES["plateau"] = plateau_("#2f6a9a", "#8fa8ba"); PIECES["plateau_yas"] = plateau_("#e0a81a", "#1f4690")
def accueil_(mur, c, c2, t, sol="#e4e1da", ct="#ffffff", dos="#23262b"): # hall : comptoir, mur au nom de la maison, attente ; grande baie ouverte sur la rue (y = D) et sur le couloir
    def fn():
        m = Piece(); m.W = 14; X = 7; z = ZS; m.sol(-X, 0, X, 9, z, sol, "granit", marche=False); dalles_(m, -X, 0, X, 9, HP); [m.paroi((x, 0), (x, 9), z, HP, None, mur, ep=.1) for x in (X - .05, -X + .05)]
        m.paroi((X, 8.94), (-X, 8.94), z, HP, None, mur, [(.3, 3.9, .1, 2.9, "v"), (5.1, 8.9, z, 2.7, "p"), (10.1, 13.7, .1, 2.9, "v")], ep=.12, cadre="#c9ccce", verre="#9fc0c8"); m.i.en(); m.i.boite((-4.5, 1.6, z), (1.5, 1.75, HP), c); m.bloc((-4.5, 1.6, 0), (1.5, 1.75, HP)); m.i.en(-1.5, 1.76, pi, 0); lettres(m.i, t, 0, 1.95, .5, -.005, ct); m.i.en(); m.i.boite((-4.4, 1.755, 2.72), (1.4, 1.775, 2.77), "#fff0c8", "lumiere")
        comptoir(m, -1.5, 3.6, pi, 4.2, c2, "#f4f1ea", h=1.05, pompes=False, z=z, k="uni", led="#ffe6b0"); [ecran(m.la(-1.5 + u, 3.45, 0, z), 0, 0, 1.05, pi * 0, l=.42) for u in (-1.1, 1.1)]; [m.poste(-1.5 + u, 2.55, 0, "accueil", k, z) for k, u in enumerate((-1.1, 1.1))]; m.poste(-.9, 4.7, pi, "client", 3, z); m.poste(-2.4, 4.9, pi, "client", 4, z); m.geste("accueil", -1.5, 4.6, pi, "Se renseigner", z)
        for k, (x, y, a) in enumerate(((5.9, 5.2, pi / 2), (-6.0, 5.6, -pi / 2))): rangee_attente(m, x, y, a, 4, c, 10 + k * 5)
        table(m, 4.4, 5.2, 0, .8, .8, "#f4f1ea", h=.42, z=z, rond=True); tele(m, 6.9, 5.2, pi / 2, 1.7, 1.5); tapis(m, -1.8, 6.6, 1.8, 8.7, z, "#4a4d50", "#6a6e72"); [plante(m, x, y, 1.7, "#f4f1ea", z) for x, y in ((-6.4, 8.3), (6.4, 8.3), (2.4, 1.7), (6.4, .8))]; [m.lampe(x, y, HP - .3, .9, "#fff4e4") for x in (-4, 0, 4) for y in (2.8, 6.8)]; m.poste(3.0, 7.6, pi / 2 + .4, "gardien", 0, z); return m
    return fn
PIECES["accueil_ecole"] = accueil_("#ece3cf", "#c8202e", "#9a6a3e", "Cours Lumière"); PIECES["accueil_yas"] = accueil_("#f6e3a0", "#12357f", "#f6bd12", "yas", ct="#ffd21f"); PIECES["accueil_hopital"] = accueil_("#e8eeee", "#2f8a8f", "#e9ebec", "URGENCES"); PIECES["accueil_societe"] = accueil_("#e9e4d8", "#23405f", "#9a6a3e", "ACCUEIL")
def cabine(m, x, y, a): # cabine d'ascenseur 2 x 2 m, ouverte vers -y local ; les portes sont animées par le jeu
    i = m.la(x, y, a, ZS); i.f([(-1, 0, .01), (1, 0, .01), (1, 2, .01), (-1, 2, .01)], "#4a4d50", "granit"); i.f([(-1, 2, 2.45), (1, 2, 2.45), (1, 0, 2.45), (-1, 0, 2.45)], "#dfe2e4"); i.f([(-.6, 1.6, 2.44), (.6, 1.6, 2.44), (.6, .4, 2.44), (-.6, .4, 2.44)], "#fff6e0", "lumiere")
    for A, B in (((-1.06, 0, 0), (-1, 2.06, 2.5)), ((1, 0, 0), (1.06, 2.06, 2.5)), ((-1, 2, 0), (1, 2.06, 2.5))): i.boite(A, B, "#b9bfc4", "dore"); m.dur(A[0], A[1], B[0], B[1], 2.5)
    i.f([(-.8, 1.99, .95), (.8, 1.99, .95), (.8, 1.99, 2.2), (-.8, 1.99, 2.2)], "#a9c4cc", "granit"); [i.tube([(u, .2, .92), (u, 1.8, .92)], .02, "#e9ecee", "dore", 6) for u in (-.95, .95)]; i.boite((.975, .1, 1.0), (1, .32, 1.55), "#26292d"); [i.boite((.965, .14 + (k % 2) * .09, 1.06 + (k // 2) * .11), (.975, .19 + (k % 2) * .09, 1.11 + (k // 2) * .11), "#ffcf6a", "lumiere") for k in range(8)]
    for A, B in (((-1.06, -.12, 0), (-.55, 0, 2.5)), ((.55, -.12, 0), (1.06, 0, 2.5)), ((-.55, -.12, 2.15), (.55, 0, 2.5))): i.boite(A, B, "#8f9498", "dore"); A[2] == 0 and m.dur(A[0], A[1], B[0], B[1], 2.5)
    i.boite((-.16, -.135, 2.25), (.16, -.12, 2.4), "#15171a"); i.boite((.72, -.14, 1.05), (.84, -.12, 1.28), "#26292d"); i.tube([(.78, -.14, 1.12), (.78, -.15, 1.12)], .025, "#ffcf6a", "lumiere", 8); i.tube([(.78, -.14, 1.21), (.78, -.15, 1.21)], .025, "#ffcf6a", "lumiere", 8); m.lampe(x - sin(a) * 1.0, y + cos(a) * 1.0, 2.3, .5, "#fff2dc"); m.geste("ascenseur", x - sin(a) * .95, y + cos(a) * .95, a + pi, "Choisir l'étage", ZS, [round(x, 2), round(-y, 2), round(a, 3)]); m.geste("ascenseur", x + sin(a) * .75, y - cos(a) * .75, a, "Prendre l'ascenseur", ZS, [round(x, 2), round(-y, 2), round(a, 3)])
@piece
def ascenseur(): # palier : deux cabines dont une en service, et l'escalier
    m = Piece(); m.W = 7; z = ZS; m.sol(-3.5, 0, 3.5, 9, z, "#c9c4b8", "granit", marche=False); dalles_(m, -3.5, 0, 3.5, 9, HP); [m.paroi((x, 0), (x, 9), z, HP, None, "#e6e1d4", ep=.1) for x in (3.45, -3.45)]; m.paroi((3.5, 8.94), (-3.5, 8.94), z, HP, None, "#e6e1d4", [(.5, 2.6, .95, 2.75, "v")], ep=.12)
    m.i.en(); m.i.boite((-3.4, 3.0, 2.5), (.95, 3.12, HP), "#e6e1d4"); m.i.boite((-.16, 2.98, z), (.95, 3.12, 2.5), "#e6e1d4") if False else None; cabine(m, -2.1, 3.1, 0); m.i.en(); m.i.boite((-3.4, 2.98, z), (-3.16, 3.1, 2.5), "#e6e1d4"); m.i.boite((-1.04, 2.98, z), (.2, 3.1, 2.5), "#e6e1d4"); m.i.boite((-3.4, 2.98, 2.5), (.2, 3.1, HP), "#e6e1d4"); m.bloc((-1.04, 2.98, 0), (.2, 3.1, HP)); m.i.boite((.1, 3.1, z), (.2, 8.9, HP), "#e6e1d4"); m.bloc((.1, 3.1, 0), (.2, 8.9, HP))
    for k in range(9): m.i.boite((.3, 3.2 + k * .3, z), (1.8, 3.5 + k * .3, z + .18 * (k + 1)), "#b9b3a6", "granit"); m.i.boite((1.9, 8.6 - k * .3 - .3, z + 1.62 + .18 * k), (3.35, 8.6 - k * .3, z + 1.80 + .18 * k), "#b9b3a6", "granit") if k < 8 else None
    m.i.boite((.3, 5.9, z), (3.35, 8.86, z + 1.62), "#b9b3a6", "granit"); m.bloc((.3, 3.2, 0), (1.8, 8.8, 2.2)); m.bloc((1.8, 5.9, 0), (3.4, 8.8, 2.2)); m.i.tube([(1.85, 3.2, 1.0), (1.85, 5.9, 2.7)], .025, "#8a5a34", "bois", 6); [m.i.tube([(1.85, 3.2 + k * .6, z + .36 * k), (1.85, 3.2 + k * .6, 1.0 + .378 * k)], .012, "#3a3d40", n=4) for k in range(5)]
    m.geste("escalier", 1.05, 2.9, 0, "Prendre l'escalier", z); plante(m, 2.9, 1.2, 1.5, z=z); m.lampe(-1, 1.6, HP - .3, .8, "#fff4e4"); m.lampe(2, 3, HP - .3, .8, "#fff4e4"); return m
@piece
def couloir(): # 7 m de couloir, 3 m de large, de y = 0 à y = -3
    m = Piece(); m.i.en(); m.sol(-3.5, -3, 3.5, 0, ZS, "#cfcabd", "granit", marche=False); m.plafond(-3.5, -3, 3.5, 0, HP, "#eef0ee"); m.i.en(); m.i.boite((-.9, -1.65, HP - .03), (.9, -1.35, HP - .01), "#fffaf0", "lumiere"); m.lampe(0, -1.5, HP - .35, .6, "#fff6ea"); return m
@piece
def bout(): # fond de couloir vitré
    m = Piece(); m.paroi((0, -3), (0, 0), ZS, HP, None, "#e6e1d4", [(.5, 2.5, .6, 2.7, "v")], ep=.12); return m
# ------------------------------------------------------------------ hôpital
@piece
def urgences(): # six lits séparés par des rideaux, poste de soins
    m = salle(14, "#e8eeee", "#b9c9cb", bas="#7fbfc4", porte=12.6)
    for k in range(5): x = -5.9 + k * 2.15; lit_(m, x, 7.55, pi, role="malade" if k % 2 else None, g=10 + k); moniteur(m, x + .72, 8.5, pi); perfusion(m, x - .68, 8.4); k < 4 and rideau_med(m, x + 1.08, 5.9, 8.8)
    evier(m, -5.2, .14, 0, 3.0); comptoir(m, .8, 2.8, pi, 3.2, "#e9ebec", "#2f8a8f", h=1.0, pompes=False, k="uni", z=ZS); poste_(m, .2, 1.1, 0, "employe", 1, 1.3); m.poste(-3.7, 5.6, 0, "medecin", 2, ZS); m.poste(2.9, 5.5, .4, "medecin", 3, ZS); classeurs(m, 6.86, 5.4, pi / 2, 3.0, 2.0, "#e9ebec", 4); m.geste("soin_urgences", -1.6, 6.2, 0, "Se faire soigner", ZS, [-1.6, -7.55, round(pi, 3)]); return m
@piece
def bloc_op(): # bloc opératoire : table, scialytique, respirateur, instruments
    m = salle(7, "#dbe8e6", "#9fbdb9", bas="#5aa09a", fen=0, cor=((.6, 4.2),)); lit_(m, 0, 4.9, 0, "#7fc0b4", "#4f9f92", "malade", 10)
    for x, y in ((-.55, 4.5), (.6, 5.3)): i = m.la(x, y, 0, 0); i.tube([(0, 0, HP), (0, 0, 2.5)], .03, "#e9ecee", n=6); i.tube([(0, 0, 2.42), (0, 0, 2.5), (0, 0, 2.56)], [.42, .44, .2], "#e9ecee", n=20); [i.tube([(.24 * cos(t), .24 * sin(t), 2.415), (.24 * cos(t), .24 * sin(t), 2.42)], .09, "#fffdf4", "lumiere", 10) for t in [k * pi / 3 for k in range(6)]]
    m.la(-1.7, 6.2, -.6, ZS); m.i.boite((-.3, -.3, .1), (.3, .3, 1.15), "#dfe5e6"); m.i.boite((-.25, .3, .75), (.25, .32, 1.1), "#12303a"); m.dur(-.3, -.3, .3, .3, 1.2); moniteur(m, 1.5, 6.3, pi - .4); m.la(1.45, 4.3, 0, ZS); m.i.boite((-.3, -.5, .88), (.3, .5, .91), "#c9ced2", "dore"); pieds(m.i, -.28, -.48, .28, .48, .88, "#c9ced2"); [m.i.boite((-.18, -.4 + k * .11, .912), (.16, -.385 + k * .11, .922), "#eef2f4", "dore") for k in range(8)]; m.dur(-.3, -.5, .3, .5, .9); perfusion(m, -.95, 3.7)
    evier(m, -3.36 + .0, 4.5, -pi / 2, 3.4); classeurs(m, 3.36, 6.0, pi / 2, 3.2, 2.0, "#e9ebec", 8); m.poste(-.85, 5.0, -pi / 2, "medecin", 2, ZS); m.poste(.85, 4.6, pi / 2, "medecin", 3, ZS); m.geste("soin_chirurgie", 0, 2.9, 0, "Voir le chirurgien", ZS, [0, -4.9, 0]); return m
@piece
def dentiste(): # fauteuil dentaire, lampe articulée, crachoir
    m = salle(7, "#eef1ee", "#b9ccd4", bas="#8fc4d8", fen=2); i = m.la(0, 5.2, 0, ZS); i.tube([(0, 0, 0), (0, 0, .06)], .42, "#dfe5e8", n=20); i.tube([(0, 0, .06), (0, 0, .45)], .12, "#dfe5e8", n=10); doux_(i, (-.32, -.35, .45), (.32, .55, .58), "#2f8ab0", r=.06); doux_(i, (-.3, .5, .32), (.3, 1.15, .46), "#2f8ab0", r=.06); [i.f([(-.3, -.3, .55), (.3, -.3, .55), (.28, -1.05, .95), (-.28, -1.05, .95)][::s_], "#2f8ab0", lisse=True) for s_ in (1, -1)]; doux_(i, (-.16, -1.25, .92), (.16, -1.0, 1.06), "#2f8ab0", r=.05); [i.boite((u - .04, -.25, .7), (u + .04, .25, .75), "#dfe5e8") for u in (-.38, .38)]; i.tube([(.7, -.3, 0), (.7, -.3, 2.1), (.35, -.5, 2.25), (.1, -.7, 1.95)], .025, "#e9ecee", n=6); i.boite((-.08, -.82, 1.86), (.28, -.6, 1.95), "#e9ecee"); i.boite((-.05, -.79, 1.85), (.25, -.63, 1.86), "#fffdf0", "lumiere"); i.boite((.55, .1, .75), (1.0, .55, .8), "#e9ecee"); [i.tube([(.6 + k * .1, .1, .78), (.6 + k * .1, .0, .7)], .012, ("#c9ced2", "#2f8ab0")[k % 2], n=5) for k in range(4)]; i.tube([(-.75, -.1, 0), (-.75, -.1, .8), (-.75, -.1, .86)], [.07, .07, .17], "#f7f8f8", "granit", 12); m.dur(-.4, -1.2, .4, 1.15, .6)
    m.poste(.95, 4.3, 1.9, "medecin", 1, ZS); m.poste(-1.0, 6.2, -2.6, "medecin", 2, ZS) if False else None; evier(m, -3.36, 5.6, -pi / 2, 3.4); poste_(m, 2.0, 7.2, 0, "employe", 1, 1.4) if False else poste_(m, 2.2, 2.9, pi, None, 1, 1.3); affiche_(m, 0, 8.82, pi, 1.3, .9, 1.5, "#f4f6f8", "DENTISTE", "#2f8ab0"); rangee_attente(m, -2.2, .55, 0, 3, "#2f8ab0", 20); m.geste("soin_dentiste", 0, 3.4, 0, "Consulter le dentiste", ZS, [0, -5.2, 0]); return m
@piece
def opticien(): # réfracteur, échelle de lettres, mur de montures
    m = salle(7, "#f1eee6", "#a9855a", "bois"); i = m.la(-1.9, 7.3, 0, ZS); doux_(i, (-.3, -.3, .42), (.3, .3, .54), "#23262b"); doux_(i, (-.28, -.38, .5), (.28, -.28, 1.15), "#23262b"); i.tube([(0, 0, 0), (0, 0, .42)], .08, "#8f9498", n=8); i.boite((.5, .2, 0), (.95, .7, .95), "#e9ecee"); i.tube([(.7, .45, .95), (.7, .45, 1.5), (.25, .42, 1.5)], .025, "#c9ced2", n=6); i.boite((-.2, .36, 1.2), (.2, .48, 1.42), "#15171a"); [i.tube([(u, .35, 1.31), (u, .36, 1.31)], .055, "#8fb0b8", n=12) for u in (-.09, .09)]; m.dur(-.3, -.35, .95, .6, 1.0)
    m.la(-1.9, .16, 0, ZS); m.i.boite((-.4, 0, 1.0), (.4, .05, 2.3), "#fdfdf8", "lumiere"); T0 = m.i.T; m.i.T = T0 @ Matrix.Rotation(pi, 4, "Z"); [lettres(m.i, t, 0, 1.98 - sum((.24, .2, .17, .14, .12)[:k]), h, -.05, "#15171a") for k, (t, h) in enumerate((("E", .2), ("F P", .15), ("T O Z", .115), ("L P E D", .09), ("P E C F D", .07)))]; m.i.T = T0
    for w in range(5): m.la(3.38, 4.8, pi / 2, ZS); m.i.boite((-2.6, 0, .6 + w * .35), (2.6, .22, .62 + w * .35), "#fff6e4"); [(m.i.boite((-2.45 + k * .42, .06, .63 + w * .35), (-2.31 + k * .42, .08, .73 + w * .35), c), m.i.boite((-2.27 + k * .42, .06, .63 + w * .35), (-2.13 + k * .42, .08, .73 + w * .35), c)) for k in range(12) for c in [("#15171a", "#8c2f22", "#2f4f8a", "#c9a24a")[(k + w) % 4]]]
    m.dur(-2.6, 0, 2.6, .25, 2.2); poste_(m, 1.4, 6.6, pi, "employe", 1, 1.5); m.poste(-.8, 7.9, 2.2, "medecin", 2, ZS); [siege_(m.la(1.4 + u, 4.6, 0, ZS), "#c8742a") for u in (-.4, .4)]; affiche_(m, 1.2, 8.82, pi, 1.5, .7, 1.7, "#23405f", "OPTICIEN"); m.geste("soin_opticien", -1.9, 5.9, 0, "Faire tester sa vue", ZS, [-1.9, -7.3, round(pi, 3)]); return m
@piece
def chambre(): # chambre à deux lits
    m = salle(7, "#eef0ea", "#c4cfce", bas="#a9d0c4", fen=2)
    for k, y in enumerate((3.0, 6.6)): lit_(m, -2.3, y, -pi / 2, role="malade", g=10 + k); m.la(-3.2, y + .85, -pi / 2, ZS); m.i.boite((-.25, 0, 0), (.25, .42, .65), "#d9c8a6", "bois"); m.dur(-.25, 0, .25, .42, .65); moniteur(m, -3.1, y - .85, -pi / 2); perfusion(m, -2.6, y - .75); fauteuil(m, 1.0, y + .4, pi / 2, "#5aa09a", "visiteur", 20 + k, ZS)
    tele(m, 3.38, 4.8, pi / 2, 1.3, 1.6); casiers(m, 3.36, 7.6, pi / 2, 4, "#a9d0c4"); m.poste(-.9, 4.8, pi / 2, "medecin", 1, ZS); return m
@piece
def consultation(): # cabinet du médecin
    m = salle(7, "#eef1f0", "#c9c4b4", bas="#7fbfc4"); poste_(m, .8, 6.9, pi, "employe", 1, 1.7, "#9a6a3e"); [siege_(m.la(.8 + u, 5.0, 0, ZS), "#2f8a8f") or m.poste(.8 + u, 5.0, 0, "visiteur", 4 + k, ZS, .45) for k, u in enumerate((-.45, .45))]; lit_(m, -2.5, 6.6, pi, c="#cfe6e8"); rideau_med(m, -1.6, 5.4, 8.7); evier(m, -3.36, 3.2, -pi / 2, 2.0); classeurs(m, 3.36, 6.4, pi / 2, 3.0, 2.0, "#e9ebec", 6); affiche_(m, 3.38, 3.4, pi / 2, .7, 1.2, 1.1, "#f4f6f8", "+", "#c8202e"); m.geste("soin_consultation", 1.25, 4.3, 0, "Consulter le médecin", ZS, [-2.5, -6.6, round(pi, 3)]); return m
@piece
def radiologie(): # scanner
    m = salle(7, "#e4eaee", "#aab8c4", bas="#5a7fa0", fen=0, cor=((.6, 4.2),)); i = m.la(0, 6.2, 0, ZS); N = 28
    for k in range(N):
        a, b = 2 * pi * k / N, 2 * pi * (k + 1) / N; q = lambda r, t, y: (r * cos(t), y, 1.15 + r * sin(t)); c = "#eef1f3"; i.f([q(1.1, a, -.45), q(1.1, b, -.45), q(.42, b, -.35), q(.42, a, -.35)], c, lisse=True); i.f([q(.42, a, -.35), q(.42, b, -.35), q(.42, b, .35), q(.42, a, .35)], "#cfd8de", lisse=True); i.f([q(1.1, b, .45), q(1.1, a, .45), q(.42, a, .35), q(.42, b, .35)], c, lisse=True); i.f([q(1.1, b, -.45), q(1.1, a, -.45), q(1.1, a, .45), q(1.1, b, .45)], c, lisse=True); i.f([q(.47, a, -.365), q(.47, b, -.365), q(.44, b, -.365), q(.44, a, -.365)], "#3fa0ff", "lumiere")
    i.boite((-.3, -2.9, .0), (.3, -1.0, .7), "#dfe5e8"); doux_(i, (-.28, -2.9, .7), (.28, .3, .82), "#2f4f6a", r=.04); m.dur(-1.1, -.45, 1.1, .45, 2.2); m.dur(-.3, -2.9, .3, -.4, .8); m.poste(0, 4.3, 0, "malade", 10, ZS, .84); poste_(m, -2.3, 2.6, 0, "employe", 1, 1.5, im="#15303a"); tele(m, 3.38, 3.6, pi / 2, 1.5, 1.3, "#22303a"); m.poste(1.5, 4.4, pi / 2, "medecin", 2, ZS); return m
@piece
def pharmacie_h(): # pharmacie de l'hôpital
    m = salle(7, "#eef3ee", "#c9d4cc", bas="#3f9f6a"); comptoir(m, -.6, 3.4, pi, 4.6, "#e9ebec", "#3f9f6a", h=1.0, pompes=False, k="uni", z=ZS); [classeurs(m, x, y, a, l, 2.3, "#f4f6f4", k + 20) for k, (x, y, a, l) in enumerate(((-3.36, 6.2, -pi / 2, 4.4), (3.36, 6.2, pi / 2, 4.4), (0, 8.5, pi, 4.8)))]; [m.poste(x, 4.5, pi, "guichet", 1 + k, ZS) for k, x in enumerate((-1.6, .6))]; m.poste(-1.4, 2.5, 0, "client", 5, ZS); m.geste("medicament", -.2, 2.5, 0, "Acheter des médicaments", ZS); ecran(m.la(.9, 3.5, pi, ZS), 0, 0, 1.0, l=.36); return m
# ------------------------------------------------------------------ banque
@piece
def guichets(): # quatre guichets vitrés, bornes, file d'attente
    m = Piece(); m.W = 14; X = 7; z = ZS; c, o = "#23405f", "#c9a25a"; m.sol(-X, 0, X, 9, z, "#dcd6c8", "granit", marche=False); dalles_(m, -X, 0, X, 9, HP); [m.paroi((x, 0), (x, 9), z, HP, None, "#efe9dc", ep=.1) for x in (X - .05, -X + .05)]; m.paroi((X, 8.94), (-X, 8.94), z, HP, None, "#efe9dc", [(.3, 3.9, .1, 2.9, "v"), (5.1, 8.9, z, 2.7, "p"), (10.1, 13.7, .1, 2.9, "v")], ep=.12, cadre="#c9ccce", verre="#9fc0c8")
    m.paroi((-X, .4), (1.9, .4), z, HP, None, c, ep=.1); m.paroi((2.0, .4), (2.0, 3.2), z, HP, None, c, ep=.1); m.i.en(-2.5, .47, pi, 0); lettres(m.i, "BANQUE", 0, 2.3, .42, -.005, "#ffd98a")
    for k in range(4):
        x = -5.7 + k * 2.1; comptoir(m, x, 2.8, pi, 1.95, "#e9e4d8", c, h=1.05, pompes=False, k="uni", z=z); m.i.boite((-.9, -.155, .15), (.9, -.185, .2), o, "dore"); m.v.en(x, 2.8, 0, z); m.v.f([(-.9, 0, 1.25), (.9, 0, 1.25), (.9, 0, 2.2), (-.9, 0, 2.2)], "#9fc0c8", "vitre"); m.v.en(); i = m.la(x, 2.8, 0, z); [i.boite((u - .025, -.03, 1.05), (u + .025, .03, 2.35), o, "dore") for u in (-.97, .97)]; i.boite((-.97, -.03, 2.3), (.97, .03, 2.5), c); i.boite((-.14, .035, 2.33), (.14, .045, 2.47), "#ff5a3a", "lumiere"); ecran(i, -.5, -.1, 1.05, l=.38); m.poste(x, 1.9, 0, "guichet", k, z); k != 1 and m.poste(x, 3.7, pi, "client", 10 + k, z)
    m.geste("banque", -3.6, 3.75, pi, "Retirer ou déposer", z); m.geste("banque", .6, 3.75, pi, "Retirer ou déposer", z)
    for k, x in enumerate((4.2, 5.4)): i = m.la(x, .2, 0, z); i.boite((-.45, 0, 0), (.45, .55, 1.9), c); i.boite((-.35, .55, 1.05), (.35, .56, 1.5), "#15171a"); i.boite((-.3, .55, .85), (.3, .78, .9), "#c9ccce", "dore"); m.ecr(x, .2 + .565, 0, .6, .38, z + 1.28, 5); i.boite((-.45, .55, 1.65), (.45, .58, 1.88), o, "lumiere"); m.dur(-.45, 0, .45, .6, 1.9); m.geste("distributeur", x, 1.45, pi, "Retirer de l'argent", z)
    for s_ in (-1, 1): [m.la(-2.5 + s_ * .7 * 2, y, 0, z) and (m.i.tube([(0, 0, 0), (0, 0, .03)], .15, o, "dore", 12), m.i.tube([(0, 0, 0), (0, 0, .95)], .022, o, "dore", 7), m.i.boule((0, 0, .97), .035, o, "dore", 8, 5)) for y in (4.6, 5.8, 7.0)]; m.i.en(-2.5 + s_ * 1.4, 0, 0, z); [m.i.tube([(0, a, .9), (0, a + .6, .74), (0, a + 1.2, .9)], .02, "#7a1f2a", n=5) for a in (4.6, 5.8)]; m.i.en()
    rangee_attente(m, 6.1, 5.4, pi / 2, 5, c, 20); [plante(m, x, y, 1.7, "#f4f1ea", z) for x, y in ((-6.4, 8.3), (6.4, 8.3))]; m.poste(3.1, 7.9, pi / 2, "gardien", 0, z); [m.lampe(x, y, HP - .3, .9, "#fff0d8") for x in (-4.5, 0, 4.5) for y in (2.0, 6.2)]; return m
@piece
def credit(): # conseiller : demander un prêt
    m = salle(7, "#e9e2d0", "#7a5233", "bois", cor=((.5, 4.6),)); poste_(m, -1.4, 6.3, pi, "employe", 1, 1.8, "#5a3420"); [fauteuil(m, -1.4 + u, 4.2, 0, "#23405f", "visiteur", 4, ZS) for u in (-.5,)]; siege_(m.la(-.7, 4.2, 0, ZS), "#23405f"); m.geste("pret", -.7, 4.2, 0, "Demander un prêt", ZS, .45); poste_(m, 1.6, 6.3, pi, "employe", 2, 1.6, "#5a3420"); [siege_(m.la(1.6 + u, 4.2, 0, ZS), "#23405f") or m.poste(1.6 + u, 4.2, 0, "visiteur", 7, ZS, .45) for u in (-.4, .4)]; classeurs(m, 3.36, 6.3, pi / 2, 3.6, 2.1, "#5a3420", 9); affiche_(m, -3.38, 3.8, -pi / 2, 2.2, .7, 1.6, "#23405f", "PRETS 10 %", "#ffd98a"); plante(m, -2.9, 8.3, 1.6, z=ZS); cadre(m, 0, 8.84, pi, .9, .7, 1.6) if False else None; return m
@piece
def coffre(): # salle forte : porte ronde en acier, coffres, montagnes de lingots
    m = Piece(); m.W = 14; X = 7; z = ZS; a_, o = "#8f9498", "#e8b42c"; m.sol(-X, 0, X, 9, z, "#6a6e72", "granit", marche=False); dalles_(m, -X, 0, X, 9, HP); m.paroi((-X, .06), (X, .06), z, HP, None, "#c9c4b8", [(12.2, 13.3, z, 2.3, "p")], ep=.12); m.paroi((X, 8.94), (-X, 8.94), z, HP, None, a_, ep=.12); [m.paroi((x, 0), (x, 9), z, HP, None, a_, ep=.1) for x in (X - .05, -X + .05)]
    # mur blindé à x = 3,2, ouverture ronde
    R = 1.28; cz = 1.32; N = 36; xm0, xm1 = 2.9, 3.5
    for x, s_ in ((xm0, -1), (xm1, 1)):
        for k in range(N):
            a, b = 2 * pi * k / N, 2 * pi * (k + 1) / N; g = lambda t: (cos(t), sin(t)); e = lambda t: ((lambda q: (cos(t) * q, sin(t) * q))(min(4.4 / max(abs(cos(t)), 1e-6), (HP - cz if sin(t) > 0 else cz) / max(abs(sin(t)), 1e-6)))); P = [(x, 4.5 + R * g(a)[0], cz + R * g(a)[1]), (x, 4.5 + R * g(b)[0], cz + R * g(b)[1]), (x, 4.5 + e(b)[0], cz + e(b)[1]), (x, 4.5 + e(a)[0], cz + e(a)[1])]; m.i.f(P if s_ < 0 else P[::-1], "#a9adb0", "dore")
    for k in range(N): a, b = 2 * pi * k / N, 2 * pi * (k + 1) / N; q = lambda t, x: (x, 4.5 + R * cos(t), cz + R * sin(t)); m.i.f([q(a, xm0), q(a, xm1), q(b, xm1), q(b, xm0)], "#d9dcde", "dore", lisse=True); r2 = R + .22; q2 = lambda t, x, r: (x, 4.5 + r * cos(t), cz + r * sin(t)); m.i.f([q2(a, 3.51, R), q2(a, 3.51, r2), q2(b, 3.51, r2), q2(b, 3.51, R)], "#c9a25a", "dore")
    for y0, y1 in ((0, 3.55), (5.45, 9)): m.bloc((xm0, y0, 0), (xm1, y1, HP))
    m.i.boite((xm0, 3.6, z), (xm1, 5.4, z + .06), "#4a4d50")
    i = m.la(4.35, 2.15, -.35, 0); D0 = lambda y, r, c, k_="dore", e=.0: i.tube([(0, y, cz), (0, y + e, cz)], r, c, k_, 36) # porte ronde ouverte
    D0(-.22, 1.24, "#b9bdc0", e=.44); D0(.22, 1.05, "#8f9498", e=.10); D0(-.27, 1.1, "#c9ccce", e=.05); i.tube([(0, -.30, cz), (0, -.5, cz)], .07, "#c9a25a", "dore", 10); [i.tube([(.42 * cos(t), -.46, cz + .42 * sin(t)), (-.42 * cos(t), -.46, cz - .42 * sin(t))], .025, "#c9a25a", "dore", 6) for t in (0, pi / 3, 2 * pi / 3)]; i.tube([(.42 * cos(t), -.46, cz + .42 * sin(t)) for t in [k * pi / 9 for k in range(19)]], .03, "#c9a25a", "dore", 6, bouts=False); [i.tube([(1.0 * cos(t), .32, cz + 1.0 * sin(t)), (1.30 * cos(t), .1, cz + 1.30 * sin(t))], .045, "#eef0f1", "dore", 8) for t in [k * pi / 6 for k in range(12)]] if False else [i.tube([(1.2 * cos(t), 0, cz + 1.2 * sin(t)), (1.34 * cos(t), 0, cz + 1.34 * sin(t))], .06, "#eef0f1", "dore", 8) for t in [k * pi / 6 for k in range(12)]]; m.bloc((3.55, 1.7, 0), (5.4, 2.5, 2.6))
    # coffres individuels
    for x0, x1, y, s_ in ((-6.85, 2.8, 8.86, -1), (-6.85, 2.8, .14, 1)):
        n = int((x1 - x0) / .62); m.i.en(); m.i.boite((x0, min(y, y + s_ * .25), .1), (x1, max(y, y + s_ * .25), 2.6), "#6a6e72"); yf = y + s_ * .25; m.bloc((x0, min(y, yf), 0), (x1, max(y, yf), 2.6))
        for r in range(6):
            for k in range(n): u = x0 + .05 + k * .62; w = .14 + r * .41; A, B = (u, min(yf, yf + s_ * .02), w), (u + .57, max(yf, yf + s_ * .02), w + .37); m.i.boite(A, B, "#b4b8bb" if (k + r) % 5 else "#c9a25a", "dore"); m.i.boite((u + .4, min(yf + s_ * .02, yf + s_ * .04), w + .14), (u + .46, max(yf + s_ * .02, yf + s_ * .04), w + .22), "#3a3d40")
    def lingots(x, y, nx, ny, nz): # palette de lingots empilés
        i = m.la(x, y, 0, z); i.boite((-.62, -.62, 0), (.62, .62, .13), "#8a5f3c", "bois"); L_, l_, h_ = 1.16 / nx, 1.16 / ny, .085
        for w in range(nz):
            e = w * .035; 
            for a in range(nx):
                for b in range(ny):
                    if w < nz - 1 and 0 < a < nx - 1 and 0 < b < ny - 1: continue
                    x0, y0 = -.58 + e + a * (1.16 - 2 * e) / nx, -.58 + e + b * (1.16 - 2 * e) / ny; X_, Y_ = x0 + (1.16 - 2 * e) / nx - .012, y0 + (1.16 - 2 * e) / ny - .012; z0 = .13 + w * h_; t = .012; i.f([(x0 + t, y0 + t, z0 + h_ - .006), (X_ - t, y0 + t, z0 + h_ - .006), (X_ - t, Y_ - t, z0 + h_ - .006), (x0 + t, Y_ - t, z0 + h_ - .006)], o, "dore"); [i.f([(*p, z0), (*q_, z0), (*q2_, z0 + h_ - .006), (*p2, z0 + h_ - .006)], o, "dore") for p, q_, q2_, p2 in (((x0, y0), (X_, y0), (X_ - t, y0 + t), (x0 + t, y0 + t)), ((X_, y0), (X_, Y_), (X_ - t, Y_ - t), (X_ - t, y0 + t)), ((X_, Y_), (x0, Y_), (x0 + t, Y_ - t), (X_ - t, Y_ - t)), ((x0, Y_), (x0, y0), (x0 + t, y0 + t), (x0 + t, Y_ - t)))]
        m.dur(-.62, -.62, .62, .62, .13 + nz * h_)
    for k, (x, y, h) in enumerate(((-5.6, 3.1, 9), (-5.6, 5.9, 11), (-3.6, 3.1, 11), (-3.6, 5.9, 8), (-1.6, 3.1, 7), (-1.6, 5.9, 10))): lingots(x, y, 3, 6, h)
    table(m, .9, 4.5, pi / 2, 1.8, .9, "#3a3d40", k="uni", z=z); i = m.la(.9, 4.5, 0, z + .75); [i.boite((-.3 + (k % 3) * .22, -.6 + (k // 3) * .2, 0), (-.14 + (k % 3) * .22, -.5 + (k // 3) * .2, .05 + .03 * (k % 2)), "#3f8a5a") for k in range(15)]; m.poste(4.6, 5.9, pi / 2, "gardien", 0, z); m.poste(5.6, 7.9, 2.4, "gardien", 1, z); m.geste("lingots", -.55, 4.5, pi / 2, "Soulever un lingot", z); m.geste("regarder", 2.1, 4.5, pi / 2, "Admirer les lingots", z); [m.lampe(x, y, HP - .3, 1.0, "#ffe6b0") for x in (-5, -2, 1, 5) for y in (3, 6)]; return m
# ------------------------------------------------------------------ salle de sport
def sol_sport(m, c="#2a2d31"): m.i.en(); [m.i.f([(x, y, ZS + .004), (x + .96, y, ZS + .004), (x + .96, y + .96, ZS + .004), (x, y + .96, ZS + .004)], c) for x in [-m.W / 2 + .12 + k for k in range(int(m.W - .2))] for y in [.14 + k for k in range(8)]]
def glace(m, x0, x1, y, s_=1): P = [(x0, y, .35), (x1, y, .35), (x1, y, 2.5), (x0, y, 2.5)]; m.i.en(); m.i.f(P if s_ > 0 else P[::-1], "#b4c8ce", "granit")
@piece
def cardio(): # tapis de course, vélos, rameurs
    m = salle(14, "#e4e2dc", "#4a4d52", porte=12.7, cor=((1, 5.5), (6, 10.5))); sol_sport(m); q = 0
    for k in range(6):
        x = -5.9 + k * 1.75; i = m.la(x, 6.6, 0, ZS); i.boite((-.42, -.95, .06), (.42, .85, .2), "#26292d"); i.boite((-.28, -.9, .2), (.28, .75, .215), "#101113"); [i.tube([(u, .75, .2), (u, .85, 1.25), (u, .2, 1.05)], .03, "#c9ccce", "dore", 7) for u in (-.37, .37)]; i.boite((-.36, .78, 1.2), (.36, .9, 1.55), "#15171a"); i.f([(.26, .775, 1.25), (-.26, .775, 1.25), (-.26, .775, 1.5), (.26, .775, 1.5)][::-1], "#2f8ad8", "lumiere"); m.dur(-.42, .7, .42, .95, 1.4); (m.poste(x, 6.5, 0, "tapis", k, ZS + .215) if k % 3 else None); k == 3 and m.geste("sport_tapis", x, 6.5, 0, "Courir sur le tapis", ZS + .215)
    m.postes = [p for p in m.postes if not (p[4] == "tapis" and p[5] == 3)]
    for k in range(5):
        x = -5.6 + k * 1.9; i = m.la(x, 2.6, 0, ZS); i.boite((-.25, -.6, 0), (.25, -.5, .07), "#26292d"); i.boite((-.25, .6, 0), (.25, .7, .07), "#26292d"); i.boite((-.05, -.55, .05), (.05, .65, .14), "#c8402e"); i.tube([(0, .42, .1), (0, .42, .5)], .05, "#c8402e", n=7); i.tube([(-.06, .5, .38), (.06, .5, .38)], .27, "#26292d", n=20); i.tube([(0, -.2, .1), (0, -.3, .78)], .035, "#c9ccce", "dore", 7); doux_(i, (-.13, -.45, .78), (.13, -.16, .86), "#101113", r=.03); i.tube([(0, .42, .5), (0, .36, 1.1)], .035, "#c9ccce", "dore", 7); i.tube([(-.24, .2, 1.13), (-.22, .38, 1.1), (.22, .38, 1.1), (.24, .2, 1.13)], .02, "#101113", n=6); i.boite((-.1, .4, 1.1), (.1, .45, 1.28), "#15171a"); m.dur(-.25, -.5, .25, .65, 1.0); k % 2 and m.poste(x, 2.28, 0, "velo", 10 + k, ZS, .86); k == 2 and m.geste("sport_velo", x, 2.28, 0, "Pédaler", ZS, .86)
    tele(m, -3, 8.84, pi, 1.7, 1.6); tele(m, 2, 8.84, pi, 1.7, 1.6); fontaine(m, 6.84, 6.2, pi / 2); frigo(m, 6.8, 7.4, pi / 2, False, "#c8402e"); return m
@piece
def muscu(): # bancs, barres, râtelier d'haltères, machines
    m = salle(14, "#3a3f46", "#2a2d31", porte=12.7); sol_sport(m, "#1d1f23"); glace(m, -6.5, 3.5, 8.86, -1) if False else None
    def disque(i, x, z_, r, c): i.tube([(x - .025, 0, z_), (x + .025, 0, z_)], r, c, n=18)
    for k in range(3): # développé couché
        x = -5.2 + k * 2.9; i = m.la(x, 6.6, 0, ZS); doux_(i, (-.15, -.9, .36), (.15, .45, .46), "#c8402e", r=.03); [i.boite((-.2, y - .03, 0), (.2, y + .03, .05), "#26292d") or i.boite((-.03, y - .03, .05), (.03, y + .03, .36), "#26292d") for y in (-.75, .3)]; [i.tube([(u, .35, 0), (u, .35, 1.02)], .03, "#c9ccce", "dore", 7) for u in (-.55, .55)]; i.T = i.T @ Matrix.Translation((0, .32, 0)); i.tube([(-1.05, 0, 1.03), (1.05, 0, 1.03)], .014, "#dfe2e4", "dore", 6); [disque(i, s_ * u, 1.03, r, c) for s_ in (-1, 1) for u, r, c in ((.78, .22, "#15171a"), (.84, .22, "#c8402e"), (.90, .16, "#15171a"))]; m.dur(-.6, -.9, .6, .45, .5); k == 1 and m.poste(x, 6.3, 0, "banc", k, ZS, .46); k == 2 and m.geste("sport_banc", x, 6.3, 0, "Développé couché", ZS, .46)
    i = m.la(-3.0, .18, 0, ZS); [i.boite((-3.0, .1 + w * .12, .35 + w * .36), (3.0, .42 + w * .12, .39 + w * .36), "#26292d") for w in range(3)]; [i.boite((u - .04, .05, 0), (u + .04, .6, 1.2), "#26292d") for u in (-2.9, 0, 2.9)]
    for w in range(3): [(i.tube([(-2.7 + k * .42, .18 + w * .12, .47 + w * .36), (-2.7 + k * .42, .38 + w * .12, .47 + w * .36)], .016, "#dfe2e4", "dore", 5), [i.tube([(-2.7 + k * .42, y + w * .12, .47 + w * .36), (-2.7 + k * .42, y + .07 + w * .12, .47 + w * .36)], .05 + .012 * (2 - w), "#15171a", n=6) for y in (.12, .37)]) for k in range(13)]
    m.dur(-3, 0, 3, .65, 1.2); m.poste(-4.0, 1.8, pi, "haltere", 20, ZS); m.poste(-1.6, 1.9, pi, "haltere", 21, ZS); m.geste("sport_haltere", -2.8, 1.75, pi, "Soulever des haltères", ZS)
    i = m.la(3.6, 6.4, 0, ZS); [i.tube([(u, v, 0), (u, v, 2.3)], .04, "#c8402e", n=6) for u in (-.65, .65) for v in (-.6, .6)]; [i.tube([(-.65, v, 2.3), (.65, v, 2.3)], .04, "#c8402e", n=6) for v in (-.6, .6)]; i.tube([(-1.1, -.45, 1.45), (1.1, -.45, 1.45)], .015, "#dfe2e4", "dore", 6); i.T = i.T @ Matrix.Translation((0, -.45, 0)); [disque(i, s_ * u, 1.45, .23, "#15171a") for s_ in (-1, 1) for u in (.85, .91)]; [m.bloc((3.6 + u - .05, 6.4 + v - .05, 0), (3.6 + u + .05, 6.4 + v + .05, 2.3)) for u in (-.65, .65) for v in (-.6, .6)]; m.poste(3.6, 5.5, 0, "squat", 30, ZS); m.la(6.0, 3.6, pi / 2, ZS); i = m.i; i.boite((-.9, .0, 0), (.9, .5, 2.1), "#26292d"); [i.boite((-.6 + k * .8, .5, .3 + w * .09), (-.2 + k * .8, .56, .37 + w * .09), "#8f9498") for w in range(12) for k in range(2)]; m.dur(-.9, 0, .9, .6, 2.1); cadre(m, -3, 8.84, pi, 1.6, .9, 1.5) if False else affiche_(m, 6.88, 6.8, pi / 2, 2.0, .6, 1.9, "#c8402e", "FORCE"); return m
@piece
def boxe(): # ring et sacs de frappe
    m = salle(14, "#4a2a2a", "#2a2d31", porte=12.7); i = m.la(-2.6, 4.6, 0, 0); i.boite((-3.0, -3.0, ZS), (3.0, 3.0, .6), "#22262b"); i.f([(-3, -3, .605), (3, -3, .605), (3, 3, .605), (-3, 3, .605)], "#d9dde0", "rideau"); i.f([(-.9, -.9, .608), (.9, -.9, .608), (.9, .9, .608), (-.9, .9, .608)], "#c8402e", "rideau"); m.sols.append([-5.6, 1.6, .4, 7.6, .6, .6, 0])
    for u, v, c in ((-2.85, -2.85, "#c8202e"), (2.85, -2.85, "#f4f1ea"), (2.85, 2.85, "#1f4f9c"), (-2.85, 2.85, "#f4f1ea")): i.tube([(u, v, .6), (u, v, 2.0)], .07, c, n=10); m.bloc((-2.6 + u - .1, 4.6 + v - .1, 0), (-2.6 + u + .1, 4.6 + v + .1, 2))
    for w, c in ((1.05, "#f4f1ea"), (1.45, "#c8202e"), (1.85, "#1f4f9c")): [i.tube([a, b], .018, c, n=5) for a, b in (((-2.85, -2.85, w), (2.85, -2.85, w)), ((2.85, 2.85, w), (-2.85, 2.85, w)), ((-2.85, 2.85, w), (-2.85, -2.85, w)))]
    for a, b in (((-5.6, 1.6), (.4, 1.72)), ((-5.6, 7.48), (.4, 7.6)), ((-5.6, 1.6), (-5.48, 7.6))): m.bloc((*a, 0), (*b, 1.9))
    m.i.en(); m.i.boite((.4, 4.0, ZS), (.8, 5.2, .32), "#3a3d40"); m.sols.append([.4, 4.0, .8, 5.2, .32, .32, 0]); m.poste(-3.3, 4.6, -pi / 2, "boxeur", 1, .6); m.poste(-1.9, 4.6, pi / 2, "boxeur", 2, .6)
    for k, (x, y) in enumerate(((3.2, 2.6), (5.2, 2.6), (3.2, 6.6), (5.2, 6.6))): i = m.la(x, y, 0, 0); i.tube([(0, 0, 2.1), (0, 0, HP)], .012, "#8f9498", n=4); i.tube([(0, 0, .85), (0, 0, .9), (0, 0, 2.0), (0, 0, 2.08)], [.12, .18, .18, .1], ("#c8202e", "#22262b")[k % 2], n=16); m.dur(-.18, -.18, .18, .18, 2.1); k in (0, 3) and m.poste(x, y - .75, 0, "boxeur", 5 + k, ZS); k == 1 and m.geste("sport_sac", x, y - .78, 0, "Frapper le sac", ZS)
    return m
@piece
def danse(): # salle de cours collectifs : parquet, miroirs, barres, tapis
    m = salle(14, "#efe6d6", "#b58a5c", "bois", porte=12.7); i = m.i; i.en(); i.f([(-6.885, .6, .2), (-6.885, 8.4, .2), (-6.885, 8.4, 2.6), (-6.885, .6, 2.6)], "#b4c8ce", "granit"); i.tube([(-6.7, .8, 1.0), (-6.7, 8.2, 1.0)], .025, "#9a6a3e", "bois", 7); [i.tube([(-6.88, y, 1.0), (-6.7, y, 1.0)], .015, "#8f9498", n=4) for y in (1, 3, 6, 8)]; m.poste(-5.3, 4.5, -pi / 2, "danse", 50, ZS)
    for a in range(4):
        for b in range(4): x, y = -2.9 + a * 1.9, 1.5 + b * 2.0; i.boite((x - .9, y - .32, ZS), (x + .9, y + .32, ZS + .015), ("#7a5aa0", "#2f8a8f", "#c8742a", "#3f7a5a")[(a + b) % 4]); (a * 3 + b) % 4 < 2 and m.poste(x, y, pi / 2, "danse", a * 4 + b, ZS)
    m.geste("danser", -1.0, 3.5, pi / 2, "Danser", ZS); [i.boule((6.4, 1.0 + k * .75, .38), .33, ("#c8402e", "#2f6a9a", "#3f7a5a")[k], n=14, m=10) for k in range(3)]; m.la(6.86, 6.0, pi / 2, ZS); m.i.boite((-.9, 0, 0), (.9, .4, 1.1), "#26292d"); m.dur(-.9, 0, .9, .4, 1.1); return m
@piece
def vestiaires():
    m = salle(7, "#dfe5e8", "#aab8c0", bas="#3a6a8c", fen=1); [casiers(m, x, 4.6, a, 12, "#3a6a8c") for x, a in ((-3.36, -pi / 2), (3.36, pi / 2))]; i = m.la(0, 4.4, 0, ZS); i.boite((-.25, -2.0, .4), (.25, 2.0, .46), "#8a5f3c", "bois"); [i.boite((-.2, y - .04, 0), (.2, y + .04, .4), "#8f9498") for y in (-1.6, 0, 1.6)]; m.dur(-.25, -2, .25, 2, .46); m.poste(0, 3.4, pi / 2, "visiteur", 3, ZS, .46); evier(m, 0, 8.84, pi, 2.6, haut=False); return m
# ------------------------------------------------------------------ export
def exporter_piece(nom, m):
    def groupe(n, M_, mat): o = M_.objet(n); mt = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); mt.use_nodes = True; o.data.materials[0] = mt; return o
    O = [m.i.objet("q_" + nom)] + ([groupe("q_" + nom + "_v", m.v, "vitrage")] if m.v.F else []); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; len(O) > 1 and bpy.ops.object.join(); glb(os.path.join(KIT, "q_" + nom + ".glb"), [O[0]]); n = sum(len(p.vertices) - 2 for p in O[0].data.polygons)
    r = lambda v: round(v, 2); print("q_%-18s %6d faces, %3d obstacles, %2d places" % (nom, n, len(m.murs), len(m.postes)), flush=True)
    return dict(l=m.W, murs=[[r(a[0]), r(a[2]), r(-a[4]), r(a[3]), r(a[5]), r(-a[1]), a[6]] for a in m.murs], sols=[[r(a[0]), r(-a[3]), r(a[2]), r(-a[1]), r(a[4]), r(a[5]), a[6]] for a in m.sols], lampes=[[r(a[0]), r(a[2]), r(-a[1]), *a[3:]] for a in m.lampes], postes=[[a[0], a[2], -a[1], *a[3:]] for a in m.postes], actions=[[a[0], a[1], a[3], -a[2], *a[4:]] for a in m.actions], ecrans=[[a[0], a[2], -a[1], *a[3:]] for a in m.ecrans])
