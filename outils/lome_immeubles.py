# Suite de lome_pieces.py : les bâtiments à étages où l'on entre. La coque se voit de la rue ; les pièces (q_*) se posent à l'intérieur, niveau par niveau.
# Les façades n'ont qu'une face (matière « facade ») : de l'intérieur, on voit la ville à travers les fenêtres.
HN = 3.6 # hauteur d'un niveau
NOMS = dict(accueil_ecole="Accueil", accueil_yas="Accueil", accueil_hopital="Accueil des urgences", accueil_societe="Accueil", secretariat="Secrétariat", direction="Direction", compta="Comptabilité", rh="Ressources humaines", service="Services", informatique="Service informatique", vigiles="Sécurité", surveillants="Surveillants", entretien="Entretien", profs="Salle des professeurs", cantine="Cantine", cdi="CDI · Bibliothèque", toilettes="Toilettes", ascenseur="", reunion="Salle de réunion", conference="Salle de conférences", cinema="Cinéma", terrasse="", plateau="Bureaux", plateau_yas="Bureaux", urgences="Urgences", bloc_op="Bloc opératoire", dentiste="Dentiste", opticien="Opticien", chambre="Chambre", consultation="Consultation", radiologie="Radiologie", pharmacie_h="Pharmacie", guichets="", credit="Prêts et crédits", coffre="Salle des coffres", cardio="Cardio", muscu="Musculation", boxe="Boxe", danse="Cours collectifs", vestiaires="Vestiaires")
LARGE = {k for k in PIECES if k.startswith(("accueil", "classe", "plateau"))} | {"cantine", "cdi", "profs", "conference", "cinema", "terrasse", "urgences", "guichets", "coffre", "cardio", "muscu", "boxe", "danse"}
large = lambda k: 14. if k in LARGE else 7.
def etage_(k): return "Rez-de-chaussée" if k == 0 else "1er étage" if k == 1 else "%de étage" % k
def lit_spec(t): # « module:Nom_de_la_porte module … »
    for w in t.split(): k, _, n = w.partition(":"); yield k, (n.replace("_", " ") if n else NOMS.get(k, ""))
class Immeuble(Place):
    def __init__(s, genre): super().__init__(); s.genre = genre; s.e = M(); s.niveaux = []; s.emprise = None; s.autos = []
    def bloc_(s, x, y, a, l, p, z0, z1, couche=0): s.murs.append([round(v, 2) for v in (x - l / 2, y - p / 2, z0, x + l / 2, y + p / 2, z1)] + [couche, round(a, 4)]) # boîte tournée autour de son centre
# ------------------------------------------------------------------ façades
def mur(m, x, y, a, L, zs, style, c, c2="#e6e2d8", verre="#2a4a60", trou=None, pas=3.5, graine=0): # mur de longueur L dont le départ est (x, y), face vers -y avant rotation ; zs : hauteurs des planchers et du haut
    e = m.e; T0 = e.T; e.T = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, "Z"); n = max(1, round(L / pas)); b = L / n; R_ = random.Random(graine)
    q = lambda x0, x1, z0, z1, c_, k="uni", d=0.: x1 - x0 > .01 and z1 - z0 > .01 and e.f([(x0, d, z0), (x1, d, z0), (x1, d, z1), (x0, d, z1)], c_, k)
    for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
        for i in range(n):
            x0, x1 = i * b, (i + 1) * b; h = z1 - z0
            if trou and k == 0 and x0 > trou[0] - .1 and x1 < trou[1] + .1: continue
            if style == "verre": # mur-rideau : panneaux à peine différents, allège sombre, montants
                v = verre if R_.random() < .7 else tuple(min(1, w * R_.uniform(.8, 1.35)) for w in lin(verre)[:3]) + (1,); q(x0, x1, z0 + .55, z1, v, "vitre"); q(x0, x1, z0, z0 + .55, c, "uni"); e.boite((x0 - .05, -.14, z0), (x0 + .05, 0, z1), c2); e.boite((x0, -.09, z0 + .5), (x1, 0, z0 + .58), c2)
                if b > 2.6: e.boite(((x0 + x1) / 2 - .025, -.07, z0 + .55), ((x0 + x1) / 2 + .025, 0, z1), c2)
            else:
                m_ = dict(beton=(.55, .95, .5), bande=(.0, .95, .62), ecole=(.28, .9, .5))[style]; a0, a1, w0, w1 = x0 + m_[0], x1 - m_[0], z0 + m_[1], z1 - m_[2]; k_ = "mur0"; d = .2
                q(x0, x1, z0, w0, c, k_); q(x0, x1, w1, z1, c, k_); q(x0, a0, w0, w1, c, k_); q(a1, x1, w0, w1, c, k_); q(a0, a1, w0, w1, verre, "vitre", d)
                e.f([(a0, 0, w0), (a1, 0, w0), (a1, d, w0), (a0, d, w0)], c2); e.f([(a0, d, w1), (a1, d, w1), (a1, 0, w1), (a0, 0, w1)], c2); m_[0] and (e.f([(a0, d, w0), (a0, d, w1), (a0, 0, w1), (a0, 0, w0)], c2), e.f([(a1, 0, w0), (a1, 0, w1), (a1, d, w1), (a1, d, w0)], c2)); e.boite(((a0 + a1) / 2 - .03, d - .06, w0), ((a0 + a1) / 2 + .03, d, w1), c2)
                if style == "beton": e.boite((a0 - .1, -.28, w1 + .02), (a1 + .1, 0, w1 + .14), c2); e.boite((a0 - .06, -.10, w0 - .1), (a1 + .06, 0, w0), c2)
                if style == "ecole": e.boite((x0 - .09, -.42, z0), (x0 + .09, 0, z1), ("#c8202e", "#e9e2d0", "#2f6a9a", "#e9e2d0")[(i + graine) % 4]); e.boite((x0, -.3, w1 + .05), (x1, 0, w1 + .16), c2)
    if style == "verre": e.boite((L - .05, -.14, zs[0]), (L + .05, 0, zs[-1]), c2)
    if style == "bande": [e.boite((0, -.55, z - .28), (L, 0, z + .12), c2) for z in zs[1:]]
    e.T = T0
def parc_(m, x0, y0, x1, y1, sens=1, c="#3b3c3e", plein=.55, graine=3, allee=6.2): # parking devant le bâtiment : bitume, places peintes, lampadaires ; les voitures sont posées par ville_lome.py
    m.f([(x0, y0, .035), (x1, y0, .035), (x1, y1, .035), (x0, y1, .035)], c, "beton"); R_ = random.Random(graine); z = .045; w = lambda a, b: m.f([(a[0], a[1], z), (b[0], a[1], z), (b[0], b[1], z), (a[0], b[1], z)], "#e9e8e2")
    P, y = [], y0 + .4 # rangées de 5 m séparées par des allées
    while y + 5 <= y1 + .01: P.append(y); y += 5 + (allee if len(P) % 2 else .0)
    for r, y in enumerate(P):
        n = int((x1 - x0 - 1.2) / 2.65); u0 = (x0 + x1) / 2 - n * 1.325; av = r % 2 == 0
        for i in range(n + 1): w((u0 + i * 2.65 - .06, y), (u0 + i * 2.65 + .06, y + 5))
        w((u0, y if av else y + 4.9), (u0 + n * 2.65, y + .1 if av else y + 5))
        for i in range(n):
            if R_.random() < plein: m.autos.append([round(u0 + (i + .5) * 2.65, 2), round(y + 2.5, 2), round(pi if av else 0., 3)])
        for i in range(0, n + 1, 5): m.boite((u0 + i * 2.65 - .5, y + (0 if av else 4.3), 0), (u0 + i * 2.65 + .5, y + (.7 if av else 5), .14), "#b9b4a8", "beton") if i % 10 == 0 else None
    for x in (x0 + 2, (x0 + x1) / 2, x1 - 2): y = y0 + .25; m.tube([(x, y, 0), (x, y, 5.6), (x, y + .6, 6.0), (x, y + 1.5, 6.1)], .055, "#4a4f54", n=6); m.boite((x - .12, y + 1.0, 6.02), (x + .12, y + 1.8, 6.1), "#fff2d8", "phare")
def place_libre(m, t, x, y, a=0.): # panneau P bleu
    m.tube([(x, y, 0), (x, y, 2.6)], .04, "#8f9498", n=6); m.boite((x - .4, y - .05, 2.0), (x + .4, y - .02, 2.8), "#1f4fa0"); lettres(m, "P", x, 2.13, .55, y - .05, "#ffffff")
