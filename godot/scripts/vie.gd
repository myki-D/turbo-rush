class_name Vie extends Node3D
## La vie de la rue autour du joueur : circulation, passants, objets à renverser.
## Tout est dessiné par paquets ; seuls les véhicules proches ont un corps physique.
signal klaxon(ou: Vector3, genre: String)
const VEHICULES := {"v_berline": [20, 2.2], "v_taxi": [14, 2.2], "v_break": [12, 2.2], "v_minibus": [8, 2.6], "v_bus": [3, 6.0], "v_camion": [4, 4.4], "v_zem": [48, 1.1], "v_zem2": [20, 1.1], "v_zem3": [16, 1.1]} # fréquence, demi-longueur
const PEINTURES := ["#d9dadb", "#8d9499", "#2f4a52", "#1d2023", "#b3262a", "#24477a", "#e9e6dc", "#5b6b4a", "#a8a08c"]
const VITESSE := [15.0, 11.5, 7.5, 5.0]
const MAXI := 16.6 # 60 km/h : personne ne va plus vite, sauf le joueur
const VOIES := [[4.4, 10.0], [3.9], [2.7], [2.1]]
const GENS := ["homme", "homme", "chemise", "chemise", "costaud", "costaud", "gaillard", "rond", "femme", "femme", "tresses", "vendeuse", "boubou", "ecolier"]
const FEMMES := ["femme", "tresses", "vendeuse"]
const PAROLES := ["Hé ! Tu klaxonnes qui ?", "Espèce d'âne !", "Chauffard !", "Tu es fou ou quoi ?", "Va apprendre à conduire !", "La route est à ton père ?", "Imbécile !", "Doucement là !", "Tu as acheté ton permis ?", "Vaurien !"]
const MENACES := ["Descends si tu es garçon !", "Je vais t'apprendre !", "Sors de là !", "Ouvre cette porte !", "Tu vas voir aujourd'hui !"]
## Coups : [durée, moment de l'impact, dégâts, portée, réaction de celui qui le reçoit]
const COUPS := {"gauche": [0.38, 0.36, 9.0, 1.75, "touche"], "droit": [0.46, 0.40, 13.0, 1.8, "touche_g"], "crochet": [0.50, 0.44, 16.0, 1.6, "touche_d"], "uppercut": [0.58, 0.47, 21.0, 1.55, "touche"], "pied": [0.64, 0.43, 19.0, 2.0, "touche_c"], "circulaire": [0.74, 0.45, 25.0, 2.0, "touche_g"], "genou": [0.56, 0.47, 18.0, 1.3, "touche_c"]}
const TOUCHES := ["touche", "touche_g", "touche_d", "touche_c", "pare"]
## Durée d'un cycle, en secondes, pour les gestes qui n'avancent pas.
const DUREES := {"repos": 4.4, "repos_bras": 5.0, "repos_hanche": 5.2, "telephone": 4.2, "ecran": 3.6, "parle": 3.4, "explique": 3.6, "garde": 1.15, "garde_pas": 0.58, "fache": 1.35, "insulte": 1.6, "porte": 0.85, "vol": 0.8, "tableau": 4.0, "caisse": 3.2, "applaudit": 0.42, "encourage": 0.95, "salue": 1.3, "boit": 5.5, "danse_1": 2.0, "danse_2": 2.0, "danse_3": 2.0, "danse_4": 2.7, "assis": 5.0, "assis_parle": 3.6, "assis_mange": 3.3, "assis_boit": 5.8, "assis_tape": 1.5, "assis_ecrit": 3.0, "assis_main": 2.0, "assis_rit": 2.3, "assis_applaudit": 0.45, "parade": 1.2, "tapis": 0.68, "velo": 0.9, "banc": 2.6, "curl": 2.8, "squat": 3.0, "boxe": 1.1, "couche": 4.5, "nage": 1.9, "crawl": 1.35, "flotte": 2.2}
const CYCLE := 17.0 # durée d'un tour complet des feux

class Vehicule:
	var modele := ""; var rang := 0; var demi := 2.2; var teinte := Color.WHITE
	var pts := PackedVector2Array(); var vits := PackedFloat32Array(); var i := 0; var pos := Vector2.ZERO; var dir := Vector2.UP; var cap := 0.0; var v := 0.0
	var troncon := 0; var fin := 0; var voie := 0; var attente := 0.0; var bloc := 0.0; var force := 0.0; var arret := 0.0; var recul := Vector2.ZERO; var tour := 0.0; var haltes: Array = []; var but := 9.0; var n := 0; var corps: AnimatableBody3D
	var elan := Vector2.ZERO; var vrille := 0.0; var couche := 0.0; var a_terre := 0.0; var coque := -1 # choc : glissade, rotation, moto couchée (sens de la chute), carrosserie abîmée
class Passant:
	var dedans := false; var modele := ""; var troncon := -1; var seg := 0; var sens := 1; var cote := 1.0; var pos := Vector2.ZERO; var ecart := Vector2.ZERO; var cap := 0.0; var allure := 1.0; var graine := 0.0; var teint := 0.5; var ancre := false; var pause := 0.0; var large := 0.0
	var phase := 0.0; var anim := "marche"; var etat := 0; var t := 0.0; var y := 0.95; var vy := 0.0; var v := Vector2.ZERO; var bascule := 0.0; var tours := 0.0; var alerte := 0.0; var traverse := false
	var humeur := 0; var colere := 0.0; var pv := 100.0; var acte := ""; var acte_t := 0.0; var acte_d := 1.0; var porte := false; var repli := 0.0; var geste := "fache"; var fuite := 0.0 # humeur : 0 calme, 1 peureux, 2 râleur, 3 bagarreur
	var derniere := ""; var rang_l := 0.0; var rang_f := 0.0; var fondu := 0.0
	var duree_f := 0.2; var place := Transform3D(); var va := 0.0; var gel := 0.0; var chute := false; var lent := 0.0; var dpos := Vector2.INF; var dcap := 0.0; var vu := 0.0; var pli := Vector2.ZERO; var tenue := "repos"; var tenue_t := 0.0; var tourne := 1.0  # allure lissée, arrêt bref à l'impact, chute, inclinaison du corps, attitude au repos, sens du pas chassé
	# état : 0 marche, 1 projeté, 2 à terre, 3 se relève, 4 proteste, 5 vient vers la voiture ou le joueur, 6 secoue la portière, 7 se bat

