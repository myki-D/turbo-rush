class_name Voiture extends CharacterBody3D
## Conduite reprise du jeu web : boîte à six rapports, nitro, dérapage, sauts. Unités : mètres et secondes.
signal eclat(ou: Vector3, force: float, teinte: Color, feu: Color) # bouffée de particules
signal choc(force: float)
var trafic: Vie # les autres véhicules : un choc les pousse

const RAPPORTS := [0.2, 0.36, 0.53, 0.7, 0.86, 1.0]
const PESANTEUR := 17.0
## Trois façons de conduire. lacet : rotation maximale, lateral : tenue en virage, volant : rapidité, aide : garde la voiture dans la rue.
const CONDUITES := {
	"Facile": {vmax = 0.56, accel = 0.60, lacet = 1.55, lateral = 21.0, volant = 3.4, adherence = 1.6, aide = 1.0, poids = 13.0},
	"Normale": {vmax = 0.78, accel = 0.8, lacet = 2.1, lateral = 32.0, volant = 4.2, adherence = 1.2, aide = 0.45, poids = 11.0},
	"Sport": {vmax = 1.0, accel = 1.0, lacet = 9.0, lateral = 999.0, volant = 5.0, adherence = 1.0, aide = 0.0, poids = 9.0},
}
var conduite := "Facile": set = regler
## Un moteur par famille : tours des deux boucles enregistrées, puis ralenti et maximum. Le turbo souffle au passage des rapports.
const MOTEURS := {
	"4x4": {bas = 1100.0, haut = 3300.0, mini = 850.0, maxi = 5400.0, turbo = -19.0, gain = 0.0},
	"suv": {bas = 1100.0, haut = 3300.0, mini = 800.0, maxi = 4900.0, turbo = -60.0, gain = -2.5},
	"crossover": {bas = 1150.0, haut = 3800.0, mini = 900.0, maxi = 6300.0, turbo = -17.0, gain = -1.0},
	"berline": {bas = 1000.0, haut = 3600.0, mini = 800.0, maxi = 6600.0, turbo = -22.0, gain = -2.0},
	"hypercar": {bas = 1300.0, haut = 5400.0, mini = 1100.0, maxi = 8800.0, turbo = -60.0, gain = 0.5},
	"electrique": {bas = 1000.0, haut = 3000.0, mini = 500.0, maxi = 7200.0, turbo = -60.0, gain = -4.0},
	"pickup": {bas = 900.0, haut = 2700.0, mini = 750.0, maxi = 4000.0, turbo = -20.0, gain = 0.0},
	"camion": {bas = 650.0, haut = 1900.0, mini = 600.0, maxi = 2500.0, turbo = -15.0, gain = 1.0},
	"taxi": {bas = 950.0, haut = 3100.0, mini = 850.0, maxi = 4600.0, turbo = -60.0, gain = -1.0},
	"moto": {bas = 1500.0, haut = 5200.0, mini = 1300.0, maxi = 7600.0, turbo = -60.0, gain = 0.0},
}
var genre := ""
var klaxon_tenu := false
var _klaxon_t := 0.0
var conducteur := true: set = asseoir # personne au volant quand le joueur est à pied

## Fiche de la voiture en cours (donnees/voitures.json).
var fiche := {}
var vmax_base := 70.0
var accel := 52.0
var adherence := 7.5
var braquage := 3.1
var _pied := 0.0 # pédale réellement enfoncée
var _lacet_v := 0.0 # vitesse de rotation de la caisse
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
var _tours := 900.0
var _charge := 0.0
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
var jante := 0 # modèle et finition choisis (Jantes)
var finition := 0
var _jantes := {} # dessins : corps, flou, disque, rotor, flou_rotor
var _jante_modele: Mesh # roue droite du modèle, pour la jante d'origine
var _tour := 0.0 # vitesse de rotation des roues, en rad/s
var _tour_rotor := 0.0
var _rot_rotor := 0.0
var _elan := 0.0 # petit tour de présentation quand on change de jantes
var _rot_elan := 0.0
var _chaleur := 0.0
var _apprete := 90 # au départ, le voile est dessiné presque invisible : pas d'à-coup à la première accélération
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
var mouille := 0.0 # chaussée humide : un peu moins d'adhérence
var degats := 0.0
var casse := true
var _vrille := 0.0 # rotation donnée par un choc
var _bosses: Array[Vector4] = []
var _vapeur: GPUParticles3D
var clignotant := 0 # -1 gauche, 1 droite, 2 détresse
var feux_oranges := 0 # ce qui clignote vraiment, à la main ou tout seul
var allume := false
var _cligno_t := 0.0
var _cligno_auto := 0.0
var _cligno_vu := false
var _oranges := MultiMeshInstance3D.new()
var dedans := false # vue au volant
var _direction: Node3D
var _cabine: MeshInstance3D
var _verre: ShaderMaterial
var _garnis: Array[StandardMaterial3D] = []
var _pieces: Array = [] # [nœud, surface, matière neuve, matière accidentée] : phares, calandre, pare-chocs
var _feux_casses: ShaderMaterial
static var _peint_dedans: Shader
static var _creux := {} # maillage plein -> le même sans ce qui remplit l'habitacle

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
	regler(conduite); braquage = fiche.braquage; rayon = fiche.rayon; ton = 0.95 + 0.10 * fposmod(String(fiche.cle).hash() * 0.000137, 1.0); _famille(fiche.get("genre", "suv")); teinte = Color(couleur if couleur else fiche.couleur)
	var b: Array = fiche.boite; var av := -float(b[4]); var ar := -float(b[1]); var e: float = fiche.essieu; var h: float = b[5]; var f := ConvexPolygonShape3D.new(); var p := PackedVector3Array()
	var dl: float = fiche.get("demi_l", 0.93)
	for x in [-dl, dl]: # avant et arrière relevés pour monter sur les tremplins
		for q in [Vector2(-e - 0.2, 0), Vector2(e + 0.2, 0), Vector2(av, 0.45), Vector2(ar, 0.45), Vector2(av + 0.05, h * 0.6), Vector2(ar - 0.05, h * 0.6), Vector2(-0.6 if ar < 3.0 else av + 0.3, h), Vector2(ar - minf(0.5, ar * 0.4), h)]: p.append(Vector3(x, q.y, q.x))
	f.points = p; _forme.shape = f
	for i in 2: _phares[i].position = Vector3((i * 2 - 1) * dl * 0.7, 0.95, av + 0.05); _fumees[i].position = Vector3((i * 2 - 1) * dl * 0.9, 0.25, e + 0.1)
	reparer(); _placer_oranges(); _modele(); planter()

func regler(c: String) -> void:
	conduite = c if CONDUITES.has(c) else "Facile"; if fiche.is_empty(): return
	var k: Dictionary = CONDUITES[conduite]; var fo: float = fiche.get("fougue", 0.0); vmax_base = fiche.vmax * lerpf(k.vmax, 1.0, maxf(0.0, fo - 0.25) * 0.6); accel = fiche.accel * lerpf(k.accel, 1.0, fo) * (1.0 + 0.55 * fo) # les hypercars restent foudroyantes, même en conduite facile
	if fiche.has("limite"): vmax_base = fiche.vmax; accel = fiche.accel # taxi, moto, bus, camion : 60 km/h au plus, quel que soit le réglage
	adherence = fiche.adherence * k.adherence

func _modele() -> void:
	for n in _roues + _trains: remove_child(n); n.queue_free()
	_roues.clear(); _trains.clear(); _jante_modele = null
	if _caisse: remove_child(_caisse); _caisse.queue_free()
	var scene: Node3D = load("res://modeles/voitures/%s.glb" % (fiche.cle if presente(fiche.cle) else "t2")).instantiate()
	_caisse = Node3D.new(); _caisse.name = "Caisse"; add_child(_caisse)
	_peinture = Matieres.shader("peinture").duplicate(); peindre(teinte)
	var vernis := func(c: Color, r := 0.12, m := 0.1) -> StandardMaterial3D:
		var x := Matieres.couleur(c, r, m); x.clearcoat_enabled = true; x.clearcoat = 1.0; x.clearcoat_roughness = 0.03; return x
	var lum := func(c: Color, e: float) -> StandardMaterial3D:
		var x := Matieres.couleur(c, 0.2); x.emission_enabled = true; x.emission = c; x.emission_energy_multiplier = e; return x
	_verre = null; _garnis.clear(); _pieces.clear()
	_stop = lum.call(Color("#c4040a"), 0.35)
	var vitre := Matieres.shader("vitre"); vitre.set_shader_parameter("teinte", {"hypercar": 0.86, "electrique": 0.84, "berline": 0.66}.get(genre, 0.56)); vitre.set_shader_parameter("dedans", float(dedans)); _verre = vitre
	Matieres.habiller(scene, {"peinture": _peinture, "toit": vernis.call(Color(0.02, 0.02, 0.023)), "laque": vernis.call(Color(0.015, 0.016, 0.018)), "vitre": vitre, "feu_rouge": _stop, "feu_blanc": lum.call(Color("#eef4ff"), 2.2), "chrome": Matieres.couleur(Color("#e4e8ee"), 0.07, 1.0), "optique": Matieres.couleur(Color("#aab4c2"), 0.08, 0.7),
		"alu": Matieres.couleur(Color("#b8bdc4"), 0.3, 0.9), "jante": Matieres.couleur(Color("#2b2d31"), 0.28, 0.8), "jante_usinee": Matieres.couleur(Color("#c8ccd4"), 0.2, 0.95), "pneu": Matieres.couleur(Color("#121213"), 0.86), "plastique": Matieres.couleur(Color("#161617"), 0.62), "noir": Matieres.couleur(Color("#08080a"), 0.7)})
	for n: Node3D in scene.find_children("*", "MeshInstance3D", true, false):
		for i in (n as MeshInstance3D).mesh.get_surface_count(): var mg := (n as MeshInstance3D).get_active_material(i); if mg is StandardMaterial3D and mg != _verre and not n.name.begins_with("Roue"): _garnis.append(mg); if not n.name.begins_with("Ombre"): _pieces.append([n, i, mg, null])
		n.owner = null
		n.get_parent().remove_child(n)
		(n as VisualInstance3D).layers = 2 # invisible pour la sonde de reflets
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if n.name.begins_with("Ombre") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # une silhouette simple porte l'ombre
		if n.name.begins_with("Roue"):
			var pivot := Node3D.new(); pivot.position = n.position; n.position = Vector3.ZERO
			pivot.set_meta("base", pivot.position); add_child(pivot); _roues.append(pivot); var cote := (_roues.size() - 1) % 2
			if _trains.size() <= cote:
				var me: ArrayMesh; var or_: Mesh = (n as MeshInstance3D).mesh
				if fiche.has("penche"): me = or_.duplicate(); for i in me.get_surface_count(): me.surface_set_material(i, (n as MeshInstance3D).get_active_material(i))
				else: # le pneu seul : jante et disque sont dessinés à part, une fois pour les quatre roues
					me = ArrayMesh.new(); _jante_modele = or_
					for i in or_.get_surface_count(): if or_.surface_get_material(i).resource_name == "pneu": me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, or_.surface_get_arrays(i)); me.surface_set_material(0, (n as MeshInstance3D).get_active_material(i))
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = me; mm.instance_count = 3 if fiche.has("tandem") else 2; mm.custom_aabb = AABB(Vector3(-2, -1, -6.5), Vector3(4, 3, 13)); var tr := MultiMeshInstance3D.new(); tr.multimesh = mm; tr.layers = 2; tr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(tr); _trains.append(tr)
			n.free()
		else: _caisse.add_child(n)
	_cabine = null; _direction = null; _habitacle(); _vetir(); scene.free(); _chausser(); _poser_roues()

