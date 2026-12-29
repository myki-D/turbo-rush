class_name Quartier extends Node3D
## Un quartier : le sol et ses routes, les bâtiments, les plantes, les tremplins.
## Les bâtiments et les plantes sont des nœuds normaux : on peut les déplacer dans l'éditeur Godot.
@export var nom := ""
@export_file var carte := ""
@export var taille := Vector2i.ZERO
@export var origine := Vector2.ZERO
@export var resolution := 0.5
@export var depart := Vector3.ZERO
@export var angle_depart := 0.0
@export var longueur := 0.0

const TEINTES := ["#f3e3c3", "#e9c9a0", "#cfe0d8", "#f0cfbf", "#ece8dc", "#c9dbe8", "#f2e2a2", "#e2a98a", "#f7f4ec", "#d8c3a5"]
var pixels: Image
var circuit := PackedVector2Array()
var rues: Array = []
var _visibles: Array[MeshInstance3D] = []

func _ready() -> void:
	_sol()
	_decor()
	for t: Marker3D in $Tremplins.get_children(): _tremplin(t)
	_limites()
	_collines()

func _sol() -> void:
	var brut := FileAccess.get_file_as_bytes(carte).decompress(taille.x * taille.y * 8, FileAccess.COMPRESSION_DEFLATE)
	pixels = Image.create_from_data(taille.x, taille.y, false, Image.FORMAT_RGBAH, brut)
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(carte.replace(".bin", ".json")))
	for p in d.circuit: circuit.append(Vector2(p[0], p[1]))
	rues = d.rues
	var mat := Matieres.shader("sol")
	mat.set_shader_parameter("carte", ImageTexture.create_from_image(pixels))
	mat.set_shader_parameter("origine", origine)
	mat.set_shader_parameter("etendue", Vector2(taille) * resolution)
	mat.set_shader_parameter("longueur", longueur)
	var plan := PlaneMesh.new()
	plan.size = Vector2(6000, 6000); plan.subdivide_width = 24; plan.subdivide_depth = 24; plan.material = mat
	var mi := MeshInstance3D.new()
	mi.name = "Sol"; mi.mesh = plan; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var corps := StaticBody3D.new(); corps.name = "SolCorps"; corps.collision_layer = 1
	var f := CollisionShape3D.new(); f.shape = WorldBoundaryShape3D.new()
	corps.add_child(f); add_child(corps)

func _decor() -> void:
	var table := {}
	for n in ["uni", "mur", "feuille", "vitre", "tole", "masse"]: table[n] = Matieres.shader(n)
	var corps := StaticBody3D.new(); corps.name = "Obstacles"; corps.collision_layer = 2
	add_child(corps)
	var fiches: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/kit.json"))
	var formes := {}
	for groupe: Node3D in [$Batiments, $Plantes]:
		var plante := groupe.name == &"Plantes"
		for n: Node3D in groupe.get_children():
			Matieres.habiller(n, table)
			var modele := n.scene_file_path.get_file().get_basename()
			var famille := modele.get_slice("_", 0)
			var h := hash(n.name)
			var teinte := Color(TEINTES[h % TEINTES.size()])
			if plante:
				var v := 0.86 + (h % 97) / 97.0 * 0.26
				teinte = Color(v, v, v)
			for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
				mi.set_instance_shader_parameter("teinte", teinte)
				mi.visibility_range_end_margin = 20.0
				mi.set_meta("portee", 420.0 if plante else 1400.0)
				_visibles.append(mi)
				mi.lod_bias = 1.6 if plante else 1.0
			if famille == "buisson": continue
			if not formes.has(modele):
				var e: Array = fiches.get(modele, [2, 2, 3])
				if plante:
					var c := CylinderShape3D.new()
					c.radius = 0.16 if famille == "lampadaire" else 0.34; c.height = 6.0
					formes[modele] = [c, 3.0]
				else:
					var b := BoxShape3D.new()
					b.size = Vector3(e[0] * 0.97, e[2], e[1] * 0.97)
					formes[modele] = [b, e[2] / 2.0]
			var s := CollisionShape3D.new()
			s.shape = formes[modele][0]
			s.transform = Transform3D(Basis(Vector3.UP, n.rotation.y), n.position + Vector3.UP * formes[modele][1])
			corps.add_child(s)

