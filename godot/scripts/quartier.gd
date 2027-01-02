class_name Quartier extends Node3D
## La ville : le sol et ses routes, les bâtiments, les plantes et le mobilier, regroupés par carrés pour rester fluide.
## Tout vient de donnees/lome.json et donnees/lome.bin, écrits par outils/ville_lome.py d'après le plan de Lomé.
const CASE := 48.0
const LOIN := 640.0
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
var lieux: Array = [] # nom, x, z, genre, importance
var fiches := {}
var rayon := 200.0
var _cases := {} # modèle -> case -> première ligne et nombre de lignes dans _lignes
var _lignes := PackedFloat32Array() # 20 nombres par exemplaire, prêts à envoyer
var _solides := {} # case -> corps des obstacles, créés autour du joueur seulement
var _proches := PackedInt32Array()
var _proches_c := Vector2.INF
var _paquets := {}
var _noeuds_mm := {}
var _centre := Vector2.INF
var _file: Array = []
var _choix: Array = []
var _mat_loin: ShaderMaterial
var _formes := {}
var _solides_de := {}
var coques := {} # position -> bâtiment visible de la rue
var places: Array = [] # lieux où l'on entre : modèle, x, z, angle
var _pas_zone := 2.5
var _masques := {} # nœud -> cases proches où il se trouve, un bit par case
var _habitants := {} # case -> modèles présents, chacun avec ses lignes
var _milieux := {} # modèle -> [paquet, nœud] : les vrais bâtiments, allégés, entre la zone détaillée et les boîtes
var milieu := 260.0
var _petits := 0 # ce qui reste à envoyer sans compter bâtiments et arbres
var _boites := {} # case -> lignes des boîtes qui portent l'ombre des bâtiments
var _mm_ombre: MultiMesh
var portee_ombre := 75.0
const OMBRE_VRAIE := ["manguier", "flamboyant", "cocotier", "palmier", "lampe", "poteau", "feu", "moto", "v", "passerelle", "conteneurs", "panneau"] # le reste passe par les boîtes

func _ready() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/lome.json")); fiches = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/lieux.json")); _solides_de = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/solides.json"))
	taille = Vector2i(int(d.taille[0]), int(d.taille[1])); origine = Vector2(d.origine[0], d.origine[1]); etendue = Vector2(d.etendue[0], d.etendue[1]); resolution = d.resolution; depart = Vector3(d.depart[0], 0, d.depart[1]); angle_depart = d.depart[2]; _pas_zone = d.zones; noeuds = d.noeuds; objets = d.objets; feux = d.get("feux", []); lieux = d.lieux
	for t: Dictionary in d.troncons:
		var p := PackedVector2Array(); for q: Array in t.p: p.append(Vector2(q[0], q[1]))
		troncons.append({a = int(t.a), b = int(t.b), t = int(t.t), l = float(t.l), n = t.n, p = p, cadre = _cadre(p)})
	for p: Array in d.circuit: circuit.append(Vector2(p[0], p[1]))
	for i in circuit.size(): longueur += circuit[i].distance_to(circuit[(i + 1) % circuit.size()])
	_sol(); _decor(d); _enseignes(d.enseignes); _limites()

func _cadre(p: PackedVector2Array) -> Rect2:
	var r := Rect2(p[0], Vector2.ZERO)
	for q in p: r = r.expand(q)
	return r.grow(26)

func _exit_tree() -> void:
	for c: RID in _solides.values(): if c.is_valid(): PhysicsServer3D.free_rid(c)

func _decor_brut(n: int) -> PackedByteArray:
	var b := FileAccess.get_file_as_bytes("res://donnees/decor.bin"); return b if b.size() == n else b.decompress(n, FileAccess.COMPRESSION_DEFLATE) # déjà à plat dans la version web
## Le plan des routes. Dans le navigateur, la page l'a déjà téléchargé et remis en place (web/paquet.py).
func _routes(n: int) -> PackedByteArray:
	if OS.has_feature("web"):
		var f := JavaScriptBridge.get_interface("window")
		if f.routes != null: var r := JavaScriptBridge.js_buffer_to_packed_byte_array(f.routes); f.routes = null; return r
	return FileAccess.get_file_as_bytes("res://donnees/lome.bin").decompress(n, FileAccess.COMPRESSION_DEFLATE)
