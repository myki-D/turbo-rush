# Met la vie dans Lomé (circulation, compteur, mini-carte, courses de taxi) :   py vie.py      ou   py vie.py 70   (nombre de véhicules)
# La première fois, il active le code C++ du projet : fermer Unreal, rouvrir, répondre Oui, puis relancer.
import unreal, json, os, sys
PRJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.get_project_file_path()); SRC = os.path.join(os.path.dirname(PRJ), "Sources"); R = "/Game/Lome"; NB = next((int(a) for a in sys.argv[1:] if a.isdigit()), 45)
def dit(t, erreur=False): (unreal.log_error if erreur else unreal.log)("LOMÉ  " + t); unreal.EditorDialog.show_message("Lomé Driving", t, unreal.AppMsgType.OK)
# modèle : km/h, masse, part, repeinte
M = {"taxi": (45, 1250, 7, 0), "moto": (48, 210, 9, 1), "bus": (38, 8000, 1, 0), "camion": (36, 9000, 1, 1), "kara": (50, 1400, 2, 1), "agou": (55, 1500, 2, 1), "fazao": (52, 1400, 2, 1), "oti": (50, 1300, 2, 1), "keran": (50, 1300, 2, 1), "harmattan": (55, 1500, 1, 1), "t1": (50, 1600, 1, 1), "x50": (50, 1400, 2, 1), "x70": (50, 1550, 2, 1), "x70plus": (50, 1600, 1, 1), "x90plus": (50, 1750, 1, 1), "dashing": (52, 1550, 1, 1)}
def importer(n):
    d = R + "/Voitures"; la = lambda: [str(a.package_name) for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(d, recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh" and str(a.asset_name) == n]
    if not la(): t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, "voitures", n + ".glb"); t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = True; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    l = la(); return unreal.EditorAssetLibrary.load_asset(l[0]) if l else None
def poser():
    F = json.load(open(os.path.join(SRC, "voitures", "voitures.json"))); ACT = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); NIV = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); NIV.load_level(R + "/Carte_Lome"); L = []
    with unreal.ScopedSlowTask(len(M), "Lomé : véhicules") as b:
        b.make_dialog(True)
        for n, (v, kg, part, peint) in M.items():
            b.enter_progress_frame(1, n); me = [importer(n + s) for s in ("_caisse", "_roue_g", "_roue_d")] if n in F else [None]
            if None in me: unreal.log_warning(f"LOMÉ  véhicule laissé : {n}"); continue
            q = unreal.LomeModele()
            for k, x in dict(nom=n, caisse=me[0], roue_gauche=me[1], roue_droite=me[2], roues=[unreal.Vector(*(c * 100 for c in r)) for r in F[n]["roues"]], rayon=F[n]["rayon"] * 100, vitesse=float(v), masse=float(kg), part=part, repeindre=bool(peint)).items(): q.set_editor_property(k, x)
            L.append(q)
    [ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if isinstance(a, unreal.LomeMonde)]; a = ACT.spawn_actor_from_class(unreal.LomeMonde, unreal.Vector(0, 0, 0)); a.set_actor_label("Vie de Lomé"); a.set_folder_path("Vie"); a.set_editor_property("modeles", L); a.set_editor_property("nombre", NB); NIV.save_current_level(); dit(f"C'est prêt : {len(L)} modèles, {NB} véhicules autour de toi. Appuie sur Jouer (Alt+P).")
if hasattr(unreal, "LomeMonde"): poser()
else:
    p = json.load(open(PRJ, encoding="utf-8-sig"))
    if not any(m.get("Name") == "LomeDriving" for m in p.get("Modules", [])): p["Modules"] = p.get("Modules", []) + [{"Name": "LomeDriving", "Type": "Runtime", "LoadingPhase": "Default"}]; json.dump(p, open(PRJ, "w", encoding="utf-8"), indent="\t", ensure_ascii=False)
    dit("Le code C++ est activé. Ferme Unreal, rouvre LomeDriving.uproject et réponds Oui pour compiler. Ensuite, relance « py vie.py ».")