var detail := 420.0 # carré de la distance où les passants sont complets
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
signal cri(ou: Vector3, genre: String)
signal parole(g: Passant, texte: String)
signal portiere(cote: float) # un passant en colère a ouvert la porte
var vivants: Vivants
var joueur: Pieton # le joueur quand il est à pied
var bagarre := true
var _bas: Array = []
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	_rng.seed = 11; quartier.noeuds.map(func(_n: Array) -> void: _sortants.append([]))
	for k in quartier.troncons.size(): var t: Dictionary = quartier.troncons[k]; _sortants[t.a].append([k, 1]); _sortants[t.b].append([k, -1])
	for m: String in VEHICULES: _mm[m] = _paquet(Matieres.maille(m), 40)
	for i in 6: var mi := MeshInstance3D.new(); var mat := Matieres.coque(); mi.material_override = mat; mi.mesh = Matieres.maille("v_berline"); mi.layers = 2; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; mi.visible = false; add_child(mi); _coques.append([mi, mat, null, [], [], 0])
	var co := Corps.tous()
	for m: String in co: _gm[m] = [_paquet(co[m][0], 64), _paquet(co[m][1], 84, false), co[m][2]]; _nb[m] = [0, 0]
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
	while _autos.size() > a: var v: Vehicule = _autos.pop_back(); _remettre(v); if v.corps: v.corps.queue_free()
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
	for p in l: v.pts.append(p); v.vits.append(minf(MAXI, VITESSE[t.t] * (0.85 + 0.3 * v.teinte.a) * (1.12 if v.demi < 1.5 else 1.0)))
	v.troncon = q[0]; v.fin = t.b if q[1] > 0 else t.a

func a_pied() -> bool: return joueur != null and joueur.actif
## Là où se trouve le joueur, au volant ou à pied : la rue vit autour de lui.
var jeu_: Node3D
func foyer() -> Vector2: var o: Vector3 = jeu_.foyer() if jeu_ else joueur.global_position if a_pied() else voiture.global_position; return Vector2(o.x, o.z)
static func famille(v: Vehicule) -> String: return "moto" if v.demi < 1.5 else "camion" if v.demi > 4 else "taxi"

func _naitre(v: Vehicule, mini_: float, maxi_: float) -> bool: # pose un véhicule sur une rue, ni trop près ni trop loin du joueur
	var j := foyer(); var av := Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z)
	var pr := quartier.proches(j); if pr.is_empty(): return false
	for _e in 24:
		var k: int = pr[_rng.randi() % pr.size()]; var t: Dictionary = quartier.troncons[k]; if t.t > 1 and _rng.randf() < 0.55 or (v.demi > 4 and t.t > 1): continue
		var s := 1 if _rng.randf() < 0.5 else -1; var voie := _rng.randi() % 2; var l := _ligne(k, s, voie); var i := _rng.randi() % maxi(1, l.size() - 1); var d := l[i].distance_to(j)
		if d < mini_ or d > maxi_ or (d < 120 and mini_ > 40 and av.dot((l[i] - j) / d) > 0.5): continue
		if _autos.any(func(o: Vehicule) -> bool: return o != v and o.pos.distance_to(l[i]) < 12 + o.demi + v.demi): continue
		v.pts = l.slice(i); if v.pts.size() < 2: continue
		v.vits = PackedFloat32Array(); v.vits.resize(v.pts.size()); v.vits.fill(minf(MAXI, VITESSE[t.t] * (0.85 + 0.3 * v.teinte.a))); v.i = 0; v.pos = v.pts[0]; v.dir = (v.pts[1] - v.pts[0]).normalized(); v.cap = atan2(-v.dir.x, -v.dir.y); v.v = VITESSE[t.t] * 0.7; v.troncon = k; v.voie = voie; v.fin = t.b if s > 0 else t.a; _remettre(v); v.arret = 0; v.attente = 0; v.haltes.clear(); _suite(v); return true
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
	var j := Vector2(voiture.global_position.x, voiture.global_position.z); var jv := Vector2(voiture.velocity.x, voiture.velocity.z); var fo := foyer(); var pied := a_pied()
	for v in _autos:
		if v.pos.distance_squared_to(fo) > 62500: _naitre(v, 110, 235)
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
		if pied: rj = fo - v.pos; fj = rj.dot(v.dir); if fj > 0 and fj < 7 + v.demi + v.v * 1.3 and absf(rj.dot(Vector2(-v.dir.y, v.dir.x))) < 2.1: but = minf(but, maxf(0, (fj - v.demi - 2.2) * 0.9))
		var ecart_cap := absf(angle_difference(v.cap, atan2(-v.dir.x, -v.dir.y))); if ecart_cap > 0.6: but = minf(but, 2.4) # après un choc, il se remet en ligne au pas
		if v.arret > 0: but = 0
		if v.elan != Vector2.ZERO or v.vrille != 0.0: _dessiner_auto(v, 0.0, fo); continue # il glisse : _glisser() s'en occupe
		v.v = move_toward(v.v, but, dt * (9.0 if but < v.v else 3.2)); v.attente = v.attente + dt if v.v < 0.4 and v.arret <= 0 else 0.0
		v.bloc = v.bloc + dt if v.v < 0.4 else maxf(0.0, v.bloc - dt * 4.0)
		if v.attente > 1.4 + (v.rang % 5) * 0.4: v.attente = 0; v.force = 2.5; if v.pos.distance_to(fo) < 45 and _rng.randf() < 0.5: klaxon.emit(Vector3(v.pos.x, 1, v.pos.y), famille(v))
		var a := v.v * dt
		while a > 0 and v.i < v.pts.size() - 1:
			var r := v.pts[v.i + 1] - v.pos; var l := r.length()
			if l > a: v.pos += r / l * a; v.dir = v.dir.lerp(r / l, minf(1, dt * 9)).normalized(); a = 0
			else: v.pos = v.pts[v.i + 1]; v.i += 1; a -= l
		if v.i > 24: v.pts = v.pts.slice(v.i); v.vits = v.vits.slice(v.i); v.i = 0
		if v.pts.size() - v.i < 5: _suite(v)
		var da := angle_difference(v.cap, atan2(-v.dir.x, -v.dir.y)); var pas := dt * v.v * 0.5; v.cap = wrapf(v.cap + clampf(da * minf(1, dt * 7), -pas, pas), -PI, PI); v.couche = move_toward(v.couche, 0.0, dt * 1.1) if v.arret < 1.0 else v.couche
		var pen := clampf(angle_difference(v.cap, atan2(-v.dir.x, -v.dir.y)) * 0.9, -0.35, 0.35) if v.demi < 1.5 else 0.0
		_dessiner_auto(v, pen, fo)

