# Berlines et hypercars originales de Lomé Driving. Mêmes outils et mêmes matières que les autres voitures (voitures_sapy.py, utilitaires.py).
# Usage : python outils/sportives.py <clé> <sortie.glb>   ou   python outils/sportives.py <clé> --rendu <dossier> [vues]   ; X = avant, Y = gauche, Z = haut.
import os, sys, json, math
ICI = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(ICI, "utilitaires.py"), encoding="utf-8").read().split("\nif __name__ ==")[0])
def courbe(P): # courbe lisse et sans rebond par des points (x, valeur)
    P = sorted(P); X = [p[0] for p in P]; Y = [p[1] for p in P]; n = len(P); D = [(Y[i + 1] - Y[i]) / (X[i + 1] - X[i]) for i in range(n - 1)]; M = [D[0]] + [0 if D[i - 1] * D[i] <= 0 else 2 * D[i - 1] * D[i] / (D[i - 1] + D[i]) for i in range(1, n - 1)] + [D[-1]]
    def f(x):
        x = min(max(x, X[0]), X[-1]); i = max(0, min(n - 2, sum(1 for a in X[1:-1] if a <= x))); h = X[i + 1] - X[i]; t = (x - X[i]) / h
        return (1 + 2 * t) * (1 - t) ** 2 * Y[i] + t * (1 - t) ** 2 * h * M[i] + t * t * (3 - 2 * t) * Y[i + 1] + t * t * (t - 1) * h * M[i + 1]
    return f
couper_brut = couper
def couper(o, outils, lisse=35, op="DIFFERENCE"): # une découpe ratée (volume ou gabarit absurde) est annulée puis refaite un cheveu à côté
    def etat(): import bmesh; b = bmesh.new(); b.from_mesh(o.data); v = abs(b.calc_volume()); b.free(); return v, [f(v_.co[i] for v_ in o.data.vertices) for f in (min, max) for i in range(3)]
    if op != "DIFFERENCE": return couper_brut(o, outils, lisse, op)
    for c in outils:
        for essai in range(6):
            v0, b0 = etat(); garde = o.data.copy(); q = c.copy(); q.data = c.data.copy(); COL.objects.link(q); q.data.transform(Matrix.Translation((essai * .0007, essai * .0003, essai * .0011))); couper_brut(o, [q], lisse); v1, b1 = etat()
            if v1 <= v0 * 1.002 and v1 > v0 * .55 and all(b >= a - .002 for a, b in zip(b0[:3], b1[:3])) and all(b <= a + .002 for a, b in zip(b0[3:], b1[3:])): break
            if essai < 5: o.data = garde
            else: print("DÉCOUPE RATÉE", c.name)
        bpy.data.objects.remove(c, do_unlink=True)
    return o
def corps(d=0., nom="Caisse", materiau="peinture"):
    XN, XQ = V["XN"], V["XQ"]; bouts = [0, .006, .02, .045, .08, .13, .19, .26, .34, .42]; A = []; xm = (XN + XQ) / 2; hw0 = V["hw"]
    for x in [XQ + b for b in bouts] + [XQ + .42 + (XN - XQ - .84) * i / 26 for i in range(1, 26)] + [XN - b for b in bouts[::-1]]:
        r = .06 * (rond((x - XN + .10) / .10) + rond((XQ + .10 - x) / .10)); hw = V["HW"](x) - r + d; zt, ze, zb = V["ZC"](x) - r + d, V["ZE"](x) - r + d, V["ZB"](x) + r * .8 - d; h = ze - zb; e = min(V["ep"], h * .34)
        P = [(hw - .10, zb), (hw - .015, zb + min(.07, h * .2)), (hw - V["CR"](x), zb + h * .45), (hw, ze - e), (hw - .045, ze - e * .16), (hw - .17, ze), (hw * .52, zt), (0, zt + .010)]; R = [.05, .06, .40, V["arete"], .06, .16, .22, .5]
        A.append([(x + d * (x - xm) / 2.3, y, z) for y, z in arrondi(([(-y, z) for y, z in P[:-1]] + [P[-1]] + P[:-1][::-1])[::-1], (R + R[:-1][::-1])[::-1], 5)])
    def fond(a): cz = (max(p[2] for p in a) + min(p[2] for p in a)) / 2; return [[(p[0], p[1] * k, cz + (p[2] - cz) * k) for p in a] for k in (.94, .8, .6, .4, .2, .04)]
    A = fond(A[0])[::-1] + A + fond(A[-1]); ga, gr = V["gal"]
    def galbe(p):
        x, y, z = p; t = abs(y) / hw0; w = min(1, max(0, (x - (XN - ga)) / ga)); v = min(1, max(0, (XQ + gr - x) / gr))
        x -= w * (V["bombe"] * t * t + V["recul"] * max(0, (z - V["zmax"]) / .25) ** 1.5 + V["menton"] * max(0, (V["zmax"] - .12 - z) / .3) ** 2); x += v * (V["bombe_ar"] * t * t + V["becquet"] * max(0, V["zq"] - z) / .3 + .10 * max(0, (.45 - z) / .3) ** 2); return (x, y, z)
    return loft(nom, [[galbe(p) for p in a] for a in A], materiau, 40)
