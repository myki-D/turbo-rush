# Suite de lome_aeroport.py : avion de ligne, jet d'affaires et avion à hélices. L'avant vers +y (donc -z dans le jeu), l'origine au sol sous le train principal.
# av_* : l'avion ; t_* : train sorti et volets baissés ; c_* : poste de pilotage ; av_pale : hélice. Peints par avion.gdshader (UV d'un fuselage : distance au nez, angle depuis le haut).
AV = dict(
    ligne=dict(L=44.5, nez=22.0, R=(1.98, 2.07), zc=3.95, Ln=6.4, Lt=15.5, plancher=3.40, nom="LOMÉ AIRWAYS", hub=(7.4, 38.5, .55, .13, .18), porte=5.3, larg=.92, xs=.53),
    jet=dict(L=18.6, nez=8.6, R=(.98, 1.0), zc=1.92, Ln=3.9, Lt=6.6, plancher=1.18, nom="LOMÉ JET", hub=(5.4, 11.2, .86, .19, .15), porte=4.2, larg=.74, xs=.36),
    helice=dict(L=27.2, nez=11.6, R=(1.43, 1.40), zc=2.45, Ln=4.3, Lt=9.0, plancher=1.55, nom="GOLFE EXPRESS", hub=(5.6, 21.0, .78, .14, .18), porte=21.9, larg=.86, xs=.45))
class Avion_(M): # la peinture (« peint ») part dans sa propre matière, avion.gdshader
    def objet(s, nom, uv2=False):
        P = []; E_ = list(range(len(s.F)))
        for oui, suf, mat in ((False, "", None), (True, "_p", "avion")):
            q = M(); q.V = s.V; I = [i for i in E_ if (s.K[i] == "peint") == oui]
            for a in "FCKUNZ": setattr(q, a, [getattr(s, a)[i] for i in I])
            if not I: continue
            vus = {}; [vus.setdefault(v, len(vus)) for F_ in q.F for v in F_]; q.V = [s.V[v] for v in vus]; q.F = [tuple(vus[v] for v in F_) for F_ in q.F]; o = q.objet(nom + suf) if type(q) is M else None
            if mat: mt = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); mt.use_nodes = True; o.data.materials[0] = mt
            P.append(o)
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active = P[0]; len(P) > 1 and bpy.ops.object.join(); return P[0]
def profil_(p, d):
    L, (rw, rh), Ln, Lt = p["L"], p["R"], p["Ln"], p["Lt"]
    if d < Ln: t = max(0., d / Ln); k = max(.012, (1 - (1 - t) ** 2.15) ** .60); return rw * k, rh * k, -.30 * rh * (1 - t) ** 1.8
    if d > L - Lt: u = min(1., (d - L + Lt) / Lt); k = 1 - .90 * u ** 1.75; return rw * k, rh * (1 - .86 * u ** 1.75), rh * .78 * (.86 * u ** 1.75)
    return rw, rh, 0.
def surf_(p, d, a, e=0.): rw, rh, dz = profil_(p, d); return ((rw + e) * sin(a), p["nez"] - d, p["zc"] + dz + (rh + e) * cos(a)) # a : angle depuis le haut, positif vers +x
def plaque_(m, p, d0, d1, a0, a1, c, k="uni", e=.014, nd=1, na=2):
    for i in range(nd):
        for j in range(na):
            u, v, s, t = d0 + (d1 - d0) * i / nd, d0 + (d1 - d0) * (i + 1) / nd, a0 + (a1 - a0) * j / na, a0 + (a1 - a0) * (j + 1) / na; P = [surf_(p, u, s, e), surf_(p, v, s, e), surf_(p, v, t, e), surf_(p, u, t, e)]; m.f(P, c, k, lisse=False)
def contour_(m, p, d0, d1, a0, a1, c="#5a6268", l=.035): r = p["R"][1]; q = l / r; [plaque_(m, p, A, B, C, D, c, e=.011, na=n) for A, B, C, D, n in ((d0, d0 + l, a0, a1, 5), (d1 - l, d1, a0, a1, 5), (d0, d1, a0, a0 + q, 1), (d0, d1, a1 - q, a1, 1))]
PROFIL = [(0, 0), (.025, .034), (.10, .060), (.28, .074), (.52, .058), (.78, .026), (1, .002), (1, -.002), (.72, -.014), (.42, -.036), (.16, -.040), (.03, -.024)]
def aile_(m, S, c, k="uni", debout=False, uv=None, bord="#c3c9cd"): # S : (écart, bord d'attaque y, corde, hauteur, épaisseur)
    A = [[((x, y - u * co, z + w * co * ep) if not debout else (x + w * co * ep, y - u * co, z)) for u, w in PROFIL] for x, y, co, z, ep in S]; n = len(PROFIL)
    for q, (P, Q) in enumerate(zip(A, A[1:])):
        for i in range(n): j = (i + 1) % n; m.f([P[i], P[j], Q[j], Q[i]], bord if i in (0, n - 1) and bord else c, k if i not in (0, n - 1) or not bord else "dore", [(uv[q], PROFIL[i][0]), (uv[q], PROFIL[j][0]), (uv[q + 1], PROFIL[j][0]), (uv[q + 1], PROFIL[i][0])] if uv else None, lisse=True)
    m.f(A[-1], c, k, [(uv[-1], t[0]) for t in PROFIL] if uv else None); m.f(A[0][::-1], c, k, [(uv[0], t[0]) for t in PROFIL] if uv else None)
