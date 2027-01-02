# Construit Lomé dans Unreal Engine 5. Dans la barre Cmd de l'éditeur :   py construire.py            (tout)
#                                                                         py construire.py quartier   (400 m autour du départ : pour essayer)
#                                                                         py construire.py monter     (remonte la carte sans réimporter)
#                                                                         py construire.py image soir (refait matières et lumière ; matin, midi, soir ou nuit)
import unreal, json, os, sys, glob, math, struct
SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Sources"); R = "/Game/Lome"; MODE = set(sys.argv[1:])
P = json.load(open(os.path.join(SRC, "placements.json"), encoding="utf-8")); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
SME = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); ACT = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); NIV = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
dire = lambda *a: unreal.log("LOMÉ  " + " ".join(map(str, a)))
# genre : texture, mètres par carreau, rugosité, métal, part de la couleur de la texture (0 : teintée par le modèle), lumière émise, relief
G = {"uni": (None, 1, .62, 0, 0, 0, 0), "enduit": ("enduit", 3.2, .88, 0, 0, 0, 1), "enduit_teinte": ("enduit", 3.2, .88, 0, 0, 0, 1), "vitre": (None, 1, .04, .0, 0, 0, 0), "vitrage": (None, 1, .04, 0, 0, 0, 0), "tole_ondulee": ("tole", .76, .42, .75, .35, 0, 1), "bac_acier": ("tole", 1.9, .38, .7, 0, 0, 1), "carreaux": ("carreaux", 2.6, .22, 0, 0, 0, 1), "brique": ("brique", 1, .85, 0, 0, 0, 1),
     "beton": ("beton", 3, .85, 0, 0, 0, 1), "beton_fonce": ("beton", 3, .85, 0, 0, 0, 1), "bois": ("bois", 1.4, .6, 0, 0, 0, 1), "tuiles": (None, 1, .75, 0, 0, 0, 0), "pierre": ("pierre", 3, .85, 0, 0, 0, 1), "persienne": (None, 1, .55, 0, 0, 0, 0), "chaume": ("herbe", 1.2, .95, 0, 0, 0, 1), "metal": (None, 1, .28, .9, 0, 0, 0), "tissu": ("enduit", .5, .95, 0, 0, 0, .6), "lumiere": (None, 1, .4, 0, 0, 12, 0), "carrosserie": (None, 1, .2, .25, 0, 0, 0),
     "phare": (None, 1, .2, 0, 0, 20, 0), "feu_stop": (None, 1, .2, 0, 0, 8, 0), "feu_tricolore": (None, 1, .3, 0, 0, 6, 0), "cheveux": (None, 1, .7, 0, 0, 0, 0), "pierre_taille": ("pierre", 5.7, .82, 0, 0, 0, 1), "pierre_sculptee": ("beton", 2.2, .8, 0, 0, 0, 1), "gens": (None, 1, .75, 0, 0, 0, 0), "avion": (None, 1, .25, .2, 0, 0, 0), "facade": ("enduit", 3.2, .8, 0, 0, 0, 1), "piscine": (None, 1, .03, 0, 0, 0, 0),
     "bitume": ("bitume", 2.4, .86, 0, 1, 0, 1), "piste": ("bitume", 3.1, .88, 0, 1, 0, 1), "laterite": ("laterite", 4, .95, 0, 1, 0, 1), "trottoir": ("paves", 2.5, .85, 0, .0, 0, 1), "bordure": ("beton", 2, .85, 0, 0, 0, 1), "marquage": ("enduit", 1.5, .6, 0, 0, 0, .5), "marquage_jaune": ("enduit", 1.5, .6, 0, 0, 0, .5)}
# heure : soleil (hauteur, sens), lux, lampes de rue, lumière des lampes, des plafonniers, des fenêtres (nits), exposition
HEURES = {"matin": (18, 170, 90000, 0, 0, 2500, 0, .0), "midi": (68, -60, 120000, 0, 0, 3000, 0, .0), "jour": (34, -58, 100000, 0, 0, 3000, 0, .0), "soir": (5, -12, 70000, 1, 6000, 900, 140, .2), "nuit": (38, -130, 1.2, 1, 2500, 220, 45, -.4)}
HEURE = next((h for h in HEURES if h in MODE), "jour"); H = HEURES[HEURE]
SALE = {"enduit": .55, "enduit_teinte": .55, "beton": .6, "beton_fonce": .6, "brique": .4, "pierre": .5, "pierre_taille": .45, "facade": .5, "bordure": .6, "tole_ondulee": .5, "bac_acier": .3}; FLAQUES = {"bitume": .55, "piste": .35, "trottoir": .25}
TEINTE = {"enduit_teinte", "carrosserie"}; FORCE = {"trottoir": (.62, .59, .55), "bordure": (.72, .71, .69), "marquage": (.86, .86, .83), "marquage_jaune": (.90, .62, .10), "vitre": (.035, .05, .06), "vitrage": (.035, .05, .06), "piscine": (.02, .22, .30)}
def importer(fichiers, dossier): # une tâche par fichier, sans fenêtre
    l = []
    for f in fichiers: t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dossier; t.automated = True; t.replace_existing = True; t.save = False; l.append(t)
    AT.import_asset_tasks(l); return l