# ------------------------------------------------------------------ immeuble à couloir central
def immeuble(genre, niveaux, style, c, c2, verre, devant=0., porche="#23405f", nom=None, toit="#8d8d88", base=None, hn=HN, acrotere=None, bloc_dur=True): # niveaux : [(nom, pièces devant, pièces derrière), …] ; la façade est en y = 0, le fond en y = 21
    m = Immeuble(genre); W = sum(large(k) for k, _ in lit_spec(niveaux[0][1])); X = W / 2 + .25; Y0, Y1 = -.25, 21.25; zs = [k * hn for k in range(len(niveaux) + 1)]; zs[0] = 0.; H = zs[-1]; porte = None
    for k, (no, av, ar) in enumerate(niveaux):
        P = []; x = -W / 2
        for q, n in lit_spec(av): l = large(q); P.append([q, x + l / 2, 9., pi, n]); (q.startswith("accueil") or q == "guichets") and k == 0 and (porte := x + l / 2); x += l
        assert abs(x - W / 2) < .01, (no, "devant", x - W / 2); x = -W / 2
        for q, n in lit_spec(ar): l = large(q); P.append([q, x + l / 2, 12., 0., n]); x += l
        assert abs(x - W / 2) < .01, (no, "derrière", x - W / 2)
        P += [["couloir", -W / 2 + 3.5 + 7 * i, 12., 0., ""] for i in range(int(W / 7))] + [["bout", W / 2 - .06, 12., 0., ""], ["bout", -W / 2 + .06, 12., 0., ""]]; m.niveaux.append(dict(nom=no, y=k * hn, pieces=P, marche=[[-W / 2 + 1.5, 10.5], [W / 2 - 1.5, 10.5]]))
    m.emprise = [-W / 2, 0, W / 2, 21]; p0, p1 = porte - 7, porte + 7
    mur(m, -X, Y0, 0, 2 * X, zs, style, c, c2, verre, trou=(p0 + X, p1 + X), pas=2 * X / (2 * W / 7), graine=1); mur(m, X, Y0, pi / 2, Y1 - Y0, zs, style, c, c2, verre, graine=2); mur(m, X, Y1, pi, 2 * X, zs, style, c, c2, verre, graine=3); mur(m, -X, Y1, -pi / 2, Y1 - Y0, zs, style, c, c2, verre, graine=4)
    a = acrotere or c2; m.f([(-X, Y0, H), (X, Y0, H), (X, Y1, H), (-X, Y1, H)], toit, "beton"); [m.boite(A, B, a, "mur0") for A, B in (((-X - .15, Y0 - .15, H - .1), (X + .15, Y0 + .25, H + 1.0)), ((-X - .15, Y1 - .25, H - .1), (X + .15, Y1 + .15, H + 1.0)), ((-X - .15, Y0, H - .1), (-X + .25, Y1, H + 1.0)), ((X - .25, Y0, H - .1), (X + .15, Y1, H + 1.0)))]
    m.boite((-4, 9, H), (3, 16, H + 2.8), c, "mur0"); citerne(m, W / 2 - 4, 15, H); [m.boite((x, 4, H + .1), (x + 1.6, 5.4, H + 1.2), "#b9bdbf") for x in (-W / 2 + 3, -W / 2 + 5.4)]; [m.boite((x + .2, 4.0, H + .3), (x + 1.4, 3.98, H + 1.05), "#4a4f54") for x in (-W / 2 + 3, -W / 2 + 5.4)]
    # porche : auvent, poteaux, marche ; les murs arrêtent jusqu'en haut
    m.boite((p0 + .3, -4.2, 3.35), (p1 - .3, .1, 3.75), porche); m.boite((p0 + .3, -4.25, 3.38), (p1 - .3, -4.2, 3.44), "#fff0c8", "phare"); [m.tube([(x, -3.8, 0), (x, -3.8, 3.35)], .11, "#c9ccce", "dore", 10) for x in (p0 + 1, p1 - 1)]; [m.bloc((x - .12, -3.92, 0), (x + .12, -3.68, 3.3)) for x in (p0 + 1, p1 - 1)]; m.f([(p0, -4.4, .05), (p1, -4.4, .05), (p1, .1, .05), (p0, .1, .05)], "#c9c4b8", "granit"); [m.boite((x - .07, -.3, 0), (x + .07, .0, 3.4), c2) for x in (p0, p1)]
    m.boite((p0 + .3, -4.3, 3.75), (p1 - .3, -4.1, 4.75), porche); m.ens = (porte, -4.33, 3.8, 12.6, .9); [(m.boite((x - .55, -2.6, 0), (x + .55, -1.5, .55), "#8d8579", "beton"), haie(m, x - .5, -2.55, x + .5, -1.55, 1.1), m.bloc((x - .55, -2.6, 0), (x + .55, -1.5, 1))) for x in (p0 + 1.9, p1 - 1.9)]
    if bloc_dur: [m.bloc(A, B) for A, B in (((-X, Y0, 0), (p0, .0, H)), ((p1, Y0, 0), (X, .0, H)), ((p0, Y0, 3.3), (p1, .0, H)), ((-X, Y1 - .25, 0), (X, Y1, H)), ((-X, Y0, 0), (-X + .25, Y1, H)), ((X - .25, Y0, 0), (X, Y1, H)))]; m.bloc((-X, Y0, H), (X, Y1, H + .3))
    m.entrees = [(porte, -6)]; 
    if devant: parc_(m, -X, -6.2 - devant, X, -6.2, graine=int(W)); place_libre(m, "P", -X + 1, -5.6); m.f([(-X, -6.2, .03), (X, -6.2, .03), (X, Y0, .03), (-X, Y0, .03)], "#b7a890", "galets")
    return m
def rep(n, L, avant=()): return [*avant, *(L[i % len(L)] for i in range(n - len(avant)))]
def nommer(L): return [(etage_(k) + (" · " + t if t else ""), a, b) for k, (t, a, b) in enumerate(L)]
def hopital_():
    RDC = ("Urgences", "urgences consultation:Médecin_généraliste accueil_hopital pharmacie_h opticien radiologie", "vigiles ascenseur toilettes secretariat:Admissions compta:Caisse cantine:Cafétéria entretien")
    L = [RDC, ("Chirurgie", "bloc_op:Bloc_1 bloc_op:Bloc_2 bloc_op:Bloc_3 bloc_op:Bloc_4 consultation:Chirurgien radiologie:Scanner urgences:Réveil", "chambre ascenseur toilettes chambre chambre chambre chambre chambre"),
         ("Dents et yeux", "dentiste:Dentiste_1 dentiste:Dentiste_2 dentiste:Dentiste_3 dentiste:Orthodontiste opticien:Opticien opticien:Ophtalmologue consultation:ORL secretariat", "consultation:Cardiologue ascenseur toilettes consultation:Dermatologue consultation:Pédiatre radiologie:Scanner consultation:Gynécologue entretien")]
    CH = ("Chambres", " ".join("chambre" for _ in range(8)), "consultation:Salle_de_garde ascenseur toilettes chambre chambre chambre chambre entretien"); CO = ("Consultations", "consultation:Cardiologue consultation:Neurologue consultation:Pneumologue consultation:Kinésithérapeute radiologie dentiste opticien pharmacie_h", "secretariat ascenseur toilettes consultation:Maternité chambre chambre chambre entretien")
    L = rep(10, [CH, CO], L) + [("Direction", "direction:Directeur_général direction:Médecin-chef secretariat reunion conference compta rh", "informatique ascenseur toilettes vigiles profs:Salle_des_médecins cantine")]
    L[-1] = (L[-1][0], L[-1][1], L[-1][2].replace(" vigiles", " vigiles")); return L
def hopital(): # grand hôpital : onze niveaux, urgences au rez-de-chaussée
    m = immeuble("hopital", nommer(hopital_()), "bande", "#e9ebe6", "#4c8fa8", "#2c5a70", 22, "#2f8a8f"); H = 11 * HN
    m.boite((-3.5, -.5, H - 7), (3.5, -.2, H + 1.6), "#f7f8f6"); m.boite((-.75, -.6, H - 6), (.75, -.5, H + .8), "#c8202e", "lumiere"); m.boite((-3.0, -.6, H - 3.35), (3.0, -.5, H - 1.85), "#c8202e", "lumiere"); drapeau(m, 12, -5.4, 9); m.f([(-9, 6, H + .12), (9, 6, H + .12), (9, 20, H + .12), (-9, 20, H + .12)], "#4a4d50") if False else None; return m
LIEUX["hopital"] = hopital
def banque_(n):
    L = [("Accueil", "credit guichets credit:Conseillers", "ascenseur coffre vigiles"), ("Services", "compta service:Entreprises service:Particuliers credit", "ascenseur plateau toilettes"), ("Direction", "direction:Directeur_général secretariat reunion rh", "ascenseur conference toilettes")]; M_ = ("Bureaux", "plateau compta rh", "ascenseur plateau toilettes"); N_ = ("Finance", "service:Investissements credit reunion informatique", "ascenseur plateau toilettes")
    return rep(n - 1, [M_, N_], L[:2]) + [L[2]]
