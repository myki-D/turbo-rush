class_name Avions extends Node3D
## L'aéroport vivant : les avions garés que l'on peut piloter, ceux qui se posent, roulent, repartent, et les feux de piste.
var jeu: Node3D
var flotte: Array[Avion] = [] # avions garés, à piloter
var vols: Array[Vol] = []
var pilote: Avion = null
var haut := false # assez haut pour que la ville passe en vue d'ensemble
var plan := {}
var O := Vector2.ZERO
var U := Vector2.ZERO
var N := Vector2.ZERO
var _piste: Vol = null # un seul avion sur la piste
var _feux_mat := ShaderMaterial.new()
var _phares: MultiMesh
var _im := 0
var _pres := INF
var _avis := ""
var _avis_t := 0.0
var _limites: Array[RID] = []
var _pneus := AudioStreamPlayer3D.new()
var _accueil := false
const LIVREES := [["#f4f6f5", "#0f5a3a", "#f2bf1d"], ["#f6f6f4", "#123a78", "#f08a1e"], ["#f5f3ee", "#7a1424", "#d9a441"], ["#f2f5f7", "#0d6a78", "#f2f2f2"], ["#f7f7f5", "#c4302b", "#f2c230"], ["#1b1d22", "#c9a24a", "#f0e6cc"], ["#f4f4f2", "#20242c", "#c9a24a"], ["#f5f6f4", "#2d6b2f", "#e8541c"]]

func m(s: float, w: float, y := 0.0) -> Vector3: var p := O + U * s + N * w; return Vector3(p.x, y, p.y)
func sw(p: Vector3) -> Vector2: var q := Vector2(p.x, p.z) - O; return Vector2(q.dot(U), q.dot(N))
static func vers(d: Vector2) -> float: return atan2(-d.x, -d.y)
func gare(q: Array) -> Transform3D: return Transform3D(Basis(Vector3.UP, vers(N)), m(q[0], q[1])) # nez vers l'aérogare

func _ready() -> void:
	plan = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/aeroport.json")); O = Vector2(plan.o[0], plan.o[1]); U = Vector2(plan.u[0], plan.u[1]); N = Vector2(plan.n[0], plan.n[1])
	for i: int in [0, 1, 2, 4, 5]: _garer("ligne", gare(plan.postes[i]), [0, 1, 2, 0, 3, 4][i])
	_garer("jet", gare(plan.aularge[0]), 5); _garer("helice", gare(plan.aularge[2]), 7)
	for q: Array in [["ligne", 0, 27.0, 4], ["jet", 1, 21.0, 6], ["helice", 2, 23.0, 3]]: var h: Array = plan.hangars[q[1]]; _garer(q[0], Transform3D(Basis(Vector3.UP, vers(-N)), m(h[0], h[1] + q[2])), q[3]) # nez vers la sortie
	for q: Array in [["ligne", 1, 6.0], ["helice", 3, 150.0], ["jet", 6, 290.0]]: var v := Vol.new(); v.a = _creer(q[0], Transform3D(Basis(), m(-2600, 0, 200)), q[1]); v.chef = self; v.attente = q[2]; v.a.visible = false; v.a.corps.collision_layer = 0; vols.append(v)
	_feux(); _pneus.stream = load("res://sons/pneus.wav"); _pneus.unit_size = 30.0; _pneus.max_distance = 700.0; add_child(_pneus)
func _creer(t: String, tr: Transform3D, k: int) -> Avion: var a := Avion.new(); add_child(a); a.creer(t, jeu, tr, LIVREES[k]); return a
func _garer(t: String, tr: Transform3D, k: int) -> void: flotte.append(_creer(t, tr, k))

