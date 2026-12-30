class_name Pieton extends CharacterBody3D
## Le joueur à pied : il descend de voiture, marche, court, et se défend à mains nues. Son corps est dessiné par Vie, comme les passants.
var jeu: Node3D
var actif := false
var corps := Vie.Passant.new()
var pv := 100.0
var ko := false
var anim := "repos"
var cadence := 1.0
var course := false
var _coup_t := 0.0 # le coup touche au milieu du geste
var _coup := {}
var _esquive := 0.0
var _suite := 0
var _menaces: Array = [] # [passant, temps restant, dégâts]
var _ko_t := 0.0
var _calme := 0.0
var _sons := {}

func _ready() -> void:
	collision_layer = 16; collision_mask = 7; var f := CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.28; c.height = 1.75; f.shape = c; f.position.y = 0.9; add_child(f); process_mode = Node.PROCESS_MODE_PAUSABLE
	corps.modele = "costaud"; corps.graine = 0.143; corps.teint = 0.45; corps.troncon = 0
	for n: String in ["coup", "elan", "pas"]: var a := AudioStreamPlayer.new(); a.stream = load("res://sons/%s.wav" % n); a.volume_db = {"coup": -4.0, "elan": -14.0, "pas": -26.0}[n]; add_child(a); _sons[n] = a
	set_physics_process(false)

func sortir(o: Vector3, cap: float) -> void:
	global_position = Vector3(o.x, 0.02, o.z); velocity = Vector3.ZERO; corps.pos = Vector2(o.x, o.z); corps.cap = cap; corps.etat = 0; corps.acte = ""; actif = true; ko = false; _menaces.clear(); _coup_t = 0.0; set_physics_process(true)
func rentrer() -> void: actif = false; set_physics_process(false); _menaces.clear()

func _bruit(n: String, h := 1.0) -> void: _sons[n].pitch_scale = h * randf_range(0.92, 1.08); _sons[n].play()
func _devant() -> Vector2: return Vector2(-sin(corps.cap), -cos(corps.cap))

## Coup de poing (droite, gauche, droite) ou coup de pied, plus lent mais plus fort.
func frapper(pied := false) -> void:
	if ko or not actif or _esquive > 0 or corps.acte != "" and corps.acte_t < corps.acte_d * 0.72: return
	var q: Vie.Passant = jeu.vie.proche_agresseur(3.0); if q: var r: Vector2 = q.pos - corps.pos; corps.cap = atan2(-r.x, -r.y)
	var nom := "pied" if pied else ("droit" if _suite % 2 == 0 else "gauche"); _suite += 1; jeu.vie.acte(corps, nom, 0.62 if pied else 0.42); _coup_t = 0.27 if pied else 0.17; _coup = {portee = 1.95 if pied else 1.7, force = 24.0 if pied else 14.0}; _bruit("elan", 0.85 if pied else 1.1)
func esquiver() -> void: if actif and not ko and _esquive <= 0: _esquive = 0.55; jeu.vie.acte(corps, "esquive", 0.5); _bruit("elan", 0.8)
## Un passant lance un coup : il arrive dans « quand » secondes, le temps d'esquiver.
func menace(g: Vie.Passant, quand: float, force: float) -> void: _menaces.append([g, quand, force])
func _recevoir(g: Vie.Passant, force: float) -> void:
	if ko or _esquive > 0.08 or g.etat != 7 or g.acte == "touche" or g.pos.distance_to(corps.pos) > 1.75: return
	var d := (corps.pos - g.pos).normalized(); pv -= force; _calme = 0.0; jeu.vie.acte(corps, "touche", 0.36); _coup_t = 0.0; velocity += Vector3(d.x, 0, d.y) * 2.6; _bruit("coup"); jeu.camera.secouer(9.0); if jeu.hud.tactile: Input.vibrate_handheld(50)
	if pv <= 0: pv = 0.0; ko = true; _ko_t = 0.0; jeu.vie.assommer(corps, d); jeu.vie.apaiser(); jeu.hud.annoncer("Tu es K.-O.")

