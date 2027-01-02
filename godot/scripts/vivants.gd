class_name Vivants extends Node3D
## Les lieux où l'on entre : villa, bars, restaurants, paillotes, agences, école. Chaque scène se calcule à partir de la date et de l'heure du jeu :
## les clients arrivent, mangent, dansent et repartent même quand personne ne regarde ; on retrouve la soirée là où elle en est.
class Hote:
	var g := Vie.Passant.new(); var i := 0; var rang := 0; var nb := 1; var role := ""; var groupe := 0; var p := Vector3.ZERO; var cap := 0.0; var assise := 0.0
	var la := false; var ou := Vector3.ZERO; var vers := 0.0; var anim := "repos"; var objet := ""; var bouge := false; var tour := -1; var groupe2 := 0.0; var pris := false; var piece: RefCounted; var vu_k := -1
class Lieu:
	var modele := ""; var nom := ""; var genre := ""; var fiche := {}; var tr := Transform3D(); var inv := Transform3D(); var a := 0.0; var graine := 0; var cadre := Rect2(); var corps: StaticBody3D; var dedans: MeshInstance3D; var mat: ShaderMaterial; var mur: ShaderMaterial; var coque: MeshInstance3D; var hotes: Array[Hote] = []; var autos: Array = []; var ecart := INF; var son: AudioStreamPlayer3D; var tables := {}; var etages: Etages
const PRIX := {"hotel": [["Buffet du chef", 6000, "plat", 60], ["Café et viennoiserie", 1500, "verre", 15], ["Jus d'ananas", 1200, "verre", 15], ["Cocktail du Golfe", 3500, "verre", 15]], "palais": [["Café du Palais", 1000, "verre", 10], ["Jus de baobab", 1000, "verre", 15], ["Gâteau coco", 1500, "plat", 25]], "sport": [["Boisson énergie", 1000, "verre", 20], ["Jus détox", 1500, "verre", 20], ["Salade fraîcheur", 2500, "plat", 45]], "aeroport": [["Café et croissant", 1500, "verre", 15], ["Sandwich poulet", 2500, "plat", 40], ["Jus de bissap", 800, "verre", 12], ["Bouteille d'eau", 500, "verre", 8]], "restaurant": [["Fufu, sauce arachide", 1500, "plat", 45], ["Poulet braisé, attiéké", 2500, "plat", 60], ["Ablo et poisson frit", 2000, "plat", 50], ["Jus de bissap", 500, "verre", 12]], "paillote": [["Poisson braisé, akoumé", 2500, "plat", 60], ["Brochettes", 1000, "plat", 30], ["Eau de coco", 500, "verre", 15], ["Cocktail de fruits", 1500, "verre", 20]], "maquis": [["Brochettes et piment", 800, "plat", 30], ["Bière fraîche", 700, "verre", 8], ["Jus de gingembre", 400, "verre", 12]], "lounge": [["Cocktail maison", 3000, "verre", 15], ["Jus de fruits", 1500, "verre", 15], ["Assiette de grillades", 3500, "plat", 45]]}
const DITS := {"voyageur": ["Mon vol est à l'heure, enfin !", "C'est quelle porte pour Accra ?", "J'ai oublié mon chargeur…", "Il est grand, cet aéroport !"], "technicien": ["Moteur vérifié, rien à signaler.", "On change le pneu et elle repart."], "debout": ["On se connaît, non ?", "Il fait chaud aujourd'hui !"], "serveur": ["J'arrive tout de suite !", "Ça marche, chef !", "Une table pour combien ?"], "barman": ["Qu'est-ce que je te sers ?", "Bien frais, hein !", "Ça vient !"], "table": ["C'est bon ici !", "On reprend la même chose ?", "Santé !", "Tu as vu le match ?", "Le piment là, c'est du feu !"], "comptoir": ["Santé !", "Encore un, s'il te plaît.", "Belle soirée, non ?"], "salon": ["Cette musique, oh !", "On est bien ici.", "Santé !"], "danse": ["Allez, viens danser !", "C'est ma chanson !", "Lomé est doux !"], "fete": ["Patron, ta villa est belle !", "Mets le son !"], "fete_assis": ["Merci pour l'invitation !"], "ami": ["Passe la balle !", "Bien joué !", "À toi !"], "gardien": ["Bonjour patron.", "Tout est calme, patron."], "jardinier": ["Les fleurs ont soif, patron.", "Bonjour patron !"], "cuisine": ["C'est bientôt prêt.", "Ça sent bon, non ?"], "prof": ["Silence, s'il vous plaît.", "Qui connaît la réponse ?", "Très bien, assieds-toi.", "Ouvrez vos cahiers."], "eleve": ["Monsieur ! Monsieur !", "Tu as compris, toi ?"], "couloir": ["On a quoi après ?"], "cour": ["C'est la récré !", "Tu joues avec nous ?"], "employe": ["Un instant, je termine.", "Le dossier est presque prêt."], "guichet": ["Au suivant !", "Votre numéro de client ?", "Voilà votre reçu."], "client": ["Je viens pour ma facture.", "Ça fait longtemps que j'attends."], "attente": ["C'est quel numéro, là ?"], "accueil": ["Bonjour, je peux vous aider ?"], "curieux": ["Il coûte combien, celui-là ?"], "reunion": ["Je partage cet avis.", "Passons au point suivant."], "controle": ["Le réseau est stable."], "videur": ["Bonsoir. Bonne soirée.", "On reste calme à l'intérieur."], "dj": ["Lomé, faites du bruit !"], "caisse": ["Merci, à bientôt !"]}
const HABITS := ["homme", "chemise", "costaud", "rond", "femme", "tresses", "boubou", "femme", "gaillard", "tresses"]
var jeu: Node3D
var lieux: Array[Lieu] = []
var ici: Lieu # le lieu où se trouve le joueur
var abrite := false
var offre := {} # le geste possible : texte, genre, lieu…
var _fiches := {}
var _grilles := {}
var _chemins := {}
var _mm := {}
var _nb := {}
var _im := 0
var _balles: Array = [] # [maillage, départ, arrivée, hauteur, durée, temps, à la fin]
var _paliers: Array = []
var _menu: PanelContainer
var _menu_v: VBoxContainer
var _choix: Array = []
var _dit := 4.0
var _suite: Array = [] # [temps restant, appel]
var _vus: Array = [] # gens dessinés près du joueur
var _tournee := 0.0
var _noir := ColorRect.new()

var clos := false; var _clos := 0; var _reserve: Array = []
var _mats: Array[ShaderMaterial] = []; var _murs: Array[ShaderMaterial] = []
func _ready() -> void:
	_fiches = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/interieurs.json")); var noms := {}
	for l: Array in jeu.quartier.lieux: noms[Vector2i(roundi(l[1]), roundi(l[2]))] = l
	for b: Array in jeu.quartier.places:
		var l := Lieu.new(); l.modele = b[0]; l.fiche = _fiches[b[0]]; l.genre = l.fiche.genre; l.a = b[3]; l.tr = Transform3D(Basis(Vector3.UP, l.a), Vector3(b[1], 0, b[2])); l.inv = l.tr.affine_inverse(); l.graine = int(absf(b[1]) * 7.0) * 31 + int(absf(b[2]) * 3.0); var f: Array = jeu.quartier.fiches[b[0]]; l.cadre = Rect2(f[0], -f[3], f[2] - f[0], f[3] - f[1])
		for q: Array in l.fiche.postes: l.cadre = l.cadre.expand(Vector2(q[0], q[2]))
		var m := 60.0
		for x: Array in jeu.quartier.lieux: var d := Vector2(x[1], x[2]).distance_to(Vector2(b[1], b[2])); if d < m and x[3] != "quartier": m = d; l.nom = x[0]
		if l.modele == "villa": villa = l
		l.coque = jeu.quartier.coques.get(Vector2i(roundi(b[1]), roundi(b[2])))
		lieux.append(l)
	for n: String in ["p_plat", "p_verre"]: _mm[n] = jeu.vie._paquet(Matieres.maille(n), 140, false); _nb[n] = 0
	for n: String in ["ballon_b", "ballon_f"]: var mi := MeshInstance3D.new(); mi.mesh = Matieres.maille(n); mi.visible = false; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(mi); _mm[n] = mi
	var bq := MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 0.11; sp.height = 0.22; sp.radial_segments = 20; sp.rings = 10; bq.mesh = sp; var mq := StandardMaterial3D.new(); mq.albedo_color = Color(0.08, 0.16, 0.55); mq.roughness = 0.12; bq.material_override = mq; bq.visible = false; bq.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(bq); _mm["boule"] = bq
	_noir.color = Color(0, 0, 0, 0); _noir.mouse_filter = Control.MOUSE_FILTER_IGNORE; _noir.set_anchors_preset(Control.PRESET_FULL_RECT)
