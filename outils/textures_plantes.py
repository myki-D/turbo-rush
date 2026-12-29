# Planche de feuillage du projet Godot, dessinée par calcul (Python + Pillow) : quatre cases avec transparence
#   haut gauche : rameau de manguier   haut droite : flamboyant en fleurs   milieu : palme   bas gauche : herbe   bas droite : feuillage de haie
import os, math, random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
N = 2048; R = random.Random(5); im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
def feuille(x, y, a, L, w, c, nerv=True, courbe=0.): # feuille en amande : moitié claire, moitié sombre, nervure
    g, dr, m = [], [], []
    for i in range(13):
        t = i / 12; aa = a + courbe * t; px = x + math.cos(aa) * L * t; py = y + math.sin(aa) * L * t; q = w * math.sin(math.pi * t ** .8) ** .9; nx, ny = -math.sin(aa), math.cos(aa); g.append((px + nx * q, py + ny * q)); dr.append((px - nx * q, py - ny * q)); m.append((px, py))
    f = lambda k: tuple(int(max(0, min(255, v * k))) for v in c) + (255,)
    d.polygon(g + m[::-1], fill=f(1.1)); d.polygon(dr + m[::-1], fill=f(.82))
    if nerv: d.line(m, fill=f(1.45), width=max(1, int(w * .13)))
def vert(b=(74, 104, 38), v=.3): k = R.uniform(1 - v, 1 + v); j = R.uniform(-10, 14); return (b[0] * k + j, b[1] * k, b[2] * k - j * .4)
def rameau(cx, cy, r, n, L, w, base, sombre=.5):
    F = []
    for b in range(9): # brindilles
        a = b * 2 * math.pi / 9 + R.uniform(-.3, .3); d.line([(cx, cy), (cx + math.cos(a) * r * .8, cy + math.sin(a) * r * .8)], fill=(70, 52, 34, 255), width=6)
    for i in range(n):
        t = i / n; q = r * (1 - t) ** .55 * R.uniform(.55, 1); a = R.uniform(0, 2 * math.pi); F.append((cx + math.cos(a) * q * .82, cy + math.sin(a) * q * .82, a + R.uniform(-.9, .9), sombre + (1 - sombre) * t))
    for x, y, a, k in F: c = vert(base); feuille(x, y, a, L * R.uniform(.7, 1.15), w * R.uniform(.8, 1.2), tuple(v * k for v in c), True, R.uniform(-.35, .35))
rameau(512, 512, 420, 210, 120, 19, (78, 106, 40))
rameau(1536, 512, 410, 120, 70, 12, (92, 118, 48)) # flamboyant : peu de feuilles, beaucoup de fleurs
for i in range(420):
    q = 440 * R.random() ** .6; a = R.uniform(0, 6.283); x, y = 1536 + math.cos(a) * q, 512 + math.sin(a) * q; k = .55 + .45 * i / 420; c = R.choice([(206, 52, 22), (222, 72, 26), (188, 36, 20)]); a0 = R.uniform(0, 6.28)
    for p in range(5): feuille(x, y, a0 + p * 1.257, R.uniform(24, 36), 9, tuple(v * k * R.uniform(.85, 1.1) for v in c), False)
    d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(236, 188, 80, 255))
# palme : le pied à gauche, la pointe à droite
y0 = 1024 + 256
for i in range(118):
    t = i / 117; x = 30 + t * 1960; L = 235 * math.sin(math.pi * min(1, .10 + t * .86)) ** .55 + 12
    for s in (-1, 1):
        a = s * (1.18 - .62 * t + R.uniform(-.07, .07)); c = vert((92, 116, 44), .2) if R.random() > .04 else (150, 128, 66); feuille(x, y0, a, L * R.uniform(.88, 1.04), 8.5, c, True, -s * .22)
d.line([(0, y0), (1000, y0), (2030, y0)], fill=(132, 138, 66, 255), width=11); d.line([(0, y0 - 3), (1500, y0 - 2)], fill=(172, 172, 96, 255), width=4)
for i in range(190): # touffe d'herbe
    x = R.gauss(512, 150); a = -math.pi / 2 + (x - 512) / 420 + R.uniform(-.3, .3); c = vert((120, 124, 54), .28) if R.random() > .3 else vert((166, 146, 84), .2); feuille(x, 2046, a, R.uniform(180, 470), R.uniform(5, 9), c, False, R.uniform(-.5, .5))
rameau(1536, 1792, 235, 330, 58, 13, (84, 116, 42), .42)
# marge entre les cases, puis couleur étendue sous les bords transparents pour éviter les liserés
a = np.array(im); m = a[..., 3:4].astype("f4") / 255
petit = im; plein = np.zeros((N, N, 3), "f4"); poids = np.zeros((N, N, 1), "f4")
for r in (2, 6, 18, 60):
    pr = np.dstack([np.array(Image.fromarray((a[..., k] * m[..., 0]).astype("u1")).filter(ImageFilter.BoxBlur(r))) for k in range(3)]).astype("f4"); q = np.array(Image.fromarray(a[..., 3]).filter(ImageFilter.BoxBlur(r)))[..., None].astype("f4") / 255; ok = (poids == 0) & (q > .02); plein = np.where(ok, pr / np.maximum(q, .02), plein); poids = np.where(ok, 1, poids)
plein = np.where(poids == 0, np.array([80, 100, 45]), plein); rgb = np.where(m > .5, a[..., :3], np.clip(plein, 0, 255)); out = np.dstack([rgb, a[..., 3:4]]).astype("u1")
Image.fromarray(out).resize((1024, 1024), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "textures", "feuillage.png")); print("feuillage ok")
