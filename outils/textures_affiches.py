# Enseignes et affiches inventées du projet Godot (Python + Pillow) : 16 enseignes en haut, 4 grandes affiches en bas
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
N = 2048; im = Image.new("RGB", (N, N), "#ddd"); d = ImageDraw.Draw(im); R = random.Random(3)
def police(t, gras=True):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if gras else ""), "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if gras else "Regular")):
        if os.path.exists(f): return ImageFont.truetype(f, t)
    return ImageFont.load_default(t)
def ecrit(b, t, c, taille, gras=True, a="mm", ombre=None):
    x, y, X, Y = b; f = police(taille, gras)
    while d.textlength(t, font=f) > (X - x) * .94: taille -= 2; f = police(taille, gras)
    p = ((x + X) / 2, (y + Y) / 2) if a == "mm" else (x, (y + Y) / 2)
    if ombre: d.text((p[0] + taille * .05, p[1] + taille * .05), t, font=f, fill=ombre, anchor=a)
    d.text(p, t, font=f, fill=c, anchor=a)
E = [("BANQUE DU GOLFE", "#f3efe6", "#e86d1f"), ("PHARMACIE  +  AGOÈ-NYIVÉ", "#0e7a47", "#f4f6f2"), ("ALIMENTATION CHEZ AFI", "#ffffff", "#1f56b0"), ("COIFFURE BELLE VUE", "#fff4c8", "#1f8080"), ("QUINCAILLERIE DU MARCHÉ", "#7a1c10", "#e8c33a"), ("BOULANGERIE DU BOULEVARD", "#fff", "#b3421f"), ("TÉLÉPHONES & ACCESSOIRES", "#fff", "#1c62c4"), ("COUTURE MAMA ESSI", "#fff", "#8c2f6a"), ("CAFÉTÉRIA LA PAIX", "#fff", "#2f6b3a"), ("CABINET DE SOINS", "#8c1f2f", "#f6f3ee"), ("PIÈCES AUTO KOSSI", "#ffd83a", "#17181c"), ("MAQUIS CHEZ TANTIE", "#fff", "#c23a22"), ("PRESSING ÉCLAIR", "#fff", "#2a8fb8"), ("LIBRAIRIE PAPETERIE", "#143a6b", "#f0d24a"), ("AÉROPORT DE LOMÉ", "#1f3f6b", "#f2f4f6"), ("LAVAGE AUTO MOTO", "#fff", "#1f7f9c")]
for i, (t, c, f) in enumerate(E):
    x, y = i % 2 * 1024, i // 2 * 128; d.rectangle((x, y, x + 1024, y + 128), fill=f); d.rectangle((x + 8, y + 8, x + 1015, y + 119), outline=c, width=4); ecrit((x + 24, y, x + 1000, y + 124), t, c, 74)
def fond(b, a, c):
    x, y, X, Y = b
    for j in range(y, Y): k = (j - y) / (Y - y); d.line([(x, j), (X, j)], fill=tuple(int(a[q] + (c[q] - a[q]) * k) for q in range(3)))
b = (0, 1024, 1024, 1536); fond(b, (18, 120, 196), (90, 196, 236)); ecrit((40, 1050, 660, 1200), "LOMÉ MOBILE", "#fff", 120, ombre="#0b4a80"); ecrit((40, 1200, 660, 1290), "Parlez plus, payez moins", "#fff", 60, False); d.rounded_rectangle((60, 1330, 560, 1450), 60, fill="#ffd83a"); ecrit((60, 1330, 560, 1446), "1 Go = 300 F", "#17324a", 72)
d.rounded_rectangle((720, 1070, 940, 1490), 34, fill="#101418"); d.rounded_rectangle((734, 1092, 926, 1468), 22, fill="#e8f4fb"); [d.ellipse((770 + q % 2 * 64, 1130 + q // 2 * 80, 818 + q % 2 * 64, 1178 + q // 2 * 80), fill=c) for q, c in enumerate(["#e8522a", "#2f9a55", "#ffd83a", "#8c3fb0", "#1c62c4", "#e8784e", "#2aa8b8", "#c8354a"])]
b = (1024, 1024, 2048, 1536); fond(b, (255, 214, 70), (246, 150, 30)); ecrit((1060, 1050, 1720, 1210), "ANANAS D'OR", "#7a2c08", 118, ombre="#ffe9a0"); ecrit((1060, 1215, 1720, 1300), "Le jus frais du pays", "#7a2c08", 58, False); d.rounded_rectangle((1080, 1350, 1600, 1460), 22, fill="#2f7a35"); ecrit((1080, 1350, 1600, 1456), "100 % NATUREL", "#fff", 60)
d.ellipse((1760, 1190, 1960, 1500), fill="#d8861a"); [d.polygon([(1860 + a, 1210), (1860 + a * 3.2, 1060 + abs(a)), (1860 + a + 24, 1210)], fill="#2f7a35") for a in range(-44, 50, 14)]
b = (0, 1536, 1024, 2048); fond(b, (150, 24, 40), (90, 10, 30)); ecrit((40, 1560, 984, 1700), "GRANDE FOIRE DE LOMÉ", "#ffe08a", 96, ombre="#3a0410"); ecrit((40, 1700, 984, 1790), "Artisanat · Musique · Cuisine", "#fff", 60, False)
for q in range(16): x = q * 64; c = ["#e8a21c", "#1f8f72", "#e8522a", "#f3efe6"][q % 4]; d.polygon([(x, 2048), (x + 32, 1850), (x + 64, 2048)], fill=c); d.polygon([(x + 16, 2048), (x + 32, 1940), (x + 48, 2048)], fill="#17181c")
b = (1024, 1536, 2048, 2048); fond(b, (24, 110, 70), (12, 66, 44)); ecrit((1060, 1560, 2010, 1700), "ROULONS PRUDEMMENT", "#fff", 100, ombre="#06301e"); ecrit((1060, 1700, 2010, 1790), "Le casque sauve des vies", "#ffd83a", 66, False)
d.pieslice((1400, 1830, 1680, 2110), 180, 360, fill="#ffd83a"); d.rectangle((1380, 1965, 1716, 1990), fill="#ffd83a"); d.pieslice((1440, 1870, 1640, 2070), 180, 300, fill="#17324a")
# usure légère : soleil et poussière
u = Image.effect_noise((256, 256), 60).resize((N, N), Image.BICUBIC).convert("L"); im = Image.blend(im, Image.merge("RGB", (u.point(lambda v: 150 + v // 4), u.point(lambda v: 128 + v // 4), u.point(lambda v: 104 + v // 4))), .13)
im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "textures", "affiches.png"))
