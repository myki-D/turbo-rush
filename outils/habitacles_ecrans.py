# Écrans, commandes et pictogrammes des habitacles : une seule planche de 1024 px (dessins originaux).
import os, math, random
from PIL import Image, ImageDraw, ImageFont
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot"); K = 2; I = Image.new("RGB", (1024 * K, 1024 * K), (0, 0, 0)); D = ImageDraw.Draw(I); F = lambda t, g=True: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if g else ""), int(t * K)); B, GR, OR, BL = (235, 240, 246), (120, 132, 146), (255, 150, 60), (70, 160, 255)
def R(x, y, w, h, c, r=0, o=None, e=2): D.rounded_rectangle([x * K, y * K, (x + w) * K, (y + h) * K], r * K, fill=c, outline=o, width=e * K)
def T(x, y, t, s, c=B, a="mm", g=True): D.text((x * K, y * K), t, font=F(s, g), fill=c, anchor=a)
def L(P, c=B, e=2.): D.line([(x * K, y * K) for x, y in P], fill=c, width=int(e * K), joint="curve")
def C(x, y, r, c=None, o=None, e=2.): D.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=c, outline=o, width=int(e * K))
def A(x, y, r, a, b, c=B, e=2.): D.arc([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], a, b, fill=c, width=int(e * K))
def degrade(x, y, w, h, a, b):
    for j in range(h * K): k = j / (h * K); D.line([(x * K, y * K + j), ((x + w) * K, y * K + j)], fill=tuple(int(p + (q - p) * k) for p, q in zip(a, b)))