def ceinture(x): return V["ZE"](x)
def pavillon(x): m = V["xh"]; t = min(1.3, max(0, (x - m) / (V["xtf"] - m) if x > m else (m - x) / (m - V["xtr"]))); return V["zt"] - V["dav" if x > m else "dar"] * t ** 2 # borné : la bulle reste saine avec un toit court
def cabine(d=0., nom="Habitacle", materiau="peinture", toit=True): # bulle posée sur la caisse, plus ou moins ronde vue de dessus
    N = 96; A = []; pe = V["pcab"]
    def anneau(k, ins=0., h=0.):
        xf, xr = cabx(k); hw = cabhw(k) + d - ins; xf += d * 1.4; xr -= d; a, xc = (xf - xr) / 2 * (1 - ins / V["hwt"]), (xf + xr) / 2; P = []
        for i in range(N):
            t = 2 * pi * (i + .5) / N; c, s = cos(t), sin(t); p = pe if c > 0 else V["pcab_ar"]; r = (abs(c) ** p + abs(s) ** p) ** (-1 / p); u, v = r * c, r * s
            x = xc + a * u - (V["pb"] * v * v * max(0, u) ** 2 if u > 0 else -.05 * v * v * u * u); y = hw * v * (1 - V["fus"] * max(0, -u) ** 2 - .03 * max(0, u) ** 2); P.append((x, y, cabz(x, k) + h + (d if k >= 1 else 0)))
        return P
    for k in (0, .15, .3, .45, .6, .75, .87, .95, 1): A.append(anneau(k, .012 * max(0, (k - .87) / .13) ** 2))
    nb = len(A)
    for ins, h in ((.045, .010), (.11, .019), (.22, .028), (.40, .036), (.62, .041), (.85, .043), (.97, .044)): A.append(anneau(1, ins * V["hwt"], h))
    o = loft(nom, A, materiau, 40)
    if toit and V["toit_noir"]:
        o.data.materials.append(MATS["toit"])
        for i, p in enumerate(o.data.polygons): p.material_index = 1 if (i >= (nb - 1) * N and i != len(o.data.polygons) - 2) else 0
    return o
def cv_caisse_basse():
    o = corps(); hw = V["hw"]; T = []; ra = RP + V["jeu"]; XQ, XN = V["XQ"], V["XN"]; b = V["ZB"](0) + .13; h1 = 1.25
    for s in (1, -1):
        for cx in (XAV, XAR): T.append(prisme("arche", arc(cx, ra), "y", s * (hw - LP - (.14 if V["genre"] == "berline" else .05)), s * 1.3, "noir"))
        x2, x3 = V["xbp"], V.get("xcp"); p0 = s * (hw - .15); x1 = V["xap"]; hz = 1.4
        T.append(rainure(arrondi([(x1, b), (x1 - V["cd"] * .3, .55), (x1 - V["cd"], hz), (x2, hz), (x2, .62), (x2 + V["cd"], b)], .03, 3), .006, "y", p0, s * h1))
        if x3: bas = XAR + ra + .07; T.append(rainure(arrondi([(x2 - .012, b), (x2 - .012, hz), (x3, hz), (x3, .92), (bas - .05, .78), (bas, b)], [.03, .03, .03, .06, .12, .03], 3), .006, "y", p0, s * h1))
    if V["genre"] == "berline":
        T.append(rainure(arrondi(sym([(V["xb"] - .02, .0), (V["xb"] - .02, .66), (XN - .30, .60), (XN - .16, 0)]) if False else [(V["xb"] - .02, -hw + .20), (XN - .34, -hw + .30), (XN - .15, 0), (XN - .34, hw - .30), (V["xb"] - .02, hw - .20)], [.06, .12, .5, .12, .06], 4), .006, "z", V["ZC"](XN - .1) - .10, 1.5))
        T.append(rainure(arrondi([(V["xq"] - .03, -.62), (V["xq"] - .03, .62), (XQ - .2, .62), (XQ - .2, -.62)], .06, 4), .006, "z", V["ZC"](XQ + .1) - .22, 1.5)); T.append(rainure(rect(XAR - .02, ceinture(XAR) - .13, .15, .15, .03), .005, "y", -(hw - .12), -1.2))
    else:
        for s in (1, -1): # prises d'air latérales
            P = V["flanc"]; T.append(prisme("prise", arrondi(P, .035, 4), "y", s * (hw - .20), s * 1.25, "noir"))
        T.append(rainure(arrondi([(V["xb"] + .05, -.44), (XN - .42, -.30), (XN - .42, .30), (V["xb"] + .05, .44)], .07, 4), .006, "z", .35, 1.3))
    couper(o, T, 40); V["o"] = o
    for s, c in ((1, "G"), (-1, "D")):
        k = c.lower(); P = [(XAV - ra - .015, 0), (XAV - ra - .015, b - .03), (XAR + ra + .015, b + .02), (XAR + ra + .015, 0)]
        peau(f"Bas_{c}", [P], .010, V["protec"], k)
        if V["genre"] == "hypercar": # lame de bas de caisse, comme une aile
            boite(f"Lame_{c}", (0, s * (V["HW"](0) + .005), V["ZB"](0) + .025), (EMP - 2 * ra - .06, .16, .014), "laque", .005); boite(f"Derive_{c}", (XAR + ra + .10, s * (V["HW"](-.8) + .055), V["ZB"](0) + .085), (.24, .012, .13), "laque", .004)
            prisme(f"Fond_prise_{c}", arrondi(V["flanc"], .03, 3), "y", s * (hw - .205), s * (hw - .19), "noir"); [boite(f"Ailette_{c}", (mel(min(p[0] for p in V["flanc"]) + .06, max(p[0] for p in V["flanc"]) - .08, i / 3), s * (hw - .12), sum(p[1] for p in V["flanc"]) / len(V["flanc"])), (.012, .10, .22), "laque", 0, (0, .35, 0)) for i in range(4)]
        else: peau(f"Jonc_flanc_{c}", [[(XAV - ra - .10, b + .055), (XAV - ra - .10, b + .068), (XAR + ra + .10, b + .098), (XAR + ra + .10, b + .085)]], .008, V["jonc"], k)
    boite("Soubassement", ((XN + XQ) / 2, 0, V["ZB"](0) + .08), (XN - XQ - .9, 1.0, .13), "noir", .03); boite("Soubassement_centre", (0, 0, V["ZB"](0) + .08), (EMP - 2 * ra - .1, 1.5, .13), "noir", .03)
