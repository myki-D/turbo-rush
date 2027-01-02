# Sons du projet Godot, fabriqués par calcul (numpy) : moteur, klaxon, ambiance de rue. Les autres viennent de vers_godot.py.
import os, wave, numpy as np
SR = 32000; G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "sons"); g = np.random.default_rng(4)
def ecrire(n, x, v=.85): x = np.clip(x / np.abs(x).max() * v, -1, 1); w = wave.open(os.path.join(G, n + ".wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
def bande(x, a, b): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (f / b) ** 4) * (f / a) ** 2 / (1 + (f / a) ** 2); return np.fft.irfft(F, len(x))
def moteur(): # quatre cylindres : une explosion par demi-tour, chacune un peu différente, dans un échappement qui résonne ; boucle exacte
    f0 = 27.5; n = int(SR / f0) * 40; x = np.zeros(n); per = n / 80; t = np.arange(n)
    for k in range(80): # deux explosions par tour
        c = k % 4; p = k * per + [0, 6, -4, 3][c] + g.normal(0, 2.2); d = (t - p) % n; tt = d / SR; x += [1, .86, .94, .8][c] * g.uniform(.93, 1.05) * (np.exp(-tt * 190) * np.sin(2 * np.pi * 92 * tt) + .55 * np.exp(-tt * 260) * np.sin(2 * np.pi * 215 * tt + .6) + .22 * np.exp(-tt * 420) * np.sin(2 * np.pi * 610 * tt))
    s = bande(g.standard_normal(n), 300, 2600); env = np.abs(bande(x, 20, 200)); x = np.tanh(x * 1.5) + .10 * s / s.std() * env / env.max(); ecrire("moteur", bande(x, 45, 3400))
def klaxon(): t = np.arange(int(SR * .55)) / SR; e = np.minimum(1, t / .012) * np.minimum(1, (.55 - t) / .05); x = sum(np.tanh(2.2 * np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * f * 2 * t))) for f in (408, 512)); ecrire("klaxon", bande(x * e, 300, 4200), .8)
def ville(): # rumeur lointaine, petites motos qui passent, oiseaux ; neuf secondes en boucle
    n = SR * 9; t = np.arange(n) / SR; x = bande(g.standard_normal(n), 60, 500); x = x / x.std() * (.8 + .2 * np.sin(2 * np.pi * t / 9)); 
    for c, f, l in ((2.1, 118, 1.3), (5.6, 96, 1.6), (7.6, 140, 1.0)):
        d = (t - c + 4.5) % 9 - 4.5; ph = 2 * np.pi * np.cumsum(f * (1 - .07 * np.tanh(d / l * 2))) / SR; m = np.tanh(2.5 * np.sin(ph) + 1.2 * np.sin(ph * 2 + .5)) * np.exp(-(d / l) ** 2); x += 1.1 * bande(m, 90, 1300)
    for _ in range(16): a = g.uniform(0, 8.7); f = g.uniform(2300, 4200); d = t - a; m = (d > 0) & (d < .13); x[m] += .55 * np.sin(2 * np.pi * (f * d[m] + g.uniform(-5000, 5000) * d[m] ** 2)) * np.sin(np.pi * d[m] / .13) ** 2
    ecrire("ville", x, .7)
def voix(): # « hé ! » : une source de cordes vocales passée dans les formants é
    n = int(SR * .42); t = np.arange(n) / SR; f = 190 * (1 + .35 * np.sin(np.pi * np.clip(t / .42, 0, 1)) ) * (1 + .012 * np.sin(2 * np.pi * 6 * t)); ph = np.cumsum(f) / SR; src = np.interp(ph % 1, [0, .55, .62, 1], [0, 1, -.9, 0]) + .05 * g.standard_normal(n); x = np.zeros(n)
    for fo, bw, a in ((430, 80, 1), (2050, 130, .55), (2650, 170, .4), (3500, 250, .18)): F = np.fft.rfft(src); q = np.fft.rfftfreq(n, 1 / SR); x += a * np.fft.irfft(F / (1 + ((q - fo) / bw) ** 2), n)
    ecrire("voix", x * np.minimum(1, t / .025) * np.minimum(1, (.42 - t) / .12), .7)
