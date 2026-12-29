class_name CameraSuiveuse extends Camera3D
## Trois vues : arrière, proche, capot.
var voiture: Voiture
var mode := 0
var _cap := 0.0
var _pos := Vector3.ZERO
var _secousse := 0.0
var _pret := false

func _ready() -> void:
	near = 0.12; far = 3200; fov = 62; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF

func suivante() -> void: mode = (mode + 1) % 3; _pret = false
func secouer(f: float) -> void: _secousse = maxf(_secousse, clampf(f * 0.012, 0, 0.35))

func _process(dt: float) -> void:
	if voiture == null: return
	var t := voiture.get_global_transform_interpolated(); var v := voiture.velocity; var vit := Vector2(v.x, v.z).length(); var cap := t.basis.get_euler().y
	if vit > 6 and (-t.basis.z).dot(v) > 0: cap = lerp_angle(cap, atan2(-v.x, -v.z), 0.35)
	if not _pret: _cap = cap
	_cap = lerp_angle(_cap, cap, 1 - exp(-dt * (6.5 if voiture.conduite == "Sport" else 4.6))); _secousse *= exp(-dt * 5)
	var k := clampf(vit / 70.0, 0, 1.3); var av := Vector3(-sin(_cap), 0, -cos(_cap)); var but: Vector3; var vise: Vector3
	if mode == 2: but = t.origin + t.basis * Vector3(0, float(voiture.fiche.boite[5]) - 0.25, -0.35); vise = but - t.basis.z * 20 + Vector3(0, -0.8, 0)
	else:
		var d := (6.9 if mode == 0 else 5.0) + (-float(voiture.fiche.boite[1]) - 2.47) + k * 0.9; but = t.origin - av * d + Vector3.UP * ((2.65 if mode == 0 else 1.85) + k * 0.15); vise = t.origin + av * 6 + Vector3.UP * (1.15 if mode == 0 else 1.05)
		var r := PhysicsRayQueryParameters3D.create(t.origin + Vector3.UP * 1.6, but, 2); var c := get_world_3d().direct_space_state.intersect_ray(r)
		if c: but = c.position + (t.origin - c.position).normalized() * 0.4 + Vector3.UP * 0.2
	_pos = but if not _pret or mode == 2 else Vector3(but.x, lerpf(_pos.y, but.y, 1 - exp(-dt * 10)), but.z); _pret = true
	global_position = _pos + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _secousse
	look_at(vise); fov = lerpf(fov, 60 + k * (14 if voiture.conduite == "Sport" else 9) + (7 if voiture.nitro_on and voiture.nitro > 0 else 0), 1 - exp(-dt * 4))
