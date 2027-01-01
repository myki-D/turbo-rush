class_name Etages extends Node3D
## L'intérieur d'un bâtiment à plusieurs niveaux. Seul l'étage du joueur existe, et seules les pièces proches sont meublées :
## les autres n'ont que leur porte fermée. On change d'étage par l'ascenseur ou l'escalier. Les pièces viennent d'outils/lome_pieces.py, les plans d'outils/lome_immeubles.py.
class Salle:
	var nom := ""; var titre := ""; var tr := Transform3D(); var inv := Transform3D(); var f := {}; var demi := 3.5; var noeud: Node3D; var d := INF; var hotes: Array = []; var cle := ""; var portes: Array = []; var ecrans: Array = []; var ouvert := 0.0; var ang := 0.0
var viv: Vivants
var l: Vivants.Lieu
var jeu: Node3D
var niv := 0
var salles: Array[Salle] = []
var couloir: Array[Salle] = []
var chez: Salle # la pièce où se trouve le joueur
var lampes: Array = []
var actions: Array = []
var _corps: StaticBody3D
var _mms: Array = []
var _bout: Array = [] # couloirs de l'étage affiché
var _fronts := {} # « niveau:pièce » -> [paquet, rang, place]
var _toit: MeshInstance3D
var _course := {}
var _etiquette: Label3D
var _im := 0
static var _fiches := {}
static var _ecrans := {}
static func fiches() -> Dictionary:
	if _fiches.is_empty(): _fiches = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/pieces.json"))
	return _fiches
static func pret() -> bool: return ResourceLoader.exists("res://modeles/kit/q_couloir.glb")

func _ready() -> void:
	transform = l.tr; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	if l.fiche.get("anneau") != null: for k in l.fiche.niveaux.size(): _portes_fermees(k)
	charger(0)

func _plan(k: int) -> Dictionary: return l.fiche.niveaux[k]
func _exit_tree() -> void:
	for s in salles: for h: Vivants.Hote in s.hotes: l.hotes.erase(h)
## Les portes fermées des pièces lointaines : un seul dessin par largeur.
func _portes_fermees(k: int) -> void:
	var n: Dictionary = _plan(k); var t := {}
	for i in n.pieces.size():
		var q: Array = n.pieces[i]; var f: Dictionary = fiches()[q[0]]; if q[0] in ["couloir", "bout", "terrasse"] or str(q[0]).begins_with("accueil") or q[0] == "guichets": continue
		var m := "q_front_%d" % int(f.l); if not t.has(m): t[m] = []
		t[m].append([i, Transform3D(Basis(Vector3.UP, q[3]), Vector3(q[1], n.y, q[2]))])
	for m: String in t:
		var mi := _paquet(m, t[m].map(func(x: Array) -> Transform3D: return x[1])); for r in t[m].size(): _fronts["%d:%d" % [k, t[m][r][0]]] = [mi.multimesh, r, t[m][r][1]]
func _paquet(m: String, places: Array) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Matieres.maille(m); mm.instance_count = places.size()
	for i in places.size(): mm.set_instance_transform(i, places[i]); mm.set_instance_color(i, Color.WHITE); mm.set_instance_custom_data(i, Color(0.9, 0.9, 0.9, 0.5))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = l.mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.layers = 2; add_child(mi); _mms.append(mi); return mi

func charger(k: int) -> void:
	for s in salles: _fermer(s)
	salles.clear(); couloir.clear(); chez = null; if _corps: _corps.queue_free()
	for m: Node in _bout: m.queue_free()
	_bout.clear()
	if l.fiche.get("anneau") == null:
		for m: Node in _mms: m.queue_free()
		_mms.clear(); _fronts.clear(); _portes_fermees(k)
	niv = k; var n: Dictionary = _plan(k); var c: Array = []; var b: Array = []; _corps = StaticBody3D.new(); _corps.collision_layer = 2; _corps.collision_mask = 0; var haut := StaticBody3D.new(); haut.collision_layer = 32; haut.collision_mask = 0; _corps.add_child(haut); add_child(_corps); Vivants.boites(_corps, haut, n.murs, Transform3D(Basis(), Vector3.ZERO))
	for i in n.pieces.size():
		var q: Array = n.pieces[i]; var s := Salle.new(); s.nom = q[0]; s.titre = q[4]; s.ang = q[3]; s.f = fiches()[q[0]]; s.demi = float(s.f.l) / 2.0; s.tr = Transform3D(Basis(Vector3.UP, q[3]), Vector3(q[1], n.y, q[2])); s.inv = s.tr.affine_inverse(); s.cle = "%d:%d" % [k, i]
		if q[0] in ["couloir", "bout"]: (c if q[0] == "couloir" else b).append(s.tr); couloir.append(s); Vivants.boites(_corps, haut, s.f.murs, s.tr)
		else: salles.append(s)
	if c.size(): _bout.append(_paquet("q_couloir", c)); _mms.erase(_bout[-1])
	if b.size(): _bout.append(_paquet("q_bout", b)); _mms.erase(_bout[-1])
	if _toit: _toit.queue_free(); _toit = null
	if l.fiche.get("emprise") != null: # l'ombre des étages du dessus : le soleil n'entre que par les fenêtres
		var e: Array = l.fiche.emprise; _toit = MeshInstance3D.new(); var bo := BoxMesh.new(); bo.size = Vector3(e[2] - e[0], 0.1, e[3] - e[1]); _toit.mesh = bo; _toit.position = Vector3((e[0] + e[2]) / 2, n.y + 3.5, (e[1] + e[3]) / 2); _toit.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; add_child(_toit)
	_passants(); _tri(); _im = 0

