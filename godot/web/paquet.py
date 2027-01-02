#!/usr/bin/env python3
"""Allège les fichiers de la version web, sans rien perdre. Usage : python3 web/paquet.py   (besoin : pip install zstandard)
- les modèles sont sortis de leur compression Godot, puis tout est compressé en xz, bien plus serré que gzip ;
- le plan des routes devient un fichier à part, canal par canal, écart par écart (la page le remet en place) ;
- les grandes images arrivent en deux temps : légères au départ, complètes quelques secondes après (Jeu._images) ;
- radios et vignettes passent dans le paquet « lieux », téléchargé une fois la partie commencée.
Écrit export/page/*.bin et les empreintes des fichiers dans export/page/index.html."""
import base64, glob, gzip, hashlib, io, json, lzma, os, re, struct, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np, zstandard
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PLUS_TARD = re.compile(r"(^|/)(radio_|ecrans\.|vignettes/(?!t2\.|jante_))")
HD = "terre murs ombre feuillage affiches bitume facades".split() # au départ, ces images sont deux fois plus petites ; les vraies suivent dans le paquet « hd »

def lire(chemin):
    b = open(chemin, "rb").read(); base, rep = struct.unpack("<QQ", b[24:40]); o = rep + 4; r = []
    assert b[:8] == b"GDPC\x04\0\0\0", "format de paquet inattendu"
    for _ in range(struct.unpack("<I", b[rep:rep + 4])[0]):
        k = struct.unpack("<I", b[o:o + 4])[0]; nom = b[o + 4:o + 4 + k].rstrip(b"\0").decode(); o += 4 + k
        d, t = struct.unpack("<QQ", b[o:o + 16]); f = struct.unpack("<I", b[o + 32:o + 36])[0]; o += 36
        assert hashlib.md5(b[base + d:base + d + t]).digest() == b[o - 20:o - 4], nom; r.append((nom, b[base + d:base + d + t], f))
    return b[:104], r

def ecrire(tete, fichiers):
    corps = bytearray(); rep = bytearray(struct.pack("<I", len(fichiers)))
    for nom, d, f in fichiers:
        corps += b"\0" * (-len(corps) % 32); n = nom.encode(); n += b"\0" * (-len(n) % 4)
        rep += struct.pack("<I", len(n)) + n + struct.pack("<QQ", len(corps), len(d)) + hashlib.md5(d).digest() + struct.pack("<I", f); corps += d
    corps += b"\0" * (-len(corps) % 32)
    return tete[:24] + struct.pack("<QQ", 128, 128 + len(corps)) + tete[40:104] + b"\0" * 24 + bytes(corps) + bytes(rep)

def brut(b): # modèle compressé par Godot -> le même, à plat
    if b[:4] != b"RSCC": return b
    mode, bloc, total = struct.unpack("<3I", b[4:16]); n = total // bloc + 1; assert mode == 2
    o = 16 + 4 * n; r = b""
    for s in struct.unpack("<%dI" % n, b[16:o]): r += zstandard.ZstdDecompressor().decompress(b[o:o + s], max_output_size=bloc); o += s
    r = bytearray(r[:total]); u = lambda o, f="I": struct.unpack_from("<" + f, r, o)[0] # à plat, 4 octets de signature passent devant : les adresses internes avancent d'autant
    chaine = lambda o: o + 4 + u(o)
    def avancer(o):
        if u(o, "Q"): struct.pack_into("<Q", r, o, u(o, "Q") + 4)
    assert u(0) == u(4) == 0; o = chaine(20); avancer(o); drap = u(o + 8); o += 20
    if drap & 8: o = chaine(o)
    o += 44; n = u(o); o += 4
    for _ in range(n): o = chaine(o)
    n = u(o); o += 4
    for _ in range(n): o = chaine(chaine(o)) + (8 if drap & 2 else 0)
    n = u(o); o += 4; assert 0 < n < 5000
    for _ in range(n):
        o = chaine(o); d = u(o, "Q"); assert d < total and 2 < u(d) < 60 and bytes(r[d + 4:d + 4 + u(d)]).rstrip(b"\0").isalnum(), "adresse interne inattendue"; avancer(o); o += 8
    return b"RSRC" + bytes(r)

