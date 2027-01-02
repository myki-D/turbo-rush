class_name CameraSuiveuse extends Camera3D
## Quatre vues : arrière, proche, capot, au volant. On tourne autour de la voiture au curseur ou au doigt ; en marche arrière la caméra passe devant.
var voiture: Voiture
var pieton: Pieton
var mode := 0
var tenu := false # le doigt ou le bouton de la souris est posé
var recul := false
var _cap := 0.0
var _pos := Vector3.ZERO
var _secousse := 0.0
var _leve := 0.0; var _pret := false
var _lacet := 0.0 # angles choisis par le joueur autour de la voiture
var _pente := 0.0
var _repos := 9.0
var _ar := 0.0 # 0 : derrière, 1 : devant (marche arrière)
var _temps_ar := 0.0
var _zoom := 1.0
var _route := 0.0
var _pench := 0.0
var vitrine := false # menu des jantes ouvert à l'arrêt : la vue glisse vers les roues
var _vit := 0.0
var _elan := 0.0; var _v_av := 0.0; var _vise := Vector3.ZERO; var _t_av := Vector3.ZERO

func _ready() -> void:
	near = 0.12; far = 2400; fov = 62; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF

func suivante() -> void:
	mode = (mode + 1) % 4; _pret = false; if pieton and pieton.jeu.avions.pilote: recentrer(); pieton.jeu.avions.vue(); return
	voiture.voir_dedans(mode == 3); near = 0.05 if mode == 3 else 0.12; _pret = false; recentrer()
func secouer(f: float) -> void: _secousse = maxf(_secousse, clampf(f * 0.012, 0, 0.35))
func recentrer() -> void: _lacet = 0.0; _pente = 0.0; _repos = 9.0
func tourner(d: Vector2) -> void: _lacet = wrapf(_lacet - d.x, -PI, PI); _pente = clampf(_pente + d.y, -0.32, 1.15); _repos = 0.0
func zoomer(k: float) -> void: _zoom = clampf(_zoom * k, 0.65, 2.4)

func _process(dt: float) -> void:
	if voiture == null: return
	if not plan.is_empty(): _regarder(dt); return
	_cadrer(dt); if _rac <= 0.0: return
	_rac = maxf(0.0, _rac - dt * 1.7); var k := smoothstep(0.0, 1.0, 1.0 - _rac); global_transform = Transform3D(Basis(_de.basis.get_rotation_quaternion().slerp(global_basis.get_rotation_quaternion(), k)), _de.origin.lerp(global_position, k))

## Plan de portière : la vue glisse vers un point de la voiture et regarde l'habitacle ; ensuite elle rejoint sa place sans coupure.
var plan := {}
var _rac := 0.0
var _de := Transform3D.IDENTITY
func entrer(ou: Vector3, vers: Vector3) -> void:
	if plan.is_empty(): plan.regard = global_position - global_basis.z * 3.0
	plan.ou = ou; plan.vers = vers; near = 0.05
func raccorder() -> void: _de = global_transform; _rac = 1.0
func _regarder(dt: float) -> void:
	var t := voiture.get_global_transform_interpolated(); var o: Vector3 = t * (plan.ou as Vector3); var v: Vector3 = t * (plan.vers as Vector3); var k := 1.0 - exp(-dt * 4.6); var q := PhysicsRayQueryParameters3D.create(v, o, 2 | 32); q.exclude = [voiture.get_rid()]; var h := get_world_3d().direct_space_state.intersect_ray(q); if h: o = h.position + (v - o).normalized() * 0.2
	global_position = global_position.lerp(o, k); plan.regard = (plan.regard as Vector3).lerp(v, 1.0 - exp(-dt * 6.5)); look_at(plan.regard); fov = lerpf(fov, 62.0, k)

