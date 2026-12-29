# Ville procédurale de Lomé Driving : maisons, boutiques, immeubles, arbres et une ville d'exemple, tout en code (Blender)
#
#   python outils/ville_procedurale.py                       fabrique le kit, l'écrit dans index.html et enregistre ville.blend
#   python outils/ville_procedurale.py --graine 7            autre tirage : autres maisons, autres arbres
#   python outils/ville_procedurale.py --depuis ville.blend  reprend le kit modifié à la main dans Blender et l'envoie dans le jeu
#
# Dans ville.blend : la collection KIT contient un objet par modèle (« maison_1 », « arbre_2 »...) et KIT_LOIN sa version simple,
# vue de loin (« maison_1__loin »). Pour ajouter un modèle, il suffit de poser un objet dans KIT avec un nom de la même famille
# (« maison_9 ») : le jeu le tire au sort avec les autres. Sans version simple, elle est fabriquée automatiquement.
# Unités : mètres, z vers le haut, façade tournée vers -Y, pied du modèle à l'origine.
import bpy, bmesh, sys, os, re, json, base64, random
import numpy as np
from math import sin, cos, pi, radians, sqrt, atan2
from mathutils import Vector, Matrix, noise

ICI = os.path.dirname(os.path.abspath(__file__))
# matière : couleur et nature (0 simple, 1 mur teinté au hasard dans le jeu, 2 feuille translucide, 3 vitre, 4 tôle ondulée, 5 masse de feuillage)
MAT = dict(mur=("#ffffff", 1), mur2=("#e9e2d6", 0), beton=("#b9b4aa", 0), soubassement=("#8d8377", 0), dalle=("#a7a39b", 0), tole=("#a5adb3", 4), tole_rouge=("#a8553c", 4),
    tole_bleue=("#4f7fa8", 4), bois=("#7a4f2e", 0), bois_clair=("#a87a4b", 0), vert=("#3f7d5a", 0), bleu=("#2f6ea5", 0), blanc=("#f4f1ea", 0), noir=("#23252a", 0), metal=("#6d747d", 0),
    vitre=("#33506a", 3), vitre_tour=("#3f6b8c", 3), enseigne=("#e8784e", 0), enseigne2=("#2f6ea5", 0), enseigne3=("#f2b53d", 0), chaume=("#b8965a", 0), chaume2=("#a07f49", 0), terre=("#b98a5e", 0),
    tronc=("#6b4a2f", 0), tronc_palmier=("#8d7355", 0), tronc_baobab=("#9a8876", 0), feuille=("#4f9a3c", 2), feuille2=("#6db04a", 2), feuille_sombre=("#2f6b30", 5), feuille_ombre=("#275a2b", 5),
    palme=("#4b9b3f", 2), palme2=("#76b04a", 2), fleur=("#e8482c", 2), fleur2=("#f2703a", 2), masse_fleur=("#b5392a", 5), aiguille=("#2c6a48", 5), aiguille2=("#37805a", 5), neige=("#f4f8ff", 0),
    noix=("#8a9a3a", 0), roche=("#a27a5a", 0), roche2=("#8a6448", 0), roche_grise=("#8f9096", 0), cactus=("#4f8a45", 5), cactus2=("#5f9a50", 5), orange=("#f08a24", 0), rouge=("#d8342c", 0), jaune=("#f2c53d", 0), lampe=("#fff3cf", 0), panneau=("#1d2f52", 3))

TEINTES = ["#f3e3c3", "#e9c9a0", "#cfe0d8", "#f0cfbf", "#ece8dc", "#c9dbe8", "#f2e2a2", "#e2a98a", "#f7f4ec", "#d8c3a5"]

# --------------------------------------------------------------------------------------------- outils de construction
class M:
    """maillage en cours : une liste de faces (points, matière, lissée)"""
    def __init__(s, det=True): s.F = []; s.det = det; s.T = Matrix()
    def face(s, P, mat, lisse=False): s.F.append(([s.T @ Vector(p) for p in P], mat, lisse))
    def pave(s, c, t, mat, sans="b", rot=0):
        """boîte posée : c = centre du dessous, t = tailles ; sans = faces inutiles (b dessous, h dessus, g, d, a avant, r arrière)"""
        x, y, z = c; a, b, h = t[0] / 2, t[1] / 2, t[2]; R = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
        p = [R @ Vector(q) for q in [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]]
        for k, f in dict(b=(3, 2, 1, 0), h=(4, 5, 6, 7), a=(0, 1, 5, 4), d=(1, 2, 6, 5), r=(2, 3, 7, 6), g=(3, 0, 4, 7)).items():
            if k not in sans: s.face([p[i] for i in f], mat)
    def tube(s, P, r, mat, n=6, bout=True):
        """tube le long des points P ; r : rayon ou liste de rayons"""
        A = []; r = r if isinstance(r, (list, tuple)) else [r] * len(P)
        for i, p in enumerate(P):
            t = (Vector(P[min(i + 1, len(P) - 1)]) - Vector(P[max(i - 1, 0)])).normalized(); u = t.cross(Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))).normalized(); v = t.cross(u)
            A.append([Vector(p) + (u * cos(2 * pi * k / n) + v * sin(2 * pi * k / n)) * r[i] for k in range(n)])
        for a, b in zip(A, A[1:]):
            for k in range(n): s.face([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], mat, True)
        if bout: s.face(A[-1], mat)
    def cone(s, c, r0, r1, h, mat, n=12, dent=0, bout=False):
        a = [(c[0] + cos(2 * pi * k / n) * r0 * (1 - dent * (k % 2)), c[1] + sin(2 * pi * k / n) * r0 * (1 - dent * (k % 2)), c[2] + dent * (k % 2) * r0 * .35) for k in range(n)]; b = [(c[0] + cos(2 * pi * k / n) * r1, c[1] + sin(2 * pi * k / n) * r1, c[2] + h) for k in range(n)]
        for k in range(n):
            if r1 < 1e-3: s.face([a[k], a[(k + 1) % n], b[0]], mat, not dent)
            else: s.face([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], mat, not dent)
        if bout: s.face(b, mat)
    def boule(s, c, r, mat, sub=1, bosse=.18, R=random, sz=(1, 1, 1)):
        """boule bosselée ; renvoie ses points et normales, pour y accrocher des feuilles"""
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); g = Vector((R.random(), R.random(), R.random())) * 50; out = []
        for v in b.verts: v.co *= 1 + bosse * noise.noise(v.co * 1.7 + g) * 2
        for v in b.verts: v.co = Vector((v.co.x * r * sz[0], v.co.y * r * sz[1], v.co.z * r * sz[2])) + Vector(c)
        for f in b.faces: s.face([v.co.copy() for v in f.verts], mat, sub > 0)
        out = [(v.co.copy(), (v.co - Vector(c)).normalized()) for v in b.verts]; b.free(); return out

