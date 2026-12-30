# Radio, pluie, tonnerre et marché, fabriqués par calcul (numpy). Trois airs originaux dans l'esprit des musiques de la côte : highlife, afro, zouk.
# Usage : python outils/radio.py [highlife afro zouk pluie tonnerre marche]
import sys, os, importlib.util, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location("sons", os.path.join(ICI, "sons.py")); sons = importlib.util.module_from_spec(sp); sp.loader.exec_module(sons)
SR = sons.SR; bande = sons.bande; ecrire = sons.ecrire; g = np.random.default_rng(7); note = lambda n: 440 * 2 ** ((n - 69) / 12)
def corde(f, d, clair=.5): # corde pincée : bruit qui tourne dans une boucle qui l'adoucit
    p = max(2, int(SR / f)); n = int(SR * d); e = g.uniform(-1, 1, p); e = np.convolve(np.r_[e, e, e], np.ones(3) / 3, "same")[p:2 * p] * (1 - clair) + e * clair; T = int(np.ceil(n / p)) + 1; L = [e]
    for _ in range(T): e = .996 * (.5 * e + .5 * np.roll(e, 1)); L.append(e)
    x = np.concatenate(L)[:n]; x -= x.mean(); return x * np.minimum(1, np.arange(n) / 60) * np.minimum(1, (n - np.arange(n)) / 900)
def basse(f, d): t = np.arange(int(SR * d)) / SR; return np.tanh(1.6 * np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.2) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .03)
def nappe(f, d): t = np.arange(int(SR * d)) / SR; x = sum(np.sin(2 * np.pi * f * k * t * (1 + .0016 * j) + j) / k ** 1.6 for k in (1, 2, 3, 4) for j in (-1, 1)); return x * np.minimum(1, t / .12) * np.minimum(1, (d - t) / .15) * .3
def cuivre(f, d): t = np.arange(int(SR * d)) / SR; v = f * (1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .25)); ph = 2 * np.pi * np.cumsum(v) / SR; a = np.minimum(1, t / .035) * np.minimum(1, (d - t) / .06); return sum(np.sin(k * ph) / k * np.minimum(1, a * 1.3) ** k for k in range(1, 8)) * a * .5
def caisse(d=.18): n = int(SR * d); t = np.arange(n) / SR; return bande(g.standard_normal(n), 900, 7000) * np.exp(-t * 28) + .6 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
def grosse(d=.28): t = np.arange(int(SR * d)) / SR; return np.sin(2 * np.pi * (52 * t + 9 * (1 - np.exp(-t * 28)) / 2.6)) * np.exp(-t * 13)
def secoue(v=1.): n = int(SR * .055); t = np.arange(n) / SR; return v * bande(g.standard_normal(n), 4500, 12000) * np.sin(np.pi * np.minimum(1, t / .055)) ** 2 * .8
def cloche(f=820, d=.16): t = np.arange(int(SR * d)) / SR; return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.48 * t)) * np.exp(-t * 26)
def tambour(f, d=.22): t = np.arange(int(SR * d)) / SR; return np.sin(2 * np.pi * (f * t + f * .012 * (1 - np.exp(-t * 45)))) * np.exp(-t * 17) + .12 * g.standard_normal(len(t)) * np.exp(-t * 160)
class Piste:
    def __init__(s, bpm, mes): s.pas = 60 / bpm / 4; s.n = int(SR * s.pas * 16 * mes); s.x = np.zeros(s.n); s.mes = mes
    def met(s, x, m, p, v=1.): i = int((m * 16 + p) * s.pas * SR + g.normal(0, 40)) % s.n; k = np.arange(i, i + len(x)) % s.n; s.x[k] += x * v # la fin déborde sur le début : boucle parfaite
    def fin(s, nom):
        x = s.x.copy()
        for d, v in ((.031, .16), (.047, .12), (.083, .08), (.121, .05)): x += v * np.roll(s.x, int(d * SR))
        x = bande(x, 45, 9000); ecrire(nom, np.tanh(x / np.abs(x).max() * 1.7), .8)