func _dessiner_auto(v: Vehicule, pen: float, fo: Vector2) -> void:
	var p := v.pos + v.recul; var ba := Basis(Vector3.UP, v.cap + v.tour); var pos := Vector3(p.x, 0, p.y)
	var x := Transform3D(ba * Basis(Vector3.BACK, pen + v.couche * 1.32), pos + ba.x * v.couche * -0.35 + Vector3.UP * absf(v.couche) * 0.16)
	if v.coque >= 0: _coques[v.coque][0].global_transform = x; x = CACHE
	_mm[v.modele].set_instance_transform(v.rang, x)
	var pres := p.distance_squared_to(fo) < 4900
	if pres and v.corps == null:
		v.corps = AnimatableBody3D.new(); v.corps.sync_to_physics = false; v.corps.collision_layer = 2; v.corps.collision_mask = 0; v.corps.set_meta("vehicule", v); var s := CollisionShape3D.new(); var b := BoxShape3D.new(); var w := 0.75 if v.demi < 1.5 else 2.5 if v.demi > 4 else 1.7; b.size = Vector3(w, 1.6, v.demi * 1.95); s.shape = b; s.position.y = 0.95; v.corps.add_child(s); v.corps.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(v.corps)
	if v.corps: v.corps.global_transform = Transform3D(ba, pos)

# ------------------------------------------------------------------ chocs : les deux véhicules se poussent selon leur poids, glissent, tournent et s'abîment
const CACHE := Transform3D(Vector3(0.001, 0, 0), Vector3(0, 0.001, 0), Vector3(0, 0, 0.001), Vector3(0, -20, 0))
var _coques: Array = [] # [nœud, matière, véhicule, bosses, sens, ancienneté]
var _ordre := 0
func echauffer(oui: bool) -> void: var n: MeshInstance3D = _coques[0][0]; n.visible = oui; n.global_transform = Transform3D(Basis.from_scale(Vector3.ONE * 0.02), voiture.global_position + Vector3.UP) # préparée pendant le chargement
var choc_f := 0.0 # violence du dernier choc ressentie par le joueur
static func masse(v: Vehicule) -> float: return 0.2 if v.demi < 1.5 else 5.0 if v.demi > 4 else 1.8 if v.modele == "v_minibus" else 1.0

## Le joueur touche un véhicule : rend la nouvelle vitesse de sa voiture.
func percuter(v: Vehicule, ou: Vector3, n: Vector3, avant: Vector3, m1: float) -> Vector3:
	choc_f = 0.0; var nn := Vector2(n.x, n.z).normalized(); var va := Vector2(avant.x, avant.z); var vb := v.elan + v.dir * v.v; var f := (vb - va).dot(nn)
	if f <= 0.02: return avant
	var m2 := masse(v); var c := Vector2(ou.x, ou.z); var r := (c - v.pos - v.recul).limit_length(v.demi) * 0.6; var k2 := (4.0 * v.demi * v.demi + 2.9) / 12.0; var rn := r.x * nn.y - r.y * nn.x
	var j := 1.22 * f / (1.0 / m1 + 1.0 / m2 + rn * rn / (m2 * k2)); var dv := j / m1; choc_f = maxf(dv * 1.25, f * 0.45)
	_lancer(v, vb - nn * j / m2, (r.x * nn.y - r.y * nn.x) * j / (m2 * k2), f, c, nn)
	var q := va + nn * dv; return Vector3(q.x, avant.y, q.y)

## Un véhicule reçoit un coup au point c : il part avec cette vitesse et cette rotation.
func _lancer(v: Vehicule, vit: Vector2, tourne: float, f: float, c: Vector2, n: Vector2) -> void:
	if f > 1.0 and v.arret < 1.0: klaxon.emit(Vector3(v.pos.x, 1, v.pos.y), famille(v))
	v.elan = vit.limit_length(38.0); v.v = 0.0; v.vrille = clampf(v.vrille + tourne, -5.0, 5.0); v.arret = maxf(v.arret, 2.6 + minf(f, 12.0) * 0.12)
	if v.demi < 1.5:
		if f > 2.0 and v.a_terre == 0.0: v.a_terre = 1.0 if n.dot(Vector2(cos(v.cap), -sin(v.cap))) > 0 else -1.0
		if v.a_terre != 0.0: v.arret = maxf(v.arret, 4.5)
	elif f > 2.5: _abimer(v, c, n, f)

## La carrosserie garde la trace du choc. Six véhicules abîmés à la fois autour du joueur ; le plus ancien cède sa place.
func _abimer(v: Vehicule, c: Vector2, n: Vector2, f: float) -> void:
	if not voiture.casse: return
	if v.coque < 0:
		var i := 0
		for a in _coques.size():
			if _coques[a][2] == null: i = a; break
			if _coques[a][5] < _coques[i][5]: i = a
		_rendre(_coques[i]); _ordre += 1; _coques[i][5] = _ordre
		var e: Array = _coques[i]; e[2] = v; e[3] = []; e[4] = []; v.coque = i; e[0].mesh = Matieres.maille(v.modele); e[0].visible = true; e[1].set_shader_parameter("peint", v.teinte)
	var e: Array = _coques[v.coque]; var a := v.cap + v.tour; var d := c - v.pos - v.recul; var ou := Vector3(d.x * cos(a) - d.y * sin(a), _rng.randf_range(0.5, 0.85), d.x * sin(a) + d.y * cos(a)); var se := Vector3(-(n.x * cos(a) - n.y * sin(a)), -0.12, -(n.x * sin(a) + n.y * cos(a)))
	var w := clampf((f - 1.0) * 0.022, 0.05, 0.30); var i := 0; while i < e[3].size() and Vector3(e[3][i].x, e[3][i].y, e[3][i].z).distance_to(ou) > 0.6: i += 1
	if i < e[3].size(): e[3][i].w = minf(0.36, e[3][i].w + w * 0.6)
	else:
		if i >= 6: e[3].pop_front(); e[4].pop_front()
		e[3].append(Vector4(ou.x, ou.y, ou.z, w)); e[4].append(se)
	var b: Array = e[3].duplicate(); var s: Array = e[4].duplicate(); while b.size() < 6: b.append(Vector4.ZERO); s.append(Vector3.ZERO)
	e[1].set_shader_parameter("bosses", b); e[1].set_shader_parameter("axes", s); e[1].set_shader_parameter("nb_bosses", e[3].size())
func _rendre(e: Array) -> void:
	if e[2] != null: e[2].coque = -1
	e[2] = null; e[0].visible = false