## Change les jantes : modèle et finition de Jantes. Elles font un tour de présentation si la voiture est arrêtée.
func chausser(style: int, fini: int) -> void: jante = clampi(style, 0, Jantes.STYLES.size() - 1); finition = clampi(fini, 0, Jantes.FINITIONS.size() - 1); _chausser(); _elan = 16.0; _poser_roues()

func _chausser() -> void:
	for k: String in _jantes:
		remove_child(_jantes[k]); _jantes[k].queue_free()
	_jantes.clear()
	if _jante_modele == null: return # moto : roues à rayons du modèle
	var fx := 0.124; var fr := 0.264
	for i in _jante_modele.get_surface_count():
		if _jante_modele.surface_get_material(i).resource_name != "jante_usinee": continue
		fx = 0.0; fr = 0.0
		for q: Vector3 in _jante_modele.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]: fx = maxf(fx, absf(q.x)); fr = maxf(fr, Vector2(q.y, q.z).length())
	var bas := 1.0 if jante in [0, 5] else 0.72 # pneus taille basse : le flanc s'amincit et la jante grandit d'autant
	for i in 2: _pneu(_trains[i].multimesh.mesh, bas)
	if bas < 1: fr = rayon - (rayon - fr) * bas
	var ech := Vector3(fx / 0.124, fr / 0.264, fr / 0.264); var d := Jantes.origine(_jante_modele, ech) if jante == 0 else Jantes.modele(jante)
	var f: String = Jantes.FINITIONS[finition]; var c := Color(0, 0, 0, 0) if f == "" else Color(teinte, 1.0) if f == "auto" else Color(f)
	for k: String in ["disque"] + d.keys():
		var ma: ShaderMaterial = Matieres.shader("jante_flou" if k.begins_with("flou") else "jante").duplicate(); ma.set_shader_parameter("finition", c); ma.set_shader_parameter("disque", k == "disque")
		ma.set_shader_parameter("arc", 0.0 if f else 1.0); ma.set_shader_parameter("led", Color.WHITE if c.s < 0.25 else Color.from_hsv(c.h, minf(c.s * 1.3, 1.0), 1.0))
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = Jantes.disque() if k == "disque" else d[k]; mm.instance_count = 6 if fiche.has("tandem") else 4; mm.custom_aabb = AABB(Vector3(-2, -1, -6.5), Vector3(4, 3, 13))
		var no := MultiMeshInstance3D.new(); no.multimesh = mm; no.material_override = ma; no.layers = 2; no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; no.set_meta("ech", Basis.from_scale(ech)); no.visible = not k.begins_with("flou"); add_child(no); _jantes[k] = no

func _pneu(m: ArrayMesh, bas: float) -> void:
	if not m.has_meta("t"): m.set_meta("t", m.surface_get_arrays(0))
	if is_equal_approx(m.get_meta("bas", 1.0), bas): return
	var t: Array = m.get_meta("t").duplicate(); var p: PackedVector3Array = t[Mesh.ARRAY_VERTEX].duplicate(); var ma := m.surface_get_material(0)
	for i in p.size():
		var r := Vector2(p[i].y, p[i].z).length()
		if r < rayon - 0.012: var k := (rayon - (rayon - r) * bas) / r; p[i] = Vector3(p[i].x, p[i].y * k, p[i].z * k)
	t[Mesh.ARRAY_VERTEX] = p; m.clear_surfaces(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, t); m.surface_set_material(0, ma); m.set_meta("bas", bas)

## Place pneus, disques et jantes : le disque ne tourne pas, le spinner tourne à son propre rythme.
func _poser_roues() -> void:
	var pen := Transform3D(Basis(Vector3.BACK, _roulis), Vector3.ZERO) if fiche.has("penche") else Transform3D.IDENTITY; var tand: float = fiche.get("tandem", 0.0)
	for i in 4:
		_poser(i % 2, i / 2, i, pen * _roues[i].transform)
		if tand and i > 1: _poser(i % 2, 2, i + 2, Transform3D(Basis(), Vector3(0, 0, tand)) * _roues[i].transform)

func _poser(cote: int, rang: int, n: int, t: Transform3D) -> void:
	_trains[cote].multimesh.set_instance_transform(rang, t * Transform3D(Basis(Vector3.RIGHT, _rot), Vector3.ZERO))
	for k: String in _jantes:
		var angle := 0.0 if k == "disque" else _rot_rotor + _rot_elan if k.ends_with("rotor") else _rot + _rot_elan; var b := Basis(Vector3.RIGHT, angle)
		if cote == 0: b = b * Basis(Vector3.UP, PI) # la même jante, tournée vers l'autre côté
		_jantes[k].multimesh.set_instance_transform(n, t * Transform3D(b * (_jantes[k].get_meta("ech") as Basis), Vector3.ZERO))

## Vitesse des roues, flou, inertie du spinner et freins qui chauffent.
func _animer_jantes(dt: float, vf: float) -> void:
	_tour = -vf / rayon; _elan = move_toward(_elan, 0.0, dt * 11.0); _rot_elan = fposmod(_rot_elan - _elan * dt, TAU)
	_tour_rotor = lerpf(_tour_rotor, _tour, 1.0 - exp(-dt * (1.6 if absf(_tour) > absf(_tour_rotor) else 0.22))); _rot_rotor = fposmod(_rot_rotor + _tour_rotor * dt, TAU)
	_chaleur = clampf(_chaleur + ((absf(vf) * 0.028 if frein or frein_main else 0.0) - 0.16 - _chaleur * 0.12) * dt, 0.0, 1.0)
	if _jantes.is_empty(): return
	(_jantes.disque.material_override as ShaderMaterial).set_shader_parameter("chaud", _chaleur)
	_apprete = maxi(_apprete - 1, 0)
	for k: String in ["", "_rotor"]:
		var nom := "corps" if k == "" else "rotor"
		if not _jantes.has(nom): continue
		var w := absf(_tour_rotor if k else _tour) + _elan * 0.4; var f := maxf(smoothstep(9.0, 30.0, w), 0.015 if _apprete else 0.0); var voile: MultiMeshInstance3D = _jantes["flou" + k]; voile.visible = f > 0.01
		(_jantes[nom].material_override as ShaderMaterial).set_shader_parameter("flou", f)
		if voile.visible: var m: ShaderMaterial = voile.material_override; m.set_shader_parameter("flou", f); m.set_shader_parameter("derive", fposmod(_rot_rotor * 0.31 if k else _rot * 0.23, TAU) + Time.get_ticks_msec() * 0.0015)

## Ce qu'on voit derrière les vitres : planche de bord, volant, sièges, conducteur. Un seul maillage.
func _habitacle() -> void:
	for x: Node in [_cabine, _direction]:
		if x: _caisse.remove_child(x); x.queue_free()
	_cabine = null; _direction = null; if fiche.has("penche") or fiche.has("siege") and not dedans: return
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_uv(Vector2.ZERO); var dz := siege().z; var h: float = siege().y; var l := float(fiche.boite[3]) / 1.169
	var piece := func(m: PrimitiveMesh, c: Color, o: Vector3, r := Vector3.ZERO) -> void:
		var a := m.get_mesh_arrays(); var b := Basis.from_euler(r); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		for i: int in a[Mesh.ARRAY_INDEX]: st.set_color(c.srgb_to_linear()); st.set_uv(Vector2.ZERO); st.set_normal(b * n[i]); st.add_vertex((b * v[i] + o) * Vector3(l, 1, 1) + Vector3(0, h, dz))
	var bloc := func(t: Vector3) -> BoxMesh: var m := BoxMesh.new(); m.size = t; return m
	var gelule := func(r: float, ht: float) -> CapsuleMesh: var m := CapsuleMesh.new(); m.radius = r; m.height = ht; m.radial_segments = 12; m.rings = 3; return m
	var noir := Color("#1b1c1f"); var cuir := Color("#6b4a34", 0.9); var gris := Color("#3a3d42")
	if not dedans: piece.call(bloc.call(Vector3(1.36, 0.16, 0.34)), noir, Vector3(0, 1.10, -1.02), Vector3(0.12, 0, 0)); piece.call(bloc.call(Vector3(0.42, 0.17, 0.02)), Color("#27506b"), Vector3(0.02, 1.23, -0.88), Vector3(-0.2, 0, 0)); piece.call(bloc.call(Vector3(0.30, 0.12, 0.02)), Color("#2d5a74"), Vector3(-0.38, 1.21, -0.90), Vector3(-0.2, 0, 0))
	if not dedans: for x: float in [-0.38, 0.38]: # dossier, coussin, appuie-tête
		piece.call(bloc.call(Vector3(0.50, 0.62, 0.13)), cuir, Vector3(x, 1.10, -0.22), Vector3(-0.2, 0, 0)); piece.call(bloc.call(Vector3(0.27, 0.17, 0.10)), cuir.lightened(0.08), Vector3(x, 1.50, -0.14), Vector3(-0.2, 0, 0))
	var bas: Array = fiche.get("vue", []) # berlines : banquette plus avancée ; hypercars : deux places
	if not dedans and (bas.is_empty() or bas[4] > 0.9): piece.call(bloc.call(Vector3(1.24, 0.5, 0.13)), cuir, Vector3(0, 1.10, 1.98 if bas.is_empty() else 1.05), Vector3(-0.25, 0, 0))
	var tore := TorusMesh.new(); tore.inner_radius = 0.155; tore.outer_radius = 0.185; tore.rings = 20; tore.ring_segments = 6
	if dedans: _poste(l, h, st, piece, bloc); _finir(st); return
	piece.call(tore, noir, Vector3(-0.38, 1.13, -0.74), Vector3(1.15, 0, 0)); piece.call(bloc.call(Vector3(0.30, 0.03, 0.07)), gris, Vector3(-0.38, 1.13, -0.74), Vector3(1.15, 0, 0))
	if not conducteur: _finir(st); return
	var peau := Color("#5a3a28"); var polo := Color("#e6e2d8") # le conducteur, mains sur le volant
	piece.call(gelule.call(0.17, 0.62), polo, Vector3(-0.38, 1.05, -0.36), Vector3(-0.12, 0, 0)); piece.call(gelule.call(0.105, 0.25), peau, Vector3(-0.38, 1.47, -0.34)); piece.call(gelule.call(0.112, 0.20), Color("#15110f"), Vector3(-0.38, 1.53, -0.32))
	for s: float in [-1.0, 1.0]: piece.call(gelule.call(0.055, 0.34), polo, Vector3(-0.38 + s * 0.21, 1.15, -0.44), Vector3(0.75, 0, 0)); piece.call(gelule.call(0.043, 0.32), peau, Vector3(-0.38 + s * 0.19, 1.10, -0.62), Vector3(1.35, 0, 0))
	_finir(st)

