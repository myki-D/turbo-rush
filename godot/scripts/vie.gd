class_name Vie extends Node3D
## La vie de la rue autour du joueur : circulation, passants, objets à renverser.
## Tout est dessiné par paquets ; seuls les véhicules proches ont un corps physique.
signal klaxon(ou: Vector3)
const VEHICULES := {"v_berline": [20, 2.2], "v_taxi": [14, 2.2], "v_break": [12, 2.2], "v_minibus": [8, 2.6], "v_bus": [3, 6.0], "v_camion": [4, 4.4], "v_zem": [48, 1.1], "v_zem2": [20, 1.1], "v_zem3": [16, 1.1]} # fréquence, demi-longueur
const PEINTURES := ["#d9dadb", "#8d9499", "#2f4a52", "#1d2023", "#b3262a", "#24477a", "#e9e6dc", "#5b6b4a", "#a8a08c"]
const VITESSE := [13.5, 10.5, 7.0, 5.0]
const VOIES := [[4.4, 10.0], [3.9], [2.7], [2.1]]
const GENS := ["homme", "homme", "chemise", "chemise", "femme", "femme", "tresses", "vendeuse", "boubou", "ecolier"]
const CYCLE := 17.0 # durée d'un tour complet des feux

class Vehicule:
	var modele := ""; var rang := 0; var demi := 2.2; var teinte := Color.WHITE
	var pts := PackedVector2Array(); var vits := PackedFloat32Array(); var i := 0; var pos := Vector2.ZERO; var dir := Vector2.UP; var cap := 0.0; var v := 0.0
	var troncon := 0; var fin := 0; var voie := 0; var attente := 0.0; var bloc := 0.0; var force := 0.0; var arret := 0.0; var recul := Vector2.ZERO; var tour := 0.0; var haltes: Array = []; var but := 9.0; var n := 0; var corps: AnimatableBody3D
class Passant:
	var modele := ""; var troncon := -1; var seg := 0; var sens := 1; var cote := 1.0; var pos := Vector2.ZERO; var ecart := Vector2.ZERO; var cap := 0.0; var allure := 1.0; var graine := 0.0; var teint := 0.5; var ancre := false; var pause := 0.0; var large := 0.0
	var phase := 0.0; var anim := "marche"; var etat := 0; var t := 0.0; var y := 0.95; var vy := 0.0; var v := Vector2.ZERO; var bascule := 0.0; var tours := 0.0; var alerte := 0.0; var traverse := false # état : 0 marche, 1 projeté, 2 à terre, 3 se relève, 4 proteste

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
var _im := 0
var _gm := {} # passants : modèle -> [paquet proche, paquet lointain, hauteur]
var _nb := {}
var _etals: Array = [] # étals autour du joueur
var _etals_c := Vector2.INF
var _grille := {} # objets à renverser, par cases de 8 m
var _feux := {} # carrefour -> direction du premier axe
var proches_de_nuit := 34.0
signal cri(ou: Vector3)
var _bas: Array = []
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	_rng.seed = 11; quartier.noeuds.map(func(_n: Array) -> void: _sortants.append([]))
	for k in quartier.troncons.size(): var t: Dictionary = quartier.troncons[k]; _sortants[t.a].append([k, 1]); _sortants[t.b].append([k, -1])
	for m: String in VEHICULES: _mm[m] = _paquet(Matieres.maille(m), 40)
	var co := Corps.tous()
	for m: String in co: _gm[m] = [_paquet(co[m][0], 40), _paquet(co[m][1], 60, false), co[m][2]]; _nb[m] = [0, 0]
	for f: Array in quartier.feux: _feux[int(f[0])] = Vector2(f[1], f[2])
	var par := {}
	for o: Array in quartier.objets: if not par.has(o[0]): par[o[0]] = []
	for o: Array in quartier.objets: par[o[0]].append(o)
	for m: String in par:
		var mm := _paquet(Matieres.maille(m), par[m].size(), m.begins_with("parasol")); _obj[m] = mm
		for i in par[m].size():
			var o: Array = par[m][i]; var x := [m, -1, Vector3(o[1], 0, o[2]), o[3], true]; _objets.append(x); var kg := Vector2i(int(floor(o[1] / 48.0)), int(floor(o[2] / 48.0))); if not _carres.has(kg): _carres[kg] = []
			_carres[kg].append(x); var kc := Vector2i(int(floor(o[1] / 8.0)), int(floor(o[2] / 8.0))); 
			if not _grille.has(kc): _grille[kc] = []
			_grille[kc].append(x); mm.set_instance_custom_data(i, Color(1, 1, 1, 0.5))