var villa: Lieu

static func hasard(a: int, b: int, c: int) -> float:
	var n := (a * 73856093) ^ (b * 19349663) ^ (c * 83492791); n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff; return float((n ^ (n >> 16)) & 0xffff) / 65535.0
func temps() -> float: return jeu.jour * 1440.0 + jeu.horloge * 60.0 # minutes du jeu : une par seconde

## Affluence de 0 à 1 selon le lieu, l'heure et le jour ; 0 : fermé.
func affluence(genre: String, t: float) -> float:
	var j := int(floorf(t / 1440.0)); var h := fposmod(t, 1440.0) / 60.0; var hh := h if h >= 5.0 else h + 24.0; if h < 5.0: j -= 1
	var s := Telephone.jour_semaine(j); var fete := s == 5 or s == 6 or Telephone.fete(j) != ""
	match genre:
		"restaurant": return 0.0 if hh < 10.5 or hh > 23.7 else 0.9 if hh > 12.0 and hh < 14.7 or hh > 18.8 and hh < 22.7 else 0.40
		"maquis": return 0.0 if hh < 10.0 or hh > 26.0 else 0.85 if hh > 17.0 else 0.6
		"paillote": return 0.0 if hh < 9.0 or hh > 26.5 else minf(0.95, (0.8 if hh > 17.0 else 0.5) + (0.15 if fete or s == 0 else 0.0))
		"lounge": return 0.0 if hh < 18.0 or hh > 28.6 else 0.4 if hh < 20.5 else 1.0 if fete else 0.75
		"ecole": return 1.0 if s in [1, 2, 3, 4, 5] and Telephone.fete(j) == "" and (h >= 7.0 and h < 12.0 or h >= 15.0 and h < 17.0) else 0.0
		"ceet": return 0.85 if s in [1, 2, 3, 4, 5] and Telephone.fete(j) == "" and (h >= 7.5 and h < 12.2 or h >= 14.5 and h < 17.6) else 0.0
		"yas": return 0.85 if s != 0 and Telephone.fete(j) == "" and h >= 8.0 and h < 18.2 else 0.0
		"banque": return 0.85 if s != 0 and Telephone.fete(j) == "" and h >= 7.75 and h < (17.0 if s != 6 else 12.5) else 0.0
		"bureaux": return 0.85 if s in [1, 2, 3, 4, 5] and Telephone.fete(j) == "" and h >= 7.5 and h < 18.0 else 0.0
		"hopital": return 1.0 if h >= 6.5 and h < 21.0 else 0.5
		"aeroport", "tour": return 1.0 if h >= 5.0 and h < 23.0 else 0.35
		"hangar": return 1.0 if h >= 6.0 and h < 21.0 else 0.2
		"palais", "marche": return 0.9 if h >= 8.0 and h < 18.5 else 0.0
		"hotel": return 1.0 if h >= 6.0 and h < 23.0 else 0.4
		"sport": return 0.0 if h < 5.5 or h > 22.5 else 1.0 if h > 16.5 or h < 9.0 else 0.6
	return 1.0
const HORAIRES := {"palais": "ouvre de 8 h à 18 h 30", "marche": "ouvre de 8 h à 18 h 30", "restaurant": "ouvre à 10 h 30", "maquis": "ouvre à 10 h", "paillote": "ouvre à 9 h", "lounge": "ouvre à 18 h", "ecole": "cours de 7 h à 12 h et de 15 h à 17 h, du lundi au vendredi", "ceet": "ouvre de 7 h 30 à 12 h et de 14 h 30 à 17 h 30, en semaine", "yas": "ouvre à 8 h, du lundi au samedi", "banque": "ouvre de 7 h 45 à 17 h, samedi matin aussi", "bureaux": "ouvre de 7 h 30 à 18 h, en semaine", "sport": "ouvre de 5 h 30 à 22 h 30"}

# ------------------------------------------------------------------ chargement autour du joueur
func _process(dt: float) -> void:
	if not _a_garer.is_empty(): _garer_une.callv(_a_garer.pop_front())
	_im += 1; var p: Vector3 = jeu.foyer(); var pied: bool = jeu.pieton.actif; if _im % 10 == 1: _charger(p)
	if _im % 20 == 3: _lampes(p)
	for x: Array in _suite.duplicate():
		x[0] -= dt
		if x[0] <= 0:
			_suite.erase(x); var f: Callable = x[1]
			if x.size() < 3 or is_instance_valid(x[2]): f.call()
	_lancer(dt); _tournee = maxf(0.0, _tournee - dt)
	if pied and _im % 6 == 0: _proposer()
	elif not pied and not offre.is_empty(): offre = {}
	if _menu and _menu.visible:
		_menu.scale = Vector2.ONE * jeu.hud._k; _menu.size = Vector2.ZERO; _menu.position = Vector2(jeu.hud.size.x / 2 - _menu.size.x * jeu.hud._k / 2, jeu.hud.size.y * 0.30); if not pied: fermer()
	_dit -= dt
	if _dit <= 0 and ici and not _vus.is_empty():
		_dit = randf_range(4.0, 9.0); var h: Hote = _vus.pick_random(); if DITS.has(h.role) and Vector3(h.ou.x, 0, h.ou.z).distance_to(Vector3(p.x, 0, p.z)) < 9.0 and h.g.pos.distance_to(Vector2(p.x, p.z)) > 0.7: jeu.hud.dire(h.g, DITS[h.role].pick_random())

func _charger(p: Vector3) -> void:
	var av := ici; ici = null; var n := 0
	for l in lieux:
		if absf(l.tr.origin.x - p.x) > 260.0 or absf(l.tr.origin.z - p.z) > 260.0:
			if l.corps or l.dedans: _vider(l, true)
			continue
		var q: Vector3 = l.inv * p; var c := Vector2(q.x, q.z); l.ecart = c.distance_to(c.clamp(l.cadre.position, l.cadre.end))
		if l.ecart < 130.0 and l.corps == null: _corps(l); n += 1
		if l.ecart < (34.0 if jeu.pieton.actif else 24.0) and p.y < 60.0:
			if l.dedans == null and n < 2: _ouvrir(l); n += 2
		elif l.ecart > 46.0 and l.dedans: _vider(l, false)
		if l.ecart <= 0.3: ici = l
	if ici and ici != av and jeu.pieton.actif: var ouv := affluence(ici.genre, temps()) > 0; jeu.hud.annoncer(ici.nom + ("" if ouv or not HORAIRES.has(ici.genre) else " · " + HORAIRES[ici.genre]))
	if jeu.pieton.actif and ici:
		var r := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.7, p + Vector3.UP * 6.0, 2 | 32); abrite = not get_world_3d().direct_space_state.intersect_ray(r).is_empty()
	else: abrite = false
	_clos = clampi(_clos + (1 if abrite else -1), 0, 6)
	if clos != (_clos > (1 if clos else 4)): clos = not clos; jeu.reglage()
	if jeu.pret and not _reserve.is_empty() and _im % 40 == 1: var nom: String = _reserve.pop_back(); if ResourceLoader.exists("res://modeles/kit/%s.glb" % nom): Matieres.maille(nom) # préparés un par un : pas d'à-coup en arrivant

func _corps(l: Lieu) -> void: # les vrais obstacles : murs, tables, comptoirs ; les plafonds n'arrêtent que la vue
	l.corps = StaticBody3D.new(); l.corps.collision_layer = 2; l.corps.collision_mask = 0; l.corps.transform = l.tr; var haut := StaticBody3D.new(); haut.collision_layer = 32; haut.collision_mask = 0
	boites(l.corps, haut, l.fiche.murs, Transform3D()); l.corps.add_child(haut); add_child(l.corps)
static func boites(bas: Node3D, haut: Node3D, murs: Array, t: Transform3D) -> void:
	for m: Array in murs:
		var s := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(maxf(0.04, m[3] - m[0]), maxf(0.04, m[4] - m[1]), maxf(0.04, m[5] - m[2])); s.shape = b; s.transform = t * Transform3D(Basis(Vector3.UP, m[7]) if m.size() > 7 else Basis(), Vector3(m[0] + m[3], m[1] + m[4], m[2] + m[5]) / 2); (haut if int(m[6]) == 1 else bas).add_child(s)