func _tremplin(t: Marker3D) -> void:
	const L := 9.0; const H := 1.7; const W := 7.0
	var p := PackedVector3Array([Vector3(-W / 2, 0, L / 2), Vector3(W / 2, 0, L / 2), Vector3(-W / 2, 0, -L / 2), Vector3(W / 2, 0, -L / 2), Vector3(-W / 2, H, -L / 2), Vector3(W / 2, H, -L / 2)])
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for f in [[0, 4, 5], [0, 5, 1], [2, 3, 5], [2, 5, 4], [0, 2, 4], [1, 5, 3]]:
		for i: int in f: st.set_uv(Vector2(p[i].x, -p[i].z)); st.add_vertex(p[i])
	st.generate_normals()
	var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/tremplin.gdshader")
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = mat
	var c := StaticBody3D.new(); c.collision_layer = 1
	var s := CollisionShape3D.new(); var forme := ConvexPolygonShape3D.new()
	forme.points = p; s.shape = forme; c.add_child(s); t.add_child(mi); t.add_child(c)

func _limites() -> void:
	var a := origine + Vector2(4, 4); var b := origine + Vector2(taille) * resolution - Vector2(4, 4)
	var corps := StaticBody3D.new(); corps.name = "Limites"; corps.collision_layer = 2; add_child(corps)
	var beton := Matieres.couleur(Color("#b9b2a6"), 0.9)
	for q in [[(a.x + b.x) / 2, a.y, b.x - a.x, 0.4], [(a.x + b.x) / 2, b.y, b.x - a.x, 0.4], [a.x, (a.y + b.y) / 2, 0.4, b.y - a.y], [b.x, (a.y + b.y) / 2, 0.4, b.y - a.y]]:
		var s := CollisionShape3D.new(); var f := BoxShape3D.new()
		f.size = Vector3(q[2], 30, q[3]); s.shape = f; s.position = Vector3(q[0], 15, q[1]); corps.add_child(s)
		var mi := MeshInstance3D.new(); var m := BoxMesh.new()
		m.size = Vector3(q[2], 2.2, q[3]); m.material = beton; mi.mesh = m; mi.position = Vector3(q[0], 1.1, q[1]); add_child(mi)

func _collines() -> void:
	var g := FastNoiseLite.new(); g.seed = 5; g.frequency = 0.0016
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	const N := 96; const R := [900.0, 1250.0, 1700.0, 2500.0]
	var pt := func(i: int, k: int) -> Vector3:
		var an := TAU * (i % N) / N; var r: float = R[k]
		var q := Vector3(cos(an) * r, 0, sin(an) * r)
		q.y = [-2.0, 40.0, 170.0, 60.0][k] * (0.55 + 0.9 * absf(g.get_noise_2d(q.x, q.z) * 1.7))
		return q
	for k in 3:
		for i in N:
			for q in [pt.call(i, k), pt.call(i + 1, k), pt.call(i, k + 1), pt.call(i + 1, k), pt.call(i + 1, k + 1), pt.call(i, k + 1)]: st.set_smooth_group(0); st.add_vertex(q)
	st.index(); st.generate_normals()
	var mi := MeshInstance3D.new(); mi.name = "Collines"; mi.mesh = st.commit(); mi.material_override = Matieres.couleur(Color("#6f7d52"), 1.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)

## Carte sous un point : x écart au circuit, y distance le long, z distance au bord de la rue, w écart au milieu de la rue.
func lire(p: Vector3) -> Vector4:
	var q := ((Vector2(p.x, p.z) - origine) / resolution).floor()
	if q.x < 0 or q.y < 0 or q.x >= taille.x or q.y >= taille.y: return Vector4(99, 0, 99, 99)
	var c := pixels.get_pixel(int(q.x), int(q.y))
	return Vector4(c.r, c.g, c.b, c.a)

func sur_route(p: Vector3) -> bool:
	var c := lire(p)
	return absf(c.x) < 13.6 or c.z < 0.0

## Point de route le plus proche, avec sa direction.
func retour(p: Vector3, cap: Vector3) -> Transform3D:
	var q := Vector2(p.x, p.z); var mieux := INF; var ou := q; var dir := Vector2.UP
	for i in circuit.size():
		var a := circuit[i]; var b := circuit[(i + 1) % circuit.size()]; var c := Geometry2D.get_closest_point_to_segment(q, a, b); var d := q.distance_to(c)
		if d < mieux: mieux = d; ou = c; dir = (b - a).normalized()
	for r in rues:
		var a := Vector2(r[0], r[1]); var b := Vector2(r[2], r[3]); var c := Geometry2D.get_closest_point_to_segment(q, a, b); var d := q.distance_to(c)
		if d < mieux: mieux = d; ou = c; dir = (b - a).normalized()
	if dir.dot(Vector2(cap.x, cap.z)) < 0: dir = -dir
	return Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.y)), Vector3(ou.x, 0.05, ou.y))

## Distance d'affichage du décor, selon la qualité d'image.
func portee(k: float) -> void:
	for mi in _visibles: mi.visibility_range_end = mi.get_meta("portee") * k