## Seuls les étals et objets à moins de 130 m sont dessinés.
var _carres := {}
var _carres_c := Vector2.INF
func _poser_objets(p: Vector2) -> void:
	if p.distance_to(_carres_c) < 20.0: return
	_carres_c = p; var n := {}; for m: String in _obj: n[m] = 0
	for x: Array in _poses: x[1] = -1
	_poses.clear(); var k := Vector2i((p / 48.0).floor())
	for ix in range(-3, 4):
		for iy in range(-3, 4):
			for x: Array in _carres.get(k + Vector2i(ix, iy), []):
				if not x[4] or absf(x[2].x - p.x) > 130 or absf(x[2].z - p.y) > 130: continue
				x[1] = n[x[0]]; n[x[0]] += 1; _poses.append(x); _obj[x[0]].set_instance_transform(x[1], Transform3D(Basis(Vector3.UP, x[3]), x[2]))
	for m: String in _obj: _compter(_obj[m], n[m])
var _poses: Array = []
var _noeuds := {} # paquet -> son nœud, caché quand il est vide
func _compter(mm: MultiMesh, n: int) -> void:
	if mm.visible_instance_count != n: mm.visible_instance_count = n; _noeuds[mm].visible = n > 0

func _paquet(maille: Mesh, n: int, ombre := true) -> MultiMesh:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = maille; mm.instance_count = n; _blanchir(mm); mm.visible_instance_count = 0; mm.custom_aabb = AABB(Vector3(-3000, -5, -3000), Vector3(6000, 40, 6000))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; mi.layers = 2; mi.visible = false; if not ombre: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_noeuds[mm] = mi; add_child(mi); return mm

func _blanchir(mm: MultiMesh) -> void:
	for i in mm.instance_count: mm.set_instance_color(i, Color.WHITE)

func nombre(a: int, g: int) -> void:
	auto_max = a; gens_max = g
	while _autos.size() > a: var v: Vehicule = _autos.pop_back(); if v.corps: v.corps.queue_free()
	while _gens.size() > g: var x: Passant = _gens.pop_back(); _tombes.erase(x); _pietons.erase(x)
	_ranger()

func _ranger() -> void: # numérote les exemplaires de chaque modèle
	var n := {}
	for v in _autos: v.rang = n.get(v.modele, 0); n[v.modele] = v.rang + 1
	for m: String in VEHICULES:
		if n.get(m, 0) > _mm[m].instance_count: _mm[m].instance_count = n[m] + 20; _blanchir(_mm[m])
		_compter(_mm[m], n.get(m, 0))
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
	if _feux.has(v.fin) and v.pts.size() > 1: var de := (p0 - v.pts[maxi(v.pts.size() - 2, 0)]).normalized(); v.haltes.append([p0 - de * v.demi, v.fin, 0 if absf(de.dot(_feux[v.fin])) > 0.7 else 1])
	if n[2] > 0: # rond-point : on tourne dans le sens inverse des aiguilles
		var o := Vector2(n[0], n[1]); var a0 := (p0 - o).angle(); var a1 := (p1 - o).angle(); var da := fposmod(a0 - a1, TAU); if da < 0.5: da += TAU if q[0] == v.troncon else 0.0
		var m := int(maxf(3, da / 0.22)); for j in range(1, m): v.pts.append(o + Vector2.from_angle(a0 - da * j / m) * n[2]); v.vits.append(7.0)
	else:
		var d0 := (p0 - v.pts[maxi(v.pts.size() - 2, 0)]).normalized() if v.pts.size() > 1 else v.dir; var d1 := (l[1] - l[0]).normalized(); var x: Variant = Geometry2D.line_intersects_line(p0, d0, p1, d1); var k: Vector2 = x if x != null and (x as Vector2).distance_to((p0 + p1) / 2) < 30 and ((x as Vector2) - p0).dot(d0) > 0 else (p0 + p1) / 2; var vir := 5.5 if absf(d0.angle_to(d1)) > 0.5 else 9.0
		for j in range(1, 7): var s := j / 7.0; v.pts.append(p0.lerp(k, s).lerp(k.lerp(p1, s), s)); v.vits.append(vir)
	for p in l: v.pts.append(p); v.vits.append(VITESSE[t.t] * (0.85 + 0.3 * v.teinte.a) * (1.18 if v.demi < 1.5 else 1.0))
	v.troncon = q[0]; v.fin = t.b if q[1] > 0 else t.a