def interp_(S, x): # section d'aile à l'écart x
    for a, b in zip(S, S[1:]):
        if abs(a[0]) <= x <= abs(b[0]) + 1e-6: t = (x - abs(a[0])) / (abs(b[0]) - abs(a[0])); return [u + (v - u) * t for u, v in zip(a, b)]
    return list(S[-1])
def reacteur_(m, x, y, z, r, l, c="#e9ecee", souffl="#2b2f33"): # nacelle, soufflante, tuyère
    m.tube([(x, y - .02, z), (x, y + .0, z), (x, y - .25 * r, z), (x, y - .35 * l, z), (x, y - .68 * l, z)], [r * .86, r * .93, r * 1.02, r * 1.06, r * .86], c, "affiche2" if False else "peint2" if False else "uni", 28, bouts=False); m.tube([(x, y - .02, z), (x, y + .04, z), (x, y - .05, z)], [r * .84, r * .90, r * .95], "#d9dee1", "dore", 28, bouts=False); m.tube([(x, y, z), (x, y - .5 * r, z)], [r * .85, r * .88], "#8f979c", n=28, bouts=False)
    o = (x, y - .5 * r, z); m.tube([(x, y - .55 * r, z), (x, y - .56 * r, z)], r * .88, "#0c0d0e", n=28)
    for k in range(20): a = k * 2 * pi / 20; b = a + .22; m.f([(x + .24 * r * cos(a), o[1], z + .24 * r * sin(a)), (x + .24 * r * cos(b), o[1] - .05, z + .24 * r * sin(b)), (x + .86 * r * cos(b + .12), o[1] - .05, z + .86 * r * sin(b + .12)), (x + .86 * r * cos(a + .05), o[1], z + .86 * r * sin(a + .05))], "#6d7479", "dore")
    m.tube([(x, y - .52 * r, z), (x, y - .30 * r, z), (x, y - .12 * r, z)], [.27 * r, .20 * r, .02], "#2b2f33", n=14); m.tube([(x + .1 * r * cos(t) * (1 + t * .18), y - (.15 + .05 * t) * r, z + .1 * r * sin(t) * (1 + t * .18)) for t in [i * .5 for i in range(9)]], .02 * r, "#ffffff", n=4)
    m.tube([(x, y - .66 * l, z), (x, y - .92 * l, z)], [r * .60, r * .46], "#7a7f84", "dore", 22, bouts=False); m.tube([(x, y - .67 * l, z), (x, y - .68 * l, z)], r * .84, "#3a3f44", n=28); m.tube([(x, y - .88 * l, z), (x, y - 1.06 * l, z)], [r * .36, .03], "#54595e", "dore", 16)
def texte_(m, p, t, d, a0, h, cote, c, k): # lettres posées sur le fuselage, lisibles des deux côtés
    q = M(); lettres(q, t, 0, 0, h, 0, c, k); q_ = [(v.x, v.z) for v in q.V]; r = p["R"][1]
    for f in q.F: P = [surf_(p, d - cote * q_[i][0] * 1.0 if cote < 0 else d - q_[i][0], cote * (a0 - q_[i][1] / r), .016) for i in f]; m.f(P, c, k, [(-6., 0.)] * len(P) if k == "peint" else None)
def corps_(m, p, n=32):
    L, Ln, Lt = p["L"], p["Ln"], p["Lt"]; D = [Ln * (i / 14) ** 1.7 for i in range(15)] + [Ln + (L - Lt - Ln) * i / 8 for i in range(1, 9)] + [L - Lt + Lt * i / 14 for i in range(1, 15)]; D[0] = .004
    for a, b in zip(D, D[1:]):
        for i in range(n): s, t = -pi + 2 * pi * i / n, -pi + 2 * pi * (i + 1) / n; m.f([surf_(p, a, s), surf_(p, b, s), surf_(p, b, t), surf_(p, a, t)], "#ffffff", "peint", [(a, s), (b, s), (b, t), (a, t)], lisse=True)
    m.f([surf_(p, L, -pi + 2 * pi * i / n) for i in range(n)], "#4a4f54"); m.f([surf_(p, .004, pi - 2 * pi * i / n) for i in range(n)], "#ffffff", "peint", [(0., 0.)] * n)
    k = Ln / 6.4; # vitres du poste : six panneaux, cadres sombres
    for g in (-1, 1):
        for a0, a1, d0, d1 in ((.03, .40, 1.62, 2.72), (.44, .84, 1.72, 2.86), (.88, 1.20, 2.05, 3.30)): plaque_(m, p, d0 * k - .05, d1 * k + .05, g * (a0 - .03), g * (a1 + .03), "#24292d", e=.012, nd=4, na=4); plaque_(m, p, d0 * k, d1 * k, g * a0, g * a1, "#10181e", "vitre", e=.022, nd=4, na=4)
        h0, h1, pas, l, h = p["hub"]; a = math.acos(min(.95, .42 / p["R"][1] if p["L"] > 30 else .30 / p["R"][1])); d = h0
        while d < h1: plaque_(m, p, d - l - .035, d + l + .035, g * (a - h / p["R"][1] - .03), g * (a + h / p["R"][1] + .03), "#b9c0c4", e=.008); plaque_(m, p, d - l, d + l, g * (a - h / p["R"][1]), g * (a + h / p["R"][1]), "#18222a", "vitre", e=.016); d += pas
        texte_(m, p, p["nom"], h0 + (5.6 if L > 30 else 3.0 if L < 20 else 4.2), a - (.44 if L > 20 else .40), 1.02 if L > 30 else .30 if L < 20 else .62, g, "#ffffff", "peint")
