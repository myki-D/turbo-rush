class_name Voiture extends CharacterBody3D
## Conduite reprise du jeu web : boîte à six rapports, nitro, dérapage, sauts. Unités : mètres et secondes.
signal choc(force: float)
signal contact(corps: Object, normale: Vector3, force: float)

const RAPPORTS := [0.2, 0.36, 0.53, 0.7, 0.86, 1.0]
const PESANTEUR := 17.0
## Trois façons de conduire. lacet : rotation maximale, lateral : tenue en virage, volant : rapidité, aide : garde la voiture dans la rue.
const CONDUITES := {
	"Facile": {vmax = 0.56, accel = 0.60, lacet = 1.55, lateral = 21.0, volant = 3.4, adherence = 1.6, aide = 1.0},
	"Normale": {vmax = 0.78, accel = 0.8, lacet = 2.1, lateral = 32.0, volant = 4.2, adherence = 1.2, aide = 0.45},
	"Sport": {vmax = 1.0, accel = 1.0, lacet = 9.0, lateral = 999.0, volant = 5.0, adherence = 1.0, aide = 0.0},
}
var conduite := "Facile": set = regler

## Fiche de la voiture en cours (donnees/voitures.json).
var fiche := {}
var vmax_base := 70.0
var accel := 52.0
var adherence := 7.5
var braquage := 3.1
var rayon := 0.395
var ton := 1.0

var quartier: Quartier
var gaz := 0.0
var frein := false
var volant := 0.0
var frein_main := false
var nitro_on := false

var nitro := 0.6
var rapport := 0
var regime := 0.25
var passage := 0.0
var distance := 0.0
var derape := false
var glisse := 0.0
var sur_route := true
var en_air := false
var temps_air := 0.0
var teinte := Color("#c9b48a"): set = peindre

static var _fiches: Array = []

var _braq := 0.0
var _cote := 0.0
var _bute := 0.0 # temps passé le nez contre un obstacle
var _tangage := 0.0
var _v_tang := 0.0 # vitesses des ressorts de la caisse
var _v_roul := 0.0
var arriere := INF # distance de l'obstacle derrière, en marche arrière
var _bip_t := 0.0
var _appui := 0.0 # la pédale de frein s'enfonce en un quart de seconde
var _roulis := 0.0
var _av := 0.0
var _montee := 0.0
var _envol := false
var _haut := 0.0
var _nez := 0.0
var _devers := 0.0
var _rot := 0.0
var _roues: Array[Node3D] = []
var _trains: Array[Node3D] = [] # roues gauches, roues droites : deux exemplaires d'un même dessin
var _caisse: Node3D
var _peinture: ShaderMaterial
var _stop: StandardMaterial3D
var _phares: Array[SpotLight3D] = []
var _fumees: Array[GPUParticles3D] = []
var _etincelles := GPUParticles3D.new()
var _traces: MultiMesh
var _trace_n := 0
var _trace_p: Array = [Vector3.INF, Vector3.INF]
var _son := {}
var _forme := CollisionShape3D.new()

func _ready() -> void:
	collision_layer = 4; collision_mask = 3
	floor_max_angle = deg_to_rad(42); floor_snap_length = 0.35; safe_margin = 0.04; max_slides = 5; wall_min_slide_angle = 0.0
	add_child(_forme); _effets(); _sons()
	if fiche.is_empty(): changer("t2")

static func fiches() -> Array:
	if _fiches.is_empty(): _fiches = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/voitures.json"))
	return _fiches

static func presente(cle: String) -> bool: return ResourceLoader.exists("res://modeles/voitures/%s.glb" % cle)

static func trouver(cle: String) -> Dictionary:
	for f: Dictionary in fiches():
		if f.cle == cle: return f
	return fiches()[1]