def textures():
    F = sorted(glob.glob(os.path.join(SRC, "textures", "*.png"))); importer(F, R + "/Textures")
    for f in F:
        n = os.path.basename(f)[:-4]; t = EAL.load_asset(f"{R}/Textures/{n}")
        if t and n.endswith("_N"): t.set_editor_property("srgb", False); t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        if t: EAL.save_loaded_asset(t)
    dire("textures :", len(F))
def noeud(m, classe, x, y, **p):
    e = MEL.create_material_expression(m, classe, x, y)
    for k, v in p.items(): e.set_editor_property(k, v)
    return e
def lier(a, sa, b, sb):
    if not MEL.connect_material_expressions(a, sa, b, sb): unreal.log_warning(f"LOMÉ  lien refusé : {a.get_name()}.{sa} -> {b.get_name()}.{sb}")
def sortie(a, sa, p):
    if not MEL.connect_material_property(a, sa, p): unreal.log_warning(f"LOMÉ  sortie refusée : {a.get_name()}.{sa} -> {p}")
def neuf(nom, **p):
    c = f"{R}/Matieres/{nom}"
    if EAL.does_asset_exist(c): m = EAL.load_asset(c); MEL.delete_all_material_expressions(m)
    else: m = AT.create_asset(nom, R + "/Matieres", unreal.Material, unreal.MaterialFactoryNew())
    for k, v in p.items(): m.set_editor_property(k, v)
    return m