# ------------------------------------------------------------------ feux
func _feux() -> void:
	var l: Array = [] # [position, sens, couleur, genre, phase, taille, force de jour]
	var blanc := Color(1.0, 0.93, 0.78); var vert := Color(0.1, 1.0, 0.35); var rouge := Color(1.0, 0.08, 0.04); var bleu := Color(0.10, 0.28, 1.0); var s0: float = plan.piste[0]; var s1: float = plan.piste[1]; var dl: float = plan.piste[2]; var de := Vector3(-U.x, 0, -U.y)
	for s in range(int(s0), int(s1) + 1, 47):
		for g: float in [-1.0, 1.0]: l.append([m(s, g * (dl + 1.6), 0.35), de, blanc, 0, 0.0, 0.20, 0.30])
	for s in range(int(s0) + 20, int(s1) - 10, 20): l.append([m(s, 0, 0.06), de, rouge if s > s1 - 180 else blanc, 0, 0.0, 0.11, 0.10])
	for b: Array in [[s0, 1.0], [s1, -1.0]]:
		for i in 17: l.append([m(b[0] - b[1] * 1.0, -dl + i * dl / 8.0, 0.25), de * b[1], vert, 1, 0.0, 0.22, 0.35]); l.append([m(b[0] - b[1] * 1.0, -dl + i * dl / 8.0, 0.25), -de * b[1], rouge, 1, 0.0, 0.22, 0.35])
		for j in range(1, 19): for i: int in [-10, -9, -8, -7, 7, 8, 9, 10]: if j % 2 == 0: l.append([m(b[0] + b[1] * j * 24.0, i * 1.5, 0.05), de * b[1], blanc, 1, 0.0, 0.12, 0.10]) # zone de toucher
		for j in range(1, 5): for i in range(-3, 4): l.append([m(b[0] - b[1] * j * 9.0, i * 1.6, 0.4), de * b[1], blanc, 1, 0.0, 0.24, 0.35]) # rampe d'approche
		for i in 4: l.append([m(b[0] + b[1] * 240.0, b[1] * (dl + 9.0 + i * 6.0), 0.5), de * b[1], blanc, 3, deg_to_rad(3.0 + 0.45 * i), 0.34, 0.9])
	var vs: float = plan.voie[0]; var ve: float = plan.voie[1]; var vw: float = plan.voie[2]; var vl: float = plan.voie[3]
	for s in range(int(vs), int(ve), 26): l.append([m(s, vw - vl - 1.0, 0.3), de, bleu, 0, 0.0, 0.16, 0.16]); l.append([m(s + 13, vw, 0.05), de, vert, 0, 0.0, 0.09, 0.08])
	for b: float in plan.bretelles:
		for w in range(44, 106, 15): for g: float in [-1.0, 1.0]: l.append([m(b + g * 14.0, w, 0.3), de, bleu, 0, 0.0, 0.16, 0.16])
		for w in range(10, 118, 13): l.append([m(b, w, 0.05), de, vert, 0, 0.0, 0.09, 0.08])
	for h: Array in [[plan.tour, 52.6]] + plan.hangars.map(func(x: Array) -> Array: return [x, 16.5]): l.append([m(h[0][0], h[0][1] + (2.0 if h[1] < 20 else 5.0), h[1]), de, rouge, 2, fmod(float(h[0][0]) * 0.37, 1.0), 0.5, 0.5])
	_feux_mat.shader = load("res://shaders/feux_piste.gdshader"); _paquet(l); _phares = _paquet([[Vector3.ZERO, de, blanc, 0, 0.0, 0.2, 0.3]]); _phares.instance_count = 96; _phares.visible_instance_count = 0
func _paquet(l: Array) -> MultiMesh:
	var q := QuadMesh.new(); q.size = Vector2(1, 1); q.material = _feux_mat; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = l.size(); mm.custom_aabb = AABB(Vector3(-6000, -10, -6000), Vector3(12000, 1500, 12000))
	for i in l.size(): _lampe(mm, i, l[i][0], l[i][1], l[i][2], l[i][3], l[i][4], l[i][5], l[i][6])
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(mi); return mm
func _lampe(mm: MultiMesh, i: int, p: Vector3, d: Vector3, c: Color, genre: float, phase: float, taille: float, jour: float) -> void:
	var x := Vector3.UP.cross(d).normalized(); mm.set_instance_transform(i, Transform3D(Basis(x, Vector3.UP, x.cross(Vector3.UP)), p)); mm.set_instance_color(i, c); mm.set_instance_custom_data(i, Color(genre, phase, taille, jour))