def cv_bulle():
    o = cabine(); cabine(-.012, "Vitrage", "vitre", False); T = []; z0, zt = V["z0"], V["zt"]; kz = lambda z: min(1, max(0, (z - z0) / (zt - z0))); ber = V["genre"] == "berline"; n = 9
    zb = lambda x: V["ZE"](x) + V["vz"]; av0 = V["xvav"]; top = lambda x: pavillon(x) - V["arc"]; xh = V["xtf"] - V["mont"]; ar = V["xvit"]; af = ar + V["fuite"]
    P = arrondi([(mel(ar, av0, i / n), zb(mel(ar, av0, i / n))) for i in range(n + 1)] + [(mel(xh, af, i / n), top(mel(xh, af, i / n))) for i in range(n + 1)], [.03] + [0.] * (n - 1) + [.015, .05] + [0.] * (n - 1) + [.05], 3)
    for s in (1, -1): T.append(prisme("f", P, "y", s * .36, s * 1.3, "noir"))
    xt, zz = V["xtf"], pavillon(V["xtf"]); b, h = V["hwb"] - V["mb"], V["hwt"] - .065; zc = V["ZC"](V["xb"] - .05)
    T.append(prisme("pb", arrondi([(-b, zc + .015), (0, zc + .015), (b, zc + .015), (h, zz - .030), (0, zz - .025), (-h, zz - .030)], [.05, .3, .05, .06, .3, .06], 5), "x", xt - .16, 2.6, "noir"))
    xr, zr = V["xtr"], pavillon(V["xtr"]); zl = V["ZC"](V["xq"]) + V["lun"]; q = V["lunl"]
    T.append(prisme("lun", arrondi([(-V["hwb"] + q, zl), (V["hwb"] - q, zl), (V["hwt"] - .09, zr - .04), (-V["hwt"] + .09, zr - .04)], .05, 5), "x", xr + .16, V["XQ"] - .5, "noir")); couper(o, T, 40); V["cab"] = o
    for s, c in ((1, "G"), (-1, "D")):
        k = c.lower()
        for i, x in enumerate([V["xbp"]] + ([V["xcp"] + .02] if V.get("xcp") else [])) if ber else (): z1, z2 = zb(x) - .01, pavillon(x) - .06; l = .045 if i == 0 else .028; peau(f"Montant_{i}_{c}", [[(x - l, z1), (x + l, z1), (x + l - .02, z2), (x - l - .02, z2)]], -.004, "laque", k, source=cabine)
        if ber: J = [(mel(ar - .02, av0 + .02, i / 14), zb(mel(ar - .02, av0 + .02, i / 14)) - .012) for i in range(15)]; peau(f"Jonc_bas_{c}", [J + [(x, z + .014) for x, z in J[::-1]]], .005, V["jonc"], k, source=cabine); J = [(mel(xh + .02, af - .02, i / 14), top(mel(xh + .02, af - .02, i / 14)) - .002) for i in range(15)]; peau(f"Jonc_haut_{c}", [J + [(x, z + .012) for x, z in J[::-1]]], .005, V["jonc"], k, source=cabine)
        x = V["xret"]; z = V["ZE"](x) + (.11 if ber else .13); vi = bpy.data.objects["Vitrage"]; y0 = abs(cote(vi, x, z - .045, s)) - .02; e = 0. if ber else .07 # rétroviseurs
        boite(f"Retro_pied_{c}", (x + .02, s * (y0 + .06 + e / 2), z - .045), (.07, .20 + e, .022), "laque", .008)
        loft(f"Retro_{c}", [[(x + dx, s * (y0 + e + y), z + zz) for y, zz in arrondi([(.09 + g, -.050 + g), (.255 - g * 1.5, -.040 + g), (.245 - g * 1.5, .060 - g), (.10 + g, .068 - g)], .03, 5)] for dx, g in [(-.045, .0), (0, -.004), (.05, .006), (.085, .022), (.10, .040)]], "laque" if not ber else "peinture", 40)
        prisme(f"Retro_glace_{c}", [(s * (y0 + e + y), z + zz) for y, zz in rect(.172, .009, .135, .088, .025)], "x", x - .042, x - .049, "chrome"); boite(f"Retro_clignotant_{c}", (x + .088, s * (y0 + e + .19), z - .010), (.02, .07, .009), "orange", .003)
        for px in [V["xbp"] + .16] + ([V["xcp"] + .18] if V.get("xcp") else []): zp = V["ZE"](px) - (.135 if ber else .15); yp = cote(V["o"], px, zp, s); boite(f"Poignee_{c}", (px, yp, zp), (.19, .008, .026), "laque" if not ber else V["jonc"], .003)
    vit = bpy.data.objects.get("Vitrage")
    for y in (-.46, .16) if ber else (-.10,): barre("Essuie_glace", [(devant(vit, y + t * .55, zc + .030 + t * .035) + .012, y + t * .55, zc + .030 + t * .035) for t in (0, .25, .5, .75, 1)], .007, "noir", 6)
    if ber: x = xr + .16; z = pavillon(x) + .034; loft("Antenne", [[(x - a, -w, z + h), (x - a + g, -w * .4, z + h), (x - a + g, w * .4, z + h), (x - a, w, z + h)] for g, w, h, a in ((.13, .026, 0, 0), (.09, .016, .022, .006), (.035, .006, .036, .01))], "laque", 40)
