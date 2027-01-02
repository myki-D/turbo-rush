# Nombre d'images par seconde visé. Dans la barre Cmd :   py fluide.py 120      (conseillé avec une RTX)
#                                                         py fluide.py 200      (le plus rapide : lumière et ombres simplifiées)
#                                                         py fluide.py beau     (image au maximum, comme avant)
# Le choix est gardé : init_unreal.py le remet à chaque ouverture du projet.
import unreal, os, sys
GARDE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Saved", "lome_fluide.txt")
# réglage d'Unreal : (beau, 120, 200)
R = {"sg.ViewDistanceQuality": (3, 3, 2), "sg.ShadowQuality": (3, 2, 1), "sg.GlobalIlluminationQuality": (3, 2, 1), "sg.ReflectionQuality": (3, 2, 1), "sg.PostProcessQuality": (3, 2, 1), "sg.TextureQuality": (3, 3, 3), "sg.EffectsQuality": (3, 2, 1), "sg.FoliageQuality": (3, 2, 2), "sg.ShadingQuality": (3, 2, 2),
     "r.AntiAliasingMethod": (4, 4, 4), "r.Editor.Viewport.OverridePIEScreenPercentage": (0, 0, 0), "r.ScreenPercentage": (100, 67, 50), "r.TSR.History.ScreenPercentage": (200, 100, 100), "r.Tonemapper.Sharpen": (0, .4, .6), # image calculée plus petite, puis agrandie
     "r.Lumen.HardwareRayTracing": (1, 0, 0), "r.Lumen.TraceMeshSDFs": (1, 0, 0), "r.DynamicGlobalIlluminationMethod": (1, 1, 2), "r.ReflectionMethod": (1, 1, 2), # lumière : Lumen, puis version simple
     "r.Shadow.Virtual.SMRT.RayCountDirectional": (8, 4, 2), "r.Shadow.Virtual.SMRT.SamplesPerRayDirectional": (4, 2, 2), "r.Nanite.MaxPixelsPerEdge": (1, 1, 2), "r.VolumetricFog": (1, 1, 0), "r.DepthOfFieldQuality": (2, 0, 0),
     "r.VSync": (0, 0, 0), "r.VSyncEditor": (0, 0, 0), "t.MaxFPS": (0, 0, 0)}
RANG = {"beau": 0, "120": 1, "200": 2}; LUMEN = (2., 1., .5); SL = unreal.SystemLibrary
def lu():
    try: m = open(GARDE).read().strip()
    except OSError: return None
    return m if m in RANG else None
def dlss():
    try: return unreal.PluginBlueprintLibrary.is_plugin_mounted("DLSS")
    except Exception: return False
def appliquer(mode):
    k = RANG[mode]; L = [(n, v[k]) for n, v in R.items()] + ([("r.NGX.DLSS.Enable", int(k > 0))] if dlss() else [])
    for n, v in L: SL.execute_console_command(None, f"{n} {v}")
    non = [n for n, v in L if abs(SL.get_console_variable_float_value(n) - v) > .01]; non and unreal.log_warning("LOMÉ  réglages non pris ici : " + ", ".join(non)); return len(L) - len(non), len(L)
def volume(mode): # la lumière indirecte de la carte ouverte
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not isinstance(a, unreal.PostProcessVolume): continue
        q = a.get_editor_property("settings")
        for n in ("lumen_scene_lighting_quality", "lumen_final_gather_quality", "lumen_reflection_quality"): q.set_editor_property("override_" + n, True); q.set_editor_property(n, LUMEN[RANG[mode]])
        a.set_editor_property("settings", q); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
if __name__ == "__main__":
    m = next((a for a in sys.argv[1:] if a in RANG), "120"); os.makedirs(os.path.dirname(GARDE), exist_ok=True); open(GARDE, "w").write(m); n, t = appliquer(m); volume(m)
    unreal.log(f"LOMÉ  réglage « {m} » : {n} sur {t} pris, DLSS {'actif' if dlss() and m != 'beau' else 'absent ou éteint'}. Pour voir les images par seconde : stat fps")