func _navigation() -> void: # feux des avions : rouge à gauche, vert à droite, éclats blancs, phare d'atterrissage
	var n := 0
	for a in _tous():
		if not a.visible or not (a.marche or a.regime > 0.02) or n > 90: continue
		var t := a.get_global_transform_interpolated(); var e: float = a.f.env; var av := -t.basis.z; var ph := fmod(float(a.get_index()) * 0.31, 1.0); var ya: float = a.f.ailes[0][3]; var za: float = a.f.ailes[0][5] if a.type != "ligne" else 7.0
		for q: Array in [[Vector3(-e, ya, za), av, Color(1, 0.05, 0.03), 0, 0.0, 0.16, 0.4], [Vector3(e, ya, za), av, Color(0.05, 1, 0.25), 0, 0.0, 0.16, 0.4], [Vector3(0, a.f.haut + 0.1, float(a.f.l) * 0.44), av, Color(1, 0.1, 0.05), 2, ph, 0.34, 0.6], [Vector3(-e, ya, za + 0.5), av, Color(1, 1, 1), 2, ph + 0.5, 0.36, 0.7], [Vector3(e, ya, za + 0.5), av, Color(1, 1, 1), 2, ph + 0.5, 0.36, 0.7]] + ([[Vector3(0, 1.4, -float(a.f.nez) * 0.72), av, Color(1, 0.96, 0.86), 1, 0.0, 0.55, 0.9]] if a.sorti > 0.5 else []):
			_lampe(_phares, n, t * (q[0] as Vector3), q[1], q[2], q[3], q[4], q[5], q[6]); n += 1
	_phares.visible_instance_count = n
func _tous() -> Array[Avion]: var l: Array[Avion] = flotte.duplicate(); l.append_array(vols.map(func(v: Vol) -> Avion: return v.a)); return l

# ------------------------------------------------------------------ chaque image
func _process(dt: float) -> void:
	_im += 1; var c: Vector3 = jeu.camera.global_position; _feux_mat.set_shader_parameter("nuit", clampf(maxf(jeu.nuit, jeu.meteo.ciel * 0.5), 0.0, 1.0)); _pres = jeu.foyer().distance_to(m(870, 200))
	for a in _tous(): if a.visible: a.vivre(dt, a.position.distance_to(c))
	_navigation(); jeu.lumiere.altitude(c.y); _avis_t = maxf(0.0, _avis_t - dt)
	if _pres < 900.0 and not _accueil: _accueil = true; var v := vols[0]; if v.phase == "loin": v.attente = minf(v.attente, 9.0) # on arrive : un avion se présente
	if haut != (pilote != null and pilote.position.y > (35.0 if haut else 55.0)): haut = not haut; jeu.quartier.horizon(haut); jeu.reglage()
func _physics_process(dt: float) -> void:
	for v in vols: v.avancer(dt)
	if pilote: _voler(dt)

## Le joueur est-il au milieu de la piste ?
func piste_libre() -> bool:
	var p: Vector3 = jeu.foyer(); var q := sw(p); return not (absf(q.y) < 34.0 and q.x > plan.piste[0] - 60.0 and q.x < plan.piste[1] and p.y < 9.0 and (jeu.pieton.actif or pilote != null or jeu.voiture.velocity.length() < 60.0))
func libre(p: Vector3, sauf: Avion, r := 34.0) -> bool: return not _tous().any(func(a: Avion) -> bool: return a != sauf and a.visible and a.position.y < 5.0 and a.position.distance_to(p) < r)

# ------------------------------------------------------------------ monter, piloter, descendre
func proposer(pi: Pieton) -> Dictionary:
	var p := pi.global_position; if p.y > 1.2 or _pres > 1900.0 and not flotte.any(func(a: Avion) -> bool: return a.position.distance_to(p) < 40.0): return {}
	for a in flotte: if a.sol and a.position.distance_to(p) < 40.0 and Vector2(a.porte().x - p.x, a.porte().z - p.z).length() < 3.4: return {texte = "Piloter : " + a.f.nom, genre = "piloter", lieu = null, avion = a}
	return {}
func embarquer(i: int) -> void: # depuis la salle : la passerelle de la porte i
	var q := m(plan.postes[i][0], plan.postes[i][1]); var mieux: Avion = null
	for a in flotte: if a.position.distance_to(q) < 6.0: mieux = a
	if mieux: jeu.vivants.rideau(piloter.bind(mieux)); return
	var l: Array = []; for k in plan.postes.size(): for a in flotte: if a.position.distance_to(m(plan.postes[k][0], plan.postes[k][1])) < 6.0: l.append(str(21 + k))
	jeu.hud.annoncer("Pas d'avion ici · va à la porte " + ", ".join(l) if l else "Aucun avion aux portes")