def cv_finitions():
    f = V["dos"]; XQ, XN = V["XQ"], V["XN"]; zb = V["ZB"](XQ + .2); o = V["o"]
    for y, r in f["pots"]:
        for s in ((1, -1) if y else (1,)): x = devant(o, s * y, f["zpot"], -1); tour("Echappement", [(r, -.05), (r, .06), (r * .82, .06), (r * .82, -.05)], (x + .015, s * y, f["zpot"]), "chrome", "x", 24); tour("Fond_pot", [(.0001, 0), (r * .85, 0), (r * .85, .01), (.0001, .01)], (x + .03, s * y, f["zpot"]), "noir", "x", 16, ferme=False)
    if V["genre"] == "berline":
        if V.get("levre"): S = []; hh = .62; [S.append([(XQ + .20, y, V["ZC"](XQ + .2) - .01), (XQ + .03 + .10 * (y / hh) ** 2, y, V["ZC"](XQ + .1) + .035 - .02 * (y / hh) ** 2), (XQ + .02 + .10 * (y / hh) ** 2, y, V["ZC"](XQ + .1) + .022 - .02 * (y / hh) ** 2), (XQ + .10, y, V["ZC"](XQ + .1) - .03)]) for y in [hh * (i / 6 - 1) for i in range(13)]]; loft("Levre", S, "laque", 40)
        return
    l = V["hw"] * .84; Y = [l * (i / 8 - 1) for i in range(17)]; prisme("Lame_av", [(XN + .015 - V["bombe"] * (y / V["hw"]) ** 2 * .96, y) for y in Y] + [(XN - .75, l), (XN - .75, -l)], "z", V["ZB"](XN) - .002, V["ZB"](XN) + .012, "laque") # lame avant, diffuseur, capot moteur, aileron
    [boite("Derive", (XQ + .36, -.57 + i * .19, .225), (.42, .012, .15), "laque", .004, (0, .22, 0)) for i in range(7)]; boite("Diffuseur", (XQ + .42, 0, .22), (.50, 1.35, .02), "noir", .004, (0, .30, 0))
    a, b = V["ouies"]; n = 7
    for i in range(n):
        x = mel(a, b, i / (n - 1)); c = V["cab"]; ok, p, m, _ = c.ray_cast(Vector((x, 0, 3)), Vector((0, 0, -1))); z = max(p.z if ok else 0, V["ZC"](x)); w = mel(.62, .42, i / (n - 1)); boite("Persienne", (x, 0, z + .008), (.085, w, .014), "laque", .004, (0, V["pente_ouie"], 0))
    if V.get("aile"):
        h, c, dx, w = V["aile"]; S = []; z1 = V["ZC"](XQ + .3)
        for i in range(17): y = w * (i / 8 - 1); q = abs(y / w); z = h - .05 * q ** 3; x = XQ + dx + .05 * q * q; S.append([(x + c * .5, y, z), (x + c * .25, y, z + .022), (x - c * .15, y, z + .030), (x - c * .5, y, z + .045), (x - c * .5, y, z + .036), (x - c * .1, y, z + .010), (x + c * .3, y, z - .010)])
        loft("Aileron", S, "laque", 40)
        for s in (1, -1): boite("Bout_aile", (XQ + dx + .03, s * w, h - .03), (c * 1.05, .012, .15), V["bout"], .005); prisme("Mat", [(XQ + dx + .10, h), (XQ + dx - .04, h + .01), (XQ + .30, z1 - .05), (XQ + .46, z1 - .05)], "y", s * .42, s * .432, "laque")
    if V.get("derive"): x0, x1, h = V["derive"]; c = V["cab"]; P = []; Q = [mel(x0, x1, i / 8) for i in range(9)]; Z = [max((c.ray_cast(Vector((x, .0, 3)), Vector((0, 0, -1)))[1] or Vector((0, 0, 0))).z, V["ZC"](x)) for x in Q]; prisme("Aileron_central", [(x, z - .03) for x, z in zip(Q, Z)] + [(x, z + h * min(1, i / 5)) for i, (x, z) in reversed(list(enumerate(zip(Q, Z))))], "y", -.008, .008, V["bout"])