## Change de voiture sans s'arrêter : modèle, gabarit et caractéristiques.
func changer(cle: String, couleur := "") -> void:
	fiche = trouver(cle)
	regler(conduite); braquage = fiche.braquage; rayon = fiche.rayon; ton = clampf(1.28 - 0.18 * fiche.masse, 0.85, 1.12); teinte = Color(couleur if couleur else fiche.couleur)
	var b: Array = fiche.boite; var av := -float(b[4]); var ar := -float(b[1]); var e: float = fiche.essieu; var h: float = b[5]; var f := ConvexPolygonShape3D.new(); var p := PackedVector3Array()
	for x in [-0.93, 0.93]: # avant et arrière relevés pour monter sur les tremplins
		for q in [Vector2(-e - 0.2, 0), Vector2(e + 0.2, 0), Vector2(av, 0.45), Vector2(ar, 0.45), Vector2(av + 0.05, h * 0.6), Vector2(ar - 0.05, h * 0.6), Vector2(-0.6, h), Vector2(ar - 0.5, h)]: p.append(Vector3(x, q.y, q.x))
	f.points = p; _forme.shape = f
	for i in 2: _phares[i].position.z = av + 0.05; _fumees[i].position.z = e + 0.1
	_modele()

func regler(c: String) -> void:
	conduite = c if CONDUITES.has(c) else "Facile"; if fiche.is_empty(): return
	var k: Dictionary = CONDUITES[conduite]; vmax_base = fiche.vmax * k.vmax; accel = fiche.accel * k.accel; adherence = fiche.adherence * k.adherence

func _modele() -> void:
	for n in _roues + _trains: remove_child(n); n.queue_free()
	_roues.clear(); _trains.clear()
	if _caisse: remove_child(_caisse); _caisse.queue_free()
	var scene: Node3D = load("res://modeles/voitures/%s.glb" % (fiche.cle if presente(fiche.cle) else "t2")).instantiate()
	_caisse = Node3D.new(); _caisse.name = "Caisse"; add_child(_caisse)
	_peinture = Matieres.shader("peinture").duplicate(); peindre(teinte)
	var vernis := func(c: Color, r := 0.12, m := 0.1) -> StandardMaterial3D:
		var x := Matieres.couleur(c, r, m); x.clearcoat_enabled = true; x.clearcoat = 1.0; x.clearcoat_roughness = 0.03; return x
	var lum := func(c: Color, e: float) -> StandardMaterial3D:
		var x := Matieres.couleur(c, 0.2); x.emission_enabled = true; x.emission = c; x.emission_energy_multiplier = e; return x
	_stop = lum.call(Color("#c4040a"), 0.35)
	var vitre := Matieres.couleur(Color(0.03, 0.045, 0.05, 0.38), 0.03, 0.0); vitre.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; vitre.metallic_specular = 0.9; vitre.clearcoat_enabled = true; vitre.clearcoat_roughness = 0.0
	Matieres.habiller(scene, {"peinture": _peinture, "toit": vernis.call(Color(0.02, 0.02, 0.023)), "laque": vernis.call(Color(0.015, 0.016, 0.018)), "vitre": vitre, "feu_rouge": _stop, "feu_blanc": lum.call(Color("#eef4ff"), 2.2), "chrome": Matieres.couleur(Color("#e4e8ee"), 0.07, 1.0), "optique": Matieres.couleur(Color("#aab4c2"), 0.08, 0.7),
		"alu": Matieres.couleur(Color("#b8bdc4"), 0.3, 0.9), "jante": Matieres.couleur(Color("#2b2d31"), 0.28, 0.8), "jante_usinee": Matieres.couleur(Color("#c8ccd4"), 0.2, 0.95), "pneu": Matieres.couleur(Color("#121213"), 0.86), "plastique": Matieres.couleur(Color("#161617"), 0.62), "noir": Matieres.couleur(Color("#08080a"), 0.7)})
	for n: Node3D in scene.find_children("*", "MeshInstance3D", true, false):
		n.owner = null
		n.get_parent().remove_child(n)
		(n as VisualInstance3D).layers = 2 # invisible pour la sonde de reflets
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if n.name.begins_with("Ombre") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # une silhouette simple porte l'ombre
		if n.name.begins_with("Roue"):
			var pivot := Node3D.new(); pivot.position = n.position; n.position = Vector3.ZERO
			pivot.set_meta("base", pivot.position); var axe := Node3D.new(); pivot.add_child(axe); add_child(pivot); _roues.append(pivot); var cote := (_roues.size() - 1) % 2
			if _trains.size() <= cote:
				var me: Mesh = (n as MeshInstance3D).mesh.duplicate(); for i in me.get_surface_count(): me.surface_set_material(i, (n as MeshInstance3D).get_active_material(i))
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = me; mm.instance_count = 2; mm.custom_aabb = AABB(Vector3(-2, -1, -3.5), Vector3(4, 3, 7)); var tr := MultiMeshInstance3D.new(); tr.multimesh = mm; tr.layers = 2; tr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(tr); _trains.append(tr)
			n.free()
		else: _caisse.add_child(n)
	_habitacle(); scene.free(); for i in 4: _trains[i % 2].multimesh.set_instance_transform(i / 2, _roues[i].transform)

