class_name Avion extends Node3D
## Un avion : coque et livrée, train et volets, hélices, obstacles, sons, et la façon de voler. L'origine est au sol, sous le train principal, nez vers -z.
const TYPES := {
	"ligne": {nom = "Avion de ligne", l = 44.5, nez = 22.0, env = 17.8, haut = 11.8, vr = 62.0, vmax = 150.0, acc = 3.5, roulis = 0.72, vif = 1.5, porte = Vector3(-2.0, 3.40, -16.7), oeil = Vector3(-0.53, 4.66, -17.75), vent = 1.95, rc = 2.05, ailes = [[-17.5, 17.5, 2.6, 4.3, -5.0, 3.2]], moteurs = [5.75, 1.9, -4.6], son = "reacteur", grave = 0.82},
	"jet": {nom = "Jet privé", l = 18.6, nez = 8.6, env = 9.4, haut = 5.4, vr = 50.0, vmax = 175.0, acc = 5.4, roulis = 1.05, vif = 2.4, porte = Vector3(-1.0, 1.18, -4.4), oeil = Vector3(-0.36, 2.30, -5.68), vent = 0.95, rc = 0.98, ailes = [[-9.2, 9.2, 0.95, 1.6, -1.6, 2.4]], moteurs = [], son = "reacteur", grave = 1.22},
	"helice": {nom = "Avion à hélices", l = 27.2, nez = 11.6, env = 13.7, haut = 7.6, vr = 42.0, vmax = 112.0, acc = 3.6, roulis = 0.9, vif = 1.9, porte = Vector3(-1.45, 1.55, 10.3), oeil = Vector3(-0.45, 2.83, -8.95), vent = 1.05, rc = 1.42, ailes = [[-13.6, 13.6, 3.4, 4.1, -2.2, 1.4]], moteurs = [], son = "helice", grave = 1.0}}
const HAUT_TRAIN := 26.0
var type := "ligne"
var f := {}
var jeu: Node3D
var coque := MeshInstance3D.new()
var train := MeshInstance3D.new()
var cabine: MeshInstance3D
var pales: Array[MeshInstance3D] = []
var corps := StaticBody3D.new()
var son := AudioStreamPlayer3D.new()
var place := Transform3D() # son parking : on le retrouve là après un accident
var v := 0.0
var gaz := 0.0
var pente := 0.0
var roulis := 0.0
var cap := 0.0
var vz := 0.0
var sol := true
var sorti := 1.0 # train et volets : 1 sortis, 0 rentrés
var regime := 0.0 # les moteurs montent et descendent lentement
var decroche := false
var marche := false # moteurs allumés
var recule := false
var vol_t := 0.0
var _tour := 0.0
var _sec := 0.0

func creer(t: String, j: Node3D, tr: Transform3D, teintes: Array) -> void:
	type = t; f = TYPES[t]; jeu = j; place = tr
	coque.mesh = Matieres.maille("av_" + t); train.mesh = Matieres.maille("t_" + t); var livree: ShaderMaterial = Matieres.shader("avion").duplicate(); livree.set_shader_parameter("clair", Color(teintes[0])); livree.set_shader_parameter("fond", Color(teintes[1])); livree.set_shader_parameter("accent", Color(teintes[2])); livree.set_shader_parameter("longueur", f.l); livree.set_shader_parameter("queue", float(f.l) * 0.65)
	for mi: MeshInstance3D in [coque, train]:
		mi.visibility_range_end = 2600.0 if mi == coque else 700.0; add_child(mi)
		for i in mi.mesh.get_surface_count(): if mi.mesh.surface_get_material(i) == Matieres.shader("avion"): mi.set_surface_override_material(i, livree)
	if t == "helice": for g: float in [-1.0, 1.0]: var p := MeshInstance3D.new(); p.mesh = Matieres.maille("av_pale"); p.position = Vector3(g * 4.05, 3.52, -4.35); p.visibility_range_end = 900.0; add_child(p); pales.append(p)
	corps.collision_layer = 2; corps.collision_mask = 0; add_child(corps)
	for b: Array in boites(): var c := CollisionShape3D.new(); c.shape = b[0]; c.position = b[1]; corps.add_child(c)
	son.stream = Meteo.boucle(f.son); son.unit_size = 26.0 if t != "jet" else 20.0; son.max_distance = 1500.0; son.volume_db = -60.0; son.attenuation_filter_cutoff_hz = 3400.0; add_child(son)
	poser(tr)