def highlife():
    p = Piste(112, 16); A = [(55, (67, 71, 74)), (60, (67, 72, 76)), (62, (66, 69, 74)), (55, (67, 71, 74))]; g1 = [0, 2, 1, 2, 0, 1, 2, 1]
    for m in range(16):
        r, ac = A[m % 4]
        for i in range(8): p.met(corde(note(ac[g1[i]] + (12 if i in (3, 6) else 0)), .5, .75), m, i * 2 + (1 if i % 4 == 3 else 0), .55)
        for i, q in ((0, 0), (3, 7), (6, 12), (8, 0), (11, 7), (14, 4)): p.met(basse(note(r - 12 + q), .34), m, i, .8)
        for i in range(16): p.met(secoue(.5 + .5 * (i % 4 == 2)), m, i, .22)
        for i in (0, 3, 6, 10, 12): p.met(cloche(), m, i, .20)
        for i in (0, 8): p.met(grosse(), m, i, .8)
        for i in (4, 12): p.met(caisse(), m, i, .35)
        for i, f in ((2, 210), (3, 210), (7, 160), (10, 210), (11, 260), (14, 160)): p.met(tambour(f), m, i, .4)
    ME = [(0, 74, 3), (3, 76, 1), (4, 79, 4), (8, 78, 2), (10, 76, 2), (12, 74, 4), (16, 76, 3), (19, 79, 1), (20, 81, 4), (24, 79, 6), (32, 78, 3), (35, 76, 1), (36, 74, 4), (40, 71, 2), (42, 74, 2), (44, 69, 4), (48, 71, 3), (51, 74, 1), (52, 79, 8)]
    for d in (4, 12):
        for i, n, l in ME: p.met(cuivre(note(n), l * p.pas * .95), d, i, .34); p.met(cuivre(note(n - 5 if n % 12 != 2 else n - 3), l * p.pas * .95), d, i, .16)
    for d in (0, 8):
        for i, n, l in ME: p.met(corde(note(n), .6, .9), d, i, .55)
    p.fin("radio_highlife")
def afro():
    p = Piste(102, 16); A = [(57, (64, 69, 72)), (53, (65, 69, 72)), (60, (64, 67, 72)), (55, (62, 67, 71))]
    for m in range(16):
        r, ac = A[m % 4]
        for n in ac: p.met(nappe(note(n), p.pas * 15.5), m, 0, .20)
        for i in (0, 6, 10): p.met(grosse(.36), m, i, 1.)
        for i in (4, 12): p.met(caisse(), m, i, .28)
        for i in (3, 7, 11, 14): p.met(tambour(330, .09), m, i, .30)
        for i in range(0, 16, 1): p.met(secoue(.4 + .6 * (i % 4 == 2)), m, i, .20)
        for i, q, l in ((0, 0, .5), (3, 0, .2), (6, 7, .4), (10, 12, .3), (13, 7, .25)): p.met(basse(note(r - 24 + q), l), m, i, 1.)
        for i, k in ((2, 0), (5, 1), (8, 2), (11, 1), (14, 2)): p.met(corde(note(ac[k] + 12), .35, .35), m, i, .5)
        if m >= 4:
            for i, n, l in [((0, 76, 2), (3, 74, 1), (4, 72, 3), (8, 74, 2), (11, 72, 1), (12, 69, 4)), ((0, 72, 2), (3, 74, 1), (4, 76, 4), (10, 74, 2), (12, 72, 4)), ((0, 79, 3), (4, 76, 3), (8, 74, 2), (10, 76, 6)), ((0, 74, 3), (4, 71, 3), (8, 72, 2), (10, 74, 2), (12, 71, 4))][m % 4]: p.met(nappe(note(n), l * p.pas), m, i, .75); 
    p.fin("radio_afro")