func _finir(st: SurfaceTool) -> void:
	var n := MeshInstance3D.new(); n.mesh = st.commit(); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.layers = 2; _caisse.add_child(n); _cabine = n
	if dedans: n.material_override = _garniture(); return
	var mt := StandardMaterial3D.new(); mt.vertex_color_use_as_albedo = true; mt.roughness = 0.75; n.material_override = mt

## Cuir, plastique, métal, compteurs et navigation : une seule matière.
static var _interieur: ShaderMaterial
func _garniture() -> ShaderMaterial:
	if _interieur == null: _interieur = Matieres.shader("habitacle"); if quartier: _interieur.set_shader_parameter("carte", Matieres.shader("sol").get_shader_parameter("carte")); _interieur.set_shader_parameter("origine", quartier.origine); _interieur.set_shader_parameter("etendue", quartier.etendue)
	_interieur.set_shader_parameter("vmax", ceilf(fiche.vmax * 3.6 / 40.0) * 40.0); _interieur.set_shader_parameter("accent", Color("#ff5a1e") if genre == "hypercar" else Color("#38d0ff") if genre == "electrique" else Color("#f2a63a")); return _interieur
static func mat(c: Color, m: int) -> Color: return Color(c, m / 10.0)

## Vue au volant : planche de bord galbée, contre-portes, et un volant qui tourne avec les mains.
func _poste(l: float, h: float, st0: SurfaceTool, piece: Callable, bloc: Callable) -> void:
	var sport := genre in ["hypercar", "electrique"]; var noir := mat(Color("#4a4c51"), 5); var sombre := mat(Color("#65696f"), 5); var peau_ := mat({"4x4": Color("#66472f"), "suv": Color("#6e5a45"), "crossover": Color("#3b3f46"), "berline": Color("#6f4a35"), "hypercar": Color("#74352a"), "electrique": Color("#aca69b"), "pickup": Color("#54483c")}.get(genre, Color("#4a4642")), 9); var metal := mat(Color("#8a9097"), 8); var decor := mat(Color("#2c3036"), 7) if sport or genre == "berline" else mat(Color("#7b8087"), 8); var fil := mat(Color("#d9cfc0"), 5)
	# un profil tiré tout droit, aux normales adoucies
	var tirer := func(P: PackedVector3Array, d: Vector3, c: Color) -> void:
		var N := PackedVector3Array(); for i in P.size() - 1: N.append(d.cross(P[i + 1] - P[i]).normalized())
		for i in P.size() - 1:
			var na := (N[i] + N[maxi(i - 1, 0)]).normalized() if i and N[i].dot(N[i - 1]) > 0.35 else N[i]; var nb := (N[i] + N[mini(i + 1, N.size() - 1)]).normalized() if i < N.size() - 1 and N[i].dot(N[i + 1]) > 0.35 else N[i]
			for v: Array in [[P[i], na], [P[i + 1], nb], [P[i + 1] + d, nb], [P[i], na], [P[i + 1] + d, nb], [P[i] + d, na]]: st0.set_color(c); st0.set_uv(Vector2.ZERO); st0.set_normal(v[1]); st0.add_vertex((v[0] as Vector3) * Vector3(l, 1, 1) + Vector3(0, h, siege().z))
	var profil := func(q: Array, x0: float, x1: float, c: Color) -> void:
		var P := PackedVector3Array(); for v: Array in q: P.append(Vector3(x1, v[1], v[0]))
		tirer.call(P, Vector3(x0 - x1, 0, 0), c.srgb_to_linear())
	var ecran := func(o: Vector3, t: Vector2, pen: float, m: int) -> void: # face lumineuse tournée vers le conducteur
		var b := Basis(Vector3.RIGHT, pen)
		for u: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]: st0.set_color(mat(Color.BLACK, m)); st0.set_uv(u); st0.set_normal(b * Vector3.BACK); st0.add_vertex((o + b * Vector3((u.x - 0.5) * t.x, (u.y - 0.5) * t.y, 0)) * Vector3(l, 1, 1) + Vector3(0, h, siege().z))
	profil.call([[-1.86, 1.10], [-1.62, 1.150], [-1.35, 1.178], [-1.10, 1.190], [-0.99, 1.184], [-0.93, 1.160], [-0.905, 1.122], [-0.912, 1.094]], -0.84, 0.84, noir) # dessus rembourré
	profil.call([[-0.916, 1.095], [-0.898, 1.088], [-0.892, 1.066], [-0.896, 1.040], [-0.914, 1.032]], -0.84, 0.84, decor); profil.call([[-0.890, 1.0935], [-0.886, 1.0905], [-0.890, 1.0875]], -0.84, 0.84, metal)
	profil.call([[-0.914, 1.034], [-0.876, 1.014], [-0.862, 0.970], [-0.872, 0.905], [-0.915, 0.840], [-1.02, 0.760], [-1.10, 0.60]], -0.84, 0.84, peau_); profil.call([[-0.8615, 1.0010], [-0.8585, 0.9985], [-0.8610, 0.9960]], -0.84, 0.84, fil)
	profil.call([[-0.893, 1.0365], [-0.888, 1.0335], [-0.892, 1.0305]], -0.84, 0.84, mat(Color("#ff7a2a") if sport else Color("#ffb060"), 1)) # filet lumineux
	profil.call([[-1.16, 1.180], [-1.06, 1.236], [-0.96, 1.262], [-0.900, 1.264], [-0.878, 1.254], [-0.886, 1.244], [-0.94, 1.243], [-1.00, 1.236]], -0.62, -0.14, noir) # casquette des compteurs
	for x: float in [-0.625, -0.135]: piece.call(bloc.call(Vector3(0.016, 0.13, 0.17)), noir, Vector3(x, 1.188, -0.965), Vector3(0.12, 0, 0))
	ecran.call(Vector3(-0.38, 1.186, -0.935), Vector2(0.46, 0.112), -0.30, 3)
	piece.call(bloc.call(Vector3(0.40, 0.205, 0.016)), noir, Vector3(0.075, 1.190, -0.888), Vector3(-0.16, 0, 0)); piece.call(bloc.call(Vector3(0.406, 0.211, 0.008)), metal, Vector3(0.075, 1.190, -0.893), Vector3(-0.16, 0, 0)); ecran.call(Vector3(0.075, 1.190, -0.8785), Vector2(0.378, 0.184), -0.16, 2)
	for x: float in [-0.70, 0.36, 0.70]: # aérateurs : cadre, fond, lamelles
		piece.call(bloc.call(Vector3(0.150, 0.050, 0.012)), metal, Vector3(x, 1.064, -0.893)); piece.call(bloc.call(Vector3(0.140, 0.041, 0.014)), mat(Color("#050506"), 5), Vector3(x, 1.064, -0.8915)); for i in 3: piece.call(bloc.call(Vector3(0.136, 0.004, 0.012)), sombre, Vector3(x, 1.052 + i * 0.012, -0.888), Vector3(0.5, 0, 0))
	for i in 6: piece.call(bloc.call(Vector3(0.036, 0.018, 0.010)), sombre, Vector3(-0.045 + i * 0.046, 1.018, -0.873), Vector3(-0.4, 0, 0)); piece.call(bloc.call(Vector3(0.018, 0.003, 0.004)), mat(Color("#dfe6ee"), 1), Vector3(-0.045 + i * 0.046, 1.020, -0.8665), Vector3(-0.4, 0, 0))
	# console : flancs de cuir, dessus décor, levier, molette, accoudoir
	piece.call(bloc.call(Vector3(0.23, 0.30, 1.02)), peau_, Vector3(0, 0.755, -0.40)); piece.call(bloc.call(Vector3(0.20, 0.012, 0.60)), decor, Vector3(0, 0.910, -0.58)); piece.call(bloc.call(Vector3(0.035, 0.10, 0.045)), metal, Vector3(-0.02, 0.955, -0.60), Vector3(-0.22, 0, 0)); var po := SphereMesh.new(); po.radius = 0.034; po.height = 0.056; po.radial_segments = 14; po.rings = 7; piece.call(po, peau_, Vector3(-0.02, 1.010, -0.612))
	var mo := CylinderMesh.new(); mo.top_radius = 0.028; mo.bottom_radius = 0.030; mo.height = 0.022; mo.radial_segments = 20; piece.call(mo, metal, Vector3(0.045, 0.926, -0.50)); var ac := CapsuleMesh.new(); ac.radius = 0.095; ac.height = 0.46; ac.radial_segments = 14; ac.rings = 3; piece.call(ac, peau_, Vector3(0, 0.885, -0.10), Vector3(PI / 2, 0, 0))
	for s: float in [-1.0, 1.0]: # contre-portes : haut souple, décor, accoudoir, poignée, bac
		var P := PackedVector3Array(); for v: Vector2 in [Vector2(0.90, 1.118), Vector2(0.835, 1.112), Vector2(0.795, 1.085), Vector2(0.788, 1.045)]: P.append(Vector3(v.x * s, v.y, 0.95 if s > 0 else -1.02))
		tirer.call(P, Vector3(0, 0, -1.97 * s), noir.srgb_to_linear()); P.clear(); for v: Vector2 in [Vector2(0.788, 1.045), Vector2(0.798, 1.015), Vector2(0.794, 0.985)]: P.append(Vector3(v.x * s, v.y, 0.95 if s > 0 else -1.02))
		tirer.call(P, Vector3(0, 0, -1.97 * s), decor.srgb_to_linear()); P.clear(); for v: Vector2 in [Vector2(0.794, 0.985), Vector2(0.725, 0.972), Vector2(0.708, 0.945), Vector2(0.728, 0.918), Vector2(0.798, 0.890), Vector2(0.805, 0.60)]: P.append(Vector3(v.x * s, v.y, 0.95 if s > 0 else -1.02))
		tirer.call(P, Vector3(0, 0, -1.97 * s), peau_.srgb_to_linear()); piece.call(bloc.call(Vector3(0.016, 0.022, 0.13)), metal, Vector3(s * 0.785, 1.016, -0.52)); for i in 2: piece.call(bloc.call(Vector3(0.030, 0.012, 0.050)), sombre, Vector3(s * 0.742, 0.984, -0.44 + i * 0.07))
	for x: float in [-0.38, 0.38]: # sièges : assise, dossier et bourrelets arrondis
		var pas_ := func(ra: float, ht: float, ech: Vector3, o: Vector3, r: Vector3, c: Color) -> void:
			var m := CapsuleMesh.new(); m.radius = ra; m.height = ht; m.radial_segments = 16; m.rings = 5; var a := m.get_mesh_arrays(); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n_: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var b := Basis.from_euler(r)
			for i: int in a[Mesh.ARRAY_INDEX]: st0.set_color(c.srgb_to_linear()); st0.set_uv(Vector2.ZERO); st0.set_normal((b * (n_[i] / ech)).normalized()); st0.add_vertex((b * (v[i] * ech) + o) * Vector3(l, 1, 1) + Vector3(0, h, siege().z))
		pas_.call(0.20, 0.66, Vector3(1.0, 1, 0.36), Vector3(x, 0.735, -0.33), Vector3(1.45, 0, 0), peau_); for s: float in [-1.0, 1.0]: pas_.call(0.055, 0.58, Vector3.ONE, Vector3(x + s * 0.21, 0.775, -0.33), Vector3(1.45, 0, 0), noir)
		if x > 0: pas_.call(0.20, 0.72, Vector3(1.0, 1, 0.36), Vector3(x, 1.10, 0.02), Vector3(-0.25, 0, 0), peau_); pas_.call(0.105, 0.26, Vector3(1.0, 1, 0.55), Vector3(x, 1.515, 0.135), Vector3(-0.25, 0, PI / 2), noir); for s: float in [-1.0, 1.0]: pas_.call(0.055, 0.60, Vector3.ONE, Vector3(x + s * 0.20, 1.08, -0.02), Vector3(-0.25, 0, s * -0.06), noir)
	var bq: Array = fiche.get("vue", []); if bq.is_empty() or bq[4] > 0.9: # banquette
		var zb := 1.98 if bq.is_empty() else 1.05; for x: float in [-0.42, 0.0, 0.42]: var mb := CapsuleMesh.new(); mb.radius = 0.20; mb.height = 0.72; mb.radial_segments = 12; mb.rings = 3; piece.call(mb, peau_, Vector3(x, 1.05, zb), Vector3(-0.25, 0, 0))
	piece.call(bloc.call(Vector3(1.62, 0.62, 0.03)), mat(Color("#2b2b2e"), 6), Vector3(0, 0.80, -1.10), Vector3(-0.25, 0, 0)); for s: float in [-1.0, 1.0]: piece.call(bloc.call(Vector3(0.03, 0.55, 1.2)), mat(Color("#2b2b2e"), 6), Vector3(s * 0.80, 0.74, -0.60)) # tablier et bas de portes
	piece.call(bloc.call(Vector3(1.62, 0.04, 2.9)), mat(Color("#303034"), 6), Vector3(0, 0.50, 0.55)); for x: float in [-0.44, -0.30]: piece.call(bloc.call(Vector3(0.07, 0.11, 0.012)), metal, Vector3(x, 0.66, -1.02), Vector3(-0.5, 0, 0)) # plancher, pédales
	piece.call(bloc.call(Vector3(0.232, 0.066, 0.026)), noir, Vector3(0.0, 1.635, -0.86), Vector3(0.15, 0.25, 0)); var br := Basis.from_euler(Vector3(0.15, 0.25, 0))
	for u: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]: st0.set_color(mat(Color.BLACK, 4)); st0.set_uv(u); st0.set_normal(br * Vector3.BACK); st0.add_vertex((Vector3(0, 1.635, -0.86) + br * Vector3((u.x - 0.5) * 0.218, (u.y - 0.5) * 0.053, 0.0145)) * Vector3(l, 1, 1) + Vector3(0, h, siege().z))
	var vu: Array = fiche.get("vue", [])
	if vu.size() > 4 and vu[4] < 0.9: # hypercars : dessus de porte garni, flancs et base du pare-brise fermés
		var yh := float(vu[4]) - h; var zc := float(vu[2]) - siege().z; profil.call([[zc - 0.10, yh - 0.060], [zc + 0.02, yh - 0.050], [zc + 0.08, yh - 0.075], [zc + 0.36, 1.20], [zc + 0.50, 1.182]], -0.94, 0.94, noir)
		for s: float in [-1.0, 1.0]:
			var pf := PackedVector3Array([Vector3(s * 0.80, yh - 0.01, 1.05 if s > 0 else -1.20), Vector3(s * 0.70, yh - 0.05, 1.05 if s > 0 else -1.20), Vector3(s * 0.685, yh - 0.12, 1.05 if s > 0 else -1.20), Vector3(s * 0.71, 1.06, 1.05 if s > 0 else -1.20)]); tirer.call(pf, Vector3(0, 0, -2.25 * s), noir.srgb_to_linear())
		for s: float in [-1.0, 1.0]: piece.call(bloc.call(Vector3(0.20, 0.05, 1.9)), noir, Vector3(s * 0.79, float(vu[4]) - 0.04 - h, -0.25 - siege().z), Vector3(0.035, 0, s * -0.12))
	var ciel_ := mat(Color("#2b2b2e") if sport else Color("#8d8880"), 6); var mont := mat(Color("#1d1d20") if sport else Color("#5f5b55"), 6)
	piece.call(bloc.call(Vector3(1.40, 0.04, 2.7)), ciel_, Vector3(0, 1.775, 0.62)); piece.call(bloc.call(Vector3(1.40, 0.07, 0.12)), ciel_, Vector3(0, 1.755, -0.72), Vector3(0.5, 0, 0)) # pavillon
	for s: float in [-1.0, 1.0]:
		var bas_ := Vector3(s * 0.80, 1.12, -1.36); var ht := Vector3(s * 0.66, 1.77, -0.70); var ax := (ht - bas_).normalized(); var ba := Basis(ax.cross(Vector3.FORWARD).normalized(), ax, ax.cross(Vector3.FORWARD).normalized().cross(ax)); var mc := CapsuleMesh.new(); mc.radius = 0.043; mc.height = 1.0; mc.radial_segments = 10; mc.rings = 2; piece.call(mc, mont, (bas_ + ht) / 2, ba.get_euler()) # montants du pare-brise
		for z: float in [0.36, 1.45]: piece.call(bloc.call(Vector3(0.06, 0.80, 0.13)), mont, Vector3(s * 0.74, 1.42, z), Vector3(0, 0, s * 0.17))
		piece.call(bloc.call(Vector3(0.05, 0.07, 2.6)), mont, Vector3(s * 0.68, 1.745, 0.55)); piece.call(bloc.call(Vector3(0.03, 0.10, 0.10)), noir, Vector3(s * 0.655, 1.68, 0.12)); piece.call(bloc.call(Vector3(0.40, 0.012, 0.15)), ciel_, Vector3(s * 0.36, 1.742, -0.60), Vector3(0.25, 0, 0)) # pare-soleil
	_direction = Node3D.new(); _direction.position = Vector3(-0.38 * l, 1.13 + h, -0.70 + siege().z); _direction.rotation.x = 1.15; _caisse.add_child(_direction); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p := func(m: PrimitiveMesh, c: Color, o: Vector3, r := Vector3.ZERO) -> void:
		var a := m.get_mesh_arrays(); var b := Basis.from_euler(r); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		for i: int in a[Mesh.ARRAY_INDEX]: st.set_color(c.srgb_to_linear()); st.set_uv(Vector2.ZERO); st.set_normal(b * n[i]); st.add_vertex(b * v[i] + o)
	var t := TorusMesh.new(); t.inner_radius = 0.158; t.outer_radius = 0.192; t.rings = 44; t.ring_segments = 12; p.call(t, mat(Color("#45413e"), 9), Vector3.ZERO); var moy := SphereMesh.new(); moy.radius = 0.064; moy.height = 0.062; moy.radial_segments = 22; moy.rings = 10; p.call(moy, noir, Vector3(0, 0.004, 0.004)); var an := TorusMesh.new(); an.inner_radius = 0.0175; an.outer_radius = 0.0215; an.rings = 20; an.ring_segments = 6; p.call(an, metal, Vector3(0, 0.034, 0))
	for a: Array in [[Vector3(0.112, 0, 0.006), Vector3(0.12, 0.018, 0.044)], [Vector3(-0.112, 0, 0.006), Vector3(0.12, 0.018, 0.044)], [Vector3(0, 0, 0.115), Vector3(0.040, 0.016, 0.12)]]: p.call(bloc.call(a[1]), sombre, a[0]); p.call(bloc.call(a[1] * Vector3(0.94, 1.18, 0.34)), metal, a[0] + Vector3(0, 0, 0.012) * float(a[0].x != 0.0))
	for s: float in [-1.0, 1.0]: for i in 3: p.call(bloc.call(Vector3(0.017, 0.006, 0.013)), mat(Color("#8b929a"), 5), Vector3(s * (0.082 + i * 0.022), 0.013, -0.006))
	p.call(bloc.call(Vector3(0.030, 0.038, 0.040)), mat(Color("#8a3526"), 9), Vector3(0, 0, -0.175)) # repère de midi
	var peau := mat(Color("#5d4132"), 0)
	for s: float in [-1.0, 1.0]: # mains à neuf heures et quart
		var pa := SphereMesh.new(); pa.radius = 0.042; pa.height = 0.11; pa.radial_segments = 14; pa.rings = 7; p.call(pa, peau, Vector3(s * 0.186, 0.012, 0.0), Vector3(PI / 2, 0, 0)); var po_ := CapsuleMesh.new(); po_.radius = 0.0145; po_.height = 0.074; po_.radial_segments = 8; po_.rings = 2; p.call(po_, peau, Vector3(s * 0.158, 0.030, -0.028), Vector3(0.9, 0, s * 0.5)) # pouce
		for i in 4: var d := CapsuleMesh.new(); d.radius = 0.0125; d.height = 0.062; d.radial_segments = 8; d.rings = 2; p.call(d, peau, Vector3(s * 0.176, 0.036, -0.034 + i * 0.023), Vector3(0, 0, PI / 2))
		var av := CapsuleMesh.new(); av.radius = 0.036; av.height = 0.26; av.radial_segments = 12; av.rings = 3; p.call(av, peau, Vector3(s * 0.222, 0.070, 0.110), Vector3(1.05, 0, s * 0.18)); var ma := CapsuleMesh.new(); ma.radius = 0.052; ma.height = 0.30; ma.radial_segments = 12; ma.rings = 3; p.call(ma, mat(Color("#a8a398"), 6), Vector3(s * 0.245, 0.150, 0.235), Vector3(1.05, 0, s * 0.18)) # manche
	var n := MeshInstance3D.new(); n.mesh = st.commit(); n.material_override = _garniture(); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.layers = 2; _direction.add_child(n)

