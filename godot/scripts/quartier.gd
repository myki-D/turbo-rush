class_name Quartier extends Node3D
## La ville : le sol et ses routes, les bâtiments, les plantes et le mobilier, regroupés par carrés pour rester fluide.
## Tout vient de donnees/lome.json et donnees/lome.bin, écrits par outils/ville_lome.py d'après le plan de Lomé.
const CARRE := 300.0
const TEINTES := ["#f3e3c3", "#e9c9a0", "#d6e0d4", "#f0cfbf", "#ece8dc", "#cfdce4", "#efe0ac", "#dda68a", "#f7f4ec", "#d8c3a5", "#e8d5c0", "#c9b795"]
const LOINTAINS := ["tour_bceao", "tour_cedeao", "banque_lames", "aerogare", "lions", "colombe", "grue", "avion", "immeuble_3", "immeuble_2"]
var nom := "Lomé"
var taille := Vector2i.ZERO
var origine := Vector2.ZERO
var etendue := Vector2.ONE
var resolution := 1.0
var depart := Vector3.ZERO
var angle_depart := 0.0
var longueur := 0.0
var pixels: Image
var zones: Image
var circuit := PackedVector2Array()
var noeuds: Array = []
var troncons: Array = []
var objets: Array = []
var lieux := {}
var lampes := PackedVector3Array()
var fiches := {}
var _visibles: Array[MultiMeshInstance3D] = []
var _formes: Array[Shape3D] = []
var _corps: Array[RID] = []
var _pas_zone := 2.5

func _ready() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/lome.json")); fiches = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/lieux.json"))
	taille = Vector2i(int(d.taille[0]), int(d.taille[1])); origine = Vector2(d.origine[0], d.origine[1]); etendue = Vector2(d.etendue[0], d.etendue[1]); resolution = d.resolution; depart = Vector3(d.depart[0], 0, d.depart[1]); angle_depart = d.depart[2]; _pas_zone = d.zones; noeuds = d.noeuds; objets = d.objets; lieux = d.lieux
	for t: Dictionary in d.troncons:
		var p := PackedVector2Array(); for q: Array in t.p: p.append(Vector2(q[0], q[1]))
		troncons.append({a = int(t.a), b = int(t.b), t = int(t.t), l = float(t.l), n = t.n, p = p})
	for p: Array in d.circuit: circuit.append(Vector2(p[0], p[1]))
	for i in circuit.size(): longueur += circuit[i].distance_to(circuit[(i + 1) % circuit.size()])
	_sol(); _decor(d.batiments, d.plantes); _limites()

func _exit_tree() -> void:
	for c in _corps: PhysicsServer3D.free_rid(c)

func _sol() -> void:
	pixels = Image.create_from_data(taille.x, taille.y, false, Image.FORMAT_RGBAH, FileAccess.get_file_as_bytes("res://donnees/lome.bin").decompress(taille.x * taille.y * 8, FileAccess.COMPRESSION_DEFLATE))
	var tz: Texture2D = load("res://textures/zones.png"); zones = tz.get_image(); if zones.is_compressed(): zones.decompress()
	var mat := Matieres.shader("sol")
	mat.set_shader_parameter("carte", ImageTexture.create_from_image(pixels)); mat.set_shader_parameter("zones", tz); mat.set_shader_parameter("origine", origine); mat.set_shader_parameter("etendue", etendue)
	var plan := PlaneMesh.new(); plan.size = Vector2(9000, 9000); plan.subdivide_width = 24; plan.subdivide_depth = 24; plan.material = mat
	var mi := MeshInstance3D.new(); mi.name = "Sol"; mi.mesh = plan; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
	var corps := StaticBody3D.new(); corps.name = "SolCorps"; corps.collision_layer = 1; var f := CollisionShape3D.new(); f.shape = WorldBoundaryShape3D.new(); corps.add_child(f); add_child(corps)

func _decor(batiments: Array, plantes: Array) -> void:
	var tas := {} # « carré|modèle » -> liste
	for groupe: Array in [batiments, plantes]:
		var plante := groupe == plantes
		for b: Array in groupe:
			var c := Vector2i(((Vector2(b[1], b[2]) - origine) / CARRE).floor()); var k := [c, b[0]]
			if not tas.has(k): tas[k] = []
			tas[k].append(b)
			if plante and (b[0] == "lampe" or b[0] == "lampe_double"): lampes.append(Vector3(b[1], 7.8, b[2]) + (Vector3(sin(b[3]), 0, cos(b[3])) * 1.9 if b[0] == "lampe" else Vector3.ZERO))
	var corps := {}; var formes := {}
	for k: Array in tas:
		var liste: Array = tas[k]; var modele: String = k[1]; var c := origine + (Vector2(k[0]) + Vector2(0.5, 0.5)) * CARRE; var centre := Vector3(c.x, 0, c.y); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Matieres.maille(modele); mm.instance_count = liste.size()
		if not formes.has(modele): formes[modele] = _forme(modele)
		if not corps.has(k[0]): var r := PhysicsServer3D.body_create(); PhysicsServer3D.body_set_mode(r, PhysicsServer3D.BODY_MODE_STATIC); PhysicsServer3D.body_set_collision_layer(r, 2); PhysicsServer3D.body_set_collision_mask(r, 0); PhysicsServer3D.body_set_state(r, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis(), centre)); corps[k[0]] = r; _corps.append(r)
		for i in liste.size():
			var b: Array = liste[i]; var s: float = b[4] if b.size() > 4 else 1.0; var t := Transform3D(Basis(Vector3.UP, b[3]).scaled(Vector3.ONE * s), Vector3(b[1], 0, b[2]) - centre); var h := hash(b[1] * 7.0 + b[2]); mm.set_instance_transform(i, t); var teinte := Color(TEINTES[h % TEINTES.size()]).srgb_to_linear(); teinte.a = (h / 97 % 100) / 100.0; mm.set_instance_custom_data(i, teinte); mm.set_instance_color(i, Color.WHITE)
			if formes[modele]: PhysicsServer3D.body_add_shape(corps[k[0]], formes[modele][0].get_rid(), Transform3D(Basis(Vector3.UP, b[3]), t.origin) * Transform3D(Basis(), formes[modele][1]))
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = centre; mi.set_meta("portee", 1600.0 if modele in LOINTAINS else 75.0 if modele == "herbe" else 330.0 if modele in ["cloture", "haie_1", "haie_2", "palmier_nain", "poteau", "lampe", "feu_tricolore"] else 620.0); mi.visibility_range_end_margin = 12.0
		if modele == "herbe": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi); _visibles.append(mi)
	for r: RID in _corps: PhysicsServer3D.body_set_space(r, get_world_3d().space)