func piloter(a: Avion) -> void:
	if pilote or not jeu.pieton.actif: return
	pilote = a; jeu.pieton.rentrer(); jeu.vivants.offre = {}; jeu.hud.a_pied(false); jeu.hud._cadran.visible = false; jeu.hud._chiffres.visible = false; a.marche = true; a.v = 0.0; a.gaz = 0.0; a._sec = 0.0
	var c: CameraSuiveuse = jeu.camera; c.plan = {}; c._pret = false; c.recentrer(); c._zoom = 1.0; vue(); _gain = 0.0
	_dire("Moteurs en route · recule d'abord, puis suis les lignes jaunes" if not _degage(a) else "Moteurs en route · rejoins la piste", 7.0); if not jeu.hud.tactile: jeu.hud.annoncer("Z / S : gaz · Flèches : monter, descendre, tourner · Q / D : palonnier · Espace : freins · C : vue · R : en bout de piste · Entrée : sortir")
func _degage(a: Avion) -> bool:
	var r := PhysicsRayQueryParameters3D.create(a.position + Vector3.UP * 3.0, a.position + Vector3.UP * 3.0 + a.avant() * 60.0, 2); r.exclude = [a.corps.get_rid()]; return get_world_3d().direct_space_state.intersect_ray(r).is_empty()
func vue() -> void: # la vue change : cabine ou extérieur
	var c: CameraSuiveuse = jeu.camera; if pilote: pilote.dans_cabine(c.mode == 3); c.near = 0.05 if c.mode == 3 else 0.35; c.far = 5200.0
func _dire(t: String, d := 3.0) -> void: _avis = t; _avis_t = d

func sortir() -> void:
	var a := pilote; if a == null: return
	if not a.sol or absf(a.v) > 1.5: jeu.hud.annoncer("Pose-toi et arrête l'avion pour sortir"); return
	var o := a.porte(); var l: Vivants.Lieu = _aerogare()
	if a.type == "ligne" and l: for k in plan.postes.size(): if a.position.distance_to(m(plan.postes[k][0], plan.postes[k][1])) < 3.5 and absf(angle_difference(a.cap, vers(N))) < 0.12: o = l.tr * Vector3(165.0 - 52.0 * k - 2.6, 3.6, -73.6)
	lacher(); jeu.pieton.sortir(o, a.cap - PI / 2); jeu.camera._pret = false; jeu.hud.a_pied(true); jeu.quartier.suivre(o, true)
func _aerogare() -> Vivants.Lieu:
	for l: Vivants.Lieu in jeu.vivants.lieux: if l.genre == "aeroport": return l
	return null
## Quitter les commandes, où que l'on soit : en l'air, l'avion retourne à son parking.
func lacher() -> void:
	var a := pilote; if a == null: return
	pilote = null; a.marche = false; a.gaz = 0.0; a.v = 0.0; a.dans_cabine(false); if not a.sol: a.poser(a.place)
	var c: CameraSuiveuse = jeu.camera; c.far = 2400.0; c.near = 0.08; c.recentrer(); jeu.hud._doigts.clear()
func en_piste() -> void: # touche R : prêt à décoller
	var a := pilote; a.poser(Transform3D(Basis(Vector3.UP, vers(U)), m(plan.piste[0] + 30.0, 0))); a.marche = true; jeu.camera._pret = false; jeu.camera.recentrer(); jeu.quartier.suivre(a.position, true); _dire("Piste 04 · pleins gaz !", 4.0)
func _accident() -> void:
	var a := pilote; var o := a.position; jeu.effets.exploser(o + Vector3.UP * 2.0, 3.0, Color("#3a3632"), Color(1.0, 0.45, 0.1)); jeu.camera.secouer(40.0); var s := AudioStreamPlayer.new(); s.stream = load("res://sons/tonnerre.wav"); s.volume_db = -4.0; add_child(s); s.finished.connect(s.queue_free); s.play()
	a.v = 0.0; _fini = true; var hop := func() -> void: _fini = false; lacher(); a.poser(a.place); var l := _aerogare(); jeu.pieton.sortir(l.tr * Vector3(-8.0, 0.1, 7.0), l.a + PI); jeu.camera._pret = false; jeu.hud.a_pied(true); jeu.quartier.suivre(jeu.pieton.global_position, true); jeu.hud.annoncer("Accident ! Tout le monde est sain et sauf · l'avion est réparé")
	jeu.vivants.rideau(hop)
var _fini := false
var _gain := 0.0

