class_name Pieton extends CharacterBody3D
## Le joueur à pied : il descend de voiture, marche, court, et se défend à mains nues. Son corps est dessiné par Vie, comme les passants.
var jeu: Node3D
var actif := false
var corps := Vie.Passant.new()
var pv := 100.0
var ko := false
var bilan := 100.0 # santé de fond : le repos ne soigne pas tout, il faut manger, dormir ou voir un médecin
var anim := "repos"
var cadence := 1.0
var course := false
var _coup_t := 0.0 # le coup touche au milieu du geste
var _coup := ""
var _demande := 0 # coup demandé pendant le précédent : 1 poing, 2 pied
var _depuis := 9.0
var _elan := 0.0
var _cote := 0.0
var _voulu := Vector2.ZERO
var parade := false
var telephone := "" # "" rangé, "ecran" en main, "appel" à l'oreille
var _tel: MeshInstance3D
var _esquive := 0.0
var _suite := 0
var _menaces: Array = [] # [passant, temps restant, dégâts]
var _ko_t := 0.0
var _calme := 0.0
var _sons := {}

func _ready() -> void:
	collision_layer = 16; collision_mask = 6; var f := CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.28; c.height = 1.75; f.shape = c; f.position.y = 0.9; add_child(f); process_mode = Node.PROCESS_MODE_PAUSABLE
	corps.modele = "costaud"; corps.graine = 0.143; corps.teint = 0.62; corps.troncon = 0
	for n: String in ["coup", "elan", "pas", "plouf", "brasse"]: var a := AudioStreamPlayer.new(); a.stream = load("res://sons/%s.wav" % n); a.volume_db = {"coup": -4.0, "elan": -14.0, "pas": -26.0, "plouf": -5.0, "brasse": -13.0}[n]; add_child(a); _sons[n] = a
	set_physics_process(false)

func sortir(o: Vector3, cap: float) -> void:
	global_position = Vector3(o.x, maxf(0.02, o.y), o.z); pose = {}; _vy = 0.0; velocity = Vector3.ZERO; corps.pos = Vector2(o.x, o.z); corps.cap = cap; corps.etat = 0; corps.acte = ""; actif = true; ko = false; nage = false; _vers_eau = Vector3.ZERO; _menaces.clear(); _coup_t = 0.0; set_physics_process(true)
func rentrer() -> void:
	jeu.vivants.lever(); actif = false; nage = false; surface = -9.0; if _ride: _ride.hide()
	set_physics_process(false); _menaces.clear()

## Assis, allongé, en train de danser : une posture tenue jusqu'à ce qu'il bouge.
var pose := {}
var _vy := 0.0
func poser(p: Dictionary) -> void: pose = p; ranger_telephone(); velocity = Vector3.ZERO; corps.acte = ""
func quitter_pose() -> void:
	if pose.is_empty(): return
	var r: Vector3 = pose.retour; if pose.genre != "danse": global_position = r; corps.pos = Vector2(r.x, r.z)
	if corps.etat == 2: corps.etat = 0
	pose = {}
func _tenir_pose(dt: float, l: float) -> void:
	if pose.has("pas"): # il marche jusqu'à la portière
		pose.t += dt; var b: Vector3 = pose.pas[0] - global_position; b.y = 0.0; var d := b.length(); var k := (5.4 if pose.pas.size() > 1 else 2.6) * dt; anim = "course" if pose.pas.size() > 1 else "marche"; cadence = 1.0; pose.retour = global_position
		if d <= k: pose.pas.pop_front(); if pose.pas.is_empty(): pose.erase("pas"); anim = "repos"; pose.anim = "repos"
		if d > k: global_position += b / d * k; corps.cap = lerp_angle(corps.cap, atan2(-b.x, -b.z), 1.0 - exp(-dt * 12.0))
		corps.pos = Vector2(global_position.x, global_position.z); if l > 0.45 and pose.get("t", 0.0) > 0.7: jeu.vivants.lever()
		return
	pose.t += dt; var o: Vector3 = pose.ou; global_position = global_position.lerp(Vector3(o.x, o.y + 0.02, o.z), 1.0 - exp(-dt * 9.0)); corps.pos = Vector2(global_position.x, global_position.z); corps.cap = lerp_angle(corps.cap, pose.cap, 1.0 - exp(-dt * 9.0)); anim = pose.anim; cadence = 1.0
	if anim == "leve": corps.etat = 2; corps.t = 0.0
	if l > 0.45 and pose.t > 0.7 and pose.genre not in ["lit", "ascenseur", "soin", "voiture"]: jeu.vivants.lever()
