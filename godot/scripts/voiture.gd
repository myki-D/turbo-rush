class_name Voiture extends CharacterBody3D
## Conduite reprise du jeu web : boîte à six rapports, nitro, dérapage, sauts. Unités : mètres et secondes.
signal eclat(ou: Vector3, force: float, teinte: Color, feu: Color) # bouffée de particules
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
var _verre: StandardMaterial3D
var _garnis: Array[StandardMaterial3D] = []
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
	reparer(); _placer_oranges(); _modele()

func regler(c: String) -> void:
	conduite = c if CONDUITES.has(c) else "Facile"; if fiche.is_empty(): return
	var k: Dictionary = CONDUITES[conduite]; vmax_base = fiche.vmax * k.vmax; accel = fiche.accel * k.accel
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
	_verre = null; _garnis.clear()
	_stop = lum.call(Color("#c4040a"), 0.35)
	var vitre := Matieres.couleur(Color(0.03, 0.045, 0.05, 0.38), 0.03, 0.0); vitre.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; vitre.metallic_specular = 0.9; vitre.clearcoat_enabled = true; vitre.clearcoat_roughness = 0.0; _verre = vitre
	Matieres.habiller(scene, {"peinture": _peinture, "toit": vernis.call(Color(0.02, 0.02, 0.023)), "laque": vernis.call(Color(0.015, 0.016, 0.018)), "vitre": vitre, "feu_rouge": _stop, "feu_blanc": lum.call(Color("#eef4ff"), 2.2), "chrome": Matieres.couleur(Color("#e4e8ee"), 0.07, 1.0), "optique": Matieres.couleur(Color("#aab4c2"), 0.08, 0.7),
		"alu": Matieres.couleur(Color("#b8bdc4"), 0.3, 0.9), "jante": Matieres.couleur(Color("#2b2d31"), 0.28, 0.8), "jante_usinee": Matieres.couleur(Color("#c8ccd4"), 0.2, 0.95), "pneu": Matieres.couleur(Color("#121213"), 0.86), "plastique": Matieres.couleur(Color("#161617"), 0.62), "noir": Matieres.couleur(Color("#08080a"), 0.7)})
	for n: Node3D in scene.find_children("*", "MeshInstance3D", true, false):
		for i in (n as MeshInstance3D).mesh.get_surface_count(): var mg := (n as MeshInstance3D).get_active_material(i); if mg is StandardMaterial3D and mg != _verre and not n.name.begins_with("Roue"): _garnis.append(mg)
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
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var dz := siege().z; var h: float = siege().y; var l := float(fiche.boite[3]) / 1.169
	var piece := func(m: PrimitiveMesh, c: Color, o: Vector3, r := Vector3.ZERO) -> void:
		var a := m.get_mesh_arrays(); var b := Basis.from_euler(r); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		for i: int in a[Mesh.ARRAY_INDEX]: st.set_color(c.srgb_to_linear()); st.set_normal(b * n[i]); st.add_vertex((b * v[i] + o) * Vector3(l, 1, 1) + Vector3(0, h, dz))
	var bloc := func(t: Vector3) -> BoxMesh: var m := BoxMesh.new(); m.size = t; return m
	var gelule := func(r: float, ht: float) -> CapsuleMesh: var m := CapsuleMesh.new(); m.radius = r; m.height = ht; m.radial_segments = 12; m.rings = 3; return m
	var noir := Color("#1b1c1f"); var cuir := Color("#6b4a34"); var gris := Color("#3a3d42")
	piece.call(bloc.call(Vector3(1.36, 0.16, 0.34)), noir, Vector3(0, 1.10, -1.02), Vector3(0.12, 0, 0)); piece.call(bloc.call(Vector3(0.42, 0.17, 0.02)), Color("#27506b"), Vector3(0.02, 1.23, -0.88), Vector3(-0.2, 0, 0)); piece.call(bloc.call(Vector3(0.30, 0.12, 0.02)), Color("#2d5a74"), Vector3(-0.38, 1.21, -0.90), Vector3(-0.2, 0, 0))
	for x: float in [-0.38, 0.38]: # dossier, coussin, appuie-tête
		piece.call(bloc.call(Vector3(0.50, 0.62, 0.13)), cuir, Vector3(x, 1.10, -0.22), Vector3(-0.2, 0, 0)); piece.call(bloc.call(Vector3(0.27, 0.17, 0.10)), cuir.lightened(0.08), Vector3(x, 1.50, -0.14), Vector3(-0.2, 0, 0))
	var bas: Array = fiche.get("vue", []) # berlines : banquette plus avancée ; hypercars : deux places
	if bas.is_empty() or bas[4] > 0.9: piece.call(bloc.call(Vector3(1.24, 0.5, 0.13)), cuir, Vector3(0, 1.10, 1.98 if bas.is_empty() else 1.05), Vector3(-0.25, 0, 0))
	var tore := TorusMesh.new(); tore.inner_radius = 0.155; tore.outer_radius = 0.185; tore.rings = 20; tore.ring_segments = 6
	if dedans: _poste(l, h, noir, gris, cuir, piece, bloc); _finir(st); return
	piece.call(tore, noir, Vector3(-0.38, 1.13, -0.74), Vector3(1.15, 0, 0)); piece.call(bloc.call(Vector3(0.30, 0.03, 0.07)), gris, Vector3(-0.38, 1.13, -0.74), Vector3(1.15, 0, 0))
	if not conducteur: _finir(st); return
	var peau := Color("#5a3a28"); var polo := Color("#e6e2d8") # le conducteur, mains sur le volant
	piece.call(gelule.call(0.17, 0.62), polo, Vector3(-0.38, 1.05, -0.36), Vector3(-0.12, 0, 0)); piece.call(gelule.call(0.105, 0.25), peau, Vector3(-0.38, 1.47, -0.34)); piece.call(gelule.call(0.112, 0.20), Color("#15110f"), Vector3(-0.38, 1.53, -0.32))
	for s: float in [-1.0, 1.0]: piece.call(gelule.call(0.055, 0.34), polo, Vector3(-0.38 + s * 0.21, 1.15, -0.44), Vector3(0.75, 0, 0)); piece.call(gelule.call(0.043, 0.32), peau, Vector3(-0.38 + s * 0.19, 1.10, -0.62), Vector3(1.35, 0, 0))
	_finir(st)

