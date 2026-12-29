class_name Vie extends Node3D
## La vie de la rue autour du joueur : circulation, passants, objets à renverser.
## Tout est dessiné par paquets ; seuls les véhicules proches ont un corps physique.
signal klaxon(ou: Vector3)
const VEHICULES := {"v_berline": [20, 2.2], "v_taxi": [14, 2.2], "v_break": [12, 2.2], "v_minibus": [8, 2.6], "v_bus": [3, 6.0], "v_camion": [4, 4.4], "v_zem": [30, 1.1], "v_zem2": [12, 1.1]} # fréquence, demi-longueur
const PEINTURES := ["#d9dadb", "#8d9499", "#2f4a52", "#1d2023", "#b3262a", "#24477a", "#e9e6dc", "#5b6b4a", "#a8a08c"]
const VITESSE := [13.5, 10.5, 7.0, 5.0]
const VOIES := [[4.4, 10.0], [3.9], [2.7], [2.1]]
const GENS := ["p_homme", "p_femme", "p_vendeuse", "p_boubou", "p_ecolier"]

class Vehicule:
	var modele := ""; var rang := 0; var demi := 2.2; var teinte := Color.WHITE
	var pts := PackedVector2Array(); var vits := PackedFloat32Array(); var i := 0; var pos := Vector2.ZERO; var dir := Vector2.UP; var cap := 0.0; var v := 0.0
	var troncon := 0; var fin := 0; var voie := 0; var attente := 0.0; var force := 0.0; var arret := 0.0; var recul := Vector2.ZERO; var tour := 0.0; var corps: AnimatableBody3D
class Passant:
	var modele := ""; var rang := 0; var troncon := -1; var seg := 0; var sens := 1; var cote := 1.0; var pos := Vector2.ZERO; var ecart := Vector2.ZERO; var cap := 0.0; var allure := 1.0; var vu := -9.0; var graine := 0.0; var phase := 0.0; var teint := 0.5; var ancre := false; var pause := 0.0; var large := 0.0

var voiture: Voiture
var quartier: Quartier
var auto_max := 18
var gens_max := 70
var _autos: Array[Vehicule] = []
var _gens: Array[Passant] = []
var _mm := {}
var _sortants: Array = [] # carrefour -> [tronçon, sens]
var _obj := {} # modèle -> MultiMesh
var _objets: Array = [] # [modèle, rang, position, angle, debout, étal]
var _chutes: Array = [] # [corps, objet, temps]
var _t := 0.0
var _bas: Array = []
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	_rng.seed = 11; quartier.noeuds.map(func(_n: Array) -> void: _sortants.append([]))
	for k in quartier.troncons.size(): var t: Dictionary = quartier.troncons[k]; _sortants[t.a].append([k, 1]); _sortants[t.b].append([k, -1])
	for m: String in VEHICULES.keys() + GENS: _mm[m] = _paquet(m, 40)
	var par := {}
	for o: Array in quartier.objets: if not par.has(o[0]): par[o[0]] = []
	for o: Array in quartier.objets: par[o[0]].append(o)
	for m: String in par:
		var mm := _paquet(m, par[m].size(), 260.0); mm.visible_instance_count = -1; _obj[m] = mm
		for i in par[m].size(): var o: Array = par[m][i]; _objets.append([m, i, Vector3(o[1], 0, o[2]), o[3], true]); mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, o[3]), Vector3(o[1], 0, o[2]))); mm.set_instance_custom_data(i, Color(1, 1, 1, 0.5))

func _paquet(m: String, n: int, _portee := 0.0) -> MultiMesh:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Matieres.maille(m); mm.instance_count = n; _blanchir(mm); mm.visible_instance_count = 0; mm.custom_aabb = AABB(Vector3(-2000, -5, -2000), Vector3(4000, 40, 4000))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; mi.layers = 2; add_child(mi); return mm

func _blanchir(mm: MultiMesh) -> void:
	for i in mm.instance_count: mm.set_instance_color(i, Color.WHITE)