func _forme(modele: String) -> Variant:
	var e: Array = fiches[modele]; var f := modele.get_slice("_", 0); var r := 0.0
	match f:
		"herbe", "haie": return null
		"lampe", "feu", "poteau": r = 0.14
		"manguier", "flamboyant", "cocotier", "palmier": r = 0.26
		"lions", "colombe": r = 7.0
	if r > 0: var c := CylinderShape3D.new(); c.radius = r; c.height = 6.0; _formes.append(c); return [c, Vector3(0, 3, 0)]
	var b := BoxShape3D.new(); b.size = Vector3(e[2] - e[0], e[4], e[3] - e[1]); var o := Vector3((e[0] + e[2]) / 2.0, e[4] / 2.0, -(e[1] + e[3]) / 2.0)
	if f == "avion": b.size = Vector3(4, 8, 36); o = Vector3(0, 4, 0)
	_formes.append(b); return [b, o]

func _limites() -> void:
	var a := origine + Vector2(6, 6); var b := origine + etendue - Vector2(6, 6); var corps := StaticBody3D.new(); corps.name = "Limites"; corps.collision_layer = 2; add_child(corps)
	for q in [[(a.x + b.x) / 2, a.y, b.x - a.x, 0.6], [(a.x + b.x) / 2, b.y, b.x - a.x, 0.6], [a.x, (a.y + b.y) / 2, 0.6, b.y - a.y], [b.x, (a.y + b.y) / 2, 0.6, b.y - a.y]]:
		var s := CollisionShape3D.new(); var f := BoxShape3D.new(); f.size = Vector3(q[2], 30, q[3]); s.shape = f; s.position = Vector3(q[0], 15, q[1]); corps.add_child(s)

## Carte sous un point : x bord de la route (négatif = dessus), y longueur, z écart au milieu, w type * 32 + distance au carrefour.
func lire(p: Vector3) -> Vector4:
	var q := ((Vector2(p.x, p.z) - origine) / resolution).floor()
	if q.x < 0 or q.y < 0 or q.x >= taille.x or q.y >= taille.y: return Vector4(40, 0, 60, 0)
	var c := pixels.get_pixel(int(q.x), int(q.y)); return Vector4(c.r, c.g, c.b, c.a)

func sur_route(p: Vector3) -> bool: return lire(p).x < 0.6

## Distance à la rive : négative dans l'eau (lagune ou mer), sauf sur les ponts.
func eau(p: Vector3) -> float:
	var q := ((Vector2(p.x, p.z) - origine) / _pas_zone).floor(); if lire(p).x < 1.5: return 99.0
	return (128.0 - zones.get_pixel(clampi(int(q.x), 0, zones.get_width() - 1), clampi(int(q.y), 0, zones.get_height() - 1)).r * 255.0) / 4.0

## Direction de la rue sous un point, dans le sens de la marche ; nul dans un carrefour.
func sens(p: Vector3, cap: Vector3) -> Vector2:
	var c := lire(p); if c.x > 0 or fmod(c.w, 32.0) < 9.0: return Vector2.ZERO
	var g := Vector2(lire(p + Vector3(2.5, 0, 0)).z - lire(p - Vector3(2.5, 0, 0)).z, lire(p + Vector3(0, 0, 2.5)).z - lire(p - Vector3(0, 0, 2.5)).z)
	if g.length() < 3.0 or g.length() > 7.5: return Vector2.ZERO
	var d := Vector2(-g.y, g.x).normalized(); return d if d.dot(Vector2(cap.x, cap.z)) > 0 else -d

## Point de route le plus proche, dans la bonne voie, avec sa direction.
func retour(p: Vector3, cap: Vector3) -> Transform3D:
	var q := Vector2(p.x, p.z); var mieux := INF; var ou := q; var dir := Vector2.UP; var l := 8.0
	for t: Dictionary in troncons:
		for i in t.p.size() - 1:
			var c := Geometry2D.get_closest_point_to_segment(q, t.p[i], t.p[i + 1]); var d := q.distance_squared_to(c)
			if d < mieux: mieux = d; ou = c; dir = (t.p[i + 1] - t.p[i]).normalized(); l = t.l
	if dir.dot(Vector2(cap.x, cap.z)) < 0: dir = -dir
	ou += Vector2(-dir.y, dir.x) * l * 0.5
	return Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.y)), Vector3(ou.x, 0.05, ou.y))

## Distance d'affichage du décor, selon la qualité d'image.
func portee(k: float) -> void:
	for mi in _visibles: mi.visibility_range_end = mi.get_meta("portee") * k + CARRE * 0.35