## Obstacles : fuselage, ailes, réacteurs. On passe dessous à pied.
func boites() -> Array:
	var r: float = f.rc; var out := []; var q: Array = [[-r, r, f.vent, f.vent + 2.0 * r, -float(f.nez) + 0.6, float(f.l) * 0.72 - float(f.nez)]] + f.ailes
	if f.moteurs: for g: float in [-1.0, 1.0]: q.append([g * f.moteurs[0] - 1.0, g * f.moteurs[0] + 1.0, 0.75, 2.9, f.moteurs[2] - 2.0, f.moteurs[2] + 2.0])
	for x: Array in q: var b := BoxShape3D.new(); b.size = Vector3(x[1] - x[0], x[3] - x[2], x[5] - x[4]); out.append([b, Vector3(x[0] + x[1], x[2] + x[3], x[4] + x[5]) / 2.0])
	return out

func poser(t: Transform3D) -> void:
	position = t.origin; cap = t.basis.get_euler().y; pente = 0.0; roulis = 0.0; v = 0.0; gaz = 0.0; vz = 0.0; sol = true; sorti = 1.0; decroche = false; recule = false; vol_t = 0.0; _orienter(); _montrer_train(); reset_physics_interpolation()
func _orienter() -> void: basis = Basis(Vector3.UP, cap) * Basis(Vector3.RIGHT, pente) * Basis(Vector3.BACK, -roulis)
func avant() -> Vector3: return -basis.z
func _montrer_train() -> void: train.visible = sorti > 0.02 and not (cabine and cabine.visible); var k := smoothstep(0.0, 1.0, sorti); train.scale = Vector3(1, maxf(k, 0.05), 1); train.position.y = (1.0 - k) * (float(f.vent) + 0.35)

func dans_cabine(oui: bool) -> void:
	if oui and cabine == null: cabine = MeshInstance3D.new(); cabine.mesh = Matieres.maille("c_" + type); cabine.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(cabine)
	if cabine: cabine.visible = oui
	coque.visible = not oui; for p in pales: p.visible = true
	_montrer_train()

## Moteurs, hélices, train : à chaque image, pour tous les avions.
func vivre(dt: float, loin: float) -> void:
	var but := (0.28 + 0.72 * gaz) if marche else 0.0; regime = move_toward(regime, but, dt * (0.5 if but > regime else 0.3))
	var on := regime > 0.02 and loin < 1500.0
	if on != son.playing and son.stream: son.playing = on
	if on: son.pitch_scale = float(f.grave) * (0.55 + 0.6 * regime); son.volume_db = linear_to_db(clampf(0.10 + 0.95 * regime, 0.01, 1.1)) + (-9.0 if cabine and cabine.visible else 0.0)
	if pales: _tour = fposmod(_tour + dt * regime * 46.0, TAU); for p in pales: p.rotation.z = _tour
	var bas := sorti; sorti = move_toward(sorti, 1.0 if sol or position.y < HAUT_TRAIN or position.y < 110.0 and v < float(f.vr) * 1.5 and vz < 1.0 else 0.0, dt * 0.45); if bas != sorti: _montrer_train()