def feuilles(m, c, r, n, mats, R, taille=(.55, 1.0), sz=(1, 1, 1), plonge=.25):
    """feuilles pliées en deux sur leur nervure, posées autour d'une boule de feuillage"""
    for i in range(n):
        z = 1 - (2 * i + 1) / n * .92; a = i * 2.39996 + R.uniform(-.3, .3); q = sqrt(max(0, 1 - z * z)); d = Vector((q * cos(a) * sz[0], q * sin(a) * sz[1], z * sz[2])); p = Vector(c) + d * r * R.uniform(.9, 1.12); d.normalize()
        t = d.cross(Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))).normalized(); t = (t + d * R.uniform(.1, .7) - Vector((0, 0, plonge))).normalized(); u = t.cross(d).normalized(); nn = u.cross(t); L = R.uniform(*taille); w = L * R.uniform(.24, .34); mat = R.choice(mats)
        e, k = p + t * L, p + t * L * .42 - nn * L * .1
        m.face([p, k + u * w, e], mat); m.face([p, e, k - u * w], mat)

def baie(m, o, u, w, h, volets=None, cadre="blanc", vitre="vitre", prof=.07):
    """fenêtre : o = coin bas gauche sur le mur, u = direction vers la droite vue de dehors"""
    o, u = Vector(o), Vector(u); n = Vector((u.y, -u.x, 0)); z = Vector((0, 0, 1)); q = n * .02
    m.face([o + q, o + u * w + q, o + u * w + z * h + q, o + z * h + q], vitre)
    if not m.det: return
    e = .09
    for a, b, c, d in [((0, 0), (w, 0), (w - e, e), (e, e)), ((w, 0), (w, h), (w - e, h - e), (w - e, e)), ((w, h), (0, h), (e, h - e), (w - e, h - e)), ((0, h), (0, 0), (e, e), (e, h - e))]:
        P = [o + u * x + z * y + n * prof for x, y in (a, b, c, d)]; m.face(P, cadre)
        A, B = o + u * a[0] + z * a[1], o + u * b[0] + z * b[1]; m.face([A, B, B + n * prof, A + n * prof], cadre)
    m.face([o + u * (w / 2 - .03) + n * .05, o + u * (w / 2 + .03) + n * .05, o + u * (w / 2 + .03) + z * h + n * .05, o + u * (w / 2 - .03) + z * h + n * .05], cadre)
    if volets:   # persiennes ouvertes de chaque côté
        for x in (-w * .46 - .04, w + .04):
            for k in range(3):
                y0, y1 = h * k / 3 + .03, h * (k + 1) / 3 - .03; a = o + u * x + z * y0 + n * .05
                m.face([a, a + u * w * .46, a + u * w * .46 + z * (y1 - y0) + n * .05, a + z * (y1 - y0) + n * .05], volets)

def porte(m, o, u, w, h, mat="bois"):
    o, u = Vector(o), Vector(u); n = Vector((u.y, -u.x, 0)); z = Vector((0, 0, 1))
    m.face([o + n * .03, o + u * w + n * .03, o + u * w + z * h + n * .03, o + z * h + n * .03], mat)
    if m.det:
        for x0, y0, x1, y1 in [(.12, .15, w - .12, h * .45), (.12, h * .52, w - .12, h - .14)]: m.face([o + u * x + z * y + n * .06 for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], "bois_clair" if mat == "bois" else "blanc")

def garde(m, a, b, h=1, mat="metal"):
    """garde-corps entre deux points"""
    a, b = Vector(a), Vector(b); L = (b - a).length; z = Vector((0, 0, 1)); d = (b - a) / L; n = Vector((-d.y, d.x, 0)) * .03
    for y in (h - .06, .12): m.face([a + z * y, b + z * y, b + z * (y + .07), a + z * (y + .07)], mat)
    m.face([a + z * h - n, b + z * h - n, b + z * h + n, a + z * h + n], mat)
    if m.det:
        for i in range(int(L / .32) + 1): p = a + d * min(L, i * .32); m.face([p + z * .1 - d * .025, p + z * .1 + d * .025, p + z * h + d * .025, p + z * h - d * .025], mat)

def toit2(m, L, P, z, pente, deb, mat, mur="mur"):
    """toit à deux pans, faîtage le long de x"""
    H = P / 2 * pente; a, b = L / 2 + deb, P / 2 + deb; zb = z - deb * pente; e = .1
    for s in (-1, 1):
        A, B, C, D = (-a * s, b * -s, zb), (a * s, b * -s, zb), (a * s, 0, z + H), (-a * s, 0, z + H)
        m.face([(x, y, h + e) for x, y, h in (A, B, C, D)], mat)
        if m.det: m.face([A, B, (B[0], B[1], B[2] + e), (A[0], A[1], A[2] + e)], "blanc"); m.face([D, C, B, A], "bois_clair")
        m.face([(s * L / 2, -s * P / 2, z), (s * L / 2, s * P / 2, z), (s * L / 2, 0, z + H)], mur)
        if m.det:
            for t in (-1, 1): m.face([(s * a, 0, z + H), (s * a, t * b, zb), (s * a, t * b, zb + .22), (s * a, 0, z + H + .22)], "blanc")
    if m.det: m.pave((0, 0, z + H + .06), (2 * a, .3, .1), mat)
    return z + H