func _voler(dt: float) -> void:
	var a := pilote; if _fini: return
	var c: Dictionary = jeu.hud.commandes(); var x: float = jeu._touches(KEY_RIGHT) - jeu._touches(KEY_LEFT) + jeu._axe(JOY_AXIS_LEFT_X) + c.manche.x; var y: float = jeu._touches(KEY_UP) - jeu._touches(KEY_DOWN) - jeu._axe(JOY_AXIS_LEFT_Y) - c.manche.y
	var pied: float = jeu._touches(KEY_D) - jeu._touches(KEY_A) + jeu._axe(JOY_AXIS_RIGHT_X) * 0.0; var g: float = jeu._touches(KEY_W) - jeu._touches(KEY_S) + maxf(0, jeu._axe(JOY_AXIS_TRIGGER_RIGHT)) - maxf(0, jeu._axe(JOY_AXIS_TRIGGER_LEFT)) + c.gaz - float(c.frein); var frein := Input.is_physical_key_pressed(KEY_SPACE) or Input.is_joy_button_pressed(0, JOY_BUTTON_B)
	commander(dt, clampf(x, -1, 1), clampf(y, -1, 1), pied, clampf(g, -1, 1), frein)
func commander(dt: float, x: float, y: float, pied: float, g: float, frein: bool) -> void:
	var a := pilote; var q: Quartier = jeu.quartier; var bord := Rect2(q.origine, q.etendue).grow(900.0)
	if not a.sol and not bord.has_point(Vector2(a.position.x, a.position.z)): # le pilote automatique ramène vers la ville
		var d := q.origine + q.etendue * 0.5 - Vector2(a.position.x, a.position.z); x = clampf(-angle_difference(a.cap, vers(d)) * 1.6, -1.0, 1.0); y = 0.25 if a.position.y < 120.0 else 0.0; _dire("Fin de la zone de vol · demi-tour automatique", 1.0)
	var t0 := a.transform; var c0 := a.cap; var evt := a.piloter(dt, x, y, pied, g, frein)
	if (_im % 2 == 0 or a.v > 30.0) and a.position.y < 120.0 and a.touche(_bords()):
		if not a.sol or absf(a.v) >= 14.0: evt = "crash"
		else:
			a.transform = t0; a.cap = c0; a.v = -signf(a.v) * 0.4 if absf(a.v) > 1.0 else 0.0
			if _avis_t <= 0.0: _dire("Obstacle · recule" if a.v <= 0.0 else "Obstacle derrière", 2.0)
	if a.sol and q.eau(a.position) < -2.0: evt = "crash"
	match evt:
		"crash": _accident()
		"envol": _dire("Décollage ! Rentrée du train", 3.5)
		"pose":
			var s := sw(a.position); _pneus.position = a.position; _pneus.play(); jeu.camera.secouer(7.0); var bon: bool = absf(s.y) < 32.0 and s.x > plan.piste[0] - 20.0 and s.x < plan.piste[1]
			if bon and a.vol_t > 25.0: jeu.missions.argent += 20000; jeu.hud.annoncer("Bel atterrissage ! +" + Missions.prix(20000)); jeu.sauver()
			else: _dire("Posé · freine", 3.0)
func _bords() -> Array[RID]: # le bout de la carte n'arrête pas un avion
	if _limites.is_empty(): _limites.append((jeu.quartier.get_node("Limites") as StaticBody3D).get_rid())
	return _limites

# ------------------------------------------------------------------ instruments
func conseil() -> String:
	var a := pilote; if _avis_t > 0.0: return _avis
	var s := sw(a.position); var sur: bool = absf(s.y) < 32.0 and s.x > plan.piste[0] - 30.0 and s.x < plan.piste[1]
	if a.sol: return ("" if not sur else "Monte le nez !" if a.v > float(a.f.vr) * 0.9 else "Pleins gaz · décollage à %d km/h" % int(float(a.f.vr) * 3.6)) if sur else "Roule vers la piste · %d m" % int(maxf(0.0, absf(s.y) - 30.0) + maxf(0.0, plan.piste[0] - s.x))
	if a.decroche: return "TROP LENT · pique et remets les gaz"
	var d04 := a.position.distance_to(m(plan.piste[0], 0)); var d22 := a.position.distance_to(m(plan.piste[1], 0)); var d := minf(d04, d22); return "Piste %s à %s km" % ["04" if d04 < d22 else "22", ("%.1f" % (d / 1000.0)).replace(".", ",")]