func _ouvrir(l: Lieu) -> void:
	l.dedans = MeshInstance3D.new(); l.dedans.transform = l.tr; l.dedans.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; l.dedans.layers = 2
	if ResourceLoader.exists("res://modeles/kit/i_%s.glb" % l.modele):
		l.dedans.mesh = Matieres.maille("i_" + l.modele); l.mat = _mats.pop_back() if _mats else Matieres.piece(); for i in l.dedans.mesh.get_surface_count(): l.dedans.set_surface_override_material(i, l.mat)
		l.dedans.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	elif l.fiche.has("niveaux") and Etages.pret(): l.mat = _mats.pop_back() if _mats else Matieres.piece()
	if l.coque: # les lampes éclairent aussi la terrasse et la façade
		l.mur = _murs.pop_back() if _murs else Matieres.piece(); l.mur.set_shader_parameter("occlusion", 1.0); l.mur.render_priority = -2
		for i in l.coque.mesh.get_surface_count(): if l.coque.mesh.surface_get_material(i) == Matieres.shader("bati"): l.coque.set_surface_override_material(i, l.mur)
	add_child(l.dedans); var groupes := {}
	for i in l.fiche.postes.size():
		var q: Array = l.fiche.postes[i]; var h := Hote.new(); h.i = i; h.p = Vector3(q[0], q[1], q[2]); h.cap = q[3]; h.role = q[4]; h.groupe = int(q[5]) if h.role in ["table", "salon", "reunion", "eleve"] else 1000 + i; h.assise = q[6]; h.groupe2 = float(q[5]); var k: String = h.role + str(h.groupe); h.rang = groupes.get(k, 0); groupes[k] = h.rang + 1; h.g.troncon = 0; h.g.dedans = true; h.g.allure = 1.0; h.g.phase = hasard(l.graine, i, 5); l.hotes.append(h)
	for h in l.hotes: h.nb = groupes[h.role + str(h.groupe)]
	var mus: String = {"lounge": "radio_afro", "maquis": "radio_highlife", "paillote": "radio_zouk", "restaurant": "radio_highlife", "villa": "radio_afro"}.get(l.genre, "")
	if mus: l.son = AudioStreamPlayer3D.new(); l.son.set_meta("air", mus); l.son.stream = Meteo.boucle(mus); l.son.unit_size = 5.0 if l.genre == "restaurant" else 9.0; l.son.max_distance = 75; l.son.volume_db = -16.0 if l.genre == "restaurant" else -5.0; l.son.position = l.tr * Vector3(0, 2, -7 if l.genre != "villa" else -52); add_child(l.son)
	if not l.fiche.parc.is_empty(): _garer(l)
	if l.mat and l.fiche.has("niveaux"): l.etages = Etages.new(); l.etages.viv = self; l.etages.l = l; l.etages.jeu = jeu; add_child(l.etages)
	_lampes(jeu.foyer())

func _vider(l: Lieu, tout: bool) -> void:
	if l.etages: l.etages.queue_free(); l.etages = null
	if l.dedans:
		if l.coque: for i in l.coque.mesh.get_surface_count(): l.coque.set_surface_override_material(i, null)
		if l.mat: _mats.append(l.mat)
		if l.mur: _murs.append(l.mur) # gardées pour le prochain lieu
		l.dedans.queue_free(); l.dedans = null; l.mat = null; l.mur = null; l.hotes.clear()
	if l.son: l.son.queue_free(); l.son = null
	for a: Array in l.autos: if a[2]: a[2].queue_free()
	l.autos.clear()
	if tout and l.corps: l.corps.queue_free(); l.corps = null

func reserver() -> void:
	_reserve.clear(); for l in lieux: if not "i_" + l.modele in _reserve: _reserve.append("i_" + l.modele)
	for n: String in Etages.fiches(): _reserve.push_front("q_" + n)
## Tous les modèles d'intérieur d'un coup, avant la partie (ensuite, « _process » n'a plus rien à préparer).
func tout_preparer() -> void:
	while not _reserve.is_empty():
		var t := Time.get_ticks_msec()
		while not _reserve.is_empty() and Time.get_ticks_msec() - t < 60:
			var nom: String = _reserve.pop_back(); if ResourceLoader.exists("res://modeles/kit/%s.glb" % nom): Matieres.maille(nom)
		await get_tree().process_frame
## Les pièces viennent d'arriver : elles se préparent une à une, et les lieux déjà ouverts sont refaits avec leurs meubles.
func meubler() -> void:
	reserver()
	for l in lieux:
		if l.dedans == null: continue
		if l.son and l.son.stream == null: l.son.stream = Meteo.boucle(l.son.get_meta("air"))
		if l.mat == null: _vider(l, false); _ouvrir(l)
		elif not l.fiche.parc.is_empty() and l.autos.is_empty(): _garer(l)

## Le garage : toutes les voitures du jeu, chacune à sa place.
const TEINTES := ["#c8102e", "#f2f2f2", "#17181c", "#1f4fa0", "#e86a10", "#c9b48a", "#8fa3ad", "#3d5a45", "#f2c21a", "#5b1f6a"]
func _garer(l: Lieu) -> void:
	if not ResourceLoader.exists("res://modeles/kit/g_t2.glb"): return # version web : pas encore téléchargé
	var v: Array = Voiture.fiches().filter(func(f: Dictionary) -> bool: return f.cle not in ["bus", "camion"]); _a_garer.clear()
	for k in l.fiche.parc.size(): _a_garer.append([l, v, k])
var _a_garer: Array = [] # une voiture par image : pas d'à-coup
## Les voitures du garage reçoivent la lumière des rampes, et leurs vitres ne s'allument pas la nuit comme celles des maisons.
var _verni: ShaderMaterial
func _vernis() -> ShaderMaterial:
	if _verni == null: _verni = Matieres.piece(); _verni.render_priority = 0; _verni.set_meta("voiture", true); _verni.set_shader_parameter("nuit", 0.0)
	return _verni
func _garer_une(l: Lieu, v: Array, k: int) -> void:
	if l.dedans == null: return
	var q: Array = l.fiche.parc[k]; var f: Dictionary = v[k % v.size()]
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Matieres.maille("g_" + f.cle); mm.instance_count = 1; var c := Color(str(f.get("teintes", f.get("couleur", TEINTES[k % 10])))) if k < v.size() and not f.get("teintes", "") is Array else Color(TEINTES[(k * 3) % 10]); mm.set_instance_transform(0, Transform3D.IDENTITY); mm.set_instance_color(0, Color.WHITE); mm.set_instance_custom_data(0, c.srgb_to_linear()); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.transform = l.tr * Transform3D(Basis(Vector3.UP, q[2] + PI), Vector3(q[0], 0.02, q[1])); mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; mi.material_override = _vernis(); mi.layers = 2; mi.visibility_range_end = 45.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); l.autos.append([f, c, mi, q])
	var co := StaticBody3D.new(); co.collision_layer = 2; co.collision_mask = 0; var fo := CollisionShape3D.new(); var bo := BoxShape3D.new(); var g: Array = f.boite; bo.size = Vector3(2.0 * (0.34 if f.has("penche") else float(f.get("demi_l", 0.93))), float(g[5]) - 0.12, float(g[4]) - float(g[1])); fo.shape = bo; fo.position = Vector3(0, bo.size.y * 0.5 + 0.10, (float(g[4]) + float(g[1])) * 0.5); co.add_child(fo); mi.add_child(co) # on ne traverse pas la tôle
func _montrer(a: Array, on: bool) -> void: a[2].visible = on; (a[2].get_child(0) as StaticBody3D).collision_layer = 2 if on else 0

## Les lampes du lieu le plus proche éclairent la pièce et les gens.
func _lampes(p: Vector3) -> void:
	var m := 12; var mieux: Lieu = null; var t := Time.get_ticks_msec() * 0.001
	for l in lieux:
		if l.dedans == null or l.mat == null and l.fiche.lampes.is_empty(): continue
		if mieux == null or l.ecart < mieux.ecart: mieux = l
		if l.mat or l.mur: _eclairer(l, p, m, t, [l.mat, l.mur, _verni if not l.autos.is_empty() else null].filter(func(x: ShaderMaterial) -> bool: return x != null))
	if mieux and mieux.ecart < 12.0: _eclairer(mieux, p, m, t, _matieres_gens())
	else: for x: ShaderMaterial in _matieres_gens(): x.set_shader_parameter("nb_lampes", 0)