def eau(): # plouf : le choc, la gerbe, les bulles ; brasse : un clapot
    r = np.random.default_rng(4); t = np.arange(int(SR * 1.15)) / SR; x = bande(r.standard_normal(len(t)), 250, 5200) * np.exp(-t * 4.2) * np.minimum(1, t / .008) + 2.2 * bande(r.standard_normal(len(t)), 45, 260) * np.exp(-t * 8)
    for a in r.uniform(.12, .95, 34): u = np.clip(t - a, 0, None); f = r.uniform(380, 1300); x += .34 * np.sin(2 * np.pi * f * u * (1 + 5 * u)) * np.exp(-u * 55) * (t > a)
    ecrire("plouf", x, .9); t = np.arange(int(SR * .62)) / SR; x = bande(r.standard_normal(len(t)), 420, 3600) * np.sin(np.pi * np.clip(t / .5, 0, 1)) ** 2 * (1 + .5 * np.sin(2 * np.pi * 11 * t))
    for a in r.uniform(.05, .5, 16): u = np.clip(t - a, 0, None); f = r.uniform(450, 1500); x += .30 * np.sin(2 * np.pi * f * u * (1 + 6 * u)) * np.exp(-u * 70) * (t > a)
    ecrire("brasse", x, .7)
def telephone(): # sonnerie : deux phrases de marimba ; message : deux notes
    def note(f, d): t = np.arange(int(SR * d)) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30) + .18 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 14)
    def suite(n, l, d): x = np.zeros(int(SR * d)); [x.__setitem__(slice(int(a * SR), int(a * SR) + len(y)), x[int(a * SR):int(a * SR) + len(y)] + y) for a, f in l for y in [note(f, .5)[:len(x) - int(a * SR)]]]; ecrire(n, x, .6)
    ph = [659.3, 784, 987.8, 1174.7, 987.8, 784, 880, 1046.5]; suite("sonnerie", [(i * .135 + k * 1.25, f * (1 if k == 0 else 1.1225)) for k in (0, 1) for i, f in enumerate(ph)], 3.1); suite("message", [(0, 1174.7), (.11, 1568)], .6)
def avions(): # réacteur : souffle grave, sifflement de la soufflante ; hélice : pales qui battent ; annonce : trois notes de carillon
    n = SR * 4; t = np.arange(n) / SR; r = np.random.default_rng(9); cyc = lambda f: round(f * 4) / 4 # boucle exacte
    x = bande(r.standard_normal(n), 70, 620); y = bande(r.standard_normal(n), 900, 5200); x = x / x.std() + .34 * y / y.std() * (1 + .12 * np.sin(2 * np.pi * .5 * t)); x += .20 * np.sin(2 * np.pi * cyc(1870) * t + .6 * np.sin(2 * np.pi * 3 * t)) + .13 * np.sin(2 * np.pi * cyc(2805) * t) + .07 * np.sin(2 * np.pi * cyc(3740) * t); x += .5 * np.sin(2 * np.pi * cyc(94) * t); ecrire("reacteur", x, .8)
    f = cyc(86); ph = 2 * np.pi * f * t; x = np.tanh(2.6 * np.sin(ph) + 1.5 * np.sin(2 * ph + .7) + .9 * np.sin(3 * ph + 1.9)) * (1 + .22 * np.sin(2 * np.pi * 1.5 * t)); z = bande(r.standard_normal(n), 250, 2600); x += .55 * z / z.std() * (.55 + .45 * np.sin(ph)) + .16 * np.sin(2 * np.pi * cyc(1240) * t); ecrire("helice", bande(x, 50, 4200), .8)
    t = np.arange(int(SR * 2.2)) / SR; x = sum(np.where(t > a, np.sin(2 * np.pi * f * (t - a)) * np.exp(-np.clip(t - a, 0, None) * 2.6) + .3 * np.sin(2 * np.pi * f * 2 * (t - a)) * np.exp(-np.clip(t - a, 0, None) * 5), 0) * np.clip((t - a) / .01, 0, 1) for a, f in ((0, 523.3), (.34, 659.3), (.68, 784.0))); ecrire("annonce", x * np.minimum(1, (2.2 - t) / .3), .6)
if __name__ == "__main__":
    import sys; fs = [moteur, klaxon, ville, voix, telephone, eau, avions]; [f() for f in fs if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]]
