# Met une voiture de Lomé dans la rue et la rend conduisible :   py voiture.py        (Jetour T2)      py voiture.py agou
# La physique vient du modèle « Vehicle » d'Unreal (Ajouter > Ajouter une fonctionnalité ou un pack de contenu > Vehicle) ; on l'habille avec notre caisse et nos roues.
import unreal, json, os, sys, math
SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Sources"); R = "/Game/Lome"; NOM = sys.argv[1] if len(sys.argv) > 1 else "t2"
EAL = unreal.EditorAssetLibrary; ACT = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); NIV = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); P = json.load(open(os.path.join(SRC, "placements.json"), encoding="utf-8")); F = json.load(open(os.path.join(SRC, "voitures", "voitures.json")))
dire = lambda *a: unreal.log("LOMÉ  " + " ".join(map(str, a)))
def stop(t): unreal.EditorDialog.show_message("Lomé Driving", t, unreal.AppMsgType.OK); unreal.log_error("LOMÉ  " + t); raise SystemExit
def cherche(): # véhicules Chaos et modes de jeu du projet
    V, J = [], []
    for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path("/Game", recursive=True):
        c, p = str(a.asset_class_path.asset_name), str(a.package_name)
        if c != "Blueprint" or p.startswith(R): continue
        k = EAL.load_blueprint_class(p); d = unreal.get_default_object(k) if k else None
        if isinstance(d, unreal.GameModeBase): J.append((p, k, d))
        elif isinstance(d, unreal.Pawn) and d.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent): V.append((p, k, d))
    return V, J
def importer(n):
    d = f"{R}/Voitures"; la = lambda: [str(a.package_name) for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(d, recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh" and str(a.asset_name) == n]
    if not la(): t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, "voitures", n + ".glb"); t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = True; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    l = la(); return EAL.load_asset(l[0]) if l else stop(f"{n}.glb ne s'est pas importé.")
def piece(a, mesh, nom, me, os_, pos, ech): # un maillage accroché à un os du véhicule
    s = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); B = unreal.SubobjectDataBlueprintFunctionLibrary; h, _ = s.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=s.k2_gather_subobject_data_for_instance(a)[0], new_class=unreal.StaticMeshComponent)); c = B.get_object(B.get_data(h)); A = unreal.AttachmentRule
    c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(me); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.attach_to_component(mesh, os_, A.KEEP_RELATIVE, A.KEEP_RELATIVE, A.KEEP_RELATIVE, False); c.set_relative_location_and_rotation(pos, unreal.Rotator(0, 0, 0), False, False); c.set_relative_scale3d(ech); return c
if NOM not in F: stop("Voitures possibles : " + ", ".join(F))
if not hasattr(unreal, "ChaosWheeledVehicleMovementComponent"): stop("Active le plugin « Chaos Vehicles » (Modifier > Plugins), redémarre Unreal, puis relance.")
V, J = cherche(); dire("véhicules :", [v[0] for v in V], "modes de jeu :", [j[0] for j in J])
if not V: stop("Il manque le modèle Vehicle : Tiroir de contenu > Ajouter > Ajouter une fonctionnalité ou un pack de contenu > Vehicle. Puis relance « py voiture.py ».")
V.sort(key=lambda v: (not v[2].get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent).get_editor_property("wheel_setups"), "ffroad" in v[0], "ase" in v[0].split("/")[-1], "ports" not in v[0])); J.sort(key=lambda j: (not any(j[2].get_editor_property("default_pawn_class") == v[1] for v in V), "ffroad" in j[0], "rial" in j[0], "ehicle" not in j[0]))
if not NIV.load_level(R + "/Carte_Lome"): stop("La carte n'existe pas encore : lance d'abord « py construire.py quartier ».")
for a in ACT.get_all_level_actors():
    if str(a.get_folder_path()) == "Voiture": ACT.destroy_actor(a)
d = P["depart"]; yaw = -math.degrees(d[2]) - 90; a = ACT.spawn_actor_from_class(V[0][1], unreal.Vector(d[0] * 100, d[1] * 100, 60), unreal.Rotator(roll=0, pitch=0, yaw=yaw)); a.set_actor_label("Ma voiture"); a.set_folder_path("Voiture"); a.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.PLAYER0)
if J: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", J[0][1])
mesh = a.get_component_by_class(unreal.SkeletalMeshComponent); mv = a.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent); X = mesh.get_world_transform(); W = []
for s in mv.get_editor_property("wheel_setups"):
    b = s.get_editor_property("bone_name"); q = X.inverse_transform_location(mesh.get_socket_location(b)); k = s.get_editor_property("wheel_class"); W.append((b, q, unreal.get_default_object(k).get_editor_property("wheel_radius") if k else 35.))
dire("roues :", [(str(b), round(q.x), round(q.y), round(q.z), r) for b, q, r in W])
if len(W) == 4:
    f = F[NOM]; av, ar = [w for w in W if w[1].x > 0], [w for w in W if w[1].x <= 0]; moy = lambda l: sum(l) / max(1, len(l)); emp = moy([w[1].x for w in av]) - moy([w[1].x for w in ar]); voie = 2 * moy([abs(w[1].y) for w in W]); ray = moy([w[2] for w in W]); q = f["roues"]; x1, x0 = moy([w[0] for w in q if w[0] > 0]), moy([w[0] for w in q if w[0] <= 0])
    sx, sy = emp / ((x1 - x0) * 100), voie / (2 * moy([abs(w[1]) for w in q]) * 100); sz = (sx + sy) / 2; dire("échelles de la caisse :", round(sx, 3), round(sy, 3), round(sz, 3))
    for c in a.get_components_by_class(unreal.MeshComponent): c.set_visibility(False, False)
    mesh.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES); sol = moy([w[1].z for w in W]) - ray
    piece(a, mesh, "Caisse", importer(NOM + "_caisse"), "None", unreal.Vector(moy([w[1].x for w in W]) - (x1 + x0) / 2 * 100 * sx, 0, sol), unreal.Vector(sx, sy, sz)); e = ray / (f["rayon"] * 100)
    for b, q, _ in W: piece(a, mesh, "Roue", importer(NOM + ("_roue_g" if q.y < 0 else "_roue_d")), b, unreal.Vector(0, 0, 0), unreal.Vector(e, e, e))
else: unreal.log_warning("LOMÉ  ce véhicule n'a pas 4 roues lisibles : il garde son apparence d'origine.")
NIV.save_current_level(); dire("TERMINÉ. Appuie sur Jouer (Alt+P) : tu conduis.")