func _physics_process(dt: float) -> void:
	_esquive = maxf(0.0, _esquive - dt); _calme += dt; if _calme > 6.0 and not ko: pv = minf(100.0, pv + dt * 7.0)
	for m: Array in _menaces.duplicate(): m[1] -= dt; if m[1] <= 0: _menaces.erase(m); _recevoir(m[0], m[2])
	if ko:
		_ko_t += dt; if corps.etat == 1 or corps.etat == 2: _tomber(dt)
		if _ko_t > 4.6: jeu.reveiller()
		return
	if _coup_t > 0:
		_coup_t -= dt; if _coup_t <= 0 and jeu.vie.coup(corps.pos, _devant(), _coup.portee, _coup.force): _bruit("coup", 0.85 if _coup.force > 20 else 1.0); jeu.camera.secouer(5.0); _calme = 0.0
	var c: Dictionary = jeu.hud.commandes(); var x: float = jeu._touches(KEY_RIGHT) - jeu._touches(KEY_LEFT) + jeu._touches(KEY_D) - jeu._touches(KEY_A) + jeu._axe(JOY_AXIS_LEFT_X) + c.manche.x; var y: float = jeu._touches(KEY_DOWN) - jeu._touches(KEY_UP) + jeu._touches(KEY_S) - jeu._touches(KEY_W) + jeu._axe(JOY_AXIS_LEFT_Y) + c.manche.y
	var dir := Vector2(x, y).limit_length(1.0); var yaw: float = jeu.camera.global_rotation.y; var d := Vector2(dir.x * cos(yaw) + dir.y * sin(yaw), -dir.x * sin(yaw) + dir.y * cos(yaw)); var l := d.length(); course = l > 0.2 and (Input.is_physical_key_pressed(KEY_SHIFT) or Input.is_joy_button_pressed(0, JOY_BUTTON_LEFT_STICK) or c.courir or c.manche.length() > 0.96)
	var q: Vie.Passant = jeu.vie.proche_agresseur(4.5); if q and q.etat != 7: q = null
	var va := (5.6 if course else 2.0) * (0.25 if corps.acte in ["droit", "gauche", "pied"] else 1.0); var but := Vector3(d.x, 0, d.y) * va; velocity = Vector3(velocity.x, 0, velocity.z).lerp(but, 1.0 - exp(-dt * 11.0)); velocity.y = 0
	if q and not course: var r := q.pos - corps.pos; corps.cap = lerp_angle(corps.cap, atan2(-r.x, -r.y), minf(1, dt * 14))
	elif l > 0.1: corps.cap = lerp_angle(corps.cap, atan2(-d.x, -d.y), minf(1, dt * 12))
	var av := global_position; move_and_slide(); global_position.y = 0.02; if jeu.quartier.eau(global_position) < -0.4: global_position = av
	corps.pos = Vector2(global_position.x, global_position.z); var v := Vector2(velocity.x, velocity.z).length(); anim = "course" if v > 3.4 else "marche" if v > 0.35 else "garde" if q else "repos"; cadence = clampf(v / (4.6 if v > 3.4 else 1.5), 0.6, 1.35)
	_pas += v * dt; if _pas > (1.5 if v > 3.4 else 0.75): _pas = 0.0; _bruit("pas", 1.1 if v > 3.4 else 0.95)
var _pas := 0.0

func _tomber(dt: float) -> void:
	var g := corps; if g.etat == 2: return
	g.vy -= 15.0 * dt; g.y += g.vy * dt; g.pos += g.v * dt; g.bascule = move_toward(g.bascule, PI / 2, dt * 4.0); if g.y < 0.16: g.y = 0.16; g.vy = 0.0; g.v *= exp(-dt * 6.0); if g.bascule > PI / 2 - 0.05: g.etat = 2
	global_position = Vector3(g.pos.x, 0.02, g.pos.y)