func signe() -> Array: var a := pilote; return [int(a.position.y), int(a.v * 3.6), int(a.gaz * 50), int(a.pente * 80), int(a.roulis * 80), conseil(), a.sorti > 0.5] if a else []
func dessiner(h: Hud, f: Font, k: float) -> void:
	var a := pilote; var blanc := Color(0.96, 0.95, 0.94); var c := Vector2(h.size.x / 2, h.size.y - 64 * k); var r := 46 * k
	h._pilule(Rect2(c.x - 178 * k, c.y - 27 * k, 356 * k, 54 * k), 0.58)
	for q: Array in [[-116.0, "%d" % int(a.v * 3.6), "km/h"], [116.0, "%d" % int(a.position.y), "m"]]:
		var z := int(25 * k); var t: String = q[1]; var l := f.get_string_size(t, 0, -1, z).x; var z2 := int(13 * k); var l2 := f.get_string_size(q[2], 0, -1, z2).x; var x0: float = c.x + q[0] * k - (l + l2 + 5 * k) / 2; h.draw_string(f, Vector2(x0, c.y + 9 * k), t, 0, -1, z, blanc); h.draw_string(f, Vector2(x0 + l + 5 * k, c.y + 9 * k), q[2], 0, -1, z2, Color(blanc, 0.7))
	h.draw_circle(c, r, Color("#3f86c8"), true, -1, true); var e := clampf(a.pente * 1.5, -0.95, 0.95); var terre := PackedVector2Array(); var a0 := asin(e) # horizon artificiel : la terre monte quand on pique
	for i in 25: terre.append(c + Vector2(cos(lerpf(a0, PI - a0, i / 24.0)), sin(lerpf(a0, PI - a0, i / 24.0))).rotated(-a.roulis) * r)
	h.draw_colored_polygon(terre, Color("#8a5a34")); h.draw_line(terre[0], terre[24], blanc, 2 * k, true)
	for g: float in [-1.0, 1.0]: h.draw_line(c + Vector2(g * 10, 0) * k, c + Vector2(g * 27, 0) * k, Color("#ffcf3a"), 3.5 * k, true)
	h.draw_circle(c, 2.5 * k, Color("#ffcf3a"), true, -1, true); h.draw_arc(c, r, 0, TAU, 48, Color(0.05, 0.06, 0.08, 0.9), 4 * k, true); h.draw_arc(c, r + 5 * k, PI * 0.75, PI * 2.25, 40, Color(1, 1, 1, 0.22), 5 * k, true)
	if a.gaz > 0.01: h.draw_arc(c, r + 5 * k, PI * 0.75, PI * (0.75 + 1.5 * a.gaz), 40, Color("#ff8a4a") if a.gaz > 0.92 else Color("#6fdc84"), 5 * k, true)
	var t := conseil()
	if t != "": var z := int(17 * k); var l := f.get_string_size(t, 0, -1, z).x; var alerte := a.decroche and not a.sol; h._pilule(Rect2(c.x - l / 2 - 16 * k, c.y - 98 * k, l + 32 * k, 34 * k), 0.6); h.draw_string(f, Vector2(c.x - l / 2, c.y - 75 * k), t, 0, -1, z, Color("#ff8f78") if alerte else Color("#ffd28a"))