## Place du conducteur par rapport à une voiture ordinaire : hauteur et recul.
## Voitures basses : « vue » = rehausse, recul, puis la partie de caisse à vider (avant, arrière, hauteur).
func siege() -> Vector3:
	var w: Array = fiche.get("vue", [0, 0]); var s: Array = fiche.get("siege", [0, float(fiche.boite[5]) - 1.88 + float(w[0]), float(w[1])]); return Vector3(s[0], s[1], s[2])
func asseoir(on: bool) -> void:
	if on == conducteur: return
	conducteur = on; if _caisse: _habitacle(); var pi_ := _caisse.find_child("Pilote*", false, false) as Node3D; if pi_: pi_.visible = on

func voir_dedans(on: bool) -> void:
	if on == dedans: return
	dedans = on; if _hampe: _hampe.visible = not on
	if _caisse: _habitacle(); _vetir()

## De l'intérieur, la caisse se voit par l'envers : garnitures sombres et vitres claires.
func _vetir() -> void:
	if _peint_dedans == null: _peint_dedans = Shader.new(); _peint_dedans.code = (load("res://shaders/peinture.gdshader") as Shader).code.replace("shader_type spatial;", "shader_type spatial;\nrender_mode cull_disabled;")
	if fiche.has("penche"): return
	if fiche.has("siege"): # bus et camion : on ne garde que le poste de conduite
		for n: Node3D in _caisse.get_children(): if n != _cabine and n != _direction and not n.name.begins_with("Ombre"): n.visible = not dedans
		return
	_peinture.shader = _peint_dedans if dedans else load("res://shaders/peinture.gdshader")
	for m in _garnis: m.cull_mode = BaseMaterial3D.CULL_DISABLED if dedans else BaseMaterial3D.CULL_BACK
	_marquer()
	for n: MeshInstance3D in _caisse.find_children("*", "MeshInstance3D", true, false):
		if n == _cabine or n.name.begins_with("Ombre") or _direction and _direction.is_ancestor_of(n): continue
		if dedans and not n.has_meta("plein"): n.set_meta("plein", n.mesh); n.mesh = _creuser(n.mesh)
		elif not dedans and n.has_meta("plein"): n.mesh = n.get_meta("plein"); n.remove_meta("plein")
	if _verre: _verre.set_shader_parameter("dedans", float(dedans))