def helice(x, y, r, c=B): [D.pieslice([(x + r * .42 * math.cos(t) - r * .5) * K, (y + r * .42 * math.sin(t) - r * .5) * K, (x + r * .42 * math.cos(t) + r * .5) * K, (y + r * .42 * math.sin(t) + r * .5) * K], math.degrees(t), math.degrees(t) + 170, fill=c) for t in (0, 2.09, 4.19)]
def siege(x, y, r, c=B, chaud=OR): L([(x - r * .35, y - r), (x - r * .1, y + r * .5), (x + r * .8, y + r * .5)], c, 3.2); [A(x + r * (.25 + .3 * k), y - r * .35, r * .34, 120, 240, chaud, 2) for k in range(3)]
def degivre(x, y, r, c=B): L([(x - r, y + r * .5), (x - r * .7, y - r * .6), (x + r * .7, y - r * .6), (x + r, y + r * .5), (x - r, y + r * .5)], c, 2); [A(x + k * r * .45, y + r * .15, r * .35, 110, 250, c, 2) for k in (-.7, .3, 1.3)]
def note(x, y, r, c=B): C(x - r * .5, y + r * .6, r * .32, c); C(x + r * .6, y + r * .4, r * .32, c); L([(x - r * .22, y + r * .6), (x - r * .22, y - r * .7), (x + r * .88, y - r * .9), (x + r * .88, y + r * .4)], c, 3)
def tel(x, y, r, c=B): A(x + r * .9, y - r * .9, r * 1.5, 95, 175, c, r * .5)
def titre(x, y, w, h, heure="14:30"): T(x + 14, y + 15, heure, 13, B, "lm"); T(x + w - 14, y + 15, "29°C", 13, B, "rm"); [R(x + w - 84 + k * 5, y + 19 - k * 3, 3, 3 + k * 3, B) for k in range(4)]
# écran central et écran du passager
def media(x, y, w, h):
    degrade(x, y, w, h, (10, 22, 40), (4, 8, 16)); titre(x, y, w, h); R(x + 14, y + 34, w * .52, h - 84, (18, 34, 58), 10); degrade(int(x + 26), int(y + 46), 92, 92, (230, 120, 50), (120, 30, 70)); note(x + 72, y + 92, 24); T(x + 132, y + 62, "Radio Lomé", 17, B, "lm"); T(x + 132, y + 84, "95.3 FM · Highlife", 12, GR, "lm", False); R(x + 132, y + 106, 132, 4, (60, 74, 92), 2); R(x + 132, y + 106, 70, 4, OR, 2); random.seed(4); [R(x + 28 + k * 8.2, y + 196 - v, 5, v, OR if k < 16 else (70, 90, 120), 2) for k in range(29) for v in [random.randint(5, 34)]]
    for k, (t, c) in enumerate((("Carte", BL), ("Téléphone", (60, 200, 120)), ("Véhicule", (200, 210, 220)), ("Caméra 360°", (230, 90, 90)))): a, b = x + w * .57 + (k % 2) * w * .205, y + 34 + (k // 2) * (h - 90) / 2; R(a, b, w * .19, (h - 100) / 2, (20, 38, 64), 10); C(a + w * .095, b + 32, 17, c); T(a + w * .095, b + 66, t, 10, B, g=False)
    R(x, y + h - 42, w, 42, (3, 6, 12)); T(x + 60, y + h - 21, "21.5°", 17); T(x + w - 60, y + h - 21, "22.0°", 17); helice(x + w / 2, y + h - 21, 11); siege(x + w * .30, y + h - 21, 9); siege(x + w * .70, y + h - 21, 9)
media(0, 0, 512, 288)
def passager(x, y, w, h):
    degrade(x, y, w, h, (34, 18, 44), (8, 6, 18)); titre(x, y, w, h); degrade(x + 24, y + 44, 168, 168, (250, 170, 60), (40, 70, 130)); C(x + 108, y + 118, 34, (255, 226, 150)); D.polygon([(p * K, q * K) for p, q in ((x + 24, y + 212), (x + 24, y + 178), (x + 70, y + 150), (x + 112, y + 182), (x + 150, y + 158), (x + 192, y + 190), (x + 192, y + 212))], fill=(20, 30, 50)); T(x + 214, y + 66, "Soir à la plage", 23, B, "lm"); T(x + 214, y + 94, "Orchestre du Golfe", 14, GR, "lm", False); R(x + 214, y + 130, 264, 5, (70, 60, 90), 2); R(x + 214, y + 130, 108, 5, OR, 2); C(x + 322, y + 132, 7, B); T(x + 214, y + 150, "1:48", 11, GR, "lm", False); T(x + 478, y + 150, "4:20", 11, GR, "rm", False); C(x + 346, y + 192, 24, B); D.polygon([(p * K, q * K) for p, q in ((x + 339, y + 180), (x + 339, y + 204), (x + 359, y + 192))], fill=(20, 16, 34)); [D.polygon([(p * K, q * K) for p, q in ((c, y + 182), (c, y + 202), (c + s * 15, y + 192))], fill=B) for c, s in ((x + 290, -1), (x + 402, 1))]; [T(x + 64 + k * 128, y + h - 24, t, 13, B if k == 0 else GR) for k, t in enumerate(("Musique", "Films", "Jeux", "Réglages"))]
passager(512, 0, 512, 288)
# barre de climatisation
x, y = 0, 288; degrade(x, y, 1024, 128, (20, 21, 23), (9, 10, 11)); T(x + 92, y + 64, "21.5", 44, (255, 226, 190)); T(x + 932, y + 64, "22.0", 44, (255, 226, 190)); R(x + 440, y + 26, 144, 76, (4, 8, 12), 10); helice(x + 478, y + 64, 20); [R(x + 508 + k * 9, y + 84 - 6 * k - 6, 6, 8 + 6 * k, BL if k < 4 else (50, 60, 72)) for k in range(7)]
for k, n in enumerate(("siege", "AUTO", "A/C", "deg", "deg2", "SYNC", "recy", "siege")):
    a = x + (200 + k * 62 if k < 4 else 636 + (k - 4) * 62); R(a - 27, y + 30, 54, 68, (27, 28, 31), 8, (54, 56, 60), 1); n in ("AUTO", "A/C", "SYNC") and T(a, y + 58, n, 14); n == "siege" and siege(a - 3, y + 58, 14); n.startswith("deg") and degivre(a, y + 58, 14); n == "recy" and (A(a, y + 58, 13, 30, 320, B, 3), D.polygon([(p * K, q * K) for p, q in ((a + 6, y + 62), (a + 20, y + 62), (a + 13, y + 74))], fill=B)); R(a - 10, y + 86, 20, 3, OR if k in (1, 2, 7) else (60, 62, 66), 1)
# boutons autour de la molette, grille de vitesses, volant, lève-vitres, autoradio, démarrage
x, y = 0, 416; R(x, y, 256, 256, (15, 16, 18)); C(x + 128, y + 128, 62, (26, 27, 30), (90, 94, 100), 2)
for k, t in enumerate(("P", "AUTO\nHOLD", "MODE", "360°", "OFF\nESP", "A", "DESC", "4x4")): a, b = x + 42 + (k % 2) * 172, y + 34 + (k // 2) * 62; R(a - 36, b - 25, 72, 50, (29, 30, 33), 8, (56, 58, 62), 1); D.multiline_text((a * K, (b - 3) * K), t, font=F(24 if len(t) < 3 else 14), fill=(240, 70, 50) if t == "P" else B, anchor="mm", align="center"); R(a - 9, b + 17, 18, 3, OR if k in (1, 3) else (62, 64, 68), 1)
T(x + 128, y + 96, "ÉCO", 13, (90, 220, 130)); T(x + 84, y + 130, "SPORT", 11, (240, 80, 60)); T(x + 172, y + 130, "SABLE", 11, OR); T(x + 128, y + 166, "NORMAL", 12)
x, y = 256, 416; R(x, y, 128, 256, (14, 15, 17)); [T(x + 64, y + 40 + k * 46, t, 34, OR if t == "D" else GR) for k, t in enumerate("PRND")]; R(x + 40, y + 212, 48, 30, (30, 31, 34), 6, (70, 72, 76), 1); T(x + 64, y + 227, "M", 18)
for s, x in ((0, 384), (1, 576)):
    y = 416; R(x, y, 192, 128, (17, 18, 20)); C(x + 96, y + 64, 40, (30, 31, 34), (80, 84, 90), 2); [D.polygon([(p * K, q * K) for p, q in ((x + 96 + dx * 30 - dy * 7, y + 64 + dy * 30 - dx * 7), (x + 96 + dx * 30 + dy * 7, y + 64 + dy * 30 + dx * 7), (x + 96 + dx * 40, y + 64 + dy * 40))], fill=B) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]; T(x + 96, y + 64, "OK", 16)
    if s == 0: note(x + 26, y + 30, 13); T(x + 166, y + 30, "+", 30); T(x + 166, y + 96, "–", 30); tel(x + 24, y + 98, 11)
    else: T(x + 26, y + 30, "RES", 14); T(x + 26, y + 98, "SET", 14); A(x + 164, y + 34, 15, 150, 390, B, 3); L([(x + 164, y + 34), (x + 174, y + 24)], B, 3); T(x + 166, y + 98, "✕", 20)
x, y = 768, 416; R(x, y, 256, 128, (18, 19, 21)); [(R(x + 12 + k * 82, y + 16, 70, 96, (32, 33, 36), 8, (60, 62, 66), 1)) for k in range(3)]; A(x + 47, y + 62, 17, 200, 340, B, 3); C(x + 47, y + 60, 6, B); L([(x + 47, y + 74), (x + 47, y + 90)], B, 3); degivre(x + 129, y + 62, 17); siege(x + 208, y + 62, 17)
x, y = 384, 544; R(x, y, 384, 128, (24, 25, 27)); R(x + 78, y + 18, 228, 54, (6, 26, 16), 4); T(x + 192, y + 46, "FM 95.3   14:30", 23, (90, 255, 150)); C(x + 38, y + 62, 25, (52, 54, 58), (120, 124, 130), 2); C(x + 346, y + 62, 25, (52, 54, 58), (120, 124, 130), 2); [(R(x + 78 + k * 38.4, y + 84, 34, 28, (44, 46, 50), 4), T(x + 95 + k * 38.4, y + 98, str(k + 1), 15)) for k in range(6)]
x, y = 0, 672; C(x + 64, y + 64, 62, (150, 156, 162)); C(x + 64, y + 64, 54, (16, 17, 19)); D.multiline_text(((x + 64) * K, (y + 58) * K), "START\nSTOP", font=F(20), fill=B, anchor="mm", align="center", spacing=4 * K); T(x + 64, y + 94, "MOTEUR", 11, (255, 90, 60))
x, y = 128, 672; R(x, y, 384, 192, (50, 52, 55)) # commandes à trois molettes
for k in range(3):
    a, b = x + 66 + k * 126, y + 88; A(a, b, 50, 140, 400, GR, 2)
    for j in range(9): t = math.radians(140 + j * 32.5); L([(a + 46 * math.cos(t), b + 46 * math.sin(t)), (a + 53 * math.cos(t), b + 53 * math.sin(t))], (BL if j < 4 else (235, 70, 50)) if k == 0 else B, 4)
    k == 1 and [T(a + 61 * math.cos(math.radians(140 + j * 65)), b + 61 * math.sin(math.radians(140 + j * 65)), str(j), 12) for j in range(5)]
T(x + 66, y + 170, "TEMP", 13); helice(x + 192, y + 170, 10); degivre(x + 318, y + 168, 11)
x, y = 512, 672; R(x, y, 256, 128, (22, 23, 25)); [(R(a, y + 20, 62, 88, (60, 58, 52), 10), R(a + 8, y + 28, 46, 60, (255, 240, 205), 8)) for a in (x + 14, x + 180)]; R(x + 90, y + 22, 76, 38, (40, 41, 44), 8); T(x + 128, y + 41, "SOS", 17, (255, 80, 60)); R(x + 90, y + 68, 76, 38, (40, 41, 44), 8); C(x + 128, y + 87, 10, None, B, 3)
# grand écran vertical
x, y = 768, 672; degrade(x, y, 256, 352, (8, 20, 34), (4, 8, 14)); T(x + 14, y + 16, "14:30", 14, B, "lm"); T(x + 242, y + 16, "29°C", 14, B, "rm"); R(x + 10, y + 32, 236, 160, (18, 30, 40), 8); random.seed(7)
for k in range(9): a = x + 14 + k * 27; L([(a, y + 34), (a + random.randint(-30, 30) * .4, y + 190)], (44, 60, 74), 3); b = y + 42 + k * 18; L([(x + 12, b), (x + 244, b + random.randint(-12, 12) * .6)], (44, 60, 74), 3)
L([(x + 60, y + 188), (x + 74, y + 140), (x + 130, y + 120), (x + 150, y + 74), (x + 206, y + 52)], BL, 6); D.polygon([(p * K, q * K) for p, q in ((x + 74, y + 126), (x + 64, y + 150), (x + 74, y + 144), (x + 84, y + 150))], fill=B); R(x + 10, y + 200, 236, 64, (20, 36, 54), 8); degrade(x + 18, y + 208, 48, 48, (230, 120, 50), (120, 30, 70)); T(x + 78, y + 222, "Radio Lomé", 14, B, "lm"); T(x + 78, y + 242, "95.3 FM", 11, GR, "lm", False); [(R(x + 10 + k * 60, y + 272, 54, 36, (20, 36, 54), 8), C(x + 37 + k * 60, y + 290, 9, c)) for k, c in enumerate((BL, (60, 200, 120), OR, (230, 90, 90)))]; T(x + 46, y + 332, "21.5°", 17); helice(x + 128, y + 332, 11); T(x + 210, y + 332, "22.0°", 17)
# manomètres des gros véhicules
x, y = 0, 864; R(x, y, 512, 160, (20, 21, 23))
for k, (t, v) in enumerate((("CARBURANT", .7), ("EAU °C", .45), ("AIR bar", .62), ("HUILE", .5))):
    a, b = x + 68 + k * 126, y + 80; C(a, b, 54, (6, 7, 8), (130, 134, 140), 3); A(a, b, 45, 140, 400, GR, 2); A(a, b, 45, 140, 180, (230, 60, 50), 4)
    for j in range(11): h = math.radians(140 + 26 * j); L([(a + 38 * math.cos(h), b + 38 * math.sin(h)), (a + 46 * math.cos(h), b + 46 * math.sin(h))], B, 3 if j % 5 == 0 else 1.4)
    h = math.radians(140 + 260 * v); L([(a, b), (a + 36 * math.cos(h), b + 36 * math.sin(h))], (255, 110, 40), 4); C(a, b, 7, (60, 62, 66)); T(a, b + 32, t, 8.5)
I = I.resize((1024, 1024), Image.LANCZOS); I.save(os.path.join(G, "textures", "habitacle.png"), optimize=True); print("planche d'écrans", os.path.getsize(os.path.join(G, "textures", "habitacle.png")) // 1024, "ko")
