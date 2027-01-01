class_name Meteo extends Node3D
## Le temps qu'il fait : averses, sol mouillé, orage lointain.
const MODES := ["Averses", "Beau temps", "Pluie"]
var jeu: Node3D
var mode := "Averses"
var pluie := 0.0 # force de la pluie, de 0 à 1
var ciel := 0.0 # les nuages arrivent avant la pluie
var mouille := 0.0 # le sol sèche lentement
var _tombe := false
var _attente := 210.0
var _vu := -1.0
var _sol := -1.0
var _gouttes := MultiMeshInstance3D.new()
var _mat := ShaderMaterial.new()
var _defile := Vector3.ZERO
var _bruit := AudioStreamPlayer.new()
var _orage := AudioStreamPlayer.new()
var _eclair := 0.0
var _grondement := -1.0
var _tonne := 20.0

static func boucle(n: String) -> AudioStreamWAV:
	if not ResourceLoader.exists("res://sons/%s.wav" % n): return null # version web : les radios arrivent juste après
	var w: AudioStreamWAV = load("res://sons/%s.wav" % n).duplicate(); w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = int(w.get_length() * w.mix_rate); return w

func _ready() -> void:
	_mat.shader = load("res://shaders/pluie.gdshader"); var q := QuadMesh.new(); q.size = Vector2(1, 1); q.material = _mat; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = 1800; mm.custom_aabb = AABB(Vector3(-9000, -50, -9000), Vector3(18000, 200, 18000)); var al := RandomNumberGenerator.new(); al.seed = 3
	for i in mm.instance_count: mm.set_instance_transform(i, Transform3D.IDENTITY); mm.set_instance_custom_data(i, Color(al.randf(), al.randf(), al.randf(), al.randf()))
	_gouttes.multimesh = mm; _gouttes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _gouttes.visible = false; _gouttes.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(_gouttes)
	_bruit.stream = boucle("pluie"); _bruit.volume_db = -60; add_child(_bruit); _orage.stream = load("res://sons/tonnerre.wav"); _orage.volume_db = -8; add_child(_orage)

var _prepare := false
func echauffer(oui: bool) -> void: _prepare = oui; _gouttes.visible = oui; _gouttes.multimesh.visible_instance_count = 1 if oui else -1
func changer() -> void: mode = MODES[(MODES.find(mode) + 1) % MODES.size()]; _attente = 210.0; _tombe = mode == "Pluie"
func fixer(x: float) -> void: pluie = x; ciel = x; mouille = x; _tombe = x > 0.5; _pousser(); jeu.eclairer() # tout de suite, pour les essais

func _pousser() -> void:
	_vu = ciel; _sol = mouille
	for c in Matieres._coques: c.set_shader_parameter("mouille", mouille)
	for n: String in ["sol", "bati"]: Matieres.shader(n).set_shader_parameter("mouille", mouille)
	Matieres.shader("sol").set_shader_parameter("pluie", pluie); jeu.voiture.mouille = mouille

func suivre(dt: float) -> void:
	if mode == "Averses":
		_attente -= dt
		if _attente <= 0: _tombe = not _tombe; _attente = randf_range(75, 120) if _tombe else randf_range(240, 420)
	else: _tombe = mode == "Pluie"
	ciel = move_toward(ciel, 1.0 if _tombe or pluie > 0.35 else 0.0, dt / 16.0); pluie = move_toward(pluie, 1.0 if _tombe and ciel > 0.55 else 0.0, dt / 9.0); mouille = move_toward(mouille, 1.0 if pluie > 0.25 else 0.0, dt / (14.0 if pluie > 0.25 else 75.0))
	if absf(ciel - _vu) > 0.09 or (ciel != _vu and (ciel == 0.0 or ciel == 1.0)): _vu = ciel; jeu.eclairer()
	if absf(mouille - _sol) > 0.03 or (mouille != _sol and (mouille == 0.0 or mouille == 1.0)): _pousser()
	var on := pluie > 0.01 or _prepare; _gouttes.visible = on and not jeu.vivants.abrite
	if on != _bruit.playing: _bruit.playing = on
	if on:
		var v: Vector3 = jeu.voiture.velocity; var ch := Vector3(1.3, -11.5, 0.7); _defile += ch * dt; _defile = Vector3(fposmod(_defile.x, 30), fposmod(_defile.y, 16), fposmod(_defile.z, 30)); _mat.set_shader_parameter("defile", _defile); _mat.set_shader_parameter("chute", ch - v * 0.55); _mat.set_shader_parameter("force", pluie); _mat.set_shader_parameter("clarte", lerpf(0.75, 0.28, jeu.nuit)); _gouttes.multimesh.visible_instance_count = maxi(int(_prepare), int(pluie * [500, 800, 1100, 1400, 1600, 1800, 1800][jeu.niveau])); _bruit.volume_db = linear_to_db(pluie * (0.22 if jeu.camera.mode == 3 else 0.40))
	_tonne -= dt * pluie
	if _tonne <= 0: _tonne = randf_range(18, 45); _eclair = 1.0; _grondement = randf_range(0.8, 2.6)
	if _eclair > 0: _eclair = maxf(0.0, _eclair - dt * 2.6); jeu.env.adjustment_brightness = 1.0 + 0.55 * _eclair * absf(sin(_eclair * 13.0))
	if _grondement > 0: _grondement -= dt; if _grondement <= 0: _orage.pitch_scale = randf_range(0.8, 1.15); _orage.play()