func _finir(st: SurfaceTool) -> void:
	var mt := StandardMaterial3D.new(); mt.vertex_color_use_as_albedo = true; mt.roughness = 0.75; mt.metallic_specular = 0.12 if dedans else 0.5; mt.albedo_color = Color(3.4, 3.3, 3.2) if dedans else Color.WHITE; mt.disable_receive_shadows = dedans; var n := MeshInstance3D.new(); n.mesh = st.commit(); n.material_override = mt; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.layers = 2; _caisse.add_child(n); _cabine = n

## Vue au volant : planche de bord détaillée, contre-portes, et un volant qui tourne avec les mains.
func _poste(l: float, h: float, noir: Color, gris: Color, cuir: Color, piece: Callable, bloc: Callable) -> void:
	piece.call(bloc.call(Vector3(1.66, 0.05, 0.92)), Color("#101113"), Vector3(0, 1.15, -1.34), Vector3(0.03, 0, 0)); piece.call(bloc.call(Vector3(1.60, 0.10, 0.42)), Color("#101113"), Vector3(0, 1.165, -1.50)); piece.call(bloc.call(Vector3(1.62, 0.34, 0.10)), noir, Vector3(0, 0.98, -0.92)); piece.call(bloc.call(Vector3(0.44, 0.05, 0.22)), Color("#101113"), Vector3(-0.38, 1.235, -0.98), Vector3(0.10, 0, 0)) # casquette des compteurs
	piece.call(bloc.call(Vector3(1.40, 0.02, 0.02)), Color("#a9adb3"), Vector3(0, 1.075, -0.868)); piece.call(bloc.call(Vector3(0.22, 0.30, 0.95)), gris, Vector3(0, 0.80, -0.42)); piece.call(bloc.call(Vector3(0.05, 0.14, 0.05)), noir, Vector3(0, 1.0, -0.52), Vector3(-0.2, 0, 0))
	for x: float in [-0.62, -0.16, 0.16, 0.62]: piece.call(bloc.call(Vector3(0.13, 0.07, 0.02)), Color("#0c0c0e"), Vector3(x, 1.115, -0.865)) # aérateurs
	for i in 5: piece.call(bloc.call(Vector3(0.05, 0.03, 0.012)), Color("#5b7f94") if i % 2 else Color("#8f979f"), Vector3(-0.12 + i * 0.06, 1.02, -0.865))
	for s: float in [-1.0, 1.0]: piece.call(bloc.call(Vector3(0.06, 0.46, 1.5)), gris, Vector3(s * 0.79, 0.90, -0.15)); piece.call(bloc.call(Vector3(0.10, 0.05, 0.62)), cuir, Vector3(s * 0.74, 1.0, -0.25))
	piece.call(bloc.call(Vector3(1.5, 0.04, 2.9)), Color("#141416"), Vector3(0, 0.50, 0.55)); piece.call(bloc.call(Vector3(0.22, 0.062, 0.03)), Color("#0e0f11"), Vector3(0.0, 1.635, -0.86), Vector3(0.15, 0.25, 0)); piece.call(bloc.call(Vector3(0.20, 0.048, 0.005)), Color("#46525c"), Vector3(-0.004, 1.634, -0.843), Vector3(0.15, 0.25, 0)) # plancher, rétroviseur
	var vu: Array = fiche.get("vue", [])
	if vu.size() > 4 and vu[4] < 0.9: # hypercars : dessus de porte garni
		for s: float in [-1.0, 1.0]: piece.call(bloc.call(Vector3(0.20, 0.05, 1.9)), Color("#17181b"), Vector3(s * 0.79, float(vu[4]) - 0.04 - h, -0.25 - siege().z), Vector3(0.035, 0, s * -0.12))
	var ciel_ := Color("#5d5b57"); piece.call(bloc.call(Vector3(1.40, 0.04, 2.7)), ciel_, Vector3(0, 1.775, 0.62)); piece.call(bloc.call(Vector3(1.40, 0.07, 0.12)), ciel_, Vector3(0, 1.755, -0.72), Vector3(0.5, 0, 0)) # pavillon
	for s: float in [-1.0, 1.0]:
		var bas_ := Vector3(s * 0.80, 1.12, -1.36); var ht := Vector3(s * 0.66, 1.77, -0.70); var ax := (ht - bas_).normalized(); var ba := Basis(ax.cross(Vector3.FORWARD).normalized(), ax, ax.cross(Vector3.FORWARD).normalized().cross(ax)); piece.call(bloc.call(Vector3(0.075, 0.95, 0.10)), ciel_.darkened(0.25), (bas_ + ht) / 2, ba.get_euler()) # montants du pare-brise
		for z: float in [0.36, 1.45]: piece.call(bloc.call(Vector3(0.06, 0.80, 0.13)), ciel_.darkened(0.3), Vector3(s * 0.74, 1.42, z), Vector3(0, 0, s * 0.17))
		piece.call(bloc.call(Vector3(0.05, 0.07, 2.6)), ciel_.darkened(0.2), Vector3(s * 0.68, 1.745, 0.55)); piece.call(bloc.call(Vector3(0.03, 0.10, 0.10)), ciel_.darkened(0.45), Vector3(s * 0.655, 1.68, 0.12))
	_direction = Node3D.new(); _direction.position = Vector3(-0.38 * l, 1.13 + h, -0.70 + siege().z); _direction.rotation.x = 1.15; _caisse.add_child(_direction); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p := func(m: PrimitiveMesh, c: Color, o: Vector3, r := Vector3.ZERO) -> void:
		var a := m.get_mesh_arrays(); var b := Basis.from_euler(r); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		for i: int in a[Mesh.ARRAY_INDEX]: st.set_color(c.srgb_to_linear()); st.set_normal(b * n[i]); st.add_vertex(b * v[i] + o)
	var t := TorusMesh.new(); t.inner_radius = 0.160; t.outer_radius = 0.192; t.rings = 40; t.ring_segments = 10; p.call(t, noir, Vector3.ZERO); var moy := CylinderMesh.new(); moy.top_radius = 0.052; moy.bottom_radius = 0.062; moy.height = 0.05; moy.radial_segments = 20; p.call(moy, gris, Vector3.ZERO)
	for a: Array in [[Vector3(0.10, 0, 0), Vector3(0.14, 0.02, 0.035)], [Vector3(-0.10, 0, 0), Vector3(0.14, 0.02, 0.035)], [Vector3(0, 0, 0.10), Vector3(0.035, 0.02, 0.14)]]: p.call(bloc.call(a[1]), Color("#54585d"), a[0])
	var peau := Color("#3d2d25")
	for s: float in [-1.0, 1.0]: # mains à neuf heures et quart
		var pa := SphereMesh.new(); pa.radius = 0.042; pa.height = 0.11; pa.radial_segments = 12; pa.rings = 6; p.call(pa, peau, Vector3(s * 0.186, 0.012, 0.0), Vector3(PI / 2, 0, 0))
		for i in 4: var d := CapsuleMesh.new(); d.radius = 0.0125; d.height = 0.062; d.radial_segments = 8; d.rings = 2; p.call(d, peau, Vector3(s * 0.176, 0.036, -0.034 + i * 0.023), Vector3(0, 0, PI / 2))
		var av := CapsuleMesh.new(); av.radius = 0.038; av.height = 0.30; av.radial_segments = 10; av.rings = 3; p.call(av, peau, Vector3(s * 0.225, 0.075, 0.125), Vector3(1.05, 0, s * 0.18))
	var mt := StandardMaterial3D.new(); mt.vertex_color_use_as_albedo = true; mt.roughness = 0.6; mt.metallic_specular = 0.25; mt.albedo_color = Color(2.6, 2.5, 2.4); mt.disable_receive_shadows = true; var n := MeshInstance3D.new(); n.mesh = st.commit(); n.material_override = mt; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.layers = 2; _direction.add_child(n)