var _gm: Array = []
func _matieres_gens() -> Array:
	if _gm.is_empty(): var c := Corps.tous(); for n: String in c: _gm.append(c[n][0].surface_get_material(0))
	return _gm
func _eclairer(l: Lieu, p: Vector3, m: int, t: float, mats: Array) -> void:
	var o: Vector3 = l.inv * p; var q: Array = l.etages.eclairage(o, m) if l.etages else l.fiche.lampes.duplicate(); 
	if l.etages == null: q.sort_custom(func(a: Array, b: Array) -> bool: return o.distance_squared_to(Vector3(a[0], a[1], a[2])) < o.distance_squared_to(Vector3(b[0], b[1], b[2]))); 
	q = q.slice(0, m); var a := PackedVector4Array(); var b := PackedVector4Array(); var ouv := affluence(l.genre, temps()) > 0 or l.genre == "villa"; var k := (1.5 + 2.1 * float(jeu.nuit)) * (1.0 if ouv else 0.30) * (0.7 if l.etages else 1.0)
	for x: Array in q: var w: Vector3 = l.tr * Vector3(x[0], x[1], x[2]); a.append(Vector4(w.x, w.y, w.z, x[3] * k * (1.9 if l.genre == "lounge" else 1.0) * (1.0 if int(x[8]) == 0 else 0.65 + 0.35 * sin(t * 2.6 + x[8] * 2.1)))); var c := Color(x[4], x[5], x[6]); c = c.lerp(Color.WHITE, 0.42 if c.r > 0.9 and c.b > 0.1 else 0.12); b.append(Vector4(c.r, c.g, c.b, maxf(x[7], 0.1) * (7.0 if l.genre == "lounge" else 2.2)))
	while a.size() < 18: a.append(Vector4.ZERO); b.append(Vector4.ZERO)
	for s: ShaderMaterial in mats: s.set_shader_parameter("lampes", a); s.set_shader_parameter("teintes", b); s.set_shader_parameter("nb_lampes", q.size())

## Hauteur du sol sous les pieds : étages, escaliers, fond de la piscine.
func hauteur(p: Vector3) -> float:
	if ici == null and not _pres(p): return 0.02
	var l := ici if ici else _pres_l; var q: Vector3 = l.inv * p; var pas := 1.7 if p.y < -0.3 else 0.55
	if l.etages: var e := l.etages.hauteur(q); if e < INF: return e
	var h := sol_de(l.fiche.sols, q, pas); return h if h > -5.0 else 0.02
static func sol_de(sols: Array, q: Vector3, pas: float) -> float: # pas négatif : sans limite de marche
	var h := -9.0
	for s: Array in sols:
		if q.x < s[0] or q.x > s[2] or q.z < s[1] or q.z > s[3]: continue
		var y: float = s[4]; if int(s[6]) == 1: y = lerpf(s[4], s[5], (q.x - s[0]) / (s[2] - s[0]))
		elif int(s[6]) == 2: y = lerpf(s[5], s[4], (q.z - s[1]) / (s[3] - s[1]))
		if (pas < 0.0 or y <= q.y + pas) and y > h: h = y
	return h
var _pres_l: Lieu
func _pres(p: Vector3) -> bool:
	_pres_l = null
	for l in lieux: if l.corps and l.ecart < 12.0: var q: Vector3 = l.inv * p; if l.cadre.grow(1.0).has_point(Vector2(q.x, q.z)): _pres_l = l; return true
	return false

# ------------------------------------------------------------------ chemins entre la porte, le bar et les places
const C := 0.3
func _grille(l: Lieu) -> Array:
	if not _grilles.has(l.modele):
		var r := l.cadre.grow(3.0); for e: Array in l.fiche.entrees: r = r.expand(Vector2(e[0], e[1])).grow(0.5)
		var g := AStarGrid2D.new(); g.region = Rect2i(0, 0, ceili(r.size.x / C), ceili(r.size.y / C)); g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; g.update()
		for m: Array in l.fiche.murs:
			if int(m[6]) == 1 or m[1] > 1.5 or m[4] < 0.45: continue
			g.fill_solid_region(Rect2i(Vector2i(((Vector2(m[0] - 0.22, m[2] - 0.22) - r.position) / C).round()), Vector2i.ONE).merge(Rect2i(Vector2i(((Vector2(m[3] + 0.22, m[5] + 0.22) - r.position) / C).round()) - Vector2i.ONE, Vector2i.ONE)).intersection(g.region), true)
		_grilles[l.modele] = [g, r.position]
	return _grilles[l.modele]
func _case(g: AStarGrid2D, o: Vector2, p: Vector2) -> Vector2i:
	var c := Vector2i(((p - o) / C).floor()); var mieux := c; var m := INF
	for x in range(-6, 7):
		for y in range(-6, 7): var k := c + Vector2i(x, y); if g.is_in_boundsv(k) and not g.is_point_solid(k): var d := (Vector2(k) * C + Vector2(C, C) / 2 + o).distance_squared_to(p); if d < m: m = d; mieux = k
	return mieux
func chemin(l: Lieu, cle: String, a: Vector2, b: Vector2) -> Array: # [points, longueurs cumulées]
	var k := l.modele + cle
	if not _chemins.has(k):
		var q := _grille(l); var g: AStarGrid2D = q[0]; var c0 := _case(g, q[1], a); var c1 := _case(g, q[1], b); var pts := PackedVector2Array([a]); if g.is_in_boundsv(c0) and g.is_in_boundsv(c1): for c: Vector2i in g.get_id_path(c0, c1, true): pts.append(Vector2(c) * C + Vector2(C, C) / 2 + q[1])
		pts.append(b)
		for n in 2: for i in range(1, pts.size() - 1): pts[i] = pts[i] * 0.5 + (pts[i - 1] + pts[i + 1]) * 0.25
		var cu := PackedFloat32Array([0.0]); for i in range(1, pts.size()): cu.append(cu[i - 1] + pts[i].distance_to(pts[i - 1]))
		_chemins[k] = [pts, cu]
	return _chemins[k]
func _sur(c: Array, s: float) -> Array: # position et direction à une distance donnée
	var cu: PackedFloat32Array = c[1]; var i := clampi(cu.bsearch(s), 1, cu.size() - 1); var a: Vector2 = c[0][i - 1]; var b: Vector2 = c[0][i]; return [a.lerp(b, clampf((s - cu[i - 1]) / maxf(0.001, cu[i] - cu[i - 1]), 0.0, 1.0)), b - a]
func _marche(l: Lieu, h: Hote, c: Array, s: float, retour: bool, y := 0.05) -> void:
	var q := _sur(c, s); var d: Vector2 = -q[1] if retour else q[1]; h.la = true; h.bouge = true; h.anim = "marche"; h.ou = l.tr * Vector3(q[0].x, y, q[0].y); h.vers = l.a + atan2(-d.x, -d.y)

# ------------------------------------------------------------------ ce que fait chacun à l'instant t
func _seance(l: Lieu, h: Hote, t: float, duree: float) -> Array: # [temps écoulé, durée, numéro, ouverte]
	var k0 := hasard(l.graine, h.groupe, 7); var T := duree * (0.85 + 0.4 * k0); var k := floori((t + k0 * T) / T); var u := t + k0 * T - k * T; return [u, T, k, hasard(l.graine + k * 13, h.groupe, k) < affluence(l.genre, t - u) and affluence(l.genre, t - u) > 0]
func _place(l: Lieu, h: Hote, anim: String, dy := 0.0, dcap := 0.0) -> void:
	h.la = true; h.bouge = false; h.anim = anim; h.ou = l.tr * (h.p + Vector3.UP * (dy + (h.assise - 0.46 if h.assise > 0.0 and anim.begins_with("assis") else 0.0))); h.vers = l.a + h.cap + dcap
