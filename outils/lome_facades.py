# Murs nus et toits plats habillés automatiquement : fenêtres, climatiseurs, descentes d'eau, réclames peintes, citernes, paraboles, linge.
HABILLES = "maison_1 maison_2 maison_3 maison_4 maison_5 maison_6 villa_1 villa_2 villa_3 villa_4 boutique_1 boutique_2 boutique_3 immeuble_1 immeuble_2 immeuble_3 immeuble_carrele hotel_brique coin_orange boutique supermarche pharmacie immeuble_djidjole".split()
def habiller_murs(m, nom):
    R = random.Random(nom); PAS = .25; murs = {}; faces = []
    for P, k in ((( [m.V[i] for i in f]), k) for f, k in zip(m.F, m.K)):
        n = Vector((0, 0, 0))
        for i in range(len(P)): a, b = P[i], P[(i + 1) % len(P)]; n += Vector(a).cross(Vector(b))
        if n.length < 1e-6: continue
        aire = n.length / 2; n = n.normalized(); faces.append((P, k, n, aire))
    for P, k, n, aire in faces:
        if k not in ("mur", "mur0", "carreau", "brique") or abs(n.z) > .05 or max(abs(n.x), abs(n.y)) < .999: continue
        ax = 0 if abs(n.x) > .5 else 1; s = 1 if n[ax] > 0 else -1; murs.setdefault((ax, s, round(P[0][ax] / .06)), []).append((P, aire))
    ajouts = 0; bas = min(v[2] for v in m.V); haut = max(v[2] for v in m.V)
    for (ax, s, o_), L in sorted(murs.items()):
        if sum(a for _, a in L) < 9: continue
        off = L[0][0][0][ax]; u = 1 - ax; U = [p[u] for P, _ in L for p in P]; Z = [p[2] for P, _ in L for p in P]; u0, u1, z0, z1 = min(U), max(U), min(Z), max(Z); nu, nz = int((u1 - u0) / PAS), int((z1 - z0) / PAS)
        if nu < 10 or nz < 8: continue
        g = np.zeros((nz, nu), bool); X, Y = np.meshgrid(u0 + (np.arange(nu) + .5) * PAS, z0 + (np.arange(nz) + .5) * PAS)
        for P, _ in L:
            Q = [(p[u], p[2]) for p in P]
            for i in range(1, len(Q) - 1):
                a, b, c = Q[0], Q[i], Q[i + 1]; d = [(q[0] - p[0]) * (Y - p[1]) - (q[1] - p[1]) * (X - p[0]) for p, q in ((a, b), (b, c), (c, a))]; g |= ((d[0] >= -1e-6) & (d[1] >= -1e-6) & (d[2] >= -1e-6)) | ((d[0] <= 1e-6) & (d[1] <= 1e-6) & (d[2] <= 1e-6))
        for P, k, n, _ in faces: # tout ce qui touche déjà ce mur ou passe juste devant
            D = [(p[ax] - off) * s for p in P]
            if max(D) < .012 or min(D) > 1.4: continue
            A, B = [p[u] for p in P], [p[2] for p in P]; i0, i1, j0, j1 = int((min(A) - u0) / PAS - .4), int((max(A) - u0) / PAS + 1.4), int((min(B) - z0) / PAS - .4), int((max(B) - z0) / PAS + 1.4); g[max(j0, 0):max(j1, 0), max(i0, 0):max(i1, 0)] = False
        m.T = Matrix.Translation((off, 0, 0)) @ Matrix.Rotation(pi / 2 * s, 4, "Z") if ax == 0 else Matrix.Translation((0, off, 0)) @ Matrix.Rotation(0 if s < 0 else pi, 4, "Z") # façade ramenée vers -y
        sg = s if ax == 0 else -s # sens de l'axe du mur dans le repère local
        def libre(a, b, l, h):
            i0, i1, j0, j1 = int((a - u0) / PAS), int(math.ceil((a + l - u0) / PAS)), int((b - z0) / PAS), int(math.ceil((b + h - z0) / PAS)); return i0 >= 0 and j0 >= 0 and i1 <= nu and j1 <= nz and g[j0:j1, i0:i1].all()
        def prendre(a, b, l, h): g[int((b - z0) / PAS):int(math.ceil((b + h - z0) / PAS)), int((a - u0) / PAS):int(math.ceil((a + l - u0) / PAS))] = False
        X0_ = lambda a, l: a if sg > 0 else -(a + l)
        avant = ax == 1 and s < 0
        # réclame peinte sur un grand mur aveugle, à hauteur de passant
        if not avant and nom[:3] in ("bou", "imm", "coi", "sup") and libre(u0 + 1, z0 + 1, 5, 2.75): x = X0_(u0 + 1, 5); m.affiche([(x, -.02, z0 + 1), (x + 5, -.02, z0 + 1), (x + 5, -.02, z0 + 3.4), (x, -.02, z0 + 3.4)], pub(R.randrange(4))); prendre(u0 + 1, z0 + 1, 5, 2.75); ajouts += 1
        cadre = R.choice(["#efeee9", "#5b3b26", "#d9d6cf"]); nf = 0
        for e in range(int((z1 - z0) / 3.1) + 1): # fenêtres, un étage sur l'autre
            zb = z0 + 1.0 + e * 3.15; a = u0 + 1.1
            while a < u1 - 1.6 and nf < 24:
                if libre(a - .25, zb - .25, 1.6, 1.75):
                    x = X0_(a, 1.1); m.f([(x - .08, -.015, zb - .08), (x + 1.18, -.015, zb - .08), (x + 1.18, -.015, zb + 1.28), (x - .08, -.015, zb + 1.28)], cadre)
                    for i in (0, 1): m.f([(x + i * .57, -.03, zb), (x + i * .57 + .53, -.03, zb), (x + i * .57 + .53, -.03, zb + 1.2), (x + i * .57, -.03, zb + 1.2)], "#1c3340", "vitre")
                    m.boite((x - .15, -.14, zb - .16), (x + 1.25, 0, zb - .08), "#b9b3a6"); prendre(a - .25, zb - .25, 1.6, 1.75); nf += 1; ajouts += 1
                    if R.random() < .35 and libre(a + 1.45, zb - .1, .95, .7): x = X0_(a + 1.5, .8); m.boite((x, -.32, zb), (x + .8, 0, zb + .55), "#d9dad6"); m.f([(x + .15, -.33, zb + .06), (x + .6, -.33, zb + .06), (x + .6, -.33, zb + .49), (x + .15, -.33, zb + .49)], "#4a4d50"); prendre(a + 1.45, zb - .1, .95, .7)
                    a += 3.0
                else: a += .5
        for a in (u0 + .3, u1 - .55): # descente d'eau
            if nz * PAS > 2.5 and libre(a, z0 + .1, .25, (nz - 1) * PAS): x = X0_(a, .1); m.boite((x, -.11, z0), (x + .1, 0, z1), "#8d8a83"); break
    m.T = Matrix(); T = [(P, a) for P, k, n, a in faces if n.z > .98 and P[0][2] > bas + 2.6 and a > 5 and k not in ("tole", "tuile")]
    if T: # toit plat : citerne, parabole, linge
        zt = max(P[0][2] for P, _ in T); T = [P for P, _ in T if P[0][2] > zt - 1.6]; P = max(T, key=lambda P: (max(p[0] for p in P) - min(p[0] for p in P)) * (max(p[1] for p in P) - min(p[1] for p in P))); x0, x1, y0, y1, z = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P), P[0][2]
        if x1 - x0 > 4 and y1 - y0 > 4:
            a, b = R.uniform(x0 + 1, x1 - 1), R.uniform(y0 + 1, y1 - 1); m.tube([(a, b, z), (a, b, z + .9)], .03, "#8d9196", n=4); m.boule((a, b - .1, z + 1.05), (.5, .14, .5), "#d4d6d6", n=8, m=4)
            y = R.uniform(y0 + 1, y1 - 1); xa, xb = x0 + .8, min(x1 - .8, x0 + 5.5)
            for x in (xa, xb): m.boite((x - .04, y - .04, z), (x + .04, y + .04, z + 1.9), "#7a6a55")
            m.boite((xa, y - .008, z + 1.84), (xb, y + .008, z + 1.86), "#d8d8d8"); x = xa + .3
            while x < xb - .8: l = R.uniform(.45, .9); h = R.uniform(.5, 1.0); m.f([(x, y, z + 1.84 - h), (x + l, y, z + 1.84 - h), (x + l, y, z + 1.84), (x, y, z + 1.84)], R.choice(["#e8e4da", "#c23b32", "#2f5fa8", "#e0a92e", "#3c8f5a", "#8a4a94"]), "toile"); x += l + .15
    return ajouts