## Place du conducteur par rapport à une voiture ordinaire : hauteur et recul.
## Voitures basses : « vue » = rehausse, recul, puis la partie de caisse à vider (avant, arrière, hauteur).
func siege() -> Vector3:
	var w: Array = fiche.get("vue", [0, 0]); var s: Array = fiche.get("siege", [0, float(fiche.boite[5]) - 1.88 + float(w[0]), float(w[1])]); return Vector3(s[0], s[1], s[2])
func asseoir(on: bool) -> void:
	if on == conducteur: return
	conducteur = on; if _caisse: _habitacle(); var pi_ := _caisse.find_child("Pilote*", false, false) as Node3D; if pi_: pi_.visible = on

func voir_dedans(on: bool) -> void:
	if on == dedans: return
	dedans = on; if _caisse: _habitacle(); _vetir()

## De l'intérieur, la caisse se voit par l'envers : garnitures sombres et vitres claires.
func _vetir() -> void:
	if _peint_dedans == null: _peint_dedans = Shader.new(); _peint_dedans.code = (load("res://shaders/peinture.gdshader") as Shader).code.replace("shader_type spatial;", "shader_type spatial;\nrender_mode cull_disabled;")
	if fiche.has("penche"): return
	if fiche.has("siege"): # bus et camion : on ne garde que le poste de conduite
		for n: Node3D in _caisse.get_children(): if n != _cabine and n != _direction and not n.name.begins_with("Ombre"): n.visible = not dedans
		return
	_peinture.shader = _peint_dedans if dedans else load("res://shaders/peinture.gdshader")
	for m in _garnis: m.cull_mode = BaseMaterial3D.CULL_DISABLED if dedans else BaseMaterial3D.CULL_BACK
	for n: MeshInstance3D in _caisse.find_children("*", "MeshInstance3D", true, false):
		if n == _cabine or n.name.begins_with("Ombre") or _direction and _direction.is_ancestor_of(n): continue
		if dedans and not n.has_meta("plein"): n.set_meta("plein", n.mesh); n.mesh = _creuser(n.mesh)
		elif not dedans and n.has_meta("plein"): n.mesh = n.get_meta("plein"); n.remove_meta("plein")
	if _verre: _verre.albedo_color.a = 0.05 if dedans else 0.38; _verre.metallic_specular = 0.25 if dedans else 0.9; _verre.clearcoat_enabled = not dedans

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