## Ce qu'on voit derrière les vitres : planche de bord, volant, sièges, conducteur. Un seul maillage.
func _habitacle() -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var h: float = float(fiche.boite[5]) - 1.88; var l := float(fiche.boite[3]) / 1.169
	var piece := func(m: PrimitiveMesh, c: Color, o: Vector3, r := Vector3.ZERO) -> void:
		var a := m.get_mesh_arrays(); var b := Basis.from_euler(r); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		for i: int in a[Mesh.ARRAY_INDEX]: st.set_color(c.srgb_to_linear()); st.set_normal(b * n[i]); st.add_vertex((b * v[i] + o) * Vector3(l, 1, 1) + Vector3(0, h, 0))
	var bloc := func(t: Vector3) -> BoxMesh: var m := BoxMesh.new(); m.size = t; return m
	var gelule := func(r: float, ht: float) -> CapsuleMesh: var m := CapsuleMesh.new(); m.radius = r; m.height = ht; m.radial_segments = 12; m.rings = 3; return m
	var noir := Color("#1b1c1f"); var cuir := Color("#6b4a34"); var gris := Color("#3a3d42")
	piece.call(bloc.call(Vector3(1.36, 0.16, 0.34)), noir, Vector3(0, 1.10, -1.02), Vector3(0.12, 0, 0)); piece.call(bloc.call(Vector3(0.42, 0.17, 0.02)), Color("#27506b"), Vector3(0.02, 1.23, -0.88), Vector3(-0.2, 0, 0)); piece.call(bloc.call(Vector3(0.30, 0.12, 0.02)), Color("#2d5a74"), Vector3(-0.38, 1.21, -0.90), Vector3(-0.2, 0, 0))
	for x: float in [-0.38, 0.38]: # dossier, coussin, appuie-tête
		piece.call(bloc.call(Vector3(0.50, 0.62, 0.13)), cuir, Vector3(x, 1.10, -0.22), Vector3(-0.2, 0, 0)); piece.call(bloc.call(Vector3(0.27, 0.17, 0.10)), cuir.lightened(0.08), Vector3(x, 1.50, -0.14), Vector3(-0.2, 0, 0))
	piece.call(bloc.call(Vector3(1.24, 0.5, 0.13)), cuir, Vector3(0, 1.10, 1.98), Vector3(-0.25, 0, 0))
	var tore := TorusMesh.new(); tore.inner_radius = 0.155; tore.outer_radius = 0.185; tore.rings = 20; tore.ring_segments = 6; piece.call(tore, noir, Vector3(-0.38, 1.13, -0.74), Vector3(1.15, 0, 0)); piece.call(bloc.call(Vector3(0.30, 0.03, 0.07)), gris, Vector3(-0.38, 1.13, -0.74), Vector3(1.15, 0, 0))
	var peau := Color("#5a3a28"); var polo := Color("#e6e2d8") # le conducteur, mains sur le volant
	piece.call(gelule.call(0.17, 0.62), polo, Vector3(-0.38, 1.05, -0.36), Vector3(-0.12, 0, 0)); piece.call(gelule.call(0.105, 0.25), peau, Vector3(-0.38, 1.47, -0.34)); piece.call(gelule.call(0.112, 0.20), Color("#15110f"), Vector3(-0.38, 1.53, -0.32))
	for s: float in [-1.0, 1.0]: piece.call(gelule.call(0.055, 0.34), polo, Vector3(-0.38 + s * 0.21, 1.15, -0.44), Vector3(0.75, 0, 0)); piece.call(gelule.call(0.043, 0.32), peau, Vector3(-0.38 + s * 0.19, 1.10, -0.62), Vector3(1.35, 0, 0))
	var mt := StandardMaterial3D.new(); mt.vertex_color_use_as_albedo = true; mt.roughness = 0.75; var n := MeshInstance3D.new(); n.mesh = st.commit(); n.material_override = mt; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.layers = 2; _caisse.add_child(n)