## Quelques personnes vont et viennent dans le couloir ; à la récréation, les élèves remplissent les galeries.
func _passants() -> void:
	l.hotes = l.hotes.filter(func(h: Vivants.Hote) -> bool: return h.role != "passage"); var m: Array = _plan(niv).marche; if m.size() < 2: return
	var nb := 16 if l.genre == "ecole" else 5
	for i in nb: var h := Vivants.Hote.new(); h.role = "passage"; h.i = 900 + i; h.groupe = 900 + i; h.rang = i; h.p = Vector3(0, _plan(niv).y + 0.05, 0); h.g.troncon = 0; h.g.dedans = true; h.g.allure = 1.0; h.g.phase = Vivants.hasard(l.graine, i, 15); l.hotes.append(h)

func _tri() -> void: # lampes et gestes des pièces ouvertes
	lampes.clear(); actions = l.fiche.actions.duplicate() if niv == 0 else []
	for s in salles + couloir:
		if s.noeud == null and s.nom != "couloir": continue
		for x: Array in s.f.lampes: var o := s.tr * Vector3(x[0], x[1], x[2]); lampes.append([o.x, o.y, o.z, x[3], x[4], x[5], x[6], x[7], x[8], s])
		for a: Array in s.f.actions:
			var o := s.tr * Vector3(a[1], a[2], a[3]); var ex: Variant = a[6]; if ex is Array: var e := s.tr * Vector3(ex[0], 0.05, ex[1]); ex = [e, s.ang + (float(ex[2]) if ex.size() > 2 else 0.0)]
			actions.append([a[0], o.x, o.y, o.z, s.ang + float(a[4]), a[5], ex, s])
	if niv == 0: for q: Array in l.fiche.lampes: lampes.append(q.slice(0, 9) + [null])
	if l.fiche.get("anneau") != null: for q: Array in _plan(niv).marche: lampes.append([q[0], _plan(niv).y + 2.9, q[1], 0.7, 1.0, 0.89, 0.72, 0.1, 0, null])
## Les lampes qui comptent pour le joueur : d'abord celles de sa pièce.
func eclairage(o: Vector3, m: int) -> Array:
	var q := lampes.map(func(x: Array) -> Array: return [o.distance_squared_to(Vector3(x[0], x[1], x[2])) + (0.0 if x[9] == chez or x[9] == null else 60.0), x]); q.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0]); return q.slice(0, m).map(func(a: Array) -> Array: return a[1])

func _ecart(s: Salle, o: Vector3) -> float: var q := s.inv * o; return Vector2(maxf(absf(q.x) - s.demi, 0.0), maxf(q.z, maxf(-9.0 - q.z, 0.0))).length()
func suivre(p: Vector3, vite := false) -> void:
	var o: Vector3 = l.inv * p; var av := chez; chez = null; var neuf := false
	if niv > 0 and (not jeu.pieton.actif or l.ecart > 6.0 or o.y < 1.5) and _course.is_empty(): charger(0)
	var prets: Array[Salle] = []
	for s in salles:
		s.d = _ecart(s, o); var hall := s.nom.begins_with("accueil") or s.nom == "guichets"
		if s.d < 0.01 and absf((s.inv * o).y) < 3.0: chez = s
		if s.noeud:
			if s.d > 19.0 and not hall: _fermer(s); neuf = true
		elif s.d < 13.0 and (o.y > _plan(niv).y - 1.0 and jeu.pieton.actif) or hall: prets.append(s)
	prets.sort_custom(func(a: Salle, b: Salle) -> bool: return a.d < b.d)
	for s in prets.slice(0, 3 if vite else 1): _ouvrir(s); neuf = true
	if neuf: _tri()
	if neuf or chez != av: for s in salles: if s.noeud: s.noeud.visible = chez == null or s == chez or s.d < 9.0 or chez.nom.begins_with("accueil")
## Une personne n'est dessinée que si elle peut se voir : sa pièce, ou celle dont la porte est en face.
func vu(h: Vivants.Hote) -> bool:
	if h.piece == null: return niv == 0 and l.genre == "yas" and h.role != "passage" or chez == null and (niv == 0 or l.genre != "yas" or h.role == "passage") or h.role == "passage" or chez != null and chez.nom in ["terrasse", "accueil_ecole"]
	var s: Salle = h.piece; return s == chez or s.noeud != null and (chez == null and s.d < 5.0 or s.nom.begins_with("accueil") and chez == null or s.nom in ["terrasse", "guichets"])