def fini(m): MEL.layout_material_expressions(m); MEL.recompile_material(m); EAL.save_loaded_asset(m); return m
MP = unreal.MaterialProperty; E = unreal
def uv(m, nom, d, y): c = noeud(m, E.MaterialExpressionTextureCoordinate, -1700, y); s = noeud(m, E.MaterialExpressionScalarParameter, -1700, y + 120, parameter_name=nom, default_value=d); k = noeud(m, E.MaterialExpressionMultiply, -1500, y); lier(c, "", k, "A"); lier(s, "", k, "B"); return k
def mere(): # couleur du modèle (sommets) x détail de la texture, teinte par exemplaire
    m = neuf("M_Lome", two_sided=True); S_ = lambda n, d, y: noeud(m, E.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=d); V = lambda n, d, y: noeud(m, E.MaterialExpressionVectorParameter, -1300, y, parameter_name=n, default_value=d)
    def op(c, a, sa, b, sb, x, y): k = noeud(m, c, x, y); lier(a, sa, k, "A"); lier(b, sb, k, "B"); return k
    def mel(a, sa, b, sb, f, x, y): k = noeud(m, E.MaterialExpressionLinearInterpolate, x, y); lier(a, sa, k, "A"); lier(b, sb, k, "B"); lier(f, "", k, "Alpha"); return k
    u = uv(m, "CarreauxParMetre", 1.0, 0); blanc = EAL.load_asset(f"{R}/Textures/T_enduit_C"); plat = EAL.load_asset(f"{R}/Textures/T_enduit_N")
    c = noeud(m, E.MaterialExpressionTextureSampleParameter2D, -1300, 0, parameter_name="Couleur", texture=blanc); n = noeud(m, E.MaterialExpressionTextureSampleParameter2D, -1300, 700, parameter_name="Relief", texture=plat, sampler_type=E.MaterialSamplerType.SAMPLERTYPE_NORMAL); lier(u, "", c, "UVs"); lier(u, "", n, "UVs")
    vc = noeud(m, E.MaterialExpressionVertexColor, -1300, -500); fixe = V("CouleurFixe", E.LinearColor(1, 1, 1, 1), -300); base = mel(vc, "", fixe, "", S_("UtiliserCouleurFixe", 0, -350), -700, -500)
    t = noeud(m, E.MaterialExpressionPerInstanceCustomData3Vector, -1300, -700, data_index=0, const_default_value=E.LinearColor(1, 1, 1, 1)); un = noeud(m, E.MaterialExpressionConstant3Vector, -1300, -800, constant=E.LinearColor(1, 1, 1, 1)); ti = mel(un, "", t, "", S_("TeinteParExemplaire", 0, -700), -700, -750); base = op(E.MaterialExpressionMultiply, base, "", ti, "", -500, -500)
    gain = op(E.MaterialExpressionMultiply, c, "RGB", S_("Gain", 1.7, 0), "", -700, 0); det = mel(un, "", gain, "", S_("ForceTexture", 1, 100), -500, 0); mult = op(E.MaterialExpressionMultiply, base, "", det, "", -300, -300); coul = mel(mult, "", c, "RGB", S_("CouleurDeLaTexture", 0, 200), -100, -200)
    W = noeud(m, E.MaterialExpressionWorldPosition, -2300, 1300); W1 = noeud(m, E.MaterialExpressionComponentMask, -2100, 1300, r=True, g=True, b=False, a=False); lier(W, "", W1, ""); W2 = noeud(m, E.MaterialExpressionDivide, -1950, 1300, const_b=1900.); lier(W1, "", W2, "A"); g = noeud(m, E.MaterialExpressionTextureSample, -1750, 1300, texture=EAL.load_asset(f"{R}/Textures/T_beton_C")); lier(W2, "", g, "UVs") # une tache de 19 m
    k = noeud(m, E.MaterialExpressionSubtract, -1500, 1300, const_b=.60); lier(g, "R", k, "A"); gr = noeud(m, E.MaterialExpressionMultiply, -1350, 1300, const_b=3.5); lier(k, "", gr, "A"); gp = noeud(m, E.MaterialExpressionAdd, -1200, 1300, const_b=1.); lier(gr, "", gp, "A"); coul = op(E.MaterialExpressionMultiply, coul, "", gp, "", 0, -200)
    z_ = noeud(m, E.MaterialExpressionComponentMask, -2100, 1600, r=False, g=False, b=True, a=False); lier(W, "", z_, ""); zd = noeud(m, E.MaterialExpressionDivide, -1950, 1600, const_b=170.); lier(z_, "", zd, "A"); zg = op(E.MaterialExpressionSubtract, zd, "", gr, "", -1800, 1600); zs = noeud(m, E.MaterialExpressionSaturate, -1650, 1600); lier(zg, "", zs, ""); zo = noeud(m, E.MaterialExpressionOneMinus, -1500, 1600); lier(zs, "", zo, "")
    sa = op(E.MaterialExpressionMultiply, zo, "", S_("Salete", 0, 1600), "", -700, 1600); terre = noeud(m, E.MaterialExpressionConstant3Vector, -1300, 1750, constant=E.LinearColor(.20, .11, .06, 1)); coul = mel(coul, "", terre, "", sa, 150, -200)
    fl = noeud(m, E.MaterialExpressionMultiply, -1200, 1900, const_b=-3.); lier(gr, "", fl, "A"); fs = noeud(m, E.MaterialExpressionSaturate, -1050, 1900); lier(fl, "", fs, ""); eau = op(E.MaterialExpressionMultiply, fs, "", S_("Flaques", 0, 1900), "", -700, 1900); noir = noeud(m, E.MaterialExpressionMultiply, 200, 0, const_b=.45); lier(coul, "", noir, "A"); coul = mel(coul, "", noir, "", eau, 300, -200); sortie(coul, "", MP.MP_BASE_COLOR)
    lisse = noeud(m, E.MaterialExpressionConstant, -500, 350, r=.06); sortie(mel(S_("Rugosite", .7, 300), "", lisse, "", eau, -200, 300), "", MP.MP_ROUGHNESS); sortie(S_("Metal", 0, 400), "", MP.MP_METALLIC)
    z = noeud(m, E.MaterialExpressionConstant3Vector, -1300, 950, constant=E.LinearColor(0, 0, 1, 1)); sortie(mel(z, "", n, "RGB", S_("ForceRelief", 1, 800), -500, 700), "", MP.MP_NORMAL); ce = noeud(m, E.MaterialExpressionConstant3Vector, -2100, 2200, constant=E.LinearColor(340, 340, 320, 1)); q = op(E.MaterialExpressionDivide, W, "", ce, "", -1950, 2200); q2 = noeud(m, E.MaterialExpressionFloor, -1800, 2200); lier(q, "", q2, ""); po = noeud(m, E.MaterialExpressionConstant3Vector, -1950, 2350, constant=E.LinearColor(.1273, .7821, .3767, 1)); dt = op(E.MaterialExpressionDotProduct, q2, "", po, "", -1650, 2200); si = noeud(m, E.MaterialExpressionSine, -1500, 2200); lier(dt, "", si, ""); hm = noeud(m, E.MaterialExpressionMultiply, -1350, 2200, const_b=437.5); lier(si, "", hm, "A"); ha = noeud(m, E.MaterialExpressionFrac, -1200, 2200); lier(hm, "", ha, "") # un tirage par pièce
    al = noeud(m, E.MaterialExpressionSubtract, -1050, 2200, const_b=.62); lier(ha, "", al, "A"); am = noeud(m, E.MaterialExpressionMultiply, -900, 2200, const_b=3.); lier(al, "", am, "A"); au = noeud(m, E.MaterialExpressionSaturate, -750, 2200); lier(am, "", au, ""); ch = noeud(m, E.MaterialExpressionConstant3Vector, -900, 2400, constant=E.LinearColor(1, .62, .30, 1)); ac = op(E.MaterialExpressionMultiply, ch, "", au, "", -600, 2200); fe = op(E.MaterialExpressionMultiply, ac, "", S_("Fenetres", 0, 2200), "", -450, 2200)
    lu = op(E.MaterialExpressionMultiply, base, "", S_("Lumiere", 0, 500), "", -300, 500); sortie(op(E.MaterialExpressionAdd, lu, "", fe, "", -100, 500), "", MP.MP_EMISSIVE_COLOR); return fini(m)