SOCLE = dict(BASE, ep=.15, jeu=.042, arete=.05, bombe_ar=.20, becquet=.035, recul=.05, menton=.10, zmax=.62, zq=.98, gal=(.8, .5), pcab=6.5, pcab_ar=6.5, pb=.13, fus=.035, vz=.035, arc=.075, mont=.10, mb=.085, lun=.03, lunl=.13, cd=.05, toit_noir=False, protec="peinture", jonc="chrome", CR=[(-3, .030), (3, .030)], affleurant=True)
HYP = dict(SOCLE, genre="hypercar", ep=.10, jeu=.032, arete=.09, bombe=.42, bombe_ar=.24, becquet=.06, recul=.16, menton=.06, zmax=.40, zq=.86, gal=(1.0, .5), pcab=3.0, pcab_ar=2.6, pb=.10, fus=.14, vz=.055, arc=.085, mont=.16, mb=.16, lunl=.30, cd=-.06, toit_noir=True, protec="laque", CR=[(-2.3, .02), (-1.3, .03), (-.4, .11), (.5, .09), (1.3, .02), (2.4, .02)], jonc="laque")
J5 = dict(n=5, double=True, larg=.8, tordu=0., toutchemin=False); J10 = dict(n=10, double=False, larg=.8, tordu=.06, toutchemin=False)
AUTOS = {
 "kara": dict(SOCLE, genre="berline", nom="Kara S", couleur="#a8141c", L=4.86, W=1.90, H=1.42, E=2.90, pav=.83, rp=.352, lp=.245, jante=J10, levre=True, jonc="laque", bombe=.17,
   ZC=[(2.28, .70), (2.12, .80), (1.6, .905), (1.05, .965), (.8, .97), (-1.5, .98), (-1.95, 1.02), (-2.3, 1.055), (-2.58, 1.045)], ZE=[(2.28, .67), (2.05, .775), (1.45, .885), (.9, .905), (-.4, .935), (-1.3, .985), (-1.7, .995), (-2.58, 1.0)],
   HW=[(2.28, .85), (1.95, .925), (1.45, .945), (.5, .925), (-.6, .925), (-1.45, .95), (-2.1, .93), (-2.58, .875)], ZB=[(2.28, .24), (2.0, .18), (-2.0, .18), (-2.58, .30)], CR=[(-2, .02), (-.5, .045), (.6, .045), (1.6, .02)],
   cab=dict(xb=1.12, xtf=.26, xh=-.30, xtr=-1.18, xq=-2.05, hwb=.855, hwt=.625, dav=.045, dar=.07), xap=.93, xbp=-.02, xcp=-.98, xvit=-1.50, fuite=.33, xvav=.80, xret=.66,
   face=dict(calandre=[(0, .40), (.44, .40), (.56, .52), (.50, .66), (0, .68)], rayon=.04, cadre="laque", motif=("points", 7, .075, .020), motif_mat="laque", lettres=("KARA", .05, .735, "chrome", 1.8), plaque=.36, prof=.5,
     pieces=[("Phare", [(.52, .655), (.90, .725), (.93, .80), (.54, .735)], .006, "laque", .02), ("Optique", [(.62, .69), (.74, .712), (.74, .755), (.62, .735)], .011, "optique", .01), ("Optique2", [(.77, .717), (.87, .735), (.87, .775), (.77, .76)], .011, "optique", .01), ("Feu_de_jour", [(.535, .660), (.90, .727), (.90, .741), (.535, .674)], .013, "feu_blanc", .004),
             ("Prise_air", [(.64, .30), (.86, .33), (.86, .56), (.70, .50)], .005, "noir", .03), ("Lame_prise", [(.655, .40), (.86, .43), (.86, .445), (.655, .415)], .012, "laque", .004)]),
   dos=dict(prof=.45, pieces=[("Feu", [(.36, .84), (.93, .86), (.93, .95), (.42, .925)], .008, "rouge", .02), ("Feu_led", [(.42, .892), (.93, .908), (.93, .928), (.44, .910)], .013, "feu_rouge", .004), ("Feu_led2", [(.40, .850), (.93, .868), (.93, .878), (.405, .860)], .013, "feu_rouge", .003)], centre=[("Bandeau", [(0, .868), (.40, .868), (.42, .895), (0, .895)], .008, "laque", .008), ("Bouclier", [(0, .2), (.95, .2), (.95, .38), (.66, .42), (.55, .50), (0, .50)], .009, "laque", .02)], lettres=("KARA S", .05, .955, "chrome", 1.8), badge=("GT", -.60, .75), plaque=.68, echap=False, pots=[(.60, .045), (.48, .045)], zpot=.36)),
 "harmattan": dict(HYP, nom="Harmattan", couleur="#e8650e", L=4.62, W=2.03, H=1.16, E=2.70, pav=1.02, rp=.342, lp=.30, jante=J5, aile=(1.17, .30, .10, .84), bout="peinture",
   ZC=[(2.37, .40), (2.15, .50), (1.6, .615), (1.1, .695), (.8, .73), (-.9, .80), (-1.6, .85), (-2.24, .86)], ZE=[(2.37, .40), (2.1, .56), (1.75, .765), (1.35, .835), (.95, .775), (.45, .70), (-.2, .70), (-.8, .825), (-1.35, .915), (-1.8, .91), (-2.24, .87)],
   HW=[(2.37, .84), (2.0, .955), (1.35, .992), (.7, .945), (.1, .92), (-.5, .955), (-1.35, 1.01), (-1.9, .99), (-2.24, .94)], ZB=[(2.37, .13), (1.9, .12), (-1.7, .12), (-2.24, .34)],
   cab=dict(xb=1.18, xtf=.10, xh=-.15, xtr=-.80, xq=-1.95, hwb=.78, hwt=.47, dav=.05, dar=.07), xap=.86, xbp=-.36, xvit=-.72, fuite=.30, xvav=.72, xret=.52, flanc=[(-.90, .40), (-.62, .34), (-.55, .50), (-.66, .72), (-.86, .70)], ouies=(-.98, -1.72), pente_ouie=-.18,
   face=dict(calandre=[(0, .17), (.40, .17), (.46, .30), (.30, .35), (0, .36)], rayon=.03, motif=("h", 4, .012), motif_mat="laque", lettres=("HARMATTAN", .028, .43, "chrome", 1.6), plaque=.27, prof=1.0,
     pieces=[("Phare", [(.55, .47), (.90, .60), (.93, .69), (.60, .545)], .005, "laque", .015), ("Optique", [(.66, .53), (.80, .585), (.81, .625), (.67, .565)], .010, "optique", .01), ("Feu_de_jour", [(.555, .478), (.90, .606), (.90, .620), (.555, .492)], .012, "feu_blanc", .004), ("Feu_de_jour2", [(.60, .40), (.615, .40), (.585, .482), (.57, .482)], .010, "feu_blanc", .003),
             ("Prise_air", [(.52, .17), (.90, .20), (.92, .42), (.66, .37)], .005, "noir", .03), ("Lame_prise", [(.60, .28), (.90, .30), (.90, .312), (.60, .292)], .012, "laque", .004)]),
   dos=dict(prof=.5, pieces=[("Feu", [(.0, .755), (.95, .765), (.95, .80), (.0, .79)], .008, "laque", .006), ("Feu_led", [(.02, .767), (.94, .777), (.94, .789), (.02, .779)], .013, "feu_rouge", .003), ("Feu_griffe", [(.84, .66), (.94, .66), (.94, .765), (.90, .765)], .012, "feu_rouge", .004)], centre=[("Bandeau_grille", [(0, .46), (.80, .46), (.88, .72), (0, .74)], .006, "noir", .03), ("Bouclier", [(0, .2), (1.0, .2), (1.0, .42), (.6, .44), (0, .44)], .008, "laque", .02)], lettres=("HARMATTAN", .034, .712, "chrome", 1.8), badge=("V10", -.72, .60), plaque=.50, echap=False, pots=[(.13, .055)], zpot=.63)),
}
def decliner(source, **k): # une voiture à partir d'une autre : les dictionnaires se complètent
    d = dict(AUTOS[source])
    for a, v in k.items(): d[a] = {**d[a], **v} if isinstance(v, dict) and isinstance(d.get(a), dict) else v
    return d