func _naitre(v: Vehicule, mini_: float, maxi_: float) -> bool: # pose un véhicule sur une rue, ni trop près ni trop loin du joueur
	var j := Vector2(voiture.global_position.x, voiture.global_position.z); var av := Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z)
	var pr := quartier.proches(j); if pr.is_empty(): return false
	for _e in 24:
		var k: int = pr[_rng.randi() % pr.size()]; var t: Dictionary = quartier.troncons[k]; if t.t > 1 and _rng.randf() < 0.55 or (v.demi > 4 and t.t > 1): continue
		var s := 1 if _rng.randf() < 0.5 else -1; var voie := _rng.randi() % 2; var l := _ligne(k, s, voie); var i := _rng.randi() % maxi(1, l.size() - 1); var d := l[i].distance_to(j)
		if d < mini_ or d > maxi_ or (d < 120 and mini_ > 40 and av.dot((l[i] - j) / d) > 0.5): continue
		if _autos.any(func(o: Vehicule) -> bool: return o != v and o.pos.distance_to(l[i]) < 12 + o.demi + v.demi): continue
		v.pts = l.slice(i); if v.pts.size() < 2: continue
		v.vits = PackedFloat32Array(); v.vits.resize(v.pts.size()); v.vits.fill(VITESSE[t.t] * (0.85 + 0.3 * v.teinte.a)); v.i = 0; v.pos = v.pts[0]; v.dir = (v.pts[1] - v.pts[0]).normalized(); v.cap = atan2(-v.dir.x, -v.dir.y); v.v = VITESSE[t.t] * 0.7; v.troncon = k; v.voie = voie; v.fin = t.b if s > 0 else t.a; v.recul = Vector2.ZERO; v.arret = 0; v.tour = 0; v.attente = 0; v.haltes.clear(); _suite(v); return true
	return false

## Vert pour l'axe 0 ou 1 : 7 s chacun, avec 1,5 s de rouge partout entre les deux.
func vert(axe: int) -> bool: var c := fmod(_t, CYCLE); return c < 7.0 if axe == 0 else c > 8.5 and c < 15.5

## Fait de la place là où le joueur vient d'arriver.
func degager(p: Vector2) -> void:
	for v in _autos:
		if v.pos.distance_to(p) < 16.0:
			if v.corps: v.corps.free(); v.corps = null
			_naitre(v, 110, 235)