## Un pas de vol. x : gauche -1, droite 1 ; y : 1 monter, -1 descendre ; pied : palonnier ; g : +1 pleins gaz, -1 réduire. Renvoie "" ou ce qui vient d'arriver.
func piloter(dt: float, x: float, y: float, pied: float, g: float, frein: bool) -> String:
	marche = true; var vr: float = f.vr; var vmax: float = f.vmax; var evt := ""; var reduit := gaz <= 0.0
	gaz = clampf(gaz + (g * 0.5 if g > 0 else g * 0.8) * dt, 0.0, 1.0)
	if sol:
		var lourd: float = 0.25 if jeu.quartier.sur_route(position) else 1.5
		if g >= 0.0 and v > -0.05: recule = false
		elif g < 0.0 and absf(v) < 0.1 and reduit and _sec > 0.25: recule = true
		_sec = _sec + dt if absf(v) < 0.1 else 0.0
		var a := float(f.acc) * regime * gaz * (1.0 - pow(maxf(v, 0.0) / vmax, 2.0))
		if recule and g < 0.0: v = move_toward(v, -3.2, dt * 1.2)
		else:
			v += a * dt; var fr := lourd + (7.5 if frein else 0.0) + (5.5 if g < 0 and reduit else 0.0) + 0.0006 * v * v; if a < lourd or frein or g < 0: v = move_toward(v, 0.0, fr * dt)
		var b := clampf(x + pied, -1.0, 1.0); cap -= b * clampf(v / 5.0, -1.0, 1.0) * 0.46 / (1.0 + maxf(0.0, v - 6.0) / 13.0) * dt; roulis = lerpf(roulis, clampf(b * v * 0.0011, -0.03, 0.03), 1 - exp(-dt * 4))
		var leve := clampf(y, 0.0, 1.0) * smoothstep(vr * 0.72, vr * 0.98, v) * 0.20 + smoothstep(vr * 1.15, vr * 1.3, v) * 0.10; pente = lerpf(pente, leve, 1 - exp(-dt * 2.0)); vz = 0.0; position.y = 0.0
		if v > vr * 0.95 and pente > 0.085: sol = false; vz = 0.5; vol_t = 0.0; evt = "envol"
	else:
		vol_t += dt; var vc := lerpf(vr * 0.62, vmax, pow(gaz, 0.8)); v += clampf((vc - v) * 0.11, -2.6, float(f.acc)) * dt - 9.81 * sin(pente) * 0.42 * dt - (3.2 * dt if frein else 0.0); v = clampf(v, 12.0, vmax * 1.25)
		var vs := vr * 0.74; var s := clampf((vs - v) / vs * 3.2, 0.0, 1.0); decroche = s > 0.12
		if position.y > 750.0: y = minf(y, 0.0)
		var h := position.y; var assise := smoothstep(26.0, 3.0, h) * float(vz <= 0.0)
		roulis = lerpf(roulis, clampf(x, -1.0, 1.0) * float(f.roulis) * (1.0 - 0.6 * assise) * (1.0 - 0.5 * s), 1 - exp(-dt * float(f.vif)))
		pente = lerpf(pente, (y * (0.46 if y > 0 else 0.40)) * (1.0 - s) - 0.30 * s, 1 - exp(-dt * 1.35)); if assise > 0.0 and y <= 0.0: pente = maxf(pente, lerpf(-0.40, 0.035, assise * (1.0 - s)))
		cap -= (tan(roulis) * 9.81 / maxf(v, 34.0) * 1.75 + pied * 0.16) * dt
		var but := v * sin(pente) - s * 17.0 - 2.2 * float(y <= 0.0 and h < 40.0 and gaz < 0.35); if assise > 0.0: but = maxf(but, -lerpf(18.0, 1.6 if s < 0.5 else 6.0, assise))
		if y <= 0.0 and gaz < 0.5 and h < 26.0: but = minf(but, -1.5)
		vz = lerpf(vz, but, 1 - exp(-dt * 2.6)); position.y += vz * dt
		if position.y <= 0.0:
			position.y = 0.0; sol = true; var dur := -vz; vz = 0.0
			if dur > 8.0 or absf(roulis) > 0.42 or pente < -0.16 or sorti < 0.5: return "crash"
			evt = "pose"; _sec = 0.0
	var de := avant(); var plat := Vector3(de.x, 0, de.z).normalized(); position += plat * (v * (cos(pente) if not sol else 1.0)) * dt; _orienter(); return evt

## Rien dans les ailes ni devant le nez ?
func touche(exclus: Array[RID]) -> bool:
	var sp := get_world_3d().direct_space_state; var q := PhysicsShapeQueryParameters3D.new(); q.collision_mask = 2; q.exclude = [corps.get_rid()] + exclus
	for c: CollisionShape3D in corps.get_children(): q.shape = c.shape; q.transform = transform * c.transform; if not sp.intersect_shape(q, 1).is_empty(): return true
	return false
func porte() -> Vector3: var p: Vector3 = f.porte; return transform * Vector3(p.x - 1.5, 0, p.z)