LIEUX["banque"] = lambda: immeuble("banque", nommer(banque_(5)), "verre", "#23405f", "#c9ccce", "#2f5a72", 16.8, "#23405f")
def banque_tour(): # siège régional : béton clair, trame profonde, vingt-sept niveaux
    m = immeuble("banque", nommer(banque_(26)), "beton", "#d6cbb2", "#e6dcc4", "#2f4450", 16.8, "#8c5a34"); H = 26 * HN; X = 14.25
    for x in (-X, -X + 7.1, 0, X - 7.1, X): m.e.boite((x - .3, -.95, 3.8), (x + .3, -.25, H + 1.6), "#e6dcc4", "beton")
    m.boite((-X - .9, -1.1, H + .9), (X + .9, 22, H + 2.6), "#e6dcc4", "beton"); return m
LIEUX["banque_tour"] = banque_tour
def societe_(n):
    L = [("Accueil", "vigiles accueil_societe compta", "ascenseur toilettes cantine:Cafétéria")]; A = ("Bureaux", "plateau rh reunion", "ascenseur toilettes plateau"); B_ = ("Services", "compta service:Juridique service:Commercial secretariat", "ascenseur toilettes plateau"); C_ = ("Conférences", "conference reunion service:Marketing", "ascenseur toilettes plateau")
    return rep(n - 1, [A, B_, C_], L) + [("Direction", "direction:PDG secretariat direction:Directeur_général reunion", "ascenseur toilettes conference")]
LIEUX["siege"] = lambda: immeuble("bureaux", nommer(societe_(19)), "verre", "#8c4a34", "#dfe2e2", "#355e78", 0, "#8c4a34")
LIEUX["salle_sport"] = lambda: immeuble("sport", nommer([("Musculation", "vestiaires:Vestiaire_hommes accueil_societe vestiaires:Vestiaire_femmes", "ascenseur muscu toilettes"), ("Cardio", "cardio danse", "ascenseur boxe toilettes"), ("Forme", "muscu:Force cardio", "ascenseur danse:Yoga service:Coachs")]), "verre", "#1c1f24", "#c8402e", "#3a4a58", 16.8, "#c8402e")
def siege_gta(): # siège de Yas au carrefour GTA : socle de pierre à arcades sur deux niveaux, haute façade de verre inclinée, liserés bleus la nuit (d'après photo) ; des bureaux à chaque étage
    ba = lambda a, b, t="Services": (t, a, b); S0 = "service:Support plateau_yas compta accueil_yas rh plateau_yas informatique"; n = 24
    m = Immeuble("yas"); b = "#c9b089"; W = 77.; X = W / 2 + .3; H = 7.2 + n * HN; niv = [("Accueil", "cantine service:Facturation plateau_yas accueil_yas plateau_yas service:Réclamations vigiles", "profs:Plateau_technique ascenseur toilettes conference ascenseur toilettes informatique informatique:Serveurs entretien"), ("Services", "plateau_yas compta:Comptabilité rh:Ressources_humaines plateau_yas secretariat reunion plateau_yas service:Juridique", "conference ascenseur toilettes cantine:Cafétéria ascenseur toilettes reunion service:Achats rh:Paie")]
    T_ = [("Bureaux", "plateau_yas reunion plateau_yas compta", "service:Réseau ascenseur toilettes plateau_yas rh"), ("Équipes", "service:Commercial service:Marketing plateau_yas reunion secretariat", "informatique ascenseur toilettes conference service:Clientèle"), ("Conférences", "conference reunion:Réunion_A reunion:Réunion_B plateau_yas", "compta ascenseur toilettes plateau_yas vigiles:Sécurité")]
    DI = [("Direction générale", "direction:Directeur_général secretariat:Secrétariat_du_DG reunion plateau_yas rh:Directeur_RH", "compta:Directeur_financier ascenseur toilettes conference vigiles:Sécurité"), ("Présidence", "direction:PDG secretariat:Secrétariat_du_PDG conference:Conseil_d'administration reunion direction:Vice-président", "vigiles:Sécurité ascenseur toilettes cantine:Salle_à_manger reunion")]; niv += rep(n - 2, T_) + DI
    for k, (t, av, ar) in enumerate(niv):
        P = []; w = W if k < 2 else 42.
        for s, y, a in ((av, 9., pi), (ar, 12., 0.)):
            x = -w / 2
            for q, nn in lit_spec(s): l = large(q); P.append([q, x + l / 2, y, a, nn]); x += l
            assert abs(x - w / 2) < .01, (t, s, x - w / 2)
        P += [["couloir", -w / 2 + 3.5 + 7 * i, 12., 0., ""] for i in range(int(w / 7))] + [["bout", s_ * (w / 2 - .06), 12., 0., ""] for s_ in (-1, 1)]; m.niveaux.append(dict(nom=etage_(k) + " · " + t, y=k * HN, pieces=P, marche=[[-w / 2 + 1.5, 10.5], [w / 2 - 1.5, 10.5]]))
    m.emprise = [-W / 2, 0, W / 2, 21]; p0 = next(p[1] for p in m.niveaux[0]["pieces"] if p[0] == "accueil_yas"); zs = [0, HN, 7.2]
    mur(m, -X, -.3, 0, 2 * X, zs, "beton", "#cdb793", "#d9c39c", "#1f4060", trou=(p0 - 7 + X, p0 + 7 + X), pas=2 * X / 22); mur(m, X, -.3, pi / 2, 21.6, zs, "beton", "#cdb793", "#d9c39c", "#1f4060"); mur(m, X, 21.3, pi, 2 * X, zs, "beton", "#cdb793", "#d9c39c", "#1f4060"); mur(m, -X, 21.3, -pi / 2, 21.6, zs, "beton", "#cdb793", "#d9c39c", "#1f4060")
    m.boite((-X - .4, -4.9, 7.2), (X + .4, 21.7, 8.0), "#d9c39c", "mur0"); [m.f([(x - .8, -4.94, 7.6), (x, -4.94, 7.25), (x + .8, -4.94, 7.6), (x, -4.94, 7.95)], "#a4774a" if i % 2 else "#b98f5c") for i, x in enumerate([-X + 1 + 2 * i for i in range(int(X) - 0)])]
    for i in range(13): # arcades
        x = -X + .8 + i * (2 * X - 1.6) / 12
        if abs(x - p0) > 2.5: m.boite((x - .45, -4.7, 0), (x + .45, -3.8, 7.2), "#cdb793", "mur0"); m.boite((x - .6, -4.85, 6.5), (x + .6, -3.65, 7.2), "#a4774a", "mur0"); m.boite((x - .6, -4.85, 0), (x + .6, -3.65, .5), "#a89472", "mur0"); m.bloc((x - .5, -4.75, 0), (x + .5, -3.75, 6))
    m.f([(-X, -5, .05), (X, -5, .05), (X, 0, .05), (-X, 0, .05)], "#c9bda4", "granit")
    F = lambda x, z: (x * (1 - .11 * (z - 8) / (H - 8)), -4.2 + 3.7 * (z - 8) / (H - 8), z); nx, nz = 24, n * 2; WT = 25.
    for i in range(nx):
        for j in range(nz): x0, x1 = -WT + 2 * WT * i / nx, -WT + 2 * WT * (i + 1) / nx; z0, z1 = 8 + (H - 8) * j / nz, 8 + (H - 8) * (j + 1) / nz; m.e.f([F(x0, z0), F(x1, z0), F(x1, z1), F(x0, z1)], "#5a9ad6" if (i * 7 + j * 5) % 11 else "#7db6e6", "vitre")
    for i in range(nx + 1): x = -WT + 2 * WT * i / nx; a, c = F(x, 8), F(x, H); m.e.tube([(a[0], a[1] - .06, a[2]), (c[0], c[1] - .06, c[2])], .09 if i not in (8, 10, 16, 18) else .35, b, n=4, bouts=False)
    for j in range(1, nz): z = 8 + (H - 8) * j / nz; a, c = F(-WT, z), F(WT, z); m.e.tube([(a[0], a[1] - .05, z), (c[0], c[1] - .05, z)], .06 if j % 2 else .1, b, n=4, bouts=False)
    zt = [7.2 + k * HN for k in range(n + 1)]
    for s in (-1, 1): a, c = F(s * WT, 8), F(s * WT, H); P = [a, (a[0], 21.3, 8), (c[0], 21.3, H), c]; m.e.f(P if s > 0 else P[::-1], b, "mur0"); [m.e.f([(s * (WT * (1 - .11 * (z - 8) / (H - 8)) + .04), y0, z + .9), (s * (WT * (1 - .11 * (z - 8) / (H - 8)) + .04), y0 + 2.6, z + .9), (s * (WT * (1 - .11 * (z - 8) / (H - 8)) + .04), y0 + 2.6, z + 2.9), (s * (WT * (1 - .11 * (z - 8) / (H - 8)) + .04), y0, z + 2.9)][::s], "#2f5a7a", "vitre") for z in zt[1:-1] for y0 in (1.5, 5.3, 12.4, 16.6)]
    mur(m, 22.3, 21.3, pi, 44.6, zt, "verre", "#a87f5c", b, "#4a86bc"); m.f([(-22.4, -.4, H), (22.4, -.4, H), (22.4, 21.3, H), (-22.4, 21.3, H)], "#8d8d88", "beton"); [m.f(P, b, "mur0") for s in (-1, 1) for P in [[(s * 22.3, 21.3, 8), (s * 25, 21.3, 8), (s * 22.3, 21.3, H)][::-s]]]
    m.boite((-22.6, -1.0, H - .2), (22.6, .2, H + 2.2), "#a87f5c", "mur0"); [m.boite(A, B, "#a87f5c", "mur0") for A, B in (((-22.6, .2, H - .2), (-22.2, 21.5, H + 2.2)), ((22.2, .2, H - .2), (22.6, 21.5, H + 2.2)), ((-22.6, 21.1, H - .2), (22.6, 21.5, H + 2.2)))]; m.boite((-22.7, -1.15, H + 1.9), (22.7, -1.0, H + 2.15), "#3f4dff", "lumiere"); m.boite((-2.2, -5.2, 8), (2.2, -3, H + 1.5), "#c9a568", "mur0") if False else None; m.tube([(1, 12, H), (1, 12, H + 15)], [.25, .05], "#b8babd", n=6)
    m.boite((8, -1.3, H + 2.6), (20, -.9, H + 8), "#ffcf1c", "lumiere"); lettres(m, "yas", 14, H + 4.1, 2.8, -1.31, "#12357f"); [m.tube([(x, -.8, H), (x, -.8, H + 8)], .1, "#5a5e62", n=4) for x in (9, 19)]
    m.f([(p0 - 8, -12, 7.0), (p0, -12, 9.6), (p0, -4.9, 9.6), (p0 - 8, -4.9, 7.0)], "#7c7c76"); m.f([(p0, -12, 9.6), (p0 + 8, -12, 7.0), (p0 + 8, -4.9, 7.0), (p0, -4.9, 9.6)], "#7c7c76"); m.f([(p0 - 8, -12, 6.3), (p0 - 8, -4.9, 6.3), (p0 + 8, -4.9, 6.3), (p0 + 8, -12, 6.3)], "#fff0d0", "lumiere"); m.f([(p0 - 8, -12, 6.3), (p0 + 8, -12, 6.3), (p0 + 8, -12, 7.0), (p0, -12, 9.6), (p0 - 8, -12, 7.0)], "#8f8f88")
    for x in (p0 - 7, p0 + 7): m.boite((x - .4, -11.7, 0), (x + .4, -10.9, 6.3), "#7a5a3c", "bois"); m.bloc((x - .4, -11.7, 0), (x + .4, -10.9, 6))
    m.boite((p0 - 5.5, -12.2, 6.3), (p0 + 5.5, -12.0, 7.6), "#23303c"); m.ens = (p0, -12.24, 6.45, 10.6, 1.0); m.boite((-X + 2, -4.98, 2.4) if False else (-30, -5.0, 7.35), (-20, -4.9, 7.9), "#ffcf1c") if False else None
    [m.bloc(A, B) for A, B in (((-X, -.3, 0), (p0 - 7, 0, 7.2)), ((p0 + 7, -.3, 0), (X, 0, 7.2)), ((p0 - 7, -.3, 3.3), (p0 + 7, 0, 7.2)), ((-X, 21, 0), (X, 21.3, 7.2)), ((-X, 0, 0), (-X + .3, 21, 7.2)), ((X - .3, 0, 0), (X, 21, 7.2)), ((-25, -1.2, 7.2), (25, 0, H)), ((-25, 21, 7.2), (25, 21.3, H)), ((-22.5, 0, 7.2), (-22.1, 21, H)), ((22.1, 0, 7.2), (22.5, 21, H)))]
    m.entrees = [(p0, -13)]; parc_(m, -X, -36.5, X, -13.8, graine=9, plein=.6); m.f([(-X, -13.8, .03), (X, -13.8, .03), (X, -5, .03), (-X, -5, .03)], "#b9a58a", "carreau"); place_libre(m, "P", -X + 2, -13); drapeau(m, 24, -9, 11); drapeau(m, 27, -9, 11)
    for x in (-32, -24, 32, 35): m.boite((x - 1, -10, 0), (x + 1, -8, .5), "#8d8579", "beton"); haie(m, x - .9, -9.9, x + .9, -8.1, 1.2); m.bloc((x - 1, -10, 0), (x + 1, -8, 1))
    return m