func nombre(a: int, g: int) -> void:
	auto_max = a; gens_max = g
	while _autos.size() > a: var v: Vehicule = _autos.pop_back(); if v.corps: v.corps.queue_free()
	while _gens.size() > g: _gens.pop_back()
	_ranger()

func _ranger() -> void: # numérote les exemplaires de chaque modèle
	var n := {}
	for v in _autos: v.rang = n.get(v.modele, 0); n[v.modele] = v.rang + 1
	for g in _gens: g.rang = n.get(g.modele, 0); n[g.modele] = g.rang + 1; g.vu = -9.0
	for m: String in VEHICULES.keys() + GENS:
		if n.get(m, 0) > _mm[m].instance_count: _mm[m].instance_count = n[m] + 20; _blanchir(_mm[m])
		_mm[m].visible_instance_count = n.get(m, 0)
	for v in _autos: _mm[v.modele].set_instance_custom_data(v.rang, v.teinte)

# ------------------------------------------------------------------ circulation (conduite à droite)
func _ligne(k: int, sens: int, voie: int) -> PackedVector2Array: # tronçon décalé dans la voie de droite, coupé avant les carrefours
	var t: Dictionary = quartier.troncons[k]; var p: PackedVector2Array = t.p.duplicate(); if sens < 0: p.reverse()
	var off: float = VOIES[t.t][voie % VOIES[t.t].size()]; var out := PackedVector2Array(); var n := p.size(); var a: int = t.a if sens > 0 else t.b; var b: int = t.b if sens > 0 else t.a; var ra := maxf(13.0, quartier.noeuds[a][2] + 9.0); var rb := maxf(13.0, quartier.noeuds[b][2] + 9.0); var na := Vector2(quartier.noeuds[a][0], quartier.noeuds[a][1]); var nb := Vector2(quartier.noeuds[b][0], quartier.noeuds[b][1])
	for i in n:
		var d := (p[mini(i + 1, n - 1)] - p[maxi(i - 1, 0)]).normalized(); if p[i].distance_to(na) > ra and p[i].distance_to(nb) > rb: out.append(p[i] + Vector2(-d.y, d.x) * off)
	if out.size() < 2: var m := p[n / 2]; var d := (p[n - 1] - p[0]).normalized(); out = PackedVector2Array([m - d * 2 + Vector2(-d.y, d.x) * off, m + d * 2 + Vector2(-d.y, d.x) * off])
	return out

func _suite(v: Vehicule) -> void: # choisit la rue suivante et arrondit le virage
	var c: Array = _sortants[v.fin].filter(func(q: Array) -> bool: return q[0] != v.troncon and (v.demi < 4 or quartier.troncons[q[0]].t < 2)); if c.is_empty(): c = _sortants[v.fin].filter(func(q: Array) -> bool: return q[0] != v.troncon); if c.is_empty(): c = _sortants[v.fin]
	var q: Array = c[_rng.randi() % c.size()]; var l := _ligne(q[0], q[1], v.voie); var t: Dictionary = quartier.troncons[q[0]]; var n: Array = quartier.noeuds[v.fin]; var p0 := v.pts[v.pts.size() - 1]; var p1 := l[0]
	if n[2] > 0: # rond-point : on tourne dans le sens inverse des aiguilles
		var o := Vector2(n[0], n[1]); var a0 := (p0 - o).angle(); var a1 := (p1 - o).angle(); var da := fposmod(a0 - a1, TAU); if da < 0.5: da += TAU if q[0] == v.troncon else 0.0
		var m := int(maxf(3, da / 0.22)); for j in range(1, m): v.pts.append(o + Vector2.from_angle(a0 - da * j / m) * n[2]); v.vits.append(7.0)
	else:
		var d0 := (p0 - v.pts[maxi(v.pts.size() - 2, 0)]).normalized() if v.pts.size() > 1 else v.dir; var d1 := (l[1] - l[0]).normalized(); var x: Variant = Geometry2D.line_intersects_line(p0, d0, p1, d1); var k: Vector2 = x if x != null and (x as Vector2).distance_to((p0 + p1) / 2) < 30 and ((x as Vector2) - p0).dot(d0) > 0 else (p0 + p1) / 2; var vir := 5.5 if absf(d0.angle_to(d1)) > 0.5 else 9.0
		for j in range(1, 7): var s := j / 7.0; v.pts.append(p0.lerp(k, s).lerp(k.lerp(p1, s), s)); v.vits.append(vir)
	for p in l: v.pts.append(p); v.vits.append(VITESSE[t.t] * (0.85 + 0.3 * v.teinte.a))
	v.troncon = q[0]; v.fin = t.b if q[1] > 0 else t.a