func _remettre(v: Vehicule) -> void:
	v.elan = Vector2.ZERO; v.vrille = 0.0; v.couche = 0.0; v.a_terre = 0.0; v.recul = Vector2.ZERO; v.tour = 0.0; if v.coque >= 0: _rendre(_coques[v.coque])
func reparer() -> void: for v in _autos: if v.coque >= 0: _rendre(_coques[v.coque])

func _glisser(dt: float) -> void:
	for v in _autos:
		if v.a_terre != 0.0: v.couche = move_toward(v.couche, v.a_terre, dt * 3.4); if v.arret < 1.0: v.a_terre = 0.0
		if v.elan == Vector2.ZERO and v.vrille == 0.0: continue
		var cap := v.cap + v.tour; var ax := Vector2(-sin(cap), -cos(cap)); var la := Vector2(-ax.y, ax.x); var fr := Vector2(4.2, 7.8) if v.a_terre == 0.0 else Vector2(6.0, 6.0) # les pneus retiennent surtout de côté
		v.elan = ax * move_toward(v.elan.dot(ax), 0.0, dt * fr.x) + la * move_toward(v.elan.dot(la), 0.0, dt * fr.y); v.vrille = move_toward(v.vrille * exp(-dt * 1.3), 0.0, dt * 1.6); var l := v.elan.length(); var p := v.pos + v.recul
		if l > 0.4:
			var u := v.elan / l; var bord := absf(u.dot(ax)) * v.demi + absf(u.dot(la)) * 0.9; var ex: Array[RID] = [voiture.get_rid()]; if v.corps: ex.append(v.corps.get_rid())
			var ray := PhysicsRayQueryParameters3D.create(Vector3(p.x, 0.7, p.y), Vector3(p.x + u.x * (bord + l * dt + 0.15), 0.7, p.y + u.y * (bord + l * dt + 0.15)), 2, ex); ray.hit_from_inside = false; var t := get_world_3d().direct_space_state.intersect_ray(ray)
			if t:
				var nn := Vector2(t.normal.x, t.normal.z).normalized(); var c := Vector2(t.position.x, t.position.z)
				if t.collider and t.collider.has_meta("vehicule"): # carambolage : il pousse le suivant
					var o: Vehicule = t.collider.get_meta("vehicule"); var vo := o.elan + o.dir * o.v; var f := (v.elan - vo).dot(-nn)
					if f > 0.1: var m1 := masse(v); var m2 := masse(o); var j := 1.2 * f / (1.0 / m1 + 1.0 / m2); var r := (c - o.pos - o.recul) * 0.6; _lancer(o, vo - nn * j / m2, (r.x * nn.y - r.y * nn.x) * j / (m2 * 2.2), f, c, nn); v.elan += nn * j / m1; if f > 2.5 and v.demi > 1.5: _abimer(v, c, nn, f)
				else: # un mur ou un poteau
					var f := -v.elan.dot(nn); if f > 0: v.elan = (v.elan + nn * f * 1.25) * 0.7; v.vrille *= 0.5; if f > 2.5 and v.demi > 1.5: _abimer(v, c, nn, f)
		v.recul += v.elan * dt; v.tour += v.vrille * dt
		if v.elan.length() < 0.08 and absf(v.vrille) < 0.05: # arrêté : il repartira d'ici
			v.pos += v.recul; v.recul = Vector2.ZERO; v.cap = wrapf(v.cap + v.tour, -PI, PI); v.tour = 0.0; v.elan = Vector2.ZERO; v.vrille = 0.0
			while v.i < v.pts.size() - 3 and (v.pts[v.i + 1] - v.pos).dot(v.pts[v.i + 2] - v.pts[v.i + 1]) < 0.5: v.i += 1
		if v.corps: var q := v.pos + v.recul; v.corps.global_transform = Transform3D(Basis(Vector3.UP, v.cap + v.tour), Vector3(q.x, 0, q.y))

# ------------------------------------------------------------------ passants : trottoirs et étals. Ils s'écartent s'ils voient venir la voiture ; sinon ils tombent, puis se relèvent.
var _duo: Passant
var _tombes: Array[Passant] = []
var _pietons: Array[Passant] = [] # en train de traverser : les véhicules les laissent passer
func _placer(g: Passant, loin: float) -> void:
	var j := foyer(); g.ecart = Vector2.ZERO; g.ancre = false; g.pause = 0
	g.etat = 0; g.alerte = 0; g.colere = 0; g.pv = 130.0 if g.humeur == 3 else 80.0; g.acte = ""; g.fuite = 0; g.traverse = false; _pietons.erase(g); _tombes.erase(g)
	if g.modele in ["femme", "homme", "tresses"] and _rng.randf() < 0.45: # au bord d'un étal
		for _e in 14:
			if _etals_c.distance_to(j) > 40: _etals_c = j; _etals = quartier.objets.filter(func(x: Array) -> bool: return x[0].begins_with("parasol") and absf(x[1] - j.x) < 130 and absf(x[2] - j.y) < 130)
			if _etals.is_empty(): break
			var o: Array = _etals[_rng.randi() % _etals.size()]; var p := Vector2(o[1], o[2]); var d := p.distance_to(j)
			if d < loin or d > 130: continue
			var a: float = o[3] + (PI if _rng.randf() < 0.6 else 0.0) + _rng.randf_range(-0.5, 0.5); g.pos = p + Vector2(sin(a), cos(a)) * 1.25; if _gens.any(func(x: Passant) -> bool: return x != g and x.pos.distance_to(g.pos) < 0.8): continue
			g.cap = atan2((g.pos - p).x, (g.pos - p).y); g.ancre = true; g.troncon = 0; return
	if _duo and _duo != g and _duo.troncon >= 0 and not _duo.ancre and _duo.etat == 0 and _duo.pos.distance_to(j) > loin and _duo.pos.distance_to(j) < 140 and _rng.randf() < 0.7: # deux amis marchent côte à côte
		g.troncon = _duo.troncon; g.seg = _duo.seg; g.sens = _duo.sens; g.cote = _duo.cote; g.allure = _duo.allure; g.large = 0.62; g.pos = _bord(g, g.seg); _duo = null; return
	_duo = g
	var pr := quartier.proches(j)
	for _e in (40 if pr.size() else 0):
		var k: int = pr[_rng.randi() % pr.size()]; var t: Dictionary = quartier.troncons[k]; var i: int = _rng.randi() % (t.p.size() - 1); var d: float = t.p[i].distance_to(j); if d < loin or d > 140 or _coin(t, i): continue
		g.troncon = k; g.seg = i; g.sens = 1 if _rng.randf() < 0.5 else -1; g.cote = 1.0 if _rng.randf() < 0.5 else -1.0; g.large = _rng.randf_range(-0.07, 0.07); g.pos = _bord(g, i); return
	g.troncon = -1

