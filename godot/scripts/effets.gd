class_name Effets extends Node3D
## L'air de la ville : vent visible, rochers, et bouffées de particules en volume. Chaque effet tient en un seul dessin, calculé par la carte graphique.
var jeu: Node3D
var _vent: MultiMeshInstance3D
var _rochers: MultiMeshInstance3D
var _boum: Array[MultiMeshInstance3D] = []
var _ages: Array[float] = [9.0, 9.0, 9.0]
var _tour := 0
var _brise := AudioStreamPlayer.new()

static func grille(maille: Mesh, mat: Material, n: int, graine: int) -> MultiMeshInstance3D:
	var r := RandomNumberGenerator.new(); r.seed = graine; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = maille; mm.instance_count = n; mm.custom_aabb = AABB(Vector3(-9000, -60, -9000), Vector3(18000, 200, 18000))
	for i in n: mm.set_instance_transform(i, Transform3D.IDENTITY); mm.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), r.randf()))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.layers = 2; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; return mi

func _ready() -> void:
	var ru := PlaneMesh.new(); ru.size = Vector2.ONE; ru.subdivide_width = 9; _vent = grille(ru, Matieres.shader("vent"), 110, 7); add_child(_vent)
	var ro := SphereMesh.new(); ro.radius = 0.5; ro.height = 1.0; ro.radial_segments = 9; ro.rings = 5; var m := Matieres.shader("rochers"); var so := Matieres.shader("sol"); for u: String in ["carte", "zones", "origine", "etendue"]: m.set_shader_parameter(u, so.get_shader_parameter(u))
	_rochers = grille(ro, m, 700, 11); _rochers.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; add_child(_rochers); var q := QuadMesh.new()
	for i in 3: var s := ShaderMaterial.new(); s.shader = load("res://shaders/eclats.gdshader"); var b := grille(q, s, 220, 20 + i); b.multimesh.custom_aabb = AABB(Vector3(-7, -3, -7), Vector3(14, 12, 14)); b.visible = false; add_child(b); _boum.append(b)
	_brise.stream = Voiture._boucle("brise"); _brise.volume_db = -34; add_child(_brise); _brise.play()

func niveau(n: int) -> void: _vent.visible = n > 0; _rochers.visible = n > 1; _rochers.multimesh.visible_instance_count = [0, 0, 260, 420, 560, 700, 700][n]; _rochers.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if n > 3 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _riche = n > 1
var _riche := true
func eclairer(c: Color, nuit: float) -> void: Matieres.shader("vent").set_shader_parameter("lumiere", c.lerp(Color(0.16, 0.18, 0.24), clampf(nuit * 1.1, 0, 1)))

## Bouffée discrète : grains fins et volutes légères. « feu » : lueur brève au départ (turbo, étincelles).
func exploser(ou: Vector3, force: float, teinte: Color, feu := Color.BLACK) -> void:
	if not _riche or ou.distance_squared_to(jeu.camera.global_position) > 3600: return
	var b := _boum[_tour]; _ages[_tour] = 0.0; _tour = (_tour + 1) % 3; b.position = ou; b.visible = true; b.reset_physics_interpolation(); var m: ShaderMaterial = b.material_override; m.set_shader_parameter("force", force); m.set_shader_parameter("couleur", teinte); m.set_shader_parameter("feu", feu); m.set_shader_parameter("age", 0.0)

var _chauffe := 4 # dessinées une fois, invisibles, pendant le chargement : pas d'arrêt au premier choc
func _process(dt: float) -> void:
	if _chauffe > 0:
		_chauffe -= 1
		for b in _boum: b.visible = _chauffe > 0; b.position = jeu.camera.global_position - jeu.camera.global_basis.z * 6.0; b.material_override.set_shader_parameter("force", 0.0); b.material_override.set_shader_parameter("age", 0.5)
		return
	for i in 3:
		if not _boum[i].visible: continue
		_ages[i] += dt; if _ages[i] > 1.7: _boum[i].visible = false
		else: (_boum[i].material_override as ShaderMaterial).set_shader_parameter("age", _ages[i])
	var p: Vector3 = jeu.camera.global_position; var t := Time.get_ticks_msec() / 1000.0; var g := 0.5 + 0.5 * sin((p.x * 0.82 + p.z * 0.57) * 0.11 - t * 0.9); _brise.volume_db = lerpf(_brise.volume_db, -36.0 + 14.0 * g * (1.0 if jeu.pieton.actif else 0.5), minf(1, dt * 2))
