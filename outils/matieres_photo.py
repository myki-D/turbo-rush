# Matières photo (Poly Haven, CC0) rangées dans les textures du jeu : python3 -I outils/matieres_photo.py <dossier des jpg> godot/textures
# bitume et terre : R,G pente, B clarté, A grandes taches. murs : R,G pente de l'enduit, B clarté de l'enduit, A ciment vieilli.
import sys, os, numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1:3]; N = 1024
def lum(n, haut, force): # clarté sans les grandes ombres de la photo, bouclable, centrée sur 0,5
    a = np.asarray(Image.open(f"{src}/{n}_diff.jpg").convert("L").resize((N, N), Image.LANCZOS), float) / 255
    f = np.fft.rfft2(a); y = np.fft.fftfreq(N)[:, None] * N; x = np.fft.rfftfreq(N)[None] * N; k = np.hypot(x, y); f *= 1 - np.exp(-(k / haut) ** 2); a = np.fft.irfft2(f, (N, N))
    return np.clip(.5 + a / (a.std() + 1e-6) * force, 0, 1)
def pente(n, k):
    a = np.asarray(Image.open(f"{src}/{n}_nor_gl.jpg").convert("RGB").resize((N, N), Image.LANCZOS), float) / 255 - .5; a -= a.mean((0, 1)); return np.clip(.5 + a[..., 0] * k, 0, 1), np.clip(.5 - a[..., 1] * k, 0, 1)
def garde(nom, i): return np.asarray(Image.open(os.path.join(out, nom)).convert("RGBA").split()[i].resize((N, N), Image.BICUBIC), float) / 255
def range_(nom, *c): Image.fromarray((np.stack(c, -1) * 255 + .5).astype("u1"), "RGBA").save(os.path.join(out, nom), optimize=True); print(nom, [round(float(x.std()), 3) for x in c])
r, g = pente("gravel_concrete_03", 2.2); range_("bitume.png", r, g, np.clip(lum("gravel_concrete_03", 5, .13) * .5 + lum("gravel_concrete_02", 8, .15) * .5, 0, 1), garde("bitume.png", 3))
r, g = pente("sandstone_cracks", 1.6); r2, g2 = pente("gravel_concrete_02", 1.4); range_("terre.png", np.clip(r + r2 - .5, 0, 1), np.clip(g + g2 - .5, 0, 1), np.clip(lum("sandstone_cracks", 4, .10) * .6 + lum("gravel_concrete_02", 8, .15) * .4, 0, 1), garde("terre.png", 3))
r, g = pente("painted_plaster_wall", 3.0); r2, g2 = pente("grey_plaster_02", .9); range_("murs.png", np.clip(r + r2 - .5, 0, 1), np.clip(g + g2 - .5, 0, 1), lum("painted_plaster_wall", 2, .13), lum("grey_plaster_02", 2, .17))