func _naitre(v: Vehicule, mini_: float, maxi_: float) -> bool: # pose un véhicule sur une rue, ni trop près ni trop loin du joueur
	var j := Vector2(voiture.global_position.x, voiture.global_position.z); var av := Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z)
	for _e in 24:
		var k := _rng.randi() % quartier.troncons.size(); var t: Dictionary = quartier.troncons[k]; if t.t > 1 and _rng.randf() < 0.55 or (v.demi > 4 and t.t > 1): continue
		var s := 1 if _rng.randf() < 0.5 else -1; var voie := _rng.randi() % 2; var l := _ligne(k, s, voie); var i := _rng.randi() % maxi(1, l.size() - 1); var d := l[i].distance_to(j)
		if d < mini_ or d > maxi_ or (d < 120 and mini_ > 40 and av.dot((l[i] - j) / d) > 0.5): continue
		if _autos.any(func(o: Vehicule) -> bool: return o != v and o.pos.distance_to(l[i]) < 12 + o.demi + v.demi): continue
		v.pts = l.slice(i); if v.pts.size() < 2: continue
		v.vits = PackedFloat32Array(); v.vits.resize(v.pts.size()); v.vits.fill(VITESSE[t.t] * (0.85 + 0.3 * v.teinte.a)); v.i = 0; v.pos = v.pts[0]; v.dir = (v.pts[1] - v.pts[0]).normalized(); v.cap = atan2(-v.dir.x, -v.dir.y); v.v = VITESSE[t.t] * 0.7; v.troncon = k; v.voie = voie; v.fin = t.b if s > 0 else t.a; v.recul = Vector2.ZERO; v.arret = 0; v.tour = 0; v.attente = 0; _suite(v); return true
	return false