func _sol() -> void:
	pixels = Image.create_from_data(taille.x, taille.y, false, Image.FORMAT_RGBAH, _routes(taille.x * taille.y * 8))
	var tz: Texture2D = load("res://textures/zones.png"); zones = tz.get_image(); if zones.is_compressed(): zones.decompress()
	var mat := Matieres.shader("sol")
	mat.set_shader_parameter("carte", ImageTexture.create_from_image(pixels)); mat.set_shader_parameter("zones", tz); mat.set_shader_parameter("origine", origine); mat.set_shader_parameter("etendue", etendue)
	var plan := PlaneMesh.new(); plan.size = Vector2(9000, 9000); plan.subdivide_width = 24; plan.subdivide_depth = 24; plan.material = mat
	var mi := MeshInstance3D.new(); mi.name = "Sol"; mi.mesh = plan; if RenderingServer.get_current_rendering_method() == "gl_compatibility": mi.layers = Lumiere.SEUL
	mi.position.y = 0.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
	_brins(tz)
	var corps := StaticBody3D.new(); corps.name = "SolCorps"; corps.collision_layer = 1; var f := CollisionShape3D.new(); f.shape = WorldBoundaryShape3D.new(); corps.add_child(f); add_child(corps)

## Touffes d'herbe : placées par la carte graphique autour de la caméra (shaders/brins.gdshader).
var herbes := MultiMeshInstance3D.new()
func _brins(tz: Texture2D) -> void:
	var al := RandomNumberGenerator.new(); al.seed = 5; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 7: # sept brins par touffe
		var a := al.randf() * TAU; var o := Vector3(al.randf_range(-0.16, 0.16), 0, al.randf_range(-0.16, 0.16)); var l := Vector3(cos(a), 0, sin(a)) * 0.022; var h := al.randf_range(0.16, 0.38); var p := Vector3(al.randf_range(-0.12, 0.12), 0, al.randf_range(-0.12, 0.12)); var mi := o + Vector3.UP * h * 0.55 + p * 0.35; var so := o + Vector3.UP * h + p
		for q: Array in [[o - l, 0.0], [o + l, 0.0], [mi + l * 0.7, 0.55], [o - l, 0.0], [mi + l * 0.7, 0.55], [mi - l * 0.7, 0.55], [mi - l * 0.7, 0.55], [mi + l * 0.7, 0.55], [so, 1.0]]: st.set_uv(Vector2(0, q[1])); st.set_normal(Vector3.UP); st.add_vertex(q[0])
	var m := Matieres.shader("brins"); m.set_shader_parameter("carte", Matieres.shader("sol").get_shader_parameter("carte")); m.set_shader_parameter("zones", tz); m.set_shader_parameter("origine", origine); m.set_shader_parameter("etendue", etendue); var me := st.commit(); me.surface_set_material(0, m)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = me; mm.instance_count = 5000; mm.custom_aabb = AABB(Vector3(-9000, -5, -9000), Vector3(18000, 20, 18000))
	for i in mm.instance_count: mm.set_instance_transform(i, Transform3D.IDENTITY); mm.set_instance_custom_data(i, Color(al.randf(), al.randf(), al.randf(), 0))
	herbes.multimesh = mm; herbes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; herbes.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(herbes)