# ------------------------------------------------------------------ le trafic : chaque avion se pose, rejoint sa place, repart
class Vol:
	var a: Avion; var chef: Avions; var phase := "loin"; var attente := 0.0; var pts := PackedVector2Array(); var d := 0.0; var place := Vector2.ZERO; var s := 0.0; var y := 0.0; var garde := INF; var bloque := 0.0
	const TOUCHER := 330.0
	func chemin(l: Array) -> void: # coins arrondis, un point par mètre, dans le repère de la piste
		pts.clear(); d = 0.0; var gros := PackedVector2Array([l[0]])
		for i in range(1, l.size() - 1):
			var p: Vector2 = l[i]; var u: Vector2 = (l[i - 1] - p); var v: Vector2 = (l[i + 1] - p); var r := minf(24.0, minf(u.length(), v.length()) * 0.49); var p0 := p + u.normalized() * r; var p1 := p + v.normalized() * r
			for j in 13: var k := j / 12.0; gros.append(p0.lerp(p, k).lerp(p.lerp(p1, k), k))
		gros.append(l[-1]); var reste := 0.0
		for i in gros.size() - 1:
			var lg := gros[i].distance_to(gros[i + 1]); while reste < lg: pts.append(gros[i].lerp(gros[i + 1], reste / maxf(lg, 0.001))); reste += 1.0
			reste -= lg
		pts.append(l[-1])
	func point(x: float) -> Vector2: var i := clampi(int(x), 0, pts.size() - 2); return pts[i].lerp(pts[i + 1], clampf(x - i, 0.0, 1.0))
	func sens_(x: float) -> Vector2: return (point(x + 3.0) - point(x - 3.0)).normalized()
	func monde(q: Vector2) -> Vector2: return chef.U * q.x + chef.N * q.y
	func mettre(q: Vector2, h: float, dir: Vector2, pente: float) -> void: a.position = chef.m(q.x, q.y, h); a.cap = Avions.vers(monde(dir)); a.pente = pente; a.roulis = 0.0; a._orienter()
	func choisir() -> bool: # une place libre pour ce type d'avion
		for q: Array in ([chef.plan.postes[3], chef.plan.postes[6]] if a.type == "ligne" else [chef.plan.aularge[1], chef.plan.aularge[3]]): if chef.libre(chef.m(q[0], q[1]), a) and not chef.vols.any(func(v: Vol) -> bool: return v != self and v.place.distance_to(Vector2(q[0], q[1])) < 5.0): place = Vector2(q[0], q[1]); return true
		return false
	func gene() -> bool: # quelqu'un devant ?
		var av := a.avant(); var n: float = a.f.nez; var p: Vector3 = chef.jeu.foyer(); var t: Array = [[p, 9.0]]; if chef.jeu.pieton.actif: t.append([chef.jeu.voiture.global_position, 5.0])
		for o in chef._tous(): if o != a and o.visible and o.position.y < 8.0: t.append([o.position, float(o.f.env) * 0.9 + 4.0])
		for q: Array in t: var r: Vector3 = q[0] - a.position; var f := r.dot(av); if absf(r.y) < 9.0 and f > 0.0 and f < n + 24.0 + q[1] and absf(r.dot(a.basis.x)) < q[1] + 3.0: return true
		return false
	func rouler(dt: float, max_: float, arret := INF) -> bool: # avance sur le chemin ; vrai au bout
		var fin := pts.size() - 1.0; var but := max_; var tour := absf(sens_(d).angle_to(sens_(minf(d + 14.0, fin)))); but = lerpf(but, 5.0, clampf(tour * 2.5, 0.0, 1.0)) if but > 5.0 else but
		but = minf(but, sqrt(maxf(0.0, 1.5 * (minf(fin, arret) - d)))); if gene(): but = 0.0; bloque += dt
		else: bloque = 0.0
		if bloque > 90.0 and chef.jeu.camera.global_position.distance_to(a.position) > 350.0: bloque = 0.0; _partir(); return false # coincé loin des regards : il laisse la place
		a.v = move_toward(a.v, but, dt * (1.1 if but > a.v else 2.8)); a.gaz = 0.12 if but > a.v else 0.0; d = minf(d + a.v * dt, fin); mettre(point(d), 0.0, sens_(d), 0.0); return d > fin - 0.6
	func avancer(dt: float) -> void:
		var vr: float = a.f.vr; a.sol = y <= 0.01
		match phase:
			"loin":
				attente -= dt
				if attente <= 0.0:
					if chef._piste != null or chef.vols.any(func(v: Vol) -> bool: return v != self and (v.phase == "repousse" or v.phase == "depart" and v.point(v.d).x > 1000.0)) or not choisir(): attente = 6.0
					else: chef._piste = self; phase = "finale"; s = -2700.0; a.v = vr * 1.3; a.visible = true; a.marche = true; a.regime = 0.5; a.corps.collision_layer = 2; y = 200.0; _mettre_finale(dt); a.reset_physics_interpolation(); a.sorti = 0.0
			"finale":
				a.v = move_toward(a.v, vr * 1.08, dt * 0.9); a.gaz = 0.3; s += a.v * dt; _mettre_finale(dt)
				if y < 45.0 and y > 12.0 and not chef.piste_libre(): phase = "envol"; a.vz = 0.0; chef._annonce("Tour de contrôle : remise de gaz, la piste est occupée") # il repart
				elif y <= 0.0: y = 0.0; phase = "arrivee"; a.vz = 0.0; chef._pneus.position = a.position; chef._pneus.play(); var b := 1090.0; chemin([Vector2(s, 0), Vector2(b, 0), Vector2(b, 120), Vector2(place.x, 120), place])
			"arrivee":
				if d < 1090.0 - TOUCHER and a.v > 9.0: a.v = maxf(a.v - dt * 2.9, 8.0); a.gaz = 0.5 if a.v > 35.0 else 0.0; d += a.v * dt; mettre(point(d), 0.0, sens_(d), maxf(0.0, a.pente - dt * 0.03)) # inverseurs, puis freins
				elif rouler(dt, 11.0): phase = "poste"; attente = 70.0; a.marche = false; a.v = 0.0
				if chef._piste == self and point(d).y > 45.0: chef._piste = null
			"poste":
				attente -= dt
				if attente <= 0.0 and not chef.vols.any(func(v: Vol) -> bool: return v != self and v.phase in ["finale", "arrivee", "repousse"]) and chef.libre(chef.m(place.x + 20.0, 120), a, 75.0 if a.type == "ligne" else 50.0): a.marche = true; phase = "repousse"; chemin([place, Vector2(place.x, 120), Vector2(place.x + 44.0, 120)])
			"repousse":
				var fin := pts.size() - 1.0; var but := minf(2.6, sqrt(maxf(0.0, 0.9 * (fin - d)))); a.v = move_toward(a.v, but, dt * 0.8); d = minf(d + a.v * dt, fin); mettre(point(d), 0.0, -sens_(d), 0.0)
				if d > fin - 0.3: phase = "depart"; a.v = 0.0; chemin([pts[-1], Vector2(322, 120), Vector2(322, 0), Vector2(385, 0)]); garde = pts.size() - 1.0; for i in range(pts.size() - 1, 0, -1): if pts[i].y > 62.0: garde = i; break
			"depart":
				var mien := chef._piste == self; if not mien and d > garde - 6.0 and chef._piste == null and chef.piste_libre(): chef._piste = self; mien = true
				if rouler(dt, 11.0, INF if mien else garde) and mien: phase = "envol"; place = Vector2.ZERO; s = point(d).x; y = 0.0; a.vz = 0.0
			"envol":
				a.gaz = 1.0
				if y <= 0.0: a.v += float(a.f.acc) * dt * float(a.regime > 0.8)
				else: a.v = minf(a.v + dt * 1.6, vr * 1.7)
				var p := clampf((a.v - vr) / 9.0, 0.0, 1.0) if y <= 0.0 else 1.0; var pente := lerpf(a.pente, 0.20 * p, 1 - exp(-dt * 1.4)); if y > 0.0 or pente > 0.09: a.vz = lerpf(a.vz, a.v * sin(pente) * 0.9, 1 - exp(-dt * 1.5)); y += a.vz * dt
				s += a.v * dt; mettre(Vector2(s, 0), y, Vector2(1, 0), pente); a.sol = y <= 0.01; if s > 1600.0 and chef._piste == self: chef._piste = null
				if s > 5200.0: _partir()
	func _partir() -> void:
		if chef._piste == self: chef._piste = null
		phase = "loin"; attente = randf_range(25.0, 60.0); a.visible = false; a.marche = false; a.regime = 0.0; a.son.playing = false; a.corps.collision_layer = 0; a.vz = 0.0; y = 0.0
	func _mettre_finale(dt: float) -> void: # pente de 4 degrés, puis l'arrondi
		var h := maxf(0.0, (TOUCHER - 60.0 - s) * 0.07); var av := y; y = h if h > 9.0 else move_toward(y, 0.0, dt * lerpf(0.9, 4.2, clampf(y / 9.0, 0.0, 1.0))); a.vz = (y - av) / maxf(dt, 0.001); mettre(Vector2(s, 0), y, Vector2(1, 0), lerpf(0.085, 0.015, clampf(y / 12.0, 0.0, 1.0)))
func _annonce(t: String) -> void: if _pres < 1500.0: jeu.hud.annoncer(t)
func renseigner() -> String:
	for v in vols:
		if v.phase == "finale": return "Le vol d'Accra se pose dans un instant."
		if v.phase in ["repousse", "depart"]: return "Un avion part maintenant, regarde la piste !"
	var d := INF; for v in vols: if v.phase == "loin": d = minf(d, v.attente)
	return "Prochaine arrivée dans %d minutes. Embarquement porte 21." % maxi(1, int(d)) if d < INF else "Embarquement porte 21, à l'étage."