## Trop près d'un carrefour : le trottoir s'arrête là, on fait demi-tour ou on traverse.
func _coin(t: Dictionary, i: int) -> bool:
	for c: int in [t.a, t.b]: var n: Array = quartier.noeuds[c]; if t.p[i].distance_to(Vector2(n[0], n[1])) < (n[2] + 15.0 if n[2] > 0 else 12.0): return true
	return false
## Deux files bien droites sur le trottoir : on marche à gauche ou à droite selon son sens, sans se gêner.
static func voie(g: Passant) -> float: return 1.05 + g.large if g.sens * g.cote > 0 else 2.45 - g.large
func _bord(g: Passant, i: int) -> Vector2:
	var t: Dictionary = quartier.troncons[g.troncon]; var p: PackedVector2Array = t.p; var d := (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]).normalized(); return p[i] + Vector2(-d.y, d.x) * g.cote * (t.l + voie(g))

func _marcher(dt: float) -> void:
	var o := voiture.global_position; var j := Vector2(o.x, o.z); var jv := Vector2(voiture.velocity.x, voiture.velocity.z); var vit := jv.length(); var nez := Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z); var av := jv / vit if vit > 1.5 else nez; var dr := Vector2(-av.y, av.x); var flanc := Vector2(-nez.y, nez.x); var bte: Array = voiture.fiche.boite; var demi := maxf(float(bte[4]), -float(bte[1])); var large: float = voiture.fiche.get("demi_l", 0.93) + 0.28
	var cam := get_viewport().get_camera_3d(); _oeil = Vector2(cam.global_position.x, cam.global_position.z) if cam else j; _regard = Vector2(-cam.global_basis.z.x, -cam.global_basis.z.z) if cam else nez; var fo := foyer(); var pied := a_pied(); _fache_n = 0; _tour_t -= dt
	for m: String in _nb: _nb[m][0] = 0; _nb[m][1] = 0
	for g in _gens:
		if g.etat > 4: _fache_n += 1
		if g.troncon < 0 or g.pos.distance_squared_to(fo) > 24000: _placer(g, 75.0); if g.troncon < 0: continue
		var al := 0.0; var anim := "repos"; var cad := 1.0; var cap := g.cap; g.t += dt; var p := g.pos + g.ecart; var r2 := p - j; var d2 := r2.length_squared(); g.colere = maxf(0.0, g.colere - dt * 0.10); g.fuite = maxf(0.0, g.fuite - dt)
		if g.etat == 0:
			if not g.ancre:
				g.pause -= dt
				if g.pause < -14 and _rng.randf() < dt * 0.05: g.pause = _rng.randf_range(2, 6)
				if g.pause <= 0 and g.alerte <= 0:
					var tr: Dictionary = quartier.troncons[g.troncon]; var k := g.seg + g.sens
					if k < 1 or k >= tr.p.size() - 1 or _coin(tr, k):
						g.sens = -g.sens; k = clampi(g.seg + g.sens, 0, tr.p.size() - 1); if _coin(tr, k): k = g.seg
						if not g.traverse and tr.t < 4 and _rng.randf() < 0.5: g.cote = -g.cote; g.traverse = true; _pietons.append(g) # sur le passage piéton
					var r := _bord(g, k) - g.pos; var l := r.length(); al = move_toward(g.va, g.allure * (2.5 if g.fuite > 0 else 1.0), dt * 2.2); g.va = al; anim = "course" if g.fuite > 0 else "marche"; cad = g.allure
					if l < 0.5:
						g.seg = k; if g.traverse: g.traverse = false; _pietons.erase(g)
						elif tr.t > 0 and tr.t < 4 and tr.l < 9 and _rng.randf() < 0.045: g.cote = -g.cote; g.traverse = true; _pietons.append(g)
					else: g.pos += r / l * minf(l, al * 1.35 * dt); g.cap = lerp_angle(g.cap, atan2(-r.x, -r.y), minf(1, dt * 4.5)); cap = g.cap
				elif g.alerte <= 0: g.va = 0.0
			if anim == "repos": anim = _tenue(g, dt)
			if d2 < 1600.0:
				var f := r2.dot(av); var lat := r2.dot(dr); var lx := r2.dot(flanc); var lz := r2.dot(nez)
				# il voit la voiture venir et court sur le côté
				if vit > 2.5 and f > -1.0 and f < 3.5 + vit * (1.0 if g.modele != "ecolier" else 1.6) and absf(lat) < large + 0.9: g.alerte = 0.45
				if g.alerte > 0:
					g.alerte -= dt; var s := signf(lat) if absf(lat) > 0.12 else g.cote; g.ecart += dr * s * 3.3 * dt; anim = "course"; cad = 1.15; cap = atan2(-dr.x * s, -dr.y * s); g.cap = lerp_angle(g.cap, cap, minf(1, dt * 12)); cap = g.cap
				elif g.ecart.length() > 0.02 and (absf(f) > 7 or vit < 1.0 or absf(lat) > 4): g.ecart = g.ecart.move_toward(Vector2.ZERO, dt * 1.2); anim = "marche"
				if absf(lx) < large and absf(lz) < demi + 0.25: # contact ; un enfant est toujours écarté à temps
					if vit > 3.2 and g.modele != "ecolier": _projeter(g, p, jv, lx, lz, demi)
					else: g.ecart += (flanc * signf(lx) if absf(lz) < demi - 0.2 else nez * signf(lz)) * maxf(2.4, vit * 1.3) * dt; anim = "marche"
		elif g.etat >= 5: # colère : il court vers la portière, la secoue, puis se bat à mains nues
			var ici := _agir(g, dt, vit, j, nez, flanc, demi, pied, fo); anim = ici[0]; cad = ici[1]; cap = g.cap
			if g.etat >= 5 and vit > 3.2 and absf(r2.dot(flanc)) < large and absf(r2.dot(nez)) < demi + 0.25: _projeter(g, p, jv, r2.dot(flanc), r2.dot(nez), demi)
		if g.etat == 1 and g.chute: # K.-O. : il titube, tombe assis puis s'étale
			g.pos += g.v * dt; g.v *= exp(-dt * 3.2); if g.t > 1.15: g.etat = 2; g.t = 0.0; g.chute = false
		elif g.etat == 1: # en l'air, puis il glisse un peu au sol
			g.vy -= 15.0 * dt; g.y += g.vy * dt; g.pos += g.v * dt; g.bascule = move_toward(g.bascule, PI / 2 + g.tours * TAU, dt * (4.0 + g.tours * 9.0)); anim = "vol"; cad = 1.3
			if g.y < 0.16: g.y = 0.16; g.v *= exp(-dt * 6.0); g.vy = absf(g.vy) * 0.22 if g.vy < -2.0 else 0.0; if g.v.length() < 0.6 and absf(wrapf(g.bascule - PI / 2, -PI, PI)) < 0.1: g.etat = 2; g.t = 0.0
		if g.etat == 2 and g.t > g.pause: g.etat = 3; g.t = 0.0
		if g.etat == 3 and g.t > LEVER: _relever(g, d2)
		if g.etat == 4: anim = g.geste; var vers := r2 if not pied else p - fo; cap = lerp_angle(g.cap, atan2(vers.x, vers.y), minf(1, dt * 5)); g.cap = cap; if g.t > 3.2: g.etat = 0; g.pause = 0; _tombes.erase(g)
		_dessiner(g, g.pos + g.ecart, cap, anim, cad, dt)
	if pied: var g := joueur.corps; g.t += dt; var lisse := joueur.get_global_transform_interpolated().origin; _dessiner(g, Vector2(lisse.x, lisse.z), g.cap, joueur.anim, joueur.cadence, dt, lisse.y - 0.02); joueur.tenir(dt)
	if vivants: vivants.dessiner(dt)
	for m: String in _nb:
		for i in 2: _compter(_gm[m][i], _nb[m][i])