## Le décor est rangé par petites cases. Autour du joueur on affiche les vrais modèles, un seul paquet par modèle ; plus loin, des boîtes de quelques faces.
func _decor(d: Dictionary) -> void:
	_lignes = _decor_brut(int(d.lignes) * 80).to_float32_array()
	for modele: String in d.decor:
		var l: Array = d.decor[modele]; var o := int(l[0]); var cs := {}
		for i in range(1, l.size(), 3): var ca := Vector2i(int(l[i]), int(l[i + 1])); cs[ca] = Vector2i(o, int(l[i + 2])); o += int(l[i + 2]); _habitants.get_or_add(ca, []).append(modele)
		_cases[modele] = cs; var mm := _paquet(Matieres.maille(modele)); mm.visible_instance_count = 0; mm.custom_aabb = AABB(Vector3(origine.x, -5, origine.y), Vector3(etendue.x, 230, etendue.y)); _paquets[modele] = mm
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.visible = false; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(mi); _noeuds_mm[modele] = mi
		if not OMBRE_VRAIE.has(modele.get_slice("_", 0)): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if not LIMITES.has(modele.get_slice("_", 0)):
			var m2 := _paquet(_alleger(mm.mesh)); m2.visible_instance_count = 0; m2.custom_aabb = mm.custom_aabb; var n2 := MultiMeshInstance3D.new(); n2.multimesh = m2; n2.visible = false; n2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n2.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(n2); _milieux[modele] = [m2, n2]
	places = d.get("places", []); var entrables := places.map(func(b: Array) -> String: return b[0])
	for b: Array in d.reperes: # grands repères : toujours les vrais
		var tr := Transform3D(Basis(Vector3.UP, b[3]), Vector3(b[1], 0, b[2])); var mi := MeshInstance3D.new(); mi.mesh = Matieres.maille(b[0]); mi.transform = tr; mi.visibility_range_end = 1700 if fiches[b[0]][4] > 25 else 900 if fiches[b[0]][4] > 6.5 else 420; add_child(mi); coques[Vector2i(roundi(b[1]), roundi(b[2]))] = mi; var f: Variant = _forme(b[0]) if not b[0] in entrables else null
		if f: var c := StaticBody3D.new(); c.collision_layer = 2; c.collision_mask = 0; c.transform = tr; add_child(c); for q2: Array in f: var cs := CollisionShape3D.new(); cs.shape = q2[0]; cs.position = q2[1]; c.add_child(cs)
	_mat_loin = ShaderMaterial.new(); _mat_loin.shader = load("res://shaders/loin.gdshader"); _mat_loin.set_shader_parameter("origine", origine); _mat_loin.set_shader_parameter("carre", CASE); _mat_loin.set_shader_parameter("bas", BAS_MILIEU); _mat_loin.set_shader_parameter("arbres", ARBRES_MILIEU); _mat_loin.set_shader_parameter("centre", Vector2(1e6, 1e6)); _mat_loin.set_shader_parameter("rayon", 1.0)
	var fa: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/facades.json")); var plans := PackedVector4Array(); var debuts := PackedVector4Array() # vraies façades pour les bâtiments lointains
	for q: Array in fa.liste: plans.append(Vector4(q[0], q[1], q[2], -q[3] if q[8] > 0.06 else q[3])); debuts.append(Vector4(q[4], q[5], q[6], q[7]))
	plans.resize(96); debuts.resize(96); _mat_loin.set_shader_parameter("facades", load("res://textures/facades.png")); _mat_loin.set_shader_parameter("plan", plans); _mat_loin.set_shader_parameter("debuts", debuts)
	_mm_ombre = _paquet(_maison_loin()); var mo := ShaderMaterial.new(); mo.shader = load("res://shaders/ombre_boite.gdshader"); _mm_ombre.mesh.surface_set_material(0, mo); _mm_ombre.custom_aabb = AABB(Vector3(origine.x, -5, origine.y), Vector3(etendue.x, 230, etendue.y)); var io := MultiMeshInstance3D.new(); io.multimesh = _mm_ombre; io.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; io.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(io)
	var formes := [_maison_loin(), _arbre_loin(), _palmier_loin()]; for m: Mesh in formes: m.surface_set_material(0, _mat_loin)
	for q: Array in d.loin:
		if q[0] != 0: continue
		for i in range(int(q[3]), int(q[3] + q[4])):
			var c := Vector2i(int(_lignes[i * 20 + 16]), int(_lignes[i * 20 + 17])); if not _boites.has(c): _boites[c] = PackedFloat32Array()
			var pa: PackedFloat32Array = _boites[c]; pa.append_array(_lignes.slice(i * 20, i * 20 + 20)); _boites[c] = pa
	for q: Array in d.loin: # genre, carré x, carré z, première ligne, nombre : les grands carrés derrière la caméra ou trop loin ne sont pas dessinés
		var hauts := int(q[5]) if q.size() > 5 else int(q[4])
		for part: Array in [[int(q[3]), hauts, 1750.0 if q[0] == 0 else 1000.0], [int(q[3]) + hauts, int(q[4]) - hauts, 950.0]]: if part[1] > 0: _carre_loin(formes[int(q[0])], q, part)

func _carre_loin(forme: Mesh, q: Array, part: Array) -> void:
	var mm := _paquet(forme); mm.instance_count = part[1]; mm.buffer = _lignes.slice(part[0] * 20, (part[0] + part[1]) * 20); var o := Vector3(origine.x + q[1] * LOIN - 8, -60, origine.y + q[2] * LOIN - 8); mm.custom_aabb = AABB(o, Vector3(LOIN + 16, 260, LOIN + 16))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; mi.visibility_range_end = part[2]; add_child(mi); _lointains.append(mi)

## Vu d'avion, on voit plus loin et le détail change moins souvent.
var _vol := false
var _lointains: Array[GeometryInstance3D] = []
func horizon(vol: bool) -> void:
	_vol = vol; for g in _lointains: g.visibility_range_end *= 1.9 if vol else 1.0 / 1.9

## Le même modèle avec beaucoup moins de faces (celles que Godot a préparées à l'import), sans les points devenus inutiles.
const MINCE := 0.13
func _alleger(m: Mesh) -> Mesh:
	var x := ArrayMesh.new()
	for s in m.get_surface_count():
		var a := m.surface_get_arrays(s); var pts: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var b := []; b.resize(Mesh.ARRAY_MAX); var neuf := PackedInt32Array(); neuf.resize(pts.size()); neuf.fill(-1); var garde := PackedInt32Array(); var ni := PackedInt32Array()
		for i in range(0, idx.size(), 3): # on n'enlève que les faces trop minces pour se voir de loin (barreaux, cadres, tranches) : murs, fenêtres et balcons restent tous là
			var p := pts[idx[i]]; var u := pts[idx[i + 1]] - p; var v := pts[idx[i + 2]] - p; var w := v - u; var l := maxf(u.length_squared(), maxf(v.length_squared(), w.length_squared())); if u.cross(v).length_squared() < MINCE * MINCE * l: continue
			for q in 3:
				var o := idx[i + q]; if neuf[o] < 0: neuf[o] = garde.size(); garde.append(o)
				ni.append(neuf[o])
		if ni.is_empty(): continue
		var d := {vertex_count = pts.size()}
		for k in Mesh.ARRAY_CUSTOM0:
			if a[k] == null or a[k].is_empty(): continue
			var par: int = a[k].size() / d.vertex_count; var t: Variant = a[k].duplicate(); t.resize(garde.size() * par)
			for i in garde.size(): for j in par: t[i * par + j] = a[k][garde[i] * par + j]
			b[k] = t
		b[Mesh.ARRAY_INDEX] = ni;
		x.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b); x.surface_set_material(s, m.surface_get_material(s))
	return x