func _creuser(m: Mesh) -> Mesh:
	if _creux.has(m): return _creux[m]
	var w: Array = fiche.get("vue", []); var h: float = float(fiche.boite[5]) - 1.88; var l := 0.80 * float(fiche.boite[3]) / 1.169; var r := ArrayMesh.new()
	for s in m.get_surface_count():
		var a := m.surface_get_arrays(s); var ma := m.surface_get_material(s); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var g := PackedInt32Array()
		if ma == null or ma.resource_name != "vitre":
			for i in range(0, ix.size(), 3):
				var c := (v[ix[i]] + v[ix[i + 1]] + v[ix[i + 2]]) / 3.0; var large := maxf(absf(v[ix[i]].x - v[ix[i + 1]].x), absf(v[ix[i]].x - v[ix[i + 2]].x))
				if not w.is_empty():
					if not ((absf(c.x) < l or large > 0.5) and c.z > w[2] and c.z < w[3] and c.y > 0.3 and c.y < w[4]): g.append(ix[i]); g.append(ix[i + 1]); g.append(ix[i + 2])
					continue
				if not (absf(c.x) < l and c.z > (-1.42 if c.y > 1.0 + h else -1.12) and c.z < 2.05 and c.y > 0.3 and c.y < 1.40 + h or large > 0.5 and c.z > -1.12 and c.z < 1.9 and c.y > 0.3 and c.y < 1.40 + h): g.append(ix[i]); g.append(ix[i + 1]); g.append(ix[i + 2])
			if g.is_empty(): g = PackedInt32Array([0, 0, 0])
			a[Mesh.ARRAY_INDEX] = g
		r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); r.surface_set_material(s, ma)
	_creux[m] = r; return r

## Après un choc, chaque pièce prend la matière qui s'enfonce avec la tôle ; réparée, elle retrouve la sienne.
func _casser(oui: bool, t: Array) -> void:
	_feux_casses = null
	for q: Array in _pieces:
		var o: StandardMaterial3D = q[2]
		if oui and q[3] == null:
			var s := ShaderMaterial.new(); s.shader = load("res://shaders/garni.gdshader"); q[3] = s
			for c: Array in [["couleur", o.albedo_color], ["rugosite", o.roughness], ["metal", o.metallic], ["vernis", float(o.clearcoat_enabled)], ["lueur", o.emission if o.emission_enabled else Color.BLACK], ["force", o.emission_energy_multiplier]]: s.set_shader_parameter(c[0], c[1])
		if oui: q[3].set_shader_parameter("bosses", t); q[3].set_shader_parameter("nb_bosses", _bosses.size()); if o == _stop: _feux_casses = q[3]
		(q[0] as MeshInstance3D).set_surface_override_material(q[1], q[3] if oui else o)
func reparer() -> void: degats = 0.0; _bosses.clear(); _marquer()
func _marquer() -> void:
	var t: Array = _bosses.duplicate()
	while t.size() < 6: t.append(Vector4.ZERO)
	if _peinture: _peinture.set_shader_parameter("bosses", t); _peinture.set_shader_parameter("nb_bosses", _bosses.size())
	_casser(not _bosses.is_empty() and not dedans, t)
	if _vapeur: _vapeur.emitting = degats > 0.65; _vapeur.visible = degats > 0.65

## Clignotants : à la main, ou tout seuls quand on braque à basse vitesse.
func clignoter(s: int) -> void: clignotant = 0 if clignotant == s else s; _cligno_t = 0.0; _cligno_vu = false
func _placer_oranges() -> void:
	var b: Array = fiche.boite; var i := 0
	for x: float in [-0.86, 0.86]:
		for z: float in [-float(b[4]) - 0.02, -float(b[1]) + 0.02]: _oranges.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(x * float(fiche.get("demi_l", 0.93)), minf(0.47 * float(b[5]), 0.95), z + signf(z) * 0.05))); i += 1
func _clignoter(dt: float, v: float) -> void:
	_cligno_auto = minf(1.0, _cligno_auto + dt * 2.2) if absf(_braq) > 0.42 and v > 1.0 and v < 12.5 else maxf(0.0, _cligno_auto - dt * 1.4)
	if absf(clignotant) == 1: # il se coupe quand le virage est fini
		if signf(_braq) == clignotant and absf(_braq) > 0.3: _cligno_vu = true
		elif _cligno_vu and absf(_braq) < 0.08: clignotant = 0
	feux_oranges = clignotant if clignotant else (int(signf(_braq)) if _cligno_auto > 0.55 and absf(_braq) > 0.1 else 0); var on := false
	if feux_oranges: _cligno_t += dt; on = fmod(_cligno_t, 0.72) < 0.38
	else: _cligno_t = 0.0
	if on != allume:
		allume = on; _oranges.visible = on; if clignotant or dedans: _son.tic.pitch_scale = 1.15 if on else 0.9; _son.tic.play()
		if on:
			var mm := _oranges.multimesh; mm.visible_instance_count = 4 if feux_oranges == 2 else 2; _placer_oranges()
			if feux_oranges == 1: for i in 2: mm.set_instance_transform(i, mm.get_instance_transform(i + 2))

func peindre(c: Color) -> void:
	teinte = c
	if _peinture: _peinture.set_shader_parameter("teinte", c); _marquer()