def toit4(m, L, P, z, pente, deb, mat):
    """toit à quatre pans"""
    a, b = L / 2 + deb, P / 2 + deb; H = b * pente; f = max(.05, a - b); zb = z - .02
    c = [(-a, -b, zb), (a, -b, zb), (a, b, zb), (-a, b, zb)]; g, d = (-f, 0, zb + H), (f, 0, zb + H)
    m.face([c[0], c[1], d, g], mat); m.face([c[1], c[2], d], mat); m.face([c[2], c[3], g, d], mat); m.face([c[3], c[0], g], mat)
    if m.det:
        for i in range(4): A, B = c[i], c[(i + 1) % 4]; m.face([(A[0], A[1], A[2] - .22), (B[0], B[1], B[2] - .22), B, A], "blanc")
        m.face([(x, y, h - .2) for x, y, h in c[::-1]], "bois_clair")
    return zb + H

def citerne(m, x, y, z):
    """réserve d'eau sur le toit, comme partout à Lomé"""
    if m.det: m.pave((x, y, z), (1.3, 1.3, .5), "beton")
    m.cone((x, y, z + (.5 if m.det else 0)), .62, .62, 1.2, "noir", 10 if m.det else 6); m.cone((x, y, z + (1.7 if m.det else 1.2)), .62, .15, .3, "noir", 10 if m.det else 6, bout=True)

def acrotere(m, L, P, z, h=.7, mat="mur"):
    for x, y, a, b in [(0, -P / 2 + .1, L, .2), (0, P / 2 - .1, L, .2), (-L / 2 + .1, 0, .2, P - .4), (L / 2 - .1, 0, .2, P - .4)]: m.pave((x, y, z), (a, b, h), mat)

# --------------------------------------------------------------------------------------------- bâtiments
def maison(R, det, v):
    """maison basse : terrasse couverte, persiennes, toit de tôle"""
    m = M(det); L, P, H = R.uniform(10, 13), R.uniform(7.5, 9), 3.2; tole = ["tole", "tole_rouge", "tole_bleue"][v % 3]; vol = ["vert", "bleu", "bois"][v % 3]
    m.pave((0, 0, 0), (L + .3, P + .3, .45), "soubassement"); m.pave((0, 0, .45), (L, P, H), "mur", "bh"); z = .45 + H; y = -P / 2; t = 2.2
    if v % 2: haut = toit4(m, L, P, z, .5, .7, tole)
    else: haut = toit2(m, L, P, z, .42, .7, tole)
    # terrasse
    m.pave((0, y - t / 2, 0), (L * .72, t, .4), "dalle")
    if det:
        m.pave((-L * .1, y - t - .3, 0), (1.8, .6, .2), "dalle")
        for i in range(4): m.pave((-L * .34 + i * L * .2267, y - t + .15, .4), (.24, .24, H - .55), "blanc", "bh")
        garde(m, (-L * .34, y - t + .15, .4), (-L * .113, y - t + .15, .4), .9, "blanc"); garde(m, (L * .113, y - t + .15, .4), (L * .34, y - t + .15, .4), .9, "blanc")
    m.face([(-L * .38, y - t - .3, z - .62), (L * .38, y - t - .3, z - .62), (L * .38, y + .1, z - .1), (-L * .38, y + .1, z - .1)], tole)
    u = (1, 0, 0); porte(m, (-.55 - L * .1, y, .45), u, 1.1, 2.2)
    for x in (-L * .4, L * .1, L * .3): baie(m, (x, y, 1.35), u, 1.15, 1.3, vol if x != L * .1 else None)
    for x in (-L * .3, L * .15): baie(m, (x + 1.1, P / 2, 1.4), (-1, 0, 0), 1.1, 1.2, vol)
    for s in (-1, 1): baie(m, (s * L / 2, .55 * s * -1, 1.4), (0, s, 0), 1.1, 1.2, vol)
    if det:   # claustras, climatiseur, antenne
        for i in range(5): m.pave((L * .45 - .1 - i * .28, y - .04, 2.75), (.2, .1, .3), "soubassement", "br")
        m.pave((L / 2 + .2, 1.6, 2), (.35, .8, .55), "blanc", ""); m.tube([(-L * .3, 1, haut - .8), (-L * .3, 1, haut + 1.6)], .03, "metal", 4)
        for k in range(3): m.pave((-L * .3, 1, haut + 1 + k * .22), (1 - k * .2, .03, .03), "metal", "")
    return m, (L, P, haut)

def villa(R, det, v):
    """villa à étage : balcon, toit-terrasse, citerne"""
    m = M(det); L, P = R.uniform(10, 12.5), R.uniform(8.5, 10); H = 3.1; ga = v % 2
    m.pave((0, 0, 0), (L + .3, P + .3, .3), "soubassement"); m.pave((0, 0, .3), (L, P, H), "mur", "bh"); z = .3 + H
    m.pave((0, -.35, z), (L + .4, P + 1.1, .25), "blanc", ""); m.pave((L * .06, .3, z + .25), (L * .88, P - .8, H), "mur", "bh"); z2 = z + .25 + H
    m.pave((L * .06, .3, z2), (L * .88 + .6, P - .2, .22), "blanc", ""); m.T = Matrix.Translation((L * .06, .3, 0)); acrotere(m, L * .88, P - .8, z2 + .22, .75); m.T = Matrix(); y = -P / 2; y2 = .3 - (P - .8) / 2; u = (1, 0, 0)
    # balcon
    m.pave((L * .2, y - .9, z), (L * .55, 1.7, .22), "blanc", ""); garde(m, (L * .2 - L * .27, y - 1.7, z + .22), (L * .2 + L * .27, y - 1.7, z + .22), 1, ["metal", "blanc"][ga])
    if det:
        for s in (-1, 1): garde(m, (L * .2 + s * L * .27, y - 1.7, z + .22), (L * .2 + s * L * .27, y2, z + .22), 1, ["metal", "blanc"][ga]); m.pave((L * .2 + s * L * .25, y - 1.55, 0), (.3, .3, z), "blanc", "bh")
    for x in (L * .02, L * .26): baie(m, (x, y2, z + .3), u, 1.5, 2.2, None, "blanc")
    baie(m, (-L * .3, y2, z + 1.1), u, 1.3, 1.3, "bois"); porte(m, (L * .04, y, .3), u, 1.2, 2.3); baie(m, (L * .24, y, 1.2), u, 1.4, 1.3, "bois")
    # garage ou grande baie
    if ga:
        m.face([(-L * .43, y - .03, .1), (-L * .43 + 3, y - .03, .1), (-L * .43 + 3, y - .03, 2.6), (-L * .43, y - .03, 2.6)], "metal")
        if det:
            for k in range(5): m.pave((-L * .43 + 1.5, y - .05, .3 + k * .46), (3, .05, .05), "noir", "r")
    else: baie(m, (-L * .4, y, .9), u, 2.4, 1.7)
    for s in (-1, 1):
        for zz in (1.3, z + 1.2):
            for yy in (-1.5, 1.8): baie(m, (s * (L / 2 if zz < 3 else L * .44) + (0 if zz < 3 else L * .06), yy - s * .6, zz), (0, s, 0), 1.2, 1.3, "bois" if zz > 3 and det else None)
    for x in (-L * .25, L * .3):
        for zz, yy in ((1.3, P / 2), (z + 1.2, .3 + (P - .8) / 2)): baie(m, (x + .6, yy, zz), (-1, 0, 0), 1.2, 1.3)
    citerne(m, L * .3, P * .2, z2 + .22)
    if det: m.pave((-L * .15, P * .2, z2 + .22), (2.2, 2.4, 2.1), "mur", "b"); m.pave((-L * .15, P * .2, z2 + 2.32), (2.6, 2.8, .14), "blanc", "")
    return m, (L, P + 1.5, z2 + 2)