def zouk():
    p = Piste(92, 12); A = [(60, (64, 67, 72)), (57, (64, 69, 72)), (53, (65, 69, 72)), (55, (62, 67, 71))]
    for m in range(12):
        r, ac = A[m % 4]
        for n in ac:
            p.met(nappe(note(n), p.pas * 15), m, 0, .24)
            for i in (3, 6, 11, 14): p.met(corde(note(n), .22, .5), m, i, .22)
        for i in (0, 3, 6, 8, 11, 14): p.met(tambour(300 if i % 8 else 120, .1), m, i, .35)
        for i in (0, 8): p.met(grosse(), m, i, .9)
        for i in (3, 6, 11, 14): p.met(caisse(.1), m, i, .22)
        for i in range(0, 16, 2): p.met(secoue(), m, i, .18)
        for i, q, l in ((0, 0, .7), (6, 7, .35), (8, 12, .5), (14, 7, .3)): p.met(basse(note(r - 24 + q), l), m, i, .95)
        for i, n, l in [((0, 79, 4), (4, 76, 2), (6, 74, 2), (8, 76, 8)), ((0, 76, 3), (3, 74, 3), (6, 72, 2), (8, 69, 7)), ((0, 72, 4), (4, 74, 2), (6, 76, 2), (8, 77, 4), (12, 76, 4)), ((0, 74, 6), (6, 71, 2), (8, 74, 8))][m % 4]: p.met(cuivre(note(n), l * p.pas) if 4 <= m < 8 else nappe(note(n), l * p.pas) * 2, m, i, .34)
    p.fin("radio_zouk")
def boucle(x, k): f = np.linspace(0, 1, k); x[:k] = x[:k] * np.sqrt(f) + x[-k:] * np.sqrt(1 - f); return x[:-k]
def pluie():
    n = SR * 5; x = bande(g.standard_normal(n), 700, 8500) * .5 + bande(g.standard_normal(n), 120, 600) * .3
    for _ in range(900): i = g.integers(0, n - 500); t = np.arange(400) / SR; x[i:i + 400] += g.uniform(.3, 1.6) * np.sin(2 * np.pi * g.uniform(1400, 5200) * t) * np.exp(-t * g.uniform(260, 700)) * .5
    ecrire("pluie", boucle(x, SR // 2), .6)
def tonnerre():
    n = SR * 4; t = np.arange(n) / SR; e = np.exp(-t * 1.1) * (.55 + .45 * np.interp(t * 6, np.arange(30), g.uniform(0, 1, 30))) * np.minimum(1, t / .05); ecrire("tonnerre", (bande(g.standard_normal(n), 28, 170) + .25 * bande(g.standard_normal(n), 170, 900) * np.exp(-t * 4)) * e * np.minimum(1, (4 - t) / .6), .85)
def marche(): # brouhaha : des dizaines de voix sans mots
    n = SR * 8; x = np.zeros(n)
    for _ in range(150):
        d = int(SR * g.uniform(.12, .34)); t = np.arange(d) / SR; f0 = g.choice([115, 135, 190, 220, 245]) * g.uniform(.9, 1.15); ph = np.cumsum(f0 * (1 + .12 * np.sin(2 * np.pi * g.uniform(2, 5) * t + g.uniform(0, 6)))) / SR; s = np.interp(ph % 1, [0, .55, .62, 1], [0, 1, -.9, 0]); F = np.fft.rfft(s); q = np.fft.rfftfreq(d, 1 / SR); f1, f2 = g.choice([[650, 1100], [430, 2000], [320, 2300], [480, 900], [700, 1600]]); s = np.fft.irfft(F * (1 / (1 + ((q - f1) / 110) ** 2) + .6 / (1 + ((q - f2) / 160) ** 2)), d); i = g.integers(0, n); x[np.arange(i, i + d) % n] += s / (np.abs(s).max() + 1e-9) * np.sin(np.pi * np.minimum(1, t / t[-1])) ** .6 * g.uniform(.15, 1)
    ecrire("marche", x + .15 * np.roll(x, 2200) + bande(g.standard_normal(n), 200, 1500) * .04, .6)
if __name__ == "__main__":
    for k in sys.argv[1:] or ["highlife", "afro", "zouk", "pluie", "tonnerre", "marche"]: globals()[k]()