func _paquet(m: Mesh) -> MultiMesh: var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = m; return mm

## Les noms des lieux sur les façades et les passerelles : une seule texture, un seul dessin.
func _enseignes(d: Dictionary) -> void:
	var l: Array = d.liste; var mm := _paquet(QuadMesh.new()); mm.instance_count = l.size(); var m := ShaderMaterial.new(); m.shader = load("res://shaders/enseigne.gdshader"); var t: Texture2D = load("res://textures/enseignes.png"); m.set_shader_parameter("noms", t); m.set_shader_parameter("cellule", Vector2(float(d.l) / t.get_width(), 1.0 / d.rangs)); (mm.mesh as QuadMesh).material = m; Matieres.m["enseigne"] = m
	for i in l.size():
		var q: Array = l[i]; mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, q[3]) * Basis.from_scale(Vector3(q[4], q[5], 1)), Vector3(q[0], q[1], q[2]))); mm.set_instance_color(i, Color(q[8], q[9], q[10], 1)); mm.set_instance_custom_data(i, Color(q[6], q[7], q[11] * 0.999 + floorf(q[12] * 63.0), q[13]))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(mi)

## Ombres fines du mobilier et des arbres lointains : seulement sur les bonnes machines. Les arbres et les bâtiments gardent toujours la leur.
func ombres(fines: bool) -> void:
	for modele: String in _noeuds_mm: if modele.get_slice("_", 0) in ["lampe", "poteau", "feu", "moto", "panneau", "conteneurs"]: _noeuds_mm[modele].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if fines else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## Obstacles des cases voisines : créés à l'approche, un par image, et retirés loin derrière.
func _obstacles(p: Vector2, tout := false) -> void:
	var k := Vector2i(((p - origine) / CASE).floor()); var fait := 0
	for r in 3:
		for x in range(k.x - r, k.x + r + 1):
			for y in range(k.y - r, k.y + r + 1):
				var c := Vector2i(x, y); if _solides.has(c): continue
				var cen := Vector3(origine.x + (x + 0.5) * CASE, 0, origine.y + (y + 0.5) * CASE); var b := RID()
				for modele: String in _cases:
					if not _cases[modele].has(c): continue
					if not _formes.has(modele): _formes[modele] = _forme(modele)
					var f: Variant = _formes[modele]; if not f: continue
					if not b.is_valid(): b = PhysicsServer3D.body_create(); PhysicsServer3D.body_set_mode(b, PhysicsServer3D.BODY_MODE_STATIC); PhysicsServer3D.body_set_collision_layer(b, 2); PhysicsServer3D.body_set_collision_mask(b, 0); PhysicsServer3D.body_set_state(b, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis(), cen))
					var q: Vector2i = _cases[modele][c]
					for i in range(q.x * 20, (q.x + q.y) * 20, 20): var t := Transform3D(Basis(Vector3.UP, atan2(_lignes[i + 2], _lignes[i])), Vector3(_lignes[i + 3], 0, _lignes[i + 11]) - cen); for q2: Array in f: PhysicsServer3D.body_add_shape(b, q2[0].get_rid(), t * Transform3D(Basis(), q2[1]))
				if b.is_valid(): PhysicsServer3D.body_set_space(b, get_world_3d().space)
				_solides[c] = b; fait += 1; if not tout: return
	if fait == 0 and _solides.size() > 90:
		for c: Vector2i in _solides.keys(): if maxi(absi(c.x - k.x), absi(c.y - k.y)) > 4: if _solides[c].is_valid(): PhysicsServer3D.free_rid(_solides[c]); _solides.erase(c); return
		for c: Vector2i in _solides.keys(): if maxi(absi(c.x - k.x), absi(c.y - k.y)) > 4: _solides.erase(c)

## Les rues à moins de 260 m, pour faire naître la circulation et les passants.
func proches(p: Vector2) -> PackedInt32Array:
	if p.distance_to(_proches_c) > 50.0:
		_proches_c = p; _proches.clear(); for i in troncons.size(): if (troncons[i].cadre as Rect2).grow(230).has_point(p): _proches.append(i)
	return _proches