func _cadrer(dt: float) -> void:
	if pieton and pieton.jeu.avions.pilote: _en_vol(dt); return
	if pieton and pieton.actif: _a_pied(dt); return
	if mode == 3: _au_volant(dt); return
	var t := voiture.get_global_transform_interpolated(); var v := voiture.velocity; var vit := Vector2(v.x, v.z).length(); var cap := t.basis.get_euler().y; var vf := (-t.basis.z).dot(v)
	if vit > 6 and vf > 0: cap = lerp_angle(cap, atan2(-v.x, -v.z), 0.35)
	if not _pret: _cap = cap
	_cap = lerp_angle(_cap, cap, 1 - exp(-dt * (6.5 if voiture.conduite == "Sport" else 4.8))); _secousse *= exp(-dt * 5)
	_temps_ar = _temps_ar + dt if vf < -0.5 and voiture.frein else 0.0 if vf > 0.4 or voiture.gaz > 0.1 else _temps_ar
	recul = _temps_ar > 0.3; _ar = move_toward(_ar, 1.0 if recul else 0.0, dt * 2.4)
	_elan = lerpf(_elan, clampf((vf - _v_av) / maxf(dt, 0.004) / 26.0, -1.0, 1.0), 1 - exp(-dt * 2.6)); _v_av = vf # la caméra est tenue par un élastique : elle recule quand on accélère, revient quand on freine
	_repos += dt
	if not tenu and _repos > 1.4 and vit > 2.0: var k0 := exp(-dt * 2.6); _lacet *= k0; _pente *= k0 # on relâche : retour derrière la voiture
	_vit = move_toward(_vit, 1.0 if vitrine and vit < 2.0 and mode < 2 else 0.0, dt * 1.6); var vi := smoothstep(0.0, 1.0, _vit)
	var tour := _cap + _lacet + PI * smoothstep(0.0, 1.0, _ar) - 1.05 * vi
	var k := clampf(vit / 70.0, 0, 1.3); var av := Vector3(-sin(tour), 0, -cos(tour)); var but: Vector3; var vise: Vector3; var b: Array = voiture.fiche.boite
	if mode == 2 and absf(_lacet) < 0.02 and _ar < 0.02: but = t.origin + t.basis * Vector3(0, float(b[5]) - 0.25, -0.35); vise = but - t.basis.z * 20 + Vector3(0, -0.8, 0)
	else:
		var d := ((6.9 if mode == 0 else 5.0) + (-float(b[1]) - 2.47) + k * 0.9 + _elan * (0.75 if _elan > 0 else 0.45)) * _zoom; var h := (2.65 if mode == 0 else 1.85) + maxf(0.0, float(b[5]) - 1.95) * 0.95 + k * 0.15 + 0.25 * _ar; var libre := clampf(maxf(maxf(absf(_lacet) * 1.6, absf(_pente) * 3.0), vi), 0, 1); d *= 1.0 - 0.30 * vi; h = lerpf(h, 1.25, vi)
		var c := t.origin + Vector3.UP * 1.0; var el := atan2(h - 1.0, d) + _pente; but = c + (-av * cos(el) + Vector3.UP * sin(el)) * d; but.y = maxf(but.y, t.origin.y + 0.35)
		vise = t.origin + av * lerpf(6.0, 0.6, libre) + Vector3.UP * lerpf(1.15 if mode == 0 else 1.05, 0.9, libre) + t.basis.x * voiture._braq * minf(vit * 0.05, 1.3) * (1.0 - libre) * (1.0 - _ar) # le regard va vers la sortie du virage
		var r := PhysicsRayQueryParameters3D.create(t.origin + Vector3.UP * 1.6, but, 2); var q := get_world_3d().direct_space_state.intersect_ray(r)
		if q: but = q.position + (t.origin - q.position).normalized() * 0.4 + Vector3.UP * 0.2
	_vise = vise if not _pret or mode == 2 or tenu or _repos < 1.4 else t.origin + (_vise - _t_av).lerp(vise - t.origin, 1 - exp(-dt * 11)); _t_av = t.origin; vise = _vise
	_pos = but if not _pret or mode == 2 else Vector3(but.x, lerpf(_pos.y, but.y, 1 - exp(-dt * 12)), but.z); _pret = true
	_route += vit * dt; var tr := clampf(vit / 45.0, 0, 1) * (0.006 if voiture.sur_route else 0.03) * (0.4 if mode == 2 else 1.0) # la route se sent un peu
	global_position = _pos + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _secousse + t.basis.y * (sin(_route * 0.9) + sin(_route * 2.3 + 1.0) * 0.6) * tr
	_pench = lerpf(_pench, clampf(-voiture._braq * vit * 0.0007, -0.022, 0.022) * (1.0 - _ar), 1 - exp(-dt * 3)); look_at(vise); rotate_object_local(Vector3.BACK, _pench); fov = lerpf(fov, 60 + k * ((14 if voiture.conduite == "Sport" else 9) + 5.0 * float(voiture.fiche.get("fougue", 0.0))) + (7 if voiture.nitro_on and voiture.nitro > 0 else 0), 1 - exp(-dt * 4))

