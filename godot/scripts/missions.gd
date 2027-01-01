class_name Missions extends Node3D
## Courses de taxi et livraisons : on va chercher, on dépose, on est payé en francs CFA.
const CLIENTS := {"homme": ["Kossi", "Yao", "Komlan", "Mawuli"], "chemise": ["Kodjo", "Edem", "Koffi", "Selom"], "femme": ["Afi", "Akouvi", "Dédé", "Ablavi"], "tresses": ["Essi", "Ama", "Yawa", "Enyonam"], "boubou": ["Issa", "Ouro", "Moussa"]}
const COLIS := ["des pagnes", "des médicaments", "un repas chaud", "des ananas", "un gâteau", "des pièces de moto"]
const PORTEE := 9.0
var jeu: Node3D
var argent := 0
var compte := 50000 # à la banque
var dette := 0
var faites := 0
var offres: Array = []
var en_cours := {} # vide : aucune mission
var etape := 0 # 1 : aller chercher, 2 : déposer
var chrono := 0.0
var confort := 1.0
var _arret := 0.0
var _t := 0.0
var _balise := MeshInstance3D.new()
var _corps := MultiMeshInstance3D.new()
var _colis := MeshInstance3D.new()
var _bord := Vector3.ZERO

func _ready() -> void:
	var c := CylinderMesh.new(); c.top_radius = 2.6; c.bottom_radius = 2.6; c.height = 26; c.cap_top = false; c.cap_bottom = false; c.radial_segments = 28; c.rings = 1; var m := ShaderMaterial.new(); m.shader = load("res://shaders/balise.gdshader"); c.material = m; _balise.mesh = c
	var b := BoxMesh.new(); b.size = Vector3(0.55, 0.42, 0.42); b.material = Matieres.couleur(Color("#b98a55"), 0.9); _colis.mesh = b
	for n: GeometryInstance3D in [_balise, _corps, _colis]: n.visible = false; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if n == _balise else GeometryInstance3D.SHADOW_CASTING_SETTING_ON; add_child(n)
	jeu.voiture.choc.connect(func(f: float) -> void: if etape == 2 and f > 5: confort = maxf(0.0, confort - f * 0.012))

func echauffer(oui: bool) -> void:
	for n: Node3D in [_balise, _colis]: n.visible = oui; n.global_position = jeu.camera.global_position - jeu.camera.global_basis.z * 30.0 if oui else Vector3(0, -50, 0)

static func prix(n: int) -> String: # 12 450 F
	var s := str(n); var i := s.length() - 3
	while i > 0: s = s.insert(i, " "); i -= 3
	return s + " F"

## Trois propositions autour du joueur.
func proposer() -> void:
	offres.clear(); var p := Vector2(jeu.voiture.global_position.x, jeu.voiture.global_position.z); var l: Array = jeu.quartier.lieux.filter(func(x: Array) -> bool: return x[3] != "quartier"); var pris := {}
	for g: String in ["Taxi", "Livraison", "Express"]:
		var de := _tirer(l, p, 120.0, 650.0, pris); var vers := _tirer(l, Vector2(de[1], de[2]), 500.0, 1500.0 if g == "Taxi" else 2600.0, pris); var d := Vector2(de[1], de[2]).distance_to(Vector2(vers[1], vers[2])) * 1.3; var mo: String = CLIENTS.keys().pick_random()
		offres.append({genre = g, de = de, vers = vers, metres = d, prix = snappedi(roundi((350.0 + d * 0.42) * {"Taxi": 1.0, "Livraison": 1.15, "Express": 1.9}[g]), 25), modele = mo, qui = CLIENTS[mo].pick_random(), quoi = COLIS.pick_random()})

func _tirer(l: Array, p: Vector2, a: float, b: float, pris: Dictionary) -> Array:
	var c := l.filter(func(x: Array) -> bool: var d := p.distance_to(Vector2(x[1], x[2])); return d > a and d < b and not pris.has(x[0]))
	if c.is_empty(): c = l.filter(func(x: Array) -> bool: return not pris.has(x[0])); c.sort_custom(func(x: Array, y: Array) -> bool: return absf(p.distance_to(Vector2(x[1], x[2])) - a) < absf(p.distance_to(Vector2(y[1], y[2])) - a)); c = c.slice(0, 4)
	var r: Array = c.pick_random(); pris[r[0]] = true; return r

func accepter(o: Dictionary) -> void:
	arreter(); en_cours = o; etape = 1; confort = 1.0; _viser(o.de); jeu.hud.annoncer("%s vous attend : %s" % [o.qui, o.de[0]] if o.genre != "Livraison" else "À prendre, %s : %s" % [o.quoi, o.de[0]])