def images(): # feuillage et affiches : l'image donne la couleur, le feuillage la découpe
    f = neuf("M_Feuillage", two_sided=True, blend_mode=E.BlendMode.BLEND_MASKED, shading_model=E.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); c = noeud(f, E.MaterialExpressionTextureSample, -700, 0, texture=EAL.load_asset(f"{R}/Textures/T_feuillage")); v = noeud(f, E.MaterialExpressionVertexColor, -700, -250); k = noeud(f, E.MaterialExpressionMultiply, -400, 0); lier(c, "RGB", k, "A"); lier(v, "", k, "B"); g = noeud(f, E.MaterialExpressionMultiply, -250, 0, const_b=1.6); lier(k, "", g, "A"); sortie(g, "", MP.MP_BASE_COLOR); s = noeud(f, E.MaterialExpressionMultiply, -250, 200, const_b=.6); lier(k, "", s, "A"); sortie(s, "", MP.MP_SUBSURFACE_COLOR); sortie(c, "A", MP.MP_OPACITY_MASK); r = noeud(f, E.MaterialExpressionConstant, -400, 350, r=.75); sortie(r, "", MP.MP_ROUGHNESS); fini(f)
    a = neuf("M_Affiche", two_sided=True); c = noeud(a, E.MaterialExpressionTextureSample, -500, 0, texture=EAL.load_asset(f"{R}/Textures/T_affiches")); sortie(c, "RGB", MP.MP_BASE_COLOR); r = noeud(a, E.MaterialExpressionConstant, -400, 300, r=.5); sortie(r, "", MP.MP_ROUGHNESS); fini(a)