func _rouler(dt: float) -> void:
	var j := Vector2(voiture.global_position.x, voiture.global_position.z); var jv := Vector2(voiture.velocity.x, voiture.velocity.z)
	for v in _autos:
		if v.pos.distance_to(j) > 250: _naitre(v, 110, 235)
		v.force = maxf(0, v.force - dt); v.arret = maxf(0, v.arret - dt); v.n += 1
		if (v.n + v.rang) % 3 == 0: # regarder devant une image sur trois suffit
			v.but = v.vits[mini(v.i + 1, v.vits.size() - 1)]
			if v.i + 3 < v.vits.size(): v.but = minf(v.but, v.vits[v.i + 3] + 2.0)
			var cote_v := Vector2(-v.dir.y, v.dir.x)
			if v.force <= 0:
				for o in _autos:
					if o == v or absf(o.pos.x - v.pos.x) > 24 or absf(o.pos.y - v.pos.y) > 24: continue
					var r := o.pos - v.pos; var f := r.dot(v.dir)
					if o.dir.dot(v.dir) < 0.85 and r.length_squared() < 200 and v.get_instance_id() > o.get_instance_id(): # trajectoires qui se croisent : un seul des deux cède
						var w := o.dir * o.v - v.dir * v.v
						if (r + w * 0.5).length() < 2.2 + (v.demi + o.demi) * 0.45 or (r + w).length() < 2.0 + (v.demi + o.demi) * 0.4: v.but = 0.0
					if f < 0 or f > 22: continue
					var lat := absf(r.dot(cote_v)); var g := f - v.demi - o.demi
					if lat < 1.7 and (o.dir.dot(v.dir) > -0.3 or g < 3) and g < 2.0 + v.v * 1.1: v.but = minf(v.but, maxf(0, (g - 1.5) * 0.9)); if o.dir.dot(v.dir) > 0.6: v.attente = 0 # dans une file, on patiente derrière le premier
			elif v.bloc < 9.0: # il force le passage, mais jamais à travers un autre
				for o in _autos:
					if o == v or absf(o.pos.x - v.pos.x) > 12 or absf(o.pos.y - v.pos.y) > 12: continue
					var r := o.pos - v.pos; var f := r.dot(v.dir); if f < 0: continue
					var co := absf(o.dir.dot(v.dir)); var si := sqrt(maxf(0.0, 1.0 - co * co)); var lo := 0.45 if o.demi < 1.5 else 0.95; var lv := 0.45 if v.demi < 1.5 else 0.95
					if absf(r.dot(cote_v)) < lv + si * o.demi + co * lo and f < v.demi + co * o.demi + si * lo + 0.4 + v.v * 0.35: v.but = 0.0
			for g in _tombes + _pietons:
				var r := g.pos - v.pos; var f := r.dot(v.dir); if f > 0 and f < 20 and absf(r.dot(cote_v)) < 1.8: v.but = minf(v.but, maxf(0, (f - v.demi - 3.0) * 0.8))
			while v.haltes.size() and (v.haltes[0][0] - v.pos).dot(v.dir) < -1.0: v.haltes.pop_front()
			if v.haltes.size() and not vert(v.haltes[0][2]):
				var f: float = (v.haltes[0][0] - v.pos).dot(v.dir)
				if f < 5.0 + v.v * 1.3: v.but = minf(v.but, maxf(0, f * 0.9 - 0.4))
				if v.but < 0.5: v.attente = 0
		var but := v.but
		var rj := j + jv * 0.25 - v.pos; var fj := rj.dot(v.dir); if fj > -1 and fj < 7 + v.demi + v.v * 1.2 and absf(rj.dot(Vector2(-v.dir.y, v.dir.x))) < 2.0: but = minf(but, maxf(0, (fj - v.demi - 4.5) * 0.9))
		if v.arret > 0: but = 0
		v.v = move_toward(v.v, but, dt * (9.0 if but < v.v else 3.2)); v.attente = v.attente + dt if v.v < 0.4 and v.arret <= 0 else 0.0
		v.bloc = v.bloc + dt if v.v < 0.4 else maxf(0.0, v.bloc - dt * 4.0)
		if v.attente > 1.4 + (v.rang % 5) * 0.4: v.attente = 0; v.force = 2.5; if v.pos.distance_to(j) < 45 and _rng.randf() < 0.5: klaxon.emit(Vector3(v.pos.x, 1, v.pos.y))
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

