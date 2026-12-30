class_name CameraSuiveuse extends Camera3D
## Quatre vues : arrière, proche, capot, au volant. On tourne autour de la voiture au curseur ou au doigt ; en marche arrière la caméra passe devant.
var voiture: Voiture
var mode := 0
var tenu := false # le doigt ou le bouton de la souris est posé
var recul := false
var _cap := 0.0
var _pos := Vector3.ZERO
var _secousse := 0.0
var _pret := false
var _lacet := 0.0 # angles choisis par le joueur autour de la voiture
var _pente := 0.0
var _repos := 9.0
var _ar := 0.0 # 0 : derrière, 1 : devant (marche arrière)
var _temps_ar := 0.0
var _zoom := 1.0
var _route := 0.0
var _pench := 0.0

func _ready() -> void:
	near = 0.12; far = 2400; fov = 62; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF

func suivante() -> void: mode = (mode + 1) % 4; voiture.voir_dedans(mode == 3); near = 0.05 if mode == 3 else 0.12; _pret = false; recentrer()
func secouer(f: float) -> void: _secousse = maxf(_secousse, clampf(f * 0.012, 0, 0.35))
func recentrer() -> void: _lacet = 0.0; _pente = 0.0; _repos = 9.0
func tourner(d: Vector2) -> void: _lacet = wrapf(_lacet - d.x, -PI, PI); _pente = clampf(_pente + d.y, -0.32, 1.15); _repos = 0.0
func zoomer(k: float) -> void: _zoom = clampf(_zoom * k, 0.65, 2.4)

func _process(dt: float) -> void:
	if voiture == null: return
	if mode == 3: _au_volant(dt); return
	var t := voiture.get_global_transform_interpolated(); var v := voiture.velocity; var vit := Vector2(v.x, v.z).length(); var cap := t.basis.get_euler().y; var vf := (-t.basis.z).dot(v)
	if vit > 6 and vf > 0: cap = lerp_angle(cap, atan2(-v.x, -v.z), 0.35)
	if not _pret: _cap = cap
	_cap = lerp_angle(_cap, cap, 1 - exp(-dt * (6.5 if voiture.conduite == "Sport" else 4.8))); _secousse *= exp(-dt * 5)
	_temps_ar = _temps_ar + dt if vf < -0.5 and voiture.frein else 0.0 if vf > 0.4 or voiture.gaz > 0.1 else _temps_ar
	recul = _temps_ar > 0.3; _ar = move_toward(_ar, 1.0 if recul else 0.0, dt * 2.4)
	_repos += dt
	if not tenu and _repos > 1.4 and vit > 2.0: var k0 := exp(-dt * 2.6); _lacet *= k0; _pente *= k0 # on relâche : retour derrière la voiture
	var tour := _cap + _lacet + PI * smoothstep(0.0, 1.0, _ar)
	var k := clampf(vit / 70.0, 0, 1.3); var av := Vector3(-sin(tour), 0, -cos(tour)); var but: Vector3; var vise: Vector3; var b: Array = voiture.fiche.boite
	if mode == 2 and absf(_lacet) < 0.02 and _ar < 0.02: but = t.origin + t.basis * Vector3(0, float(b[5]) - 0.25, -0.35); vise = but - t.basis.z * 20 + Vector3(0, -0.8, 0)
	else:
		var d := ((6.9 if mode == 0 else 5.0) + (-float(b[1]) - 2.47) + k * 0.9) * _zoom; var h := (2.65 if mode == 0 else 1.85) + k * 0.15 + 0.25 * _ar; var libre := clampf(maxf(absf(_lacet) * 1.6, absf(_pente) * 3.0), 0, 1)
		var c := t.origin + Vector3.UP * 1.0; var el := atan2(h - 1.0, d) + _pente; but = c + (-av * cos(el) + Vector3.UP * sin(el)) * d; but.y = maxf(but.y, t.origin.y + 0.35)
		vise = t.origin + av * lerpf(6.0, 0.6, libre) + Vector3.UP * lerpf(1.15 if mode == 0 else 1.05, 0.9, libre) + t.basis.x * voiture._braq * minf(vit * 0.05, 1.3) * (1.0 - libre) * (1.0 - _ar) # le regard va vers la sortie du virage
		var r := PhysicsRayQueryParameters3D.create(t.origin + Vector3.UP * 1.6, but, 2); var q := get_world_3d().direct_space_state.intersect_ray(r)
		if q: but = q.position + (t.origin - q.position).normalized() * 0.4 + Vector3.UP * 0.2
	_pos = but if not _pret or mode == 2 else Vector3(but.x, lerpf(_pos.y, but.y, 1 - exp(-dt * 12)), but.z); _pret = true
	_route += vit * dt; var tr := clampf(vit / 45.0, 0, 1) * (0.006 if voiture.sur_route else 0.03) * (0.4 if mode == 2 else 1.0) # la route se sent un peu
	global_position = _pos + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _secousse + t.basis.y * (sin(_route * 0.9) + sin(_route * 2.3 + 1.0) * 0.6) * tr
	_pench = lerpf(_pench, clampf(-voiture._braq * vit * 0.0007, -0.022, 0.022) * (1.0 - _ar), 1 - exp(-dt * 3)); look_at(vise); rotate_object_local(Vector3.BACK, _pench); fov = lerpf(fov, 60 + k * (14 if voiture.conduite == "Sport" else 9) + (7 if voiture.nitro_on and voiture.nitro > 0 else 0), 1 - exp(-dt * 4))

## Assis derrière le volant : on tourne la tête au curseur ou au doigt ; en marche arrière, on regarde par la lunette.
func _au_volant(dt: float) -> void:
	var t := voiture.get_global_transform_interpolated() * voiture._caisse.transform; var v := voiture.velocity; var vit := Vector2(v.x, v.z).length(); var vf := (-t.basis.z).dot(v); var b: Array = voiture.fiche.boite
	_temps_ar = _temps_ar + dt if vf < -0.5 and voiture.frein else 0.0 if vf > 0.4 or voiture.gaz > 0.1 else _temps_ar; recul = _temps_ar > 0.3; _ar = move_toward(_ar, 1.0 if recul else 0.0, dt * 2.8); _repos += dt; _secousse *= exp(-dt * 5)
	if not tenu and _repos > 1.0 and vit > 2.0: var k0 := exp(-dt * 3.2); _lacet *= k0; _pente *= k0
	_lacet = clampf(_lacet, -2.6, 2.6); _pente = clampf(_pente, -0.32, 0.6); _route += vit * dt; var tr := clampf(vit / 45.0, 0, 1) * (0.0025 if voiture.sur_route else 0.012); _pench = lerpf(_pench, voiture._braq * clampf(vit / 14.0, 0, 1), 1 - exp(-dt * 4)); var s := smoothstep(0.0, 1.0, _ar)
	global_position = t * Vector3((-0.38 + 0.12 * s) * float(b[3]) / 1.169, float(b[5]) - 0.41 + (sin(_route * 0.9) + sin(_route * 2.3 + 1.0) * 0.6) * tr, -0.27) + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _secousse * 0.25
	global_basis = t.basis.orthonormalized() * Basis.from_euler(Vector3(-0.15 - _pente + 0.05 * s, _lacet - _pench * 0.16 + (PI - 0.12) * s, 0)); fov = 72 if get_viewport().get_visible_rect().size.aspect() > 1.2 else 84