## À pied : par-dessus l'épaule. La vue revient doucement derrière le marcheur et garde l'adversaire en face.
var _pres := 0.0 # à l'intérieur, la vue se rapproche
func _a_pied(dt: float) -> void:
	var o := pieton.get_global_transform_interpolated().origin; if pieton.surface > -5.0: o.y = maxf(o.y, pieton.surface - (0.75 if pieton.nage else 9.0))
	recul = false; _repos += dt; _secousse *= exp(-dt * 7); var v := Vector2(pieton.velocity.x, pieton.velocity.z).length()
	if not _pret: _cap = voiture.global_rotation.y; _leve = 0.0; _lacet = 0.0; _pente = 0.0; _pos = o
	_cap = wrapf(_cap + _lacet, -PI, PI); _lacet = 0.0
	if not tenu and _repos > 0.9 and not pieton.ko:
		var q: Vie.Passant = pieton.jeu.vie.proche_agresseur(5.0); var vise_cap := pieton.corps.cap; var k := 0.0
		if q: var r0 := q.pos - pieton.corps.pos; vise_cap = atan2(-r0.x, -r0.y); k = 2.4
		elif v > 0.6: k = 1.5 * maxf(0.0, cos(wrapf(vise_cap - _cap, -PI, PI)) + 0.25)
		_cap = lerp_angle(_cap, vise_cap, 1 - exp(-dt * k)); if v > 0.6: _pente *= exp(-dt * 1.5)
	_pos = o if not _pret else _pos.lerp(o, 1 - exp(-dt * 16)); _pret = true; var av := Vector3(-sin(_cap), 0, -cos(_cap)); var dr := Vector3(-av.z, 0, av.x); var c := _pos + Vector3.UP * 1.5 + dr * 0.38; var el := 0.16 + _pente * 0.8; _pres = lerpf(_pres, 1.0 if pieton.jeu.vivants.abrite else 0.0, 1 - exp(-dt * 4)); var d := lerpf(3.5, 2.5, _pres) * _zoom
	var but := c + (-av * cos(el) + Vector3.UP * sin(el)) * d; but.y = maxf(but.y, maxf(o.y, pieton.surface) + 0.3); var r := PhysicsRayQueryParameters3D.create(_pos + Vector3.UP * 1.5, but, 2 | 32); var h := get_world_3d().direct_space_state.intersect_ray(r); if h: but = h.position + (c - h.position).normalized() * 0.25
	# la vue passe au-dessus de la voiture au lieu d'entrer dedans
	var inv := voiture.global_transform.affine_inverse(); var b: Array = voiture.fiche.boite; var dl: float = voiture.fiche.get("demi_l", 0.93); var haut := 0.0
	for i in 4:
		var l := inv * c.lerp(but, 0.25 * (i + 1)); var dehors := maxf(absf(l.x) - dl, maxf(float(b[1]) - l.z, l.z - float(b[4]))); if l.y < float(b[5]) + 0.5: haut = maxf(haut, 1.0 - smoothstep(0.1, 0.5, dehors))
	_leve = lerpf(_leve, haut, 1 - exp(-dt * 9)); but.y = maxf(but.y, lerpf(but.y, voiture.global_position.y + float(b[5]) + 0.75, _leve))
	global_position = but + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _secousse * 0.4; look_at(c + av * 4.0 - Vector3.UP * 0.35 * (1.0 + el)); fov = lerpf(fov, 63 + (5 if pieton.course else 0), 1 - exp(-dt * 5))