# ------------------------------------------------------------------ passants : trottoirs et étals. Ils s'écartent s'ils voient venir la voiture ; sinon ils tombent, puis se relèvent.
var _duo: Passant
var _tombes: Array[Passant] = []
var _pietons: Array[Passant] = [] # en train de traverser : les véhicules les laissent passer
func _placer(g: Passant, loin: float) -> void:
	var j := Vector2(voiture.global_position.x, voiture.global_position.z); g.ecart = Vector2.ZERO; g.ancre = false; g.pause = 0
	g.etat = 0; g.alerte = 0; g.traverse = false; _pietons.erase(g); _tombes.erase(g)
	if g.modele in ["femme", "homme", "tresses"] and _rng.randf() < 0.45: # au bord d'un étal
		for _e in 14:
			if _etals_c.distance_to(j) > 40: _etals_c = j; _etals = quartier.objets.filter(func(x: Array) -> bool: return x[0].begins_with("parasol") and absf(x[1] - j.x) < 130 and absf(x[2] - j.y) < 130)
			if _etals.is_empty(): break
			var o: Array = _etals[_rng.randi() % _etals.size()]; var p := Vector2(o[1], o[2]); var d := p.distance_to(j)
			if d < loin or d > 130: continue
			var a: float = o[3] + (PI if _rng.randf() < 0.6 else 0.0) + _rng.randf_range(-0.5, 0.5); g.pos = p + Vector2(sin(a), cos(a)) * 1.25; if _gens.any(func(x: Passant) -> bool: return x != g and x.pos.distance_to(g.pos) < 0.8): continue
			g.cap = atan2((g.pos - p).x, (g.pos - p).y); g.ancre = true; g.troncon = 0; return
	if _duo and _duo != g and _duo.troncon >= 0 and not _duo.ancre and _duo.etat == 0 and _duo.pos.distance_to(j) > loin and _duo.pos.distance_to(j) < 140 and _rng.randf() < 0.7: # deux amis marchent côte à côte
		g.troncon = _duo.troncon; g.seg = _duo.seg; g.sens = _duo.sens; g.cote = _duo.cote; g.allure = _duo.allure; g.large = _duo.large + (0.75 if _duo.large < 1.9 else -0.75); g.pos = _bord(g, g.seg); _duo = null; return
	_duo = g
	var pr := quartier.proches(j)
	for _e in (40 if pr.size() else 0):
		var k: int = pr[_rng.randi() % pr.size()]; var t: Dictionary = quartier.troncons[k]; var i: int = _rng.randi() % (t.p.size() - 1); var d: float = t.p[i].distance_to(j); if d < loin or d > 140 or _coin(t, i): continue
		g.troncon = k; g.seg = i; g.sens = 1 if _rng.randf() < 0.5 else -1; g.cote = 1.0 if _rng.randf() < 0.5 else -1.0; g.large = _rng.randf_range(1.0, 2.6); g.pos = _bord(g, i); return
	g.troncon = -1

## Trop près d'un carrefour : le trottoir s'arrête là, on fait demi-tour ou on traverse.
func _coin(t: Dictionary, i: int) -> bool:
	for c: int in [t.a, t.b]: var n: Array = quartier.noeuds[c]; if t.p[i].distance_to(Vector2(n[0], n[1])) < (n[2] + 15.0 if n[2] > 0 else 12.0): return true
	return false
func _bord(g: Passant, i: int) -> Vector2:
	var t: Dictionary = quartier.troncons[g.troncon]; var p: PackedVector2Array = t.p; var d := (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]).normalized(); return p[i] + Vector2(-d.y, d.x) * g.cote * (t.l + g.large)