func _ouvrir(s: Salle) -> void:
	s.noeud = Node3D.new(); s.noeud.transform = s.tr; add_child(s.noeud); var mi := MeshInstance3D.new(); mi.mesh = Matieres.maille("q_" + s.nom); mi.layers = 2; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.noeud.add_child(mi)
	for i in mi.mesh.get_surface_count(): if mi.mesh.surface_get_material(i) == Matieres.shader("bati"): mi.set_surface_override_material(i, l.mat)
	var co := StaticBody3D.new(); co.collision_layer = 2; co.collision_mask = 0; var haut := StaticBody3D.new(); haut.collision_layer = 32; haut.collision_mask = 0; co.add_child(haut); Vivants.boites(co, haut, s.f.murs, Transform3D()); s.noeud.add_child(co)
	if _fronts.has(s.cle): var x: Array = _fronts[s.cle]; x[0].set_instance_transform(x[1], Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(0, -40, 0)))
	s.ecrans.clear()
	for e: Array in s.f.ecrans:
		var m := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(e[4], e[5]); m.mesh = q; m.transform = Transform3D(Basis(Vector3.UP, float(e[3]) + PI), Vector3(e[0], e[1], e[2])); m.material_override = ecran(int(e[6]), s.ecrans.size() + hash(s.cle) % 5, float(e[4]) / float(e[5])); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.noeud.add_child(m); s.ecrans.append(m)
	if s.titre != "":
		var t := Label3D.new(); t.text = s.titre; t.font_size = 52; t.outline_size = 0; t.pixel_size = 0.0026; t.modulate = Color("#16324f"); t.double_sided = false; var g := s.nom == "cinema"; t.position = Vector3(-s.demi + 1.3 if g else s.demi - 1.25, 2.58, 0.06); s.noeud.add_child(t)
	if s.nom == "ascenseur":
		s.portes.clear(); s.ouvert = 0.0
		for c: float in [-1.0, 1.0]: var m := MeshInstance3D.new(); var q := BoxMesh.new(); q.size = Vector3(0.55, 2.5, 0.03); m.mesh = q; m.material_override = Matieres.couleur(Color("#aeb4b9"), 0.32, 0.75); m.position = Vector3(-2.1 + c * 0.275, 1.3, -3.04); s.noeud.add_child(m); s.portes.append(m)
	var groupes := {}; var y: float = s.tr.origin.y
	for i in s.f.postes.size():
		var q: Array = s.f.postes[i]; var h := Vivants.Hote.new(); h.piece = s; h.i = i + 50 * (hash(s.cle) % 97); h.p = s.tr * Vector3(q[0], q[1], q[2]); h.cap = s.ang + float(q[3]); h.role = q[4]; h.groupe = int(q[5]); h.assise = q[6]; h.g.troncon = 0; h.g.dedans = true; h.g.allure = 1.0; h.g.phase = Vivants.hasard(l.graine, h.i, 5); s.hotes.append(h); l.hotes.append(h)
func _fermer(s: Salle) -> void:
	if s.noeud: s.noeud.queue_free(); s.noeud = null
	for h: Vivants.Hote in s.hotes: l.hotes.erase(h)
	s.hotes.clear(); s.ecrans.clear(); s.portes.clear()
	if _fronts.has(s.cle): var x: Array = _fronts[s.cle]; x[0].set_instance_transform(x[1], x[2])

static func ecran(mode: int, n: int, forme: float) -> ShaderMaterial:
	var k := "%d_%d_%.1f" % [mode, n % 6, forme]
	if not _ecrans.has(k): var m := ShaderMaterial.new(); m.shader = load("res://shaders/ecran.gdshader"); m.set_shader_parameter("planche", load("res://textures/ecrans.png")); m.set_shader_parameter("mode", mode); m.set_shader_parameter("graine", fposmod(n * 0.27 + 0.05, 1.0)); m.set_shader_parameter("forme", forme); _ecrans[k] = m
	return _ecrans[k]

## Hauteur du sol : l'étage du joueur, ses gradins et ses estrades. INF : en dehors du bâtiment.
func hauteur(q: Vector3) -> float:
	if not dans(q): return INF
	var y: float = _plan(niv).y; if q.y < y - 1.2: return INF
	var h := y + 0.05
	for s in salles: if s.noeud and s.d < 1.0 and not s.f.sols.is_empty(): h = maxf(h, y + Vivants.sol_de(s.f.sols, s.inv * q, -9.0))
	return h
func dans(q: Vector3) -> bool:
	var e: Variant = l.fiche.get("emprise"); if e != null: return q.x > e[0] and q.x < e[2] and q.z > e[1] and q.z < e[3]
	var a: Variant = l.fiche.get("anneau"); if a == null: return false
	var x: float = q.x; var z: float = q.z - a[1]; var u := TAU / float(a[4]); var t := atan2(x, z); var r := Vector2(x, z).length() * cos(t - roundf(t / u) * u); return r > a[2] - 0.2 and r < a[3] + 0.2