var _oeil := Vector2.ZERO
var _regard := Vector2.UP
var _fache_n := 0 # combien sont en colère en même temps
var _tour_t := 0.0 # un seul frappe à la fois

## Dessin : derrière la caméra et loin, rien ; près, le corps détaillé. Les gestes s'enchaînent en fondu, le pas suit la distance parcourue et le corps se penche dans les virages.
func _dessiner(g: Passant, p: Vector2, cap: float, anim: String, cad: float, dt: float, y := 0.0) -> void:
	var rc := p - _oeil; var fc := rc.dot(_regard); var dc := rc.length_squared()
	if g.gel > 0: g.gel -= dt
	elif g.acte != "": g.acte_t += dt; if g.acte_t >= g.acte_d: g.acte = ""
	var pas := 0.0; if g.dpos.x < INF: pas = p.distance_to(g.dpos); if pas > 1.0: pas = 0.0
	g.dpos = p
	if fc < -14.0 or fc < -3.0 and dc > 900.0: return
	var vi := lerpf(g.vu, pas / maxf(dt, 0.001), 1.0 - exp(-dt * 9.0))
	if dc < 1600.0: var vir := wrapf(cap - g.dcap, -PI, PI) / maxf(dt, 0.001); g.pli = g.pli.lerp(Vector2(clampf(-(vi - g.vu) / maxf(dt, 0.001) * 0.022, -0.13, 0.11), clampf(vir * vi * 0.014, -0.17, 0.17)), 1.0 - exp(-dt * 7.0))
	g.vu = vi; g.dcap = cap
	if g.acte != "" and g.etat != 1 and g.etat != 2 and g.etat != 3: anim = g.acte
	else: anim = pas_de(g, anim, vi)
	if g.etat == 1 and g.chute: anim = "chute"
	elif g.etat == 2 or g.etat == 3: anim = "leve"
	var an: Array = Corps.anim[anim]; var l0: float = an[0]; var ln: float = an[1]; var x := 0.0; var fixe := true; var fl: Dictionary = Corps.foulee[g.modele]
	if g.etat == 2: x = 0.0
	elif g.etat == 3: x = minf(g.t / LEVER, 1.0) * (ln - 1.05)
	elif anim == "chute": x = minf(g.t / 1.1, 1.0) * (ln - 1.05)
	elif anim == g.acte: x = clampf(g.acte_t / g.acte_d, 0.0, 1.0) * (ln - 1.05)
	elif fl.has(anim): g.phase = fposmod(g.phase + maxf(pas, dt * 0.25) / float(fl[anim]), 1.0); x = g.phase * ln; fixe = false
	else: g.phase = fposmod(g.phase + dt * cad / DUREES.get(anim, 2.0), 1.0); x = g.phase * ln; fixe = false
	var ia := int(x) % int(ln); var ib := mini(ia + 1, int(ln) - 1) if fixe else (ia + 1) % int(ln); var ra := l0 + ia; var rb := l0 + ib; var me := x - floorf(x)
	if anim != g.derniere: g.fondu = 0.10 if COUPS.has(anim) or anim in TOUCHES else 0.24; g.derniere = anim; g.rang_f = g.rang_l; g.duree_f = g.fondu
	if g.fondu > 0: g.fondu -= dt; rb = ra; ra = g.rang_f; me = smoothstep(0.0, 1.0, 1.0 - g.fondu / g.duree_f)
	g.rang_l = l0 + ia; var t: Transform3D
	if g.etat == 1 and not g.chute: t = Transform3D(Basis(Vector3.UP, g.cap) * Basis(Vector3.RIGHT, g.bascule), Vector3(p.x, y + g.y, p.y)) * Transform3D(Basis(), Vector3(0, -0.95, 0))
	else: t = Transform3D(Basis(Vector3.UP, cap) * Basis(Vector3.RIGHT, g.pli.x) * Basis(Vector3.BACK, g.pli.y), Vector3(p.x, y, p.y))
	g.place = t
	var niv := 0 if fc * fc + dc * 0.3 < (60.0 if g.dedans else detail) else 1; var nb: Array = _nb[g.modele]; var mm: MultiMesh = _gm[g.modele][niv]; var rg: int = nb[niv]; if rg >= mm.instance_count: return
	nb[niv] = rg + 1; mm.set_instance_transform(rg, t); mm.set_instance_custom_data(rg, Color(ra, rb, g.graine, floorf(g.teint * 9.0) + me * 0.97))

func acte(g: Passant, nom: String, duree: float) -> void: g.acte = nom; g.acte_t = 0.0; g.acte_d = duree
func _crier(g: Passant, menace := false) -> void:
	cri.emit(Vector3(g.pos.x, 1.5, g.pos.y), "f" if g.modele in FEMMES else "h"); var l := MENACES if menace else PAROLES; parole.emit(g, l[_rng.randi() % l.size()])
func _relever(g: Passant, d2: float) -> void:
	g.t = 0.0; g.pv = maxf(g.pv, 60.0); _tombes.erase(g)
	if g.fuite > 0: g.etat = 0; g.fuite = 9.0; g.humeur = 1; g.colere = 0; return # il a perdu : il s'en va
	if bagarre and g.humeur == 3 and d2 < 700 and _fache_n < 3: enrager(g); return
	g.etat = 4; g.geste = "fache" if _rng.randf() < 0.5 else "insulte"; if d2 < 900: _crier(g)