def boutique(R, det, v):
    """boutique de quartier : enseigne, auvent, rideaux métalliques"""
    m = M(det); n = 2 + v % 2; L, P, H = 3.7 * n, R.uniform(6, 7.5), 3.5; y = -P / 2; en = ["enseigne", "enseigne2", "enseigne3"][v % 3]
    m.pave((0, -.4, 0), (L + .2, P + 1.6, .22), "dalle"); m.pave((0, 0, .22), (L, P, H), "mur", "bh"); z = .22 + H; m.pave((0, 0, z), (L + .3, P + .3, .18), "blanc", ""); acrotere(m, L, P, z + .18, .4)
    m.pave((0, y - .12, z - .25), (L, .22, 1.3), en, ""); m.pave((0, y - .26, z + .05), (L * .8, .06, .55), "blanc", "r")
    m.face([(-L / 2, y - 1.9, z - .95), (L / 2, y - 1.9, z - .95), (L / 2, y, z - .4), (-L / 2, y, z - .4)], ["tole", "tole_rouge", "tole_bleue"][v % 3])
    for i in range(n):
        x = -L / 2 + 3.7 * i + 1.85; ouvert = (i + v) % 3
        m.face([(x - 1.35, y - .03, .25), (x + 1.35, y - .03, .25), (x + 1.35, y - .03, 2.6), (x - 1.35, y - .03, 2.6)], "noir" if ouvert else "metal")
        if det:
            for s in (-1, 1): m.pave((x + s * 1.42, y - .08, .22), (.14, .16, 2.5), "blanc", "br")
            if ouvert: # comptoir garni
                m.pave((x, y - .35, .22), (2.3, .5, .95), "bois", "r"); m.pave((x, y - .06, 2.2), (2.7, .1, .4), "metal", "r")
                for k in range(7): m.boule((x - .9 + k * .3, y - .35, 1.27), .12, R.choice(["orange", "rouge", "jaune", "vert"]), 0, 0, R)
            else:
                for k in range(8): m.pave((x, y - .05, .45 + k * .27), (2.7, .04, .04), "noir", "r")
    if det:
        for s in (-1, 1): m.pave((s * (L / 2 - .1), y - 1.8, .22), (.09, .09, z - 1.2), "metal", "bh")
        m.pave((L / 2 - 1.2, y - .8, .22), (1.5, .35, .42), "bois_clair", "")
    for s in (-1, 1): baie(m, (s * L / 2, -.5 * s, 1.5), (0, s, 0), 1, 1)
    baie(m, (.6, P / 2, 1.5), (-1, 0, 0), 1.2, 1)
    return m, (L, P + 1.6, z + 1.1)

def immeuble(R, det, v):
    """petit immeuble : commerces en bas, balcons aux étages"""
    n = [3, 5, 7][v % 3]; m = M(det); L, P, H = [15, 17, 16][v % 3], 12, 3.2; y = -P / 2; nb = 5; pas = L / nb
    m.pave((0, 0, 0), (L + .3, P + .3, .25), "soubassement"); m.pave((0, 0, .25), (L, P, .25 + n * H + .6), "mur", "bh"); Z = .5 + n * H + .6
    for i in range(nb): # rez-de-chaussée
        x = -L / 2 + pas * (i + .5)
        if i == nb // 2: porte(m, (x - .8, y, .25), (1, 0, 0), 1.6, 2.5, "noir")
        else: m.face([(x - pas * .4, y - .03, .3), (x + pas * .4, y - .03, .3), (x + pas * .4, y - .03, 2.7), (x - pas * .4, y - .03, 2.7)], ["metal", "vitre", "bleu", "vitre"][(i + v) % 4])
    m.pave((0, y - .15, 2.95), (L, .3, .55), ["enseigne2", "enseigne3", "enseigne"][v % 3], "")
    for e in range(1, n):
        z = .5 + e * H + .3
        m.pave((0, 0, z - .12), (L + .24, P + .24, .22), "blanc", "bh" if det else "bhdgr")
        for i in range(nb):
            x = -L / 2 + pas * (i + .5); bal = (i % 2 == 1) if v % 2 else i in (0, 2, 4)
            if bal:
                m.pave((x, y - .65, z), (pas * .92, 1.3, .18), "blanc", "r"); garde(m, (x - pas * .45, y - 1.25, z + .18), (x + pas * .45, y - 1.25, z + .18), .95, ["metal", "blanc", "bleu"][v % 3]); baie(m, (x - .9, y, z + .2), (1, 0, 0), 1.8, 2.2)
                if det:
                    for s in (-1, 1): m.face([(x + s * pas * .45, y - 1.25, z + .18), (x + s * pas * .45, y, z + .18), (x + s * pas * .45, y, z + 1.1), (x + s * pas * .45, y - 1.25, z + 1.1)], "blanc")
            else:
                baie(m, (x - .65, y, z + 1), (1, 0, 0), 1.3, 1.35)
                if det and (i + e + v) % 3 == 0: m.pave((x + 1, y - .18, z + .4), (.75, .32, .5), "blanc", "r")
        for s in (-1, 1):
            for yy in (-3.5, 0, 3.5): baie(m, (s * L / 2, yy - s * .6, z + 1), (0, s, 0), 1.2, 1.35)
        for i in range(0, nb, 1 if det else 2): baie(m, (-L / 2 + pas * (i + .5) + .6, P / 2, z + 1), (-1, 0, 0), 1.2, 1.35)
    m.pave((0, 0, Z - .02), (L, P, .05), "dalle", "b"); acrotere(m, L, P, Z, .9); m.pave((-L * .2, 1.5, Z), (3, 3.4, 2.5), "mur", "b"); citerne(m, L * .25, 2, Z); citerne(m, L * .36, 2, Z)
    return m, (L, P + 2.4, Z + 2.6)

