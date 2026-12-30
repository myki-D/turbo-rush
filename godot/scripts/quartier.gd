class_name Quartier extends Node3D
## La ville : le sol et ses routes, les bâtiments, les plantes et le mobilier, regroupés par carrés pour rester fluide.
## Tout vient de donnees/lome.json et donnees/lome.bin, écrits par outils/ville_lome.py d'après le plan de Lomé.
const CARRE := 300.0
const TEINTES := ["#f3e3c3", "#e9c9a0", "#d6e0d4", "#f0cfbf", "#ece8dc", "#cfdce4", "#efe0ac", "#dda68a", "#f7f4ec", "#d8c3a5", "#e8d5c0", "#c9b795"]
const CASE := 48.0
const REPERES := ["tour_bceao", "tour_cedeao", "banque_lames", "aerogare", "lions", "colombe", "grue", "avion", "cathedrale", "independance", "marche", "echangeur"]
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
var feux: Array = [] # carrefour, puis direction de son premier axe
var lieux := {}
var lampes := PackedVector3Array()
var fiches := {}
var rayon := 200.0
var _cases := {} # modèle -> case -> données prêtes à envoyer
var _paquets := {}
var _noeuds_mm := {}
var _centre := Vector2.INF
var _file: Array = []
var _choix: Array = []
var _mat_loin: ShaderMaterial
var _formes: Array[Shape3D] = []
var _corps: Array[RID] = []
var _pas_zone := 2.5

func _ready() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/lome.json")); fiches = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/lieux.json"))
	taille = Vector2i(int(d.taille[0]), int(d.taille[1])); origine = Vector2(d.origine[0], d.origine[1]); etendue = Vector2(d.etendue[0], d.etendue[1]); resolution = d.resolution; depart = Vector3(d.depart[0], 0, d.depart[1]); angle_depart = d.depart[2]; _pas_zone = d.zones; noeuds = d.noeuds; objets = d.objets; feux = d.get("feux", []); lieux = d.lieux
	for t: Dictionary in d.troncons:
		var p := PackedVector2Array(); for q: Array in t.p: p.append(Vector2(q[0], q[1]))
		troncons.append({a = int(t.a), b = int(t.b), t = int(t.t), l = float(t.l), n = t.n, p = p, cadre = _cadre(p)})
	for p: Array in d.circuit: circuit.append(Vector2(p[0], p[1]))
	for i in circuit.size(): longueur += circuit[i].distance_to(circuit[(i + 1) % circuit.size()])
	_sol(); _decor(d.batiments, d.plantes); _limites()

func _cadre(p: PackedVector2Array) -> Rect2:
	var r := Rect2(p[0], Vector2.ZERO)
	for q in p: r = r.expand(q)
	return r.grow(26)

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