func enrager(g: Passant) -> void:
	g.pos += g.ecart; g.ecart = Vector2.ZERO; g.ancre = false; g.traverse = false; _pietons.erase(g); _tombes.erase(g); g.etat = 5; g.t = 0.0; g.porte = false; g.alerte = 0; g.repli = 0.0; _fache_n += 1; _crier(g, true)
func _calmer(g: Passant) -> void: # il renonce, lance une dernière insulte et repart
	g.etat = 4; g.t = 0.0; g.geste = "insulte"; g.colere = 0; _crier(g)

const LEVER := 2.3
## Attitude au repos : elle change de temps en temps (bras croisés, téléphone, discussion…).
func _tenue(g: Passant, dt: float) -> String:
	g.tenue_t -= dt
	if g.tenue_t <= 0: g.tenue_t = _rng.randf_range(7.0, 18.0); var h := _rng.randf(); g.tenue = ("repos" if h < 0.5 else "parle" if h < 0.8 else "repos_hanche") if g.modele == "ecolier" else ("parle" if h < 0.24 else "explique" if h < 0.34 else "repos_bras" if h < 0.50 else "telephone" if h < 0.62 else "ecran" if h < 0.76 else "repos_hanche" if h < 0.84 else "repos") if g.ancre else ("ecran" if h < 0.3 else "telephone" if h < 0.5 else "repos_hanche" if h < 0.65 else "repos")
	return g.tenue
## Le pas de chacun : chaloupé, souple, ou ordinaire.
func pas_de(g: Passant, anim: String, vit: float) -> String:
	if anim == "course": return "course" if vit > 4.2 else "trot"
	if anim != "marche": return anim
	if vit > 2.9: return "trot"
	return "marche_f" if g.modele in FEMMES else "marche_c" if g.modele in ["costaud", "gaillard"] and g.graine > 0.45 else "marche"

## Un passant en colère. Renvoie [geste, cadence].
func _agir(g: Passant, dt: float, vit: float, j: Vector2, nez: Vector2, flanc: Vector2, demi: float, pied: bool, fo: Vector2) -> Array:
	if g.acte in TOUCHES: return ["garde", 1.0]
	if pied: # face au joueur
		var r := fo - g.pos; var d := r.length(); var n := r / maxf(d, 0.01); g.cap = lerp_angle(g.cap, atan2(-n.x, -n.y), minf(1, dt * 9)); g.etat = 7
		if joueur.ko or d > 26.0: _calmer(g); return ["insulte", 1.0]
		var rang := 0; for o in _gens: if o != g and o.etat == 7: if o.pos.distance_squared_to(fo) < d * d: rang += 1; if o != g and o.etat == 7 and o.pos.distance_squared_to(g.pos) < 1.2: g.pos += (g.pos - o.pos).normalized() * dt * 1.4
		g.repli -= dt; g.lent -= dt; if g.lent <= 0: g.lent = _rng.randf_range(1.2, 3.0); g.tourne = -1.0 if _rng.randf() < 0.5 else 1.0
		if d > 5.0: g.pos += n * 4.6 * dt; return ["course", 1.0]
		if g.acte != "": # il se jette dans son coup
			if COUPS.has(g.acte) and g.acte_t < g.acte_d * 0.45 and d > 1.0 and g.gel <= 0: g.pos += n * minf(2.8 * dt, d - 1.0)
			return ["garde", 1.0]
		var loin := 1.22 if rang == 0 else 2.5; var cote := Vector2(-n.y, n.x) * g.tourne; var va := 0.0
		if d > loin + 0.25: g.pos += n * 1.7 * dt; va = 1.0
		elif d < loin - 0.3: g.pos -= n * 1.3 * dt; va = 1.0
		if g.repli > 0.3 or rang > 0: g.pos += cote * (0.55 if rang == 0 else 0.9) * dt; va = 1.0 # il tourne autour de toi en cherchant l'ouverture
		if g.repli <= 0 and _tour_t <= 0 and rang == 0 and d < 1.95:
			var h := _rng.randf(); var q := "genou" if d < 1.15 and h < 0.35 else "gauche" if h < 0.34 else "droit" if h < 0.58 else "crochet" if h < 0.74 else "pied" if h < 0.88 else "circulaire" if g.humeur == 3 else "uppercut"
			var c: Array = COUPS[q]; acte(g, q, float(c[0]) * 1.28); g.repli = 0.12 if g.derniere != "garde_pas" and _rng.randf() < 0.3 else _rng.randf_range(0.9, 2.0); _tour_t = float(c[0]) * 1.28 + 0.1; joueur.menace(g, float(c[1]) * g.acte_d, float(c[2]) * 0.6, c[4])
		return ["garde_pas" if va > 0 else "garde", 1.0]
	if vit > 6.5 or g.pos.distance_to(j) > 24.0 or g.t > 20.0: _calmer(g); return ["insulte", 1.0]
	var rel := g.pos - j; var s := signf(rel.dot(flanc)) if absf(rel.dot(flanc)) > 0.3 else 1.0; var bord: float = voiture.fiche.get("demi_l", 0.93) + 0.50; var but := j + flanc * s * bord + nez * (-voiture.siege().z + 0.15); var lz := rel.dot(nez)
	if absf(rel.dot(flanc)) < bord - 0.1: but = j + flanc * s * (bord + 0.3) + nez * (signf(lz) * (demi + 0.5) if absf(lz) > demi - 0.1 else lz) # il contourne la voiture
	var r3 := but - g.pos; var l := r3.length()
	if l > 0.35:
		if g.etat == 6: g.etat = 5
		g.pos += r3 / l * minf(l, 3.9 * dt); g.cap = lerp_angle(g.cap, atan2(-r3.x, -r3.y), minf(1, dt * 10)); g.porte = false; return ["course", 1.0]
	if g.etat != 6: g.etat = 6; g.t = 0.0; g.repli = 0.35
	g.cap = lerp_angle(g.cap, atan2(flanc.x * s, flanc.y * s), minf(1, dt * 10)); g.repli -= dt
	if g.repli <= 0: g.repli = 0.85; voiture.bousculer(s); if _rng.randf() < 0.4: _crier(g, true)
	if g.t > 3.0 and vit < 1.2: portiere.emit(s); g.etat = 7; g.repli = 1.2
	return ["porte", 1.0]