def alleger(b): # image de Godot (un WebP sans perte par taille) -> la même sans sa plus grande taille, à peine compressée ; la taille annoncée ne change pas
    assert b[:4] == b"GST2" and struct.unpack("<I", b[36:40])[0] == 2, "image inattendue"; w, h, n, fmt = struct.unpack("<2H2I", b[40:52])
    if n == 0: im = Image.open(io.BytesIO(b[56:])); x = io.BytesIO(); im.resize((w // 2, h // 2), Image.BOX).save(x, "WEBP", quality=90, method=6, exact=True); d = x.getvalue(); return b[:40] + struct.pack("<2H2I", w // 2, h // 2, 0, fmt) + struct.pack("<I", len(d)) + d
    o = 52; r = b""
    for i in range(n + 1):
        t = struct.unpack("<I", b[o:o + 4])[0]; d = b[o + 4:o + 4 + t]; o += 4 + t
        if i and t > 3000: im = Image.open(io.BytesIO(d)); x = io.BytesIO(); im.save(x, "WEBP", quality=90, method=6, exact=True); y = x.getvalue(); d = y if len(y) < t and Image.open(io.BytesIO(y)).mode == im.mode else d
        if i: r += struct.pack("<I", len(d)) + d
    assert o == len(b); return b[:40] + struct.pack("<2H2I", w // 2, h // 2, n - 1, fmt) + r

def serrer(a):
    nom, b = a; f = [dict(id=lzma.FILTER_LZMA2, preset=9 | lzma.PRESET_EXTREME, dict_size=1 << 25)]; c = lzma.compress(b, check=lzma.CHECK_CRC32, filters=f)
    open("export/page/" + nom, "wb").write(c); return nom, [len(c), hashlib.sha256(c).hexdigest()[:16]], len(b)

def routes():
    W, H = json.load(open("donnees/lome.json"))["taille"]; c = np.frombuffer(zlib.decompress(open("donnees/lome.bin", "rb").read()), "<u2").reshape(H, W, 4).astype("i4")
    s = np.where(c >> 15, 0x8000 - (c & 0x7fff), 0x8000 + c); d = s.copy(); d[:, 1:] -= s[:, :-1]
    return struct.pack("<2I", W, H) + d.astype("<u2").transpose(2, 0, 1).tobytes()

if __name__ == "__main__":
    ordre = lambda f: (os.path.splitext(f[0])[1], f[0]); paquets = {}; suite = []
    for ch in sorted(glob.glob("export/voitures/*.pck")) + ["export/web/index.pck"]:
        cle = os.path.basename(ch)[:-4]; tete, L = lire(ch); L = [(n, brut(d), f) for n, d, f in L]
        if cle == "index":
            noms = {n for n, _, _ in L if PLUS_TARD.search(n)}; liens = {m.decode() for n, d, _ in L if n in noms and n.endswith(".import") for m in re.findall(rb'res://(\.godot/imported/[^"]+)', d)}
            part = lambda f: f[0] in noms or f[0] in liens
            paquets["voiture-lieux"] = (tete, paquets["voiture-lieux"][1] + [f for f in L if part(f)]); L = [f for f in L if not part(f) and f[0] != "donnees/lome.bin"]
            L = [(n, zlib.decompress(d) if n == "donnees/decor.bin" else d, f) for n, d, f in L]; cle = "ville"
            gr = {n: re.match(r"\.godot/imported/(\w+)\.png-", n) for n, _, _ in L}; gr = {n: m[1] for n, m in gr.items() if m and m[1] in HD}; assert sorted(gr.values()) == sorted(HD), gr
            paquets["voiture-hd"] = (tete, [("hd/%s.ctex" % gr[n], d, f) for n, d, f in L if n in gr]); L = [(n, alleger(d) if n in gr else d, f) for n, d, f in L]
        else: cle = "voiture-" + cle
        paquets[cle] = (tete, L)
    T = [("moteur.bin", open("export/web/index.wasm", "rb").read()), ("routes.bin", routes())] + [(k + ".bin", ecrire(t, sorted(L, key=ordre))) for k, (t, L) in paquets.items()]
    T.sort(key=lambda t: -len(t[1]))
    with ProcessPoolExecutor(min(4, os.cpu_count())) as p: R = list(p.map(serrer, T))
    for n, (t, _), b in R: print("%-28s %6d Ko  (%d Ko à plat)" % (n, t // 1024, b // 1024))
    h = open("export/page/index.html").read(); assert h.count("/*PAQUETS*/{}") == 1
    h = h.replace("/*PAQUETS*/{}", json.dumps({n: e for n, e, _ in R}, separators=(",", ":"))); x = open("web/xz.js").read(); assert h.count("/*XZ*/") == 1 and "</script" not in x
    assert h.count("/*LOGO*/") == 1; h = h.replace("/*LOGO*/", base64.b64encode(gzip.compress(open("web/logo.bin", "rb").read(), 9, mtime=0)).decode()) # le logo 3D (outils/logo.py)
    open("export/page/index.html", "w").write(h.replace("/*XZ*/", x))
    # Le moteur demande l'adresse de chaque réglage d'un programme : tant que celui-ci n'est pas fabriqué (voir « programmes » dans la page), on lui donne un numéro, résolu plus tard.
    j = open("export/page/index.js").read()
    for a, b in [("if(program=GL.programs[program]){webglPrepareUniformLocationsBeforeFirstUse(program);", "if(program=GL.programs[program]){if(program.attente||program.noms){if(!program.noms){program.noms={};program.uniformLocsById={};program.uniformArrayNamesById={}}var num=program.noms[name];if(num===undefined){num=program.noms[name]=program.uniformIdCounter++;program.uniformLocsById[num]=0;program.uniformArrayNamesById[num]=name}return num}webglPrepareUniformLocationsBeforeFirstUse(program);"),
                 ('webglGetProgramUniformLocation=(program,location)=>{if(program){var webglLoc=program.uniformLocsById[location];', 'webglGetProgramUniformLocation=(program,location)=>{if(program){if(program.attente)return program.attente.lieu(program.uniformArrayNamesById[location]);var webglLoc=program.uniformLocsById[location];')]:
        assert j.count(a) == 1, a; j = j.replace(a, b)
    open("export/page/index.js", "w").write(j)