func _marcher(dt: float) -> void:
	var o := voiture.global_position; var j := Vector2(o.x, o.z); var jv := Vector2(voiture.velocity.x, voiture.velocity.z); var vit := jv.length(); var nez := Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z); var av := jv / vit if vit > 1.5 else nez; var dr := Vector2(-av.y, av.x); var flanc := Vector2(-nez.y, nez.x); var bte: Array = voiture.fiche.boite; var demi := maxf(float(bte[4]), -float(bte[1])); var cam := get_viewport().get_camera_3d(); var oeil := Vector2(cam.global_position.x, cam.global_position.z) if cam else j; var regard := Vector2(-cam.global_basis.z.x, -cam.global_basis.z.z) if cam else nez
	for m: String in _nb: _nb[m][0] = 0; _nb[m][1] = 0
	for g in _gens:
		if g.troncon < 0 or g.pos.distance_squared_to(j) > 24000: _placer(g, 75.0); if g.troncon < 0: continue
		var al := 0.0; var anim := "repos"; var cad := 1.0; var cap := g.cap; var t := Transform3D.IDENTITY; g.t += dt; var p := g.pos + g.ecart; var r2 := p - j; var d2 := r2.length_squared()
		if g.etat == 0:
			if not g.ancre:
				g.pause -= dt
				if g.pause < -14 and _rng.randf() < dt * 0.05: g.pause = _rng.randf_range(2, 6)
				if g.pause <= 0 and g.alerte <= 0:
					var tr: Dictionary = quartier.troncons[g.troncon]; var k := g.seg + g.sens
					if k < 1 or k >= tr.p.size() - 1 or _coin(tr, k):
						g.sens = -g.sens; k = clampi(g.seg + g.sens, 0, tr.p.size() - 1); if _coin(tr, k): k = g.seg
						if not g.traverse and tr.t < 4 and _rng.randf() < 0.5: g.cote = -g.cote; g.traverse = true; _pietons.append(g) # sur le passage piéton
					var r := _bord(g, k) - g.pos; var l := r.length(); al = g.allure; anim = "marche"; cad = g.allure
					if l < 0.5:
						g.seg = k; if g.traverse: g.traverse = false; _pietons.erase(g)
						elif tr.t > 0 and tr.t < 4 and tr.l < 9 and _rng.randf() < 0.045: g.cote = -g.cote; g.traverse = true; _pietons.append(g)
					else: g.pos += r / l * minf(l, al * 1.35 * dt); g.cap = lerp_angle(g.cap, atan2(-r.x, -r.y), minf(1, dt * 6)); cap = g.cap
			if d2 < 1600.0:
				var f := r2.dot(av); var lat := r2.dot(dr); var lx := r2.dot(flanc); var lz := r2.dot(nez)
				# il voit la voiture venir et court sur le côté
				if vit > 2.5 and f > -1.0 and f < 3.5 + vit * 1.0 and absf(lat) < 2.1: g.alerte = 0.45
				if g.alerte > 0:
					g.alerte -= dt; var s := signf(lat) if absf(lat) > 0.12 else g.cote; g.ecart += dr * s * 3.3 * dt; anim = "course"; cad = 1.15; cap = atan2(-dr.x * s, -dr.y * s); g.cap = lerp_angle(g.cap, cap, minf(1, dt * 12)); cap = g.cap
				elif g.ecart.length() > 0.02 and (absf(f) > 7 or vit < 1.0 or absf(lat) > 4): g.ecart = g.ecart.move_toward(Vector2.ZERO, dt * 1.2); anim = "marche"
				if absf(lx) < float(bte[3]) + 0.28 and absf(lz) < demi + 0.25: # contact
					if vit > 3.2: _projeter(g, p, jv, lx, lz, demi)
					else: g.ecart += (flanc * signf(lx) if absf(lz) < demi - 0.2 else nez * signf(lz)) * 2.4 * dt; anim = "marche"
		if g.etat == 1: # en l'air, puis il glisse un peu au sol
			g.vy -= 15.0 * dt; g.y += g.vy * dt; g.pos += g.v * dt; g.bascule = move_toward(g.bascule, PI / 2 + g.tours * TAU, dt * (4.0 + g.tours * 9.0)); anim = "vol"; cad = 1.3
			if g.y < 0.16: g.y = 0.16; g.v *= exp(-dt * 6.0); g.vy = absf(g.vy) * 0.22 if g.vy < -2.0 else 0.0; if g.v.length() < 0.6 and absf(wrapf(g.bascule - PI / 2, -PI, PI)) < 0.1: g.etat = 2; g.t = 0.0
		if g.etat == 2 and g.t > g.pause: g.etat = 3; g.t = 0.0
		if g.etat == 3 and g.t > 1.9: g.etat = 4; g.t = 0.0; if d2 < 900: cri.emit(Vector3(g.pos.x, 1.5, g.pos.y))
		if g.etat == 4: anim = "fache"; cap = lerp_angle(g.cap, atan2(r2.x, r2.y), minf(1, dt * 5)); g.cap = cap; if g.t > 3.2: g.etat = 0; g.pause = 0; _tombes.erase(g)
		# dessin : derrière la caméra et loin, rien ; près, le corps détaillé
		var rc := p - oeil; var fc := rc.dot(regard); if fc < -14.0 or fc < -3.0 and d2 > 900.0: continue
		var an: Array = Corps.anim[anim]; var l0: float = an[0]; var ln: float = an[1]; var x := 0.0
		if g.etat == 2: x = 0.0; l0 = Corps.anim.leve[0]; ln = 24
		elif g.etat == 3: l0 = Corps.anim.leve[0]; ln = 24; x = minf(g.t / 1.9, 1.0) * 22.9
		else: g.phase = fposmod(g.phase + dt * cad * (0.95 if anim == "marche" else 1.45 if anim == "course" else 0.45 if anim == "repos" else 1.1), 1.0); x = g.phase * ln
		var ia := int(x) % int(ln); var ib := (ia + 1) % int(ln); p = g.pos + g.ecart
		if g.etat == 1: t = Transform3D(Basis(Vector3.UP, g.cap) * Basis(Vector3.RIGHT, g.bascule), Vector3(p.x, g.y, p.y)) * Transform3D(Basis(), Vector3(0, -0.95, 0))
		else: t = Transform3D(Basis(Vector3.UP, cap), Vector3(p.x, 0, p.y))
		var niv := 0 if fc * fc + d2 * 0.3 < 420.0 else 1; var nb: Array = _nb[g.modele]; var mm: MultiMesh = _gm[g.modele][niv]; var rg: int = nb[niv]; if rg >= mm.instance_count: continue
		nb[niv] = rg + 1; mm.set_instance_transform(rg, t); mm.set_instance_custom_data(rg, Color(l0 + ia, l0 + ib, g.graine, floorf(g.teint * 9.0) + (x - floorf(x)) * 0.97))
	for m: String in _nb:
		for i in 2: _compter(_gm[m][i], _nb[m][i])