func reparer() -> void: degats = 0.0; _bosses.clear(); _marquer()
func _marquer() -> void:
	var t: Array = _bosses.duplicate()
	while t.size() < 6: t.append(Vector4.ZERO)
	if _peinture: _peinture.set_shader_parameter("bosses", t); _peinture.set_shader_parameter("nb_bosses", _bosses.size())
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
	var fm := CylinderMesh.new(); fm.top_radius = 0.004; fm.bottom_radius = 0.045; fm.height = 0.42; fm.radial_segments = 8; fm.rings = 1; var fa := ArrayMesh.new(); var ar := fm.get_mesh_arrays(); var pv_: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]; for i in pv_.size(): var q0 := pv_[i]; pv_[i] = Vector3(q0.x, -q0.z, q0.y + 0.21)
	ar[Mesh.ARRAY_VERTEX] = pv_; fa.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); var fs := StandardMaterial3D.new(); fs.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; fs.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; fs.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; fs.cull_mode = BaseMaterial3D.CULL_DISABLED; fs.albedo_color = Color(0.30, 0.45, 1.1, 0.15); fa.surface_set_material(0, fs)
	var fmm := MultiMesh.new(); fmm.transform_format = MultiMesh.TRANSFORM_3D; fmm.mesh = fa; fmm.instance_count = 2; fmm.custom_aabb = AABB(Vector3(-2, 0, 0), Vector3(4, 1, 8)); _flamme.multimesh = fmm; _flamme.visible = false; _flamme.layers = 2; _flamme.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_flamme)
	var eq := QuadMesh.new(); eq.size = Vector2(0.011, 0.075); var es := StandardMaterial3D.new(); es.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; es.vertex_color_use_as_albedo = true; es.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; es.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; es.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; es.albedo_color = Color(3, 2.4, 1.6); eq.material = es
	_etincelles.process_material = em; _etincelles.draw_pass_1 = eq; _etincelles.amount = 40; _etincelles.lifetime = 0.55; _etincelles.one_shot = true; _etincelles.explosiveness = 0.95; _etincelles.emitting = false; _etincelles.top_level = true; _etincelles.layers = 2; _etincelles.visibility_aabb = AABB(Vector3(-8, -4, -8), Vector3(16, 12, 16)); add_child(_etincelles)
	_traces = MultiMesh.new(); _traces.transform_format = MultiMesh.TRANSFORM_3D; var pm := PlaneMesh.new(); pm.size = Vector2(0.24, 1.0)
	var tm := StandardMaterial3D.new(); tm.albedo_color = Color(0.02, 0.02, 0.02, 0.5); tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; tm.roughness = 0.7; tm.render_priority = -1; pm.material = tm
	_traces.mesh = pm; _traces.instance_count = 900; _traces.visible_instance_count = 0; _traces.custom_aabb = AABB(Vector3(-2000, -5, -2000), Vector3(4000, 20, 4000))
	var tr := MultiMeshInstance3D.new(); tr.multimesh = _traces; tr.top_level = true; tr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(tr)
	for x in [-0.66, 0.66]:
		var l := SpotLight3D.new(); l.position = Vector3(x, 0.95, -2.3); l.rotation.x = deg_to_rad(-4); l.spot_range = 70; l.spot_angle = 32; l.spot_attenuation = 0.8; l.light_energy = 60; l.light_color = Color("#fff2d8"); l.visible = false; add_child(l); _phares.append(l)