## Coup porté par le joueur : touche le plus proche devant lui, seulement parmi ceux qui l'agressent ou l'insultent. Renvoie 0 : dans le vide, 1 : touché, 2 : paré.
func coup(o: Vector2, dir: Vector2, nom: String) -> int:
	var c: Array = COUPS[nom]; var qui: Passant; var m: float = c[3]
	for g in _gens:
		if g.etat < 4 or g.modele == "ecolier": continue
		var r := g.pos - o; var d := r.length(); if d < m and r.dot(dir) > d * 0.35: m = d; qui = g
	if qui == null: return 0
	if qui.etat == 4: enrager(qui); qui.etat = 7
	var fort: float = c[2]; joueur.corps.gel = 0.05 if fort < 15.0 else 0.09; qui.gel = joueur.corps.gel
	if qui.acte == "" and qui.etat == 7 and _rng.randf() < (0.34 if qui.humeur == 3 else 0.16): acte(qui, "pare", 0.34); qui.pv -= fort * 0.2; qui.repli = 0.1; qui.pos += dir * 0.12; return 2 # il a vu venir le coup : il pare et réplique
	qui.pv -= fort; acte(qui, c[4], 0.40 if fort < 15.0 else 0.58); qui.repli = maxf(qui.repli, 0.5); qui.pos += dir * (0.10 + fort * 0.012); if _rng.randf() < 0.5: cri.emit(Vector3(qui.pos.x, 1.5, qui.pos.y), "mal")
	if qui.pv <= 0: assommer(qui, dir); qui.fuite = 30.0; parole.emit(qui, "Aïe… pardon !")
	return 1
func assommer(g: Passant, dir: Vector2) -> void:
	g.etat = 1; g.t = 0; g.acte = ""; g.chute = true; g.v = dir * 2.3; g.bascule = 0.0; g.tours = 0; g.cap = atan2(dir.x, dir.y); g.pause = _rng.randf_range(3.5, 5.5); if g not in _tombes and g != joueur.corps: _tombes.append(g)
func apaiser() -> void: for g in _gens: if g.etat >= 5: _calmer(g)
func proche_agresseur(d: float) -> Passant:
	var q: Passant; var fo := foyer()
	for g in _gens: if g.etat >= 4 and g.etat != 6 and g.modele != "ecolier": var e := g.pos.distance_to(fo); if e < d: d = e; q = g
	return q

## La voiture percute un passant : il bascule, retombe plus loin, reste à terre un instant, puis se relève et proteste.
func _projeter(g: Passant, p: Vector2, jv: Vector2, lx: float, lz: float, demi: float) -> void:
	var vit := jv.length(); g.etat = 1; g.chute = false; g.t = 0.0; g.ancre = false; g.pos = p; g.ecart = Vector2.ZERO; var flanc := Vector2(voiture.global_basis.x.x, voiture.global_basis.x.z); var nez := Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z)
	g.pos += nez * signf(lz) * maxf(0, demi + 0.3 - absf(lz)) if absf(lz) > demi - 1.0 or demi < 1.2 else flanc * signf(lx) * 0.4
	g.v = jv * _rng.randf_range(0.85, 1.05) + flanc * signf(lx) * _rng.randf_range(0.6, 2.4); if g.v.length() > 17: g.v = g.v.limit_length(17)
	g.vy = 1.8 + minf(vit, 22) * 0.17; g.y = 0.95; g.bascule = 0.0; g.tours = 1.0 if vit > 15 else 0.0; g.cap = atan2(jv.x, jv.y); g.pause = _rng.randf_range(1.2, 2.6); g.alerte = 0; g.traverse = false; _pietons.erase(g); _tombes.append(g); renverses += 1
	voiture.velocity *= 0.90; voiture.touche(clampf(vit * 0.25, 1.0, 3.4), Vector3(p.x, 1.0, p.y)); g.acte = ""; g.colere += 1.0; cri.emit(Vector3(p.x, 1.4, p.y), "mal")

var renverses := 0

## Le klaxon : ceux qui sont devant s'écartent, les peureux sursautent, les râleurs insultent, les bagarreurs viennent s'expliquer.
func avertir() -> void:
	if a_pied() or jeu_.avions.pilote: return
	var o := foyer(); var av := Vector2(-voiture.global_basis.z.x, -voiture.global_basis.z.z); var dr := Vector2(-av.y, av.x); var n := 0
	for g in _gens:
		if g.etat != 0: continue
		var r := g.pos + g.ecart - o; var d := r.length(); var f := r.dot(av); var lat := absf(r.dot(dr)); if d > 24.0 or f < -4.0: continue
		if f > 0 and lat < 3.0: g.alerte = 0.7
		if g.modele == "ecolier": continue
		g.colere += [0.12, 0.2, 0.42, 0.5][g.humeur] * (1.5 if d < 9.0 else 1.0 if d < 16.0 else 0.6)
		if g.humeur == 1 and g.acte == "" and d < 14.0: acte(g, "touche", 0.5); g.fuite = 2.5
		elif g.humeur == 3 and bagarre and g.colere >= 1.0 and _fache_n < 3 and voiture.vitesse_kmh() < 25.0: enrager(g)
		elif g.humeur >= 2 and g.colere >= 0.6 and n < 2: n += 1; g.pos += g.ecart; g.ecart = Vector2.ZERO; g.etat = 4; g.t = _rng.randf_range(0.0, 0.5); g.geste = "insulte" if _rng.randf() < 0.6 else "fache"; g.colere = 0.7; g.alerte = 0; _crier(g)
		elif g.alerte <= 0 and d < 14.0 and g.pause <= 0: g.pause = _rng.randf_range(0.5, 1.2) # il s'arrête et regarde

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

func _humeur(m: String) -> int:
	var h := _rng.randf()
	match m:
		"ecolier": return 1
		"costaud", "gaillard": return 3 if h < 0.75 else 2
		"femme", "tresses", "vendeuse", "boubou": return 0 if h < 0.35 else 1 if h < 0.6 else 2
	return 0 if h < 0.2 else 1 if h < 0.4 else 2 if h < 0.88 else 3

func _physics_process(dt: float) -> void: _poser_objets(foyer()); _objets_(dt); _glisser(dt)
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
			var g := Passant.new(); g.modele = GENS[_rng.randi() % GENS.size()]; g.humeur = _humeur(g.modele); g.graine = _rng.randf(); g.phase = _rng.randf(); g.teint = _rng.randf(); g.allure = _rng.randf_range(0.8, 1.15); _placer(g, 8.0 if _t < 1.5 else 75.0); if g.troncon >= 0: _gens.append(g); neuf = true
	if neuf: _ranger()
	_rouler(dt); _marcher(dt)