def drapeau_(m, p, d, a, g, h=.34): r = p["R"][1]; [plaque_(m, p, d, d + h * 1.6, g * (a + i * h / 5 / r), g * (a + (i + 1) * h / 5 / r), ("#0b6b45", "#f4cb12")[i % 2], e=.016, na=1) for i in range(5)]; e0, e1 = (d, d + h * .62); plaque_(m, p, e0 if g < 0 else e0, e1, g * a, g * (a + .6 * h / r), "#c8102e", e=.02, na=1)
def feu_(m, o, c, r=.09): m.boule(o, r, c, "phare", 8, 6)
def roue_(m, x, y, r, l): m.tube([(x - l / 2, y, r), (x - l / 2 + .04, y, r), (x + l / 2 - .04, y, r), (x + l / 2, y, r)], [r * .9, r, r, r * .9], "#141517", n=20); m.tube([(x - l / 2 - .012, y, r), (x + l / 2 + .012, y, r)], r * .52, "#c3c9cd", "dore", 14)
def volets_(m, S, x0, x1, c, n=3, chute=.55, rec=.30): # volets sortis, derrière et sous l'aile
    for g in (-1, 1):
        for i in range(n):
            P = []
            for x in (x0 + (x1 - x0) * i / n + .06, x0 + (x1 - x0) * (i + 1) / n - .06): _, y, co, z, _e = interp_(S, x); P.append((x, y - co * .80, z - .01, co))
            (a, ya, za, ca), (b, yb, zb, cb) = P; Q = [(g * a, ya, za), (g * b, yb, zb), (g * b, yb - cb * rec, zb - cb * rec * chute), (g * a, ya - ca * rec, za - ca * rec * chute)]; m.f(Q, c); m.f([(u, v, w - .09) for u, v, w in Q][::-1], c)