AUTOS["agou"] = decliner("kara", nom="Agou", couleur="#6f7f8c", L=4.78, W=1.86, H=1.465, E=2.82, pav=.86, rp=.338, lp=.225, jante=R5, levre=False, jonc="chrome", bombe=.15, arete=.06,
   ZC=[(2.27, .74), (2.12, .83), (1.6, .93), (1.05, .985), (.8, .99), (-1.5, 1.0), (-1.95, 1.04), (-2.3, 1.065), (-2.51, 1.055)], ZE=[(2.27, .71), (2.05, .805), (1.45, .905), (.9, .93), (-.4, .955), (-1.3, .985), (-1.7, .995), (-2.51, 1.01)],
   HW=[(2.27, .84), (1.95, .905), (1.45, .925), (.5, .915), (-.6, .915), (-1.41, .925), (-2.1, .91), (-2.51, .855)], CR=[(-2, .02), (0, .028), (1.6, .02)],
   cab=dict(xb=1.12, xtf=.24, xh=-.35, xtr=-1.30, xq=-2.0, hwb=.845, hwt=.640, dar=.055), xcp=-1.0, xvit=-1.52, fuite=.26, xvav=.80,
   face=dict(calandre=[(0, .44), (.40, .44), (.50, .56), (.47, .73), (0, .75)], cadre="chrome", motif=("h", 6, .012), motif_mat="chrome", lettres=("AGOU", .055, .80, "chrome", 1.8), plaque=.37,
     pieces=[("Phare", [(.51, .69), (.89, .74), (.92, .845), (.53, .79)], .006, "laque", .025), ("Optique", [(.58, .715), (.70, .73), (.70, .795), (.58, .78)], .011, "optique", .02), ("Optique2", [(.74, .737), (.85, .75), (.85, .812), (.74, .80)], .011, "optique", .02), ("Feu_de_jour", [(.52, .694), (.89, .742), (.89, .756), (.52, .708)], .013, "feu_blanc", .004),
             ("Prise_air", [(.58, .34), (.84, .36), (.84, .50), (.64, .47)], .005, "noir", .03), ("Jonc_bas_av", [(.58, .325), (.85, .345), (.85, .358), (.58, .338)], .011, "chrome", .004)], centre=[("Prise_basse", feuille(0, .29, .50, .40), .005, "noir", .03)]),
   dos=dict(pieces=[("Feu", [(.44, .82), (.93, .84), (.93, .97), (.50, .95)], .008, "rouge", .03), ("Feu_led", [(.50, .845), (.93, .862), (.93, .876), (.505, .859)], .013, "feu_rouge", .003), ("Feu_led2", [(.53, .92), (.93, .937), (.93, .951), (.535, .934)], .013, "feu_rouge", .003)], centre=[("Bandeau", feuille(0, .872, .46, .892), .010, "chrome", .006), ("Bouclier", [(0, .2), (.95, .2), (.95, .36), (.66, .38), (.60, .44), (0, .44)], .009, "plastique", .02)], lettres=("AGOU", .05, .955, "chrome", 1.8), badge=("2.0 T", -.60, .75), pots=[(.58, .042)], zpot=.34))