## Aux commandes d'un avion : de loin, de près, depuis la dérive, ou dans la cabine.
func _en_vol(dt: float) -> void:
	var a: Avion = pieton.jeu.avions.pilote; var t := a.get_global_transform_interpolated(); recul = false; _repos += dt; _secousse *= exp(-dt * 4); var tr := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _secousse
	if not tenu and _repos > 1.6 and absf(a.v) > 3.0: var k0 := exp(-dt * 2.0); _lacet *= k0; _pente *= k0
	if mode == 3: _lacet = clampf(_lacet, -2.2, 2.2); _pente = clampf(_pente, -0.7, 0.8); global_position = t * (a.f.oeil as Vector3) + tr * 0.1; global_basis = t.basis.orthonormalized() * Basis.from_euler(Vector3(-0.05 - _pente, _lacet, 0)); fov = 68; _pret = true; return
	if mode == 2: global_position = t * Vector3(0, float(a.f.haut) + 1.0, float(a.f.l) * 0.5) + tr; global_basis = t.basis.orthonormalized() * Basis.from_euler(Vector3(-0.16 - _pente, _lacet, 0)); fov = 62; _pret = true; return
	if not _pret: _cap = a.cap; _leve = 0.0
	_cap = lerp_angle(_cap, a.cap, 1 - exp(-dt * (2.6 if a.sol else 3.4))); _leve = lerpf(_leve, a.pente, 1 - exp(-dt * 2.2)); _pret = true; var tour := _cap + _lacet; var av := Vector3(-sin(tour), 0, -cos(tour)); var l: float = a.f.l
	var d := (l * (1.12 if mode == 0 else 0.86) + a.v * 0.05) * _zoom; var el := clampf((0.22 if mode == 0 else 0.15) + _pente - _leve * 0.7, -0.5, 1.45); var c := t.origin + Vector3.UP * (float(a.f.vent) + float(a.f.rc)); var but := c + (-av * cos(el) + Vector3.UP * sin(el)) * d; but.y = maxf(but.y, 1.2)
	if a.position.y < 60.0: var q := PhysicsRayQueryParameters3D.create(c, but, 2 | 32); q.exclude = [a.corps.get_rid()] + pieton.jeu.avions._bords(); var h := get_world_3d().direct_space_state.intersect_ray(q); if h and h.position.distance_to(c) > l * 0.35: but = h.position + (c - h.position).normalized() * 0.6
	global_position = but + tr; look_at(c + av * l * 0.30 + Vector3.UP * (l * 0.04 + _leve * l * 0.5)); fov = lerpf(fov, 60 + a.v * 0.07, 1 - exp(-dt * 4))

## Assis derrière le volant : on tourne la tête au curseur ou au doigt ; en marche arrière, on regarde par la lunette.
func _au_volant(dt: float) -> void:
	var t := voiture.get_global_transform_interpolated() * voiture._caisse.transform; var v := voiture.velocity; var vit := Vector2(v.x, v.z).length(); var vf := (-t.basis.z).dot(v); var b: Array = voiture.fiche.boite
	_temps_ar = _temps_ar + dt if vf < -0.5 and voiture.frein else 0.0 if vf > 0.4 or voiture.gaz > 0.1 else _temps_ar; recul = _temps_ar > 0.3; _ar = move_toward(_ar, 1.0 if recul else 0.0, dt * 2.8); _repos += dt; _secousse *= exp(-dt * 5)
	if not tenu and _repos > 1.0 and vit > 2.0: var k0 := exp(-dt * 3.2); _lacet *= k0; _pente *= k0
	_lacet = clampf(_lacet, -2.6, 2.6); _pente = clampf(_pente, -0.32, 0.6); _route += vit * dt; var tr := clampf(vit / 45.0, 0, 1) * (0.0025 if voiture.sur_route else 0.012); _pench = lerpf(_pench, voiture._braq * clampf(vit / 14.0, 0, 1), 1 - exp(-dt * 4)); var s := smoothstep(0.0, 1.0, _ar)
	var si := voiture.siege(); var moto := voiture.fiche.has("penche"); global_position = t * Vector3((-0.38 + 0.12 * s) * float(b[3]) / 1.169 if not moto else 0.0, (si.y + 1.47 if not moto else 1.63) + (sin(_route * 0.9) + sin(_route * 2.3 + 1.0) * 0.6) * tr, si.z - 0.27 if not moto else -0.04) + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _secousse * 0.25
	global_basis = t.basis.orthonormalized() * Basis.from_euler(Vector3(-0.15 - _pente + 0.05 * s, _lacet - _pench * 0.16 + (PI - 0.12) * s, 0)); fov = 72 if get_viewport().get_visible_rect().size.aspect() > 1.2 else 84