func _sons() -> void:
	for n in ["moteur", "moteur2", "pneus", "vent", "choc", "klaxon", "turbo", "tole", "portiere"]:
		var a := AudioStreamPlayer.new(); a.volume_db = -60.0; add_child(a); _son[n] = a
		if n in ["tole", "portiere"]: a.stream = load("res://sons/%s.wav" % n); a.volume_db = -7.0
		elif n in ["choc", "turbo"]: a.stream = load("res://sons/%s.wav" % n)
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
func _jet(dt: float) -> void: # deux dards bleutés, courts et presque transparents
	var on := nitro_on and nitro > 0 and conducteur and gaz > 0
	if on and not _nitro_av: _souffler(0.8, Color(0.25, 0.45, 1.0))
	_nitro_av = on; _jet_f = move_toward(_jet_f, 1.0 if on else 0.0, dt * 6.0); _flamme.visible = _jet_f > 0.02; if not _flamme.visible: return
	var dl: float = fiche.get("demi_l", 0.93); for i in 2: _flamme.multimesh.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(0.8, 0.8, _jet_f * randf_range(0.55, 1.0))), Vector3((i * 2 - 1) * 0.62 * dl, 0.36, float(fiche.boite[4]) - 0.02)))
var _jet_f := 0.0

## Chaque famille a sa voix : deux boucles, l'une au ralenti, l'autre en charge, et son klaxon.
func _famille(g: String) -> void:
	if g == genre: return
	genre = g; _son.moteur.stream = _boucle("moteur_%s_bas" % g); _son.moteur2.stream = _boucle("moteur_%s_haut" % g); _son.klaxon.stream = _boucle("klaxon_" + g); _son.moteur.play(); _son.moteur2.play()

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
		adh *= 1.0 - mouille * (0.10 if conduite == "Facile" else 0.24); vmax *= 1.0 - 0.14 * degats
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
	if casse and f > 7:
		degats = minf(1.0, degats + (f - 5.0) * 0.007); var p := to_local(ou); p.y = clampf(p.y, 0.55, 0.95); var w := clampf((f - 5.0) * 0.013, 0.04, 0.17); var i := 0
		while i < _bosses.size() and Vector3(_bosses[i].x, _bosses[i].y, _bosses[i].z).distance_to(p) > 0.55: i += 1
		if i < _bosses.size(): _bosses[i].w = minf(0.20, _bosses[i].w + w * 0.6)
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
	_stop.emission_energy_multiplier = 7.0 if frein or frein_main else 1.3 if _phares[0].visible else 0.35
	var v := absf(vf); var patine := derape or (frein_main and v > 6) or (gaz > 0.9 and v < 9 and v > 0.5); var pous := not sur_route and v > 7
	for i in 2:
		var g := _fumees[i]; g.emitting = not vol and (patine or pous); (g.process_material as ParticleProcessMaterial).color = Color(0.72, 0.47, 0.31, 0.34) if not sur_route else Color(0.86, 0.86, 0.88, 0.30)
		var q := to_global(Vector3((-0.85 if i == 0 else 0.85) * float(fiche.get("demi_l", 0.93)) / 0.93, 0.02 + _haut, fiche.essieu))
		if patine and not vol and sur_route:
			var d: Vector3 = _trace_p[i]
			if d == Vector3.INF or d.distance_to(q) > 3: _trace_p[i] = q
			elif d.distance_to(q) > 0.45: _tracer(d, q); _trace_p[i] = q
		else: _trace_p[i] = Vector3.INF
	var mo: Dictionary = MOTEURS[genre]; var u := clampf((regime - 0.25) / 0.8, 0, 1); _tours = lerpf(_tours, lerpf(mo.mini, mo.maxi, u) * ton, minf(1, dt * 14)); var x := smoothstep(0.10, 0.48, u); var ch := clampf(gaz + 0.35 * float(nitro_on and nitro > 0), 0, 1.2)
	_charge = lerpf(_charge, 0.0 if passage > 0 else ch, minf(1, dt * (26 if passage > 0 else 9))); var g0: float = mo.gain - 13.0 - (4.0 if dedans else 0.0) - (0.0 if conducteur else 60.0)
	_son.moteur.pitch_scale = clampf(_tours / mo.bas, 0.4, 3.0); _son.moteur2.pitch_scale = clampf(_tours / mo.haut, 0.2, 2.5); _son.moteur.volume_db = g0 + linear_to_db(sqrt(1.0 - x * 0.92) * (0.62 + 0.38 * _charge)); _son.moteur2.volume_db = g0 + linear_to_db(sqrt(maxf(x, 0.0004)) * (0.34 + 0.66 * _charge) * (0.85 + 0.35 * u)); _klaxonner(dt); _jet(dt)
	_son.pneus.volume_db = lerpf(_son.pneus.volume_db, linear_to_db(clampf((glisse - 4) / 22, 0.0005, 0.4)) if sur_route and not vol else -60.0, minf(1, dt * 12)); _son.vent.volume_db = linear_to_db(clampf(v / vmax_base, 0.001, 1) ** 2 * 0.35 + 0.0005)

func _tracer(a: Vector3, b: Vector3) -> void:
	var d := b - a; var l := d.length(); var z := d / l; var x := Vector3.UP.cross(z).normalized()
	_traces.set_instance_transform(_trace_n % _traces.instance_count, Transform3D(Basis(x, z.cross(x), z * (l + 0.05)), (a + b) / 2 + Vector3.UP * 0.012)); _trace_n += 1; _traces.visible_instance_count = mini(_trace_n, _traces.instance_count)