## Le décor est rangé par petites cases. Autour du joueur on affiche les vrais modèles, un seul paquet par modèle ; plus loin, des boîtes de quelques faces.
func _decor(batiments: Array, plantes: Array) -> void:
	var loin: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/loin.json")); var bo := PackedFloat32Array(); var fe := PackedFloat32Array(); var pa := PackedFloat32Array(); var compte := {}; var corps := {}; var formes := {}
	for groupe: Array in [batiments, plantes]:
		var plante := groupe == plantes
		for b: Array in groupe:
			var modele: String = b[0]; var p := Vector2(b[1], b[2]); var c := Vector2i(((p - origine) / CASE).floor()); var s: float = b[4] if b.size() > 4 else 1.0; var base := Basis(Vector3.UP, b[3]); var h := hash(b[1] * 7.0 + b[2]); var gr := (h / 97 % 100) / 100.0; var te := Color(TEINTES[h % TEINTES.size()]).srgb_to_linear()
			if plante and (modele == "lampe" or modele == "lampe_double"): lampes.append(Vector3(b[1], 7.8, b[2]) + (Vector3(sin(b[3]), 0, cos(b[3])) * 1.9 if modele == "lampe" else Vector3.ZERO))
			# collisions, par grands carrés
			if not formes.has(modele): formes[modele] = _forme(modele)
			if formes[modele]:
				var kc := Vector2i(((p - origine) / CARRE).floor()); var centre := origine + (Vector2(kc) + Vector2(0.5, 0.5)) * CARRE; var cen := Vector3(centre.x, 0, centre.y)
				if not corps.has(kc): var r := PhysicsServer3D.body_create(); PhysicsServer3D.body_set_mode(r, PhysicsServer3D.BODY_MODE_STATIC); PhysicsServer3D.body_set_collision_layer(r, 2); PhysicsServer3D.body_set_collision_mask(r, 0); PhysicsServer3D.body_set_state(r, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis(), cen)); corps[kc] = r; _corps.append(r)
				PhysicsServer3D.body_add_shape(corps[kc], formes[modele][0].get_rid(), Transform3D(base, Vector3(b[1], 0, b[2]) - cen) * Transform3D(Basis(), formes[modele][1]))
			if modele in REPERES: # grands repères : toujours les vrais
				var mi := MeshInstance3D.new(); var mm1 := Matieres.maille(modele); mi.mesh = mm1; mi.transform = Transform3D(base, Vector3(b[1], b[5] if b.size() > 5 else 0.0, b[2])); mi.visibility_range_end = 1500; add_child(mi); continue
			var cu := Color(te.r, te.g, te.b, gr)
			if modele == "feu_tricolore": cu = Color(b[5] if b.size() > 5 else 0.0, 0, 0, 0)
			if not _cases.has(modele): _cases[modele] = {}
			if not _cases[modele].has(c): _cases[modele][c] = PackedFloat32Array()
			var d := base * s; _cases[modele][c].append_array(PackedFloat32Array([d.x.x, d.y.x, d.z.x, b[1], d.x.y, d.y.y, d.z.y, 0.0, d.x.z, d.y.z, d.z.z, b[2], 1, 1, 1, 1, cu.r, cu.g, cu.b, cu.a])); compte[modele] = compte.get(modele, 0) + 1
			# la version lointaine
			var l: Dictionary = loin.get(modele, {}); if l.is_empty() or l.boite == null and not plante: continue
			var f := modele.get_slice("_", 0)
			if f in ["cocotier", "palmier"] and modele != "palmier_nain": pa.append_array(_ligne_loin(base * s, Vector3(b[1], 0, b[2]), Color(0.16, 0.24, 0.05), c, 4.0 + gr * 0.9, 0))
			elif f in ["manguier", "flamboyant"]: fe.append_array(_ligne_loin(base * s, Vector3(b[1], 0, b[2]), Color(0.55, 0.075, 0.015) if f == "flamboyant" else Color(0.055, 0.12, 0.022), c, 3.0 + gr * 0.9, 0))
			elif not plante and l.boite != null:
				var e: Array = l.boite; var mu := Color(l.mur[0], l.mur[1], l.mur[2]); if l.teinte: mu = te
				if f == "cloture": mu = Color(0.42, 0.36, 0.29)
				bo.append_array(_ligne_loin(base * Basis.from_scale(Vector3(e[2] - e[0], e[4], e[3] - e[1])), Vector3(b[1], 0, b[2]) + base * Vector3((e[0] + e[2]) / 2.0, 0, -(e[1] + e[3]) / 2.0), mu, c, (2.0 if f == "cloture" else 1.0 if l.pente else 0.0) + gr * 0.9, gr))
	for r: RID in _corps: PhysicsServer3D.body_set_space(r, get_world_3d().space)
	for modele: String in _cases:
		# capacité : le plus grand nombre possible dans le rayon maximal reste borné par le total
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Matieres.maille(modele); mm.visible_instance_count = 0; mm.custom_aabb = AABB(Vector3(origine.x, -5, origine.y), Vector3(etendue.x, 60, etendue.y)); _paquets[modele] = mm
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(mi); _noeuds_mm[modele] = mi
		if modele == "herbe": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mat_loin = ShaderMaterial.new(); _mat_loin.shader = load("res://shaders/loin.gdshader"); _mat_loin.set_shader_parameter("origine", origine); _mat_loin.set_shader_parameter("carre", CASE)
	for q: Array in [[_maison_loin(), bo], [_arbre_loin(), fe], [_palmier_loin(), pa]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = q[0]; mm.instance_count = q[1].size() / 20; if mm.instance_count: mm.buffer = q[1]
		(q[0] as Mesh).surface_set_material(0, _mat_loin); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mm.custom_aabb = AABB(Vector3(origine.x, -60, origine.y), Vector3(etendue.x, 120, etendue.y)); mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(mi)

func _ligne_loin(d: Basis, o: Vector3, c: Color, k: Vector2i, genre: float, toit: float) -> PackedFloat32Array: return PackedFloat32Array([d.x.x, d.y.x, d.z.x, o.x, d.x.y, d.y.y, d.z.y, o.y, d.x.z, d.y.z, d.z.z, o.z, c.r, c.g, c.b, 1, k.x, k.y, genre, toit])

func _maille(p: PackedVector3Array, n: PackedVector3Array) -> ArrayMesh: var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = p; a[Mesh.ARRAY_NORMAL] = n; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func _maison_loin() -> ArrayMesh: # murs jusqu'aux trois quarts, puis un toit en pente (redressé par le calcul quand il est plat)
	var p := PackedVector3Array(); var n := PackedVector3Array(); var c := [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(0.5, 0.5), Vector2(-0.5, 0.5)]
	for i in 4:
		var a: Vector2 = c[i]; var b: Vector2 = c[(i + 1) % 4]; var h := ((a + b) / 2).normalized(); var nm := Vector3(h.x, 0, h.y); var nt := Vector3(h.x * 0.4, 1, h.y * 0.4).normalized(); var at := a * 0.4; var bt := b * 0.4
		for q: Array in [[a, 0.0, nm], [b, 0.0, nm], [b, 0.76, nm], [a, 0.0, nm], [b, 0.76, nm], [a, 0.76, nm], [a, 0.76, nt], [b, 0.76, nt], [bt, 1.0, nt], [a, 0.76, nt], [bt, 1.0, nt], [at, 1.0, nt]]: p.append(Vector3(q[0].x, q[1], q[0].y)); n.append(q[2])
		for q: Vector2 in [at, bt, Vector2.ZERO]: p.append(Vector3(q.x, 1, q.y)); n.append(Vector3.UP)
	return _maille(p, n)
func _arbre_loin() -> ArrayMesh:
	var p := PackedVector3Array(); var n := PackedVector3Array(); var pt := func(i: int, j: int) -> Vector3: var a := TAU * i / 7.0; var e := PI * j / 4.0; var r := 1.0 + 0.16 * sin(i * 2.4 + j * 1.7); return Vector3(sin(e) * cos(a) * 2.9, cos(e) * 1.7, sin(e) * sin(a) * 2.9) * r
	for j in 4:
		for i in 7: for v: Vector3 in [pt.call(i, j), pt.call(i + 1, j), pt.call(i + 1, j + 1), pt.call(i, j), pt.call(i + 1, j + 1), pt.call(i, j + 1)]: p.append(v + Vector3(0, 4.3, 0)); n.append(v.normalized())
	for i in 3: var a := TAU * i / 3.0; var b := TAU * (i + 1) / 3.0; for v: Vector3 in [Vector3(cos(a) * 0.2, 0, sin(a) * 0.2), Vector3(cos(b) * 0.2, 0, sin(b) * 0.2), Vector3(0, 3.6, 0)]: p.append(v); n.append(Vector3(cos(a), -0.9, sin(a)).normalized())
	return _maille(p, n)
func _palmier_loin() -> ArrayMesh:
	var p := PackedVector3Array(); var n := PackedVector3Array()
	for i in 9:
		var a := TAU * i / 9.0; var d := Vector3(cos(a), 0, sin(a)); var l := Vector3(-d.z, 0, d.x) * 0.42; var o := Vector3(0, 7.4, 0); var m := o + d * 1.7 + Vector3(0, 0.55, 0); var f := o + d * 3.1 + Vector3(0, -0.8, 0)
		for v: Vector3 in [o, m - l, m + l, m - l, f, m + l]: p.append(v); n.append(Vector3(d.x * 0.4, 1, d.z * 0.4).normalized())
	for i in 3: var a := TAU * i / 3.0; var b := TAU * (i + 1) / 3.0; for v: Vector3 in [Vector3(cos(a) * 0.2, 0, sin(a) * 0.2), Vector3(cos(b) * 0.2, 0, sin(b) * 0.2), Vector3(0, 7.4, 0)]: p.append(v); n.append(Vector3(cos(a), -0.9, sin(a)).normalized())
	return _maille(p, n)

## Recompose les paquets proches quand le joueur a bougé, quelques modèles par image pour ne jamais faire d'à-coup.
func suivre(p: Vector3, tout := false) -> void:
	var c := Vector2(p.x, p.z)
	if _file.is_empty():
		if not tout and c.distance_to(_centre) < 15.0: return
		_centre = c; _file = _paquets.keys(); _choix.clear(); var r := int(ceil(rayon / CASE)) + 1; var k := Vector2i(((c - origine) / CASE).floor())
		for x in range(k.x - r, k.x + r + 1):
			for y in range(k.y - r, k.y + r + 1): var d := ((Vector2(x, y) + Vector2(0.5, 0.5)) * CASE + origine).distance_to(c); if d < rayon: _choix.append([Vector2i(x, y), d])
	for i in (_file.size() if tout else 5):
		if _file.is_empty(): break
		var modele: String = _file.pop_back(); var cs: Dictionary = _cases[modele]; var b := PackedFloat32Array(); var lim := minf(rayon, 95.0) if modele == "herbe" else rayon
		for q: Array in _choix: if q[1] < lim and cs.has(q[0]): b.append_array(cs[q[0]])
		var n := b.size() / 20; var mm: MultiMesh = _paquets[modele]
		if n > mm.instance_count or mm.instance_count > n * 3 + 24: mm.instance_count = n + n / 3 + 4
		_noeuds_mm[modele].visible = n > 0; if n: b.resize(mm.instance_count * 20); mm.buffer = b
		mm.visible_instance_count = n
	if _file.is_empty(): _mat_loin.set_shader_parameter("centre", _centre); _mat_loin.set_shader_parameter("rayon", rayon)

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

## Rayon des vrais modèles autour du joueur, selon la qualité.
func portee(r: float) -> void: if r != rayon: rayon = r; _centre = Vector2.INF; _file.clear()
func nuit(v: float) -> void: _mat_loin.set_shader_parameter("nuit", v)