func peindre(c: Color) -> void:
	teinte = c
	if _peinture: _peinture.set_shader_parameter("teinte", c)

func _effets() -> void:
	var boule := StandardMaterial3D.new()
	boule.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; boule.vertex_color_use_as_albedo = true; boule.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; boule.proximity_fade_enabled = true; boule.proximity_fade_distance = 0.7; boule.roughness = 1.0; boule.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	var grad := Gradient.new(); grad.set_color(0, Color(1, 1, 1, 0.55)); grad.set_color(1, Color(1, 1, 1, 0)); grad.add_point(0.45, Color(1, 1, 1, 0.28))
	var tex := GradientTexture2D.new(); tex.gradient = grad; tex.fill = GradientTexture2D.FILL_RADIAL; tex.fill_from = Vector2(0.5, 0.5); tex.fill_to = Vector2(0.98, 0.5); tex.width = 96; tex.height = 96
	boule.albedo_texture = tex
	for x in [-0.85, 0.85]:
		var g := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); var q := QuadMesh.new(); q.material = boule
		m.direction = Vector3(0, 1, 0.6); m.spread = 28; m.initial_velocity_min = 0.6; m.initial_velocity_max = 2.4; m.gravity = Vector3(0, 0.7, 0); m.damping_min = 0.6; m.damping_max = 1.4; m.scale_min = 0.9; m.scale_max = 1.7; m.angle_max = 360; m.angular_velocity_max = 40
		var cs := Curve.new(); cs.add_point(Vector2(0, 0.35)); cs.add_point(Vector2(1, 1)); cs.max_value = 2.6; cs.set_point_value(1, 2.6); var ct := CurveTexture.new(); ct.curve = cs; m.scale_curve = ct
		var ga := Gradient.new(); ga.set_color(0, Color(1, 1, 1, 0.75)); ga.set_color(1, Color(1, 1, 1, 0)); var gt := GradientTexture1D.new(); gt.gradient = ga; m.color_ramp = gt
		g.process_material = m; g.draw_pass_1 = q; g.amount = 48; g.lifetime = 1.3; g.local_coords = false; g.emitting = false; g.position = Vector3(x, 0.25, 1.5); g.visibility_aabb = AABB(Vector3(-20, -5, -20), Vector3(40, 20, 40)); g.layers = 2; add_child(g); _fumees.append(g)
	var em := ParticleProcessMaterial.new(); em.direction = Vector3(0, 1, 0); em.spread = 75; em.initial_velocity_min = 2.5; em.initial_velocity_max = 8.0; em.gravity = Vector3(0, -14, 0); em.scale_min = 0.5; em.scale_max = 1.2; var eg := Gradient.new(); eg.set_color(0, Color(1.0, 0.85, 0.5)); eg.set_color(1, Color(1.0, 0.25, 0.05, 0.0)); var et := GradientTexture1D.new(); et.gradient = eg; em.color_ramp = et
	var eq := QuadMesh.new(); eq.size = Vector2(0.03, 0.16); var es := StandardMaterial3D.new(); es.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; es.vertex_color_use_as_albedo = true; es.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; es.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; es.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; es.albedo_color = Color(3, 2.4, 1.6); eq.material = es
	_etincelles.process_material = em; _etincelles.draw_pass_1 = eq; _etincelles.amount = 40; _etincelles.lifetime = 0.55; _etincelles.one_shot = true; _etincelles.explosiveness = 0.95; _etincelles.emitting = false; _etincelles.top_level = true; _etincelles.layers = 2; _etincelles.visibility_aabb = AABB(Vector3(-8, -4, -8), Vector3(16, 12, 16)); add_child(_etincelles)
	_traces = MultiMesh.new(); _traces.transform_format = MultiMesh.TRANSFORM_3D; var pm := PlaneMesh.new(); pm.size = Vector2(0.24, 1.0)
	var tm := StandardMaterial3D.new(); tm.albedo_color = Color(0.02, 0.02, 0.02, 0.5); tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; tm.roughness = 0.7; tm.render_priority = -1; pm.material = tm
	_traces.mesh = pm; _traces.instance_count = 900; _traces.visible_instance_count = 0; _traces.custom_aabb = AABB(Vector3(-2000, -5, -2000), Vector3(4000, 20, 4000))
	var tr := MultiMeshInstance3D.new(); tr.multimesh = _traces; tr.top_level = true; tr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(tr)
	for x in [-0.66, 0.66]:
		var l := SpotLight3D.new(); l.position = Vector3(x, 0.95, -2.3); l.rotation.x = deg_to_rad(-4); l.spot_range = 70; l.spot_angle = 32; l.spot_attenuation = 0.8; l.light_energy = 60; l.light_color = Color("#fff2d8"); l.visible = false; add_child(l); _phares.append(l)