def av_ligne():
    p = AV["ligne"]; m = Avion_(); corps_(m, p); S = [(0, 7.6, 9.0, 2.72, 1.05), (1.9, 6.7, 8.2, 2.80, 1.0), (6.4, 4.3, 4.9, 3.22, .9), (17.0, -1.5, 1.75, 4.15, .85)]; gr = "#dfe3e5"
    m.tube([(0, 8.6, 2.45), (0, 6.5, 2.35), (0, 0, 2.3), (0, -3.6, 2.4), (0, -5.4, 2.6)], [(.3, .2), (1.75, .72), (1.85, .80), (1.6, .66), (.3, .2)], "#e3e7e9", n=18)
    for g in (-1, 1):
        aile_(m, [(g * x, *r) for x, *r in S], gr); aile_(m, [(g * 17.0, -1.5, 1.75, 4.15, .6), (g * 17.35, -1.95, 1.35, 4.75, .5), (g * 17.55, -2.9, .55, 6.35, .5)], "#ffffff", "affiche", bord=None) if False else None
        W_ = [(g * 17.0, -1.5, 1.75, 4.15), (g * 17.45, -2.0, 1.25, 4.9), (g * 17.7, -2.95, .55, 6.4)]
        for a, b in zip(W_, W_[1:]):
            for q, o in ((.0, 1), (.07, -1)): P = [(a[0] + g * q, a[1], a[3]), (a[0] + g * q, a[1] - a[2], a[3]), (b[0] + g * q, b[1] - b[2], b[3]), (b[0] + g * q, b[1], b[3])]; m.f(P[::o], "#ffffff", "peint", [(-8., 0.)] * 4, lisse=True)
        reacteur_(m, g * 5.75, 9.0, 1.72, 1.12, 4.6); m.f([(g * 5.75 - .14, 7.6, 2.7), (g * 5.75 - .14, 3.2, 2.3), (g * 5.75 - .14, 2.2, 3.1), (g * 5.75 - .14, 4.8, 3.3)], gr); m.f([(g * 5.75 + .14, 7.6, 2.7), (g * 5.75 + .14, 3.2, 2.3), (g * 5.75 + .14, 2.2, 3.1), (g * 5.75 + .14, 4.8, 3.3)][::-1], gr); m.f([(g * 5.75 - .14, 7.6, 2.7), (g * 5.75 - .14, 4.8, 3.34), (g * 5.75 + .14, 4.8, 3.34), (g * 5.75 + .14, 7.6, 2.7)], gr)
        aile_(m, [(g * x, y, c, z, e) for x, y, c, z, e in ((.3, -17.6, 3.9, 5.05, .75), (6.3, -21.0, 1.35, 5.65, .7))], gr)
        for x in (3.9, 8.2, 11.6): _, y, co, z, _e = interp_(S, x); m.boule((g * x, y - co * .84, z - .16), (.16, co * .26, .20), gr, n=10, m=8) # carénages des volets
        for x0, x1 in ((2.1, 6.3), (6.5, 12.6), (12.9, 16.2)): # fentes des volets et ailerons
            a, b = interp_(S, x0), interp_(S, x1); m.f([(g * x0, a[1] - a[2] * .755, a[3] + a[2] * .0300 * a[4] + .012), (g * x0, a[1] - a[2] * .775, a[3] + a[2] * .0275 * a[4] + .012), (g * x1, b[1] - b[2] * .775, b[3] + b[2] * .0275 * b[4] + .012), (g * x1, b[1] - b[2] * .755, b[3] + b[2] * .0300 * b[4] + .012)], "#6d7479")
        for d in (5.3, 37.6): contour_(m, p, d - .42, d + .42, g * .98, g * 1.86)
        plaque_(m, p, 5.1, 5.5, g * 1.12, g * 1.26, "#18222a", "vitre", e=.02); [contour_(m, p, d - .28, d + .28, g * 1.1, g * 1.62, l=.025) for d in (18.6, 20.2)]; drapeau_(m, p, 3.95, 1.12, g); texte_(m, p, "5V-LFW", 35.4, 1.72, .36, g, NAVY, "uni")
        feu_(m, (g * 17.15, -1.3, 4.2), "#ff2a1a" if g < 0 else "#1aff4a", .11); feu_(m, (g * 2.15, 6.3, 2.82), "#fff6e0", .13)
    aile_(m, [(0, y, c, z, e) for y, c, z, e in ((-10.6, 8.4, 5.75, .55), (-13.3, 6.6, 6.6, .8), (-19.6, 2.45, 11.75, .8))], "#ffffff", "peint", True, [-1., -1.15, -2.], None)
    m.tube([(0, -22.3, 5.1), (0, -22.75, 5.14)], [.14, .11], "#3a3f44", "dore", 10); feu_(m, (0, -2, 6.06), "#ff2a1a", .11); feu_(m, (0, 4, 1.62), "#ff2a1a", .09); feu_(m, (0, -22.8, 5.15), "#ffffff", .08); [m.boite((-.02, y - .22, z), (.02, y + .22, z + .34), "#dfe3e5") for y, z in ((9, 6.0), (-6, 6.0))]; return m
def t_ligne():
    m = M(); c = "#c9ced1"; m.tube([(0, 16.9, .42), (0, 17.1, 2.35)], .11, c, "dore", 10); m.tube([(-.3, 16.9, .42), (.3, 16.9, .42)], .06, c, "dore", 8); [roue_(m, g * .25, 16.9, .40, .22) for g in (-1, 1)]; m.tube([(0, 17.05, 1.5), (0, 18.2, 2.3)], .05, c, n=6); m.boite((-.14, 17.16, 1.35), (.14, 17.24, 1.6), "#fff6e0", "phare"); [m.f([(g * .42, 15.9, 1.3), (g * .42, 18.1, 1.3), (g * .34, 18.1, 2.1), (g * .34, 15.9, 2.1)], "#f0f2f3") for g in (-1, 1)]
    for g in (-1, 1): x = g * 3.8; m.tube([(x, 0, .6), (x, 0, 2.9)], .16, c, "dore", 12); m.tube([(x - .55, 0, .6), (x + .55, 0, .6)], .09, c, "dore", 8); [roue_(m, x + k * .47, 0, .60, .40) for k in (-1, 1)]; m.tube([(x, 0, 1.6), (g * 2.1, .1, 2.5)], .08, c, n=7); m.f([(x + g * .75, -.9, 1.15), (x + g * .75, .9, 1.15), (x + g * .6, .9, 2.95), (x + g * .6, -.9, 2.95)], "#f0f2f3")
    volets_(m, [(0, 7.6, 9.0, 2.72, 1.05), (1.9, 6.7, 8.2, 2.80, 1.0), (6.4, 4.3, 4.9, 3.22, .9), (17.0, -1.5, 1.75, 4.15, .85)], 2.1, 12.6, "#d3d8db", 4); return m
