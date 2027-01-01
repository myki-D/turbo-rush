# Planche des écrans du jeu : 4 plans de film (images du jeu lui-même, outils/ecrans/film_*.jpg), 4 leçons, 4 présentations, distributeur. Écrit godot/textures/ecrans.png.
# Usage : python outils/ecrans.py
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
ICI = os.path.dirname(os.path.abspath(__file__)); W, H = 512, 256; K = 3; im = Image.new("RGB", (W * 4, H * 4)); FD = "/usr/share/fonts/truetype/dejavu/"
fo = lambda t, g=0, s=0: ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if g else "DejaVuSans.ttf"), int(t * K))
def main(t):
    for n in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", FD + "DejaVuSans.ttf"):
        if os.path.exists(n): return ImageFont.truetype(n, int(t * K))
def case(i, f, fond): a = Image.new("RGB", (W * K, H * K), fond); f(a, ImageDraw.Draw(a)); im.paste(a.resize((W, H), Image.LANCZOS), (i % 4 * W, i // 4 * H))
X = lambda *v: [int(q * K) for q in v]
for i in range(4):
    p = os.path.join(ICI, "ecrans", f"film_{i + 1}.jpg")
    if os.path.exists(p): a = Image.open(p).convert("RGB"); l, h = a.size; h2 = l // 2; a = a.crop((0, (h - h2) // 2, l, (h - h2) // 2 + h2)).resize((W, H), Image.LANCZOS); im.paste(ImageEnhance.Contrast(a).enhance(1.12), (i * W, 0))
T = lambda d, x, y, t, f, c: d.text(X(x, y), t, font=f, fill=c)
def barre(d): d.rectangle(X(0, 242, 512, 256), fill="#e4e8ee"); [d.ellipse(X(14 + 18 * i, 244, 24 + 18 * i, 254), fill=c) for i, c in enumerate(("#c8202e", "#1f4fa0", "#177a42", "#16181c"))]
def maths(a, d):
    T(d, 18, 10, "Chapitre 4 : le théorème de Pythagore", fo(17, 1), "#1f4fa0"); d.line(X(18, 34, 360, 34), fill="#c8202e", width=2 * K); d.polygon(X(40, 210, 190, 210, 40, 100), outline="#16181c", width=2 * K); d.rectangle(X(40, 196, 54, 210), outline="#c8202e", width=K)
    for x, y, t in ((24, 150, "a"), (110, 213, "b"), (118, 138, "c")): T(d, x, y, t, main(17), "#c8202e")
    for i, t in enumerate(("a² + b² = c²", "3² + 4² = 9 + 16 = 25", "c = √25 = 5")): T(d, 225, 62 + 36 * i, t, main(22 if i == 0 else 18), "#16181c" if i < 2 else "#177a42")
    T(d, 225, 186, "Exercices 3, 5 et 8 page 42", fo(13), "#5a6270"); barre(d)
def geo(a, d):
    T(d, 18, 10, "Le Togo et ses régions", fo(17, 1), "#177a42"); P = [(96, 42), (118, 44), (114, 74), (128, 96), (122, 130), (136, 160), (132, 206), (140, 228), (112, 230), (106, 196), (100, 168), (106, 138), (92, 110), (98, 78)]; d.polygon([v * K for q in P for v in q], fill="#f2e2b0", outline="#16181c")
    for y, t, c in ((58, "Savanes", "#c8802e"), (92, "Kara", "#c8202e"), (126, "Centrale", "#177a42"), (166, "Plateaux", "#1f4fa0"), (212, "Maritime", "#5b1f6a")): d.ellipse(X(110, y, 118, y + 8), fill=c); d.line(X(118, y + 4, 176, y + 4), fill="#8a929c", width=K); T(d, 180, y - 4, t, fo(14), c)
    d.polygon(X(128, 218, 133, 218, 130, 224), fill="#c8202e"); [T(d, 300, 60 + 30 * i, t, main(15), "#16181c") for i, t in enumerate(("Capitale : Lomé", "Superficie : 56 785 km²", "Point le plus haut :", "mont Agou, 986 m", "Océan Atlantique au sud"))]; barre(d)
def anglais(a, d):
    T(d, 18, 10, "English · The present perfect", fo(17, 1), "#c8202e")
    for i, (x, y) in enumerate((("have / has + past participle", "#1f4fa0"), ("I have visited Lomé.", "#16181c"), ("She has never seen the sea.", "#16181c"), ("Have you ever eaten fufu?", "#16181c"), ("→ Yes, I have. / No, I haven't.", "#177a42"))): T(d, 30, 50 + 34 * i, x, main(19 if i else 20), y)
    d.rounded_rectangle(X(372, 60, 492, 170), 10 * K, fill="#fff3c8"); T(d, 384, 72, "Homework", fo(14, 1), "#8a5a10"); T(d, 384, 98, "p. 27", main(15), "#16181c"); T(d, 384, 122, "ex. 1, 2, 4", main(15), "#16181c"); barre(d)
def svt(a, d):
    T(d, 18, 10, "La photosynthèse", fo(17, 1), "#177a42"); d.ellipse(X(386, 20, 446, 80), fill="#ffc83a"); [d.line(X(416 + 36 * math.cos(u), 50 + 36 * math.sin(u), 416 + 48 * math.cos(u), 50 + 48 * math.sin(u)), fill="#ffb01a", width=3 * K) for u in [i * .628 for i in range(10)]]; d.ellipse(X(200, 70, 320, 150), fill="#58a84a", outline="#2f6a30", width=2 * K); d.rectangle(X(253, 148, 267, 214), fill="#7a5230"); d.rectangle(X(170, 212, 350, 220), fill="#8a6236"); [d.line(X(260, 216, 260 + x, 238), fill="#7a5230", width=3 * K) for x in (-34, -12, 14, 36)]
    for x, y, t, c in ((330, 92, "lumière", "#c8802e"), (76, 82, "CO₂  →", "#5a6270"), (336, 126, "→  O₂", "#1f4fa0"), (366, 214, "eau + sels", "#1f4fa0"), (30, 180, "6 CO₂ + 6 H₂O → sucre + 6 O₂", "#16181c")): T(d, x, y, t, main(15), c)
    barre(d)
for i, f in enumerate((maths, geo, anglais, svt)): case(4 + i, f, "#fdfefe")
def courbes(titre, sous, c, n): 
    def f(a, d):
        d.rectangle(X(0, 0, 512, 46), fill=c); T(d, 20, 11, titre, fo(19, 1), "#ffffff"); T(d, 20, 56, sous, fo(13), "#4a5260"); R = random.Random(n)
        if n % 2 == 0: [(d.rectangle(X(40 + 56 * i, 226 - h, 76 + 56 * i, 226), fill=c if i < 7 else "#ffb43a"), T(d, 42 + 56 * i, 229, str(2019 + i), fo(10), "#5a6270")) for i, h in enumerate(sorted(R.uniform(30, 135) for _ in range(8)))]
        else:
            u = -90
            for v, cc in zip((.38, .27, .2, .15), (c, "#ffb43a", "#5aa0c8", "#9aa4b0")): d.pieslice(X(60, 84, 200, 224), u, u + 360 * v, fill=cc); u += 360 * v
            d.ellipse(X(98, 122, 162, 186), fill="#f7f9fb"); [(d.rectangle(X(260, 96 + 32 * i, 274, 110 + 32 * i), fill=cc), T(d, 284, 94 + 32 * i, t, fo(14), "#2a3038")) for i, (t, cc) in enumerate((("Réseau", c), ("Services", "#ffb43a"), ("Équipes", "#5aa0c8"), ("Autres", "#9aa4b0")))]
        d.line(X(30, 226, 490, 226), fill="#c8ced6", width=K) if n % 2 == 0 else None
    return f
for i, q in enumerate((("Bilan de l'année", "Clients actifs, en milliers", "#12357f", 2), ("Répartition du budget", "Exercice en cours", "#1f7a5c", 3), ("Croissance des agences", "Ouvertures dans le Grand Lomé", "#8c3a24", 4), ("Plan de développement", "Priorités du trimestre", "#3a4a8a", 5))): case(8 + i, courbes(*q), "#f7f9fb")
def dab(a, d): T(d, 120, 26, "Distributeur automatique", fo(20, 1), "#ffffff"); T(d, 128, 62, "Insérez votre carte", fo(18), "#bfe0ff"); d.rounded_rectangle(X(196, 110, 316, 186), 10 * K, fill="#ffd21f"); d.rectangle(X(196, 126, 316, 142), fill="#23303c"); d.polygon(X(240, 200, 272, 200, 256, 222), fill="#ffffff")
def dab2(a, d): T(d, 150, 20, "Choisissez un montant", fo(18, 1), "#ffffff"); [(d.rounded_rectangle(X(30 + 240 * (i % 2), 62 + 60 * (i // 2), 240 + 240 * (i % 2), 108 + 60 * (i // 2)), 8 * K, fill="#2f6ac0"), T(d, 84 + 240 * (i % 2), 73 + 60 * (i // 2), t, fo(18, 1), "#ffffff")) for i, t in enumerate(("5 000 F", "20 000 F", "50 000 F", "100 000 F", "Solde", "Annuler"))]
case(12, dab, "#173a78"); case(13, dab2, "#173a78"); im.save(os.path.join(ICI, "..", "godot", "textures", "ecrans.png")); print("écrans")