## Dessine une fois chaque effet pendant le chargement.
func echauffer(oui: bool) -> void:
	if oui: _casser(true, [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]) # les matières accidentées sont prêtes avant le premier choc
	else: _marquer()
	for g: GPUParticles3D in _fumees + [_vapeur]: g.emitting = oui; if oui: g.restart()
	_vapeur.visible = oui; _flamme.visible = oui; _oranges.visible = oui; _etincelles.emitting = oui; _etincelles.global_position = global_position + Vector3(0, 0.5, 0); _traces.visible_instance_count = 1 if oui else 0; if oui: _traces.set_instance_color(0, Color(0, 0, 0, 0.02)); _traces.set_instance_transform(0, Transform3D(Basis(), global_position + Vector3(0, 0.02, 2.5)))

func _effets() -> void:
	var boule := ShaderMaterial.new(); boule.shader = load("res://shaders/fumee.gdshader"); boule.set_shader_parameter("grain", load("res://textures/bruit.png"))
	var grad := Gradient.new(); grad.set_color(0, Color(1, 1, 1, 0.55)); grad.set_color(1, Color(1, 1, 1, 0)); grad.add_point(0.45, Color(1, 1, 1, 0.28))
	var tex := GradientTexture2D.new(); tex.gradient = grad; tex.fill = GradientTexture2D.FILL_RADIAL; tex.fill_from = Vector2(0.5, 0.5); tex.fill_to = Vector2(0.98, 0.5); tex.width = 96; tex.height = 96
	for x in [-0.85, 0.85]:
		var g := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); var q := QuadMesh.new(); q.material = boule
		m.direction = Vector3(0, 1, 0.6); m.spread = 28; m.initial_velocity_min = 0.6; m.initial_velocity_max = 2.4; m.gravity = Vector3(0, 0.7, 0); m.damping_min = 0.6; m.damping_max = 1.4; m.scale_min = 0.9; m.scale_max = 1.7; m.angle_max = 360; m.angular_velocity_max = 40
		var cs := Curve.new(); cs.add_point(Vector2(0, 0.35)); cs.add_point(Vector2(1, 1)); cs.max_value = 2.6; cs.set_point_value(1, 2.6); var ct := CurveTexture.new(); ct.curve = cs; m.scale_curve = ct
		var ga := Gradient.new(); ga.set_color(0, Color(1, 1, 1, 0.75)); ga.set_color(1, Color(1, 1, 1, 0)); var gt := GradientTexture1D.new(); gt.gradient = ga; m.color_ramp = gt
		g.process_material = m; g.draw_pass_1 = q; g.amount = 48; g.lifetime = 1.3; g.local_coords = false; g.emitting = false; g.position = Vector3(x, 0.25, 1.5); g.visibility_aabb = AABB(Vector3(-20, -5, -20), Vector3(40, 20, 40)); g.layers = 2; add_child(g); _fumees.append(g)
	var or_ := StandardMaterial3D.new(); or_.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; or_.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; or_.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; or_.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; or_.albedo_color = Color(2.4, 0.78, 0.04); or_.albedo_texture = tex
	var oq := QuadMesh.new(); oq.size = Vector2(0.60, 0.40); oq.material = or_; var om := MultiMesh.new(); om.transform_format = MultiMesh.TRANSFORM_3D; om.mesh = oq; om.instance_count = 4; om.custom_aabb = AABB(Vector3(-2, 0, -4), Vector3(4, 3, 8)); _oranges.multimesh = om; _oranges.visible = false; _oranges.layers = 2; _oranges.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_oranges)
	_vapeur = _fumees[0].duplicate(); _vapeur.process_material = _fumees[0].process_material.duplicate(); _vapeur.amount = 18; _vapeur.lifetime = 1.6; _vapeur.position = Vector3(0, 1.05, -1.75); _vapeur.emitting = false; _vapeur.visible = false; (_vapeur.process_material as ParticleProcessMaterial).color = Color(0.42, 0.42, 0.44, 0.5); (_vapeur.process_material as ParticleProcessMaterial).direction = Vector3(0, 1, 0.2); add_child(_vapeur)
	var em := ParticleProcessMaterial.new(); em.direction = Vector3(0, 1, 0); em.spread = 75; em.initial_velocity_min = 2.5; em.initial_velocity_max = 8.0; em.gravity = Vector3(0, -14, 0); em.scale_min = 0.5; em.scale_max = 1.2; var eg := Gradient.new(); eg.set_color(0, Color(1.0, 0.85, 0.5)); eg.set_color(1, Color(1.0, 0.25, 0.05, 0.0)); var et := GradientTexture1D.new(); et.gradient = eg; em.color_ramp = et
	var fm := CylinderMesh.new(); fm.top_radius = 0.10; fm.bottom_radius = 0.17; fm.height = 1.0; fm.radial_segments = 14; fm.rings = 9; fm.cap_top = false; fm.cap_bottom = false; var fa := ArrayMesh.new(); var ar := fm.get_mesh_arrays(); var pv_: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]; var nn_: PackedVector3Array = ar[Mesh.ARRAY_NORMAL]; for i in pv_.size(): var q0 := pv_[i]; pv_[i] = Vector3(q0.x, -q0.z, q0.y + 0.5); nn_[i] = Vector3(nn_[i].x, -nn_[i].z, nn_[i].y)
	ar[Mesh.ARRAY_VERTEX] = pv_; ar[Mesh.ARRAY_NORMAL] = nn_; fa.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); var fs := ShaderMaterial.new(); fs.shader = load("res://shaders/flamme.gdshader"); fs.set_shader_parameter("grain", load("res://textures/bruit.png")); _feu_mat = fs; fa.surface_set_material(0, fs)
	var fmm := MultiMesh.new(); fmm.transform_format = MultiMesh.TRANSFORM_3D; fmm.mesh = fa; fmm.instance_count = 4; fmm.custom_aabb = AABB(Vector3(-2, -1, 0), Vector3(4, 3, 9)); _flamme.multimesh = fmm; _flamme.visible = false; _flamme.layers = 2; _flamme.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_flamme); _lueur.omni_range = 8.0; _lueur.light_specular = 0.0; _lueur.omni_attenuation = 1.4; _lueur.visible = false; add_child(_lueur)
	var ho := or_.duplicate(); ho.albedo_color = Color(1.0, 0.42, 0.10, 0.55); var hq := QuadMesh.new(); hq.size = Vector2(3.4, 1.9); hq.material = ho; _halo.mesh = hq; _halo.layers = 2; _halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _lueur.add_child(_halo)
	var eq := QuadMesh.new(); eq.size = Vector2(0.011, 0.075); var es := StandardMaterial3D.new(); es.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; es.vertex_color_use_as_albedo = true; es.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; es.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; es.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; es.albedo_color = Color(3, 2.4, 1.6); eq.material = es
	_etincelles.process_material = em; _etincelles.draw_pass_1 = eq; _etincelles.amount = 40; _etincelles.lifetime = 0.55; _etincelles.one_shot = true; _etincelles.explosiveness = 0.95; _etincelles.emitting = false; _etincelles.top_level = true; _etincelles.layers = 2; _etincelles.visibility_aabb = AABB(Vector3(-8, -4, -8), Vector3(16, 12, 16)); add_child(_etincelles)
	_traces = MultiMesh.new(); _traces.transform_format = MultiMesh.TRANSFORM_3D; _traces.use_colors = true; var pm := PlaneMesh.new(); pm.size = Vector2(0.24, 1.0)
	var tm := StandardMaterial3D.new(); tm.vertex_color_use_as_albedo = true; tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; tm.roughness = 0.7; tm.render_priority = -1; pm.material = tm
	_traces.mesh = pm; _traces.instance_count = 900; _traces.visible_instance_count = 0; _traces.custom_aabb = AABB(Vector3(-2000, -5, -2000), Vector3(4000, 20, 4000))
	var tr := MultiMeshInstance3D.new(); tr.multimesh = _traces; tr.top_level = true; tr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(tr)
	for x in [-0.66, 0.66]:
		var l := SpotLight3D.new(); l.position = Vector3(x, 0.95, -2.3); l.rotation.x = deg_to_rad(-4); l.spot_range = 70; l.spot_angle = 32; l.spot_attenuation = 0.8; l.light_energy = 60; l.light_color = Color("#fff2d8"); l.visible = false; add_child(l); _phares.append(l)

func _sons() -> void:
	for n in ["moteur", "moteur2", "pneus", "vent", "choc", "klaxon", "turbo", "tole", "portiere", "petarade"]:
		var a := AudioStreamPlayer.new(); a.volume_db = -60.0; add_child(a); _son[n] = a
		if n in ["tole", "portiere"]: a.stream = load("res://sons/%s.wav" % n); a.volume_db = -7.0
		elif n in ["choc", "turbo", "petarade"]: a.stream = load("res://sons/%s.wav" % n)
		elif n in ["pneus", "vent"]: a.stream = _boucle(n); a.play()
	var b := AudioStreamWAV.new(); var d := PackedByteArray(); d.resize(3600); b.format = AudioStreamWAV.FORMAT_16_BITS; b.mix_rate = 22050
	for i in 1800: d.encode_s16(i * 2, int(sin(i * TAU * 1050.0 / 22050.0) * 9000.0 * minf(1.0, minf(i, 1800 - i) / 120.0)))
	b.data = d; var ab := AudioStreamPlayer.new(); ab.stream = b; ab.volume_db = -13.0; add_child(ab); _son.bip = ab
	var tw := AudioStreamWAV.new(); var td := PackedByteArray(); td.resize(1200); tw.format = AudioStreamWAV.FORMAT_16_BITS; tw.mix_rate = 22050 # relais des clignotants
	for i in 600: td.encode_s16(i * 2, int((sin(i * TAU * 2300.0 / 22050.0) + 0.6 * sin(i * TAU * 3700.0 / 22050.0)) * 9000.0 * exp(-i / 70.0)))
	tw.data = td; var at := AudioStreamPlayer.new(); at.stream = tw; at.volume_db = -16.0; add_child(at); _son.tic = at

static var _boucles := {}
static func _boucle(n: String) -> AudioStreamWAV:
	if not _boucles.has(n): var w: AudioStreamWAV = load("res://sons/%s.wav" % n).duplicate(); w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = int(w.get_length() * w.mix_rate); _boucles[n] = w
	return _boucles[n]