AUTOS["fazao"] = decliner("agou", nom="Fazao", couleur="#0d1116", L=5.24, W=1.94, H=1.495, E=3.14, pav=.90, rp=.362, lp=.245, jante=dict(n=14, double=False, larg=.7, tordu=0., toutchemin=False), bombe=.13, arete=.045,
   ZC=[(2.47, .79), (2.32, .875), (1.8, .965), (1.2, 1.01), (.9, 1.015), (-1.6, 1.02), (-2.1, 1.05), (-2.5, 1.07), (-2.77, 1.06)], ZE=[(2.47, .76), (2.25, .85), (1.6, .935), (1.0, .955), (-.4, .975), (-1.5, 1.0), (-2.0, 1.01), (-2.77, 1.02)],
   HW=[(2.47, .885), (2.1, .945), (1.57, .965), (.5, .955), (-.6, .955), (-1.57, .965), (-2.3, .95), (-2.77, .895)], ZB=[(2.47, .25), (2.1, .19), (-2.1, .19), (-2.77, .31)], CR=[(-2, .02), (0, .022), (1.8, .02)],
   cab=dict(xb=1.22, xtf=.34, xh=-.45, xtr=-1.60, xq=-2.22, hwb=.885, hwt=.675, dar=.05), xap=1.02, xbp=.05, xcp=-1.12, xvit=-1.80, fuite=.22, xvav=.90, xret=.76,
   face=dict(calandre=[(0, .42), (.42, .42), (.46, .48), (.46, .80), (0, .82)], cadre="chrome", motif=("v", 22, .012), lettres=("FAZAO", .05, .865, "chrome", 1.9), plaque=.36,
     pieces=[("Phare", [(.50, .72), (.93, .755), (.95, .865), (.50, .835)], .006, "laque", .02)] + [("Optique", [(.545 + i * .13, .748 + i * .01), (.645 + i * .13, .756 + i * .01), (.645 + i * .13, .815 + i * .01), (.545 + i * .13, .807 + i * .01)], .011, "optique", .01) for i in range(3)] + [("Feu_de_jour", [(.50, .840), (.95, .870), (.95, .884), (.50, .854)], .012, "feu_blanc", .004),
             ("Prise_air", [(.54, .31), (.88, .33), (.88, .50), (.56, .48)], .005, "noir", .03), ("Jonc_bas_av", [(.54, .40), (.90, .42), (.90, .434), (.54, .414)], .012, "chrome", .004)]),
   dos=dict(pieces=[("Feu", [(.0, .86), (.95, .875), (.95, .955), (.0, .94)], .008, "rouge", .008), ("Feu_led", [(.02, .893), (.94, .908), (.94, .922), (.02, .907)], .013, "feu_rouge", .003)], centre=[("Bouclier", [(0, .2), (.95, .2), (.95, .36), (0, .36)], .009, "plastique", .02), ("Jonc_bouclier", feuille(0, .40, .80, .415), .010, "chrome", .004)], lettres=("FAZAO", .05, .985, "chrome", 2.0), badge=("L", -.62, .75), pots=[(.62, .05)], zpot=.325))
AUTOS["keran"] = decliner("harmattan", nom="Kéran", couleur="#0c3fae", L=4.80, W=2.02, H=1.145, pav=1.06, E=2.74, jante=dict(n=9, double=False, larg=.8, tordu=.10, toutchemin=False), aile=None, derive=(-.95, -2.15, .16), bout="laque", bombe=.36, menton=.05,
   ZC=[(2.37, .44), (2.15, .54), (1.6, .64), (1.1, .705), (.8, .735), (-.9, .79), (-1.6, .82), (-2.1, .85), (-2.43, .905)], ZE=[(2.37, .44), (2.1, .60), (1.75, .78), (1.37, .84), (.95, .78), (.45, .71), (-.2, .71), (-.8, .82), (-1.37, .905), (-1.9, .895), (-2.43, .90)],
   HW=[(2.37, .82), (2.0, .95), (1.37, .985), (.7, .94), (.1, .925), (-.5, .95), (-1.37, 1.0), (-2.0, .965), (-2.43, .885)], ZB=[(2.37, .13), (1.9, .12), (-1.7, .12), (-2.43, .38)],
   cab=dict(xb=1.16, xtf=.06, xh=-.20, xtr=-.95, xq=-2.15, hwb=.78, hwt=.46), xbp=-.40, xvit=-.80, fuite=.34, flanc=[(-.94, .36), (-.64, .33), (-.58, .44), (-.74, .64), (-.92, .66)], ouies=(-1.10, -1.60), pente_ouie=-.20,
   face=dict(calandre=[(0, .17), (.26, .17), (.34, .33), (.20, .38), (0, .385)], motif=("points", 5, .06, .016), lettres=("KÉRAN", .04, .455, "chrome", 1.8),
     pieces=[("Phare", [(.52, .53), (.88, .63), (.91, .715), (.56, .60)], .005, "laque", .015)] + [("Optique", [(.585 + i * .085, .562 + i * .024), (.645 + i * .085, .579 + i * .024), (.645 + i * .085, .617 + i * .024), (.585 + i * .085, .598 + i * .024)], .010, "feu_blanc", .006) for i in range(4)] + [("Prise_air", [(.46, .17), (.90, .20), (.92, .46), (.74, .44)], .005, "noir", .03), ("Lame_prise", [(.56, .25), (.91, .33), (.91, .345), (.56, .265)], .012, "laque", .004)]),
   dos=dict(pieces=[("Feu", [(.40, .74), (.90, .74), (.90, .80), (.40, .80)], .008, "laque", .01)] + [("Feu_led", [(.42 + i * .125, .752), (.52 + i * .125, .752), (.50 + i * .125, .788), (.40 + i * .125, .788)], .013, "feu_rouge", .003) for i in range(4)], centre=[("Bandeau_grille", [(0, .48), (.72, .48), (.80, .68), (0, .70)], .006, "noir", .03), ("Bouclier", [(0, .2), (1.0, .2), (1.0, .42), (.6, .46), (0, .46)], .008, "laque", .02)], lettres=("KÉRAN", .045, .655, "chrome", 1.8), badge=("V12", -.70, .62), plaque=.54, pots=[(.30, .045), (.20, .045)], zpot=.63))