func _sons() -> void:
	for n in ["moteur", "pneus", "vent", "choc", "klaxon"]:
		var a := AudioStreamPlayer.new(); var w: AudioStreamWAV = load("res://sons/%s.wav" % n)
		if n not in ["choc", "klaxon"]: w = w.duplicate(); w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = int(w.get_length() * w.mix_rate)
		a.stream = w; a.volume_db = -60.0 if n != "klaxon" else -9.0; add_child(a); _son[n] = a
		if n not in ["choc", "klaxon"]: a.play()
	var b := AudioStreamWAV.new(); var d := PackedByteArray(); d.resize(3600); b.format = AudioStreamWAV.FORMAT_16_BITS; b.mix_rate = 22050
	for i in 1800: d.encode_s16(i * 2, int(sin(i * TAU * 1050.0 / 22050.0) * 9000.0 * minf(1.0, minf(i, 1800 - i) / 120.0)))
	b.data = d; var ab := AudioStreamPlayer.new(); ab.stream = b; ab.volume_db = -13.0; add_child(ab); _son.bip = ab

func phares(on: bool) -> void:
	for l in _phares: l.visible = on

func vitesse_kmh() -> float: return Vector2(velocity.x, velocity.z).length() * 3.6

func placer(t: Transform3D) -> void:
	global_transform = t; velocity = Vector3.ZERO; rapport = 0; regime = 0.25; _haut = 0; reset_physics_interpolation()