# ------------------------------------------------------------------ ascenseur et escalier
func _process(dt: float) -> void:
	_im += 1; var p: Vector3 = jeu.foyer(); if _im % 6 == 1 or _im < 12 or not _course.is_empty(): if l.ecart < 30.0 or _im < 12: suivre(p, _im < 12 or not _course.is_empty())
	var o: Vector3 = l.inv * p
	for s in salles:
		if s.portes.is_empty(): continue
		var q := s.inv * o; var ouvre := Vector2(q.x + 2.1, q.z + 2.6).length() < 2.9 and absf(q.y) < 2.0; if _course.get("salle") == s: ouvre = _course.phase == 2
		s.ouvert = move_toward(s.ouvert, 1.0 if ouvre else 0.0, dt / 0.7); var u := smoothstep(0.0, 1.0, s.ouvert)
		for c in 2: s.portes[c].position.x = -2.1 + (2 * c - 1) * (0.275 + 0.54 * u)
	if not _course.is_empty(): _rouler(dt)
func prendre(k: int, s: Salle) -> void:
	if not _course.is_empty() or k == niv: return
	if not _plan(k).pieces.any(func(q: Array) -> bool: return q[0] == "ascenseur"): grimper(k); return
	var pi: Pieton = jeu.pieton; _course = {salle = s, a = k, de = niv, t = 0.0, phase = 0, duree = clampf(1.4 + 0.16 * absi(k - niv), 1.6, 4.5)}
	pi.poser({genre = "ascenseur", anim = "repos", ou = l.tr * (s.tr * Vector3(-2.1, 0.05, -4.3)), cap = l.a + s.ang + PI, lieu = l, objet = "", retour = l.tr * (s.tr * Vector3(-2.1, 0.05, -4.1)), t = 0.0})
	if _etiquette == null: _etiquette = Label3D.new(); _etiquette.font_size = 90; _etiquette.pixel_size = 0.0022; _etiquette.modulate = Color("#ffb13a"); _etiquette.no_depth_test = false; add_child(_etiquette)
	_poser_etiquette(s); jeu.hud.annoncer("%s" % _plan(k).nom)
func _poser_etiquette(s: Salle) -> void: _etiquette.visible = true; _etiquette.transform = s.tr * Transform3D(Basis(Vector3.UP, PI), Vector3(-2.1, 2.44, -3.12))
func _rouler(dt: float) -> void:
	var c := _course; c.t += dt; var pi: Pieton = jeu.pieton
	match int(c.phase):
		0: if c.t > 0.95: c.phase = 1; c.t = 0.0; c.fait = false
		1:
			_etiquette.text = str(roundi(lerpf(c.de, c.a, clampf(c.t / c.duree, 0.0, 1.0)))); jeu.camera.secouer(0.12)
			if not c.fait and c.t > 0.35:
				c.fait = true; var s: Salle = c.salle; var q: Vector3 = s.inv * (l.inv * pi.global_position); var ou := s.tr.origin; charger(c.a); var mieux: Salle = null
				for x in salles: if x.nom == "ascenseur" and (mieux == null or Vector2(x.tr.origin.x - ou.x, x.tr.origin.z - ou.z).length() < Vector2(mieux.tr.origin.x - ou.x, mieux.tr.origin.z - ou.z).length()): mieux = x
				if mieux == null: _course = {}; viv.lever(); return
				c.salle = mieux; _ouvrir(mieux); _tri(); pi.global_position = l.tr * (mieux.tr * Vector3(-2.1, 0.05, -4.3)); pi.pose.ou = pi.global_position; pi.pose.cap = l.a + mieux.ang + PI; pi.pose.retour = pi.global_position; pi.corps.pos = Vector2(pi.global_position.x, pi.global_position.z); pi.corps.cap = pi.pose.cap; pi.corps.dpos = Vector2.INF; jeu.camera._pret = false; _poser_etiquette(mieux)
			if c.t > c.duree: c.phase = 2; c.t = 0.0; viv.son("ding"); jeu.hud.annoncer(_plan(niv).nom)
		2: if c.t > 0.6: _course = {}; _etiquette.visible = false; viv.lever()
func grimper(k: int) -> void: # par l'escalier : un fondu, et l'on est sur le palier
	viv.fermer(); if k < 0 or k >= l.fiche.niveaux.size(): return
	var pi: Pieton = jeu.pieton; var ou: Vector3 = l.inv * pi.global_position; pi.set_physics_process(false)
	viv.rideau(func() -> void:
		charger(k); var mieux: Array = []; for q: Array in _plan(k).pieces: if q[0] == "ascenseur" and (mieux.is_empty() or Vector2(q[1] - ou.x, q[2] - ou.z).length() < Vector2(mieux[1] - ou.x, mieux[2] - ou.z).length()): mieux = q
		if mieux.is_empty():
			for a: Array in l.fiche.actions: if a[0] == "etages": mieux = ["", a[1] - 1.05 * cos(a[4]) + 1.9 * sin(a[4]), a[3] + 1.05 * sin(a[4]) + 1.9 * cos(a[4]), a[4]]
		var b := Basis(Vector3.UP, mieux[3] if mieux.size() else 0.0); var s := Transform3D(b, Vector3(mieux[1], _plan(k).y, mieux[2])) if mieux.size() else Transform3D(Basis(), ou); pi.global_position = l.tr * (s * Vector3(1.05, 0.05, -1.9)); pi.corps.pos = Vector2(pi.global_position.x, pi.global_position.z); pi.corps.cap = l.a + (mieux[3] if mieux.size() else 0.0) + PI; pi.corps.dpos = Vector2.INF; pi._vy = 0.0; jeu.camera._pret = false; suivre(pi.global_position, true); suivre(pi.global_position, true); pi.set_physics_process(true); jeu.hud.annoncer(_plan(k).nom))