## Il court deux pas et saute dans la piscine.
func plonger(d: Vector3) -> void: velocity = d * 4.5; _saut = 0.9; _dir_saut = d; _vy = 3.4; corps.cap = atan2(-d.x, -d.z); _bruit("elan", 0.9)
var _saut := 0.0
## Dans l'eau : niveau de la surface ici (-9 : à sec) et profondeur. Il nage dès qu'il n'a plus pied ; en courant, il crawle.
var nage := false
var surface := -9.0
var fond := 0.0
var _vers_eau := Vector3.ZERO
var _vers_t := 0.0
var _brasse := 0.0
var _ride: MeshInstance3D
func _sonder(p: Vector3) -> void:
	fond = jeu.vivants.hauteur(p); surface = -9.0
	if fond < -0.3: surface = 0.17; return
	if fond > 0.3: return
	var q: float = jeu.quartier.rive(p); if q < 0.0: surface = 0.0; fond = -minf(-q * 0.26, 2.8)
## Où est l'eau la plus proche ? Direction, nulle s'il n'y en a pas à côté ; x = 1 si c'est un bassin où l'on saute du bord.
func eau_proche() -> Array:
	var o := global_position; var m := 99.0; var d := Vector3.ZERO; var bassin := false
	for i in 12:
		var v := Vector3(sin(i * TAU / 12), 0, cos(i * TAU / 12)); var a: float = 0.0 if v.dot(-camera_av()) < 0.2 else -1.0
		for k: float in [2.4, 4.0]:
			if jeu.vivants.hauteur(Vector3(o.x + v.x * k, -1.0, o.z + v.z * k)) < -0.9 and jeu.vivants.hauteur(o + v * 0.2) > -0.3 and k + a < m: m = k + a; d = v; bassin = true
		if not bassin: var q: float = jeu.quartier.rive(o + v * 14.0) + a; if q < -2.5 and q < m: m = q; d = v
	return [d, bassin]
func camera_av() -> Vector3: return -jeu.camera.global_basis.z
func se_baigner() -> void:
	var e := eau_proche(); if e[0] == Vector3.ZERO: return
	ranger_telephone(); if e[1]: plonger(e[0]); return
	_vers_eau = e[0]; _vers_t = 0.0
func _onde(dt: float) -> void: # rides et écume autour de lui
	var on := surface > -5.0 and global_position.y < surface - 0.12
	if _ride == null:
		if not on: return
		_ride = MeshInstance3D.new(); var b := PlaneMesh.new(); b.size = Vector2(5.0, 5.0); _ride.mesh = b; _ride.material_override = Matieres.shader("ride"); _ride.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _ride.top_level = true; _ride.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(_ride)
	_ride.visible = on; if not on: return
	var v := Vector2(velocity.x, velocity.z).length(); var o := get_global_transform_interpolated().origin; _ride.global_transform = Transform3D(Basis(Vector3.UP, corps.cap), Vector3(o.x, surface + 0.025, o.z)); var m: ShaderMaterial = _ride.material_override; m.set_shader_parameter("allure", v); m.set_shader_parameter("nuit", float(jeu.nuit))
	if nage: _brasse += dt * (1.0 if v > 0.5 else 0.45); if _brasse > (0.58 if course else 0.95): _brasse = 0.0; _bruit("brasse", 1.15 if course else 0.9)
func _process(dt: float) -> void: if actif: _onde(dt)
var _dir_saut := Vector3.ZERO

func _bruit(n: String, h := 1.0) -> void: _sons[n].pitch_scale = h * randf_range(0.92, 1.08); _sons[n].play()
func _devant() -> Vector2: return Vector2(-sin(corps.cap), -cos(corps.cap))