def nature(): # terrain : terre, herbe, sable selon la couleur des sommets (R sable, V herbe, B fond) ; eau
    m = neuf("M_Terrain"); v = noeud(m, E.MaterialExpressionVertexColor, -1300, -300); u = noeud(m, E.MaterialExpressionTextureCoordinate, -1700, 0, u_tiling=.22, v_tiling=.22); ec = {}
    for i, n in enumerate(("laterite", "herbe", "sable")):
        for k, s in (("C", E.MaterialSamplerType.SAMPLERTYPE_COLOR), ("N", E.MaterialSamplerType.SAMPLERTYPE_NORMAL)): e = noeud(m, E.MaterialExpressionTextureSample, -1300, i * 500 + (250 if k == "N" else 0), texture=EAL.load_asset(f"{R}/Textures/T_{n}_{k}"), sampler_type=s); lier(u, "", e, "UVs"); ec[n + k] = e
    for k, p in (("C", MP.MP_BASE_COLOR), ("N", MP.MP_NORMAL)):
        a = noeud(m, E.MaterialExpressionLinearInterpolate, -800, 300 if k == "N" else 0); lier(ec["laterite" + k], "RGB", a, "A"); lier(ec["herbe" + k], "RGB", a, "B"); lier(v, "G", a, "Alpha"); b = noeud(m, E.MaterialExpressionLinearInterpolate, -500, 300 if k == "N" else 0); lier(a, "", b, "A"); lier(ec["sable" + k], "RGB", b, "B"); lier(v, "R", b, "Alpha"); sortie(b, "", p)
    r = noeud(m, E.MaterialExpressionConstant, -500, 700, r=.95); sortie(r, "", MP.MP_ROUGHNESS); fini(m)
    w = neuf("M_Eau"); c = noeud(w, E.MaterialExpressionConstant3Vector, -400, 0, constant=E.LinearColor(.008, .05, .06, 1)); sortie(c, "", MP.MP_BASE_COLOR); r = noeud(w, E.MaterialExpressionConstant, -400, 150, r=.06); sortie(r, "", MP.MP_ROUGHNESS); somme = None # deux vagues qui se croisent
    for i, (vx, vy, t) in enumerate(((.012, .018, 90.), (-.02, .008, 37.))): q = noeud(w, E.MaterialExpressionTextureCoordinate, -1300, 300 + i * 300, u_tiling=t * 4 * LOIN / 4500, v_tiling=t * 4 * LOIN / 4500); p = noeud(w, E.MaterialExpressionPanner, -1100, 300 + i * 300, speed_x=vx, speed_y=vy); lier(q, "", p, "Coordinate"); e = noeud(w, E.MaterialExpressionTextureSample, -900, 300 + i * 300, texture=EAL.load_asset(f"{R}/Textures/T_sable_N"), sampler_type=E.MaterialSamplerType.SAMPLERTYPE_NORMAL); lier(p, "", e, "UVs"); s = e if somme is None else noeud(w, E.MaterialExpressionAdd, -600, 400); somme is not None and (lier(somme, "RGB", s, "A"), lier(e, "RGB", s, "B")); somme = s
    k = noeud(w, E.MaterialExpressionNormalize, -400, 400); lier(somme, "", k, "VectorInput"); sortie(k, "", MP.MP_NORMAL); fini(w)
def matieres():
    eclat = {"lumiere": H[5], "phare": H[4], "feu_stop": H[4] * .2, "feu_tricolore": 4000 if H[2] > 100 else 300}; M = mere(); images(); nature()
    for g, (tex, metre, rug, met, direct, lum, rel) in G.items():
        c = f"{R}/Matieres/MI_{g}"; i = EAL.load_asset(c) if EAL.does_asset_exist(c) else AT.create_asset("MI_" + g, R + "/Matieres", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, M)
        for n, v in dict(CarreauxParMetre=1 / metre, Rugosite=rug, Metal=met, CouleurDeLaTexture=direct, Lumiere=eclat.get(g, lum), Salete=SALE.get(g, 0), Flaques=FLAQUES.get(g, 0), Fenetres=H[6] if g in ("vitre", "vitrage") else 0, ForceRelief=rel, ForceTexture=1 if tex else 0, TeinteParExemplaire=1 if g in TEINTE else 0, UtiliserCouleurFixe=1 if g in FORCE else 0).items(): MEL.set_material_instance_scalar_parameter_value(i, n, v)
        if g in FORCE: MEL.set_material_instance_vector_parameter_value(i, "CouleurFixe", unreal.LinearColor(*FORCE[g], 1))
        if tex: MEL.set_material_instance_texture_parameter_value(i, "Couleur", EAL.load_asset(f"{R}/Textures/T_{tex}_C")); MEL.set_material_instance_texture_parameter_value(i, "Relief", EAL.load_asset(f"{R}/Textures/T_{tex}_N"))
        MEL.update_material_instance(i); EAL.save_loaded_asset(i)
    dire("matières :", len(G) + 5)
def matiere(nom): # nom de la matière du fichier -> celle d'Unreal
    nom = nom.split(".")[0]; c = {"feuillage": "M_Feuillage", "feuille": "MI_uni", "affiche": "M_Affiche", "terrain": "M_Terrain"}.get(nom, "MI_" + nom); return EAL.load_asset(f"{R}/Matieres/{c}") if EAL.does_asset_exist(f"{R}/Matieres/{c}") else EAL.load_asset(f"{R}/Matieres/MI_uni")
def cherche(dossier): # les maillages du dossier, où que l'importateur les ait rangés
    o = {}
    for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(dossier, recursive=True):
        n = str(a.asset_name); c = a.asset_class_path.asset_name if hasattr(a, "asset_class_path") else a.asset_class
        if str(c) == "StaticMesh": o[n] = str(a.package_name)
    return o