## Lampadaires autour d'un point (haut du mât, sous la lampe).
func lampes(p: Vector3) -> PackedVector3Array:
	var k := Vector2i(((Vector2(p.x, p.z) - origine) / CASE).floor()); var out := PackedVector3Array()
	for modele: String in ["lampe", "lampe_double"]:
		for x in range(k.x - 1, k.x + 2):
			for y in range(k.y - 1, k.y + 2):
				if not _cases.has(modele) or not _cases[modele].has(Vector2i(x, y)): continue
				var q: Vector2i = _cases[modele][Vector2i(x, y)]
				for i in range(q.x * 20, (q.x + q.y) * 20, 20): out.append(Vector3(_lignes[i + 3], 7.8, _lignes[i + 11]) + (Vector3(_lignes[i + 2], 0, _lignes[i]) * 1.9 if modele == "lampe" else Vector3.ZERO))
	return out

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
## La zone détaillée est poussée vers l'avant avec la vitesse : le vrai bâtiment est prêt bien avant qu'on arrive dessus. Sa boîte s'efface ensuite en fondu.
var _fondu := 0.0
var _contenu := {} # modèle -> premières lignes des cases déjà envoyées
func elan(v: Vector3) -> Vector2: return (Vector2(v.x, v.z) * 1.6).limit_length(rayon * 0.36)
func suivre(p: Vector3, tout := false, vitesse := Vector3.ZERO, dt := 0.016) -> void:
	var ici := Vector2(p.x, p.z); _obstacles(ici, tout); var c := ici if tout else ici + elan(vitesse)
	if tout: _file.clear()
	if _fondu > 0.0 and not tout and _file.size() <= _petits: _fondu = maxf(0.0, _fondu - dt / clampf(0.45 - vitesse.length() * 0.005, 0.15, 0.45)); _mat_loin.set_shader_parameter("fondu", _fondu) # bâtiments et arbres sont là : les boîtes s'effacent
	if _file.is_empty():
		if _fondu > 0.0 and not tout: return
		if not tout and c.distance_to(_centre) < (70.0 if _vol else 16.0): return
		_centre = c; _fondu = 1.0; _mat_loin.set_shader_parameter("fondu", 1.0); _mat_loin.set_shader_parameter("ancien", _mat_loin.get_shader_parameter("centre")); _mat_loin.set_shader_parameter("ancien_rayon", _mat_loin.get_shader_parameter("rayon"))
		_mat_loin.set_shader_parameter("centre", _centre); _mat_loin.set_shader_parameter("rayon", milieu) # la boîte n'est cachée que si le vrai modèle est là avant ET après
		_choix.clear(); var r := int(ceil(milieu / CASE)) + 1; var k := Vector2i(((c - origine) / CASE).floor())
		for x in range(k.x - r, k.x + r + 1):
			for y in range(k.y - r, k.y + r + 1): var ca := Vector2i(x, y); if _habitants.has(ca): var d := ((Vector2(x, y) + Vector2(0.5, 0.5)) * CASE + origine).distance_to(c); if d < milieu: _choix.append([ca, d])
		_choix.sort_custom(func(a: Array, b: Array) -> bool: return a[1] < b[1]) # du plus proche au plus loin : ce qui est caché ne coûte presque rien
		var bo := PackedFloat32Array(); for q: Array in _choix: if ((Vector2(q[0]) + Vector2(0.5, 0.5)) * CASE + origine).distance_to(ici) < portee_ombre + 60.0 and _boites.has(q[0]): bo.append_array(_boites[q[0]])
		if bo.size(): _mm_ombre.visible_instance_count = -1; _mm_ombre.instance_count = bo.size() / 20; _mm_ombre.buffer = bo
		else: _mm_ombre.visible_instance_count = 0
		_vues.clear(); for i in _choix.size(): _vues.append((Vector2(_choix[i][0]) + Vector2(0.5, 0.5)) * CASE + origine)
		_neufs.clear(); var vus := {}; var change := [[], [], []]
		for i in _choix.size():
			var q: Array = _choix[i]
			for m: String in _habitants[q[0]]: # près : le vrai modèle ; plus loin : le même, allégé
				var rang := 0 if q[1] < _lim(m) else 1 if q[1] < _lim2(m) else 2
				if rang == 2: continue
				if not vus.has(m): vus[m] = [[], [], 0, 0]
				vus[m][rang].append(_cases[m][q[0]]); vus[m][2 + rang] |= 1 << (i % 63)
		for m: String in vus: if not _pareil(m, vus[m][0], vus[m][1]): change[_famille(m)].append([m, vus[m][0], vus[m][1]])
		for m: String in _contenu: if not vus.has(m) and not _pareil(m, [], []): change[2].append([m, [], []])
		for m: String in vus: _neufs[_noeuds_mm[m]] = vus[m][2]; if _milieux.has(m): _neufs[_milieux[m][1]] = vus[m][3]
		for g: Array in change: g.reverse()
		_petits = change[2].size(); _file = change[2] + change[1] + change[0] # servi par la fin : d'abord les bâtiments, du plus proche au plus loin, puis les arbres
	var envois := 0; var t0 := Time.get_ticks_usec(); var temps := clampf(dt * 120000.0, 2000.0, 5000.0) # quand l'image est lente, on avance davantage à chaque image
	while not _file.is_empty() and (tout or envois < 20 and Time.get_ticks_usec() - t0 < temps):
		var f: Array = _file.pop_back(); envois += 1; _contenu[f[0]] = [_cle(f[1]), _cle(f[2])]; _envoyer(_paquets[f[0]], _noeuds_mm[f[0]], f[1]); if _milieux.has(f[0]): _envoyer(_milieux[f[0]][0], _milieux[f[0]][1], f[2])
	if _file.is_empty():
		_masques = _neufs.duplicate(); _cases_vues = _vues.duplicate(); _mien = -1
		if tout: _fondu = 0.0; _mat_loin.set_shader_parameter("fondu", 0.0)