# ------------------------------------------------------------------ la vie des pièces
func _creneau(h: Vivants.Hote, t: float, duree: float) -> int: return floori(t / duree + Vivants.hasard(l.graine, h.i, 77))
func jouer(h: Vivants.Hote, t: float, heure: float, af: float) -> void:
	h.la = false; h.objet = ""; if h.pris: return
	var ecole: bool = l.genre == "ecole"; var recre := ecole and af > 0 and heure >= 9.75 and heure < 10.25; var midi := heure > 11.7 and heure < 14.2
	if h.role == "passage": _passe(h, t, af, recre); return
	if h.role in ["coureur", "foot", "ballon", "baigneur", "cour"]: _stade(h, t, af, recre); return
	var chance: float = {"eleve": 0.94, "prof": 1.0, "employe": 0.84, "controle": 0.9, "accueil": 1.0, "guichet": 1.0, "gardien": 1.0, "medecin": 0.95, "malade": 0.62, "repas": 0.72 if midi else 0.14, "film": 0.55, "recre": 0.9 if recre else 0.3, "attente": 0.55, "visiteur": 0.5, "client": 0.6, "reunion": 0.8, "tapis": 0.7, "velo": 0.7, "banc": 0.8, "haltere": 0.8, "squat": 0.8, "boxeur": 0.8, "danse": 0.75, "employe_debout": 0.9}.get(h.role, 0.6)
	if h.role in ["eleve", "prof"] and recre or af <= 0 and h.role != "gardien" and not (h.role == "repas" and ecole and midi): return
	var k := _creneau(h, t, 190.0); if h.vu_k == -1 or h.vu_k != k and h.g.pos.distance_to(Vector2(jeu.foyer().x, jeu.foyer().z)) > 11.0: h.vu_k = k
	if h.role == "reunion" and Vivants.hasard(l.graine + hash(h.piece.cle), floori(t / 60.0), 3) > 0.7: return
	if Vivants.hasard(l.graine + h.i, h.vu_k if h.role not in ["eleve", "prof", "employe"] else floori(t / 1440.0), 4) > chance: return
	var g := h.g; if h.tour != h.vu_k: if h.tour == -1 or h.role not in ["eleve", "prof", "employe", "gardien", "accueil", "medecin", "guichet"]: viv._habiller(l, h, h.vu_k); _tenue(h)
	var a: String
	match h.role:
		"prof":
			a = viv._tirage(l, h, t, 13.0, ["tableau", "explique", "parle", "explique", "repos_hanche"]); viv._place(l, h, a, 0.0, PI if a == "tableau" else 0.0); return
		"eleve": a = viv._tirage(l, h, t, 8.0, ["assis_ecrit", "assis_ecrit", "assis", "assis_ecrit", "assis_main", "assis", "assis_ecrit", "assis_parle"])
		"repas": a = viv._tirage(l, h, t, 9.0, ["assis_mange", "assis_mange", "assis_parle", "assis_rit"]); h.objet = "plat"
		"film": a = viv._tirage(l, h, t, 11.0, ["assis", "assis", "assis_rit", "assis", "assis_applaudit"])
		"reunion": a = viv._tirage(l, h, t, 8.0, ["assis", "assis_parle", "assis_ecrit", "assis"])
		"attente", "visiteur": a = viv._tirage(l, h, t, 11.0, ["assis", "assis", "assis_parle"])
		"employe", "controle": a = viv._tirage(l, h, t, 12.0, ["assis_tape", "assis_tape", "assis_tape", "assis_parle", "assis_tape", "assis_boit"]) if h.assise > 0 else "caisse"
		"medecin": a = ("assis_tape" if h.assise > 0 else viv._tirage(l, h, t, 9.0, ["caisse", "explique", "ecran", "caisse"]))
		"malade": a = "couche"
		"tapis": a = "tapis"
		"velo": a = "velo"
		"banc": a = "banc"
		"haltere": a = "curl"
		"squat": a = "squat"
		"boxeur": a = "boxe"
		"danse": a = "danse_%d" % (1 + int(Vivants.hasard(l.graine, floori(t / 14.0), 9) * 3.99))
		"gardien": a = viv._tirage(l, h, t, 15.0, ["repos", "repos_hanche", "repos_bras", "ecran"]) if h.assise <= 0 else "assis"
		"recre": a = viv._tirage(l, h, t, 7.0, ["parle", "repos", "explique", "repos_hanche", "applaudit"]) if h.assise <= 0 else "assis_rit"
		_: a = viv._tirage(l, h, t, 8.0, ["caisse", "parle", "repos", "explique"]) if h.assise <= 0 else "assis_tape"
	viv._place(l, h, a)
	if a == "velo": h.ou.y += h.assise - 0.46