def maillages(noms, sous):
    d = f"{R}/{sous}"; la = cherche(d); manque = [n for n in noms if n not in la]; dire(sous, ":", len(noms), "dont", len(manque), "à importer")
    with unreal.ScopedSlowTask(len(manque) + len(noms), "Lomé : " + sous) as b:
        b.make_dialog(True)
        for i in range(0, len(manque), 8):
            if b.should_cancel(): raise SystemExit("arrêté")
            l = manque[i:i + 8]; b.enter_progress_frame(len(l), "Import " + l[0]); importer([os.path.join(SRC, sous.lower(), n + ".glb") for n in l], d)
        la = cherche(d); perdu = [n for n in noms if n not in la]; perdu and unreal.log_warning(f"LOMÉ  introuvables après l'import : {perdu[:10]}"); o = {}
        for n in noms:
            b.enter_progress_frame(1, "Matières " + n)
            if n not in la: continue
            me = EAL.load_asset(la[n]); o[n] = me
            if n in manque or "matieres" in MODE:
                for i, s in enumerate(me.get_editor_property("static_materials")): me.set_material(i, matiere(str(s.get_editor_property("imported_material_slot_name")) or str(s.get_editor_property("material_slot_name"))))
                na = me.get_editor_property("nanite_settings"); na.set_editor_property("enabled", n != "pays"); SME.set_nanite_settings(me, na, True) if hasattr(SME, "set_nanite_settings") else me.set_editor_property("nanite_settings", na)
                me.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); EAL.save_loaded_asset(me)
    return o
def verifier(o): # le fichier (x, y haut, z sud, mètres) doit arriver en (x, z, y haut) et en centimètres
    for n in ("immeuble_1", "maison_1", *o):
        if n in o and n in P["bornes"]:
            a, b = P["bornes"][n]; q = o[n].get_bounding_box(); vu = [q.min.x, q.min.y, q.min.z, q.max.x, q.max.y, q.max.z]; att = [a[0] * 100, a[2] * 100, a[1] * 100, b[0] * 100, b[2] * 100, b[1] * 100]; e = max(abs(u - v) for u, v in zip(vu, att)); dire("axes vérifiés sur", n, ": écart", round(e, 1), "cm")
            if e > 20: unreal.log_error(f"LOMÉ  repère inattendu pour {n} : reçu {[round(v) for v in vu]}, attendu {[round(v) for v in att]}. Rien n'est posé."); raise SystemExit("repère")
            return
def paquet(nom, me, T, D): # un acteur, un composant d'exemplaires
    a = ACT.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0)); a.set_actor_label(nom); s = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); r = s.k2_gather_subobject_data_for_instance(a)[0]; h, _ = s.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=r, new_class=unreal.InstancedStaticMeshComponent)); c = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    c.set_static_mesh(me); c.set_mobility(unreal.ComponentMobility.STATIC) if hasattr(c, "set_mobility") else None; c.set_editor_property("num_custom_data_floats", 4); c.add_instances(T, False, True)
    for i, q in enumerate(D): [c.set_custom_data_value(i, k, v, False) for k, v in enumerate(q)]
    a.set_folder_path("Lome/" + nom.split("_")[0]); return a