def av_jet():
    p = AV["jet"]; m = Avion_(); corps_(m, p, 26); gr = "#eceff0"; S = [(0, 2.9, 4.4, 1.12, .9), (.9, 2.35, 3.7, 1.14, .9), (3.0, 1.0, 2.35, 1.32, .8), (8.9, -2.3, .85, 1.78, .8)]
    m.tube([(0, 3.4, 1.08), (0, 2.2, 1.02), (0, -1.2, 1.02), (0, -2.9, 1.2)], [(.1, .1), (.95, .30), (.95, .32), (.15, .1)], gr, n=16)
    for g in (-1, 1):
        aile_(m, [(g * x, *r) for x, *r in S], gr); P = [(g * 8.9, -2.3, .85, 1.78), (g * 9.15, -2.7, .55, 2.2), (g * 9.3, -3.3, .3, 3.05)]
        for a, b in zip(P, P[1:]): Q = [(a[0], a[1], a[3]), (a[0], a[1] - a[2], a[3]), (b[0], b[1] - b[2], b[3]), (b[0], b[1], b[3])]; m.f(Q, "#ffffff", "peint", [(-8., 0.)] * 4, lisse=True); m.f([(u + g * .04, v, w) for u, v, w in Q][::-1], "#ffffff", "peint", [(-8., 0.)] * 4, lisse=True)
        reacteur_(m, g * 1.72, -2.6, 2.45, .56, 2.9); m.boite((min(g * .8, g * 1.3), -4.6, 2.34), (max(g * .8, g * 1.3), -3.2, 2.56), gr); aile_(m, [(g * .05, -8.3, 1.75, 5.35, .7), (g * 3.1, -9.9, .8, 5.25, .7)], gr); feu_(m, (g * 8.95, -2.25, 1.8), "#ff2a1a" if g < 0 else "#1aff4a", .07); contour_(m, p, 9.0, 9.5, g * 1.05, g * 1.6, l=.02); texte_(m, p, "5V-TGJ", 13.3, 1.55, .20, g, NAVY, "uni")
    contour_(m, p, 3.75, 4.6, -.75, -2.05, l=.03); plaque_(m, p, 4.0, 4.3, -1.2, -1.36, "#18222a", "vitre", e=.02); drapeau_(m, p, 3.2, 1.25, 1, .2); aile_(m, [(0, -4.8, 4.0, 2.75, .5), (0, -5.7, 3.1, 3.15, .7), (0, -8.2, 1.9, 5.35, .7)], "#ffffff", "peint", True, [-1., -1.15, -2.], None); feu_(m, (0, -1, 2.95), "#ff2a1a", .07); feu_(m, (0, -10.1, 5.35), "#ffffff", .06); return m
def t_jet():
    m = M(); c = "#c9ced1"; m.tube([(0, 6.4, .26), (0, 6.5, 1.2)], .05, c, "dore", 8); [roue_(m, g * .12, 6.4, .24, .12) for g in (-1, 1)]; m.boite((-.1, 6.52, .75), (.1, 6.58, .92), "#fff6e0", "phare")
    for g in (-1, 1): x = g * 1.45; m.tube([(x, 0, .34), (x, 0, 1.18)], .075, c, "dore", 9); [roue_(m, x + k * .17, 0, .34, .19) for k in (-1, 1)]; m.tube([(x, 0, .8), (g * .7, 0, 1.1)], .04, c, n=6); m.f([(x + g * .32, -.45, .5), (x + g * .32, .45, .5), (x + g * .25, .45, 1.2), (x + g * .25, -.45, 1.2)], "#f0f2f3")
    volets_(m, [(0, 2.9, 4.4, 1.12, .9), (.9, 2.35, 3.7, 1.14, .9), (3.0, 1.0, 2.35, 1.32, .8), (8.9, -2.3, .85, 1.78, .8)], 1.1, 6.0, "#d3d8db", 2)
    # escalier de la porte avant gauche, déplié
    for i in range(5): y = 3.95 + 0; z = 1.18 - i * .235; m.boite((-1.05 - i * .22 - .24, 4.05, z - .05), (-1.05 - i * .22, 4.8, z), "#3a3f44")
    [m.f([(-.95, y, 1.2), (-2.2, y, .05), (-2.2, y, -.0 + .12), (-.95, y, 1.32)], "#f0f2f3") for y in (4.03, 4.82)]; return m