LIEUX["siege_gta"] = siege_gta
# ------------------------------------------------------------------ écoles en anneau : le stade, les terrains et la piscine sont au milieu
def terrain(m, x0, y0, x1, y1, c, c2, z=.05): m.f([(x0 - 1.5, y0 - 1.5, z - .01), (x1 + 1.5, y0 - 1.5, z - .01), (x1 + 1.5, y1 + 1.5, z - .01), (x0 - 1.5, y1 + 1.5, z - .01)], c2); m.f([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c)
def trait(m, P, l=.07, c="#f4f3ee", z=.06, ferme=True):
    for a, b in zip(P, P[1:] + (P[:1] if ferme else [])): d = Vector((b[0] - a[0], b[1] - a[1], 0)); d = d / max(d.length, 1e-6); n = Vector((-d.y, d.x, 0)) * l; a, b = Vector((*a, z)) - d * l, Vector((*b, z)) + d * l; m.f([a - n, b - n, b + n, a + n], c)
rond = lambda x, y, r, n=24, a0=0., a1=2 * pi: [(x + r * cos(a0 + (a1 - a0) * i / n), y + r * sin(a0 + (a1 - a0) * i / n)) for i in range(n + (abs(a1 - a0) < 6.28))]
def panier(m, x, y, s): # s : sens du tir (+1 : le panier regarde vers -x)
    m.tube([(x + s * 1.3, y, 0), (x + s * 1.3, y, 2.9), (x + s * .35, y, 3.3)], .08, "#2a2c2e", n=7); m.boite((x + min(s * .3, s * .35), y - .9, 2.9), (x + max(s * .3, s * .35), y + .9, 3.95), "#f4f6f8"); [m.boite((x + min(s * .28, s * .3), y + u, v), (x + max(s * .28, s * .3), y + U, V), "#c8402e") for u, U, v, V in ((-.3, .3, 3.05, 3.1), (-.3, .3, 3.5, 3.55), (-.3, -.25, 3.05, 3.55), (.25, .3, 3.05, 3.55))]; m.tube([(x + .225 * cos(t), y + .225 * sin(t), 3.05) for t in [i * pi / 7 for i in range(15)]], .014, "#e8642a", n=4, bouts=False)
    for i in range(10): t, t1 = i * pi / 5, (i + .5) * pi / 5; m.tube([(x + .22 * cos(t), y + .22 * sin(t), 3.05), (x + .13 * cos(t1), y + .13 * sin(t1), 2.62)], .005, "#f4f4f0", n=3)
    m.bloc((x + s * 1.3 - .12, y - .12, 0), (x + s * 1.3 + .12, y + .12, 3)); m.geste("panier", x - s * 4.6, y, -pi / 2 * s, "Tirer au panier", 0., [round(x, 2), 3.05, round(-y, 2)])
def but_(m, x, y, s, l=5.5, h=2.2): # cage de foot, s : côté où se trouve la cage
    for A, B in (((x, y - l / 2, 0), (x, y - l / 2, h)), ((x, y + l / 2, 0), (x, y + l / 2, h)), ((x, y - l / 2, h), (x, y + l / 2, h))): m.tube([A, B], .055, "#f4f4f2", n=7)
    for i in range(12): v = y - l / 2 + l * i / 11; m.tube([(x, v, h), (x + s * .9, v, h * .9), (x + s * 1.6, v, 0)], .008, "#dfe3e4", n=3)
    for i in range(6): w = h * (1 - i / 5); u = .9 + .7 * (i / 5); m.tube([(x + s * u, y - l / 2, w * .9), (x + s * u, y + l / 2, w * .9)], .008, "#dfe3e4", n=3)
    m.bloc((min(x + s * 1.4, x + s * 1.6), y - l / 2, 0), (max(x + s * 1.4, x + s * 1.6), y + l / 2, 2))
def bassin(m, x0, y0, x1, y1, S=.3): # piscine des cours : six couloirs, plots, margelle, gradins
    for a in ((x0 - 4, y0 - 3, x1 + 4, y0), (x0 - 4, y1, x1 + 4, y1 + 3), (x0 - 4, y0, x0, y1), (x1, y0, x1 + 4, y1)): m.boite((a[0], a[1], 0), (a[2], a[3], S), "#dcd6c6", "carreau"); m.sols.append([*a, S, S, 0])
    m.p.f([(x0, y0, .18), (x1, y0, .18), (x1, y1, .18), (x0, y1, .18)], "#2fb3b8", "vitre", [(0, 0), (1, 0), (1, .5), (0, .5)]); m.sols.append([x0, y0, x1, y1, -1.1, -1.1, 0]); m.sols.append([x0, y0, x0 + 2, y1, .1, -1.1, 1])
    for i in range(1, 6): y = y0 + (y1 - y0) * i / 6; [m.boite((x0 + k * .5, y - .05, .17), (x0 + k * .5 + .42, y + .05, .24), "#c8202e" if k < 8 or k > (x1 - x0) * 2 - 9 else ("#f4f4f2", "#2f6ac0")[k % 2]) for k in range(int((x1 - x0) * 2))]
    for i in range(6): y = y0 + (y1 - y0) * (i + .5) / 6; m.boite((x1 + .25, y - .35, S), (x1 + .95, y + .35, S + .55), "#f4f6f8"); m.boite((x1 + .24, y - .3, S + .15), (x1 + .25, y + .3, S + .45), "#2f6ac0"); m.bloc((x1 + .25, y - .35, 0), (x1 + .95, y + .35, S + .55))
    m.geste("plonger", x1 + .1, (y0 + y1) / 2, pi / 2, "Plonger", S); [m.poste(x0 + 4 + k * 3.1, y0 + 2 + (k * 5) % 8, k * 1.7, "baigneur", k, -1.02) for k in range(6)]; m.poste(x0 - 1.5, (y0 + y1) / 2, -pi / 2, "prof", 3, S)
def anneau(nom, N, L, c, c2, stade): # N secteurs de 14 m ; L : niveaux, chacun une liste de N secteurs (un module de 14 m ou deux de 7 m)
    m = Immeuble("ecole"); ri = 7 / math.tan(pi / N); rg = ri - 3; ro = ri + 9.35; CY = ro / 1. ; n = len(L); H = n * HN; HT = (n - 1) * HN; t_ = math.tan(pi / N); P = lambda r, k: ((r / cos(pi / N)) * sin(2 * pi * (k - .5) / N), CY - (r / cos(pi / N)) * cos(2 * pi * (k - .5) / N)) # coin entre les secteurs k-1 et k
    O = lambda r, k, u=0.: (r * sin(2 * pi * k / N) - u * cos(2 * pi * k / N), CY - r * cos(2 * pi * k / N) - u * sin(2 * pi * k / N)) # point au milieu du secteur k, décalé de u le long du couloir
    an = lambda k: pi + 2 * pi * k / N; m.anneau = [0, CY, rg, ro, N]; zs = [k * HN for k in range(n)]; pont = [] # toits du dernier niveau
    for e, sect in enumerate(L):
        Q = []; murs = []
        for k, s in enumerate(sect):
            x = 7.
            for q, nn in lit_spec(s): l = large(q); x -= l; Q.append([q, *[round(v, 3) for v in O(ri, k, x + l / 2)], round(an(k), 5), nn]) # de gauche à droite vu du couloir
            if sum(large(q) for q, _ in lit_spec(s)) != 14: assert s == "" and e == n - 1, (e, k, s)
            g = O(rg + .06, k); e and murs.append([round(v, 2) for v in (g[0] - rg * t_, g[1] - .06, e * HN, g[0] + rg * t_, g[1] + .06, e * HN + 1.12)] + [0, round(an(k), 4)]); g = O((rg + ri) / 2, k); e < n - 1 and murs.append([round(v, 2) for v in (g[0] - ri * t_, g[1] - 1.5, e * HN + 3.35, g[0] + ri * t_, g[1] + 1.5, e * HN + 3.55)] + [1, round(an(k), 4)])
            if s == "": g = O(ro - .2, k); murs.append([round(v, 2) for v in (g[0] - ro * t_, g[1] - .1, e * HN, g[0] + ro * t_, g[1] + .1, e * HN + 1.2)] + [0, round(an(k), 4)])
        m.niveaux.append(dict(nom=etage_(e), y=e * HN, pieces=Q, murs=murs, marche=[[round(v, 2) for v in O(ri - 1.6, k)] for k in range(N)] + [[round(v, 2) for v in O(ri - 1.6, 0)]]))
    for k in range(N): # façade sur la rue, galeries, garde-corps
        a = an(k) - pi; A, B = P(ro, k), P(ro, k + 1); lo = math.dist(A, B); dernier = L[-1][k] not in ("", "terrasse")
        mur(m, *A, a, lo, zs + ([H] if dernier else []), "ecole", c, "#f4efe2", "#24506e", trou=(-1, 99) if k == 0 else None, pas=lo / 4, graine=k)
        if k == 0: m.e.T = Matrix.Translation((*A, 0)) @ Matrix.Rotation(a, 4, "Z"); u = (lo - 14) / 2; [m.e.f([(p, 0, 0), (q, 0, 0), (q, 0, HN), (p, 0, HN)], c, "mur0") for p, q in ((0, u), (lo - u, lo))]; m.e.T = Matrix()
        for e in range(1, n): # dalle de la galerie et son bandeau
            z = e * HN; D = [P(rg - .25, k), P(rg - .25, k + 1), P(ri, k + 1), P(ri, k)]; m.f([(*p, z - .0) for p in D][::-1], "#d9d2c0", "carreau"); m.f([(*p, z - .22) for p in D], "#f1efe8"); m.f([(*D[1], z - .22), (*D[0], z - .22), (*D[0], z + .04), (*D[1], z + .04)], "#f4efe2", "mur0"); F_ = [P(rg, k), P(rg, k + 1)]; cc = ("#c8202e", "#f4efe2", "#f4efe2", "#2f6a9a", "#f4efe2", "#f4efe2")[(k + e) % 6]
            m.f([(*F_[1], z + .04), (*F_[0], z + .04), (*F_[0], z + .9), (*F_[1], z + .9)], cc, "mur0"); m.tube([(*F_[0], z + 1.08), (*F_[1], z + 1.08)], .035, "#c9ccce", "dore", 5, bouts=False); [m.tube([(F_[0][0] + (F_[1][0] - F_[0][0]) * u, F_[0][1] + (F_[1][1] - F_[0][1]) * u, z + .9), (F_[0][0] + (F_[1][0] - F_[0][0]) * u, F_[0][1] + (F_[1][1] - F_[0][1]) * u, z + 1.08)], .018, "#c9ccce", n=3, bouts=False) for u in (0, .33, .66)]
        p = P(rg - .05, k); m.tube([(*p, 0), (*p, HT)], .22, "#e9e2d0", "beton", 8, bouts=False); m.bloc((p[0] - .2, p[1] - .2, 0), (p[0] + .2, p[1] + .2, HT)); D = [P(rg, k), P(rg, k + 1), P(ro, k + 1), P(ro, k)]; m.f([(*q, .04) for q in D][::-1], "#cfc8b6", "carreau")
        D = [P(ri, k), P(ri, k + 1), P(ro, k + 1), P(ro, k)]; m.f([(*q, HT) for q in D][::-1], "#b9ad98", "carreau"); m.bloc_(*O((ri + ro) / 2, k), an(k), 2 * ro * t_, .2, HT - .3, HT - .02, 1)
        if dernier: D = [P(ri - 1.2, k), P(ri - 1.2, k + 1), P(ro + .3, k + 1), P(ro + .3, k)]; m.f([(*q, H + .25) for q in D][::-1], "#8d8d88", "beton"); m.f([(*q, H) for q in D], "#f1efe8"); [m.f([(*a_, H), (*b_, H), (*b_, H + .25), (*a_, H + .25)], "#c8202e") for a_, b_ in zip(D, D[1:] + D[:1])]; [m.e.f([(*p, HT), (*q, HT), (*q, H), (*p, H)], c, "mur0") for p, q in ((P(ro, k + 1), P(ri, k + 1)), (P(ri, k), P(ro, k)))]
        else: m.boite((0, 0, 0), (0, 0, 0), c) if False else None; F_ = [P(ro - .1, k), P(ro - .1, k + 1)]; m.f([(*F_[0], HT), (*F_[1], HT), (*F_[1], HT + 1.15), (*F_[0], HT + 1.15)], c, "mur0"); m.f([(*F_[1], HT), (*F_[0], HT), (*F_[0], HT + 1.15), (*F_[1], HT + 1.15)], c, "mur0") if False else None
        if k: m.bloc_(*O(ro - .1, k), an(k), 2 * ro * t_, .2, 0, H)
    for s in (-1, 1): g = O(ro - .1, 0, s * (7 + (ro * t_ - 7) / 2)); m.bloc_(*g, an(0), ro * t_ - 7, .2, 0, H)
    m.bloc_(*O(ro - .1, 0), an(0), 14, .2, 3.3, H)
    # portail : auvent, nom de l'école en grand, drapeaux, clôture basse et parking
    m.boite((-8, -5.2, 3.5), (8, .6, 4.0), "#8d9196", "beton"); [(m.boite((x - .35, -4.9, 0), (x + .35, -4.2, 3.5), "#8d9196", "beton"), m.bloc((x - .35, -4.9, 0), (x + .35, -4.2, 3.4))) for x in (-7.3, 7.3)]; m.boite((-8, -5.3, 4.0), (8, -5.05, 5.5), "#f4f1ea"); m.ens = (0, -5.33, 4.1, 15, 1.3); m.f([(-9, -6, .05), (9, -6, .05), (9, 1, .05), (-9, 1, .05)], "#c9c4b8", "granit")
    zt = HT + 1.3; m.boite((-11, .05, zt), (11, .25, zt + 2.6), "#f4f1ea"); lettres(m, "Cours Lumière", 0, zt + .6, 1.9, .04, "#c8202e"); [m.tube([(x, .3, zt + 2), (x, 2.5, HT)], .07, "#5a5e62", n=4) for x in (-10, 0, 10)]; drapeau(m, -12, -6.4, 10); drapeau(m, 12, -6.4, 10)
    y0 = -7.6; pw = min(ro * .78, 42); parc_(m, -pw, y0 - 17, pw, y0, graine=N, plein=.6); place_libre(m, "P", -pw + 1, y0 + .6); m.entrees = [(0, -7)]; stade(m, CY, rg); return m
def lire_sect(t): return [s.strip() for s in t.strip().strip("|").split("|")]
def stade_lycee(m, CY, r): # r = 50 : stade de foot dans sa piste de six couloirs, basket, volley, piscine
    LX_, RO = 21., 20.; cl = "#b4492f"; N = 20
    ov = lambda R_: [(LX_ + R_ * cos(a), CY + R_ * sin(a)) for a in [-pi / 2 + pi * i / N for i in range(N + 1)]] + [(-LX_ - R_ * cos(a), CY - R_ * sin(a)) for a in [-pi / 2 + pi * i / N for i in range(N + 1)]]
    a, b = ov(RO), ov(RO - 6.6); [m.f([(*a[i], .04), (*a[(i + 1) % len(a)], .04), (*b[(i + 1) % len(b)], .04), (*b[i], .04)], cl) for i in range(len(a))]; [trait(m, ov(RO - 1.1 * i), .035, z=.05) for i in range(7)]; m.f([(*p, .03) for p in b], "#3f7a35", "masse")
    X, Y = 27., 12.2; [m.f([(-X + i * 2 * X / 9, CY - Y, .04), (-X + (i + 1) * 2 * X / 9, CY - Y, .04), (-X + (i + 1) * 2 * X / 9, CY + Y, .04), (-X + i * 2 * X / 9, CY + Y, .04)], "#478a3a" if i % 2 else "#3b7832", "masse") for i in range(9)]
    trait(m, [(-X, CY - Y), (X, CY - Y), (X, CY + Y), (-X, CY + Y)]); trait(m, [(0, CY - Y), (0, CY + Y)], ferme=False); trait(m, rond(0, CY, 4.5)); [trait(m, [(s * X, CY - 7), (s * (X - 8), CY - 7), (s * (X - 8), CY + 7), (s * X, CY + 7)], ferme=False) for s in (-1, 1)]; [trait(m, [(s * X, CY - 3.6), (s * (X - 3), CY - 3.6), (s * (X - 3), CY + 3.6), (s * X, CY + 3.6)], ferme=False) for s in (-1, 1)]
    for s in (-1, 1): but_(m, s * X, CY, s); m.geste("but", s * (X - 8.5), CY, -s * pi / 2, "Tirer au but", 0., [round(s * X, 2), round(-CY, 2), s, 1])
    m.piste = [[round(p[0], 2), round(p[1], 2)] for p in ov(RO - 2.7)]; [m.poste(0, CY - RO + 2, pi / 2, "coureur", k, 0) for k in range(8)]; [m.poste(x, CY + y, a_, "foot", k, 0) for k, (x, y, a_) in enumerate(((-12, 3, 0), (-4, -5, 1), (5, 6, 2), (12, -3, 3), (-20, 0, 4), (20, 2, 5), (0, 1, 2), (8, -8, 1)))]
    for s in (-1, 1): # petites tribunes le long de la ligne droite
        for k in range(3): m.boite((-9, CY + s * (RO + .6 + k * .8) - (.4), 0), (9, CY + s * (RO + .6 + k * .8) + .4, .42 * (k + 1)), ("#c8202e", "#e9e2d0", "#2f6a9a")[k], "beton") if s < 0 else None
    m.bloc((-9, CY - RO - 2.6, 0), (9, CY - RO - .2, 1.3)); bx, by = -28.5, CY - 39.; terrain(m, bx, by, bx + 26, by + 14, "#2f6a9a", "#b5563a"); trait(m, [(bx, by), (bx + 26, by), (bx + 26, by + 14), (bx, by + 14)]); trait(m, [(bx + 13, by), (bx + 13, by + 14)], ferme=False); trait(m, rond(bx + 13, by + 7, 1.8))
    for s, x in ((-1, bx + 1.2), (1, bx + 24.8)): panier(m, x, by + 7, s); trait(m, rond(x, by + 7, 6.2, 16, -pi / 2 if s < 0 else pi / 2, pi / 2 if s < 0 else 3 * pi / 2), ferme=False); trait(m, [(x + s * 1.2, by + 4.6), (x - s * 4.4, by + 4.6), (x - s * 4.4, by + 9.4), (x + s * 1.2, by + 9.4)], ferme=False)
    vx, vy = 4.5, CY - 36.5; terrain(m, vx, vy, vx + 18, vy + 9, "#e0a24a", "#3f7a5a"); trait(m, [(vx, vy), (vx + 18, vy), (vx + 18, vy + 9), (vx, vy + 9)]); [trait(m, [(vx + u, vy), (vx + u, vy + 9)], ferme=False) for u in (6, 9, 12)]; [m.tube([(vx + 9, y, 0), (vx + 9, y, 2.5)], .05, "#2a2c2e", n=7) for y in (vy - .6, vy + 9.6)]; [m.tube([(vx + 9, vy - .6, z), (vx + 9, vy + 9.6, z)], .012, "#f4f4f0", n=3) for z in (1.45, 1.66, 1.87, 2.08, 2.29, 2.43)]; [m.tube([(vx + 9, vy - .6 + i * .4, 1.45), (vx + 9, vy - .6 + i * .4, 2.43)], .006, "#f4f4f0", n=3) for i in range(26)]; m.bloc((vx + 8.95, vy - .6, 0), (vx + 9.05, vy + 9.6, 2.43))
    [m.poste(x, y, a_, "ballon", k, 0) for k, (x, y, a_) in enumerate(((bx + 6, by + 4, 1), (bx + 8, by + 9, 2), (bx + 17, by + 6, 4), (bx + 20, by + 10, 5), (vx + 4, vy + 3, -pi / 2), (vx + 5, vy + 6.6, -pi / 2), (vx + 13, vy + 2.6, pi / 2), (vx + 14, vy + 6.2, pi / 2)))]; bassin(m, -12.5, CY + 24.5, 12.5, CY + 37)
    for k in range(10): a_ = 2 * pi * (k + .5) / 10; m.poste(44.5 * cos(a_), CY + 44.5 * sin(a_), a_ * 2, "cour", k, 0)
    for s in (-1, 1): [arbre_cour(m, s * x, CY + y) for x, y in ((33, 27), (38, 20), (26, 35), (43, -12), (33, -28))]
def stade_primaire(m, CY, r): # r = 32 : petit terrain de foot et piste, basket, volley, bassin, jeux
    LX_, RO = 12., 12.5; N = 16; ov = lambda R_: [(LX_ + R_ * cos(a), CY + R_ * sin(a)) for a in [-pi / 2 + pi * i / N for i in range(N + 1)]] + [(-LX_ - R_ * cos(a), CY - R_ * sin(a)) for a in [-pi / 2 + pi * i / N for i in range(N + 1)]]
    a, b = ov(RO), ov(RO - 4); [m.f([(*a[i], .04), (*a[(i + 1) % len(a)], .04), (*b[(i + 1) % len(b)], .04), (*b[i], .04)], "#b4492f") for i in range(len(a))]; [trait(m, ov(RO - 1. * i), .035, z=.05) for i in range(5)]; m.f([(*p, .03) for p in b], "#3f7a35", "masse"); X, Y = 15.5, 7.6
    [m.f([(-X + i * 2 * X / 7, CY - Y, .04), (-X + (i + 1) * 2 * X / 7, CY - Y, .04), (-X + (i + 1) * 2 * X / 7, CY + Y, .04), (-X + i * 2 * X / 7, CY + Y, .04)], "#478a3a" if i % 2 else "#3b7832", "masse") for i in range(7)]; trait(m, [(-X, CY - Y), (X, CY - Y), (X, CY + Y), (-X, CY + Y)]); trait(m, [(0, CY - Y), (0, CY + Y)], ferme=False); trait(m, rond(0, CY, 2.6))
    for s in (-1, 1): but_(m, s * X, CY, s, 4, 1.9); m.geste("but", s * (X - 7), CY, -s * pi / 2, "Tirer au but", 0., [round(s * X, 2), round(-CY, 2), s, 1])
    m.piste = [[round(p[0], 2), round(p[1], 2)] for p in ov(RO - 2)]; [m.poste(0, CY - RO + 2, pi / 2, "coureur", k, 0) for k in range(5)]; [m.poste(x, CY + y, a_, "foot", k, 0) for k, (x, y, a_) in enumerate(((-7, 2, 0), (-2, -3, 1), (4, 4, 2), (8, -2, 3), (0, 1, 2)))]
    bx, by = -18.5, CY - 25.; terrain(m, bx, by, bx + 18, by + 9.5, "#c8742a", "#3a5f7a"); trait(m, [(bx, by), (bx + 18, by), (bx + 18, by + 9.5), (bx, by + 9.5)]); trait(m, [(bx + 9, by), (bx + 9, by + 9.5)], ferme=False); trait(m, rond(bx + 9, by + 4.75, 1.6)); [panier(m, x, by + 4.75, s) for s, x in ((-1, bx + 1.2), (1, bx + 16.8))]
    vx, vy = 4.5, CY - 23.5; terrain(m, vx, vy, vx + 12, vy + 7, "#3f8a8f", "#e0a24a"); trait(m, [(vx, vy), (vx + 12, vy), (vx + 12, vy + 7), (vx, vy + 7)]); [m.tube([(vx + 6, y, 0), (vx + 6, y, 2.2)], .05, "#2a2c2e", n=7) for y in (vy - .5, vy + 7.5)]; [m.tube([(vx + 6, vy - .5, z), (vx + 6, vy + 7.5, z)], .012, "#f4f4f0", n=3) for z in (1.3, 1.6, 1.9, 2.15)]; [m.tube([(vx + 6, vy - .5 + i * .4, 1.3), (vx + 6, vy - .5 + i * .4, 2.15)], .006, "#f4f4f0", n=3) for i in range(21)]; m.bloc((vx + 5.95, vy - .5, 0), (vx + 6.05, vy + 7.5, 2.15))
    [m.poste(x, y, a_, "ballon", k, 0) for k, (x, y, a_) in enumerate(((bx + 5, by + 3, 1), (bx + 12, by + 6, 2), (vx + 3, vy + 3, -pi / 2), (vx + 9, vy + 4, pi / 2)))]; bassin(m, -7, CY + 16, 7, CY + 23.5)
    for x, y in ((-17, CY + 18), (17, CY + 18)): # toboggan et portique
        m.boite((x - .8, y - .8, 1.5), (x + .8, y + .8, 1.6), "#c8402e"); [m.tube([(x + u, y + v, 0), (x + u, y + v, 2.5)], .05, "#2f6a9a", n=6) for u in (-.75, .75) for v in (-.75, .75)]; m.f([(x - .4, y - .8, 1.55), (x + .4, y - .8, 1.55), (x + .4, y - 3.6, .2), (x - .4, y - 3.6, .2)][::-1], "#f2c21a"); [m.tube([(x + u, y - .8, 1.75), (x + u, y - 3.6, .4)], .04, "#c8402e", n=5) for u in (-.42, .42)]; m.f([(x - 1, y - 1, 2.5), (x + 1, y - 1, 2.5), (x, y, 3.3)], "#3f7a5a"); m.f([(x + 1, y - 1, 2.5), (x + 1, y + 1, 2.5), (x, y, 3.3)], "#e0a81a"); m.f([(x + 1, y + 1, 2.5), (x - 1, y + 1, 2.5), (x, y, 3.3)], "#3f7a5a"); m.f([(x - 1, y + 1, 2.5), (x - 1, y - 1, 2.5), (x, y, 3.3)], "#e0a81a"); m.bloc((x - .8, y - 3.6, 0), (x + .8, y + .8, 2.4))
    for k in range(10): a_ = 2 * pi * (k + .5) / 10; m.poste(27.5 * cos(a_), CY + 27.5 * sin(a_), a_ * 2, "cour", k, 0)
    for s in (-1, 1): [arbre_cour(m, s * x, CY + y) for x, y in ((25, 9), (25, -9), (12.5, 24))]
def arbre_cour(m, x, y): # arbre d'ombre dans son bac, avec son banc rond
    R_ = random.Random(int(x * 3 + y)); m.tube([(x, y, 0), (x, y, .45)], 1.25, "#8d8579", "beton", 14); m.tube([(x, y, .4), (x + .1, y, 2.2), (x - .1, y + .1, 3.4)], [.17, .13, .09], "#5a4430", "bois", 7); m.bloc((x - 1.1, y - 1.1, 0), (x + 1.1, y + 1.1, .5)); m.bloc((x - .2, y - .2, 0), (x + .2, y + .2, 3))
    for i in range(9): a = i * 2.4; r = R_.uniform(.5, 1.5); m.boule((x + r * cos(a), y + r * sin(a), 3.7 + R_.uniform(-.3, 1.0)), R_.uniform(.8, 1.15), ("#2f6a30", "#3a7a38", "#4a8a42")[i % 3], "masse", 9, 6)
CA = ["classe_a", "classe_b", "classe_c"]
def sixieme(niv, lettres_="ABCDEFGHIJKLMNOPQR"): # noms des classes d'un niveau
    return iter("%s %s" % (niv, x) for x in lettres_)
def etage_classes(N, noms, fixes): # fixes : {secteur: pièces} ; le reste en classes
    it = iter(noms); return [fixes.get(k) or "%s:%s" % (CA[k % 3], next(it).replace(" ", "_")) for k in range(N)]
def cours_lumiere(): # lycée : rez-de-chaussée, six étages et un dernier niveau de détente
    N = 24; AS = {5: "ascenseur toilettes", 12: "ascenseur toilettes", 18: "ascenseur toilettes"}
    R0 = lire_sect("""accueil_ecole | secretariat:Secrétariat surveillants:Bureau_des_surveillants | direction:Proviseur direction:Proviseur_adjoint | compta:Comptabilité rh:Ressources_humaines | service:CPE reunion:Conseil_pédagogique | ascenseur toilettes
      | profs:Salle_des_professeurs | cdi | cantine:Petite_cantine | conference | consultation:Infirmerie informatique:Service_informatique | entretien:Dames_d'entretien vestiaires:Vestiaire_piscine | ascenseur toilettes | danse:Salle_de_danse | muscu:Salle_de_sport | cantine:Cafétéria
      | informatique:Salle_informatique service:Vie_scolaire | vestiaires:Vestiaire_garçons vestiaires:Vestiaire_filles | ascenseur toilettes | service:Orientation reunion | direction:Censeur secretariat:Inscriptions | compta:Économat service:Archives | surveillants:Salle_des_surveillants rh:Examens | vigiles:Vigiles service:Accueil_des_parents""")
    E1 = etage_classes(N, [f"6e {x}" for x in "ABCDEFGHIJKLMNOPQR"], {**AS, 0: "cantine:Grande_cantine", 1: "cantine:Grande_cantine", 23: "cantine:Grande_cantine", 9: "cdi"}); niv = []
    for e, (t, g) in enumerate((("5e", "4e"), ("3e", "2nde"), ("1ère", "1ère S"), ("Tle A", "Tle D"), ("Tle C", "Prépa"))): L_ = "ABCDEFGHIJKL"; niv.append(etage_classes(N, [f"{t} {x}" for x in L_] + [f"{g} {x}" for x in L_], {**AS, 9: ("informatique:Salle_informatique informatique:Salle_informatique", "cdi", "conference:Amphithéâtre", "profs:Salle_d'étude", "cdi")[e], 15: "surveillants service:Vie_scolaire"}))
    T8 = [""] * N; T8[0] = "cinema"; T8[1] = "profs:Salle_des_professeurs"; T8[2] = "surveillants:Salle_des_surveillants service:Club_photo"; T8[23] = "cantine:Cafétéria"; T8[22] = "danse:Atelier_de_création"; [T8.__setitem__(k, v) for k, v in AS.items()]; [T8.__setitem__(k, "terrasse") for k in (3, 4, 6, 7, 9, 11, 13, 15, 17, 19, 20, 21)]
    return anneau("lycee", N, [R0, E1, *niv, T8], "#d6c5a6", "#8d9196", stade_lycee)
def cours_lumiere_2(): # école primaire : rez-de-chaussée, trois étages et le dernier niveau
    N = 16; AS = {4: "ascenseur toilettes", 11: "ascenseur toilettes"}
    R0 = lire_sect("""accueil_ecole | secretariat surveillants:Bureau_des_surveillants | direction:Directeur direction:Directeur_adjoint | compta:Comptabilité rh:Ressources_humaines | ascenseur toilettes | profs:Salle_des_maîtres | cantine:Petite_cantine | cdi:Bibliothèque
      | informatique:Service_informatique consultation:Infirmerie | entretien:Dames_d'entretien vestiaires:Vestiaire_piscine | danse:Salle_de_danse | ascenseur toilettes | vestiaires:Vestiaire_garçons vestiaires:Vestiaire_filles | service:Conseil_pédagogique reunion | classe_a:Maternelle_A | vigiles:Vigiles service:Accueil_des_parents""")
    E_ = [etage_classes(N, [f"{t} {x}" for x in "ABCDEFGH"] + [f"{g} {x}" for x in "ABCDEFGH"], {**AS, **f}) for t, g, f in (("CP1", "CP2", {0: "cantine:Grande_cantine", 15: "cantine:Grande_cantine"}), ("CE1", "CE2", {7: "cdi"}), ("CM1", "CM2", {7: "informatique:Salle_informatique informatique:Salle_informatique"}))]
    T = [""] * N; T[0] = "cinema"; T[1] = "profs:Salle_des_maîtres"; T[15] = "surveillants:Salle_des_surveillants service:Atelier"; T[14] = "danse:Atelier_de_création"; [T.__setitem__(k, v) for k, v in AS.items()]; [T.__setitem__(k, "terrasse") for k in (2, 3, 6, 8, 9, 12)]
    return anneau("primaire", N, [R0, *E_, T], "#ecd9a8", "#8d9196", stade_primaire)
def _ecole(f):
    def g():
        global stade; s = stade; stade = stade_lycee if f is cours_lumiere else stade_primaire
        try: return f()
        finally: stade = s
    return g
LIEUX["cours_lumiere"] = _ecole(cours_lumiere); LIEUX["cours_lumiere_2"] = _ecole(cours_lumiere_2)
# façades côté cour des pièces de l'école : dessinées seulement quand la vraie pièce n'est pas là
def front_(W, D):
    def fn():
        m = Piece(); m.W = W; X = W / 2; c, z = "#f1ead9", ZS; y = .03; q = lambda x0, x1, z0, z1, c_, k="uni", d=0.: m.i.f([(x0, y + d, z0), (x1, y + d, z0), (x1, y + d, z1), (x0, y + d, z1)], c_, k)
        bords = sorted(D); x = -X
        for p in bords: q(x, p - .55, z, HP, c, "mur0"); q(p - .55, p + .55, 2.3, HP, c, "mur0"); q(p - .55, p + .55, z, 2.3, "#8a5a34", "bois", .05); q(p - .6, p - .55, z, 2.35, "#4a5258", "uni", -.01); q(p + .55, p + .6, z, 2.35, "#4a5258", "uni", -.01); m.i.tube([(p + .42, y - .02, .95), (p + .42, y - .02, 1.15)], .014, "#c9ccce", "dore", 4); x = p + .55
        q(x, X, z, HP, c, "mur0"); q(-X, X, HP, HN, c, "mur0"); q(-X, X, z, .5, "#5a6a7a", "uni", -.008) if False else None; return m
    return fn
PIECES["front_14"] = front_(14, [5.75]); PIECES["front_7"] = front_(7, [2.25])
# ------------------------------------------------------------------ parkings de la ville : devant les monuments, les hôtels, les marchés
@lieu
def parking(): # quatre-vingts places, guérite, barrière, arbres et lampadaires
    m = M(); m.autos = []; parc_(m, -22, -18, 22, 15, graine=5, plein=.7); m.boite((-3.5, -17.9, 0), (-1.7, -16.1, 2.6), "#f4f1ea", "mur0"); m.boite((-3.9, -18.3, 2.6), (-1.3, -15.7, 2.8), "#1f4fa0"); m.f([(-3.3, -17.92, 1.0), (-1.9, -17.92, 1.0), (-1.9, -17.92, 2.1), (-3.3, -17.92, 2.1)], "#2f5a72", "vitre"); m.boite((-1.5, -17.2, 0), (-1.2, -16.9, 1.1), "#e0a81a"); [m.boite((-1.2 + k * .5, -17.1, .95), (-.7 + k * .5, -17.0, 1.05), ("#c8202e", "#f4f4f2")[k % 2]) for k in range(8)]
    place_libre(m, "P", 6, -18); m.boite((-22.2, 14.9, 0), (22.2, 15.2, .5), "#b9b4a8", "beton"); [m.boite((x - .15, -18, 0), (x + .15, 15, .3), "#b9b4a8", "beton") for x in (-22.1, 22.1)]; m.ens = (6, -18.06, 2.0, .1, .1); return m
def parking_petit(): m = M(); m.autos = []; parc_(m, -13.5, -9, 13.5, 7.5, graine=8, plein=.7); place_libre(m, "P", 10, -9); [m.boite((x - .12, -9, 0), (x + .12, 7.5, .3), "#b9b4a8", "beton") for x in (-13.6, 13.6)]; return m
LIEUX["parking_petit"] = parking_petit
# ------------------------------------------------------------------ export
_exporter_place = exporter_place
def exporter_place(nom, m):
    if not isinstance(m, Immeuble): return _exporter_place(nom, m)
    m.v_ = None; O_ = m.objet; e = m.e
    def groupe(n, M_, mat): o = M_.objet(n); mt = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); mt.use_nodes = True; o.data.materials[0] = mt; return o
    O = [O_(nom)] + [groupe(nom + "_" + k, x, k) for k, x in (("facade", e), ("vitrage", m.v), ("piscine", m.p)) if x.F]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; len(O) > 1 and bpy.ops.object.join(); o = O[0]; glb(os.path.join(KIT, nom + ".glb"), [o]); P = np.array([v.co for v in o.data.vertices])
    if m.i.F: glb(os.path.join(KIT, "i_" + nom + ".glb"), [m.i.objet("i_" + nom)])
    r = lambda v: round(v, 2); w = lambda a: [r(a[0]), r(a[2]), r(-a[4]), r(a[3]), r(a[5]), r(-a[1]), *a[6:]]
    niv = [dict(nom=n["nom"], y=r(n["y"]), pieces=[[p[0], r(p[1]), r(-p[2]), round(p[3], 4), p[4]] for p in n["pieces"]], murs=[w(a) for a in n.get("murs", [])], marche=[[r(a[0]), r(-a[1])] for a in n.get("marche", [])]) for n in m.niveaux]
    fi = dict(genre=m.genre, murs=[w(a) for a in m.murs], sols=[[r(a[0]), r(-a[3]), r(a[2]), r(-a[1]), r(a[4]), r(a[5]), a[6]] for a in m.sols], lampes=[[r(a[0]), r(a[2]), r(-a[1]), *a[3:]] for a in m.lampes], postes=[[a[0], a[2], -a[1], *a[3:]] for a in m.postes], actions=[[a[0], a[1], a[3], -a[2], *a[4:]] for a in m.actions], entrees=[[r(a[0]), r(-a[1])] for a in m.entrees], plantes=[], parc=[], pelouse=[], zone=None, niveaux=niv, emprise=[r(m.emprise[0]), r(-m.emprise[3]), r(m.emprise[2]), r(-m.emprise[1])] if m.emprise else None, anneau=[0, r(-m.anneau[1]), r(m.anneau[2]), r(m.anneau[3]), m.anneau[4]] if getattr(m, "anneau", None) else None, piste=[[a[0], r(-a[1])] for a in getattr(m, "piste", [])])
    import fcntl; v = open("/tmp/interieurs.verrou", "w"); fcntl.flock(v, fcntl.LOCK_EX); ch = os.path.join(G, "donnees", "interieurs.json"); T = json.load(open(ch)) if os.path.exists(ch) else {}; T[nom] = fi; json.dump(T, open(ch, "w"), separators=(",", ":"), ensure_ascii=False); v.close(); print("%-16s dehors %d faces, %d niveaux, %d pièces, %d obstacles" % (nom, sum(len(p.vertices) - 2 for p in o.data.polygons), len(niv), sum(len(n["pieces"]) for n in niv), len(m.murs)), flush=True)
    a, b = P.min(0), P.max(0); return [round(float(x), 2) for x in (*a[:2], *b)]