def tour(R, det, v):
    """tour du centre : façades vitrées, bandeaux de béton"""
    n = [13, 18][v % 2]; m = M(det); L, P, H = [19, 22][v % 2], [19, 16][v % 2], 3.5; Z = 5 + n * H
    m.pave((0, 0, 0), (L + 5, P + 5, .4), "dalle"); m.pave((0, 0, .4), (L + 2.4, P + 2.4, 4.6), "vitre_tour", "bh"); m.pave((0, 0, 4.8), (L + 3.4, P + 3.4, .7), "blanc", "")
    for s in (-1, 1):
        for t in (-1, 1): m.pave((s * L / 2 * .97, t * P / 2 * .97, .4), (1.1, 1.1, Z), "mur", "b")
        if v % 2 == 0: m.pave((0, s * P / 2, .4), (2.4, .7, Z), "mur", "b");
    m.pave((0, 0, 5), (L, P, n * H), "vitre_tour", "bh")
    for e in range(1, n + 1, 1 if det else 3): m.pave((0, 0, 5 + e * H - .5), (L + .5, P + .5, .75), "mur" if e % 6 else "blanc", "" if det else "bh")
    if det:
        for i in range(1, 7):
            for s in (-1, 1): x = -L / 2 + i * L / 7; m.face([(x - .06 * s, s * (P / 2 + .12), 5), (x + .06 * s, s * (P / 2 + .12), 5), (x + .06 * s, s * (P / 2 + .12), Z), (x - .06 * s, s * (P / 2 + .12), Z)][::-1 if s > 0 else 1], "metal")
            for s in (-1, 1): y = -P / 2 + i * P / 7; m.face([(s * (L / 2 + .12), y - .06, 5), (s * (L / 2 + .12), y + .06, 5), (s * (L / 2 + .12), y + .06, Z), (s * (L / 2 + .12), y - .06, Z)], "metal")
        m.pave((0, -P / 2 - 2.4, 3.2), (5, 2.6, .25), "blanc", ""); m.tube([(L * .2, 0, Z + 3), (L * .2, 0, Z + 11)], [.18, .05], "metal", 5)
    m.pave((0, 0, Z), (L + .5, P + .5, 1), "blanc", "b"); m.pave((0, 0, Z + 1), (L * .55, P * .55, 2.6), "mur", "b")
    return m, (L + 5, P + 5, Z + 4)

def case_(R, det, v):
    """case ronde au toit de chaume (quartiers de terre rouge)"""
    m = M(det); r = R.uniform(2.3, 2.9); n = 14 if det else 7; m.cone((0, 0, 0), r + .15, r + .1, .3, "soubassement", n); m.cone((0, 0, .3), r, r * .97, 2.3, "terre", n); m.cone((0, 0, 2.2), r + .9, r * .55, 1.5, "chaume", n)
    m.cone((0, 0, 3.55), r * .66, .01, 1.7, "chaume2", n)
    if det: m.cone((0, 0, 2.05), r + .95, r + .8, .18, "chaume2", n); porte(m, (-.45, -r - .02, .3), (1, 0, 0), .9, 1.8); m.cone((r + 1.2, .6, 0), .35, .28, .55, "roche2", 8); m.cone((r + 1.2, .6, .55), .28, .16, .15, "roche2", 8, bout=True)
    return m, (2 * r + 1, 2 * r + 1, 5.2)