## Enchaînement : direct gauche, direct droit, crochet, uppercut ; au pied : coup de face, circulaire, ou genou au corps à corps. Un coup demandé trop tôt part dès que le précédent se termine.
const POINGS := ["gauche", "droit", "crochet", "uppercut"]
func frapper(pied := false) -> void:
	if nage or ko or not actif or _esquive > 0.2 or corps.acte in Vie.TOUCHES: return
	if not pose.is_empty():
		if pose.genre != "voiture": jeu.vivants.lever()
		return
	if Vie.COUPS.has(corps.acte) and corps.acte_t < corps.acte_d * 0.66: _demande = 2 if pied else 1; return
	_demande = 0; ranger_telephone(); var q: Vie.Passant = jeu.vie.proche_agresseur(3.2); var d := 9.0; if q: var r: Vector2 = q.pos - corps.pos; corps.cap = atan2(-r.x, -r.y); d = r.length()
	if _depuis > 1.0: _suite = 0
	var nom: String = ("genou" if d < 1.15 else "circulaire" if _suite % 2 == 1 else "pied") if pied else POINGS[_suite % 4]; _suite += 1; _depuis = 0.0
	var c: Array = Vie.COUPS[nom]; jeu.vie.acte(corps, nom, c[0]); _coup_t = float(c[1]) * float(c[0]); _coup = nom; _elan = clampf((d - 1.0) / _coup_t, 0.0, 5.0) if d < 3.2 else 1.2; _bruit("elan", 0.85 if pied else 1.1)
## Un appui bref esquive ; gardé, il lève la garde et pare.
func esquiver() -> void:
	if nage or not actif or ko or _esquive > 0 or not pose.is_empty(): return
	var l := _voulu.dot(Vector2(-_devant().y, _devant().x)); _esquive = 0.50; _cote = 0.0 if absf(l) < 0.35 else signf(l); jeu.vie.acte(corps, "esquive" if _cote == 0 else "esquive_d" if _cote > 0 else "esquive_g", 0.46); _bruit("elan", 0.8); _coup_t = 0.0
## Un passant lance un coup : il arrive dans « quand » secondes, le temps d'esquiver.
func menace(g: Vie.Passant, quand: float, force: float, effet := "touche") -> void: _menaces.append([g, quand, force, effet])
func _recevoir(g: Vie.Passant, force: float, effet: String) -> void:
	if ko or _esquive > 0.05 or g.etat != 7 or g.acte in Vie.TOUCHES or g.pos.distance_to(corps.pos) > 1.95: return
	var d := (corps.pos - g.pos).normalized(); _calme = 0.0; g.gel = 0.05; corps.gel = 0.05; ranger_telephone()
	if parade: pv -= force * 0.15; jeu.vie.acte(corps, "pare", 0.3); velocity += Vector3(d.x, 0, d.y) * 1.4; _bruit("coup", 1.35); jeu.camera.secouer(4.0)
	else: pv -= force; bilan = maxf(40.0, bilan - force * 0.5); jeu.vie.acte(corps, effet, 0.42); _coup_t = 0.0; _demande = 0; velocity += Vector3(d.x, 0, d.y) * 2.8; _bruit("coup"); jeu.camera.secouer(9.0); if jeu.hud.tactile: Input.vibrate_handheld(50)
	if pv <= 0: pv = 0.0; ko = true; _ko_t = 0.0; jeu.vie.assommer(corps, d); jeu.vie.apaiser(); jeu.hud.annoncer("Tu es K.-O.")