func _cle(zs: Array) -> PackedInt32Array:
	var p := PackedInt32Array()
	for z: Vector2i in zs: p.append(z.x)
	p.sort(); return p
func _pareil(m: String, a: Array, b: Array) -> bool:
	var v: Array = _contenu.get(m, [PackedInt32Array(), PackedInt32Array()]); return v[0].size() == a.size() and v[1].size() == b.size() and v[0] == _cle(a) and v[1] == _cle(b)
func _famille(m: String) -> int: var f := m.get_slice("_", 0); return 1 if f in ["manguier", "flamboyant", "cocotier", "palmier"] else 2 if LIMITES.has(f) else 0
func _envoyer(mm: MultiMesh, no: MultiMeshInstance3D, zs: Array) -> void:
	var b := PackedFloat32Array()
	for z: Vector2i in zs: b.append_array(_lignes.slice(z.x * 20, (z.x + z.y) * 20))
	var n := b.size() / 20; if n == mm.visible_instance_count and n == 0: return
	if n > mm.instance_count or mm.instance_count > n * 3 + 24: mm.instance_count = n + n / 3 + 4
	if n == 0: no.visible = false
	if n: b.resize(mm.instance_count * 20); mm.buffer = b
	mm.visible_instance_count = n

## Chaque image : seuls les modèles présents dans le champ de la caméra (ou tout près, pour leur ombre) sont dessinés.
var _vues := PackedVector2Array()
var _cases_vues := PackedVector2Array()
var _neufs := {}
var _mien := -1
## Le détail est réservé à ce qui se voit : les maisons basses et les arbres redeviennent simples plus tôt que les immeubles (mêmes seuils dans loin.gdshader).
const BAS := 0.62
const ARBRES := 0.6
func _portee(modele: String) -> float:
	var f := modele.get_slice("_", 0); if LIMITES.has(f): return minf(rayon, LIMITES[f])
	if f in ["manguier", "flamboyant", "cocotier"] or modele == "palmier_royal": return rayon * ARBRES
	return rayon * BAS if fiches[modele][5] else rayon
const BAS_MILIEU := 0.85
const ARBRES_MILIEU := 0.62
var _lims := {}
func _lim(m: String) -> float:
	if not _lims.has(m): _lims[m] = _portee(m)
	return _lims[m]
func _lim2(m: String) -> float:
	if not _milieux.has(m): return 0.0
	return milieu * (ARBRES_MILIEU if _famille(m) == 1 else BAS_MILIEU if fiches[m][5] else 1.0)
const LIMITES := {"lampe": 130.0, "poteau": 130.0, "cable": 130.0, "feu": 170.0, "kiosque": 130.0, "v": 130.0, "herbe": 95.0, "haie": 120.0, "moto": 110.0, "panneau": 150.0}
var _liste: Array = []
func _tous() -> Array:
	if _liste.is_empty(): _liste = _noeuds_mm.values() + _milieux.values().map(func(x: Array) -> Node: return x[1])
	return _liste
func regarder(c: Camera3D) -> void:
	if not _file.is_empty(): # pendant une recomposition, tout reste affiché
		if _mien != -2: _mien = -2; for no: MultiMeshInstance3D in _tous(): no.visible = no.multimesh.visible_instance_count > 0
		return
	var o := Vector2(c.global_position.x, c.global_position.z); var av := Vector2(-c.global_basis.z.x, -c.global_basis.z.z).normalized(); var dr := Vector2(-av.y, av.x); var s := get_viewport().get_visible_rect().size; var t := tan(deg_to_rad(c.fov * 0.5)) * s.x / s.y; var mar := 36.0 * sqrt(1.0 + t * t); var ma := 0
	for i in _cases_vues.size():
		var r := _cases_vues[i] - o; var f := r.dot(av); if r.length_squared() < 4900.0 or f > -36.0 and absf(r.dot(dr)) < f * t + mar: ma |= 1 << (i % 63)
	if ma == _mien: return
	_mien = ma; for no: MultiMeshInstance3D in _masques: no.visible = _masques[no] & ma != 0