func _tenue(h: Vivants.Hote) -> void:
	var g := h.g; var a := Vivants.hasard(l.graine, h.i, 31)
	match h.role:
		"recre": if l.genre == "ecole": g.modele = "ecolier" if a < 0.62 else "chemise" if a < 0.82 else "tresses"; g.graine = 0.008
		"medecin": g.modele = "chemise" if a < 0.55 else "tresses"; g.graine = 0.008
		"tapis", "velo", "banc", "haltere", "squat", "boxeur": g.modele = "costaud" if a < 0.5 else "gaillard" if a < 0.75 and h.role != "velo" else "homme"
		"danse": g.modele = "tresses" if a < 0.6 else "costaud"
		"repas": if l.genre == "ecole": g.modele = "ecolier" if a < 0.7 else "tresses"; g.graine = 0.008
func _sur(m: Array, s: float, boucle: bool) -> Array: # [point, direction] à une distance donnée sur une ligne
	var n := m.size(); var i := 0; var lg := 0.0; for j in n - (0 if boucle else 1): lg += Vector2(m[j][0], m[j][1]).distance_to(Vector2(m[(j + 1) % n][0], m[(j + 1) % n][1]))
	var sens := 1.0; s = fposmod(s, lg if boucle else 2.0 * lg); if not boucle and s > lg: s = 2.0 * lg - s; sens = -1.0
	while i < n:
		var a := Vector2(m[i][0], m[i][1]); var b := Vector2(m[(i + 1) % n][0], m[(i + 1) % n][1]); var d := a.distance_to(b); if s <= d or i >= n - (1 if boucle else 2): return [a.lerp(b, clampf(s / maxf(d, 0.01), 0, 1)), (b - a) * sens]
		s -= d; i += 1
	return [Vector2(m[0][0], m[0][1]), Vector2.RIGHT]
func _va(h: Vivants.Hote, q: Array, cote: float, y: float, anim: String) -> void:
	var d: Vector2 = q[1].normalized(); var p: Vector2 = q[0] + Vector2(-d.y, d.x) * cote; h.la = true; h.bouge = true; h.anim = anim; h.ou = l.tr * Vector3(p.x, y, p.y); h.vers = l.a + atan2(-d.x, -d.y)
func _passe(h: Vivants.Hote, t: float, af: float, recre: bool) -> void:
	var ecole: bool = l.genre == "ecole"; if af <= 0 and h.rang > 0 or ecole and not recre and h.rang > 2: return
	if h.tour == -1: viv._habiller(l, h, niv); if ecole and h.rang > 2: h.g.modele = "ecolier" if h.rang % 3 else "tresses"; h.g.graine = 0.008
	var m: Array = _plan(niv).marche; var bo: bool = l.fiche.get("anneau") != null; var s := t * (1.15 + 0.3 * h.g.phase) + h.rang * 27.3
	if bo and h.rang % 2 == 1: var q := _sur(m, -s, true); q[1] = -q[1]; _va(h, q, 0.6, h.p.y, "marche") # la moitié tourne dans l'autre sens
	else: _va(h, _sur(m, s, bo), 0.6, h.p.y, "marche")
func _foot(h: Vivants.Hote, s: float, k: float) -> Vector2: return Vector2(h.p.x + sin(s * 0.33 + k) * 6.0 + sin(s * 0.71 + k * 2.0) * 2.5, h.p.z + cos(s * 0.27 + k * 1.3) * 3.5 + sin(s * 0.53 + k) * 1.6)
func _stade(h: Vivants.Hote, t: float, af: float, recre: bool) -> void:
	var heure: float = jeu.horloge; if af <= 0 and not (heure > 16.0 and heure < 18.4) or h.role == "cour" and not recre and h.i % 3 > 0: return
	if h.tour == -1: viv._habiller(l, h, 1); h.g.modele = ["costaud", "ecolier", "tresses", "homme"][h.i % 4]; h.g.graine = Vivants.hasard(h.i, 3, 4)
	var k := h.i * 1.7
	match h.role:
		"coureur": _va(h, _sur(l.fiche.piste, t * (3.3 + 0.25 * (h.i % 4)) + h.rang * 14.0 + h.i * 9.0, true), (h.i % 4) * 0.9 - 1.3, 0.05, "course")
		"foot": var a := _foot(h, t, k); _va(h, [a, _foot(h, t + 0.12, k) - a], 0.0, 0.05, "course")
		"ballon": viv._place(l, h, viv._tirage(l, h, t, 2.2, ["encourage", "repos_hanche", "trot", "encourage", "applaudit"])); h.ou += l.tr.basis * Vector3(sin(t * 0.9 + k), 0, cos(t * 0.7 + k)) * 0.8; h.bouge = true
		"baigneur": viv._place(l, h, "marche"); h.ou += l.tr.basis * Vector3(sin(t * 0.14 + k) * 3.0, 0, 0); h.vers = l.a + (-PI / 2 if cos(t * 0.14 + k) > 0 else PI / 2); h.bouge = true
		_: viv._place(l, h, viv._tirage(l, h, t, 7.0, ["parle", "repos", "explique", "repos_hanche", "applaudit"]))

