# Suite de lome.py (lue par lui) : véhicules, passants, objets, plantes, anciens modèles du kit repris avec une seule matière
def rond(m, c, r, l, n=14, jante="#8d9196"): # roue couchée sur x
    x, y, z = c; s = 1 if x > 0 else -1; m.tube([(x - l / 2, y, z), (x + l / 2, y, z)], r, "#141415", n=n); m.tube([(x + s * (l / 2 - .02), y, z), (x + s * (l / 2 + .012), y, z)], r * .62, jante, n=n)
def auto(st, w, piliers=(), roues=(), rr=.31, toit=None, bas="#17181a", c="peint", ext=.06): # carrosserie en tranches (y, bas, ceinture, toit, resserrement) de l'arrière vers l'avant
    m = M(); S = []; P = (1, 1, 1, 1)
    for y, zb, ce, zt, k in st:
        W = w / 2 * k; cab = zt - ce > .2; wt = W * (.80 if cab else .93); S.append((y, cab, [(W * .90, zb), (W, zb + .16), (W * 1.005, (zb + ce) / 2 + .08), (W * .965, ce), (wt, zt - (.07 if cab else .015)), (wt * .86, zt), (0, zt + (.02 if cab else .012))]))
    for i in range(len(S) - 1):
        ya, ca, A = S[i]; yb, cb, B = S[i + 1]; n = ca + cb
        for j in range(6):
            v = (n == 2 and j == 3 and i not in piliers) or (n == 1 and j >= 3); mat = "vitre" if v else c; col = "#10161a" if v else (toit if toit and n == 2 and j >= 4 else P); mat = "uni" if (toit and col == toit) else mat
            if j == 0: mat, col = "uni", bas
            for s in (1, -1): q = [(s * A[j][0], ya, A[j][1]), (s * A[j + 1][0], ya, A[j + 1][1]), (s * B[j + 1][0], yb, B[j + 1][1]), (s * B[j][0], yb, B[j][1])]; m.f(q[::-1] if s > 0 else q, col, mat, lisse=False)
    for (y, _, A), s in ((S[0], 1), (S[-1], -1)): q = [(x, y, z) for x, z in A] + [(-x, y, z) for x, z in A[-2::-1]]; m.f(q[::s], P, c)
    m.boite((-w * .44, S[0][0] + .1, .16), (w * .44, S[-1][0] - .1, st[0][1] + .1), "#101011")
    for y in roues:
        for s in (-1, 1): m.tube([(s * (w / 2 - .16), y, rr), (s * (w / 2 + .006), y, rr)], rr * 1.2, "#0c0c0d", n=16); rond(m, (s * (w / 2 - .06), y, rr), rr, .19)
    return m
def nez(m, y, w, z, s, k="phare", l=.30, h=.14): # feux de chaque côté, plaque au milieu
    for q in (-1, 1): m.boite((q * w * .38 - l / 2, min(y, y + s * .03), z), (q * w * .38 + l / 2, max(y, y + s * .03), z + h), "#f4f2ea" if k == "phare" else "#b3161a", k)
def plaque(m, y, z, s, c="#e8b41c"): m.boite((-.24, min(y, y + s * .045), z), (.24, max(y, y + s * .045), z + .12), c); [m.boite((-.18 + i * .065, min(y, y + s * .05), z + .03), (-.145 + i * .065, max(y, y + s * .05), z + .09), "#141414") for i in range(6)]
@lieu
def v_berline(): # vieille berline japonaise, la voiture la plus courante
    m = auto([(-2.12, .30, .92, .93, .93), (-2.02, .22, .98, .99, .98), (-1.42, .20, .98, 1.0, 1), (-.92, .20, .95, 1.40, 1), (-.85, .20, .95, 1.41, 1), (.05, .20, .94, 1.42, 1), (.13, .20, .94, 1.42, 1), (.42, .20, .94, 1.39, 1), (1.12, .20, .93, .94, 1), (1.95, .22, .83, .84, .95), (2.12, .30, .72, .73, .88)], 1.68, (3, 5), (-1.28, 1.32)); nez(m, 2.10, 1.68, .58, 1); nez(m, -2.10, 1.68, .70, -1, "stop"); plaque(m, 2.12, .40, 1); plaque(m, -2.12, .58, -1); m.boite((-.5, 2.08, .58), (.5, 2.125, .70), "#1a1a1b"); [m.boite((q * .84 - .08, .72, .92), (q * .84 + .08, .88, 1.05), (1, 1, 1, 1), "peint") for q in (-1.08, 1.08)]; return m