func _tirage(l: Lieu, h: Hote, t: float, pas: float, choix: Array) -> String: return choix[int(hasard(l.graine + h.i, floori((t + h.i * 2.3) / pas), 3) * 0.999 * choix.size())]
func _habiller(l: Lieu, h: Hote, k: int) -> void:
	if h.tour == k: return
	h.tour = k; var a := hasard(l.graine + k, h.i, 11); var g := h.g; g.graine = hasard(k, h.i, l.graine); g.teint = 0.25 + 0.7 * hasard(h.i, k, 21)
	match h.role:
		"eleve", "couloir", "cour": g.modele = "ecolier" if a < 0.62 else "chemise" if a < 0.82 else "tresses"; g.graine = 0.008
		"serveur", "barman", "caisse", "videur", "accueil", "guichet": g.modele = "gaillard" if h.role == "videur" else "chemise" if a < 0.5 else "tresses"; g.graine = {"videur": 0.845, "guichet": 0.305 if l.genre == "yas" else 0.008}.get(h.role, 0.008)
		"prof", "employe", "controle", "reunion": g.modele = "chemise" if a < 0.6 else "femme"; g.graine = fmod(g.graine, 0.1) if a < 0.6 and g.graine < 0.6 else g.graine
		"gardien": g.modele = "gaillard"; g.graine = 0.845
		"technicien": g.modele = "gaillard" if a < 0.5 else "homme"; g.graine = 0.55
		"jardinier", "cuisine": g.modele = "homme" if h.role == "jardinier" else "femme"
		_: g.modele = HABITS[int(a * 9.99)]
	g.dpos = Vector2.INF; g.derniere = ""; g.fondu = 0.0

func _jouer(l: Lieu, h: Hote, t: float, heure: float, af: float) -> void:
	if l.etages and (h.piece or h.role in ["passage", "coureur", "foot", "ballon", "baigneur", "cour"]): l.etages.jouer(h, t, heure, af); return
	h.la = false; h.objet = ""; if h.pris: return
	match h.role:
		"table", "comptoir", "salon", "danse", "attente", "client", "curieux", "visiteur", "bain", "debout":
			if h.role == "danse" and (heure > 4.6 and heure < (21.0 if l.genre == "lounge" else 18.0)): return
			if h.role == "bain" and (heure < 9.0 or heure > 18.2): return
			var s := _seance(l, h, t, {"danse": 130.0, "bain": 150.0, "client": 42.0, "curieux": 48.0, "attente": 70.0, "visiteur": 75.0}.get(h.role, 84.0)); if not s[3]: return
			if h.nb > 1 and h.rang >= 1 + int(hasard(l.graine, h.groupe, s[2] + 40) * h.nb): return
			_habiller(l, h, s[2]); var e: Array = l.fiche.entrees[0]; var c := chemin(l, "e%d" % h.i, Vector2(e[0], e[1]), Vector2(h.p.x, h.p.z)); var long: float = c[1][c[1].size() - 1]; var u: float = s[0] - h.rang * 1.2; var r: float = s[1] - s[0] - (h.nb - h.rang) * 0.9; var D := long / 1.35
			if u < 0 or r < 0: return
			if u < D: _marche(l, h, c, u * 1.35, false, h.p.y); return
			if r < D: _marche(l, h, c, r * 1.35, true, h.p.y); return
			var v := u - D; var b: float = s[1] - 2 * D
			match h.role:
				"danse": _place(l, h, "danse_%d" % (1 + int(hasard(h.i, floori(t / 14.0), 9) * 3.99)), 0.0, 0.5 * sin(t * 0.21 + h.i)); h.ou += Vector3(sin(t * 0.5 + h.i * 2.0), 0, cos(t * 0.43 + h.i)) * 0.22; h.bouge = true
				"bain": _place(l, h, "leve"); h.ou.y = l.tr.origin.y + h.p.y + h.assise
				"client", "debout": _place(l, h, _tirage(l, h, t, 7.0, ["repos", "parle", "explique", "ecran", "repos_hanche"]))
				"curieux": _place(l, h, _tirage(l, h, t, 9.0, ["ecran", "repos_hanche", "parle", "repos_bras"]))
				"attente", "visiteur": _place(l, h, _tirage(l, h, t, 11.0, ["assis", "assis", "assis_parle"]))
				_:
					var x: String; var manger := l.genre in ["restaurant", "paillote"] and h.role == "table"
					if _tournee > 0 and l == ici: x = "assis_applaudit"
					elif manger and v > 0.20 * b and v < 0.62 * b: x = _tirage(l, h, t, 9.0, ["assis_mange", "assis_mange", "assis_mange", "assis_parle"]); h.objet = "plat"
					elif v < 0.10 * b: x = "assis_parle" if h.rang % 2 == 0 else "assis"
					else: x = _tirage(l, h, t, 6.5, ["assis_parle", "assis_boit", "assis_rit", "assis", "assis_boit", "assis_parle"]); h.objet = "verre"
					_place(l, h, x)
		"serveur":
			if af <= 0: return
			_habiller(l, h, 0); var k := floori(t / 46.0 + h.i * 0.31); var u := (t / 46.0 + h.i * 0.31 - k) * 46.0; var buts := l.hotes.filter(func(x: Hote) -> bool: return x.role in ["table", "salon"] and x.la and not x.bouge); _place(l, h, "repos")
			if not l.tables.has(h.i) or l.tables[h.i][0] != k: l.tables[h.i] = [k, buts[int(hasard(k, h.i, 2) * 0.999 * buts.size())] if buts.size() else null]
			var z: Hote = l.tables[h.i][1]; if z == null: return
			var c := chemin(l, "s%d_%d" % [h.i, z.i], Vector2(h.p.x, h.p.z), Vector2(z.p.x, z.p.z)); var long: float = maxf(0.5, c[1][c[1].size() - 1] - 0.95); var vit := maxf(1.25, long / 17.0); var D := long / vit
			if u < D: _marche(l, h, c, u * vit, false, h.p.y); h.objet = "main"
			elif u < D + 6.0: _marche(l, h, c, long, false, h.p.y); h.anim = "parle" if u > D + 1.5 else "caisse"
			elif u < 2 * D + 6.0: _marche(l, h, c, long - (u - D - 6.0) * vit, true, h.p.y)
		"barman", "caisse", "cuisine", "dj", "videur", "accueil", "guichet":
			if l.genre == "villa" and (heure < 6.0 or heure > 21.0) or l.genre != "villa" and af <= 0 and not (h.role == "accueil" and heure > 7.0 and heure < 17.0 and affluence(l.genre, t - 90.0) > 0): return
			_habiller(l, h, floori(t / 1440.0)); _place(l, h, {"dj": _tirage(l, h, t, 8.0, ["caisse", "encourage", "danse_1", "caisse"]), "videur": "repos_bras", "cuisine": "caisse"}.get(h.role, _tirage(l, h, t, 7.0, ["caisse", "caisse", "parle", "repos"])))
		"employe", "controle", "eleve", "prof":
			if af <= 0 or hasard(l.graine + h.i, floori(t / 1440.0), 4) > 0.86 and h.role != "prof": return
			if l.genre == "ecole" and h.role != "employe" and heure >= 9.75 and heure < 10.25: return
			_habiller(l, h, 0 if h.role == "eleve" else floori(t / 1440.0))
			if h.role == "prof":
				var y := _tirage(l, h, t, 13.0, ["tableau", "explique", "parle", "explique", "repos_hanche"]); _place(l, h, y, 0.0, PI if y == "tableau" else 0.0)
				if y == "tableau": h.ou += Basis(Vector3.UP, h.vers) * Vector3(0, 0, -0.42)
			elif h.role == "eleve": _place(l, h, _tirage(l, h, t, 8.0, ["assis_ecrit", "assis_ecrit", "assis", "assis_ecrit", "assis_main", "assis", "assis_ecrit", "assis_parle"]))
			else: _place(l, h, _tirage(l, h, t, 12.0, ["assis_tape", "assis_tape", "assis_tape", "assis_parle", "assis_tape", "assis_boit"]))
		"reunion":
			if af <= 0 or hasard(l.graine, floori(heure), floori(t / 1440.0)) > 0.65: return
			_habiller(l, h, floori(t / 60.0)); _place(l, h, _tirage(l, h, t, 8.0, ["assis", "assis_parle", "assis_ecrit", "assis"]))
		"voyageur":
			var k := floori(t / 90.0 + hasard(h.i, 3, l.graine)); if hasard(l.graine + h.i, k, 6) > 0.72 * af: return
			_habiller(l, h, k); _place(l, h, _tirage(l, h, t, 9.0, ["assis", "assis_parle", "assis", "assis_tape"] if h.assise > 0 else ["repos", "ecran", "repos_hanche", "parle", "repos_bras"]))
		"marcheur": # il va et vient le long du hall
			if af <= 0: return
			_habiller(l, h, floori(t / 240.0)); var lg := maxf(6.0, float(h.groupe2)); var u := fposmod(t * 1.25 + h.i * 17.0, lg * 2.0); var x := u if u < lg else lg * 2.0 - u; _place(l, h, "marche", 0.0, 0.0 if u < lg else PI); h.ou += l.tr.basis * Basis(Vector3.UP, h.cap) * Vector3(0, 0, -x); h.bouge = true
		"technicien":
			if heure < 6.0 or heure > 21.0: return
			_habiller(l, h, h.i); _place(l, h, _tirage(l, h, t, 9.0, ["caisse", "explique", "ecran", "repos_hanche", "caisse"]))
		"couloir", "cour":
			if af <= 0 or heure < 9.75 or heure >= 10.25: return
			_habiller(l, h, 0); _place(l, h, _tirage(l, h, t, 7.0, ["parle", "repos", "explique", "repos_hanche", "applaudit"]))
		"gardien": _habiller(l, h, 0); _place(l, h, _tirage(l, h, t, 15.0, ["repos", "repos_hanche", "repos_bras", "ecran"]))
		"jardinier":
			if heure < 6.5 or heure > 17.5: return
			_habiller(l, h, h.i); _place(l, h, _tirage(l, h, t, 10.0, ["caisse", "caisse", "repos_hanche"])); var w := floori(t / 40.0); h.ou += l.tr.basis * Vector3(sin(w * 2.1 + h.i), 0, 0) * 2.2
		"ami":
			if not (heure >= 16.0 and heure < 19.0 or Telephone.jour_semaine(jeu.jour) in [0, 6] and heure >= 9.0 and heure < 12.0): return
			_habiller(l, h, floori(t / 1440.0)); var k := floori(t / 5.0); var tireur := k % 4 == h.i % 4; var u := t / 5.0 - k; var a := k * 1.3 + h.i * 1.571; var ou := h.p + Vector3(sin(a) * 1.5, 0, cos(a) * 1.5); var a0 := (k - 1) * 1.3 + h.i * 1.571; var d := h.p + Vector3(sin(a0) * 1.5, 0, cos(a0) * 1.5); _place(l, h, "trot" if u < 0.32 else "encourage" if tireur else "repos_hanche"); h.ou = l.tr * d.lerp(ou, smoothstep(0.0, 0.32, u)); h.bouge = true; var vise := (ou - d) if u < 0.32 else Vector3(45.6, 0, -13) - ou; h.vers = l.a + atan2(-vise.x, -vise.z)
			if tireur and u >= 0.34 and _balles.is_empty() and l.ecart < 20.0: lancer("ballon_b", h.ou + Vector3.UP * 2.0, l.tr * Vector3(45.62, 3.05, -13), 1.5, 1.1)
		"fete", "fete_assis":
			if not (Telephone.jour_semaine(floori((t - 300.0) / 1440.0)) == 6 and (heure >= 20.0 or heure < 2.0)): return
			_habiller(l, h, floori((t - 300.0) / 1440.0)); _place(l, h, _tirage(l, h, t, 7.0, ["assis_boit", "assis_rit", "assis_parle"]) if h.assise > 0 else "danse_%d" % (1 + int(hasard(h.i, floori(t / 14.0), 9) * 3.99))); h.objet = "verre" if h.assise > 0 else ""