## Obstacles d'un modèle : la forme réelle du bâtiment à hauteur de voiture (outils/solides.py), jamais son encombrement : ni auvent, ni parvis, ni cour ne bloque.
func _forme(modele: String) -> Variant:
	if _solides_de.has(modele):
		return (_solides_de[modele] as Array).map(func(q: Array) -> Array: var x := BoxShape3D.new(); x.size = Vector3(q[2] - q[0], q[4], q[3] - q[1]); return [x, Vector3((q[0] + q[2]) / 2.0, q[4] / 2.0, (q[1] + q[3]) / 2.0)])
	var e: Array = fiches[modele]; var f := modele.get_slice("_", 0); var r := 0.0
	match f:
		"herbe", "haie", "pirogue", "cable": return null
		"lampe", "feu", "poteau": r = 0.14
		"manguier", "flamboyant", "cocotier", "palmier": r = 0.26
	if r > 0: var c := CylinderShape3D.new(); c.radius = r; c.height = 6.0; return [[c, Vector3(0, 3, 0)]]
	var b := BoxShape3D.new(); b.size = Vector3(e[2] - e[0], e[4], e[3] - e[1]); var o := Vector3((e[0] + e[2]) / 2.0, e[4] / 2.0, -(e[1] + e[3]) / 2.0)
	return [[b, o]]