def v_taxi_(toit): m = auto([(-2.12, .30, .92, .93, .93), (-2.02, .22, .98, .99, .98), (-1.42, .20, .98, 1.0, 1), (-.92, .20, .95, 1.40, 1), (-.85, .20, .95, 1.41, 1), (.05, .20, .94, 1.42, 1), (.13, .20, .94, 1.42, 1), (.42, .20, .94, 1.39, 1), (1.12, .20, .93, .94, 1), (1.95, .22, .83, .84, .95), (2.12, .30, .72, .73, .88)], 1.68, (3, 5), (-1.28, 1.32), toit=lin(toit)); nez(m, 2.10, 1.68, .58, 1); nez(m, -2.10, 1.68, .70, -1, "stop"); plaque(m, 2.12, .40, 1); plaque(m, -2.12, .58, -1); m.boite((-.28, -.1, 1.42), (.28, .12, 1.56), "#f5f0dc", "phare"); return m
LIEUX["v_taxi"] = lambda: v_taxi_("#e6b91e") # taxi : toit jaune, plaque jaune
@lieu
def v_break():
    m = auto([(-2.14, .30, .90, .91, .95), (-2.05, .22, .96, 1.30, .99), (-1.72, .20, .96, 1.43, 1), (-1.62, .20, .96, 1.44, 1), (-.92, .20, .95, 1.45, 1), (-.84, .20, .95, 1.45, 1), (.05, .20, .94, 1.44, 1), (.13, .20, .94, 1.44, 1), (.42, .20, .94, 1.40, 1), (1.12, .20, .93, .94, 1), (1.95, .22, .83, .84, .95), (2.12, .30, .72, .73, .88)], 1.68, (2, 4, 6), (-1.28, 1.32)); nez(m, 2.10, 1.68, .58, 1); nez(m, -2.12, 1.68, .66, -1, "stop", .2, .24); plaque(m, 2.12, .40, 1); plaque(m, -2.12, .50, -1)
    for q in (-.6, .6): m.tube([(q, -1.8, 1.50), (q, .2, 1.50)], .02, "#1a1a1b", n=5)
    return m
