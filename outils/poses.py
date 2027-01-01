# Suite de gens.py : toutes les poses des personnages. Angles en degrés, avant = +z du corps d'origine, gauche = +x.
# h hanche (+ devant), g genou plié, c cheville (+ pointe en haut), y jambe tournée vers l'extérieur, b bras levé devant, o bras écarté, e coude plié, a bras levé ramené vers la gauche (+) ou la droite (-), r bras tourné vers l'intérieur, m poignet
# tronc penché devant, pench penché de côté, tourne épaules (+ vers la gauche), bt bassin, roule bassin incliné, tete, regard ; lat et av : bassin déplacé (mètres) ; racine : tout le corps basculé ; vol : pas de contact au sol
def rot(ax, a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
def axe(d, a): a = math.radians(a); d = d / np.linalg.norm(d); K = np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
CLEFS = "hG hD gG gD cG cD yG yD bG bD oG oD aG aD eG eD rG rD mG mD tronc pench tourne bt roule tete regard lat av racine vol".split()
DEBOUT = dict(hG=2, hD=-2, gG=4, gD=4, yG=7, yD=7, bG=1, bD=1, oG=5, oD=5, eG=15, eD=15, rG=18, rD=18, tronc=1)
def pose(**k): return {**{c: 0. for c in CLEFS}, **DEBOUT, **k}
S_ = lambda t, d=0., n=1: math.sin(2 * math.pi * (n * t + d)); C_ = lambda t, d=0., n=1: math.cos(2 * math.pi * (n * t + d))
def courbe(K, harm=5): # cycle lisse passant près des points donnés
    x, y = zip(*K); u = np.arange(128) / 128; f = np.fft.rfft(np.interp(u, x, y)); f[harm + 1:] = 0; v = np.fft.irfft(f, 128); return lambda t: float(np.interp(t % 1, np.r_[u, 1], np.r_[v, v[0]]))
A, ANIM = [], {}
def appuis(p): # les deux pieds au sol : la jambe la plus longue se plie, son pied reste où il est
    R_ = math.radians; h = {k: math.cos(R_(p["h" + k])) + math.cos(R_(p["h" + k] - p["g" + k])) for k in "GD"}; H = min(h.values()); k = "G" if h["G"] > h["D"] else "D"; x = math.sin(R_(p["h" + k])) + math.sin(R_(p["h" + k] - p["g" + k])); r = min(1.999, math.hypot(x, H)); g = 2 * math.acos(r / 2); n = math.degrees(math.atan2(x, H) + g / 2)
    return {**p, "h" + k: n, "g" + k: math.degrees(g)}
POSES_ = ("garde", "gauche", "droit", "crochet", "uppercut", "touche", "touche_g", "touche_d", "touche_c", "parade", "pare", "esquive", "esquive_g", "esquive_d", "repos", "repos_bras", "repos_hanche", "telephone", "ecran", "parle", "explique", "tableau", "caisse", "boit", "trinque", "insulte", "fache")
def cycle(nom, n, f): ANIM[nom] = [len(A), n]; A.extend(pose(**f(i / n)) for i in range(n))
def cles(nom, n, base, *K): # images clés reliées par une courbe sans à-coup ; chaque clé donne ses écarts à la base
    ANIM[nom] = [len(A), n]; P = [pose(**{**base, **k}) for _, k in K]; T = [t for t, _ in K]; h = np.diff(T); out = []
    Y = np.array([[p[c] for c in CLEFS] for p in P]); d = np.diff(Y, axis=0) / h[:, None]; m = np.zeros_like(Y)
    for i in range(1, len(T) - 1): m[i] = np.where(d[i - 1] * d[i] > 0, 2 * d[i - 1] * d[i] / np.where(d[i - 1] + d[i] == 0, 1, d[i - 1] + d[i]), 0)
    for i in range(n):
        t = i / (n - 1); k = max(j for j in range(len(T) - 1) if t >= T[j] - 1e-9); u = (t - T[k]) / h[k]; A.append(dict(zip(CLEFS, (2 * u ** 3 - 3 * u ** 2 + 1) * Y[k] + (u ** 3 - 2 * u ** 2 + u) * h[k] * m[k] + (3 * u ** 2 - 2 * u ** 3) * Y[k + 1] + (u ** 3 - u ** 2) * h[k] * m[k + 1])))
# ------------------------------------------------------------------ marcher et courir (courbes de la marche humaine, 0 : le talon touche)
HAN = courbe([(0, 27), (.1, 23), (.2, 14), (.3, 4), (.4, -5), (.5, -11), (.58, -7), (.7, 12), (.8, 25), (.9, 31), (1, 27)]); GEN = courbe([(0, 4), (.08, 14), (.15, 18), (.3, 8), (.4, 5), (.5, 13), (.6, 36), (.7, 58), (.76, 60), (.86, 36), (.95, 6), (1, 4)]); CHE = courbe([(0, 2), (.07, -5), (.2, 3), (.4, 10), (.48, 7), (.6, -19), (.7, -8), (.8, 1), (.9, 4), (1, 2)])
def marche(t, amp=1., bras=1., hanche=1., buste=0., coude=16, ecart=5, bal=1.): # G part à t=0, D une demi-foulée après
    s = C_(t, -.03); return dict(hG=HAN(t) * amp, hD=HAN(t + .5) * amp, gG=GEN(t), gD=GEN(t + .5), cG=CHE(t), cD=CHE(t + .5), yG=6, yD=6, bG=-2 - 21 * bras * s, bD=-2 + 21 * bras * s, eG=coude + 9 * max(-s, -.3) * bras, eD=coude + 9 * max(s, -.3) * bras, oG=ecart, oD=ecart, rG=24, rD=24, tronc=3 + buste + 1.3 * C_(t, .1, 2), tourne=6.5 * bras * s, bt=-5.5 * hanche * s, roule=4.2 * hanche * S_(t, .03), pench=-1.5 * S_(t), lat=.020 * bal * S_(t, .02), tete=1 + 1.2 * C_(t, .2, 2))
cycle("marche", 24, marche)
cycle("marche_f", 24, lambda t: {**marche(t, .88, .8, 1.9, 0, 20, 8, .8), "yG": 2, "yD": 2, "rG": 10, "rD": 10})
cycle("marche_c", 24, lambda t: {**marche(t, .95, 1.25, 1., -2, 24, 11, 1.7), "pench": -4.5 * S_(t), "yG": 11, "yD": 11, "tete": 2 + 2.5 * C_(t, .15, 2)}) # démarche chaloupée
cycle("marche_p", 24, lambda t: {**marche(t, .86, .25, .8, 0, 70, 9, .7), "bD": 28, "eD": 104, "oD": 24, "rD": 2, "mD": -60, "bG": 2 - 14 * C_(t), "eG": 18}) # un plateau sur la main droite
H2 = courbe([(0, 34), (.1, 24), (.2, 7), (.3, -9), (.38, -14), (.5, 6), (.65, 42), (.78, 52), (.9, 43), (1, 34)]); G2 = courbe([(0, 16), (.1, 34), (.18, 36), (.3, 18), (.36, 16), (.48, 62), (.58, 88), (.68, 84), (.82, 42), (.93, 16), (1, 16)]); C2 = courbe([(0, 4), (.15, 16), (.3, -8), (.38, -24), (.5, -12), (.7, 2), (1, 4)])
def court(t, amp=1., buste=8, coude=86, bras=1.): s = C_(t, -.03); return dict(hG=6 * amp + H2(t) * amp, hD=6 * amp + H2(t + .5) * amp, gG=G2(t) * (.75 + .25 * amp), gD=G2(t + .5) * (.75 + .25 * amp), cG=C2(t), cD=C2(t + .5), yG=3, yD=3, bG=2 - 36 * bras * s, bD=2 + 36 * bras * s, eG=coude + 14 * -s, eD=coude + 14 * s, oG=9, oD=9, rG=34, rD=34, tronc=buste, tourne=11 * bras * s, bt=-9 * s, roule=3.5 * S_(t), lat=.012 * S_(t), tete=-buste * .35 + 1.5 * C_(t, .1, 2))
cycle("trot", 20, lambda t: court(t, .78, 6, 80, .75)); cycle("course", 20, lambda t: court(t, 1.16, 13, 92, 1.35))
# ------------------------------------------------------------------ debout
def souffle(t, **k): s = S_(t); p = dict(hG=4 + .6 * C_(t), hD=-3, gG=9 + 1. * C_(t), gD=3, roule=-3.5 - .6 * C_(t), pench=1.5, lat=-.030 - .006 * C_(t), bG=1 + .8 * s, bD=-1 - .8 * s, eG=17 + s, eD=14 - s, oG=7 + .6 * s, oD=6 + .6 * s, tronc=1.5 + .9 * s, tete=.5 - .8 * s, regard=5 * S_(t, .2), tourne=1.5 * S_(t, .1)); p.update(k); return p
cycle("repos", 24, souffle)
cycle("repos_bras", 20, lambda t: souffle(t, bG=24, bD=30, eG=100, eD=96, rG=84, rD=82, oG=12, oD=12, mG=-10, mD=-10, tronc=-1 + .9 * S_(t), regard=8 * S_(t, .1))) # bras croisés
cycle("repos_hanche", 20, lambda t: souffle(t, bD=-14, oD=42, eD=92, rD=58, mD=30, regard=10 * S_(t))) # main sur la hanche
cycle("telephone", 20, lambda t: souffle(t, bD=42 + 1.5 * S_(t), oD=16, eD=136, rD=22, regard=-8 + 6 * S_(t), pench=-2, bG=2 + 5 * S_(t, .3), eG=22 + 14 * S_(t, .3)))
cycle("ecran", 20, lambda t: souffle(t, bD=30, oD=6, eD=92 + 2 * S_(t, 0, 2), rD=34, bG=26, oG=6, eG=84 + 3 * S_(t, .2, 3), rG=40, tete=24)) # il regarde ou filme avec son téléphone
def gestes(t, **k): a, b = S_(t, .1), S_(t, .35, 2); return souffle(t, **{**dict(bG=24 + 14 * a, eG=74 + 24 * b, oG=14 + 8 * a, rG=12 - 20 * a, mG=-15 * b, bD=20 - 15 * a, eD=62 - 26 * b, oD=12 - 7 * a, rD=10 + 18 * a, mD=15 * b, tronc=3 + 2.5 * b, tete=3 * b, regard=9 * a, tourne=6 * a), **k})
cycle("parle", 32, gestes); cycle("explique", 32, lambda t: gestes(t, bD=62 + 16 * S_(t), oD=30 + 14 * S_(t, .1), eD=34 + 20 * S_(t, .3), tourne=-8 + 10 * S_(t), rD=0))
cycle("tableau", 20, lambda t: dict(hG=8, gG=10, hD=-4, bD=104 + 5 * S_(t), oD=10 + 9 * C_(t), eD=46 + 9 * S_(t, .2), rD=20, mD=14 * S_(t, 0, 3), bG=6, eG=52, rG=40, tronc=4, tete=-8, tourne=8, lat=.03 * C_(t)))
cycle("caisse", 16, lambda t: souffle(t, bG=26 + 3 * S_(t, 0, 3), bD=26 + 3 * S_(t, .3, 3), eG=72 + 4 * S_(t, .1, 3), eD=72 + 4 * S_(t, .6, 2), rG=26, rD=26, tete=16 - 12 * max(0, S_(t)), tronc=6))
cycle("applaudit", 12, lambda t: dict(bG=44, bD=44, eG=82, eD=82, oG=8 + 11 * abs(S_(t)), oD=8 + 11 * abs(S_(t)), rG=46 - 26 * abs(S_(t)), rD=46 - 26 * abs(S_(t)), tronc=2 + 2 * C_(t, 0, 2), tete=-3, hG=3, gG=6))
cycle("encourage", 16, lambda t: dict(bG=150 + 14 * S_(t), bD=146 - 14 * S_(t), oG=16, oD=18, eG=42 - 28 * S_(t), eD=46 + 28 * S_(t), rG=0, rD=0, tronc=3 + 4 * S_(t, 0, 2), tete=-8, gG=12 + 9 * S_(t, 0, 2), gD=12 + 9 * S_(t, 0, 2), hG=8 + 5 * S_(t, 0, 2), hD=6 + 5 * S_(t, 0, 2)))
cycle("salue", 20, lambda t: souffle(t, bD=132, oD=34, eD=52 + 16 * S_(t, 0, 2), rD=-20 + 18 * S_(t, 0, 2), tete=-3))
def verre(t): return float(np.interp(t, (0, .28, .42, .60, .78, 1), (0, 0, 1, 1, 0, 0)))
def lisse(x): return x * x * (3 - 2 * x)
cycle("boit", 32, lambda t: (lambda u: souffle(t, bD=26 + 34 * u, eD=92 + 42 * u, oD=10 + 14 * u, rD=22 + 14 * u, mD=-18 * u, tete=-14 * u, regard=8 * S_(t) * (1 - u), bG=3, eG=22))(lisse(verre(t))))
cles("trinque", 16, {**DEBOUT, "bD": 26, "eD": 92, "rD": 22}, (0, {}), (.4, dict(bD=74, eD=44, oD=6, rD=6, tronc=7)), (.55, dict(bD=78, eD=38, oD=6, rD=6, tronc=8)), (1, {}))
# ------------------------------------------------------------------ danses (une mesure de 4 temps)
def rebond(t, n=4, a=12): u = .5 - .5 * C_(t, 0, n); return dict(gG=10 + a * u, gD=10 + a * u, hG=6 + a * .55 * u, hD=6 + a * .55 * u)
cycle("danse_1", 32, lambda t: {**rebond(t), "roule": 9 * S_(t, 0, 2), "bt": 9 * S_(t, .25, 2), "lat": .05 * S_(t, 0, 2), "pench": -4 * S_(t, 0, 2), "tourne": -10 * S_(t, .25, 2), "bG": 42 + 16 * S_(t, 0, 2), "bD": 42 - 16 * S_(t, 0, 2), "eG": 82 + 12 * C_(t, 0, 4), "eD": 82 + 12 * C_(t, 0, 4), "oG": 22, "oD": 22, "rG": 24, "rD": 24, "tronc": 7 + 3 * C_(t, 0, 4), "tete": 5 * C_(t, .1, 4)}) # épaules et bassin
cycle("danse_2", 32, lambda t: {**rebond(t, 4, 9), "hG": 8 + 22 * max(0, S_(t)), "gG": 14 + 42 * max(0, S_(t)), "hD": 8 + 22 * max(0, -S_(t)), "gD": 14 + 42 * max(0, -S_(t)), "roule": -5 * S_(t), "lat": -.07 * S_(t), "bG": 130 + 22 * S_(t, 0, 2), "bD": 126 - 22 * S_(t, 0, 2), "oG": 26, "oD": 28, "eG": 58, "eD": 62, "rG": 5, "rD": 5, "tronc": 2, "tete": -5 + 5 * C_(t, 0, 4), "tourne": 12 * S_(t)}) # bras en l'air, pas de côté
cycle("danse_3", 32, lambda t: {**rebond(t, 4, 16), "gG": 34 + 12 * C_(t, 0, 4), "gD": 34 + 12 * C_(t, .5, 4), "hG": 30 + 6 * C_(t, 0, 4), "hD": 30 + 6 * C_(t, .5, 4), "yG": 22, "yD": 22, "tronc": 30 + 5 * S_(t, 0, 4), "tete": -22, "bt": 7 * S_(t, 0, 4), "roule": 6 * S_(t, .1, 4), "bG": 20 + 18 * S_(t, 0, 2), "bD": 20 - 18 * S_(t, 0, 2), "oG": 40, "oD": 40, "eG": 66, "eD": 66, "rG": 10, "rD": 10}) # penché, genoux pliés, épaules qui roulent
cycle("danse_4", 32, lambda t: {**rebond(t, 2, 8), "roule": 11 * S_(t, 0, 1), "bt": 12 * C_(t), "lat": .06 * S_(t), "pench": -6 * S_(t), "tourne": -8 * C_(t), "bG": 74 + 20 * S_(t, .2), "bD": 74 - 20 * S_(t, .2), "oG": 36 + 10 * C_(t), "oD": 36 - 10 * C_(t), "eG": 76 + 16 * S_(t), "eD": 76 - 16 * S_(t), "rG": 12, "rD": 12, "mG": 24 * S_(t, 0, 2), "mD": -24 * S_(t, 0, 2), "tete": 2, "regard": 10 * S_(t)}) # lente, bassin qui tourne
# ------------------------------------------------------------------ assis sur une chaise
SIEGE = dict(hG=84, hD=86, gG=86, gD=90, yG=8, yD=8, cG=0, cD=2, bG=22, bD=20, eG=52, eD=56, oG=8, oD=8, rG=22, rD=22, tronc=-3, tete=2)
def assis(t, **k): s = S_(t); return {**SIEGE, "tronc": -3 + .9 * s, "tete": 2 - .7 * s, "regard": 9 * S_(t, .2), **k}
cycle("assis", 24, assis)
cycle("assis_parle", 32, lambda t: assis(t, tronc=5 + 3 * S_(t, .3), bG=34 + 14 * S_(t, .1), eG=78 + 20 * S_(t, .3, 2), oG=14 + 6 * S_(t), rG=14 - 14 * S_(t), bD=28 - 10 * S_(t, .2), eD=70, mG=18 * S_(t, 0, 2), regard=16 * S_(t, .6), tete=3 * S_(t, .1, 2)))
def bouchee(t): return float(np.interp(t % 1, (0, .18, .40, .55, .80, 1), (0, 0, 1, 1, 0, 0)))
cycle("assis_mange", 32, lambda t: (lambda u: assis(t, tronc=10 + 4 * u, bD=36 + 20 * u, eD=66 + 66 * u, oD=10 + 12 * u, rD=24 + 16 * u, mD=-14 * u, bG=36, eG=68, rG=34, tete=14 - 8 * u, regard=4 * S_(t)))(lisse(bouchee(t))))
cycle("assis_boit", 32, lambda t: (lambda u: assis(t, tronc=2 - 4 * u, bD=36 + 26 * u, eD=62 + 72 * u, oD=10 + 12 * u, rD=22 + 14 * u, mD=-16 * u, bG=30, eG=62, rG=30, tete=2 - 16 * u))(lisse(verre(t))))
cycle("assis_tape", 16, lambda t: assis(t, tronc=4, bG=34 + 2 * S_(t, 0, 3), bD=34 + 2 * S_(t, .4, 2), eG=66 + 4 * S_(t, .2, 4), eD=66 + 4 * S_(t, .7, 3), rG=22, rD=22, oG=7, oD=7, tete=6, regard=5 * S_(t)))
cycle("assis_ecrit", 24, lambda t: assis(t, tronc=17, bD=40 + 1.5 * S_(t, 0, 4), eD=74 + 3 * S_(t, .2, 5), rD=34 + 5 * C_(t), oD=14, bG=42, eG=84, rG=46, tete=20 - 16 * max(0, S_(t, .1) - .6) * 2.4))
cycle("assis_main", 20, lambda t: assis(t, tronc=3, bD=162 + 5 * S_(t, 0, 2), oD=8, eD=16 + 6 * S_(t, 0, 2), rD=0, pench=-5, tete=-6, bG=40, eG=84, rG=46)) # le doigt levé
cycle("assis_rit", 20, lambda t: assis(t, tronc=-8 + 7 * S_(t) + 2 * S_(t, 0, 5), tete=-12 + 8 * S_(t) + 2 * S_(t, .2, 5), bG=30, eG=70, rG=40, bD=34 + 8 * S_(t), eD=80, rD=30))
cycle("assis_applaudit", 12, lambda t: assis(t, tronc=3, bG=44, bD=44, eG=82, eD=82, oG=8 + 11 * abs(S_(t)), oD=8 + 11 * abs(S_(t)), rG=46 - 26 * abs(S_(t)), rD=46 - 26 * abs(S_(t)), tete=-3))
cles("s_assied", 16, DEBOUT, (0, {}), (.45, dict(hG=62, hD=62, gG=66, gD=70, tronc=34, tete=-14, bG=24, bD=24, av=-.14)), (1, {**SIEGE, "av": -.0}))
# ------------------------------------------------------------------ colère et bagarre. Garde : pied et poing gauches devant.
cycle("fache", 16, lambda t: dict(hG=8, gG=8, hD=-8, gD=8, bD=78 + 14 * S_(t, 0, 2), eD=52 + 22 * S_(t, .1, 2), oD=18, rD=6, bG=-16, oG=40, eG=90, rG=56, tronc=8 + 3 * S_(t, 0, 2), tete=-5 + 3 * S_(t, .1, 2), tourne=14 + 5 * S_(t, 0, 2), bt=5))
GARDE = dict(hG=31, gG=27, cG=-2, hD=-12, gD=25, cD=-12, yG=-4, yD=30, bt=-22, tourne=-32, tronc=11, tete=3, bG=56, eG=106, oG=8, aG=22, rG=20, bD=42, eD=128, oD=6, aD=12, rD=22)
def garde(t): u = .5 - .5 * C_(t, 0, 2); return {**GARDE, "gG": 27 + 7 * u, "gD": 25 + 7 * u, "hG": 31 + 3.5 * u, "hD": -12 + 2 * u, "bG": 50 + 4 * S_(t, .1), "bD": 38 - 3 * S_(t, .15), "eG": 112 - 5 * S_(t, .1), "tronc": 11 + 1.5 * u, "lat": .012 * S_(t), "pench": 2 * S_(t), "tourne": -32 + 3 * S_(t, .2)}
cycle("garde", 20, garde)
cycle("garde_pas", 16, lambda t: {**garde(t), "hG": 31 + 13 * S_(t), "gG": 30 + 14 * max(0, C_(t)), "hD": -12 + 13 * S_(t, .06), "gD": 27 + 16 * max(0, -C_(t))}) # petits pas chassés
GAU = dict(bG=88, eG=5, oG=0, aG=46, rG=24, tourne=-48, bt=-32, tronc=15, hG=40, gG=32, hD=-18, gD=14, cD=-20, bD=46, eD=134)
cles("gauche", 14, GARDE, (0, {}), (.14, dict(eG=118, tourne=-26, bG=50)), (.34, GAU), (.46, {**GAU, "eG": 9}), (1, {}))
DRO = dict(bD=89, eD=4, oD=0, aD=-34, rD=24, tourne=38, bt=24, tronc=17, hG=40, gG=40, hD=-26, gD=16, cD=-28, yD=8, bG=50, eG=128, rG=30, aG=-10, pench=5)
cles("droit", 16, GARDE, (0, {}), (.16, dict(tourne=-44, bD=32, eD=134, bt=-26, gD=34)), (.38, DRO), (.50, {**DRO, "eD": 8}), (1, {}))
CRO = dict(bG=82, oG=0, eG=86, aG=70, rG=86, tourne=-46, bt=-36, pench=6, tronc=13, hG=33, yG=-26, cG=-16, hD=-10, bD=46, eD=136)
cles("crochet", 16, GARDE, (0, {}), (.20, dict(tourne=0, bt=-4, pench=-9, bG=52, oG=30, aG=50, eG=92, rG=50, gG=40)), (.42, CRO), (.54, {**CRO, "tourne": -66, "bt": -48, "aG": 72, "eG": 94}), (1, {}))
UPP = dict(bD=72, eD=104, oD=2, aD=-26, rD=10, tourne=34, bt=24, tronc=-5, tete=-8, gG=12, gD=8, hG=18, hD=-20, cD=-30, yD=8, bG=52, eG=126)
cles("uppercut", 18, GARDE, (0, {}), (.26, dict(tourne=-50, pench=10, tronc=22, bD=6, eD=84, oD=10, rD=8, gG=48, gD=50, hG=48, hD=10)), (.46, UPP), (.58, {**UPP, "bD": 84, "tourne": 38}), (1, {}))
cles("pied", 18, GARDE, (0, {}), (.24, dict(hD=84, gD=116, cD=8, hG=8, gG=18, tronc=2, bt=4, yD=4, tourne=-10)), (.42, dict(hD=98, gD=8, cD=14, hG=-6, gG=14, tronc=-22, bt=16, yD=0, tourne=6, bG=36, bD=10, eD=84, tete=12)), (.52, dict(hD=96, gD=14, cD=14, hG=-6, gG=14, tronc=-20, bt=16, yD=0, tourne=6, bG=36, bD=10, eD=84, tete=12)), (.72, dict(hD=70, gD=96, hG=6, gG=18, tronc=0, yD=6)), (1, {}))
cles("circulaire", 20, GARDE, (0, {}), (.24, dict(hD=52, gD=112, yD=46, hG=4, gG=16, yG=30, bt=10, tourne=-28, pench=16, tronc=2)), (.44, dict(hD=92, gD=14, cD=-26, yD=-58, hG=-2, gG=10, yG=72, bt=70, tourne=30, pench=34, tronc=-12, bD=-28, eD=40, oD=30, bG=54, eG=124)), (.54, dict(hD=90, gD=22, cD=-26, yD=-70, hG=-2, gG=12, yG=80, bt=82, tourne=44, pench=32, tronc=-10, bD=-30, eD=44, oD=30, bG=54, eG=124)), (.76, dict(hD=60, gD=88, yD=-10, bt=36, tourne=10, pench=12, yG=40)), (1, {}))
cles("genou", 16, GARDE, (0, {}), (.22, dict(bG=84, bD=80, eG=42, eD=46, oG=12, oD=12, tronc=8)), (.46, dict(hD=104, gD=122, cD=-20, hG=-8, gG=8, bG=34, bD=32, eG=84, eD=84, tronc=-2, bt=14, tourne=0, yD=0, tete=8)), (.58, dict(hD=102, gD=120, cD=-20, hG=-8, gG=8, bG=34, bD=32, eG=84, eD=84, tronc=-2, bt=14, tourne=0, yD=0, tete=8)), (1, {}))
cles("touche", 14, GARDE, (0, {}), (.20, dict(tete=-34, tronc=-17, bG=26, bD=18, eG=74, eD=80, oG=24, oD=26, hG=10, gG=30, hD=-22, gD=10)), (.5, dict(tete=-10, tronc=-4, bG=36, bD=26, eG=92, eD=100, oG=16, oD=18, hG=16, hD=-18)), (1, {})) # tête rejetée en arrière
cles("touche_g", 14, GARDE, (0, {}), (.20, dict(regard=-52, pench=14, tourne=-62, tronc=2, tete=-8, bG=28, eG=84, oG=24, bD=24, eD=90, oD=24, gG=34, gD=34)), (.5, dict(regard=-20, pench=6, tourne=-46, gG=32)), (1, {}))
cles("touche_d", 14, GARDE, (0, {}), (.20, dict(regard=52, pench=-14, tourne=22, bt=4, tronc=2, tete=-8, bG=28, eG=84, oG=24, bD=24, eD=90, oD=24, gG=34, gD=34)), (.5, dict(regard=20, pench=-6, tourne=-8, gG=32)), (1, {}))
cles("touche_c", 16, GARDE, (0, {}), (.24, dict(tronc=46, tete=12, tourne=-10, bG=30, eG=104, rG=60, bD=26, eD=108, rD=62, hG=46, gG=44, hD=12, gD=42, av=-.06)), (.6, dict(tronc=34, tete=0, bG=34, eG=104, rG=50, bD=28, eD=110, rD=52, hG=42, gG=38, hD=4, gD=36)), (1, {})) # plié par un coup au ventre
cles("parade", 10, GARDE, (0, dict(bG=74, bD=70, eG=134, eD=138, rG=18, rD=18, oG=2, oD=2, tronc=19, tete=12, gG=36, gD=34, hG=40)), (.5, dict(bG=76, bD=72, eG=134, eD=138, rG=18, rD=18, oG=2, oD=2, tronc=20, tete=12, gG=38, gD=36, hG=41)), (1, dict(bG=74, bD=70, eG=134, eD=138, rG=18, rD=18, oG=2, oD=2, tronc=19, tete=12, gG=36, gD=34, hG=40)))
cles("pare", 10, GARDE, (0, dict(bG=74, bD=70, eG=134, eD=138, rG=18, rD=18, tronc=19, tete=12, gG=36, gD=34, hG=40)), (.3, dict(bG=66, bD=62, eG=140, eD=142, rG=22, rD=22, tronc=6, tete=16, gG=44, gD=30, hG=34, hD=-20, av=-.05)), (1, dict(bG=74, bD=70, eG=134, eD=138, rG=18, rD=18, tronc=19, tete=12, gG=36, gD=34, hG=40)))
cles("esquive", 16, GARDE, (0, {}), (.3, dict(tronc=-20, tete=8, hG=14, gG=12, hD=-4, gD=48, av=-.10, bG=56, eG=118)), (.55, dict(tronc=-16, tete=8, hG=16, gG=14, hD=-4, gD=46, av=-.08)), (1, {})) # buste en arrière
cles("esquive_g", 16, GARDE, (0, {}), (.30, dict(pench=-30, roule=8, lat=.13, tronc=24, gG=62, gD=44, hG=62, hD=14, tourne=-4)), (.55, dict(pench=-16, lat=.10, tronc=34, gG=64, gD=54, hG=64, hD=22, tourne=10)), (1, {}))
cles("esquive_d", 16, GARDE, (0, {}), (.30, dict(pench=30, roule=-8, lat=-.13, tronc=24, gG=50, gD=62, hG=54, hD=24, tourne=-54)), (.55, dict(pench=16, lat=-.10, tronc=34, gG=54, gD=66, hG=56, hD=28, tourne=-58)), (1, {}))
COUCHE = dict(hG=6, hD=24, gG=10, gD=44, yG=20, yD=28, bG=-4, bD=10, oG=42, oD=52, eG=26, eD=52, rG=0, rD=-10, tete=-6, regard=24, racine=-88, tronc=2, av=-.42)
cles("chute", 26, GARDE, (0, {}), (.16, dict(tete=-32, tronc=-18, bG=44, bD=40, oG=34, oD=36, eG=58, eD=60, hG=14, hD=-16, gG=30, gD=34, racine=-10, av=-.05)), (.40, dict(racine=-36, tronc=14, tete=6, hG=62, hD=48, gG=70, gD=78, bG=-22, bD=-18, oG=48, oD=50, eG=36, eD=34, av=-.26, tourne=-8, bt=-4)), (.62, {**COUCHE, "racine": -66, "tronc": 18, "tete": 16, "hG": 44, "hD": 48, "gG": 40, "gD": 62, "bG": 20, "bD": 26}), (.76, {**COUCHE, "tete": -2, "hG": 16, "hD": 32, "bG": 8, "bD": 20}), (1, COUCHE)) # il titube, tombe assis, puis s'étale
cles("leve", 30, DEBOUT, (0, COUCHE), (.16, {**COUCHE, "tete": 20, "tronc": 14, "gD": 76, "hD": 46, "eD": 84, "regard": 6}), (.38, dict(hG=74, hD=92, gG=52, gD=92, bG=-34, bD=-30, oG=20, oD=18, eG=10, eD=14, tronc=26, tete=6, racine=-12, av=-.34)), (.62, dict(hG=112, hD=58, gG=118, gD=104, cD=-26, bG=52, bD=10, eG=34, eD=30, tronc=38, tete=-14, racine=6, av=-.14)), (.82, dict(hG=62, hD=20, gG=58, gD=42, tronc=32, tete=-8, bG=44, eG=40, bD=12, av=-.03)), (1, {}))
cycle("vol", 16, lambda t: dict(hG=35 + 30 * S_(t), hD=20 + 35 * S_(t, .32), gG=45 + 25 * S_(t, .16), gD=50 + 30 * S_(t, .48), bG=60 + 50 * S_(t, .1), bD=70 + 50 * S_(t, .4), eG=35, eD=45, oG=55, oD=60, rG=0, rD=0, tronc=14 + 10 * S_(t), tete=10 * S_(t, .16), vol=1))
cycle("porte", 12, lambda t: dict(hG=24, hD=-12, gG=22 - 7 * S_(t), gD=12 + 8 * S_(t), bG=38 + 8 * S_(t), bD=44 + 9 * S_(t), eG=62 - 28 * S_(t), eD=58 - 30 * S_(t), oG=8, oD=8, rG=12, rD=12, tronc=9 - 14 * S_(t), tete=-4 + 4 * S_(t)))
# ------------------------------------------------------------------ sport et hôpital
cycle("tapis", 20, lambda t: {**court(t, .86, 7, 84, .9), "bt": 0})
cycle("velo", 20, lambda t: {**SIEGE, "hG": 66 + 23 * S_(t), "gG": 76 + 30 * S_(t, .22), "hD": 66 - 23 * S_(t), "gD": 76 - 30 * S_(t, .22), "tronc": 22, "tete": -12, "bG": 62, "bD": 62, "eG": 20, "eD": 20, "rG": 40, "rD": 40, "oG": 4, "oD": 4, "pench": 1.5 * S_(t)})
cycle("banc", 24, lambda t: (lambda u: dict(racine=-88, hG=-4, hD=-4, gG=84, gD=84, yG=16, yD=16, bG=88 - 34 * u, bD=88 - 34 * u, oG=20 + 42 * u, oD=20 + 42 * u, eG=8 + 88 * u, eD=8 + 88 * u, rG=0, rD=0, tete=4, av=-.42))(.5 - .5 * C_(t)))
cycle("curl", 24, lambda t: (lambda u, v: souffle(t, bG=2 + 8 * u, bD=2 + 8 * v, eG=14 + 118 * u, eD=14 + 118 * v, rG=8, rD=8, oG=8, oD=8, tronc=-2 * u))(lisse(.5 - .5 * C_(t)), lisse(.5 + .5 * C_(t))))
cycle("squat", 24, lambda t: (lambda u: dict(hG=6 + 84 * u, hD=6 + 84 * u, gG=8 + 96 * u, gD=8 + 96 * u, cG=-22 * u, cD=-22 * u, yG=20, yD=20, tronc=4 + 30 * u, tete=-14 * u, bG=-14, bD=-14, oG=48, oD=48, eG=124, eD=124, rG=-60, rD=-60))(lisse(.5 - .5 * C_(t))))
def frappe_(t): a, b = max(0, S_(t)) ** 3, max(0, -S_(t)) ** 3; return {**GARDE, "gG": 27 + 6 * C_(t, 0, 2), "gD": 25 + 6 * C_(t, 0, 2), "tourne": -32 - 14 * a + 46 * b, "bG": 56 + 32 * a, "eG": 106 - 94 * a, "bD": 42 + 46 * b, "eD": 128 - 116 * b, "oG": 8, "oD": 8 - 4 * b}
cycle("boxe", 24, frappe_)
cycle("couche", 24, lambda t: dict(racine=-90, hG=3, hD=3, gG=6, gD=5, yG=9, yD=11, bG=6 + 1.2 * S_(t), bD=6 + 1.2 * S_(t), oG=12, oD=13, eG=22, eD=24, rG=10, rD=10, tete=8, regard=7 * S_(t), tronc=1.5 + .9 * S_(t), av=-.42)) # allongé sur un lit
cycle("insulte", 20, lambda t: dict(hG=6, hD=-5, gG=5, gD=6, bG=52 + 24 * S_(t), bD=58 - 24 * S_(t), eG=62 + 24 * S_(t, 0, 2), eD=60 - 24 * S_(t, 0, 2), oG=26 + 12 * S_(t), oD=28 - 12 * S_(t), rG=0, rD=0, mG=-20 * S_(t, 0, 2), mD=20 * S_(t, 0, 2), tronc=8 + 5 * S_(t, 0, 2), tete=-5 + 6 * S_(t, .1, 2), tourne=9 * S_(t), pench=3 * S_(t)))

# ------------------------------------------------------------------ dans l'eau : le corps est tenu par l'eau, pas par le sol
def brasse_(t): # glisse, tirage, ramené des bras et des genoux, coup de ciseau
    f = lambda *K: float(np.interp(t, *zip(*K))); u = lambda *K: lisse(min(1, max(0, f(*K)))); ti, ra, ci = u((0, 0), (.15, 0), (.42, 1), (.58, 1), (.80, 0), (1, 0)), u((0, 0), (.32, 0), (.52, 1), (.60, 1), (.82, 0), (1, 0)), u((0, 0), (.36, 0), (.62, 1), (.68, 1), (.88, 0), (1, 0))
    return dict(racine=67 - 12 * ra, tete=-34 - 8 * ra, tronc=-4 - 6 * ra, bG=168 - 78 * ti, bD=168 - 78 * ti, oG=4 + 38 * ti * (1 - ra), oD=4 + 38 * ti * (1 - ra), eG=6 + 92 * ra, eD=6 + 92 * ra, rG=20 + 40 * ra, rD=20 + 40 * ra, hG=4 + 62 * ci, hD=4 + 62 * ci, gG=6 + 104 * ci, gD=6 + 104 * ci, yG=6 + 42 * ci, yD=6 + 42 * ci, cG=-34 + 52 * ci, cD=-34 + 52 * ci, vol=1)
cycle("nage", 28, brasse_)
def bras_crawl(t): # entrée loin devant, traction sous l'eau, retour coude haut
    b = float(np.interp(t % 1, (0, .12, .30, .48, .62, .80, 1), (172, 160, 92, 8, -62, -128, -188))); r = math.exp(-((t % 1 - .74) / .14) ** 2); q = math.exp(-((t % 1 - .30) / .13) ** 2); return b, 8 + 92 * r + 62 * q, 6 + 34 * r
def crawl_(t): (g, eg, og), (d, ed, od) = bras_crawl(t), bras_crawl(t + .5); k = S_(t, .05); return dict(racine=77, bt=20 * k, tourne=30 * k, tete=-22, regard=34 * max(0, S_(t, .30)), tronc=-3, bG=g, bD=d, eG=eg, eD=ed, oG=og, oD=od, rG=12, rD=12, hG=4 + 15 * S_(t, 0, 3), hD=4 - 15 * S_(t, 0, 3), gG=12 + 9 * S_(t, .2, 3), gD=12 - 9 * S_(t, .2, 3), cG=-38, cD=-38, yG=2, yD=2, vol=1)
cycle("crawl", 32, crawl_)
cycle("flotte", 28, lambda t: dict(racine=9 + 2 * S_(t), tete=-7, tronc=3, bG=52 + 9 * S_(t, 0, 2), bD=52 + 9 * S_(t, .1, 2), oG=46 + 26 * S_(t, 0, 2), oD=46 + 26 * S_(t, .5, 2), eG=44 + 16 * C_(t, 0, 2), eD=44 + 16 * C_(t, .5, 2), rG=26 + 26 * C_(t, 0, 2), rD=26 + 26 * C_(t, .5, 2), hG=38 + 24 * S_(t), hD=38 - 24 * S_(t), gG=58 + 34 * S_(t, .22), gD=58 - 34 * S_(t, .22), yG=20, yD=20, cG=-16, cD=-16, regard=8 * S_(t, .1), vol=1))

for n_ in POSES_:
    for i in range(ANIM[n_][0], sum(ANIM[n_])): A[i] = appuis(A[i])
def matrices(p, J): # une matrice 4x4 par os
    R = [np.eye(3)] * 16; x = lambda a: rot("x", a); y = lambda a: rot("y", a); z = lambda a: rot("z", a); tw = p["tourne"] - p["bt"]
    R[0] = x(p["racine"]) @ y(p["bt"]) @ z(p["roule"]); R[1] = y(tw * .45) @ x(p["tronc"] * .45) @ z(-p["roule"] * .6 - p["pench"] * .5); R[2] = y(tw * .55) @ x(p["tronc"] * .55) @ z(-p["roule"] * .4 - p["pench"] * .5); R[3] = y(p["regard"] - p["tourne"] * .9) @ x(p["tete"] - p["tronc"] * .55) @ z(p["pench"] * .6)
    for c, k in ((0, "G"), (1, "D")):
        s = 1 if c == 0 else -1; d = J[6 + c] - J[4 + c]; a0 = math.degrees(math.atan2(abs(d[0]), -d[1])) - 3; av = lambda q: math.degrees(math.atan2(q[2], math.hypot(q[0], q[1]))); u0, f0 = av(d), av(J[8 + c] - J[6 + c]); lat = np.array([1, 0, 0]) @ z(s * a0).T
        R[4 + c] = y(p["a" + k]) @ z(s * p["o" + k]) @ x(-p["b" + k] + u0) @ z(-s * a0) @ axe(d, s * p["r" + k]); R[6 + c] = axe(lat, -p["e" + k] + f0 - u0); R[8 + c] = axe(lat, -p["m" + k])
        dj = J[14 + c] - J[10 + c]; R[10 + c] = y(-p["bt"] + s * p["y" + k]) @ x(-p["h" + k]) @ z(-s * (math.degrees(math.atan2(abs(dj[0]), -dj[1])) - 1.5)); R[12 + c] = x(p["g" + k]); R[14 + c] = x(-p["c" + k])
    M = []
    for i in range(16): L = np.eye(4); L[:3, :3] = R[i]; L[:3, 3] = J[i] - R[i] @ J[i]; M.append(L if PARENT[i] < 0 else M[PARENT[i]] @ L)
    return np.array(M)
def poses(J, V, W, J0=None, B=None): # J0 et B : squelette d'origine et pose de repos où le corps a été modelé
    J0 = J if J0 is None else J0; Bi = np.linalg.inv(B) if B is not None else np.tile(np.eye(4), (16, 1, 1)); out, W = [], np.asarray(W); V1 = np.c_[V, np.ones(len(V))]; jambe = np.linalg.norm(J[14] - J[10])
    for p in A:
        M = matrices(p, J0) @ Bi; T = np.eye(4); T[0, 3] = p["lat"]; T[2, 3] = p["av"]
        if p["vol"] < .5: T[1, 3] = -np.einsum("nb,bj,nj->n", W, M[:, 1], V1).min()
        S = np.diag([-1., 1, -1, 1]); out.append([(S @ T @ m @ S)[:3] for m in M]) # demi-tour : l'avant du jeu est -z
    O = np.array(out); pas = {}
    for nom in ("marche", "marche_f", "marche_c", "marche_p", "trot", "course"): # longueur d'une foulée : ce que recule le pied posé
        d, n = ANIM[nom]; f = [np.array([(O[d + i, 14 + c] @ np.append(np.diag([-1, 1, -1]) @ J[14 + c], 1)) for i in range(n)]) for c in (0, 1)]; l = 0
        for i in range(n): j = (i + 1) % n; c = 0 if f[0][i][1] + f[0][j][1] < f[1][i][1] + f[1][j][1] else 1; l += f[c][j][2] - f[c][i][2]
        pas[nom] = round(float(l) * (1.0 if "marche" in nom else 1.32), 3)
    return O, pas # poses, os, 3, 4