func _rouler(dt: float) -> void:
	var j := Vector2(voiture.global_position.x, voiture.global_position.z); var jv := Vector2(voiture.velocity.x, voiture.velocity.z)
	for v in _autos:
		if v.pos.distance_to(j) > 330: _naitre(v, 130, 300)
		var but := v.vits[mini(v.i + 1, v.vits.size() - 1)]; v.force = maxf(0, v.force - dt); v.arret = maxf(0, v.arret - dt)
		if v.i + 3 < v.vits.size(): but = minf(but, v.vits[v.i + 3] + 2.0)
		if v.force <= 0:
			for o in _autos:
				if o == v: continue
				var r := o.pos - v.pos; var f := r.dot(v.dir); if f < 0 or f > 22: continue
				var lat := absf(r.dot(Vector2(-v.dir.y, v.dir.x))); var g := f - v.demi - o.demi
				if lat < 1.7 and (o.dir.dot(v.dir) > -0.3 or g < 3) and g < 2.0 + v.v * 1.1: but = minf(but, maxf(0, (g - 1.5) * 0.9))
		var rj := j + jv * 0.25 - v.pos; var fj := rj.dot(v.dir); if fj > -1 and fj < 7 + v.demi + v.v * 1.2 and absf(rj.dot(Vector2(-v.dir.y, v.dir.x))) < 2.0: but = minf(but, maxf(0, (fj - v.demi - 4.5) * 0.9))
		if v.arret > 0: but = 0
		v.v = move_toward(v.v, but, dt * (9.0 if but < v.v else 3.2)); v.attente = v.attente + dt if v.v < 0.4 and v.arret <= 0 else 0.0
		if v.attente > 3.5: v.attente = 0; v.force = 2.5; if v.pos.distance_to(j) < 45 and _rng.randf() < 0.5: klaxon.emit(Vector3(v.pos.x, 1, v.pos.y))
		var a := v.v * dt
		while a > 0 and v.i < v.pts.size() - 1:
			var r := v.pts[v.i + 1] - v.pos; var l := r.length()
			if l > a: v.pos += r / l * a; v.dir = v.dir.lerp(r / l, minf(1, dt * 9)).normalized(); a = 0
			else: v.pos = v.pts[v.i + 1]; v.i += 1; a -= l
		if v.i > 24: v.pts = v.pts.slice(v.i); v.vits = v.vits.slice(v.i); v.i = 0
		if v.pts.size() - v.i < 5: _suite(v)
		v.cap = lerp_angle(v.cap, atan2(-v.dir.x, -v.dir.y), minf(1, dt * 7)); v.recul = v.recul.move_toward(Vector2.ZERO, dt * (0.6 if v.arret > 0 else 2.2)); v.tour = move_toward(v.tour, 0, dt * 0.5)
		var pen := clampf(angle_difference(v.cap, atan2(-v.dir.x, -v.dir.y)) * 0.9, -0.35, 0.35) if v.demi < 1.5 else 0.0
		var p := v.pos + v.recul; var x := Transform3D(Basis(Vector3.UP, v.cap + v.tour) * Basis(Vector3.BACK, pen), Vector3(p.x, 0, p.y)); _mm[v.modele].set_instance_transform(v.rang, x)
		var pres := p.distance_to(j) < 70
		if pres and v.corps == null:
			v.corps = AnimatableBody3D.new(); v.corps.sync_to_physics = false; v.corps.collision_layer = 2; v.corps.collision_mask = 0; v.corps.set_meta("vehicule", v); var s := CollisionShape3D.new(); var b := BoxShape3D.new(); var w := 0.75 if v.demi < 1.5 else 2.5 if v.demi > 4 else 1.7; b.size = Vector3(w, 1.6, v.demi * 1.95); s.shape = b; s.position.y = 0.95; v.corps.add_child(s); v.corps.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(v.corps)
		elif not pres and v.corps: v.corps.queue_free(); v.corps = null
		if v.corps: v.corps.global_transform = Transform3D(Basis(Vector3.UP, v.cap + v.tour), Vector3(p.x, 0, p.y))

## Le joueur a touché un véhicule : il s'arrête, recule un peu et klaxonne.
func heurter(corps: Object, n: Vector3, f: float) -> void:
	if corps == null or not corps.has_meta("vehicule"): return
	var v: Vehicule = corps.get_meta("vehicule"); if v.arret < 1.0: klaxon.emit(corps.global_position)
	v.arret = 2.6; v.v = 0; v.recul = (v.recul - Vector2(n.x, n.z) * clampf(f * 0.09, 0.1, 1.6)).limit_length(2.6); v.tour = clampf(v.tour + _rng.randf_range(-0.02, 0.02) * f, -0.5, 0.5)

# ------------------------------------------------------------------ passants : trottoirs, étals, et toujours un pas de côté devant la voiture
func _placer(g: Passant, loin: float) -> void:
	var j := Vector2(voiture.global_position.x, voiture.global_position.z); g.ecart = Vector2.ZERO; g.ancre = false; g.pause = 0
	if g.modele in ["p_femme", "p_homme"] and _rng.randf() < 0.45: # au bord d'un étal
		for _e in 14:
			var o: Array = quartier.objets[_rng.randi() % quartier.objets.size()]; var p := Vector2(o[1], o[2]); var d := p.distance_to(j)
			if not o[0].begins_with("parasol") or d < loin or d > 170: continue
			var a: float = o[3] + (PI if _rng.randf() < 0.6 else 0.0) + _rng.randf_range(-0.5, 0.5); g.pos = p + Vector2(sin(a), cos(a)) * 1.25; if _gens.any(func(x: Passant) -> bool: return x != g and x.pos.distance_to(g.pos) < 0.8): continue
			g.cap = atan2((g.pos - p).x, (g.pos - p).y); g.ancre = true; g.troncon = 0; return
	for _e in 30:
		var k := _rng.randi() % quartier.troncons.size(); var t: Dictionary = quartier.troncons[k]; var i: int = _rng.randi() % (t.p.size() - 1); var d: float = t.p[i].distance_to(j); if d < loin or d > 190: continue
		g.troncon = k; g.seg = i; g.sens = 1 if _rng.randf() < 0.5 else -1; g.cote = 1.0 if _rng.randf() < 0.5 else -1.0; g.large = _rng.randf_range(1.0, 2.6); g.pos = _bord(g, i); return
	g.troncon = -1