@lieu
def v_minibus():
    m = auto([(-2.45, .35, 1.0, 1.75, .96), (-2.38, .28, 1.05, 1.95, 1), (-2.2, .28, 1.05, 1.98, 1), (-1.1, .28, 1.05, 2.0, 1), (-1.0, .28, 1.05, 2.0, 1), (.2, .28, 1.05, 2.0, 1), (.3, .28, 1.05, 2.0, 1), (1.35, .28, 1.05, 1.96, 1), (2.05, .28, 1.0, 1.02, .98), (2.38, .34, .86, .87, .92)], 1.72, (0, 1, 3, 5), (-1.45, 1.55), .32); nez(m, 2.36, 1.72, .66, 1); nez(m, -2.44, 1.72, .72, -1, "stop", .2, .26); plaque(m, 2.38, .44, 1); plaque(m, -2.45, .55, -1)
    m.boite((-.7, -2.0, 2.02), (.7, .4, 2.06), "#2a2a2c"); R = random.Random(4)
    for i in range(9): x, y = -.5 + (i % 3) * .5, -1.8 + (i // 3) * .75; m.boite((x - .22, y - .3, 2.06), (x + .22, y + .3, 2.2 + R.random() * .32), R.choice(["#7d6a4a", "#3d6b8c", "#a5432e", "#c9b98c", "#4f6b3a"]), "toile")
    return m
@lieu
def v_bus(): # grand bus de ville blanc et vert
    m = M(); b, v = "#e6e5de", "#1f8f72"; m.boite((-1.25, -5.8, .35), (1.25, 5.8, 1.15), b); m.boite((-1.22, -5.8, 1.15), (1.22, 5.8, 2.35), "#12181b", "vitre"); m.boite((-1.25, -5.8, 2.35), (1.25, 5.8, 3.0), b); m.boite((-1.26, -5.81, 2.62), (1.26, 5.81, 2.8), v); m.boite((-1.26, -5.81, .62), (1.26, 5.81, .82), v); m.boite((-1.1, -5.3, 3.0), (1.1, 5.3, 3.08), "#cfcec6")
    for y in (-5.7, -3.9, -2.2, -.5, 1.2, 2.9, 4.5): [m.boite((s * 1.24 - .02, y - .06, 1.15), (s * 1.24 + .02, y + .06, 2.35), b) for s in (-1, 1)]
    for y in (-2.9, 3.4): [(m.tube([(s * 1.08, y, .5), (s * 1.262, y, .5)], .58, "#0c0c0d", n=16), rond(m, (s * 1.13, y, .5), .5, .28)) for s in (-1, 1)]
    nez(m, 5.8, 2.5, .72, 1, l=.4, h=.2); nez(m, -5.8, 2.5, .85, -1, "stop", .22, .42); plaque(m, -5.8, .45, -1); plaque(m, 5.8, .45, 1); m.boite((-.8, 5.8, 2.42), (.8, 5.84, 2.62), "#f3b31a", "phare"); m.boite((-.9, -5.83, 1.45), (.9, -5.8, 2.2), "#12181b", "vitre"); return m
@lieu
def v_camion(): # camion-benne chargé de sable
    m = M(); m.boite((-1.2, 2.2, .7), (1.2, 4.0, 1.9), (1, 1, 1, 1), "peint"); m.f([(-1.2, 4.0, 1.9), (1.2, 4.0, 1.9), (1.12, 3.75, 2.75), (-1.12, 3.75, 2.75)][::-1], "#12181b", "vitre"); m.boite((-1.12, 2.2, 1.9), (1.12, 3.6, 2.75), "#12181b", "vitre"); m.boite((-1.15, 2.15, 2.75), (1.15, 3.8, 2.88), (1, 1, 1, 1), "peint"); m.boite((-1.22, 3.9, .45), (1.22, 4.12, .8), "#c9c6bd"); m.boite((-.45, -4.2, .6), (.45, 2.4, .85), "#1a1a1b")
    m.boite((-1.25, -4.3, 1.0), (1.25, 1.9, 1.1), "#8c5a2c"); [m.boite((s * 1.25 - .05, -4.3, 1.0), (s * 1.25 + .05, 1.9, 2.15), "#a8642a") for s in (-1, 1)]; m.boite((-1.25, 1.85, 1.0), (1.25, 1.95, 2.4), "#a8642a"); m.boite((-1.25, -4.35, 1.0), (1.25, -4.25, 2.1), "#a8642a"); m.f([(-1.2, -4.2, 2.0), (1.2, -4.2, 2.0), (.5, -2.8, 2.6), (-.5, -2.8, 2.6)], "#c98a52"); m.f([(-.5, -2.8, 2.6), (.5, -2.8, 2.6), (.5, .4, 2.65), (-.5, .4, 2.65)], "#cf9058"); m.f([(-.5, .4, 2.65), (.5, .4, 2.65), (1.2, 1.8, 2.0), (-1.2, 1.8, 2.0)], "#c4844c"); m.f([(1.2, -4.2, 2.0), (1.2, 1.8, 2.0), (.5, .4, 2.65), (.5, -2.8, 2.6)], "#c98a52"); m.f([(-1.2, 1.8, 2.0), (-1.2, -4.2, 2.0), (-.5, -2.8, 2.6), (-.5, .4, 2.65)], "#c98a52")
    for y in (-3.2, -2.0, 2.9): [rond(m, (s * 1.02, y, .5), .5, .34) for s in (-1, 1)]
    nez(m, 4.0, 2.4, .95, 1, l=.36, h=.2); nez(m, -4.32, 2.4, .8, -1, "stop"); plaque(m, 4.12, .55, 1); plaque(m, -4.32, .62, -1); return m
PEAU, NOIR = "#5b3a27", "#17120f"
def moto(m, c="#a3161c"):
    for y in (-.63, .66):
        for r, l, q in ((.29, .075, "#141415"), (.225, .05, "#8f9398")): P = [(0, y + cos(t * pi / 7) * r, .31 + sin(t * pi / 7) * r) for t in range(15)]; m.tube(P, (l * .55, l * .5), q, n=5, bouts=False)
        for t in range(4): m.tube([(0, y - cos(t * pi / 4) * .22, .31 - sin(t * pi / 4) * .22), (0, y + cos(t * pi / 4) * .22, .31 + sin(t * pi / 4) * .22)], .008, "#9a9da0", n=3)
        m.tube([(0, y - .30, .48), (0, y, .64), (0, y + .30, .48)], (.055, .02), "#1a1a1b", n=6)
    m.tube([(0, .42, .74), (0, .15, .82), (0, -.08, .76)], [(.05, .05), (.13, .11), (.09, .06)], c, "peint", 10); m.tube([(0, -.02, .77), (0, -.35, .79), (0, -.80, .85)], [(.09, .04), (.13, .05), (.10, .04)], "#161617", n=8); m.boite((-.13, -.18, .30), (.13, .20, .60), "#77797c"); m.tube([(.12, .15, .32), (.15, -.3, .28), (.15, -.95, .38)], [.03, .04, .045], "#b9bcc0", n=6)
    for s in (-1, 1): m.tube([(s * .07, .66, .31), (s * .07, .40, .96)], .022, "#a9acb0", n=5); m.tube([(0, .38, .98), (s * .33, .26, 1.06)], .016, "#2a2a2c", n=5); m.boule((s * .30, .34, 1.22), (.055, .02, .04), "#1a1a1b", n=6, m=4); m.tube([(s * .30, .30, 1.06), (s * .30, .34, 1.2)], .008, "#1a1a1b", n=3); m.tube([(s * .07, -.63, .31), (s * .08, -.45, .72)], .025, "#1a1a1b", n=5)
    m.boule((0, .50, .90), .085, "#f4f2ea", "phare", 8, 6); m.boite((-.07, -.90, .74), (.07, -.85, .82), "#b3161a", "stop"); m.boite((-.09, -.93, .56), (.09, -.91, .68), "#e8b41c")
def assis(m, y=-.22, z=.84, haut=(1, 1, 1, 1), bas="#26303f", casque="#d9b41c", bras=True):
    k = "peint" if isinstance(haut, tuple) else "uni"; m.tube([(0, y, z), (0, y + .03, z + .25), (0, y + .07, z + .48), (0, y + .08, z + .58)], [(.17, .13), (.16, .11), (.21, .12), (.08, .07)], haut, k, 9); m.tube([(0, y + .08, z + .55), (0, y + .10, z + .66)], .05, PEAU, n=6); m.boule((0, y + .12, z + .76), (.115, .13, .14), PEAU, n=9, m=7); m.boule((0, y + .10, z + .80), (.145, .16, .135), casque, "uni", 10, 7)
    for s in (-1, 1):
        m.tube([(s * .10, y, z + .04), (s * .19, y + .42, z + .02), (s * .16, y + .30, z - .46)], [.085, .075, .055], bas, n=7); m.boite((s * .16 - .045, y + .22, z - .52), (s * .16 + .045, y + .46, z - .44), "#1a1512")
        m.tube([(s * .20, y + .07, z + .46), (s * .29, y + .20, z + .24), (s * .29, y + .50 if bras else y + .32, z + .22)], [.06, .05, .04], haut, k, 6); m.boule((s * .29, y + (.50 if bras else .32), z + .22), .045, PEAU, n=6, m=4)
CAV = np.load(os.path.join(ICI, "cavaliers.npz"))
def cavalier(m, nom, haut, bas, casque): # vrai corps humain assis (outils/cavaliers.py)
    V, F, C, t = (CAV[nom + "_" + k] for k in "vfct"); V = [Vector([float(x) for x in v]) for v in V]
    TON = {0: None, 1: (haut, "toile"), 3: (bas, "toile"), 4: ("#17120f", "uni"), 5: (None, "uni")}
    for a, b, c in F:
        k = int(round(float(C[a][3]) * 8)); q, mat = TON.get(k) or (None, "uni"); m.f([V[a], V[b], V[c]], lin(q) if q else (*[float(x) for x in C[a][:3]], 1), mat, lisse=True)
    x, y, z = (float(v) for v in t); m.boule((0, y - .012, z + .035), (.142, .165, .15), casque, "uni", 12, 8); m.boite((-.10, y + .125, z + .03), (.10, y + .160, z + .055), "#101112")
@lieu
def v_zem(): m = M(); moto(m, (1, 1, 1, 1)); cavalier(m, "pilote", "#d8a01e", "#26303f", "#b3291f"); return m
@lieu
def v_zem2(): m = M(); moto(m, (1, 1, 1, 1)); cavalier(m, "pilote2", "#4f7fa6", "#3a332b", "#d9b41c"); cavalier(m, "passager", "#e2ddd0", "#1f2733", "#2a2d31"); return m
@lieu
def v_zem3(): m = M(); moto(m, (1, 1, 1, 1)); cavalier(m, "pilote", "#7a8f3c", "#1f2430", "#e8e4d8"); cavalier(m, "passagere", "#c2452f", "#2b2350", "#7d1f3a"); return m
@lieu
def cable(): # trois fils d'un poteau à l'autre, longueur 1 à étirer
    m = M()
    for x in (-.9, 0, .9): m.tube([(x, t / 8, 3.6 * (t / 8) * (t / 8 - 1)) for t in range(9)], .022, "#1c1b1a", n=3, bouts=False)
    return m
@lieu
def moto_garee(): m = M(); m.T = Matrix.Rotation(-.16, 4, "Y"); moto(m, (1, 1, 1, 1)); m.T = Matrix(); return m
# ------------------------------------------------------------------ passants : UV2 = membre qui bouge (1-2 jambes, 3-4 bras, 5 pagne) et tissu (1 haut, 2 wax)
def gens(fn): GENS.add(fn.__name__); LIEUX[fn.__name__] = fn; return fn
def corps(m, femme, haut, bas, jupe=False, coiffe=None, bassine=False, sac=False, t=1.0):
    T = m.T = Matrix.Scale(t, 4)
    if jupe: m.tube([(0, 0, .14), (0, 0, .5), (0, .0, .84), (0, 0, 1.02)], [(.20, .19), (.19, .17), (.185, .15), (.13, .10)], bas, n=12, z=(5, 2))
    for s, j in ((-1, 1), (1, 2)):
        m.tube([(s * .085, 0, .90), (s * .085, .015, .48), (s * .08, -.01, .09)], [.085, .06, .042] if not jupe else [.05, .045, .038], PEAU if jupe else bas, n=7, z=(j, 0)); m.tube([(s * .08, -.07, .045), (s * .08, .16, .035)], [(.045, .04), (.045, .03)], "#2a1c14", n=6, z=(j, 0))
        m.tube([(s * (.175 if femme else .20), 0, 1.40), (s * .245, -.01, 1.14)], [.055, .045], haut, n=6, z=(2 + j, 1)); m.tube([(s * .245, -.01, 1.14), (s * .24, .06, .88)], [.038, .03], PEAU, n=6, z=(2 + j, 0)); m.boule((s * .24, .075, .84), .042, PEAU, n=6, m=4, z=(2 + j, 0))
    m.tube([(0, 0, .86), (0, 0, 1.02), (0, .01, 1.22), (0, 0, 1.40), (0, 0, 1.47)], [(.165, .12), (.135, .10), (.165, .115), (.19, .10), (.06, .055)] if femme else [(.155, .11), (.155, .105), (.185, .115), (.21, .105), (.07, .06)], haut, n=11, z=(0, 1)); m.tube([(0, 0, 1.44), (0, .015, 1.55)], .047, PEAU, n=6); m.boule((0, .025, 1.64), (.088, .102, .122), PEAU, n=10, m=8)
    if coiffe: m.boule((0, -.012, 1.69), (.112, .125, .105), coiffe, n=10, m=6, z=(0, 2)); m.boule((0, -.10, 1.74), (.075, .065, .06), coiffe, n=7, m=5, z=(0, 2))
    else: m.boule((0, -.005, 1.675), (.096, .108, .105), NOIR, n=10, m=6)
    if bassine:
        m.tube([(0, 0, 1.80), (0, 0, 1.93)], [.20, .30], "#c7ccd2", n=14); R = random.Random(3)
        for i in range(16): a = i * 2.4; r = .22 * math.sqrt(i / 16); m.boule((cos(a) * r, sin(a) * r, 1.95 + .06 * (1 - i / 16)), .06, R.choice(["#e07a1c", "#d8b82e", "#8fae3a"]), n=6, m=4)
    if sac: m.boite((-.13, -.27, 1.02), (.13, -.10, 1.40), "#c9a53a")
    m.T = Matrix()
@gens
def p_homme(): m = M(); corps(m, False, "#ffffff", "#2c3440"); return m
@gens
def p_boubou(): m = M(); corps(m, False, "#ffffff", "#ffffff"); m.tube([(0, 0, .55), (0, 0, .9), (0, 0, 1.2)], [(.23, .17), (.21, .15), (.19, .12)], "#ffffff", n=12, z=(0, 1)); m.tube([(0, 0, 1.70), (0, 0, 1.80)], [.10, .085], "#e9e2cf", n=10); return m
@gens
def p_femme(): m = M(); corps(m, True, "#ffffff", "#ffffff", True, "#ffffff", t=.97); return m
@gens
def p_vendeuse(): m = M(); corps(m, True, "#ffffff", "#ffffff", True, "#ffffff", True, t=.95); return m
@gens
def p_ecolier(): m = M(); corps(m, False, "#c2a878", "#8a7448", sac=True, t=.82); return m
# ------------------------------------------------------------------ petits objets que l'on peut renverser
@lieu
def o_chaise():
    m = M(); c = "#2f6fc4"; m.boite((-.21, -.2, .40), (.21, .22, .43), c); [m.tube([(x * 1.1, y * 1.1, 0), (x, y, .42)], .018, c, n=5) for x in (-.19, .19) for y in (-.18, .2)]; [m.boite((-.2 + i * .1, .2, .45), (-.13 + i * .1, .225, .80), c) for i in range(4)]; m.boite((-.21, .195, .76), (.21, .23, .84), c); return m
@lieu
def o_bidon(): m = M(); m.boite((-.15, -.10, 0), (.15, .10, .40), "#d8b31c"); m.tube([(.07, 0, .40), (.07, 0, .46)], .03, "#9c2a1c", n=7); m.tube([(-.10, 0, .40), (-.06, 0, .47), (.01, 0, .47)], .018, "#d8b31c", n=5); return m
@lieu
def o_caisse():
    m = M(); [m.boite((-.25, -.18, z), (.25, .18, z + .24), c) for z, c in ((0, "#b3202a"), (.26, "#b3202a"), (.52, "#d8a01c"))]; [m.boule((-.18 + (i % 5) * .09, -.09 + (i // 5) * .17, .78), .038, "#5a7a4a", n=6, m=4) for i in range(10)]; return m
@lieu
def o_cone(): m = M(); m.boite((-.18, -.18, 0), (.18, .18, .03), "#1a1a1b"); m.tube([(0, 0, .03), (0, 0, .25)], [.13, .09], "#e8521a", n=12); m.tube([(0, 0, .25), (0, 0, .40)], [.09, .06], "#f2f0ea", n=12); m.tube([(0, 0, .40), (0, 0, .62)], [.06, .02], "#e8521a", n=12); return m
@lieu
def o_poubelle(): m = M(); m.tube([(0, 0, 0), (0, 0, .85)], [.25, .30], "#1f7a4a", n=14); m.tube([(0, 0, .85), (0, 0, .93)], [.32, .28], "#185f3a", n=14); return m
@lieu
def o_table():
    m = M(); m.boite((-.7, -.4, .70), (.7, .4, .74), "#9a7850", "bois"); [m.boite((x, y, 0), (x + .05, y + .05, .70), "#7a5c3a", "bois") for x in (-.66, .61) for y in (-.36, .31)]; R = random.Random(8)
    for i in range(5): x = -.52 + i * .26; m.tube([(x, 0, .74), (x, 0, .84)], [.10, .13], R.choice(["#c9ccd0", "#c84a3a", "#3f7fb8"]), n=9); c = R.choice(["#e07a1c", "#b8342a", "#8fae3a", "#d8b82e"]); [m.boule((x + cos(k * 2.4) * .05 * (k > 0), sin(k * 2.4) * .05 * (k > 0), .87 + .03 * (k == 0)), .045, c, n=6, m=4) for k in range(5)]
    return m
@lieu
def cloture(): # mur de parpaings enduit, quatre mètres
    m = M(); m.boite((-2, -.1, 0), (2, .1, 2.1), "#cbbfa8", "mur0"); m.boite((-2, -.16, 0), (-1.75, .16, 2.3), "#b9ad97", "mur0"); m.boite((-2.02, -.14, 2.1), (2, .14, 2.18), "#a89c88", "beton"); return m
@lieu
def lampe_double():
    m = M(); m.tube([(0, 0, 0), (0, 0, .5), (0, 0, 8.2)], [.12, .10, .06], "#8a9095", n=8)
    for s in (-1, 1): m.tube([(0, 0, 8.0), (s * .7, 0, 8.6), (s * 1.9, 0, 8.75)], [.05, .045, .035], "#8a9095", n=6); m.boite((min(s * 1.7, s * 2.5), -.14, 8.68), (max(s * 1.7, s * 2.5), .14, 8.8), "#5f656a"); m.f([(s * 1.75, -.11, 8.67), (s * 1.75, .11, 8.67), (s * 2.45, .11, 8.67), (s * 2.45, -.11, 8.67)][::s], "#fff1d0", "phare")
    return m
@lieu
def lampe():
    m = M(); m.tube([(0, 0, 0), (0, 0, .5), (0, 0, 7.4)], [.11, .09, .055], "#8a9095", n=8); m.tube([(0, 0, 7.2), (0, -.6, 7.8), (0, -1.7, 7.95)], [.045, .04, .03], "#8a9095", n=6); m.boite((-.13, -2.3, 7.88), (.13, -1.5, 8.0), "#5f656a"); m.f([(-.1, -2.25, 7.87), (-.1, -1.55, 7.87), (.1, -1.55, 7.87), (.1, -2.25, 7.87)], "#fff1d0", "phare"); return m
@lieu
def avion(): # avion de ligne inventé
    m = M(); b = "#eef0f2"; m.tube([(0, y, z) for y, z in ((-18, 4.9), (-13, 4.4), (-8, 4.0), (0, 3.9), (10, 3.9), (14, 3.85), (16.6, 3.6), (17.6, 3.3))], [.25, 1.25, 1.85, 1.95, 1.95, 1.75, 1.05, .2], b, n=20)
    for s in (-1, 1):
        m.f([(s * 1.6, 3, 3.2), (s * 1.6, -3.4, 3.2), (s * 16.5, -6.5, 4.3), (s * 16.5, -4.9, 4.3)][::-s], "#c4c9ce"); m.f([(s * 1.6, 3, 3.0), (s * 1.6, -3.4, 3.0), (s * 16.5, -6.5, 4.25), (s * 16.5, -4.9, 4.25)][::s], "#9ba1a7"); m.f([(s * .5, -14, 5.0), (s * .5, -17.4, 5.0), (s * 6.2, -18.4, 5.4), (s * 6.2, -16.8, 5.4)][::-s], "#c4c9ce"); m.f([(s * .5, -14, 4.95), (s * .5, -17.4, 4.95), (s * 6.2, -18.4, 5.35), (s * 6.2, -16.8, 5.35)][::s], "#9ba1a7")
        m.tube([(s * 5.4, 4.4, 2.35), (s * 5.4, 3.2, 2.35), (s * 5.4, 0, 2.5)], [1.0, 1.05, .6], b, n=14); m.tube([(s * 5.4, 4.42, 2.35), (s * 5.4, 4.44, 2.35)], .86, "#17181a", n=14); m.tube([(s * 2.6, -1.4, 0), (s * 2.6, -1.4, 3)], .12, "#8a9095", n=6); rond(m, (s * 2.6, -1.4, .5), .5, .5)
        for i in range(24): y = -10.5 + i * .92; m.boite((s * 1.93 - .03, y, 4.25), (s * 1.93 + .03, y + .32, 4.62), "#20282e", "vitre")
    q = [(-14, 5.6), (-18.4, 5.4), (-20.2, 11.4), (-18.2, 11.4)]; m.f([(-.12, *p) for p in q], "#e3a81c"); m.f([(.12, *p) for p in q[::-1]], "#e3a81c"); m.f([(-.13, -16.2, 5.6), (-.13, -18.4, 5.4), (-.13, -19.2, 8)], "#5a3a28"); m.f([(.13, -19.2, 8), (.13, -18.4, 5.4), (.13, -16.2, 5.6)], "#5a3a28"); m.boite((-1.0, 15.0, 4.0), (1.0, 15.9, 4.55), "#20282e", "vitre"); m.tube([(0, 12.5, 0), (0, 12.5, 3)], .1, "#8a9095", n=6); rond(m, (.15, 12.5, .38), .38, .3); rond(m, (-.15, 12.5, .38), .38, .3); return m
@lieu
def aerogare():
    m = M(); m.boite((-45, -9, 0), (45, 9, 8), "#dfe2e4", "carreau"); m.boite((-48, -14, 8), (48, 11, 9), "#eef0f2"); m.boite((-14, -11, 0), (14, 9, 12), "#cfd5d9", "carreau"); m.boite((-17, -17, 12), (17, 11, 13), "#eef0f2")
    for x in range(-44, 45, 4): (abs(x) < 15) or m.baie(x + .3, .5, 3.4, 6.5, -9, "#e6e9eb", 2, verre="#24404c")
    m.baie(-13, .5, 26, 10.5, -11, "#e6e9eb", 9, verre="#24404c"); [m.tube([(x, -15.5, 0), (x, -13, 12)], .3, "#eef0f2", n=8) for x in (-15, -5, 5, 15)]; enseigne(m, 14, -9, 9, 10.2, -17.1, 1.7); return m
@lieu
def conteneurs():
    m = M(); R = random.Random(6)
    for i in range(3):
        for k in range(R.randint(2, 4)): c = R.choice(["#9c3a26", "#1f4f86", "#2f6b48", "#c9862a", "#8a8f94", "#6a2430"]); m.boite((-6.05, -3.9 + i * 2.7, k * 2.6), (6.05, -1.46 + i * 2.7, k * 2.6 + 2.55), c, "tole2")
    return m
@lieu
def grue():
    m = M(); c = "#2b5f9c"
    for x in (-7, 7):
        for y in (-9, 9): m.boite((x - .5, y - .5, 0), (x + .5, y + .5, 34), c)
        m.boite((x - .4, -9, 14), (x + .4, 9, 15), c)
    for y in (-9, 9): m.boite((-7, y - .4, 33), (7, y + .4, 34.4), c)
    m.boite((-1.8, -46, 36), (1.8, 26, 38), c); m.boite((-.6, 6, 38), (.6, 8, 52), c); [m.tube([(0, 7, 52), (0, y, 38)], .16, c, n=4) for y in (-44, -24, 24)]; m.boite((-2.6, 16, 38), (2.6, 24, 42), "#e4e6e8"); return m
@lieu
def pirogue():
    m = M(); Y = [-4.5, -3, -1, 1, 3, 4.5]; W = [.05, .55, .8, .8, .55, .05]; Z = [1.3, .85, .7, .7, .85, 1.35]
    for i in range(5):
        for s in (-1, 1): a, b = (s * W[i], Y[i], Z[i]), (s * W[i + 1], Y[i + 1], Z[i + 1]); q = [(0, Y[i], .05 + .5 * (i in (0,))), (0, Y[i + 1], .05 + .5 * (i == 4)), b, a]; m.f(q[::s], ["#1f6fb0", "#d8b02a"][i % 2], "bois"); m.f(q[::-s], "#7a5a3a", "bois"); m.tube([a, b], .05, "#c8352c", n=5)
    for y in (-2, 0, 2): m.boite((-.7, y - .12, .55), (.7, y + .12, .6), "#8a6a48", "bois")
    return m
# ------------------------------------------------------------------ plantes : cartes de feuillage avec normales arrondies (planche textures/feuillage.png)
def planche(cx, cy, hx, hy): return (cx - hx) / 1024, 1 - (cy + hy) / 1024, (cx + hx) / 1024, 1 - (cy - hy) / 1024
MANGUE, FLAMB, PALME, HERBE, HAIE = planche(256, 256, 215, 215), planche(768, 256, 230, 230), planche(512, 640, 510, 105), planche(295, 907, 265, 116), planche(768, 896, 118, 118)
class Plante:
    def __init__(s): s.V, s.F, s.C, s.U, s.N, s.m = [], [], [], [], [], M()
    def carte(s, P, uv, N, c): i = len(s.V); s.V += [Vector(p) for p in P]; s.F.append(tuple(range(i, i + 4))); u, v, U, W = uv; s.U += [(u, v), (U, v), (U, W), (u, W)]; s.N += [Vector(n).normalized() for n in (N if isinstance(N, list) else [N] * 4)]; s.C += [c if isinstance(c, list) else [c] * 4][0]
    def touffe(s, o, t, uv, centre, R, k): # petite croix de deux cartes
        d = (Vector(o) - Vector(centre)); a = R.uniform(0, 6.28)
        u = Vector((cos(a), sin(a), R.uniform(-.35, .35))).normalized(); w = d.normalized().cross(u).normalized(); u = w.cross(d.normalized())
        for A, B in ((u, (w + d.normalized() * R.uniform(-.5, .5)).normalized()),): P = [Vector(o) - A * t - B * t, Vector(o) + A * t - B * t, Vector(o) + A * t + B * t, Vector(o) - A * t + B * t]; s.carte(P, uv, [(p - Vector(centre)) for p in P], [(k * (.8 + .2 * max(-1, min(1, (p - Vector(centre)).z / 2))),) * 3 + (1,) for p in P])
    def objet(s, nom):
        me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in s.V], [], s.F); me.materials.append(bpy.data.materials.get("feuillage") or bpy.data.materials.new("feuillage")); me.materials[0].use_nodes = True; at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); u = me.uv_layers.new(name="UV"); w = me.uv_layers.new(name="UV2")
        for i in range(len(s.V)): at.data[i].color = s.C[i]; u.data[i].uv = s.U[i]; w.data[i].uv = (0, 1)
        me.color_attributes.active_color = at; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set([tuple(n) for n in s.N]); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
        if s.m.V: t = s.m.objet(nom + "_t"); bpy.ops.object.select_all(action="DESELECT"); t.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
        return o
def arbre(seed, h, rx, rz, n, uv, tronc=.28, parasol=False):
    """Houppier irrégulier : une branche maîtresse par masse de feuilles, des creux entre les masses, le dessous dans l'ombre."""
    R = random.Random(seed); p = Plante(); b = h - rz * (.95 if not parasol else .35); pied = Vector((R.uniform(-.12, .12), R.uniform(-.12, .12), b))
    p.m.tube([(0, 0, -.1), (.02, .01, .25), (pied.x * .6, pied.y * .6, b * .5), tuple(pied)], [tronc * 1.7, tronc * 1.05, tronc * .85, tronc * .78], "#6a5644", "ecorce", 9)
    nl = 7 if not parasol else 8; L = [(Vector((R.uniform(-.25, .25) * rx, R.uniform(-.25, .25) * rx, h + rz * (.42 if not parasol else .30))), rx * .50, rz * (.62 if not parasol else .5))] # (centre, rayon, hauteur) de chaque masse
    for i in range(nl):
        a = i * 6.283 / nl + R.uniform(-.38, .38); d = rx * R.uniform(.46, .74); r = rx * R.uniform(.33, .50); z = h + rz * (R.uniform(-.42, .30) if not parasol else R.uniform(-.10, .28)); L.append((Vector((cos(a) * d, sin(a) * d, z)), r, r * (R.uniform(.62, .85) if not parasol else .5)))
    for c, r, e in L[1:]: m = pied.lerp(c, .5) + Vector((R.uniform(-.2, .2), R.uniform(-.2, .2), -.10 * rz)); p.m.tube([tuple(pied - Vector((0, 0, .15))), tuple(m), tuple(c + Vector((0, 0, -.25 * e)))], [tronc * .55, tronc * .34, .035], "#6a5644", "ecorce", 6)
    S = sum(r * r for _, r, _ in L); bas = min(c.z - e for c, r, e in L); haut = max(c.z + e for c, r, e in L); coeur = Vector((0, 0, h - rz * .4))
    for c, r, e in L:
        k = max(5, round(n * r * r / S)); g = R.uniform(.88, 1.10)
        for i in range(k):
            z = 1 - 1.62 * (i + .5) / k; q = math.sqrt(max(0, 1 - z * z)); a = i * 2.399963 + c.x; u = R.uniform(.78, 1.10); o = c + Vector((cos(a) * q * r * u, sin(a) * q * r * u, z * e * u))
            if any((Vector(((o - c2).x / r2, (o - c2).y / r2, (o - c2).z / e2))).length < .62 for c2, r2, e2 in L if c2 is not c): continue # caché dans une autre masse
            f = .50 + .50 * max(0, min(1, (o.z - bas) / (haut - bas))) ** .8; f *= .80 + .20 * max(-.6, z); p.touffe(o, r * R.uniform(.50, .74) + .22, uv, c.lerp(coeur, .35) - Vector((0, 0, e * .5)), R, f * g * R.uniform(.90, 1.10))
        p.touffe(c + Vector((0, 0, -.35 * e)), r * .95, uv, c - Vector((0, 0, r)), R, .34) # le cœur sombre
    return p
def palmier(seed, h, n, L, courbe, ouvre=1.0, tronc=.17):
    R = random.Random(seed); p = Plante(); T = [(courbe * (t / 8) ** 2, 0, h * t / 8) for t in range(9)]; p.m.tube(T, [tronc * 1.6] + [tronc * (1.05 - .35 * t / 8 + .06 * (t % 2)) for t in range(1, 9)], "#8a7660", "ecorce", 9); o = Vector(T[-1]); [p.m.boule((o.x + cos(i * 1.26) * .2, sin(i * 1.26) * .2, h - .22), .13, "#7a8a3a", n=7, m=5) for i in range(5)]
    for i in range(n):
        a = i * 2.399963 + R.uniform(-.2, .2); el = 1.15 - 1.55 * (i / n) * ouvre; l = L * R.uniform(.85, 1.08); d = Vector((cos(a), sin(a), 0)); w = Vector((-sin(a), cos(a), 0)); K = 5; Q = []; q = o + Vector((0, 0, .05)); an = el
        for k in range(K + 1): Q.append((q.copy(), an)); q = q + (d * cos(an) + Vector((0, 0, sin(an)))) * (l / K); an -= .20 + .11 * k
        for k in range(K):
            (A, aa), (B, ab) = Q[k], Q[k + 1]; W = L * .115; u0, v0, u1, v1 = PALME; ua, ub = u0 + (u1 - u0) * k / K, u0 + (u1 - u0) * (k + 1) / K; vm = (v0 + v1) / 2; ks = (.72 + .28 * (1 - i / n)) * R.uniform(.9, 1.08); na, nb = (Vector((0, 0, cos(x))) - d * sin(x) for x in (aa, ab))
            for s, ve in ((-1, v0), (1, v1)): tb = Vector((0, 0, -W * .35)); P = [A, B, B + w * s * W + tb, A + w * s * W + tb]; N_ = [na + w * s * .35, nb + w * s * .35, nb + w * s * .6, na + w * s * .6]; j = len(p.V); p.V += P; p.F.append((j, j + 1, j + 2, j + 3) if s > 0 else (j + 3, j + 2, j + 1, j)); X = [(ua, vm), (ub, vm), (ub, ve), (ua, ve)]; X = X if s > 0 else X[::-1]; N_ = N_ if s > 0 else N_[::-1]; p.U += X; p.N += [n_.normalized() for n_ in N_]; p.C += [(ks, ks, ks, 1)] * 4
    return p
def haie(lx, ly, h, n, seed):
    R = random.Random(seed); p = Plante(); c = Vector((0, 0, h * .25))
    for i in range(n): a = i * 2.4; z = R.uniform(.12, 1); k = 1 if z < .8 else math.sqrt(R.random()); p.touffe((cos(a) * lx * k, sin(a) * ly * k, h * z), R.uniform(.34, .46), HAIE, c, R, .62 + .45 * z)
    return p
def herbes(seed):
    R = random.Random(seed); p = Plante()
    for i in range(3): a = i * 1.05 + R.uniform(-.2, .2); u = Vector((cos(a), sin(a), 0)) * .48; h = R.uniform(.30, .42); o = Vector((R.uniform(-.1, .1), R.uniform(-.1, .1), -.02)); p.carte([o - u, o + u, o + u + Vector((0, 0, h)), o - u + Vector((0, 0, h))], HERBE, (0, 0, 1), [(.6, .6, .6, 1)] * 2 + [(1, 1, 1, 1)] * 2)
    return p
for n_, f_ in dict(manguier_1=lambda: arbre(1, 4.9, 3.3, 2.3, 96, MANGUE), manguier_2=lambda: arbre(12, 5.9, 4.0, 2.9, 116, MANGUE, .34), manguier_3=lambda: arbre(23, 3.9, 2.2, 1.9, 66, MANGUE, .2), flamboyant=lambda: arbre(34, 5.0, 4.4, 1.6, 104, FLAMB, .3, True), cocotier_1=lambda: palmier(1, 8.6, 18, 3.5, 1.3), cocotier_2=lambda: palmier(2, 6.6, 17, 3.2, -.7), palmier_royal=lambda: palmier(3, 4.6, 20, 3.0, .1, 1.0, .24), palmier_nain=lambda: palmier(4, 1.1, 16, 2.1, 0, .75, .2), haie_1=lambda: haie(.95, .95, 1.25, 34, 1), haie_2=lambda: haie(1.7, .5, .95, 40, 2), herbe=lambda: herbes(1)).items(): LIEUX[n_] = (lambda f=f_, n=n_: f().objet(n))
# ------------------------------------------------------------------ anciens modèles du kit : mêmes formes, une seule matière
def ancien(n):
    A = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(G, "modeles", "ancien", n + ".glb")); m = M()
    for o in set(bpy.data.objects) - A:
        if o.type == "MESH":
            me = o.data; X = o.matrix_world; at = me.color_attributes[0] if me.color_attributes else None
            for p in me.polygons: k = me.materials[p.material_index].name.split(".")[0]; m.f([X @ me.vertices[i].co for i in p.vertices], tuple(at.data[p.vertices[0] if at.domain == "POINT" else p.loop_start].color) if at else (1, 1, 1, 1), k if k in IDS else "uni")
        bpy.data.objects.remove(o)
    return m
for n_ in "maison_1 maison_2 maison_3 maison_4 maison_5 maison_6 villa_1 villa_2 villa_3 villa_4 boutique_1 boutique_2 boutique_3 immeuble_1 immeuble_2 immeuble_3 etal_1 etal_2 case_1".split(): LIEUX[n_] = (lambda n=n_: ancien(n))