func _physics_process(dt: float) -> void:
	var av := -global_basis.z; var dr := global_basis.x
	var vh := Vector3(velocity.x, 0, velocity.z); var vf := vh.dot(av); var vl := vh.dot(dr); var vf0 := vf
	var k: Dictionary = CONDUITES[conduite]; _braq = lerpf(_braq, volant, 1.0 - exp(-dt * k.volant * (2.6 if absf(volant) < absf(_braq) else 1.9))) if absf(volant - _braq) > 0.002 else volant # le volant s'enroule en douceur et revient plus vite
	en_air = not is_on_floor() or _envol
	if en_air:
		temps_air += dt; rotate_y(-_braq * 1.1 * dt); velocity.y -= PESANTEUR * dt
		if nitro_on and nitro > 0: velocity += av * 9.0 * dt; nitro = maxf(0, nitro - dt * 0.3)
		regime = lerpf(regime, 1.02, minf(1, dt * 3)); derape = false; glisse = 0
	else:
		if temps_air > 0.45: choc.emit(temps_air * 8.0); nitro = minf(1, nitro + temps_air * 0.12)
		temps_air = 0
		sur_route = quartier == null or quartier.sur_route(global_position)
		var vmax := vmax_base; var acc := accel; var adh := adherence
		if not sur_route: vmax *= 0.8; adh *= 0.72; vf -= vf * 0.12 * dt
		if nitro_on and nitro > 0: vmax *= 1.28; acc *= 2.0; nitro = maxf(0, nitro - dt * 0.3)
		else: nitro = minf(1, nitro + dt * (0.05 + (0.16 if derape else 0.0)))
		# boîte : la poussée dépend du rapport et du régime, avec une courte coupure à chaque passage
		var haut := func(i: int) -> float: return RAPPORTS[i] * vmax_base * 1.02
		if passage > 0: passage -= dt
		elif rapport < 5 and vf > haut.call(rapport) * 0.97: rapport += 1; passage = 0.2
		elif rapport > 0 and vf < haut.call(rapport - 1) * 0.62: rapport -= 1
		var bas: float = haut.call(rapport - 1) * 0.6 if rapport else 0.0; var r := clampf((vf - bas) / (haut.call(rapport) - bas), 0, 1)
		regime += (0.25 + 0.75 * clampf(absf(vf) / haut.call(rapport), 0, 1.04) - regime) * minf(1, dt * 12)
		var pousse := acc * 0.46 * pow(RAPPORTS[0] / RAPPORTS[rapport], 0.62) * (0.72 + 0.55 * r - 0.45 * r * r)
		if gaz > 0 and vf >= 0 and passage <= 0: vf += pousse * gaz * dt
		elif gaz > 0 and vf < 0: vf += acc * 0.8 * dt
		if frein:
			_appui = move_toward(_appui, 1.0, dt * 4.5)
			if vf > 3: vf -= (24 + 0.4 * vf) * (0.35 + 0.65 * _appui) * dt
			elif vf > -vmax * 0.18: vf -= acc * 0.3 * dt
		else: _appui = 0.0
		if gaz <= 0 and not frein: vf -= vf * 0.32 * dt
		if vf > vmax: vf -= (vf - vmax) * 2.5 * dt
		vf -= signf(vf) * vf * vf / (vmax_base * vmax_base) * acc * 0.1 * dt
		if frein_main: adh *= 0.35; vf -= vf * 0.25 * dt
		var tient := adherence * 12.5 * (1.3 if frein_main else 1.0) * (1.0 if sur_route else 0.8)
		rotate_y(-_braq * (1.15 if frein_main else 1.0) * clampf(vf / 11.0, -1, 1) * minf(minf(braquage, k.lacet), minf(tient, k.lateral * (1.6 if frein_main else 1.0)) / maxf(6, absf(vf))) * dt)
		if k.aide > 0 and absf(volant) < 0.2 and vf > 6 and quartier and not frein_main: # la voiture se remet doucement dans l'axe de la rue
			var d := quartier.sens(global_position, av); var da := wrapf(atan2(-d.x, -d.y) - rotation.y, -PI, PI) if d != Vector2.ZERO else 0.0
			if absf(da) < 0.55: rotate_y(da * k.aide * 1.5 * dt)
		vf -= absf(_braq) * clampf((absf(vf) - 25) / 30, 0, 1) * vf * 0.3 * dt
		adh *= 1 - 0.3 * clampf(absf(vf) / vmax_base, 0, 1)
		# la glisse se calcule sur l'ancienne direction, puis s'éteint avec l'adhérence
		vl *= exp(-adh * dt); vh = av * vf + dr * vl; glisse = absf(vh.dot(global_basis.x)); derape = glisse > 6.0 and vh.length() > 12
		velocity.x = vh.x; velocity.z = vh.z; velocity.y = maxf(velocity.y, 0) if is_on_floor() and get_floor_normal().y > 0.999 else velocity.y
		velocity.y -= PESANTEUR * dt
	var avant := velocity
	move_and_slide()
	var pente := is_on_floor() and get_floor_normal().y < 0.999
	if pente: _montee = maxf(0, get_real_velocity().y)
	else:
		if is_on_floor() and _montee > 3.0: velocity.y = _montee; global_position.y += 0.02; _envol = true # bout du tremplin : on décolle
		elif is_on_floor(): _envol = false
		_montee = 0.0
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		if absf(c.get_normal().y) < 0.5:
			var f := -avant.dot(c.get_normal())
			if f > 2: touche(f, c.get_position()); contact.emit(c.get_collider(), c.get_normal(), f)
			var t := velocity; t.y = 0 # contre un mur, la voiture se remet dans l'axe au lieu de rester coincée
			if t.length() > 4: var da := wrapf(atan2(-t.x, -t.z) - rotation.y, -PI, PI); if absf(da) < 1.3: rotate_y(da * 0.12)
			break
	_bute = _bute + dt if gaz > 0 and not frein and Vector2(get_real_velocity().x, get_real_velocity().z).length() < 1.2 else maxf(0.0, _bute - dt * 0.7)
	if _bute > 0.3: _contourner(dr, dt)
	elif _bute == 0.0: _cote = 0.0
	if global_position.y < -0.25: global_position.y = 0.03; velocity.y = 0.0 # le sol est plat : poussée dessous, la voiture remonte aussitôt
	if global_position.y < -5: placer(quartier.retour(global_position, av))
	distance += Vector2(velocity.x, velocity.z).length() * dt
	_habillage(dt, vf, (vf - vf0) / dt)