func _bord(g: Passant, i: int) -> Vector2:
	var t: Dictionary = quartier.troncons[g.troncon]; var p: PackedVector2Array = t.p; var d := (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]).normalized(); return p[i] + Vector2(-d.y, d.x) * g.cote * (t.l + g.large)

func _marcher(dt: float) -> void:
	var o := voiture.global_position; var j := Vector2(o.x, o.z); var jv := Vector2(voiture.velocity.x, voiture.velocity.z); var vit := jv.length(); var av := jv / vit if vit > 1.5 else Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z); var dr := Vector2(-av.y, av.x)
	for g in _gens:
		if g.troncon < 0 or g.pos.distance_to(j) > 215: _placer(g, 90.0); if g.troncon < 0: continue
		var al := 0.0
		if not g.ancre:
			g.pause -= dt
			if g.pause < -14 and _rng.randf() < dt * 0.05: g.pause = _rng.randf_range(2, 6)
			if g.pause <= 0:
				var t: Dictionary = quartier.troncons[g.troncon]; var k := g.seg + g.sens
				if k < 1 or k >= t.p.size() - 1: g.sens = -g.sens; k = clampi(g.seg + g.sens, 0, t.p.size() - 1)
				var r := _bord(g, k) - g.pos; var l := r.length(); al = g.allure
				if l < 0.5: g.seg = k
				else: g.pos += r / l * minf(l, al * 1.35 * dt); g.cap = lerp_angle(g.cap, atan2(-r.x, -r.y), minf(1, dt * 6))
		# la voiture arrive : pas de côté rapide
		var p := g.pos + g.ecart; var r2 := p - j; var f := r2.dot(av); var lat := r2.dot(dr); var cap := g.cap
		if f > -3.4 and f < 4.0 + vit * 0.75 and absf(lat) < 2.4 and vit > 1.0:
			var s := signf(lat) if absf(lat) > 0.05 else g.cote; var pas := dr * s * (6.5 + vit * 0.12) * dt; if absf(f) < 3.0 and absf(lat) < 1.45: pas = dr * s * (1.5 - absf(lat)); g.ecart += pas; al = 2.2; cap = atan2(-dr.x * s, -dr.y * s)
		elif g.ecart.length() > 0.02 and (absf(f) > 9 or vit < 1.0 or absf(lat) > 5): g.ecart = g.ecart.move_toward(Vector2.ZERO, dt * 1.5); al = maxf(al, 1.0)
		elif r2.length() < 1.5: g.ecart += r2.normalized() * 2.0 * dt
		p = g.pos + g.ecart; _mm[g.modele].set_instance_transform(g.rang, Transform3D(Basis(Vector3.UP, cap), Vector3(p.x, 0, p.y)))
		if absf(al - g.vu) > 0.15: g.vu = al; _mm[g.modele].set_instance_custom_data(g.rang, Color(g.phase, al, g.graine, g.teint))