## La voiture percute un passant : il bascule, retombe plus loin, reste à terre un instant, puis se relève et proteste.
func _projeter(g: Passant, p: Vector2, jv: Vector2, lx: float, lz: float, demi: float) -> void:
	var vit := jv.length(); g.etat = 1; g.t = 0.0; g.ancre = false; g.pos = p; g.ecart = Vector2.ZERO; var flanc := Vector2(voiture.global_basis.x.x, voiture.global_basis.x.z); var nez := Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z)
	g.pos += nez * signf(lz) * maxf(0, demi + 0.3 - absf(lz)) if absf(lz) > demi - 1.0 else flanc * signf(lx) * 0.4
	g.v = jv * _rng.randf_range(0.85, 1.05) + flanc * signf(lx) * _rng.randf_range(0.6, 2.4); if g.v.length() > 17: g.v = g.v.limit_length(17)
	g.vy = 1.8 + minf(vit, 22) * 0.17; g.y = 0.95; g.bascule = 0.0; g.tours = 1.0 if vit > 15 else 0.0; g.cap = atan2(jv.x, jv.y); g.pause = _rng.randf_range(1.2, 2.6); g.alerte = 0; g.traverse = false; _pietons.erase(g); _tombes.append(g); renverses += 1
	voiture.velocity *= 0.90; voiture.touche(clampf(vit * 0.25, 1.0, 4.9), Vector3(p.x, 1.0, p.y)); cri.emit(Vector3(p.x, 1.4, p.y))

var renverses := 0

## Distance libre devant la voiture du joueur (autres véhicules et piétons), pour l'aide au freinage.
func libre() -> float:
	var o := voiture.global_position; var j := Vector2(o.x, o.z); var av := Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z); var dr := Vector2(-av.y, av.x); var m := 99.0; var demi: float = voiture.fiche.boite[4]
	for v in _autos: var r := v.pos - j; var f := r.dot(av); if f > 0 and f < 45 and absf(r.dot(dr)) < 1.5 + v.demi * absf(v.dir.dot(dr)): m = minf(m, f - demi - (v.demi if absf(v.dir.dot(av)) > 0.5 else 1.0) + maxf(0, v.dir.dot(av)) * v.v * 0.8)
	return m

## Le klaxon fait s'écarter ceux qui sont devant.
func avertir() -> void:
	var o := voiture.global_position; var av := -voiture.global_basis.z
	for g in _gens: var r := Vector3(g.pos.x - o.x, 0, g.pos.y - o.z); var f := r.dot(av); if g.etat == 0 and f > 0 and f < 26 and absf(r.dot(voiture.global_basis.x)) < 3.0: g.alerte = 0.7

