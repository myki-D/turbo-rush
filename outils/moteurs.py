# Sons des véhicules et des personnages, entièrement calculés (numpy) : aucun enregistrement repris ailleurs.
# Chaque famille de moteurs a deux boucles exactes, au ralenti et en charge, que le jeu mélange selon le régime.
import os, wave, numpy as np
SR = 32000; G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "sons"); g = np.random.default_rng(9)
def ecrire(n, x, v=.8):
    x = x - x.mean(); x = np.clip(x / np.abs(x).max() * v, -1, 1); w = wave.open(os.path.join(G, n + ".wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
def filtre(x, f): F = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * f(q), len(x)) # circulaire : la boucle reste exacte
def bande(x, a, b, o=2): return filtre(x, lambda f: 1 / (1 + (f / b) ** (2 * o)) * (f / a) ** 2 / (1 + (f / a) ** 2))
def bosse(f, c, l, h): return h * np.exp(-.5 * ((f - c) / l) ** 2)
def moteur(nom, tr, cyl, calage, echap, admission, bruit, dur, cogne=0., turbo=0., tours=48, sat=1.3, coupe=2600):
    """tr : tours par minute ; calage : écarts d'allumage (irrégularité = grondement) ; echap : bosses (centre, largeur, hauteur) du tuyau."""
    f0 = tr / 60; n = int(round(SR / f0 * 2)) * (tours // 2); cycle = n / (tours // 2); t = np.arange(n); x = np.zeros(n); cl = np.zeros(n)
    force = 1 + g.normal(0, .05, cyl) # chaque cylindre a son caractère, chaque explosion varie à peine
    for c in range(tours // 2):
        for k in range(cyl):
            p = (c + (k + calage[k % len(calage)]) / cyl) * cycle + g.normal(0, .0012 * cycle); d = ((t - p) % n) / SR; a = force[k] * g.normal(1, .035); m = d < .09; dm = d[m]
            x[m] += a * (dm / dur) * np.exp(1 - dm / dur) - .55 * a * (dm / (dur * 2.3)) * np.exp(1 - dm / (dur * 2.3)) # bouffée de pression puis dépression
            if cogne: cl[m] += a * np.exp(-dm * 900) * np.sin(2 * np.pi * 1750 * dm + k) # claquement du gazole
    y = filtre(x, lambda f: (.10 + sum(bosse(f, *e) for e in echap)) * (f / 28) ** 2 / (1 + (f / 28) ** 2) / (1 + (f / coupe) ** 4)); y /= y.std()
    y = np.tanh(y * sat * .55) / .55; env = np.abs(bande(x, 15, 150)); env /= env.mean(); s = g.standard_normal(n)
    ad = filtre(s, lambda f: sum(bosse(f, *e) for e in admission)); y += bruit * ad / ad.std() * (.35 + .65 * env)
    if cogne: y += cogne * bande(cl, 700, 3200) / np.abs(cl).max() * 3
    if turbo: k = round(n * 2350 / SR); y += turbo * (np.sin(2 * np.pi * k * t / n + .8 * np.sin(2 * np.pi * 3 * t / n)) * .5 + bande(g.standard_normal(n), 1900, 3000) * .6)
    ecrire(nom, bande(y, 32, 5200), .78)
D = 0. # calage régulier
FAMILLES = { # ralenti puis charge
    "4x4": [dict(tr=1100, cyl=6, calage=[D, .16, -.05, .13, D, .1], echap=[(62, 24, 1.3), (128, 40, 1.), (270, 90, .30)], admission=[(420, 260, 1)], bruit=.10, dur=.0050, sat=1.6), dict(tr=3300, cyl=6, calage=[D, .10, -.03, .08, D, .06], echap=[(95, 45, 1.2), (190, 70, 1.), (420, 140, .42), (900, 300, .10)], admission=[(700, 420, 1)], bruit=.20, dur=.0030, sat=2.0, turbo=.035)],
    "suv": [dict(tr=1100, cyl=4, calage=[D, .02], echap=[(75, 26, 1.), (150, 45, .8), (300, 90, .16)], admission=[(380, 220, 1)], bruit=.06, dur=.0062, sat=1.0, coupe=1700), dict(tr=3300, cyl=4, calage=[D, .015], echap=[(112, 40, 1.1), (222, 60, .7), (440, 130, .20)], admission=[(620, 360, 1)], bruit=.14, dur=.0042, sat=1.15, coupe=2000)],
    "crossover": [dict(tr=1150, cyl=4, calage=[D, .05, D, -.04], echap=[(80, 28, 1.), (165, 50, .9), (420, 130, .30)], admission=[(520, 280, 1)], bruit=.08, dur=.0044, sat=1.4), dict(tr=3800, cyl=4, calage=[D, .04, D, -.03], echap=[(128, 45, 1.), (255, 75, 1.), (520, 160, .55), (1150, 340, .20)], admission=[(1100, 600, 1)], bruit=.20, dur=.0024, sat=1.9, turbo=.06, coupe=3300)],
    "pickup": [dict(tr=900, cyl=4, calage=[D, .03], echap=[(58, 22, 1.2), (118, 40, 1.), (240, 80, .4)], admission=[(500, 300, 1)], bruit=.12, dur=.0044, cogne=.42, sat=1.5), dict(tr=2700, cyl=4, calage=[D, .03], echap=[(92, 38, 1.2), (180, 60, 1.), (380, 130, .45)], admission=[(800, 450, 1)], bruit=.20, dur=.0032, cogne=.26, sat=1.8, turbo=.05)],
    "camion": [dict(tr=650, cyl=6, calage=[D, .03], echap=[(48, 18, 1.3), (98, 34, 1.), (200, 70, .5)], admission=[(450, 300, 1)], bruit=.16, dur=.0060, cogne=.55, sat=1.7, tours=32), dict(tr=1900, cyl=6, calage=[D, .03], echap=[(96, 36, 1.3), (190, 60, 1.), (330, 110, .5)], admission=[(700, 420, 1)], bruit=.28, dur=.0036, cogne=.30, sat=1.9, turbo=.09)],
    "taxi": [dict(tr=950, cyl=4, calage=[D, .09, -.04, .07], echap=[(66, 26, 1.), (150, 50, 1.), (330, 110, .4)], admission=[(600, 330, 1)], bruit=.14, dur=.0046, cogne=.10, sat=1.4), dict(tr=3100, cyl=4, calage=[D, .06, -.03, .05], echap=[(105, 40, 1.), (210, 65, 1.), (500, 160, .5)], admission=[(900, 480, 1)], bruit=.24, dur=.0030, cogne=.05, sat=1.7)],
    "moto": [dict(tr=1500, cyl=1, calage=[D], echap=[(85, 34, 1.), (175, 55, 1.), (390, 130, .45)], admission=[(900, 420, 1)], bruit=.12, dur=.0042, sat=1.5), dict(tr=5200, cyl=1, calage=[D], echap=[(115, 45, 1.), (232, 70, 1.), (480, 150, .55), (1000, 300, .18)], admission=[(1400, 650, 1)], bruit=.20, dur=.0026, sat=1.8, tours=96, coupe=3200)],
}
KLAXONS = {"4x4": (330, 415, .9), "suv": (392, 494, .8), "crossover": (440, 554, 1.), "pickup": (349, 440, 1.), "camion": (155, 196, 1.4), "taxi": (466, 587, .7), "moto": (620, 0, .6)}
def klaxon(nom, a, b, dur): # boucle d'une demi-seconde : on klaxonne tant que la touche est tenue
    n = SR // 2; t = np.arange(n) / SR; x = np.zeros(n)
    for f in (a, b, a * 1.26 if nom == "camion" else 0):
        if not f: continue
        f = round(f / 2) * 2; e = np.sin(2 * np.pi * f * t); x += np.tanh(2.6 * dur * (e + .32 * np.sin(4 * np.pi * f * t + .6) + .10 * np.sin(6 * np.pi * f * t)))
    r = [(900, 420, 1.), (2300, 700, .6), (3300, 800, .22)] if nom not in ("camion",) else [(320, 200, 1.), (800, 420, .9), (1700, 600, .35)]
    y = filtre(x, lambda f: .25 + sum(bosse(f, *q) for q in r)); y += .02 * bande(g.standard_normal(n), 800, 3000) * y.std(); ecrire("klaxon_" + nom, bande(y, 140, 6500), .62)
VOY = {"a": ((740, 90, 1), (1240, 110, .6), (2500, 170, .28), (3500, 250, .12)), "e": ((420, 70, 1), (2020, 130, .5), (2600, 170, .35), (3500, 250, .15)), "o": ((450, 70, 1), (820, 90, .7), (2450, 180, .14), (3300, 250, .06)), "i": ((290, 60, 1), (2250, 130, .4), (3000, 180, .3), (3600, 250, .12)), "u": ((330, 60, 1), (750, 90, .4), (2250, 180, .08), (3300, 250, .04))}
def voix(nom, syll, f, ec=1., rauque=.03): # syllabes : (voyelle, durée, hauteur, consonne) ; un ton de colère, pas des mots
    out = []
    for v, d, h, c in syll:
        n = int(SR * d); t = np.arange(n) / SR; u = t / d; fo = f * h * (1.12 - .30 * u + .10 * np.sin(np.pi * u)) * (1 + .012 * np.sin(2 * np.pi * 5.5 * t) + rauque * .4 * np.interp(t, np.linspace(0, d, 24), g.normal(0, 1, 24))); ph = np.cumsum(fo) / SR; so = np.interp(ph % 1, [0, .40, .56, .62, 1], [0, 1, .2, -1, 0]) * (1 + rauque * 3 * np.sin(np.pi * ph)) + (.05 + rauque) * g.standard_normal(n); y = np.zeros(n); F = np.fft.rfft(so); q = np.fft.rfftfreq(n, 1 / SR)
        for fr, l, a in VOY[v]: y += a * np.fft.irfft(F / (1 + ((q - fr * ec) / l) ** 2), n)
        y *= np.minimum(1, t / .018) * np.minimum(1, (d - t) / .05); y /= np.abs(y).max()
        if c: m = int(SR * .055); s = g.standard_normal(m); F2 = np.fft.rfft(s); q2 = np.fft.rfftfreq(m, 1 / SR); s = np.fft.irfft(F2 * np.exp(-.5 * ((q2 - {"t": 3600, "k": 1900, "p": 700, "s": 5200}[c]) / 900) ** 2), m) * np.exp(-np.arange(m) / SR * (30 if c == "s" else 90)); out.append(s / np.abs(s).max() * .35)
        out.append(y)
    x = np.concatenate(out); x += .16 * np.r_[np.zeros(900), x[:-900]]; ecrire(nom, bande(x, 110, 6000), .75)
def souffle(n): return g.standard_normal(n)
def bruits():
    n = int(SR * .30); t = np.arange(n) / SR; ecrire("coup", np.sin(2 * np.pi * (70 * t + 55 * np.exp(-t * 40) / 40 * -1)) * np.exp(-t * 26) + .7 * bande(souffle(n), 300, 1500) * np.exp(-t * 55) * 2, .9) # impact sourd
    n = int(SR * .24); t = np.arange(n) / SR; u = t / .24; ecrire("elan", bande(souffle(n), 500, 2600) * np.sin(np.pi * u) ** 3, .5)
    n = int(SR * .55); t = np.arange(n) / SR; ecrire("portiere", (np.sin(2 * np.pi * 88 * t) * np.exp(-t * 22) + .5 * bande(souffle(n), 200, 1800) * np.exp(-t * 38) * 2 + .35 * np.sin(2 * np.pi * 1450 * t) * np.exp(-((t - .02) / .004) ** 2)), .85)
    n = int(SR * .42); t = np.arange(n) / SR; ecrire("tole", sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t * k) for f, a, k, p in ((132, 1, 17, 0), (241, .6, 21, 1), (388, .4, 26, 2), (655, .22, 34, .5), (1040, .12, 45, 1.4))) + .5 * bande(souffle(n), 200, 1600) * np.exp(-t * 60) * 2, .85)
    n = int(SR * .62); t = np.arange(n) / SR; u = t / .62; ecrire("turbo", (bande(souffle(n), 1400, 5200) * (.55 + .45 * np.sin(2 * np.pi * 26 * t * (1 - .4 * u))) + .25 * np.sin(2 * np.pi * (2900 * t - 1700 * t * t))) * np.minimum(1, t / .012) * np.exp(-t * 6.5), .5) # soupape de décharge
    n = SR * 6; t = np.arange(n) / n; e = .45 + .35 * np.sin(2 * np.pi * t) + .20 * np.sin(2 * np.pi * 3 * t + 1); s = souffle(n); ecrire("brise", bande(s, 120, 520) * e + .25 * bande(s, 900, 2600) * e ** 3, .6) # rafales dans les feuilles
    n = int(SR * .2); t = np.arange(n) / SR; ecrire("pas", bande(souffle(n), 180, 1300) * (np.exp(-t * 60) + .5 * np.exp(-((t - .06) / .02) ** 2)), .5)
# Berlines (six cylindres en ligne, rond), hypercars (douze cylindres qui hurle) et électrique (sifflement des moteurs) : tirage à part, les autres sons ne changent pas.
SPORT = {
    "berline": [dict(tr=1000, cyl=6, calage=[D, .02], echap=[(70, 26, 1.1), (150, 46, 1.), (310, 95, .30)], admission=[(460, 260, 1)], bruit=.06, dur=.0050, sat=1.25), dict(tr=3600, cyl=6, calage=[D, .015], echap=[(180, 60, 1.), (360, 95, 1.), (720, 200, .40), (1300, 380, .10)], admission=[(900, 480, 1)], bruit=.15, dur=.0026, sat=1.6, turbo=.03, coupe=3000)],
    "hypercar": [dict(tr=1300, cyl=12, calage=[D, .05, -.02, .04], echap=[(130, 45, 1.2), (262, 80, 1.), (520, 160, .45)], admission=[(700, 380, 1)], bruit=.10, dur=.0026, sat=1.7), dict(tr=5400, cyl=12, calage=[D, .02], echap=[(270, 60, .55), (540, 130, 1.), (1080, 260, .85), (1900, 500, .35)], admission=[(1500, 800, 1)], bruit=.18, dur=.0011, sat=2.1, tours=96, coupe=4600)],
}
KLAXONS.update(berline=(415, 523, 1.), hypercar=(494, 622, 1.1), electrique=(587, 740, .8))
def electrique(nom, base, aigu, vent): # ondes des moteurs et de l'onduleur, accordées pour boucler sur une seconde
    n = SR; t = np.arange(n) / SR; x = np.zeros(n)
    for r, a in ((1, 1.), (2, .55), (3, .32), (5.02, .16)): f = round(base * r); x += a * np.sin(2 * np.pi * f * t + .35 * np.sin(2 * np.pi * 4 * t) + r)
    for r, a in ((1, 1.), (1.335, .7), (2.01, .35)): f = round(aigu * r); x += .30 * a * np.sin(2 * np.pi * f * t + .8 * np.sin(2 * np.pi * 3 * t))
    b = bande(g.standard_normal(n), 300, 1600); ecrire(nom, bande(x + vent * b / b.std(), 40, 5200), .6)
def sport():
    global g
    g = np.random.default_rng(21)
    for k, (a, b) in SPORT.items(): moteur(f"moteur_{k}_bas", **a); moteur(f"moteur_{k}_haut", **b); klaxon(k, *KLAXONS[k])
    electrique("moteur_electrique_bas", 96, 610, .10); electrique("moteur_electrique_haut", 212, 1370, .22); klaxon("electrique", *KLAXONS["electrique"])
def petarade(): # quatre claquements d'échappement, serrés puis espacés
    global g
    g = np.random.default_rng(33); n = int(SR * .62); t = np.arange(n) / SR; y = np.zeros(n)
    for d, a in ((.0, .8), (.075, 1.), (.17, .62), (.31, .42)):
        u = t - d; m = u >= 0; y[m] += a * (np.exp(-u[m] * 42) * np.sin(2 * np.pi * (150 * u[m] + 1.6 * (1 - np.exp(-u[m] * 60)))) + 1.6 * np.exp(-u[m] * 75) * bande(souffle(n), 260, 2400)[m])
    ecrire("petarade", bande(np.tanh(y * 1.5), 60, 5200), .8)
if __name__ == "__main__" and "petarade" in os.sys.argv: petarade(); raise SystemExit
if __name__ == "__main__" and "sport" in os.sys.argv: sport(); raise SystemExit
if __name__ == "__main__":
    for k, (a, b) in FAMILLES.items(): moteur(f"moteur_{k}_bas", **a); moteur(f"moteur_{k}_haut", **b); klaxon(k, *KLAXONS[k])
    voix("voix_h1", [("e", .16, 1.25, ""), ("o", .22, 1.05, "")], 128, rauque=.05); voix("voix_h2", [("o", .13, 1.1, "k"), ("a", .16, 1.35, "t"), ("e", .13, 1.2, "p"), ("a", .30, 1.0, "k")], 118, .97, .08); voix("voix_h3", [("a", .12, 1.2, "t"), ("u", .10, 1.15, ""), ("e", .18, 1.4, "s"), ("o", .12, 1.1, "k"), ("a", .26, .95, "p")], 108, .94, .10)
    voix("voix_f1", [("e", .15, 1.3, ""), ("a", .26, 1.1, "")], 222, 1.14); voix("voix_f2", [("a", .12, 1.2, "t"), ("i", .11, 1.35, "k"), ("a", .14, 1.25, "p"), ("e", .28, 1.05, "")], 215, 1.15, .05); voix("voix_mal", [("u", .10, 1.0, ""), ("a", .16, .85, "")], 120, .96, .12); bruits(); sport()