def av_helice():
    p = AV["helice"]; m = Avion_(); corps_(m, p, 28); gr = "#eceff0"; S = [(0, 2.05, 2.65, 3.95, .95), (4.7, 2.05, 2.6, 3.97, .95), (13.5, 1.35, 1.55, 4.25, .8)]
    m.tube([(0, 2.9, 3.72), (0, 1.6, 3.88), (0, -.4, 3.9), (0, -1.9, 3.72)], [(.3, .12), (1.0, .34), (1.0, .32), (.3, .1)], gr, n=16)
    for g in (-1, 1):
        aile_(m, [(g * x, *r) for x, *r in S], gr); x = g * 4.05; m.tube([(x, 4.35, 3.52), (x, 4.1, 3.5), (x, 3.3, 3.45), (x, 1.2, 3.5), (x, -1.2, 3.62), (x, -2.4, 3.8)], [(.30, .32), (.40, .44), (.50, .62), (.52, .66), (.40, .46), (.06, .08)], "#ffffff", "peint", 18, uv=lambda i: (-8., 0.)); m.boite((x - .26, 3.9, 2.84), (x + .26, 4.2, 3.06), "#1a1c1e"); m.tube([(x + g * .4, 1.2, 3.3), (x + g * .62, .7, 3.3)], .14, "#4a4f54", "dore", 10)
        m.tube([(g * 1.45, 1.5, 1.25), (g * 1.5, .6, 1.2), (g * 1.5, -.9, 1.2), (g * 1.4, -2.0, 1.35)], [(.1, .1), (.55, .55), (.55, .55), (.1, .1)], gr, n=14); aile_(m, [(g * .05, -13.1, 1.9, 7.45, .8), (g * 3.7, -13.6, 1.15, 7.5, .8)], gr); feu_(m, (g * 13.55, 1.3, 4.28), "#ff2a1a" if g < 0 else "#1aff4a", .08); contour_(m, p, 21.5, 22.3, g * .9, g * 1.95, l=.03); contour_(m, p, 4.1, 4.9, g * 1.0, g * 1.9, l=.03); drapeau_(m, p, 3.3, 1.2, g, .26); texte_(m, p, "5V-KPA", 19.3, 1.66, .28, g, NAVY, "uni")
    aile_(m, [(0, -6.6, 6.6, 3.55, .35), (0, -9.3, 4.4, 4.2, .7), (0, -12.7, 2.5, 7.45, .8)], "#ffffff", "peint", True, [-1., -1.15, -2.], None); feu_(m, (0, -2.5, 3.98), "#ff2a1a", .08); feu_(m, (0, -15.5, 4.0), "#ffffff", .07); return m
def t_helice():
    m = M(); c = "#c9ced1"; m.tube([(0, 9.3, .32), (0, 9.4, 1.4)], .07, c, "dore", 9); [roue_(m, g * .17, 9.3, .32, .17) for g in (-1, 1)]; m.boite((-.1, 9.45, .9), (.1, 9.52, 1.1), "#fff6e0", "phare")
    for g in (-1, 1): x = g * 2.05; m.tube([(x, 0, .46), (g * 1.6, 0, 1.2)], .1, c, "dore", 9); m.tube([(x - .25, 0, .46), (x + .25, 0, .46)], .06, c, n=7); [roue_(m, x + k * .24, 0, .46, .25) for k in (-1, 1)]
    volets_(m, [(0, 2.05, 2.65, 3.95, .95), (4.7, 2.05, 2.6, 3.97, .95), (13.5, 1.35, 1.55, 4.25, .8)], 1.6, 9.2, "#d3d8db", 3, .7, .34); return m
def av_pale(): # hélice à six pales, axe +y
    m = M(); m.tube([(0, -.05, 0), (0, .18, 0), (0, .42, 0), (0, .56, 0)], [.33, .31, .18, .02], "#dfe3e5", "dore", 18)
    for k in range(6): m.T = Matrix.Rotation(k * pi / 3, 4, "Y"); P = [(.25, .10, .05), (.55, .15, .09), (1.1, .17, .07), (1.65, .14, .045), (1.95, .07, .02)]; [m.f([(-b0, t0, r0), (b0, -t0, r0), (b1, -t1, r1), (-b1, t1, r1)], "#24282b" if r1 < 1.7 else "#f2c21a", lisse=True) for (r0, b0, t0), (r1, b1, t1) in zip(P, P[1:])]
    m.T = Matrix(); return m