func arreter() -> void:
	if etape: jeu.but_nom = ""; jeu.trajet = PackedVector2Array()
	en_cours = {}; etape = 0; _arret = 0.0; for n: Node3D in [_balise, _corps, _colis]: n.visible = false

## Pose le rendez-vous au bord de la rue, devant le lieu.
func _viser(l: Array) -> void:
	var t: Transform3D = jeu.quartier.retour(Vector3(l[1], 0, l[2]), Vector3.FORWARD); var o := t.origin; _bord = o
	for i in 24: _bord = o + t.basis.x * i * 0.5; if jeu.quartier.lire(_bord).x > 0.75: break
	_bord.y = 0; _balise.position = Vector3(o.x, 13, o.z); _balise.visible = true; jeu.guider(Vector2(o.x, o.z), l[0]); var g: String = en_cours.genre
	(_balise.mesh as CylinderMesh).material.set_shader_parameter("teinte", Color("#ff9d3c") if etape == 1 else Color("#4fd07a")); _colis.visible = g == "Livraison" and etape == 1; _colis.position = _bord + Vector3(0, 0.21, 0); _corps.visible = etape == 1 or g == "Livraison"
	if _corps.visible: var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Corps.tous()[en_cours.modele][0]; mm.instance_count = 1; mm.set_instance_color(0, Color.WHITE); mm.custom_aabb = AABB(Vector3(-2, 0, -2), Vector3(4, 3, 4)); _corps.multimesh = mm; _corps.position = _bord + (t.basis.z * 0.9 if g == "Livraison" else Vector3.ZERO); _animer(0.0)

func _animer(dt: float) -> void:
	_t += dt; var a: Array = Corps.anim.fache if etape == 1 else Corps.anim.repos; var f := fposmod(_t * (9.0 if etape == 1 else 5.0), a[1]); var i := int(f); var v: Vector3 = jeu.voiture.global_position - _corps.position
	_corps.multimesh.set_instance_transform(0, Transform3D(Basis(Vector3.UP, atan2(-v.x, -v.z)), Vector3.ZERO)); _corps.multimesh.set_instance_custom_data(0, Color(a[0] + i, a[0] + (i + 1) % int(a[1]), 0.37, 5.0 + (f - i) * 0.98))

func suivre(dt: float) -> void:
	if etape == 0: return
	var p: Vector3 = jeu.voiture.global_position; var d := Vector2(p.x - _balise.position.x, p.z - _balise.position.z).length()
	if _corps.visible and d < 120: _animer(dt)
	if etape == 2: chrono -= dt
	if jeu.but_nom == "" and d > 70: var l: Array = en_cours.de if etape == 1 else en_cours.vers; jeu.guider(Vector2(_balise.position.x, _balise.position.z), l[0]) # le trajet choisi sur la carte est fini : on reprend la course
	_arret = _arret + dt if d < PORTEE and jeu.voiture.vitesse_kmh() < 5.0 else 0.0
	if _arret < 0.5: return
	_arret = 0.0
	if etape == 1:
		etape = 2; _viser(en_cours.vers); var m := maxf(en_cours.metres, _longueur()); chrono = 30.0 + m / (10.5 if en_cours.genre == "Express" else 7.0); jeu.hud.annoncer("%s, direction %s" % ["Colis chargé" if en_cours.genre == "Livraison" else en_cours.qui + " est à bord", en_cours.vers[0]])
	else:
		var net: int = en_cours.prix; var note := 5 - int((1.0 - confort) * 4.0) - (1 if chrono < 0 else 0) - (1 if chrono < -40 else 0); note = clampi(note, 1, 5); net = snappedi(roundi(net * (0.6 + 0.08 * note + (0.25 if note == 5 else 0.0))), 25)
		argent += net; faites += 1; jeu.sauver(); arreter(); jeu.hud.annoncer("+ %s   %s" % [prix(net), "★".repeat(note) + "☆".repeat(5 - note)]); jeu.hud.gain()

func _longueur() -> float:
	var s := 0.0
	for i in jeu.trajet.size() - 1: s += jeu.trajet[i].distance_to(jeu.trajet[i + 1])
	return s

## La ligne affichée en haut de l'écran.
func ligne() -> String:
	if etape == 0: return ""
	if etape == 1: return "%s · arrêtez-vous dans la lumière" % ("Colis à prendre" if en_cours.genre == "Livraison" else "Prendre " + en_cours.qui)
	var l := fposmod(jeu.horloge + chrono / 60.0, 24.0); return "%s · %s" % ["Livrer " + en_cours.quoi if en_cours.genre == "Livraison" else "Déposer " + en_cours.qui, "avant %02d:%02d" % [int(l), int(fmod(l, 1.0) * 60.0)] if chrono > 0 else "retard %d min" % int(-chrono)]