## Appelé par Vie juste avant de compter ses passants : les gens des lieux sont dessinés avec les mêmes corps.
func dessiner(dt: float) -> void:
	var t := temps(); var heure: float = jeu.horloge; var p: Vector3 = jeu.foyer(); var f := Vector2(p.x, p.z); var v: Vie = jeu.vie; _nb.p_plat = 0; _nb.p_verre = 0; _vus.clear()
	for l in lieux:
		if l.hotes.is_empty(): continue
		var af := affluence(l.genre, t); var loin := 19.0 if l.genre == "ecole" else 38.0
		if l.son and l.son.stream: var joue := af > 0 and (l.genre != "villa" or l.hotes.any(func(h: Hote) -> bool: return h.role == "fete" and h.la)); if joue != l.son.playing: l.son.playing = joue
		for h in l.hotes:
			if h.bouge or not h.la and _im % 8 == h.i % 8 or _im % 24 == h.i % 24: _jouer(l, h, t, heure, af)
			if not h.la or l.etages and not l.etages.vu(h): continue
			h.g.pos = Vector2(h.ou.x, h.ou.z); var d := h.g.pos.distance_to(f); if d > (loin if h.piece or h.role == "passage" or not l.etages else 60.0): continue
			if h.role == "bain": h.g.etat = 2; h.g.t = 0.0
			h.g.cap = h.vers; v._dessiner(h.g, h.g.pos, h.vers, h.anim, 1.0, dt, h.ou.y)
			if d < 11.0: _vus.append(h)
			if d < 16.0 and h.objet != "": _poser(h.objet, h.g, l, h)
	var pi: Pieton = jeu.pieton; if pi.pose.has("objet") and pi.pose.objet != "": _poser(pi.pose.objet, pi.corps, pi.pose.lieu, pi.pose.hote if pi.pose.has("hote") else null)
	for n: String in _nb: v._compter(_mm[n], mini(_nb[n], 140))
func _poser(quoi: String, g: Vie.Passant, l: Lieu, h: Hote) -> void:
	if quoi == "main" or quoi == "verre" and g.derniere in ["assis_boit", "boit", "trinque"]: # tenu dans la main droite
		var m := g.place * Corps.os(g.modele, int(g.rang_l), 9).origin; _mettre("p_plat" if quoi == "main" else "p_verre", m + Vector3(0, 0.03 if quoi == "main" else -0.05, 0) + Basis(Vector3.UP, g.cap) * Vector3(0, 0, -0.06), g.cap); return
	var y := (h.p.y if h else g.place.origin.y) + 0.765; var av := 0.50
	if h and h.assise > 0.6: y = h.p.y + (1.10 if l.genre != "paillote" else 1.185); av = 0.56
	elif l and l.genre == "lounge": y = h.p.y + 0.47 if h else y; av = 0.95
	var o := Vector3(g.pos.x, y, g.pos.y) + Basis(Vector3.UP, g.cap) * Vector3(0.0 if quoi == "plat" else 0.14, 0, -av); _mettre("p_plat" if quoi == "plat" else "p_verre", o, g.cap)
	if quoi == "plat": _mettre("p_verre", o + Basis(Vector3.UP, g.cap) * Vector3(0.2, 0, -0.08), g.cap)
func _mettre(n: String, o: Vector3, cap: float) -> void:
	if _nb[n] >= 140: return
	_mm[n].set_instance_transform(_nb[n], Transform3D(Basis(Vector3.UP, cap), o)); _mm[n].set_instance_custom_data(_nb[n], Color(1, 1, 1, 0.5)); _nb[n] += 1

# ------------------------------------------------------------------ balles
func lancer(n: String, de: Vector3, vers: Vector3, haut: float, duree: float, fin := Callable()) -> void: _balles.append([_mm[n], de, vers, haut, duree, 0.0, fin]); _mm[n].visible = true
func _lancer(dt: float) -> void:
	for b: Array in _balles.duplicate():
		b[5] += dt; var x := minf(b[5] / b[4], 1.0); b[0].position = b[1].lerp(b[2], x) + Vector3.UP * b[3] * 4.0 * x * (1.0 - x); b[0].rotation = Vector3(b[5] * 9.0, 0, 0)
		if x >= 1.0:
			_balles.erase(b); if b[6].is_valid(): b[6].call()
			if b[2].y > 0.4 and b[3] > 0: lancer_sol(b[0], b[2])
			else: b[0].visible = false
func lancer_sol(m: MeshInstance3D, o: Vector3) -> void: _balles.append([m, o, Vector3(o.x + randf_range(-0.6, 0.6), 0.14, o.z + randf_range(-0.6, 0.6)), 0.0, 0.55, 0.0, Callable()])

# ------------------------------------------------------------------ les gestes du joueur
func _proposer() -> void:
	offre = {}; var pi: Pieton = jeu.pieton; if pi.ko or pi.nage or _menu and _menu.visible: return
	if ici: _proposer_ici(pi)
	if offre.is_empty() and pi.pose.is_empty() and pi._vers_eau == Vector3.ZERO and pi.eau_proche()[0] != Vector3.ZERO: offre = {texte = "Nager", genre = "nager", lieu = ici}
	if offre.is_empty() and pi.pose.is_empty(): offre = jeu.avions.proposer(pi)