# ------------------------------------------------------------------ objets : ils tombent quand on les touche, puis reviennent quand on est loin
func _objets_(dt: float) -> void:
	var o := voiture.global_position; var inv := voiture.global_transform.affine_inverse(); var b: Array = voiture.fiche.boite; var v := voiture.velocity
	if v.length() > 1.0:
		var pr := []; var kc := Vector2i(int(floor(o.x / 8.0)), int(floor(o.z / 8.0)))
		for ix in 3:
			for iz in 3: pr.append_array(_grille.get(kc + Vector2i(ix - 1, iz - 1), []))
		for x: Array in pr:
			if not x[4]: continue
			var l: Vector3 = inv * (x[2] as Vector3); if absf(l.x) > float(b[3]) + 0.35 or l.z < -float(b[4]) - 0.5 or l.z > -float(b[1]) + 0.5 or l.y < -1.2: continue
			x[4] = false; var mm: MultiMesh = _obj[x[0]]; var t := Transform3D(Basis(Vector3.UP, x[3]), x[2]); if x[1] >= 0: mm.set_instance_transform(x[1], Transform3D(Basis().scaled(Vector3.ONE * 0.001), Vector3(0, -20, 0)))
			if _chutes.size() >= 26: _ranger_objet(_chutes.pop_front())
			var gros: bool = x[0].begins_with("parasol"); var c := RigidBody3D.new(); c.collision_layer = 8; c.collision_mask = 11; c.mass = 9.0 if gros else 4.0; var e: Array = quartier.fiches[x[0]]; var s := CollisionShape3D.new(); var f := BoxShape3D.new(); f.size = Vector3(e[2] - e[0], e[4], e[3] - e[1]) * (Vector3(0.7, 0.9, 0.7) if gros else Vector3.ONE * 0.9); s.shape = f; s.position.y = e[4] / 2.0; c.add_child(s); var mi := MeshInstance3D.new(); mi.mesh = mm.mesh; mi.layers = 2; c.add_child(mi); c.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM; c.center_of_mass = Vector3(0, e[4] * 0.45, 0); add_child(c); c.global_transform = t.translated(Vector3.UP * 0.05); c.reset_physics_interpolation()
			var k := (0.55 if gros else 0.85); c.linear_velocity = v * k + Vector3(_rng.randf_range(-1.5, 1.5), minf(v.length() * 0.16, 4.5) + 0.8, _rng.randf_range(-1.5, 1.5)); c.angular_velocity = Vector3(_rng.randf_range(-6, 6), _rng.randf_range(-3, 3), _rng.randf_range(-6, 6)); _chutes.append([c, x, 0.0]); voiture.velocity *= 0.965 if gros else 0.988; voiture.touche(clampf(v.length() * 0.35, 1, 9), to_global(x[2]) + Vector3.UP * 0.5)
	for q: Array in _chutes.duplicate():
		q[2] += dt; if q[2] > 6 and (q[1][2] as Vector3).distance_to(o) > 140 or q[2] > 90: _chutes.erase(q); _ranger_objet(q)

func _ranger_objet(q: Array) -> void: q[0].queue_free(); var x: Array = q[1]; x[4] = true; if x[1] >= 0: _obj[x[0]].set_instance_transform(x[1], Transform3D(Basis(Vector3.UP, x[3]), x[2]))

func _physics_process(dt: float) -> void: _poser_objets(Vector2(voiture.global_position.x, voiture.global_position.z)); _objets_(dt)
func _process(dt: float) -> void:
	dt = minf(dt, 0.05); _t += dt; Matieres.shader("bati").set_shader_parameter("feux", 0.0 if vert(0) else 1.0 if vert(1) else 2.0 if fmod(_t, CYCLE) < 8.6 else 3.0); var neuf := false
	for _i in (12 if _t < 1.0 else 1): # la rue se remplit petit à petit
		if _autos.size() < auto_max:
			var v := Vehicule.new(); var r := _rng.randi() % 103
			for m: String in VEHICULES: r -= VEHICULES[m][0]; if r < 0: v.modele = m; break
			if v.modele == "": v.modele = "v_zem"
			v.demi = VEHICULES[v.modele][1]; v.teinte = Color(PEINTURES[_rng.randi() % PEINTURES.size()]).srgb_to_linear(); v.teinte.a = 0.0; v.teinte.a = _rng.randf() * 0.99
			if _naitre(v, 28.0 if _t < 1.0 else 110.0, 220.0): _autos.append(v); neuf = true
		if _gens.size() < gens_max:
			var g := Passant.new(); g.modele = GENS[_rng.randi() % GENS.size()]; g.graine = _rng.randf(); g.phase = _rng.randf(); g.teint = _rng.randf(); g.allure = _rng.randf_range(0.8, 1.15); _placer(g, 8.0 if _t < 1.5 else 75.0); if g.troncon >= 0: _gens.append(g); neuf = true
	if neuf: _ranger()
	_rouler(dt); _marcher(dt)