AUTOS["oti"] = decliner("harmattan", nom="Oti", genre_jeu="electrique", couleur="#e9ecef", L=4.56, W=2.0, H=1.18, E=2.74, pav=.94, jante=dict(n=6, double=False, larg=2.2, tordu=.05, toutchemin=False), aile=(1.02, .24, .10, .80), bout="laque", bombe=.38,
   ZC=[(2.31, .46), (2.1, .55), (1.6, .64), (1.1, .71), (.8, .745), (-.9, .82), (-1.6, .87), (-2.25, .88)], ZE=[(2.31, .46), (2.05, .60), (1.75, .77), (1.37, .835), (.95, .78), (.45, .71), (-.2, .725), (-.8, .82), (-1.37, .90), (-1.8, .90), (-2.25, .88)],
   cab=dict(xb=1.22, xtf=.18, xh=-.15, xtr=-.90, xq=-2.0, hwb=.79, hwt=.49), xvav=.78, xret=.58, flanc=[(-.94, .58), (-.64, .56), (-.56, .64), (-.66, .73), (-.92, .73)], ouies=(-1.05, -1.75),
   face=dict(calandre=[(0, .19), (.60, .19), (.66, .25), (.50, .29), (0, .30)], lettres=("OTI", .05, .485, "laque", 2.2),
     pieces=[("Phare", [(.02, .515), (.90, .625), (.90, .655), (.02, .545)], .005, "laque", .006), ("Feu_de_jour", [(.03, .523), (.89, .632), (.89, .645), (.03, .536)], .010, "feu_blanc", .003), ("Optique", [(.66, .53), (.84, .565), (.84, .60), (.66, .572)], .008, "optique", .008), ("Prise_air", [(.72, .22), (.90, .24), (.92, .46), (.80, .44)], .005, "noir", .03)]),
   dos=dict(pieces=[("Feu", [(.0, .77), (.95, .77), (.95, .81), (.0, .81)], .008, "laque", .006), ("Feu_led", [(.02, .783), (.94, .783), (.94, .797), (.02, .797)], .013, "feu_rouge", .003), ("Feu_retour", [(.90, .56), (.94, .56), (.94, .77), (.90, .77)], .012, "feu_rouge", .003)], centre=[("Bandeau_grille", [(0, .46), (.70, .46), (.74, .60), (0, .60)], .006, "noir", .03), ("Bouclier", [(0, .2), (1.0, .2), (1.0, .42), (.6, .44), (0, .44)], .008, "laque", .02)], lettres=("OTI", .06, .69, "laque", 2.4), badge=("E", -.76, .66), plaque=.52, pots=[]))
def cotes_basses(cle):
    global V, EMP, XAV, XAR, RP, LP, YR, JANTE, COULEUR, TOIT_NOIR, JANTES
    V = dict(AUTOS[cle]); V.update(V["cab"]); E = V["E"]; EMP, XAV, XAR, RP, LP, JANTE, COULEUR = E, E / 2, -E / 2, V["rp"], V["lp"], V["jante"], V["couleur"]
    for k in ("ZC", "ZE", "HW", "ZB", "CR"): V[k] = courbe(V[k])
    V["XN"] = XAV + V["pav"]; V["XQ"] = V["XN"] - V["L"]; V["hw"] = V["W"] / 2 - .003; YR = V["W"] / 2 - LP / 2 - .022; V["zt"] = V["H"] - .046; V["z0"] = min(V["ZC"](V["xb"]), V["ZE"](0)) - .08; V["zc"] = V["ZC"](V["xb"]); TOIT_NOIR = True; JANTES = "#2b2d31"
def batir(cle):
    global COL
    COULEUR_ = AUTOS[cle]["couleur"]; vider(); cotes_basses(cle); MATS.clear(); materiaux(); extra(); COL = bpy.data.collections.new(cle); bpy.context.scene.collection.children.link(COL)
    for f in (cv_caisse_basse, cv_bulle, cv_avant, cv_arriere, cv_finitions, roues): f()
    zb = max(.165, V["ZB"](0)); return dict(nom=V["nom"], boite=[-round(V["W"] / 2 + .17, 3), -round(V["XN"], 3), zb, round(V["W"] / 2 + .17, 3), -round(V["XQ"], 3), V["H"]], rayon=RP, essieu=EMP / 2, voie=round(YR, 3), demi_l=round(V["W"] / 2 - .02, 3), couleur=COULEUR_, genre=V.get("genre_jeu", V["genre"]))
if __name__ == "__main__":
    cle = sys.argv[1]
    if "--rendu" in sys.argv:
        a = sys.argv[sys.argv.index("--rendu") + 1:]; batir(cle); racine = COL; bpy.context.view_layer.update(); studio(); rendre(os.path.join(a[0], cle), a[1].split(",") if len(a) > 1 else ["avant", "arriere"], 720, 405, 8); print("rendu", cle, sum(len(p.vertices) - 2 for o in racine.objects if o.type == "MESH" for p in o.data.polygons))
    else: # même sortie que les utilitaires : une caisse, quatre roues, et la fiche
        t = open(os.path.join(ICI, "utilitaires.py"), encoding="utf-8").read(); t = t[t.index("def sortir(cle):"):t.index("\nif __name__ ==")]; d = '{"taxi": taxi, "bus": bus, "camion": camion, "moto": moto}[cle]()'; assert d in t; exec(t.replace(d, "batir(cle)")); sortir(cle)