## Bouffée à l'échappement : le turbo se vide, ou la nitro s'allume.
func _souffler(f: float, feu := Color.BLACK) -> void: eclat.emit(to_global(Vector3(-0.55 * float(fiche.get("demi_l", 0.93)), 0.36, float(fiche.boite[4]) + 0.1)), f, Color(0.62, 0.64, 0.68), feu)
var _flamme := MultiMeshInstance3D.new()
var _nitro_av := false
func _jet(dt: float) -> void: # quatre flammes de nitro, brûlantes : elles débordent dans l'image et éclairent la route
	var on := nitro_on and nitro > 0 and conducteur and gaz > 0
	if on and not _nitro_av: _souffler(0.8, Color(0.25, 0.45, 1.0) if genre == "electrique" else Color(1.0, 0.45, 0.10))
	_nitro_av = on; _jet_f = move_toward(_jet_f, 1.0 if on else 0.0, dt * (9.0 if on else 4.0)); _flamme.visible = _jet_f > 0.02; _lueur.visible = _flamme.visible; if not _flamme.visible: return
	var dl: float = fiche.get("demi_l", 0.93); var z := -float(fiche.boite[1]); var bleu := genre == "electrique"; _feu_mat.set_shader_parameter("force", _jet_f); _feu_mat.set_shader_parameter("coeur", Color(0.75, 0.88, 1.0) if bleu else Color(1.0, 0.86, 0.62)); _feu_mat.set_shader_parameter("bord", Color(0.10, 0.32, 1.0) if bleu else Color(1.0, 0.33, 0.03))
	for i in 4: var x: float = [-0.66, -0.50, 0.50, 0.66][i]; var k := _jet_f * randf_range(0.88, 1.12); _flamme.multimesh.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(k, k, (1.5 + 0.012 * minf(vitesse_kmh(), 100.0)) * k)), Vector3(x * dl, 0.36, z - 0.06)))
	_lueur.position = Vector3(0, 0.45, z + 1.7); _lueur.light_energy = _jet_f * randf_range(5.0, 7.5); _lueur.light_color = Color("#5a8cff") if bleu else Color("#ff9a3c"); _halo.scale = Vector3.ONE * _jet_f * randf_range(0.9, 1.05); (_halo.mesh.surface_get_material(0) as StandardMaterial3D).albedo_color = Color(0.15, 0.35, 1.0, 0.5) if bleu else Color(1.0, 0.42, 0.10, 0.5)
var _feu_mat: ShaderMaterial
var _lueur := OmniLight3D.new()
var _halo := MeshInstance3D.new()
## Drapeau du Togo, à l'arrière gauche : le vent de la course le déplie, le soleil le traverse.
var drapeau := true
var _hampe: Node3D
var _toile: ShaderMaterial
var _battement := 0.05
func planter() -> void:
	if _hampe: _hampe.queue_free(); _hampe = null
	if not drapeau or fiche.is_empty() or fiche.has("penche") or fiche.has("siege"): return
	_hampe = Node3D.new(); var dl: float = fiche.get("demi_l", 0.93); var h: float = fiche.boite[5]; var z := -float(fiche.boite[1]); _hampe.position = Vector3(-dl * 0.80, h * 0.50, z - 0.22); _hampe.rotation = Vector3(-0.10, 0, 0.05)
	var t := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.008; c.bottom_radius = 0.014; c.height = 1.55; c.radial_segments = 8; c.rings = 1; t.mesh = c; t.position.y = 0.775; t.material_override = Matieres.couleur(Color("#26282b"), 0.35, 0.8); _hampe.add_child(t)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var nx := 22; var ny := 8; var l := 0.80; var ha := 0.495
	for i in nx: for j in ny: for o: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]: var u := Vector2(float(i + o.x) / nx, float(j + o.y) / ny); st.set_uv(u); st.set_normal(Vector3.RIGHT); st.add_vertex(Vector3(0, -u.y * ha, u.x * l))
	var f := MeshInstance3D.new(); f.mesh = st.commit(); f.position = Vector3(0, 1.53, 0); f.rotation.y = deg_to_rad(-62); f.custom_aabb = AABB(Vector3(-0.5, -1.2, -0.2), Vector3(1, 1.6, 1.4)); _toile = Matieres.shader("drapeau"); f.material_override = _toile; _hampe.add_child(f)
	for n: MeshInstance3D in [t, f]: n.layers = 2
	add_child(_hampe); _hampe.visible = not dedans
var _jet_f := 0.0

## Chaque famille a sa voix : deux boucles, l'une au ralenti, l'autre en charge, et son klaxon.
func _famille(g: String) -> void:
	if g == genre: return
	genre = g; _son.moteur.stream = _boucle("moteur_%s_bas" % g); _son.moteur2.stream = _boucle("moteur_%s_haut" % g); _son.klaxon.stream = _boucle("klaxon_" + g); _son.moteur.play(); _son.moteur2.play()

func phares(on: bool, chauffe := false) -> void:
	for l: Light3D in _phares:
		l.visible = on
		if l is SpotLight3D: # au chargement : un faisceau immense et presque éteint, pour toucher toutes les matières
			if not l.has_meta("vrai"): l.set_meta("vrai", [l.spot_range, l.spot_angle, l.light_energy])
			var r: Array = l.get_meta("vrai"); l.spot_range = 900.0 if chauffe else r[0]; l.spot_angle = 89.0 if chauffe else r[1]; l.light_energy = 0.001 if chauffe else r[2]

## On lâche les gaz haut dans les tours : l'échappement des sportives claque et crache une flamme.
var _pet_t := 0.0; var _pet_n := 0
func _petarade(dt: float) -> void:
	if genre not in ["hypercar", "berline"]: return
	_pet_t = maxf(0.0, _pet_t - dt)
	if _pied > 0.8 and gaz < 0.1 and regime > 0.62 and _pet_t <= 0 and conducteur: _pet_n = 3 if genre == "hypercar" else 1; _pet_t = 0.05; _son.petarade.volume_db = -9.0 if genre == "hypercar" else -17.0; _son.petarade.pitch_scale = randf_range(0.9, 1.12); _son.petarade.play()
	elif _pet_n > 0 and _pet_t <= 0:
		_pet_n -= 1; _pet_t = randf_range(0.09, 0.17) if _pet_n else 1.2
		if genre == "hypercar": _souffler(0.5, Color(1.0, 0.55, 0.22))

func vitesse_kmh() -> float: return Vector2(velocity.x, velocity.z).length() * 3.6

func placer(t: Transform3D) -> void:
	global_transform = t; velocity = Vector3.ZERO; rapport = 0; regime = 0.25; _haut = 0; _vrille = 0.0; _braq = 0.0; _pied = 0.0; reset_physics_interpolation()