## Nez contre un poteau : la voiture glisse du côté libre au lieu de rester bloquée.
func _contourner(dr: Vector3, dt: float) -> void:
	var nez := -float(fiche.boite[4]); var esp := get_world_3d().direct_space_state; var libre := [false, false]
	for i in 2: var o := to_global(Vector3(-1.05 if i == 0 else 1.05, 0.6, nez + 1.0)); libre[i] = esp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o - global_basis.z * 3.0, 3, [get_rid()])).is_empty()
	if not (libre[0] or libre[1]): return
	if _cote == 0.0 or not libre[0 if _cote < 0 else 1]: _cote = -1.0 if libre[0] and (not libre[1] or volant <= 0) else 1.0 # on garde le même côté jusqu'au bout
	move_and_collide(dr * _cote * 2.6 * dt); rotate_y(-_cote * 0.35 * dt)

## Un choc : bruit, étincelles, secousse.
func touche(f: float, ou: Vector3) -> void:
	choc.emit(f); if f > 3 or not _son.choc.playing: _son.choc.volume_db = linear_to_db(clampf(f / 30, 0.05, 1)); _son.choc.pitch_scale = randf_range(0.85, 1.15); _son.choc.play()
	if f > 5: _etincelles.global_position = ou; _etincelles.amount_ratio = clampf(f / 25.0, 0.25, 1.0); _etincelles.restart()

## Radar de recul : des bips de plus en plus serrés à l'approche d'un obstacle.
func _radar(dt: float, vf: float) -> void:
	if not (frein and vf < -0.3): arriere = INF; return
	var ar := -float(fiche.boite[1]); var esp := get_world_3d().direct_space_state; arriere = INF
	for x: float in [-0.7, 0.0, 0.7]:
		var o := to_global(Vector3(x, 0.7, ar - 0.3)); var r := PhysicsRayQueryParameters3D.create(o, o + global_basis.z * 6.3, 3, [get_rid()]); var t := esp.intersect_ray(r)
		if t: arriere = minf(arriere, o.distance_to(t.position) - 0.3)
	_bip_t -= dt
	if _bip_t <= 0: _bip_t = 0.95 if arriere == INF else clampf(arriere * 0.16, 0.11, 0.8); _son.bip.pitch_scale = 1.0 if arriere == INF else 1.25; _son.bip.play()

func klaxonner() -> void:
	if not _son.klaxon.playing: _son.klaxon.play()