func _physics_process(dt: float) -> void:
	_esquive = maxf(0.0, _esquive - dt); _calme += dt; if corps.acte == "": _depuis += dt
	parade = not nage and not ko and _esquive <= 0 and not Vie.COUPS.has(corps.acte) and (Input.is_physical_key_pressed(KEY_SPACE) or jeu.hud.commandes().parade)
	if _demande and not (Vie.COUPS.has(corps.acte) and corps.acte_t < corps.acte_d * 0.66): frapper(_demande == 2)
	if _calme > 6.0 and not ko: pv = minf(maxf(bilan, pv), pv + dt * 7.0)
	for m: Array in _menaces.duplicate(): m[1] -= dt; if m[1] <= 0: _menaces.erase(m); _recevoir(m[0], m[2], m[3])
	if ko:
		_ko_t += dt; if corps.etat == 1 or corps.etat == 2: _tomber(dt)
		if _ko_t > 4.6: jeu.reveiller()
		return
	if _coup_t > 0:
		_coup_t -= dt
		if _coup_t <= 0: var fait: int = jeu.vie.coup(corps.pos, _devant(), _coup); var fort: float = Vie.COUPS[_coup][2]; if fait: _bruit("coup", 1.4 if fait == 2 else 0.85 if fort > 18 else 1.0); jeu.camera.secouer(2.5 + fort * 0.22 if fait == 1 else 2.0); _calme = 0.0
	var c: Dictionary = jeu.hud.commandes(); var x: float = jeu._touches(KEY_RIGHT) - jeu._touches(KEY_LEFT) + jeu._touches(KEY_D) - jeu._touches(KEY_A) + jeu._axe(JOY_AXIS_LEFT_X) + c.manche.x; var y: float = jeu._touches(KEY_DOWN) - jeu._touches(KEY_UP) + jeu._touches(KEY_S) - jeu._touches(KEY_W) + jeu._axe(JOY_AXIS_LEFT_Y) + c.manche.y
	var dir := Vector2(x, y).limit_length(1.0); var yaw: float = jeu.camera.global_rotation.y; var d := Vector2(dir.x * cos(yaw) + dir.y * sin(yaw), -dir.x * sin(yaw) + dir.y * cos(yaw)); var l := d.length(); course = l > 0.2 and (Input.is_physical_key_pressed(KEY_SHIFT) or Input.is_joy_button_pressed(0, JOY_BUTTON_LEFT_STICK) or c.courir or c.manche.length() > 0.96)
	if not pose.is_empty():
		if _menaces.is_empty() and jeu.vie.proche_agresseur(3.0) == null: _tenir_pose(dt, l); return
		jeu.vivants.lever()
	_voulu = d; var q: Vie.Passant = jeu.vie.proche_agresseur(4.5); if q and q.etat != 7: q = null
	var frappe := Vie.COUPS.has(corps.acte); var va: float = (6.0 + 0.12 * jeu.forme if course else 1.9) * (0.55 if parade else 0.8 if q and not course else 1.0); var but := Vector3(d.x, 0, d.y) * va; var rep := 7.0 if l > 0.1 else 9.0
	if frappe: var de := _devant(); but = Vector3(de.x, 0, de.y) * (_elan if _coup_t > 0 else 0.0); rep = 16.0 # il se jette dans son coup, puis reste en appui
	elif _esquive > 0.12: var de := _devant(); var lat := Vector2(-de.y, de.x) * _cote if _cote else -de; but = Vector3(lat.x, 0, lat.y) * 3.0; rep = 14.0
	elif corps.acte in Vie.TOUCHES: but = Vector3.ZERO; rep = 6.0
	if _vers_eau != Vector3.ZERO: # il court à l'eau et se jette dès qu'il y en a assez
		_vers_t += dt; if nage or _vers_t > 6.0 or l > 0.3 and _vers_t > 0.6: _vers_eau = Vector3.ZERO
		else:
			but = _vers_eau * 5.6; course = true; d = Vector2(_vers_eau.x, _vers_eau.z); l = 1.0; if surface > -5.0 and surface - fond > 0.62: var e := _vers_eau; _vers_eau = Vector3.ZERO; plonger(e)
	var prof := surface - fond if surface > -5.0 else 0.0
	if nage: but = but.normalized() * minf(but.length(), 2.9 if course else 1.55); rep = 2.6
	elif prof > 0.1 and _saut <= 0: but *= 1.0 - 0.55 * clampf(prof, 0.0, 1.2)
	velocity = Vector3(velocity.x, 0, velocity.z).lerp(but, 1.0 - exp(-dt * rep)); velocity.y = 0
	if _saut > 0: _saut -= dt; velocity = _dir_saut * 4.2
	if q and not course: var r := q.pos - corps.pos; corps.cap = lerp_angle(corps.cap, atan2(-r.x, -r.y), minf(1, dt * 12))
	elif l > 0.1 and not frappe: corps.cap = rotate_toward(corps.cap, atan2(-d.x, -d.y), dt * (3.2 if nage else 6.5 if course else 8.5))
	var av := global_position; move_and_slide(); _sonder(Vector3(global_position.x, av.y, global_position.z)); prof = surface - fond if surface > -5.0 else 0.0
	var sol := fond; var ny: float; var mouille := surface > -5.0 and av.y < surface - 0.25; var avant := nage
	nage = prof > (1.02 if nage else 1.18) and av.y < surface - 0.5 and surface > -5.0
	if nage: # l'eau le porte : couché quand il avance, debout quand il flotte
		if not avant: jeu.vie.apaiser(); ranger_telephone(); _attend = 0.0
		var vh := Vector2(velocity.x, velocity.z).length(); var niv := surface - lerpf(1.36, 0.95 if course else 1.07, smoothstep(0.3, 1.0, vh)) + 0.035 * sin(Time.get_ticks_msec() * 0.0021); _vy += (clampf(niv - av.y, -0.6, 0.6) * 16.0 - _vy * 5.5) * dt; ny = maxf(av.y + _vy * dt, fond)
	else:
		_vy -= 14.0 * dt; ny = av.y + _vy * dt
		if ny <= sol: _vy = 0.0; ny = minf(sol, av.y + dt * 3.4) if sol > av.y else sol
	if surface > -5.0 and _vy < -2.0 and av.y > surface - 0.55 and ny <= surface - 0.55 and prof > 0.5: _bruit("plouf"); jeu.effets.exploser(Vector3(global_position.x, surface + 0.1, global_position.z), 2.2, Color(0.93, 0.97, 1.0)); _vy = 0.0 if prof < 1.1 else _vy
	elif surface > -5.0 and not mouille and ny < surface - 0.25: _bruit("brasse", 1.1)
	global_position.y = ny
	corps.pos = Vector2(global_position.x, global_position.z); var v := Vector2(velocity.x, velocity.z).length(); cadence = 1.0
	if nage: anim = ("crawl" if course else "nage") if v > 0.5 and _saut <= 0 else "flotte"; cadence = clampf(v / (2.6 if course else 1.4), 0.7, 1.3) if v > 0.5 else 1.0; return
	if q and not course or parade: anim = "parade" if parade else "garde_pas" if v > 0.35 else "garde"
	elif _saut > 0 or global_position.y > maxf(sol, surface - 1.1) + 0.5: anim = "vol"
	elif v > 0.3: anim = "course" if course and v > 2.6 else "marche"; _attend = 0.0
	else: # au repos, il change d'attitude s'il attend longtemps
		_attend += dt; var k := int(_attend / 9.0) % 4; anim = "repos" if k == 0 or _attend < 9.0 else ["repos", "repos_hanche", "repos", "repos_bras"][k]
	if telephone != "" and v < 0.3 and anim != "garde" and anim != "parade": anim = "telephone" if telephone == "appel" else "ecran"
	_pas += v * dt; if _pas > (1.35 if v > 3.4 else 0.72): _pas = 0.0; _bruit("brasse" if surface > -5.0 and global_position.y < surface - 0.1 else "pas", 1.1 if v > 3.4 else 0.95)