LOIN = 12000 # mètres : jusqu'où vont la mer et la terre autour de la carte
def pays(f): # la terre au-delà de la carte (nord, ouest, est) et la plage prolongée : sans elle la mer entoure la ville
    O, E_, N, S = -1781.5, 1740.7, -2047.5, 779.3 # bords du terrain exporté, rentrés de 3 m
    ouest = lambda x: 787 + .3 * (-817 - x); est = lambda x: -274 - .4 * (x - 1748) # la côte, là où elle sort de la carte
    def profil(d): # d : mètres vers le large -> hauteur, sable
        for (a, h, s), (b, i, t) in zip(R_, R_[1:]):
            if d <= b: k = max(0, (d - a) / (b - a)); return h + (i - h) * k, s + (t - s) * k
        return R_[-1][1:]
    R_ = ((-90, -.08, 0), (-60, -.08, 1), (0, -.35, 1), (35, -6, 1)); V = []; T = []
    def bande(X, haut, cote): # une colonne de points par abscisse, du nord vers le large
        for n, x in enumerate(X):
            i = len(V)
            for z in [haut] + [max(haut, cote(x) + r[0]) for r in R_]: V.append((x, *profil(z - cote(x)), z))
            if n: T.extend(t for k in range(4) for t in ((i - 5 + k, i - 4 + k, i + 1 + k), (i - 5 + k, i + 1 + k, i + k)))
    bande([-LOIN, -6000, -3000, O], -LOIN, ouest); bande([O + (-690 - O) * k / 24 for k in range(25)], S, ouest); bande([E_, 3000, 6000, LOIN], -LOIN, est)
    i = len(V); V.extend((x, -.08, 0, z) for x, z in ((O, -LOIN), (O, N), (E_, N), (E_, -LOIN))); T.extend(((i, i + 1, i + 2), (i, i + 2, i + 3)))
    aire = lambda t: (V[t[1]][0] - V[t[0]][0]) * (V[t[2]][3] - V[t[0]][3]) - (V[t[1]][3] - V[t[0]][3]) * (V[t[2]][0] - V[t[0]][0]); T = [t for t in T if abs(aire(t)) > .01]
    D = (b"".join(struct.pack("<3f", x, h, z) for x, h, s, z in V), struct.pack("<3f", 0, 1, 0) * len(V), b"".join(struct.pack("<2f", x, z) for x, h, s, z in V), b"".join(struct.pack("<4f", s, 0, 0, 1) for x, h, s, z in V), b"".join(struct.pack("<3I", *t) for t in T)); B = b"".join(D)
    p = [v[:2] + v[3:] for v in V]; A = [dict(bufferView=k, componentType=5126, count=len(V), type=t) for k, t in enumerate(("VEC3", "VEC3", "VEC2", "VEC4"))] + [dict(bufferView=4, componentType=5125, count=3 * len(T), type="SCALAR")]; A[0].update(min=[min(c) for c in zip(*p)], max=[max(c) for c in zip(*p)])
    j = json.dumps(dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name="pays")], materials=[dict(name="terrain")], meshes=[dict(name="pays", primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2, COLOR_0=3), indices=4, material=0)])], accessors=A, bufferViews=[dict(buffer=0, byteOffset=sum(map(len, D[:k])), byteLength=len(d)) for k, d in enumerate(D)], buffers=[dict(byteLength=len(B))])).encode(); j += b" " * (-len(j) % 4)
    with open(f, "wb") as o: o.write(struct.pack("<5I", 0x46546C67, 2, 28 + len(j) + len(B), len(j), 0x4E4F534A) + j + struct.pack("<2I", len(B), 0x004E4942) + B)