# ------------------------------------------------------------------ les gestes du joueur
const SOINS := {"soin_urgences": ["Plaies nettoyées, pansement posé", 2000, "couche"], "soin_chirurgie": ["Opération réussie", 15000, "couche"], "soin_dentiste": ["Plus aucune carie", 5000, "couche"], "soin_opticien": ["10 sur 10 aux deux yeux", 3000, "assis"], "soin_consultation": ["Tension parfaite, repose-toi bien", 3000, "couche"]}
const SPORTS := {"sport_tapis": "tapis", "sport_velo": "velo", "sport_banc": "banc", "sport_haltere": "curl", "sport_sac": "boxe"}
func agir(o: Dictionary) -> bool:
	var pi: Pieton = jeu.pieton; var hud: Hud = jeu.hud; var m: Missions = jeu.missions; var g: String = o.genre; var ouv := viv.affluence(l.genre, viv.temps()) > 0; var s: Salle = o.get("salle")
	if g == "ascenseur":
		var n: Array = l.fiche.niveaux; var q: Array = []; for k in range(n.size() - 1, -1, -1): if k != niv: q.append([str(n[k].nom).replace("Rez-de-chaussée", "RDC").replace(" étage", ""), prendre.bind(k, s)])
		viv.menu("Ascenseur", q); return true
	if g == "etages":
		var q: Array = []; for k in range(l.fiche.niveaux.size() - 1, 0, -1): q.append([str(_plan(k).nom), grimper.bind(k)])
		viv.menu("Ascenseur", q); return true
	if g == "escalier":
		var q: Array = []; for k: int in [niv + 1, niv - 1]: if k >= 0 and k < l.fiche.niveaux.size(): q.append([("Monter : " if k > niv else "Descendre : ") + str(_plan(k).nom), grimper.bind(k)])
		viv.menu("Escalier", q); return true
	if SOINS.has(g):
		var x: Array = SOINS[g]; var prix := mini(x[1], m.argent); m.argent -= prix; jeu.sauver(); var e: Array = o.extra; viv._pose("soin", x[2], {lieu = l, ou = e[0], cap = e[1]}, 0.46 if x[2] == "assis" else 0.0)
		if x[2] == "couche": pi.pose.ou += Vector3.UP * (0.62 if g != "soin_chirurgie" else 0.86)
		var d := viv._vus.filter(func(h: Vivants.Hote) -> bool: return h.role == "medecin"); if d.size(): hud.dire(d[0].g, ["Ne bouge pas, ça va aller.", "Respire bien fort.", "On s'occupe de toi."].pick_random())
		viv._suite.append([6.0, func() -> void: if pi.pose.get("genre", "") == "soin": pi.pv = 100.0; pi.bilan = 100.0; viv.lever(); hud.annoncer(x[0] + (" · " + Missions.prix(prix) if prix else " · offert")), self]); return true
	if SPORTS.has(g):
		viv._pose("sport", SPORTS[g], o, 0.0); if g in ["sport_velo"]: pi.pose.ou += Vector3.UP * (float(o.extra) - 0.46)
		viv._suite.append([8.0, func() -> void: if pi.pose.get("genre", "") == "sport": jeu.forme = minf(10.0, jeu.forme + 0.5); jeu.sauver(); hud.annoncer("Bel effort ! Forme %d sur 10" % int(jeu.forme)), self]); return true
	match g:
		"film": for e: MeshInstance3D in s.ecrans: var f: bool = not e.get_meta("film", false); e.set_meta("film", f); e.material_override = ecran(1 if f else 0, hash(s.cle) % 5, 2.1); hud.annoncer("Film lancé sur l'écran" if f else "Retour à la leçon"); 
		"tableau":
			viv._pose("tableau", "tableau", o); for e: MeshInstance3D in s.ecrans: if not e.get_meta("film", false): var mt: ShaderMaterial = e.material_override.duplicate(); mt.set_shader_parameter("ecrit", 0.0); e.material_override = mt; create_tween().tween_method(func(v: float) -> void: mt.set_shader_parameter("ecrit", v), 0.0, 1.0, 9.0)
		"cinema": viv._pose("assis", "assis", o, o.extra); hud.annoncer("« Une nuit à Lomé » · bon film !")
		"lire": viv._pose("assis", "assis_ecrit", o, o.extra); hud.annoncer("« Contes du Golfe de Guinée »")
		"bowling": # la boule roule jusqu'aux quilles, puis le râteau descend et les relève
			var t: Transform3D = Transform3D(Basis(Vector3.UP, l.a + float(o.cap)), l.tr * o.ou); pi.global_position = Vector3(t.origin.x, pi.global_position.y, t.origin.z); pi.corps.pos = Vector2(t.origin.x, t.origin.z); pi.corps.cap = l.a + float(o.cap); jeu.vie.acte(pi.corps, "caisse", 1.1); var n := mini(10, int(pow(randf(), 0.55) * 11.5)); var dx := (10 - n) * 0.05 * (1.0 if randf() < 0.5 else -1.0)
			viv._suite.append([0.45, func() -> void: viv.lancer("boule", t * Vector3(0.0, 0.25, -0.9), t * Vector3(dx, 0.25, -8.9), 0.0, 1.5, func() -> void: pi._bruit("coup", 1.7); hud.annoncer("Strike ! 10 quilles" if n == 10 else "Dans la rigole !" if n == 0 else "%d quilles" % n); _rateau(t)), self])
		"laver": jeu.vie.acte(pi.corps, "caisse", 2.2); hud.annoncer("Mains propres")
		"discours": viv._pose("tableau", "explique", o); viv._tournee = 6.0; hud.annoncer("La salle t'écoute")
		"accueil":
			var d := viv._vus.filter(func(h: Vivants.Hote) -> bool: return h.role == "accueil"); var t := ", ".join(l.fiche.niveaux.slice(1, 4).map(func(n: Dictionary) -> String: return str(n.nom).replace(" étage · ", " : "))); jeu.vie.acte(pi.corps, "parle", 2.0); if d.size(): hud.dire(d[0].g, "Bienvenue ! L'ascenseur est au fond du couloir.")
			hud.annoncer(t if t.contains(":") else "Les classes sont aux étages, l'ascenseur est dans le couloir")
		"repas":
			if m.argent < 500: hud.annoncer("Il te faut " + Missions.prix(500)); return true
			var lb := s.hotes.filter(func(h: Vivants.Hote) -> bool: return h.role == "repas" and not h.la); if lb.is_empty(): hud.annoncer("Plus une place !"); return true
			m.argent -= 500; jeu.sauver(); var h: Vivants.Hote = lb[0]; viv._pose("repas", "assis_mange", {lieu = l, ou = h.p, cap = h.cap, hote = h}, h.assise); pi.pose.objet = "plat"; viv._suite.append([8.0, func() -> void: if pi.pose.get("genre", "") == "repas": pi.pv = 100.0; pi.bilan = 100.0; pi.pose.anim = "assis"; pi.pose.objet = ""; hud.annoncer("Bien mangé !"), self])
		"medicament": if m.argent >= 1500: m.argent -= 1500; pi.bilan = 100.0; pi.pv = minf(100.0, pi.pv + 50.0); jeu.sauver(); hud.annoncer("Médicaments · " + Missions.prix(1500))
		else: hud.annoncer("Il te faut " + Missions.prix(1500))
		"banque", "distributeur", "pret":
			if g != "distributeur" and not ouv: hud.annoncer("Guichet fermé · " + Vivants.HORAIRES.get(l.genre, "") + " · le distributeur marche"); return true
			_guichet(g)
		"lingots": jeu.vie.acte(pi.corps, "porte", 2.4); var d := viv._vus.filter(func(h: Vivants.Hote) -> bool: return h.role == "gardien"); hud.annoncer("Un lingot : 12,4 kg d'or !"); if d.size(): hud.dire(d[0].g, "Reposez ça tout de suite !")
		_: return false
	return true