func _proposer_ici(pi: Pieton) -> void:
	var l := ici; var p: Vector3 = l.inv * pi.global_position
	if not pi.pose.is_empty():
		var q: Dictionary = pi.pose
		if q.genre == "table" and PRIX.has(l.genre) and not q.get("servi", false): offre = {texte = "Commander", genre = "menu", lieu = l}
		elif q.genre == "danse": offre = {texte = "Changer de danse", genre = "danse2", lieu = l}
		elif q.genre == "classe": offre = {texte = "Lever la main", genre = "main", lieu = l}
		elif q.genre == "table": offre = {texte = "Trinquer", genre = "trinquer", lieu = l}
		return
	var m := 1.35
	for a: Array in (l.etages.actions if l.etages else l.fiche.actions):
		if absf(a[2] - p.y) > 0.8: continue
		var d := Vector2(a[1] - p.x, a[3] - p.z).length(); if d < m: m = d; offre = {texte = a[5], genre = a[0], lieu = l, ou = Vector3(a[1], a[2], a[3]), cap = a[4], extra = a[6], salle = a[7] if a.size() > 7 else null}
	for a: Array in l.autos:
		if a[2].visible and Vector2(a[3][0] - p.x, a[3][1] - p.z).length() < 2.6 and not offre.has("genre"): offre = {texte = "Prendre : " + a[0].nom, genre = "auto", lieu = l, auto = a}
	var ouv := affluence(l.genre, temps()) > 0
	for h in l.hotes:
		if h.la or h.assise <= 0.0 or not h.role in ["table", "comptoir", "salon", "attente", "bain", "film", "visiteur", "repas"]: continue
		var d := Vector2(h.p.x - p.x, h.p.z - p.z).length(); if d < m and absf(h.p.y - p.y) < 0.8: m = d; offre = {texte = "S'asseoir et commander" if PRIX.has(l.genre) and ouv and h.role != "bain" else "S'allonger" if h.role == "bain" else "S'asseoir", genre = "bronzer" if h.role == "bain" else "place", lieu = l, hote = h, ou = h.p, cap = h.cap, extra = h.assise}
	if offre.is_empty():
		for h: Hote in _vus: if not h.bouge and h.g.pos.distance_to(pi.corps.pos) < 1.5 and DITS.has(h.role): offre = {texte = "Parler", genre = "parler", lieu = l, hote = h}; break

func _pose(genre: String, anim: String, o: Dictionary, assise := 0.0) -> void:
	var l: Lieu = o.lieu; var pi: Pieton = jeu.pieton; var w: Vector3 = l.tr * o.ou; pi.poser({genre = genre, anim = anim, ou = w + Vector3.UP * (assise - 0.46 if assise > 0 and anim.begins_with("assis") else 0.0), cap = l.a + float(o.cap), lieu = l, objet = "", retour = pi.global_position, t = 0.0})
	if o.has("hote"): pi.pose.hote = o.hote; o.hote.pris = true; o.hote.la = false

func agir() -> void: # touche F ou bouton
	if offre.is_empty(): return
	var o := offre; var pi: Pieton = jeu.pieton; var l: Lieu = o.lieu; var hud: Hud = jeu.hud; var m: Missions = jeu.missions; offre = {}
	if o.genre == "nager": pi.se_baigner(); return
	if o.genre == "piloter": rideau(jeu.avions.piloter.bind(o.avion)); return
	if l.etages and l.etages.agir(o): return
	var payer := func(prix: int, quoi: String) -> bool:
		if m.argent < prix: hud.annoncer("Il te faut " + Missions.prix(prix)); return false
		m.argent -= prix; hud.annoncer(quoi + " · " + Missions.prix(prix)); jeu.sauver(); return true
	match o.genre:
		"place", "asseoir": _pose("table" if o.genre == "place" else "assis", "assis", o, o.extra); if o.genre == "place" and PRIX.has(l.genre) and affluence(l.genre, temps()) > 0: _carte(l)
		"bar": var libre: Array = l.hotes.filter(func(h: Hote) -> bool: return h.role == "comptoir" and not h.la); if libre.size(): var h: Hote = libre[0]; _pose("table", "assis", {lieu = l, ou = h.p, cap = h.cap, hote = h}, h.assise)
		else: _pose("table", "repos", o)
	match o.genre:
		"bar": if affluence(l.genre, temps()) > 0: _carte(l)
		else: hud.annoncer("Le bar est fermé · " + HORAIRES.get(l.genre, ""))
		"menu": _carte(l)
		"danser": _pose("danse", "danse_1", o)
		"danse2": pi.pose.n = int(pi.pose.get("n", 1)) % 4 + 1; pi.pose.anim = "danse_%d" % pi.pose.n
		"trinquer": pi.pose.anim = "assis_boit" if pi.pose.anim.begins_with("assis") else "trinque"; pi.pose.objet = "verre"; hud.annoncer("Santé !"); _tournee = 2.5; _suite.append([3.4, func() -> void: if not pi.pose.is_empty() and pi.pose.genre == "table": pi.pose.anim = "assis_rit" if pi.pose.anim.begins_with("assis") else "repos"])
		"parler": var h: Hote = o.hote; var r: Vector2 = h.g.pos - pi.corps.pos; pi.corps.cap = atan2(-r.x, -r.y); jeu.vie.acte(pi.corps, "salue", 1.3); hud.dire(h.g, DITS[h.role].pick_random())
		"bronzer": _pose("couche", "leve", o); pi.pose.ou = l.tr * (o.ou + Vector3.UP * float(o.extra))
		"regarder": _pose("vue", "repos_hanche", o)
		"bureau": _pose("bureau", "assis_tape", o, o.extra); _suite.append([6.0, func() -> void: if pi.pose.get("genre", "") == "bureau": m.argent += 1000; jeu.avancer(fposmod(jeu.horloge + 1.0, 24.0)); hud.annoncer("Une heure de travail · +" + Missions.prix(1000))])
		"manger": _pose("repas", "assis_mange", o, o.extra); pi.pose.objet = "plat"; _suite.append([8.0, func() -> void: if pi.pose.get("genre", "") == "repas": pi.pv = 100.0; pi.bilan = 100.0; pi.pose.anim = "assis"; pi.pose.objet = ""; hud.annoncer("Bien mangé !")])
		"dormir": _dormir(o)
		"classe": if affluence("ecole", temps()) > 0: _pose("classe", "assis_ecrit", o, o.extra)
		else: hud.annoncer("Pas de cours maintenant"); _pose("assis", "assis", o, o.extra)
		"main":
			pi.pose.anim = "assis_main"; var pr: Array = l.hotes.filter(func(h: Hote) -> bool: return h.role == "prof" and h.la); pr.sort_custom(func(a: Hote, b: Hote) -> bool: return a.g.pos.distance_to(pi.corps.pos) < b.g.pos.distance_to(pi.corps.pos))
			_suite.append([2.5, func() -> void: if pi.pose.get("genre", "") == "classe": pi.pose.anim = "assis_ecrit"; if pr.size(): hud.dire(pr[0].g, ["Oui, bonne réponse !", "Presque. Réfléchis encore.", "Très bien !"].pick_random())])
		"tableau": _pose("tableau", "tableau", o)
		"facture": if payer.call(2500, "Facture d'électricité payée"): jeu.vie.acte(pi.corps, "parle", 2.5)
		"credit": if payer.call(500, "Crédit téléphone ajouté"): jeu.vie.acte(pi.corps, "ecran", 2.5)
		"panier":
			var c: Vector3 = l.tr * Vector3(o.extra[0], o.extra[1], o.extra[2]); var r := Vector2(c.x, c.z) - pi.corps.pos; pi.corps.cap = atan2(-r.x, -r.y); jeu.vie.acte(pi.corps, "encourage", 0.9); var bon := randf() < 0.68
			lancer("ballon_b", pi.global_position + Vector3.UP * 2.1, c + (Vector3.ZERO if bon else Vector3(randf_range(-0.4, 0.4), 0.15, randf_range(-0.4, 0.4))), 1.5, 1.05, func() -> void: _points += 2 if bon else 0; hud.annoncer("Panier ! %d points" % _points if bon else "Raté !"))
		"but":
			var s := float(o.extra[2]); var c: Vector3 = l.tr * Vector3(float(o.extra[0]) + randf_range(-2.1, 2.1), randf_range(0.3, 1.7), float(o.extra[1]) + s * 0.8); var r := Vector2(c.x, c.z) - pi.corps.pos; pi.corps.cap = atan2(-r.x, -r.y); jeu.vie.acte(pi.corps, "pied", 0.64); var de := pi.global_position + Vector3(r.x, 0, r.y).normalized() * 0.7 + Vector3.UP * 0.12
			_suite.append([0.27, func() -> void: pi._bruit("coup", 1.3); lancer("ballon_f", de, c, 0.25, clampf(r.length() / 17.0, 0.3, 1.2), func() -> void: _buts += 1; hud.annoncer("But ! %d au total" % _buts))])
		"renseigner":
			var h: Hote = null
			for x: Hote in _vus: if x.role == "accueil" and (h == null or x.g.pos.distance_to(pi.corps.pos) < h.g.pos.distance_to(pi.corps.pos)): h = x
			var dit: String = jeu.avions.renseigner()
			if h: jeu.vie.acte(pi.corps, "salue", 1.3); hud.dire(h.g, dit)
			else: hud.annoncer(dit)
		"embarquer": jeu.avions.embarquer(int(o.extra))
		"monter": var w: Array = o.extra; rideau(func() -> void: pi.sortir(l.tr * Vector3(w[0], w[1] + 0.05, w[3] if w.size() > 3 else w[2]), l.a + PI); jeu.camera._pret = false)
		"plonger": pi.plonger(Basis(Vector3.UP, l.a + float(o.cap)) * Vector3(0, 0, -1))
		"auto": _prendre(o.auto)