# ------------------------------------------------------------------ postes de pilotage
def ecran_vol(m, x, y, z, w, h, genre, pen=.16): # écran face au pilote (vers -y), à peine incliné
    f = lambda a, b, e=0.: (x + a, y + b * pen - e, z + b); m.f([f(-w - .02, -h - .02, -.004), f(w + .02, -h - .02, -.004), f(w + .02, h + .02, -.004), f(-w - .02, h + .02, -.004)], "#08090a"); q = lambda a0, a1, b0, b1, c, e=.004: m.f([f(a0, b0, e), f(a1, b0, e), f(a1, b1, e), f(a0, b1, e)], c, "lumiere")
    if genre == "pfd": q(-w * .6, w * .5, -h * .7, 0, "#6a4420"); q(-w * .6, w * .5, 0, h * .8, "#1f6ab8"); q(-w * .6, w * .5, -.002, .002, "#ffffff", .006); [q(-.03, .03, k * h * .2 - .001, k * h * .2 + .001, "#e8eef2", .006) for k in (-3, -2, -1, 1, 2, 3)]; q(-w * .45, -w * .15, -.004, .004, "#ffd21a", .008); q(w * .08, w * .38, -.004, .004, "#ffd21a", .008); q(-w * .95, -w * .68, -h * .8, h * .8, "#2b3238"); q(w * .6, w * .92, -h * .8, h * .8, "#2b3238"); [q(-w * .93, -w * .8, k * h * .18 - .001, k * h * .18 + .001, "#e8eef2", .007) for k in range(-4, 5)]; [q(w * .62, w * .72, k * h * .18 - .001, k * h * .18 + .001, "#e8eef2", .007) for k in range(-4, 5)]
    elif genre == "nd": q(-w, w, -h, h, "#05080c"); [m.f([f(w * .85 * r * cos(a), -h * .6 + h * 1.4 * r * sin(a), .006), f(w * .85 * r * cos(a + .2), -h * .6 + h * 1.4 * r * sin(a + .2), .006), f(w * .83 * r * cos(a + .2), -h * .6 + h * 1.36 * r * sin(a + .2), .006), f(w * .83 * r * cos(a), -h * .6 + h * 1.36 * r * sin(a), .006)], "#dfe8ee", "lumiere") for r in (1., .55) for a in [k * .2 for k in range(1, 15)]]; q(-.003, .003, -h * .6, h * .7, "#3af06a", .007); q(-.02, .02, -h * .62, -h * .58, "#ffd21a", .008)
    else: q(-w, w, -h, h, "#05080c"); [q(-w * .8 + i * w * .9, -w * .8 + i * w * .9 + w * .5, -h * .2 + j * h * .55, -h * .2 + j * h * .55 + .008, ("#3af06a", "#dfe8ee", "#3af06a")[j + 1 if j < 1 else 2], .006) for i in range(2) for j in (-1, 0, 1)]; [q(-w * .8, w * (.2 + .15 * k), -h * .85 + k * .02, -h * .85 + k * .02 + .007, "#3ab0f0", .006) for k in range(3)]