func _habillage(dt: float, vf: float, a: float) -> void:
	# les roues suivent le sol, la caisse repose sur ses ressorts
	var esp := get_world_3d().direct_space_state; var h := []; var roue_y := 0.0
	for p in _roues:
		var b: Vector3 = p.get_meta("base"); var o := to_global(Vector3(b.x, 1.3, b.z)); var r := PhysicsRayQueryParameters3D.create(o, o + Vector3.DOWN * 3.2, 1); var t := esp.intersect_ray(r); h.append(to_local(t.position).y if t else -0.25)
	var vol := en_air
	for i in 4: roue_y += h[i] / 4.0
	var ciblh := 0.0 if vol else roue_y; _haut = lerpf(_haut, ciblh, minf(1, dt * 14))
	var hav := 0.0; var har := 0.0
	for i in 4:
		if (_roues[i].get_meta("base") as Vector3).z < 0: hav += h[i] / 2
		else: har += h[i] / 2
	_nez = lerpf(_nez, clampf(velocity.y * 0.018, -0.3, 0.25) if vol else atan2(hav - har, 2 * float(fiche.essieu)), minf(1, dt * (3.0 if vol else 12.0)))
	_av = lerpf(_av, clampf(a, -30, 30), minf(1, dt * 8)); var pas := minf(dt, 0.033); _v_tang += ((_av * 0.0021 - _tangage) * 95.0 - _v_tang * 11.0) * pas; _tangage += _v_tang * pas # ressorts amortis : la caisse plonge, se cabre et penche
	_v_roul += ((clampf(_braq * absf(vf) * 0.0019, -0.075, 0.075) - _roulis) * 70.0 - _v_roul * 9.5) * pas; _roulis += _v_roul * pas
	_radar(dt, vf)
	_caisse.position.y = _haut; _caisse.rotation = Vector3(_nez + _tangage, 0, _roulis)
	_rot = fposmod(_rot - vf * dt / rayon, TAU)
	for i in 4:
		var p := _roues[i]; var b: Vector3 = p.get_meta("base"); p.position = Vector3(b.x, lerpf(p.position.y, maxf(h[i], -0.12) + b.y, minf(1, dt * 22)), b.z); p.rotation.y = -_braq * 0.5 if b.z < 0 else 0.0
		p.get_child(0).rotation = Vector3(_rot, 0, 0); _trains[i % 2].multimesh.set_instance_transform(i / 2, p.transform * p.get_child(0).transform)
	_stop.emission_energy_multiplier = 7.0 if frein or frein_main else 1.3 if _phares[0].visible else 0.35
	var v := absf(vf); var patine := derape or (frein_main and v > 6) or (gaz > 0.9 and v < 9 and v > 0.5); var pous := not sur_route and v > 7
	for i in 2:
		var g := _fumees[i]; g.emitting = not vol and (patine or pous); (g.process_material as ParticleProcessMaterial).color = Color(0.72, 0.47, 0.31, 0.6) if not sur_route else Color(0.86, 0.86, 0.88, 0.62)
		var q := to_global(Vector3(-0.85 if i == 0 else 0.85, 0.02 + _haut, fiche.essieu))
		if patine and not vol and sur_route:
			var d: Vector3 = _trace_p[i]
			if d == Vector3.INF or d.distance_to(q) > 3: _trace_p[i] = q
			elif d.distance_to(q) > 0.45: _tracer(d, q); _trace_p[i] = q
		else: _trace_p[i] = Vector3.INF
	var rg := ton * lerpf(0.55, 2.35, clampf(regime, 0, 1.05)); _son.moteur.pitch_scale = lerpf(_son.moteur.pitch_scale, rg, minf(1, dt * 14)); _son.moteur.volume_db = lerpf(_son.moteur.volume_db, -17.0 + 7.0 * gaz + 4.0 * clampf(regime, 0, 1) - (8.0 if passage > 0 else 0.0), minf(1, dt * (22 if passage > 0 else 8)))
	_son.pneus.volume_db = lerpf(_son.pneus.volume_db, linear_to_db(clampf((glisse - 4) / 22, 0.0005, 0.4)) if sur_route and not vol else -60.0, minf(1, dt * 12)); _son.vent.volume_db = linear_to_db(clampf(v / vmax_base, 0.001, 1) ** 2 * 0.35 + 0.0005)

func _tracer(a: Vector3, b: Vector3) -> void:
	var d := b - a; var l := d.length(); var z := d / l; var x := Vector3.UP.cross(z).normalized()
	_traces.set_instance_transform(_trace_n % _traces.instance_count, Transform3D(Basis(x, z.cross(x), z * (l + 0.05)), (a + b) / 2 + Vector3.UP * 0.012)); _trace_n += 1; _traces.visible_instance_count = mini(_trace_n, _traces.instance_count)