def etal(R, det, v):
    """étal de marché sous son toit de tôle ou son parasol"""
    m = M(det); m.pave((0, 0, .75), (2.6, 1.1, .08), "bois_clair", "")
    for x in (-1.2, 1.2):
        for y in (-.45, .45): m.pave((x, y, 0), (.08, .08, 2.2 if v % 2 == 0 else .75), "bois", "bh")
    if v % 2 == 0: m.face([(-1.7, -1, 2.05), (1.7, -1, 2.05), (1.7, .9, 2.45), (-1.7, .9, 2.45)], ["tole", "tole_bleue"][v // 2 % 2])
    else: m.pave((0, 0, .8), (.06, .06, 1.6), "metal", "b"); m.cone((0, 0, 2.2), 1.7, .02, .55, ["enseigne", "enseigne3"][v // 2 % 2], 10 if det else 6)
    if det:
        for i in range(10): m.boule((-1.05 + (i % 5) * .5 + R.uniform(-.06, .06), -.25 + (i // 5) * .45, .93), .15, ["orange", "rouge", "jaune", "vert", "orange"][(i + v) % 5], 0, 0, R)
        m.cone((1.7, .2, 0), .3, .36, .4, ["bleu", "rouge"][v % 2], 8)
    return m, (2.8, 1.4, 2.6)

def lampadaire(R, det, v):
    """lampadaire solaire des boulevards"""
    m = M(det); m.tube([(0, 0, 0), (0, 0, 7), (0, -.5, 7.6), (0, -1.6, 7.8)], [.11, .08, .06, .05], "metal", 6 if det else 3); m.pave((0, -1.7, 7.72), (.3, .9, .12), "blanc", ""); m.pave((0, -1.7, 7.7), (.22, .7, .03), "lampe", "")
    if det: m.pave((0, 0, 0), (.5, .5, .35), "beton");
    m.face([(-.7, -.4, 7.6), (.7, -.4, 7.6), (.7, .5, 8.1), (-.7, .5, 8.1)], "panneau")
    return m, (.4, .4, 8)

# --------------------------------------------------------------------------------------------- arbres et décor naturel
def branches(m, R, n, base, r, h, ouv, mat, seg=5):
    """fourche de branches ; renvoie leurs extrémités"""
    out = []
    for i in range(n):
        a = 2 * pi * i / n + R.uniform(-.35, .35); o = ouv * R.uniform(.75, 1.15); p = Vector(base); e = p + Vector((cos(a) * o, sin(a) * o, h * R.uniform(.8, 1.15))); k = p.lerp(e, .5) + Vector((0, 0, h * .12))
        m.tube([p, k, e], [r, r * .7, r * .35], mat, seg, False); out.append(e)
    return out

def arbre(R, det, v):
    """manguier, flamboyant (fleurs rouges) ou fromager : tronc, branches, boules de feuillage et feuilles translucides"""
    m = M(det); esp = v % 4; fl = esp == 2; h = [3.0, 3.6, 3.2, 5.0][esp]; ouv = [2.3, 2.7, 3.9, 2.6][esp]; ro = [2.3, 2.5, 2.0, 2.5][esp]; plat = .5 if fl else .8; n = [4, 5, 6, 5][esp]
    ma = ["fleur", "fleur2", "feuille2", "fleur"] if fl else ["feuille", "feuille2", "feuille"]; ms = "masse_fleur" if fl else ["feuille_sombre", "feuille_ombre", "", "feuille_sombre"][esp]; sz = (1.15, 1.15, plat)
    P = [(0, 0, 0), (R.uniform(-.1, .1), R.uniform(-.1, .1), h * .5), (R.uniform(-.2, .2), R.uniform(-.2, .2), h)]
    if not det:
        m.tube([P[0], P[2]], [.42, .3], "tronc", 4, False); m.boule((0, 0, h + 1.9), ro * 1.75, ms, 1, .3, R, (1.1, 1.1, plat * .72)); return m, (.9, .9, h + 4)
    m.tube(P, [.48, .33, .3], "tronc", 7, False)
    for i in range(4): a = i * pi / 2 + .4; m.tube([(cos(a) * .85, sin(a) * .85, -.05), (0, 0, .75)], [.09, .16], "tronc", 4, False)
    E = branches(m, R, n, P[2], .24, 1.9, ouv, "tronc")
    for e in E + [Vector((0, 0, h + 2.9 * (.8 if fl else 1)))]:
        r = ro * R.uniform(.82, 1.08); c = e + Vector((0, 0, r * .28)); m.boule(c, r * .88, ms, 2, .24, R, sz); feuilles(m, c, r, 58, ma, R, (.6, 1.05), sz)
    return m, (.9, .9, h + 5)

def palmier(R, det, v):
    """cocotier penché : palmes en lanières, noix"""
    m = M(det); H = R.uniform(7.5, 11); pen = R.uniform(.6, 2.2); P = [(pen * (t / 6) ** 1.8, 0, H * t / 6) for t in range(7)] if det else [(0, 0, 0), (pen, 0, H)]
    m.tube(P, [.34, .25, .22, .21, .2, .19, .2] if det else [.3, .2], "tronc_palmier", 7 if det else 3, False); top = Vector(P[-1]); n = 12 if det else 7
    for i in range(n):
        a = 2 * pi * i / n + R.uniform(-.2, .2); L = R.uniform(3.6, 4.6); mont = R.uniform(.05, .75); d = Vector((cos(a), sin(a), 0)); s = Vector((-sin(a), cos(a), 0)); k = 8 if det else 3; pts = []; mat = R.choice(["palme", "palme", "palme2"])
        for j in range(k + 1): t = j / k; pts.append(top + d * L * (t - .12 * t * t) + Vector((0, 0, L * (mont * t - (.62 + mont * .75) * t * t))))
        for j in range(k):
            t = (j + .5) / k; w = L * .2 * sin(pi * min(1, .12 + t * .86)) + .06; p, q = pts[j], pts[j + 1]
            for sg in (-1, 1): # lanières : une pointe par segment, de chaque côté de la nervure
                e = q + s * sg * w + d * .28 - Vector((0, 0, w * .5)); m.face([p, q, e] if sg > 0 else [q, p, e], mat)
                if det and j < k - 1: e2 = p.lerp(q, .5) + s * sg * w * 1.05 + d * .1 - Vector((0, 0, w * .62)); m.face([p, p.lerp(q, .6), e2] if sg > 0 else [p.lerp(q, .6), p, e2], mat)
    if det:
        for i in range(5): a = i * 1.3; m.boule(top + Vector((cos(a) * .28, sin(a) * .28, -.32)), .2, "noix", 0, 0, R, (1, 1, 1.25))
    return m, (.7, .7, H)

def sapin(R, det, v):
    """conifère ; variante enneigée"""
    m = M(det); H = R.uniform(7, 10); n = 6 if det else 2; neige = v % 2; m.tube([(0, 0, 0), (0, 0, H * .35)], [.26, .2], "tronc", 6 if det else 3, False)
    for i in range(n):
        t = i / n; r = (1 - t) * H * .27 + .35; z = H * (.14 + t * .74); m.cone((0, 0, z), r, 0, H * .86 / n + H * .13, ["aiguille", "aiguille2"][i % 2], 16 if det else 6, .3 if det else 0)
        if neige and (det or i): m.cone((0, 0, z + H * .055), r * .93, 0, H * .86 / n + H * .085, "neige", 16 if det else 6, .34 if det else 0)
    return m, (.8, .8, H)

def desert(R, det, v):
    """baobab, euphorbe candélabre"""
    m = M(det)
    if v % 2 == 0:
        h = 5.2; m.tube([(0, 0, 0), (0, 0, 1.2), (.1, 0, 3.4), (0, .1, h)], [1.35, 1.15, 1.1, .75], "tronc_baobab", 11 if det else 5, True)
        E = branches(m, R, 7 if det else 4, (0, 0, h - .3), .34, 1.9, 2.7, "tronc_baobab", 5 if det else 3)
        for e in E:
            if det: m.boule(e, .8, "feuille_sombre", 0, .2, R, (1.2, 1.2, .6)); feuilles(m, e, 1.05, 20, ["feuille2", "feuille"], R, (.45, .8), (1.2, 1.2, .6))
            else: m.boule(e, 1.2, "feuille_sombre", 0, .2, R, (1.2, 1.2, .6))
        return m, (2.4, 2.4, 8)
    m.tube([(0, 0, 0), (0, 0, 4.4)], [.34, .26], "cactus", 7 if det else 4)
    for i in range(6 if det else 3): a = i * 2.4; z = 1 + i * .42; d = Vector((cos(a), sin(a), 0)); m.tube([(0, 0, z), d * .85 + Vector((0, 0, z + .15)), d * 1.05 + Vector((0, 0, z + R.uniform(1.4, 2.4)))], [.2, .22, .15], ["cactus", "cactus2"][i % 2], 6 if det else 3)
    return m, (1.2, 1.2, 4.6)

def rocher(R, det, v):
    m = M(det); mat = [("roche", "roche2"), ("roche_grise", "roche_grise")][v // 2 % 2]
    for i in range(3 if det else 1): r = [1.5, .8, .6][i]; m.boule(([0, 1.3, -1.1][i], [0, .5, -.9][i], r * .35), r, mat[i % 2], 2 if det and i == 0 else 1 if det else 0, .32, R, (1.2, 1, .78))
    m.F = [(p, k, False) for p, k, l in m.F]; return m, (3, 2.6, 1.6)

def buisson(R, det, v):
    m = M(det); fl = v % 2; m.boule((0, 0, .5), .75, "feuille_sombre", 1 if det else 0, .25, R, (1.2, 1.2, .8))
    if det: feuilles(m, (0, 0, .55), .85, 46, ["feuille", "feuille2", "fleur" if fl else "feuille"], R, (.32, .6), (1.2, 1.2, .8))
    return m, (.8, .8, 1.2)

KIT = [("maison", maison, 6), ("villa", villa, 4), ("boutique", boutique, 3), ("immeuble", immeuble, 3), ("tour", tour, 2), ("case", case_, 2), ("etal", etal, 3), ("lampadaire", lampadaire, 1),
       ("arbre", arbre, 4), ("palmier", palmier, 3), ("sapin", sapin, 2), ("desert", desert, 2), ("rocher", rocher, 3), ("buisson", buisson, 2)]

# --------------------------------------------------------------------------------------------- Blender : objets, matières, scène
def hexa(h): return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
def matiere(nom):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    h, k = MAT[nom]; c = [x ** 2.2 for x in hexa(h)] + [1]; mt = bpy.data.materials.new(nom); mt.diffuse_color = c; mt.use_nodes = True; b = mt.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = .08 if k == 3 else .45 if k == 4 else .8
    if k == 3: b.inputs["Metallic"].default_value = .4
    if k == 2: b.inputs["Transmission Weight"].default_value = .0; mt.use_backface_culling = False; t = mt.node_tree; tr = t.nodes.new("ShaderNodeBsdfTranslucent"); mx = t.nodes.new("ShaderNodeMixShader"); tr.inputs[0].default_value = [c[0] * 1.6, c[1] * 1.5, c[2], 1]; mx.inputs[0].default_value = .45; t.links.new(b.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], t.nodes["Material Output"].inputs[0])
    if k == 1: # murs : une couleur pastel tirée au sort par bâtiment, comme dans le jeu
        t = mt.node_tree; oi = t.nodes.new("ShaderNodeObjectInfo"); cr = t.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; e = cr.color_ramp.elements
        for i, q in enumerate(TEINTES): p = e[i] if i < 2 else e.new(i / len(TEINTES)); p.position = i / len(TEINTES); p.color = [x ** 2.2 for x in hexa(q)] + [1]
        t.links.new(oi.outputs["Random"], cr.inputs[0]); t.links.new(cr.outputs[0], b.inputs["Base Color"])
    if nom == "lampe": b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = 3
    return mt

def objet(nom, m, col):
    V, F, mats, mi, li, cle = [], [], [], [], [], {}
    for P, mat, lisse in m.F:
        f = []
        for p in P:
            k = (round(p.x, 4), round(p.y, 4), round(p.z, 4), mat, lisse or len(F))
            if k not in cle: cle[k] = len(V); V.append(k[:3])
            if cle[k] not in f: f.append(cle[k])
        if len(f) < 3: continue
        if mat not in mats: mats.append(mat)
        F.append(f); mi.append(mats.index(mat)); li.append(lisse)
    me = bpy.data.meshes.new(nom); me.from_pydata(V, [], F)
    for k in mats: me.materials.append(matiere(k))
    me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", li); me.update()
    o = bpy.data.objects.new(nom, me); col.objects.link(o); return o

def collection(nom): c = bpy.data.collections.get(nom) or bpy.data.collections.new(nom); (c.name in bpy.context.scene.collection.children) or bpy.context.scene.collection.children.link(c); return c

def fabriquer(graine):
    bpy.ops.wm.read_factory_settings(use_empty=True); A, B = collection("KIT"), collection("KIT_LOIN"); x = 0
    for i, (fam, f, n) in enumerate(KIT):
        x = 0
        for v in range(n):
            for det, col in ((True, A), (False, B)):
                m, dim = f(random.Random(f"{graine}/{fam}/{v}"), det, v); o = objet(f"{fam}_{v + 1}" + ("" if det else "__loin"), m, col)
                o.location = (x + dim[0] / 2, -i * 30, 0); o["emprise"] = [round(dim[0], 2), round(dim[1], 2), round(dim[2], 2)]
            x += dim[0] + 6
    B.hide_viewport = B.hide_render = True

def ville(graine):
    """ville d'exemple : rues en damier, parcelles, maisons au bord, arbres ; chaque bâtiment est une copie liée d'un modèle du KIT"""
    R = random.Random(graine); C = collection("VILLE"); D = Vector((0, 260, 0)); nx, ny, bx, by, rue = 5, 4, 62, 52, 12
    def pose(nom, x, y, a, s=1): src = bpy.data.objects[nom]; o = bpy.data.objects.new("ville_" + nom, src.data); o.location = D + Vector((x, y, 0)); o.rotation_euler.z = a; o.scale = (s, s, s); C.objects.link(o)
    m = M(); W, H = nx * (bx + rue) + rue, ny * (by + rue) + rue; m.pave((W / 2, H / 2, -.6), (W + 60, H + 60, .5), "terre"); m.pave((W / 2, H / 2, -.1), (W, H, .1), "noir")
    for i in range(nx):
        for j in range(ny):
            x0, y0 = rue + i * (bx + rue), rue + j * (by + rue); m.pave((x0 + bx / 2, y0 + by / 2, 0), (bx, by, .18), "dalle"); m.pave((x0 + bx / 2, y0 + by / 2, .18), (bx - 4, by - 4, .02), "terre")
            centre = 1 - max(abs(i - (nx - 1) / 2) / nx, abs(j - (ny - 1) / 2) / ny) * 2
            for cote in range(4):
                lg, a = (bx, 0) if cote in (0, 2) else (by - 30, 0); u = 3
                while True:
                    fam = R.choices(["maison", "villa", "boutique", "immeuble", "tour"], [5, 3, 2, 1 + 3 * centre, 1.6 * max(0, centre - .4)])[0]; n = dict((k, q) for k, _, q in KIT)[fam]; nom = f"{fam}_{R.randint(1, n)}"; w, p, h = bpy.data.objects[nom]["emprise"]
                    if u + w > lg - 2: break
                    d = 3.5 + p / 2; c = u + w / 2; q = {0: (x0 + c, y0 + d, 0), 1: (x0 + bx - d, y0 + 15 + c, pi / 2), 2: (x0 + c, y0 + by - d, pi), 3: (x0 + d, y0 + 15 + c, -pi / 2)}[cote]
                    if p < by / 2 - 4 and (cote in (0, 2) or p < 13): pose(nom, *q)
                    u += w + R.uniform(1.5, 4)
            for k in range(6): pose(f"{R.choice(['arbre', 'palmier'])}_{R.randint(1, 3)}", x0 + R.uniform(18, bx - 18), y0 + by / 2 + R.uniform(-6, 6), R.uniform(0, 6), R.uniform(.7, 1))
            for k in range(5): pose("palmier_%d" % R.randint(1, 3) if k % 2 else "lampadaire_1", x0 + 4 + k * (bx - 8) / 4, y0 + 1, R.uniform(0, 6) if k % 2 else 0, .7 if k % 2 else 1)
    objet("Rues", m, C).location = D

# --------------------------------------------------------------------------------------------- export vers le jeu
def exporter():
    dg = bpy.context.evaluated_depsgraph_get(); pal, blob, L = [], b"", []; kit, loin = bpy.data.collections["KIT"], bpy.data.collections.get("KIT_LOIN"); ordre = [k for k, _, _ in KIT]
    def paquet(o, reduire=1):
        nonlocal blob
        e = o.copy(); bpy.context.scene.collection.objects.link(e)
        if reduire < 1: d = e.modifiers.new("d", "DECIMATE"); d.ratio = reduire
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(e.evaluated_get(dg), depsgraph=dg); me.transform(Matrix.Translation(-o.matrix_basis.translation) @ o.matrix_basis); me.calc_loop_triangles()
        N, uniq, P, Q, C, I = me.corner_normals, {}, [], [], [], []
        for t in me.loop_triangles:
            nm = me.materials[t.material_index].name.split(".")[0] if me.materials else "mur2"
            if nm in MAT: h, k = MAT[nm]
            else: # matière créée à la main dans Blender : sa couleur est reprise
                c = me.materials[t.material_index]; b = c.node_tree and c.node_tree.nodes.get("Principled BSDF"); q = b.inputs["Base Color"].default_value if b else c.diffuse_color; h = "#" + "".join("%02x" % round(min(1, max(0, x)) ** (1 / 2.2) * 255) for x in q[:3]); k = 0
            c = h + str(k); ci = pal.index(c) if c in pal else (pal.append(c) or len(pal) - 1)
            for li, vi in zip(t.loops, t.vertices):
                v, n = me.vertices[vi].co, N[li].vector; q = (round(v.x * 100), round(v.z * 100), round(-v.y * 100), round(n.x * 120), round(n.z * 120), round(-n.y * 120), ci)   # repère du jeu : y en haut
                if q not in uniq: uniq[q] = len(P); P.append(q[:3]); Q.append(q[3:6]); C.append(ci)
                I.append(uniq[q])
        A = np.array(P); off = len(blob); assert len(P) < 65536 and abs(A).max() < 32767, o.name
        blob += A.T.astype("<i2").tobytes() + np.array(I, "<u2").tobytes() + np.array(Q, "i1").T.tobytes() + np.array(C, "u1").tobytes(); blob += b"\0" * (-len(blob) % 2); bpy.data.objects.remove(e); return [off, len(P), len(I)], A
    objs = [o for o in kit.objects if o.type == "MESH" and "_" in o.name]; objs.sort(key=lambda o: (ordre.index(o.name.split("_")[0]) if o.name.split("_")[0] in ordre else 99, o.name))
    for o in objs:
        g, A = paquet(o); f = loin and loin.objects.get(o.name + "__loin"); g2, _ = paquet(f) if f else paquet(o, max(.04, min(1, 120 / (g[2] / 3))))
        em = list(o["emprise"]) if "emprise" in o else [(A[:, 0].max() - A[:, 0].min()) / 100, (A[:, 2].max() - A[:, 2].min()) / 100, A[:, 1].max() / 100]
        L.append(dict(n=o.name, e=[round(x, 2) for x in em], p=g, l=g2)); print(f"{o.name:14s} {g[2] // 3:5d} triangles, de loin {g2[2] // 3}")
    page = os.path.join(ICI, "..", "index.html"); s = open(page, encoding="utf-8").read(); js = "const KIT3D = " + json.dumps(dict(pal=pal, m=L, d=base64.b64encode(blob).decode()), separators=(",", ":")) + ";"
    if "const KIT3D = " in s: s = re.sub(r"const KIT3D = .*", lambda _: js, s)
    else: s = s.replace("const MODELES3D = [\n", "// décor modélisé dans Blender : voir outils/ville_procedurale.py\n" + js + "\nconst MODELES3D = [\n", 1)
    open(page, "w", encoding="utf-8").write(s); print(len(L), "modèles,", len(js) // 1024, "Ko dans index.html")

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    if "--depuis" in a: bpy.ops.wm.open_mainfile(filepath=os.path.abspath(opt("--depuis", ""))); exporter()
    else:
        g = int(opt("--graine", 1)); fabriquer(g); ville(g); exporter()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--blend", os.path.join(ICI, "ville.blend"))), compress=True)