def poste_(k): # coque intérieure, vitres ouvertes, tableau de bord, deux sièges, manettes
    p = AV[k]; m = M(); R, zf, xs, w = p["R"], p["plancher"], p["xs"], p["larg"]; n0 = p["nez"]; q = p["Ln"] / 6.4; Y = lambda d: n0 - d * q if k != "jet" else n0 - d * .74; zw = zf + .99; zt = zf + 1.66 if k != "jet" else zf + 1.50; gris, fonc = "#8d979d", "#2a2e32"; w0 = R[0] * .90
    B = [(-w0, Y(4.5)), (-w0 * .97, Y(3.5)), (-w0 * .74, Y(2.35)), (-w0 * .38, Y(1.85)), (0, Y(1.74)), (w0 * .38, Y(1.85)), (w0 * .74, Y(2.35)), (w0 * .97, Y(3.5)), (w0, Y(4.5))]; H = [(x * .80, y - .50 * q * (1.3 if 0 < i < 8 else 0)) for i, (x, y) in enumerate(B)]; b = [(*v, zw) for v in B]; h = [(*v, zt) for v in H]
    for i in range(8):
        x0, y0 = B[i]; x1, y1 = B[i + 1]; m.f([(x0, y0, zf), (x1, y1, zf), b[i + 1], b[i]], gris); i in (0, 7) and m.f([b[i], b[i + 1], h[i + 1], h[i]], gris); m.tube([b[i], b[i + 1]], .035, "#3a4046", n=6); m.tube([h[i], h[i + 1]], .05, "#a9b2b7", n=6); m.f([h[i], h[i + 1], (0, h[i + 1][1] - .5, zt + .14), (0, h[i][1] - .5, zt + .14)], "#c3cacd")
    for i in (1, 2, 4, 6, 7): m.tube([b[i], h[i]], .040 if i != 4 else .03, "#3a4046", n=6)
    yb = Y(4.5); ya = Y(4.5) - (1.1 if k != "jet" else .5); m.f([(-w0, ya, zf), (w0, ya, zf), (w0, ya, zt + .2), (-w0, ya, zt + .2)][::-1], "#a3acb1"); [m.f([(g * w0, yb, zf), (g * w0, ya, zf), (g * w0 * .8, ya, zt), (g * w0 * .8, yb, zt)], gris) for g in (-1, 1)]; m.f([(-w0 * .8, yb, zt), (w0 * .8, yb, zt), (w0 * .8, ya, zt + .1), (-w0 * .8, ya, zt + .1)], "#c3cacd"); m.boite((-.34, ya + .01, zf), (.34, ya + .05, zt - .05), "#7f898e"); m.f([(-w0, ya, zf), (w0, ya, zf), (w0, Y(1.7), zf), (-w0, Y(1.7), zf)], "#3a3f44", "rideau")
    yp = Y(2.62); zp = zw - .15 # visière noire, écrans, panneau autopilote
    m.f([(-w0 * .86, yp - .02, zp), (w0 * .86, yp - .02, zp), (w0 * .70, Y(1.95), zp + .05), (-w0 * .70, Y(1.95), zp + .05)], "#17191b", "rideau"); m.f([(-w0 * .86, yp - .02, zp), (-w0 * .86, yp + .10, zp - .62), (w0 * .86, yp + .10, zp - .62), (w0 * .86, yp - .02, zp)], "#4a5359"); m.boite((-.34, yp - .10, zp), (.34, yp + .08, zp + .085), "#3a4046"); [m.boite((-.29 + i * .10, yp - .105, zp + .035), (-.23 + i * .10, yp - .10, zp + .065), "#ffb03a", "lumiere") for i in range(6)]; [m.tube([(-.26 + i * .10, yp - .125, zp + .018), (-.26 + i * .10, yp - .10, zp + .018)], .011, "#c9cdcf", n=8) for i in range(6)]
    e = .115 if k != "jet" else .125; ze = zp - .17
    for g in (-1, 1): ecran_vol(m, g * xs - e * 1.08, yp - .035, ze, e, .115, "pfd"); ecran_vol(m, g * xs + e * 1.08, yp - .035, ze, e, .115, "nd")
    if k != "jet": ecran_vol(m, 0, yp - .035, ze + .0, .115 if k == "ligne" else .10, .115, "eng"); k == "ligne" and ecran_vol(m, 0, yp + .005, ze - .28, .115, .11, "eng")
    m.boite((-.16, Y(4.0), zf), (.16, yp + .1, zf + .52), "#5a646a"); m.boite((-.15, Y(3.9), zf + .52), (.15, yp, zf + .56), "#3a4046"); [(m.boite((u - .012, Y(3.0) - .03, zf + .56), (u + .012, Y(3.0) + .03, zf + .70), "#c9cdcf"), m.boite((u - .035, Y(3.0) - .03, zf + .70), (u + .035, Y(3.0) + .03, zf + .74), "#17191b")) for u in (-.05, .05)]; m.boite((.10, Y(3.25), zf + .56), (.135, Y(3.15), zf + .66), "#e8ecee"); [m.boite((-.13 + i * .055, Y(3.7) + j * .07, zf + .56), (-.10 + i * .055, Y(3.7) + j * .07 + .035, zf + .575), ("#dfe3e5", "#3af06a", "#ffb03a")[(i * 3 + j) % 7 % 3], "lumiere" if (i + j) % 3 == 0 else "uni") for i in range(5) for j in range(3)]
    yo = H[4][1] - .30; m.boite((-.26, yo - .62, zt + .02), (.26, yo, zt + .13), "#5a646a"); [m.boite((-.22 + i * .075, yo - .56 + j * .085, zt + .008), (-.18 + i * .075, yo - .52 + j * .085, zt + .025), ("#dfe3e5", "#dfe3e5", "#3af06a", "#ffb03a", "#3ab0f0")[(i * 2 + j * 3) % 5], "lumiere" if (i * 2 + j * 3) % 5 > 1 else "uni") for i in range(6) for j in range(6)]
    for g in (-1, 1): # sièges, palonniers, manches
        x, y = g * xs, Y(3.95); m.T = Matrix.Translation((x, y, zf)) @ Matrix.Rotation(0, 4, "Z"); doux_(m, (-.23, -.2, .34), (.23, .26, .47), "#2f3a48", r=.05); doux_(m, (-.22, -.34, .45), (.22, -.2, 1.08), "#2f3a48", r=.05); doux_(m, (-.13, -.36, 1.10), (.13, -.25, 1.28), "#2f3a48", r=.04); m.boite((-.18, -.18, 0), (.18, .2, .34), "#4a5359"); [m.boite((g2 * .27 - .03, -.22, .62), (g2 * .27 + .03, .12, .67), "#24282b") for g2 in (-1, 1)]; m.T = Matrix()
        if k == "ligne": m.boite((g * (w0 - .12) - .10, Y(3.6), zf + .5), (g * (w0 - .12) + .10, Y(2.7), zf + .62), "#5a646a"); m.tube([(g * (w0 - .16), Y(3.0), zf + .62), (g * (w0 - .16), Y(3.0) + .03, zf + .80)], [.028, .034], "#17191b", n=9)
        else: yy = Y(3.15); m.tube([(x, yp + .05, zf + .50), (x, yy, zf + .66)], .03, "#3a4046", n=8); m.tube([(x - .17, yy, zf + .80), (x - .16, yy - .02, zf + .67), (x, yy, zf + .64), (x + .16, yy - .02, zf + .67), (x + .17, yy, zf + .80)], .022, "#17191b", n=7)
        [m.boite((x + u - .05, yp + .06, zf + .08), (x + u + .05, yp + .09, zf + .24), "#8b9196") for u in (-.12, .12)]
    return m
def c_ligne(): return poste_("ligne")
def c_jet(): return poste_("jet")
def c_helice(): return poste_("helice")
for f_ in (av_ligne, t_ligne, av_jet, t_jet, av_helice, t_helice, av_pale, c_ligne, c_jet, c_helice): chez_place(f_)
