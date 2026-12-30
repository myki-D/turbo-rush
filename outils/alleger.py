# Allège les voitures pour tenir 60 images par seconde : pneus et pièces cachées simplifiés, et une silhouette « Ombre » de peu de faces pour l'ombre portée.
# Usage : python outils/alleger.py <entrée.glb> <sortie.glb>
import bpy, sys
src, dst = sys.argv[-2:]
TAUX = {"pneu": .20, "plastique": .38, "noir": .40, "jante": .70, "laque": .60, "optique": .55, "chrome": .55, "feu_blanc": .55, "peinture": .80}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); n0 = n1 = 0
def tri(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def seul(*L):
    bpy.ops.object.select_all(action="DESELECT")
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
def reduire(o, t): seul(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = t; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d")
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    n0 += tri(o); nom = o.name; caisse = not nom.startswith("Roue"); seul(o)
    if caisse:
        omb = o.copy(); omb.data = o.data.copy(); bpy.context.collection.objects.link(omb); seul(omb); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.03); bpy.ops.object.mode_set(mode="OBJECT"); reduire(omb, min(1, 1400 / max(1, tri(omb))))
        omb.data.materials.clear(); omb.name = "Ombre"; n1 += tri(omb); seul(o)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="MATERIAL"); bpy.ops.object.mode_set(mode="OBJECT"); P = list(bpy.context.selected_objects)
    for p in P:
        k = p.data.materials[0].name.split(".")[0] if p.data.materials else ""; r = TAUX.get(k, 1); n = tri(p)
        if r < 1 and n > 300:
            seul(p); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.object.mode_set(mode="OBJECT"); reduire(p, r)
    base = o if o in P else P[0]; seul(base, *[p for p in P if p != base]); bpy.ops.object.join(); base.name = nom; n1 += tri(base)
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_normals=True, export_yup=True, export_apply=False)
print(src.split("/")[-1], n0, "->", n1)