func _physics_process(dt: float) -> void:
	var av := -global_basis.z; var dr := global_basis.x
	_petarade(dt); _pied = move_toward(_pied, gaz, dt * (3.6 if gaz > _pied else 9.0)); var gaz_ := _pied
	var vh := Vector3(velocity.x, 0, velocity.z); var vf := vh.dot(av); var vl := vh.dot(dr); var vf0 := vf
	var k: Dictionary = CONDUITES[conduite]; _braq = lerpf(_braq, volant, 1.0 - exp(-dt * k.volant * (2.6 if absf(volant) < absf(_braq) else 1.9) * lerpf(1.25, 0.72, clampf(absf(vf) / 45.0, 0, 1)))) if absf(volant - _braq) > 0.002 else volant # le volant s'enroule en douceur et revient plus vite
	en_air = not is_on_floor() or _envol
	if en_air:
		temps_air += dt; _lacet_v = 0.0; rotate_y(-_braq * 1.1 * dt); velocity.y -= PESANTEUR * dt
		if nitro_on and nitro > 0: velocity += av * 9.0 * dt; nitro = maxf(0, nitro - dt * 0.3)
		regime = lerpf(regime, 1.02, minf(1, dt * 3)); derape = false; glisse = 0
	else:
		if temps_air > 0.45: choc.emit(temps_air * 8.0); nitro = minf(1, nitro + temps_air * 0.12)
		temps_air = 0
		sur_route = quartier == null or quartier.sur_route(global_position)
		var vmax := vmax_base; var acc := accel; var adh := adherence
		if not sur_route: vmax *= 0.8; adh *= 0.72; vf -= vf * 0.12 * dt
		if nitro_on and nitro > 0: vmax *= 1.0 if fiche.has("limite") else 1.28; acc *= 1.5 if fiche.has("limite") else 2.0; nitro = maxf(0, nitro - dt * 0.3)
		else: nitro = minf(1, nitro + dt * (0.05 + (0.16 if derape else 0.0)))
		# boîte : la poussée dépend du rapport et du régime, avec une courte coupure à chaque passage
		var haut := func(i: int) -> float: return RAPPORTS[i] * vmax_base * 1.02
		if passage > 0: passage -= dt
		elif rapport < 5 and vf > haut.call(rapport) * 0.97:
			rapport += 1; passage = 0.2
			if gaz > 0.7 and vf > 9: _son.turbo.volume_db = MOTEURS[genre].turbo + 3.0 * float(rapport > 2); _son.turbo.pitch_scale = randf_range(0.92, 1.1); _son.turbo.play(); _souffler(0.35)
		elif rapport > 0 and vf < haut.call(rapport - 1) * 0.62: rapport -= 1
		var bas: float = haut.call(rapport - 1) * 0.6 if rapport else 0.0; var r := clampf((vf - bas) / (haut.call(rapport) - bas), 0, 1)
		regime += (0.25 + 0.75 * clampf(absf(vf) / haut.call(rapport), 0, 1.04) - regime) * minf(1, dt * 12)
		var pousse := acc * 0.46 * pow(RAPPORTS[0] / RAPPORTS[rapport], 0.62) * (0.72 + 0.55 * r - 0.45 * r * r); pousse /= pow(1.0 + pow(pousse / 14.0, 4.0), 0.25) # les pneus ne passent pas plus que leur adhérence
		if gaz > 0 and vf >= 0: vf += pousse * maxf(gaz_, 0.25 * gaz) * (1.0 - 0.45 * sin(PI * clampf(passage / 0.2, 0.0, 1.0))) * dt # le passage se sent sans à-coup
		elif gaz > 0 and vf < 0: vf += acc * 0.8 * dt
		if frein:
			_appui = move_toward(_appui, 1.0, dt * 4.5)
			if vf > 3: vf -= (24 + 0.4 * vf) * (0.35 + 0.65 * _appui) * dt
			elif vf > -vmax * 0.18: vf -= acc * 0.3 * dt
		else: _appui = 0.0
		if gaz <= 0 and not frein: vf -= vf * 0.32 * dt
		if vf > vmax: vf -= (vf - vmax) * 2.5 * dt
		vf -= signf(vf) * vf * vf / (vmax_base * vmax_base) * acc * 0.1 * dt
		adh *= 1.0 - mouille * (0.10 if conduite == "Facile" else 0.24); vmax *= 1.0 - 0.14 * degats
		if frein_main: adh *= 0.35; vf -= vf * 0.25 * dt
		var tient := adherence * 12.5 * (1.3 if frein_main else 1.0) * (1.0 if sur_route else 0.8)
		var but := -_braq * (1.15 if frein_main else 1.0) * clampf(vf / 11.0, -1, 1) * minf(minf(braquage, k.lacet), minf(tient, k.lateral * (1.6 if frein_main else 1.0)) / maxf(6, absf(vf)))
		_lacet_v = lerpf(_lacet_v, but, 1.0 - exp(-dt * (22.0 if absf(vf) < 6.0 else k.poids))); rotate_y(_lacet_v * dt) # la caisse a du poids : elle entre dans le virage puis se cale
		if k.aide > 0 and absf(volant) < 0.2 and vf > 6 and quartier and not frein_main: # la voiture se remet doucement dans l'axe de la rue
			var d := quartier.sens(global_position, av); var da := wrapf(atan2(-d.x, -d.y) - rotation.y, -PI, PI) if d != Vector2.ZERO else 0.0
			if absf(da) < 0.55: rotate_y(da * k.aide * 1.5 * dt)
		vf -= absf(_braq) * clampf((absf(vf) - 25) / 30, 0, 1) * vf * 0.3 * dt
		adh *= 1 - 0.3 * clampf(absf(vf) / vmax_base, 0, 1)
		# la glisse se calcule sur l'ancienne direction, puis s'éteint avec l'adhérence
		vl *= exp(-adh * dt); vh = av * vf + dr * vl; glisse = absf(vh.dot(global_basis.x)); derape = glisse > 6.0 and vh.length() > 12
		velocity.x = vh.x; velocity.z = vh.z; velocity.y = maxf(velocity.y, 0) if is_on_floor() and get_floor_normal().y > 0.999 else velocity.y
		velocity.y -= PESANTEUR * dt
	if absf(_vrille) > 0.01: rotate_y(_vrille * dt); _vrille *= exp(-dt * 3.2)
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
			if trafic and c.get_collider() and c.get_collider().has_meta("vehicule"): # les deux voitures se poussent : la nôtre perd l'élan qu'elle donne à l'autre
				var w := trafic.percuter(c.get_collider().get_meta("vehicule"), c.get_position(), c.get_normal(), avant, float(fiche.get("masse", 1.0))); var ch := w - avant; velocity.x = w.x; velocity.z = w.z; f = trafic.choc_f
				if f > 1.5: touche(f, c.get_position()); var bras := c.get_position() - global_position; _vrille = clampf(_vrille + (bras.z * ch.x - bras.x * ch.z) * 0.16, -1.5, 1.5); _v_tang -= ch.dot(av) * 0.02; _v_roul += ch.dot(dr) * 0.03
				break
			if f > 2: touche(f, c.get_position())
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
	if casse and f > 3.5:
		degats = minf(1.0, degats + (f - 2.5) * 0.007); var p := to_local(ou); p.y = clampf(p.y, 0.55, 0.95); var w := clampf((f - 2.0) * 0.022, 0.05, 0.22); var i := 0
		while i < _bosses.size() and Vector3(_bosses[i].x, _bosses[i].y, _bosses[i].z).distance_to(p) > 0.55: i += 1
		if i < _bosses.size(): _bosses[i].w = minf(0.26, _bosses[i].w + w * 0.6)
		else:
			if i >= 6: _bosses.pop_front()
			_bosses.append(Vector4(p.x, p.y, p.z, w))
		_marquer()
	if f > 4: eclat.emit(ou, clampf(f * 0.09, 0.7, 2.2), Color(0.66, 0.58, 0.48), Color(0.9, 0.35, 0.08) if f > 9 else Color.BLACK)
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

## Quelqu'un secoue la portière : la caisse tangue, la tôle sonne.
func bousculer(cote: float) -> void: _v_roul += cote * 0.55; _son.tole.pitch_scale = randf_range(0.9, 1.15); _son.tole.play(); if casse: degats = minf(1.0, degats + 0.012)
func claquer() -> void: _son.portiere.play()

func klaxonner() -> void:
	_klaxon_t = 0.32; if not _son.klaxon.playing: _son.klaxon.volume_db = -11.0; _son.klaxon.play()
func _klaxonner(dt: float) -> void: # la note tient tant que la touche est tenue
	if not _son.klaxon.playing: return
	_klaxon_t -= dt; if klaxon_tenu: _klaxon_t = maxf(_klaxon_t, 0.04)
	if _klaxon_t <= 0: _son.klaxon.volume_db -= dt * 420.0; if _son.klaxon.volume_db < -55: _son.klaxon.stop()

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
	_v_roul += (((clampf(-_braq * absf(vf) * 0.045, -0.55, 0.55) if fiche.has("penche") else clampf(_braq * absf(vf) * 0.0019, -0.075, 0.075)) - _roulis) * 70.0 - _v_roul * 9.5) * pas; _roulis += _v_roul * pas
	_radar(dt, vf); _clignoter(dt, vf); if _direction: _direction.rotation = Vector3(1.15, 0, 0); _direction.rotate_object_local(Vector3.UP, -_braq * 1.7)
	_caisse.position.y = _haut; _caisse.rotation = Vector3(_nez + _tangage, 0, _roulis)
	_rot = fposmod(_rot - vf * dt / rayon, TAU)
	for i in 4:
		var p := _roues[i]; var b: Vector3 = p.get_meta("base"); p.position = Vector3(b.x, lerpf(p.position.y, maxf(h[i], -0.12) + b.y, minf(1, dt * 22)), b.z); p.rotation.y = -_braq * 0.5 if b.z < 0 else 0.0
	_animer_jantes(dt, vf); _poser_roues()
	if dedans and _interieur: for q: Array in [["regime", regime], ["vitesse", vitesse_kmh()], ["centre", Vector2(global_position.x, global_position.z)], ["cap", global_rotation.y], ["charge", nitro]]: _interieur.set_shader_parameter(q[0], q[1])
	_stop.emission_energy_multiplier = 7.0 if frein or frein_main else 1.3 if _phares[0].visible else 0.35
	if _feux_casses: _feux_casses.set_shader_parameter("force", _stop.emission_energy_multiplier)
	var v := absf(vf); var patine := derape or (frein_main and v > 6) or (gaz > 0.9 and v < 9 and v > 0.5); var pous := not sur_route and v > 7
	for i in 2:
		var g := _fumees[i]; g.emitting = not vol and (patine or pous); (g.process_material as ParticleProcessMaterial).color = Color(0.72, 0.47, 0.31, 0.34) if not sur_route else Color(0.80, 0.78, 0.76, 0.17)
		var q := to_global(Vector3((-0.85 if i == 0 else 0.85) * float(fiche.get("demi_l", 0.93)) / 0.93, 0.02 + _haut, fiche.essieu))
		if not vol and (patine if sur_route else v > 1.5):
			var d: Vector3 = _trace_p[i]
			if d == Vector3.INF or d.distance_to(q) > 3: _trace_p[i] = q
			elif d.distance_to(q) > 0.45: _tracer(d, q); _trace_p[i] = q
		else: _trace_p[i] = Vector3.INF
	var mo: Dictionary = MOTEURS[genre]; var u := clampf((regime - 0.25) / 0.8, 0, 1); _tours = lerpf(_tours, lerpf(mo.mini, mo.maxi, u) * ton, minf(1, dt * 14)); var x := smoothstep(0.10, 0.48, u); var ch := clampf(gaz + 0.35 * float(nitro_on and nitro > 0), 0, 1.2)
	_charge = lerpf(_charge, 0.0 if passage > 0 else ch, minf(1, dt * (26 if passage > 0 else 9))); var g0: float = mo.gain - 13.0 - (4.0 if dedans else 0.0) - (0.0 if conducteur else 60.0)
	_son.moteur.pitch_scale = clampf(_tours / mo.bas, 0.4, 3.0); _son.moteur2.pitch_scale = clampf(_tours / mo.haut, 0.2, 2.5); _son.moteur.volume_db = g0 + linear_to_db(sqrt(1.0 - x * 0.92) * (0.62 + 0.38 * _charge)); _son.moteur2.volume_db = g0 + linear_to_db(sqrt(maxf(x, 0.0004)) * (0.34 + 0.66 * _charge) * (0.85 + 0.35 * u)); _klaxonner(dt); _jet(dt); if _toile: _battement = lerpf(_battement, clampf(absf(vitesse_kmh()) / 110.0, 0.05, 1.0), minf(1.0, dt * 1.5)); _toile.set_shader_parameter("elan", _battement)
	_son.pneus.volume_db = lerpf(_son.pneus.volume_db, linear_to_db(clampf((glisse - 4) / 22, 0.0005, 0.4)) if sur_route and not vol else -60.0, minf(1, dt * 12)); _son.vent.volume_db = linear_to_db(clampf(v / vmax_base, 0.001, 1) ** 2 * 0.35 + 0.0005)

func _tracer(a: Vector3, b: Vector3) -> void:
	var d := b - a; var l := d.length(); var z := d / l; var x := Vector3.UP.cross(z).normalized()
	_traces.set_instance_transform(_trace_n % _traces.instance_count, Transform3D(Basis(x, z.cross(x), z * (l + 0.05)), (a + b) / 2 + Vector3.UP * 0.012)); _traces.set_instance_color(_trace_n % _traces.instance_count, Color(0.02, 0.02, 0.02, 0.5) if sur_route else Color(0.13, 0.055, 0.025, 0.38)); _trace_n += 1; _traces.visible_instance_count = mini(_trace_n, _traces.instance_count)