# ------------------------------------------------------------------ objets : ils tombent quand on les touche, puis reviennent quand on est loin
func _objets_(dt: float) -> void:
	var o := voiture.global_position; var inv := voiture.global_transform.affine_inverse(); var b: Array = voiture.fiche.boite; var v := voiture.velocity
	if v.length() > 1.0:
		for x: Array in _objets:
			if not x[4] or absf(x[2].x - o.x) > 6 or absf(x[2].z - o.z) > 6: continue
			var l: Vector3 = inv * (x[2] as Vector3); if absf(l.x) > float(b[3]) + 0.35 or l.z < -float(b[4]) - 0.5 or l.z > -float(b[1]) + 0.5 or l.y < -1.2: continue
			x[4] = false; var mm: MultiMesh = _obj[x[0]]; var t := mm.get_instance_transform(x[1]); mm.set_instance_transform(x[1], Transform3D(Basis().scaled(Vector3.ONE * 0.001), Vector3(0, -20, 0))); if _chutes.size() >= 26: _ranger_objet(_chutes.pop_front())
			var gros: bool = x[0].begins_with("parasol"); var c := RigidBody3D.new(); c.collision_layer = 8; c.collision_mask = 11; c.mass = 9.0 if gros else 4.0; var e: Array = quartier.fiches[x[0]]; var s := CollisionShape3D.new(); var f := BoxShape3D.new(); f.size = Vector3(e[2] - e[0], e[4], e[3] - e[1]) * (Vector3(0.7, 0.9, 0.7) if gros else Vector3.ONE * 0.9); s.shape = f; s.position.y = e[4] / 2.0; c.add_child(s); var mi := MeshInstance3D.new(); mi.mesh = mm.mesh; mi.layers = 2; c.add_child(mi); c.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM; c.center_of_mass = Vector3(0, e[4] * 0.45, 0); add_child(c); c.global_transform = t.translated(Vector3.UP * 0.05); c.reset_physics_interpolation()
			var k := (0.55 if gros else 0.85); c.linear_velocity = v * k + Vector3(_rng.randf_range(-1.5, 1.5), minf(v.length() * 0.16, 4.5) + 0.8, _rng.randf_range(-1.5, 1.5)); c.angular_velocity = Vector3(_rng.randf_range(-6, 6), _rng.randf_range(-3, 3), _rng.randf_range(-6, 6)); _chutes.append([c, x, 0.0]); voiture.velocity *= 0.965 if gros else 0.988; voiture.touche(clampf(v.length() * 0.35, 1, 9), to_global(x[2]) + Vector3.UP * 0.5)
	for q: Array in _chutes.duplicate():
		q[2] += dt; if q[2] > 6 and (q[1][2] as Vector3).distance_to(o) > 140 or q[2] > 90: _chutes.erase(q); _ranger_objet(q)

func _ranger_objet(q: Array) -> void: q[0].queue_free(); var x: Array = q[1]; x[4] = true; _obj[x[0]].set_instance_transform(x[1], Transform3D(Basis(Vector3.UP, x[3]), x[2]))

func _physics_process(dt: float) -> void: _objets_(dt)
func _process(dt: float) -> void:
	dt = minf(dt, 0.05); _t += dt; var neuf := false
	for _i in 3: # la rue se remplit petit à petit
		if _autos.size() < auto_max:
			var v := Vehicule.new(); var r := _rng.randi() % 103
			for m: String in VEHICULES: r -= VEHICULES[m][0]; if r < 0: v.modele = m; break
			if v.modele == "": v.modele = "v_zem"
			v.demi = VEHICULES[v.modele][1]; v.teinte = Color(PEINTURES[_rng.randi() % PEINTURES.size()]).srgb_to_linear(); v.teinte.a = 0.0; v.teinte.a = _rng.randf() * 0.99
			if _naitre(v, 28.0 if _t < 1.0 else 130.0, 220.0): _autos.append(v); neuf = true
		if _gens.size() < gens_max:
			var g := Passant.new(); g.modele = GENS[[0, 0, 0, 1, 1, 1, 2, 3, 4, 4][_rng.randi() % 10]]; g.graine = _rng.randf(); g.phase = _rng.randf(); g.teint = _rng.randf(); g.allure = _rng.randf_range(0.8, 1.15); _placer(g, 8.0 if _t < 1.5 else 90.0); if g.troncon >= 0: _gens.append(g); neuf = true
	if neuf: _ranger()
	_rouler(dt); _marcher(dt)