def monter():
    c = R + "/Carte_Lome"; dep = P["depart"]; pres = (lambda x, z: math.hypot(x - dep[0], z - dep[1]) < 400) if "quartier" in MODE else (lambda x, z: True); sol = {n: q for n, q in P["sol"].items() if pres(*q) or math.hypot(q[0] - dep[0], q[1] - dep[1]) < 600 and "quartier" in MODE}; D = {m: [q for q in l if pres(q[0], q[2])] for m, l in P["modeles"].items()}; D = {m: l for m, l in D.items() if l}
    me = maillages(sorted(D), "Modeles"); verifier(me); pays(os.path.join(SRC, "sol", "pays.glb")); sol["pays"] = (0, 0); ds = maillages(sorted(sol), "Sol")
    if EAL.does_asset_exist(c): NIV.load_level(c); [ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if str(a.get_folder_path()).startswith("Lome") or str(a.get_folder_path()).startswith("Ciel")]
    else: NIV.new_level(c)
    for n, q in sol.items():
        if n in ds: a = ACT.spawn_actor_from_object(ds[n], unreal.Vector(q[0] * 100, q[1] * 100, 0)); a.set_actor_label(n); a.set_folder_path("Lome/Sol")
    with unreal.ScopedSlowTask(len(D), "Lomé : la ville") as b:
        b.make_dialog(True); nb = 0
        for m, l in D.items():
            b.enter_progress_frame(1, m)
            if m not in me: continue
            cases = {}
            for q in l: cases.setdefault((int(q[0] // 512), int(q[2] // 512)), []).append(q)
            for (i, j), v in cases.items(): nb += len(v); paquet(f"{m}_{i}_{j}", me[m], [unreal.Transform(unreal.Vector(q[0] * 100, q[2] * 100, q[1] * 100), unreal.Rotator(roll=0, pitch=0, yaw=-math.degrees(q[3])), unreal.Vector(q[4], q[6], q[5])) for q in v], [q[7:11] for q in v])
    dire("exemplaires posés :", nb); ciel(dep); NIV.save_current_level()
def pose(classe, nom, x=0, y=0, z=0, rot=None): a = ACT.spawn_actor_from_class(classe, unreal.Vector(x * 100, y * 100, z * 100), rot or unreal.Rotator(0, 0, 0)); a.set_actor_label(nom); a.set_folder_path("Ciel"); return a
def lampes(): # un projecteur sous chaque lampadaire, éteint au loin
    dalles = {str(a.get_actor_label()) for a in ACT.get_all_level_actors()}; nb = 0
    for m, tetes in (("lampe", [(0, 7.8, 1.9)]), ("lampe_double", [(-2.4, 8.6, 0), (2.4, 8.6, 0)])):
        for q in P["modeles"].get(m, []):
            if f"sol_{int(q[0] // 256) + 20}_{int(q[2] // 256) + 20}" not in dalles: continue
            for x, y, z in tetes:
                co, si = math.cos(q[3]), math.sin(q[3]); a = pose(unreal.SpotLight, "Lampe", q[0] + x * co + z * si, q[2] - x * si + z * co, q[1] + y, unreal.Rotator(roll=0, pitch=-90, yaw=0)); a.set_folder_path("Ciel/Lampes"); c = a.get_component_by_class(unreal.SpotLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE); nb += 1
                for k, v in dict(intensity_units=unreal.LightUnits.LUMENS, intensity=9000., attenuation_radius=2400., outer_cone_angle=72., inner_cone_angle=35., use_temperature=True, temperature=3100., cast_shadows=False, max_draw_distance=26000., max_distance_fade_range=6000., volumetric_scattering_intensity=.6).items(): c.set_editor_property(k, v)
    dire("lampadaires allumés :", nb)
try: LUM = {"120": 1., "200": .5}.get(open(os.path.join(os.path.dirname(SRC), "Saved", "lome_fluide.txt")).read().strip(), 2.) # choix fait avec fluide.py
except OSError: LUM = 2.
def ciel(dep): # soleil selon l'heure, atmosphère, nuages, brume, Lumen au mieux
    s = pose(unreal.DirectionalLight, "Soleil", rot=unreal.Rotator(roll=0, pitch=-H[0], yaw=H[1])); c = s.get_component_by_class(unreal.DirectionalLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE)
    for k, v in dict(intensity=float(H[2]), use_temperature=True, temperature=7800. if HEURE == "nuit" else 5600., atmosphere_sun_light=True, light_source_angle=.55, cast_cloud_shadows=True, volumetric_scattering_intensity=1.).items(): c.set_editor_property(k, v)
    pose(unreal.SkyAtmosphere, "Atmosphere"); pose(unreal.VolumetricCloud, "Nuages"); k = pose(unreal.SkyLight, "Lumière du ciel").get_component_by_class(unreal.SkyLightComponent); k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_editor_property("real_time_capture", True)
    f = pose(unreal.ExponentialHeightFog, "Brume").get_component_by_class(unreal.ExponentialHeightFogComponent)
    for n, v in (("fog_density", .006), ("fog_height_falloff", .12), ("enable_volumetric_fog", True), ("volumetric_fog", True)):
        try: f.set_editor_property(n, v)
        except Exception: pass # le nom a changé selon la version d'Unreal
    v = pose(unreal.PostProcessVolume, "Image"); v.set_editor_property("unbound", True); q = v.get_editor_property("settings")
    for n, x in dict(auto_exposure_bias=H[7], auto_exposure_min_brightness=1., auto_exposure_max_brightness=15., local_exposure_highlight_contrast_scale=.8, local_exposure_shadow_contrast_scale=.8, film_grain_intensity=.08, lumen_scene_lighting_quality=LUM, lumen_final_gather_quality=LUM, lumen_reflection_quality=LUM, bloom_intensity=.5, motion_blur_amount=.3, vignette_intensity=.25, ambient_occlusion_intensity=.6).items():
        try: q.set_editor_property("override_" + n, True); q.set_editor_property(n, x)
        except Exception as e: unreal.log_warning(f"LOMÉ  réglage absent ici : {n}")
    v.set_editor_property("settings", q); e = ACT.spawn_actor_from_object(EAL.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, -45)); e.set_actor_scale3d(unreal.Vector(LOIN * 2, LOIN * 2, 1)); e.static_mesh_component.set_material(0, EAL.load_asset(f"{R}/Matieres/M_Eau")); e.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); e.set_actor_label("Mer"); e.set_folder_path("Ciel"); H[3] and lampes()
    pose(unreal.PlayerStart, "Départ", dep[0], dep[1], 2.5, unreal.Rotator(roll=0, pitch=0, yaw=-math.degrees(dep[2]) - 90)); unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(dep[0] * 100, dep[1] * 100, 600), unreal.Rotator(roll=0, pitch=-8, yaw=-math.degrees(dep[2]) - 90))
if "image" in MODE: matieres(); NIV.load_level(R + "/Carte_Lome"); [ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if str(a.get_folder_path()).startswith("Ciel")]; ciel(P["depart"]); NIV.save_current_level()
else:
    if "monter" not in MODE: textures(); matieres()
    monter()
dire("TERMINÉ (" + HEURE + "). Appuie sur Jouer (Alt+P).")