## Le bout de la carte se voit : un mur d'enceinte à terre, des bouées dans l'eau ; jamais d'obstacle invisible.
func _limites() -> void:
	var a := origine + Vector2(6, 6); var b := origine + etendue - Vector2(6, 6); var corps := StaticBody3D.new(); corps.name = "Limites"; corps.collision_layer = 2; add_child(corps); var murs: Array[Transform3D] = []; var bouees: Array[Transform3D] = []; var long: float = fiches.cloture[2] - fiches.cloture[0]
	for q in [[(a.x + b.x) / 2, a.y, b.x - a.x, 0.6], [(a.x + b.x) / 2, b.y, b.x - a.x, 0.6], [a.x, (a.y + b.y) / 2, 0.6, b.y - a.y], [b.x, (a.y + b.y) / 2, 0.6, b.y - a.y]]:
		var s := CollisionShape3D.new(); var f := BoxShape3D.new(); f.size = Vector3(q[2], 30, q[3]); s.shape = f; s.position = Vector3(q[0], 15, q[1]); corps.add_child(s)
		var x: bool = q[2] > q[3]; var n := ceili(maxf(q[2], q[3]) / long); var d := Vector2(q[0], q[1]) - (Vector2(q[2], 0) if x else Vector2(0, q[3])) / 2
		for i in n:
			var p := d + (Vector2(1, 0) if x else Vector2(0, 1)) * (i + 0.5) * long; var w := Vector3(p.x, 0, p.y)
			if eau(w) > 1.0: murs.append(Transform3D(Basis(Vector3.UP, 0.0 if x else PI / 2) * Basis.from_scale(Vector3(1.0, 1.25, 1.0)), w))
			elif i % 4 == 0: bouees.append(Transform3D(Basis(), w - Vector3(0, 0.55, 0)))
	var bo := SphereMesh.new(); bo.radius = 0.55; bo.height = 1.3; bo.radial_segments = 12; bo.rings = 6; var mb := StandardMaterial3D.new(); mb.albedo_color = Color("#e8541c"); mb.roughness = 0.45; bo.material = mb
	for q: Array in [[Matieres.maille("cloture"), murs, true], [bo, bouees, false]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = q[2]; mm.use_custom_data = q[2]; mm.mesh = q[0]; mm.instance_count = q[1].size()
		for i in mm.instance_count:
			mm.set_instance_transform(i, q[1][i]); if q[2]: mm.set_instance_color(i, Color.WHITE); mm.set_instance_custom_data(i, Color(0.9, 0.87, 0.8, 0.5))
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(mi)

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

## La même, sans marches d'escalier : le fond descend en pente douce pour celui qui entre dans l'eau.
func rive(p: Vector3) -> float:
	if lire(p).x < 1.5: return 99.0
	var q := (Vector2(p.x, p.z) - origine) / _pas_zone - Vector2(0.5, 0.5); var b := q.floor(); var f := q - b; var w := zones.get_width() - 1; var h := zones.get_height() - 1
	var v := func(i: int, j: int) -> float: return zones.get_pixel(clampi(int(b.x) + i, 0, w), clampi(int(b.y) + j, 0, h)).r
	return (128.0 - lerpf(lerpf(v.call(0, 0), v.call(1, 0), f.x), lerpf(v.call(0, 1), v.call(1, 1), f.x), f.y) * 255.0) / 4.0

## Direction de la rue sous un point, dans le sens de la marche ; nul dans un carrefour.
func sens(p: Vector3, cap: Vector3) -> Vector2:
	var c := lire(p); if c.x > 0 or fmod(c.w, 32.0) < 9.0: return Vector2.ZERO
	var g := Vector2(lire(p + Vector3(2.5, 0, 0)).z - lire(p - Vector3(2.5, 0, 0)).z, lire(p + Vector3(0, 0, 2.5)).z - lire(p - Vector3(0, 0, 2.5)).z)
	if g.length() < 3.0 or g.length() > 7.5: return Vector2.ZERO
	var d := Vector2(-g.y, g.x).normalized(); return d if d.dot(Vector2(cap.x, cap.z)) > 0 else -d

## Chemin par les rues d'un point à un autre.
var _graphe: AStar2D
func itineraire(a: Vector2, b: Vector2) -> PackedVector2Array:
	if _graphe == null:
		_graphe = AStar2D.new(); for i in noeuds.size(): _graphe.add_point(i, Vector2(noeuds[i][0], noeuds[i][1]))
		for t: Dictionary in troncons: _graphe.connect_points(t.a, t.b)
	var ka := _accroche(a); var kb := _accroche(b); var ta: Dictionary = troncons[ka.x]; var tb: Dictionary = troncons[kb.x]
	if ka.x == kb.x: var q: PackedVector2Array = ta.p.slice(mini(ka.y, kb.y), maxi(ka.y, kb.y) + 1); if ka.y > kb.y: q.reverse(); return q
	var mieux := INF; var out := PackedVector2Array()
	for u: int in [ta.a, ta.b]:
		for w: int in [tb.a, tb.b]:
			var ids := _graphe.get_id_path(u, w); if ids.is_empty(): continue
			var l: PackedVector2Array = ta.p.slice(0, ka.y + 1) if u == ta.a else ta.p.slice(ka.y); if u == ta.a: l.reverse()
			for i in ids.size() - 1: l.append_array(_troncon(ids[i], ids[i + 1]))
			var f: PackedVector2Array = tb.p.slice(0, kb.y + 1) if w == tb.a else tb.p.slice(kb.y); if w == tb.b: f.reverse()
			l.append_array(f); var d := 0.0; for i in l.size() - 1: d += l[i].distance_to(l[i + 1])
			if d < mieux: mieux = d; out = l
	return out
func _troncon(a: int, b: int) -> PackedVector2Array: # le plus court entre deux carrefours voisins
	var m := PackedVector2Array(); for t: Dictionary in troncons: if (t.a == a and t.b == b or t.a == b and t.b == a) and (m.is_empty() or t.p.size() < m.size()): m = t.p.duplicate(); if t.a == b: m.reverse()
	return m
func _accroche(q: Vector2) -> Vector2i: # tronçon et point les plus proches
	var m := INF; var r := Vector2i.ZERO
	for k in troncons.size(): for i in troncons[k].p.size(): var d := q.distance_squared_to(troncons[k].p[i]); if d < m: m = d; r = Vector2i(k, i)
	return r

## Point de route le plus proche, dans la bonne voie, avec sa direction.
func _hors_rond(c: Vector2) -> bool: # jamais au milieu d'un rond-point
	for n: Array in noeuds: if n[2] and c.distance_to(Vector2(n[0], n[1])) < n[2] + 8.0: return false
	return true
func retour(p: Vector3, cap: Vector3) -> Transform3D:
	var q := Vector2(p.x, p.z); var mieux := INF; var ou := q; var dir := Vector2.UP; var l := 8.0
	for t: Dictionary in troncons:
		for i in t.p.size() - 1:
			var c := Geometry2D.get_closest_point_to_segment(q, t.p[i], t.p[i + 1]); var d := q.distance_squared_to(c)
			if d < mieux and _hors_rond(c): mieux = d; ou = c; dir = (t.p[i + 1] - t.p[i]).normalized(); l = t.l
	if dir.dot(Vector2(cap.x, cap.z)) < 0: dir = -dir
	ou += Vector2(-dir.y, dir.x) * l * 0.5
	return Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.y)), Vector3(ou.x, 0.05, ou.y))

## Rayon des vrais modèles autour du joueur, selon la qualité.
func portee(r: float) -> void: if r != rayon: rayon = r; milieu = 100.0 if r <= 65.0 else maxf(150.0, r * 1.15); _lims.clear(); _centre = Vector2.INF; _fondu = 0.0; _file.clear()
func nuit(v: float) -> void: _mat_loin.set_shader_parameter("nuit", v)