func _rateau(t: Transform3D) -> void:
	var b := MeshInstance3D.new(); var q := BoxMesh.new(); q.size = Vector3(1.06, 0.62, 0.05); b.mesh = q; var c := StandardMaterial3D.new(); c.albedo_color = Color(0.05, 0.05, 0.07); c.roughness = 0.4; b.material_override = c; b.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; b.top_level = true; add_child(b); var ht := t * Transform3D(Basis(), Vector3(0, 1.25, -8.25)); var bs := t * Transform3D(Basis(), Vector3(0, 0.50, -8.25)); b.global_transform = ht
	var w := create_tween(); w.tween_property(b, "global_transform", bs, 0.25); w.tween_interval(1.6); w.tween_property(b, "global_transform", ht, 0.5); w.tween_callback(b.queue_free)
func _guichet(g: String) -> void:
	var m: Missions = jeu.missions; var q: Array = []; var f := func(a: int, c: int, d: int, t: String) -> void: m.argent += a; m.compte += c; m.dette += d; jeu.sauver(); jeu.hud.annoncer(t); viv.fermer()
	if g == "pret":
		if m.dette > 0: var r := mini(m.dette, m.argent); q.append(["Rembourser " + Missions.prix(r), f.bind(-r, 0, -r, "Remboursé · reste " + Missions.prix(m.dette - r))])
		else: for v: int in [50000, 200000, 1000000]: q.append(["Emprunter " + Missions.prix(v), f.bind(v, 0, v * 11 / 10, "Prêt accordé · à rendre : " + Missions.prix(v * 11 / 10))])
		viv.menu("Prêts · 10 %" if m.dette == 0 else "Tu dois " + Missions.prix(m.dette), q); return
	for v: int in [5000, 20000, 100000]: if m.compte >= v: q.append(["Retirer " + Missions.prix(v), f.bind(v, -v, 0, "Retiré · " + Missions.prix(v))])
	if m.compte > 0: q.append(["Tout retirer", f.bind(m.compte, -m.compte, 0, "Compte vidé")])
	if g == "banque" and m.argent > 0: q.append(["Déposer la moitié", f.bind(-m.argent / 2, m.argent / 2, 0, "Déposé · " + Missions.prix(m.argent / 2))]); q.append(["Tout déposer", f.bind(-m.argent, m.argent, 0, "Déposé · " + Missions.prix(m.argent))])
	if q.is_empty(): jeu.hud.annoncer("Ton compte est vide"); return
	viv.menu("Compte : " + Missions.prix(m.compte), q)