var _pas := 0.0
var _attend := 0.0

## Le téléphone dans la main droite, quand il s'en sert.
func sortir_telephone(mode: String) -> void: if not nage: telephone = mode
func ranger_telephone() -> void: telephone = ""
func tenir(_dt: float) -> void:
	var on := telephone != "" and corps.derniere in ["telephone", "ecran"] and corps.fondu <= 0.05
	if _tel == null:
		if not on: return
		_tel = MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.074, 0.155, 0.009); _tel.mesh = b; _tel.material_override = Matieres.couleur(Color("#15171b"), 0.25, 0.4); var e := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(0.066, 0.145); e.mesh = q; e.position.z = 0.0052; var me := StandardMaterial3D.new(); me.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; me.albedo_color = Color("#7fc4ff"); e.material_override = me; _tel.add_child(e); _tel.top_level = true; _tel.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(_tel)
	_tel.visible = on; if not on: return
	var m := corps.place * Corps.os(corps.modele, int(corps.rang_l), 9); var oreille := corps.derniere == "telephone"; var tete := corps.place * Corps.os(corps.modele, int(corps.rang_l), 3)
	if oreille: _tel.global_transform = Transform3D(Basis(Vector3.UP, corps.cap + PI / 2) * Basis(Vector3.RIGHT, 0.12), m.origin.lerp(tete.origin + Vector3.UP * 0.12, 0.35) + Vector3.UP * 0.05)
	else: var r := (camera_tete(tete.origin) - m.origin).normalized(); _tel.global_transform = Transform3D(Basis.looking_at(-r, Vector3.UP), m.origin + r * 0.03 + Vector3.UP * 0.07)
func camera_tete(o: Vector3) -> Vector3: return o + Vector3.UP * 0.14

func _tomber(dt: float) -> void:
	var g := corps; if g.etat == 2: return
	var q := move_and_collide(Vector3(g.v.x, 0, g.v.y) * dt); if q: g.v *= 0.2
	g.v *= exp(-dt * 3.2); g.pos = Vector2(global_position.x, global_position.z); if g.t > 1.15: g.etat = 2; g.chute = false