var _points := 0
var _buts := 0

func _prendre(a: Array) -> void: # la voiture choisie remplace celle qu'on avait laissée dehors
	var c: Color = a[1]; for x: Array in villa.autos: _montrer(x, true)
	_montrer(a, false); jeu.choisir(a[0].cle, "#" + c.to_html(false)); jeu.voiture.placer(a[2].global_transform); jeu.embarquer()
func _dormir(o: Dictionary) -> void:
	_pose("lit", "leve", o); var pi: Pieton = jeu.pieton; pi.pose.ou = (o.lieu as Lieu).tr * (o.ou + Vector3(0, 0.55, 0)); if _noir.get_parent() == null: jeu.hud.add_child(_noir)
	var w := create_tween(); w.tween_property(_noir, "color:a", 1.0, 1.2); w.tween_callback(func() -> void: jeu.avancer(7.0); pi.pv = 100.0; pi.bilan = 100.0; lever(); jeu.hud.annoncer("Bonjour ! Il est 7 h")); w.tween_interval(0.5); w.tween_property(_noir, "color:a", 0.0, 1.4)

func lever() -> void:
	var pi: Pieton = jeu.pieton; if pi.pose.has("hote"): pi.pose.hote.pris = false
	pi.quitter_pose(); fermer()

func son(n: String) -> void: var a := AudioStreamPlayer.new(); a.stream = load("res://sons/%s.wav" % n); a.volume_db = -12.0; add_child(a); a.finished.connect(a.queue_free); a.play()
## Un fondu au noir, le temps de changer d'endroit.
func rideau(a: Callable) -> void:
	if _noir.get_parent() == null: jeu.hud.add_child(_noir)
	var w := create_tween(); w.tween_property(_noir, "color:a", 1.0, 0.35); w.tween_callback(a); w.tween_interval(0.35); w.tween_property(_noir, "color:a", 0.0, 0.45)
func _panneau(titre: String) -> void:
	if _menu == null:
		_menu = PanelContainer.new(); var st := StyleBoxFlat.new(); st.bg_color = Color(0.047, 0.059, 0.078, 0.86); st.set_corner_radius_all(18); st.set_content_margin_all(12); st.border_color = Color(1, 1, 1, 0.13); st.set_border_width_all(1); _menu.add_theme_stylebox_override("panel", st); _menu_v = VBoxContainer.new(); _menu_v.add_theme_constant_override("separation", 6); _menu.add_child(_menu_v); jeu.hud.add_child(_menu)
	for c in _menu_v.get_children(): _menu_v.remove_child(c); c.queue_free()
	_choix.clear(); var t := Label.new(); t.text = titre; t.add_theme_font_size_override("font_size", 18); t.add_theme_color_override("font_color", Color("#ffd28a")); _menu_v.add_child(t); _grille_v = null
## Un menu quelconque : [[texte, action], …]. Au-delà de sept lignes, il se range en colonnes.
func menu(titre: String, lignes: Array) -> void:
	_panneau(titre); if lignes.size() > 7: _grille_v = GridContainer.new(); _grille_v.columns = 2 if lignes.size() <= 14 else 3; _menu_v.add_child(_grille_v)
	for x: Array in lignes: _ligne(x[0], func() -> void: fermer(); x[1].call())
	_grille_v = null; _ligne("Fermer", fermer); _menu.visible = true
var _grille_v: GridContainer
## La carte du lieu : plats et boissons, au clic, au doigt ou aux touches 1 à 5.
func _carte(l: Lieu) -> void:
	_panneau(l.nom + "   ·   " + Missions.prix(jeu.missions.argent))
	for x: Array in PRIX.get(l.genre, PRIX.restaurant): _ligne("%s   %s" % [x[0], Missions.prix(x[1])], _servir.bind(l, x))
	if l.genre != "restaurant": _ligne("Payer la tournée   " + Missions.prix(5000), _offrir.bind(l))
	_ligne("Un verre d'eau   offert", _servir.bind(l, ["Un verre d'eau", 0, "verre", 5])); _menu.visible = true
func _ligne(t: String, a: Callable) -> void:
	var x := Button.new(); _choix.append(a); x.focus_mode = Control.FOCUS_NONE; x.text = "%d   %s" % [_choix.size(), t] if _grille_v == null else t; x.alignment = HORIZONTAL_ALIGNMENT_LEFT; x.custom_minimum_size = Vector2(400, 48) if _grille_v == null else Vector2(250, 38); x.add_theme_font_size_override("font_size", 16)
	for e: String in ["normal", "hover", "pressed"]: var s := StyleBoxFlat.new(); s.bg_color = Color(1, 1, 1, 0.07 if e == "normal" else 0.16); s.set_corner_radius_all(12); s.content_margin_left = 14; s.content_margin_right = 14; x.add_theme_stylebox_override(e, s)
	x.pressed.connect(a); (_grille_v if _grille_v else _menu_v).add_child(x)
func fermer() -> void: if _menu: _menu.visible = false
func sous(p: Vector2) -> bool: return _menu != null and _menu.visible and _menu.get_global_rect().has_point(p)
func touche(n: int) -> bool:
	if _menu == null or not _menu.visible or n < 1 or n > _choix.size(): return false
	_choix[n - 1].call(); return true
func _servir(l: Lieu, x: Array) -> void:
	var m: Missions = jeu.missions; var pi: Pieton = jeu.pieton; fermer(); if pi.pose.is_empty(): return
	if m.argent < int(x[1]): jeu.hud.annoncer("Il te manque %s · prends une course de taxi" % Missions.prix(int(x[1]) - m.argent)); return
	m.argent -= int(x[1]); jeu.sauver(); jeu.hud.annoncer(x[0] + (" · " + Missions.prix(x[1]) if x[1] else "")); var assis: bool = pi.pose.anim.begins_with("assis"); pi.pose.servi = true
	_suite.append([3.0, func() -> void: if pi.pose.get("genre", "") == "table": pi.pose.objet = x[2]; pi.pose.anim = ("assis_mange" if x[2] == "plat" else "assis_boit") if assis else "boit"])
	_suite.append([14.0, func() -> void: if pi.pose.get("genre", "") == "table": pi.pv = minf(100.0, pi.pv + float(x[3])); pi.bilan = maxf(pi.bilan, pi.pv); pi.pose.objet = "verre"; pi.pose.anim = "assis_rit" if assis else "repos"; jeu.hud.annoncer("C'était bon !" if x[2] == "plat" else "Ça rafraîchit !")])
	_suite.append([20.0, func() -> void: if pi.pose.get("genre", "") == "table": pi.pose.servi = false; if assis: pi.pose.anim = "assis"])
func _offrir(l: Lieu) -> void:
	var m: Missions = jeu.missions; fermer(); if m.argent < 5000: jeu.hud.annoncer("Il te faut " + Missions.prix(5000)); return
	m.argent -= 5000; jeu.sauver(); _tournee = 7.0; jeu.hud.annoncer("Tournée générale !"); var v := _vus.filter(func(h: Hote) -> bool: return h.role in ["table", "comptoir", "salon", "danse"]); if v.size(): jeu.hud.dire(v.pick_random().g, "Merci patron !")
