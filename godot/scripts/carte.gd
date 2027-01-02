class_name Carte extends Control
## Grande carte de Lomé : dessinée par calcul (shaders/carte.gdshader), donc nette sur tous les écrans.
## Au départ, seulement les quartiers et les grands lieux ; les autres viennent en zoomant ou en choisissant une catégorie.
var jeu: Node3D
var _pos := Vector2.ZERO # mètres au centre de l'écran, depuis l'origine de la ville
var _zoom := 0.4 # pixels par mètre
var _doigts := {}
var _parcouru := 0.0
var _genre := ""
var _choisi := -1
var _bas: PanelContainer
var _nom: Label
var _detail: Label
var _haut: HFlowContainer
var _k := 1.0
const GENRES := {"" : ["Principaux", "#f4f1ea", []], "favori": ["Favoris", "#ffc930", ["villa"]], "quartier": ["Quartiers", "#ffd678", ["quartier"]], "monument": ["Monuments", "#ff8f6b", ["cathedrale", "independance", "marche", "halle", "stade", "stade_petit", "grande_roue", "palais", "universite", "plage", "aeroport", "usine", "port", "cascade", "loisirs"]], "hotel": ["Hôtels", "#c79bff", ["hotel", "hotel_tour"]], "station": ["Stations", "#ff5d5d", ["station"]], "sante": ["Santé", "#4fd98a", ["pharmacie_2", "clinique", "hopital"]], "societe": ["Sociétés", "#7fc0ff", ["siege", "siege_gta", "ceet_siege", "ceet_agence", "yas_agence", "banque", "banque_tour", "commissariat", "concession", "boutique"]], "sortie": ["Courses, bars", "#ffb14a", ["supermarche", "bar", "restaurant", "lounge", "paillote", "halle"]], "autre": ["Écoles, cultes, gares", "#d9d3c4", ["ecole", "cours_lumiere", "cours_lumiere_2", "eglise", "temple", "mosquee", "gare"]]}
const MOTS := {"port": "Port", "cascade": "Chute d'eau et baignade", "loisirs": "Piscine, sport, bowling", "villa": "Chez toi", "restaurant": "Restaurant", "lounge": "Boîte de nuit", "paillote": "Bar de plage", "ceet_siege": "Électricité", "ceet_agence": "Agence d'électricité", "yas_agence": "Agence téléphone", "cours_lumiere": "École", "cours_lumiere_2": "École", "quartier": "Quartier", "station": "Station-service", "hotel": "Hôtel", "hotel_tour": "Hôtel", "pharmacie_2": "Pharmacie", "clinique": "Clinique", "hopital": "Hôpital", "siege": "Société", "siege_gta": "Société", "banque": "Banque et finance", "banque_tour": "Banque", "commissariat": "Administration", "concession": "Automobiles", "boutique": "Boutique", "supermarche": "Supermarché", "bar": "Maquis", "halle": "Marché", "marche": "Marché", "ecole": "École", "universite": "Université", "eglise": "Église", "temple": "Église", "cathedrale": "Cathédrale", "mosquee": "Mosquée", "gare": "Gare routière", "independance": "Monument", "stade": "Stade", "stade_petit": "Stade", "grande_roue": "Loisirs", "palais": "Palais et parc", "plage": "Promenade", "aeroport": "Aéroport", "usine": "Industrie"}
var _couleur := {}
var _famille := {}
var _fond := ColorRect.new()
var _boutons := {}
var _groupes: Array = [] # [centre à l'écran, lieux] : les points trop serrés sont réunis
var _largeurs := {}

static func preparer(m: ShaderMaterial, q: Quartier) -> void:
	m.set_shader_parameter("carte", Matieres.shader("sol").get_shader_parameter("carte")); m.set_shader_parameter("zones", load("res://textures/zones.png")); m.set_shader_parameter("ombre", load("res://textures/ombre.png")); m.set_shader_parameter("etendue", q.etendue)

## Donne l'itinéraire au dessin : les points utiles seulement, autour du joueur.
static var _vu := []
static func tracer(m: ShaderMaterial, t: PackedVector2Array, o: Vector2, pos: Vector2, r: float) -> void:
	var cle := [t.size(), t[0] if t.size() else Vector2.ZERO]; if cle == _vu: return
	_vu = cle; var l := PackedVector2Array()
	for i in t.size():
		if t[i].distance_to(pos) > r or l.size() >= 32: break
		if i > 0 and i < t.size() - 1 and l.size() and l[-1].distance_to(t[i]) < 60.0 and absf((t[i] - t[i - 1]).angle_to(t[i + 1] - t[i])) < 0.05: continue
		l.append(t[i] - o)
	var n := l.size(); l.resize(32); m.set_shader_parameter("route", l); m.set_shader_parameter("points", n)

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); process_mode = PROCESS_MODE_WHEN_PAUSED; visible = false; clip_contents = true
	for g: String in GENRES: if g: for m: String in GENRES[g][2]: if not _couleur.has(m): _couleur[m] = Color(GENRES[g][1]); _famille[m] = g
	var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/carte.gdshader"); preparer(mt, jeu.quartier); _fond.material = mt; _fond.show_behind_parent = true; _fond.mouse_filter = MOUSE_FILTER_IGNORE; _fond.set_anchors_and_offsets_preset(PRESET_FULL_RECT); add_child(_fond)
	_haut = HFlowContainer.new(); _haut.add_theme_constant_override("h_separation", 8); _haut.add_theme_constant_override("v_separation", 8); add_child(_haut)
	_haut.add_child(_bouton("Fermer", fermer, "#e8784e"))
	_cherche = LineEdit.new(); _cherche.placeholder_text = "Chercher un lieu"; _cherche.custom_minimum_size = Vector2(250, 42); _cherche.add_theme_font_size_override("font_size", 17); _cherche.clear_button_enabled = true; _cherche.text_changed.connect(_proposer); _cherche.text_submitted.connect(func(_t: String) -> void: if _trouves.size(): montrer(_trouves[0]))
	for e: String in ["normal", "focus"]: var sc := StyleBoxFlat.new(); sc.bg_color = Color(0.09, 0.10, 0.13, 0.95); sc.set_corner_radius_all(21); sc.content_margin_left = 18; sc.content_margin_right = 14; sc.border_color = Color(1, 1, 1, 0.9 if e == "focus" else 0.45); sc.set_border_width_all(2); _cherche.add_theme_stylebox_override(e, sc)
	_haut.add_child(_cherche)
	for g: String in GENRES: _boutons[g] = _bouton(GENRES[g][0], choisir_genre.bind(g), GENRES[g][1]); _haut.add_child(_boutons[g])
	_bas = PanelContainer.new(); var s := StyleBoxFlat.new(); s.bg_color = Color(0.05, 0.06, 0.08, 0.92); s.set_corner_radius_all(20); s.set_content_margin_all(16); s.border_color = Color(1, 1, 1, 0.16); s.set_border_width_all(1); _bas.add_theme_stylebox_override("panel", s); _bas.visible = false; add_child(_bas)
	_liste = PanelContainer.new(); _liste.add_theme_stylebox_override("panel", s); _liste.visible = false; add_child(_liste); var vl := VBoxContainer.new(); vl.add_theme_constant_override("separation", 6); _liste.add_child(vl)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 6); _bas.add_child(v); _nom = Label.new(); _nom.add_theme_font_size_override("font_size", 24); v.add_child(_nom); _detail = Label.new(); _detail.add_theme_font_size_override("font_size", 17); _detail.modulate.a = 0.75; v.add_child(_detail)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); v.add_child(h); h.add_child(_bouton("Y aller", func() -> void: var l: Array = jeu.quartier.lieux[_choisi]; fermer(); jeu.aller(Vector2(l[1], l[2])), "#e8784e")); h.add_child(_bouton("Me guider", func() -> void: var l: Array = jeu.quartier.lieux[_choisi]; fermer(); jeu.guider(Vector2(l[1], l[2]), l[0]), "#6faee6"))
	_etoile = _bouton("Ajouter aux favoris", _favori, "#ffc930"); h.add_child(_etoile)

## Recherche : sans accents ni majuscules ; les noms qui commencent par le texte viennent d'abord.
var _cherche: LineEdit
var _liste: PanelContainer
var _etoile: Button
var _trouves: Array = []
var _simples: Array = []
static func simple(t: String) -> String:
	t = t.to_lower(); var a := "àâäéèêëîïôöùûüçñóíáú'-"; var b := "aaaeeeeiioouuucnoiau  "
	for i in a.length(): t = t.replace(a[i], b[i])
	return t
func _proposer(t: String) -> void:
	var l: Array = jeu.quartier.lieux; var c := simple(t).strip_edges(); _trouves.clear()
	if _simples.is_empty(): for x: Array in l: _simples.append(simple(x[0] + " " + MOTS.get(x[3], "")))
	if c.length() > 0:
		var mots := c.split(" ", false); var notes := {}
		for i in l.size():
			var n: String = _simples[i]; var bon := true
			for m: String in mots: if not n.contains(m): bon = false
			if bon: notes[i] = (0 if n.begins_with(c) else 10 if n.contains(" " + c) else 20) - (15 if int(l[i][4]) == 3 else int(l[i][4])); _trouves.append(i)
		_trouves.sort_custom(func(a: int, b: int) -> bool: return notes[a] < notes[b] or notes[a] == notes[b] and a < b); _trouves = _trouves.slice(0, 8)
	var v := _liste.get_child(0); for x in v.get_children(): v.remove_child(x); x.queue_free()
	for i: int in _trouves: var b := _bouton("%s  ·  %s" % [l[i][0], MOTS.get(l[i][3], "Lieu")], montrer.bind(i), "#8a8f98"); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; v.add_child(b)
	if c != "" and _trouves.is_empty(): var r := Label.new(); r.text = "Aucun lieu trouvé"; v.add_child(r)
	_liste.visible = c != ""; _cadrer()
func montrer(i: int) -> void: # centre la carte sur un lieu et ouvre sa fiche
	var l: Array = jeu.quartier.lieux[i]; _liste.visible = false; _cherche.release_focus(); if _genre != "" and not _visible_(l): choisir_genre("")
	_zoom = 3.0 * _k; _pos = Vector2(l[1], l[2]) - jeu.quartier.origine; _choisi = i; _fiche()
func _fiche() -> void:
	var l: Array = jeu.quartier.lieux; _bas.visible = _choisi >= 0
	if _choisi >= 0: var v: Vector3 = jeu.foyer(); _nom.text = l[_choisi][0]; _detail.text = "%s · à %d m" % [MOTS.get(l[_choisi][3], "Lieu"), roundi(Vector2(v.x, v.z).distance_to(Vector2(l[_choisi][1], l[_choisi][2])) / 10.0) * 10]; _etoile.text = "Retirer des favoris" if jeu.favoris.has(l[_choisi][0]) else "Ajouter aux favoris"
	_cadrer(); queue_redraw()
func _favori() -> void:
	var n: String = jeu.quartier.lieux[_choisi][0]
	if jeu.favoris.has(n): jeu.favoris.erase(n)
	else: jeu.favoris.append(n)
	jeu.sauver(); _fiche()

func _bouton(t: String, f: Callable, c: String) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = FOCUS_NONE; b.custom_minimum_size = Vector2(0, 42); b.add_theme_font_size_override("font_size", 17); b.pressed.connect(f)
	for e: String in ["normal", "hover", "pressed"]: var s := StyleBoxFlat.new(); s.bg_color = Color(0.09, 0.10, 0.13, 0.92) if e == "normal" else Color(0.18, 0.19, 0.23, 0.95); s.set_corner_radius_all(21); s.content_margin_left = 16; s.content_margin_right = 16; s.border_color = Color(Color(c), 0.8); s.set_border_width_all(2); b.add_theme_stylebox_override(e, s)
	return b

func choisir_genre(g: String) -> void:
	_genre = g; _choisi = -1; _bas.visible = false; queue_redraw()
	for x: String in _boutons: _boutons[x].modulate = Color.WHITE if x == g else Color(0.74, 0.74, 0.76)

func ouvrir() -> void:
	get_viewport().disable_3d = true; jeu.hud.relacher(); choisir_genre(_genre)
	var q: Quartier = jeu.quartier; var p: Vector3 = jeu.foyer(); _pos = Vector2(p.x, p.z) - q.origine; visible = true; _choisi = -1; _bas.visible = false; _liste.visible = false; _cherche.text = ""; _doigts.clear(); get_tree().paused = true; _k = clampf(minf(size.x, size.y) / 720.0, 0.7, 1.6); _zoom = maxf(size.x / q.etendue.x, 0.62 * _k); _cadrer(); queue_redraw()
func fermer() -> void: visible = false; get_viewport().disable_3d = false; get_tree().paused = false

func _cadrer() -> void:
	if _bas == null: return
	_k = clampf(minf(size.x, size.y) / 720.0, 0.7, 1.6); _haut.scale = Vector2.ONE * _k; _haut.position = Vector2(14, 14) * _k; _haut.size = Vector2(size.x / _k - 28, 0); _bas.scale = Vector2.ONE * _k; _bas.reset_size(); if _liste.visible: _liste.scale = Vector2.ONE * _k; _liste.reset_size(); _liste.position = _cherche.global_position + Vector2(0, 50) * _k
	_bas.position = Vector2((size.x - _bas.size.x * _k) / 2, size.y - (_bas.size.y + 18) * _k)
	var e: Vector2 = jeu.quartier.etendue; _zoom = clampf(_zoom, size.x / e.x * 0.8, 6.0 * _k); _pos = _pos.clamp(Vector2.ZERO, e)

func _ecran(p: Vector2) -> Vector2: return (p - jeu.quartier.origine - _pos) * _zoom + size / 2
func _grossir(f: float, o: Vector2) -> void: var a := (o - size / 2) / _zoom + _pos; _zoom *= f; _cadrer(); _pos = a - (o - size / 2) / _zoom; _cadrer(); queue_redraw()
func _visible_(l: Array) -> bool:
	if _genre == "favori": return jeu.favoris.has(l[0])
	if _genre != "": return l[3] in GENRES[_genre][2]
	return l[3] == "quartier" or l[4] > 2 or jeu.favoris.has(l[0]) or _zoom > (1.7 if l[4] > 1 else 2.8) * _k

func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed: _doigts[e.index] = e.position; _parcouru = 0.0 if _doigts.size() == 1 else 99.0
		else:
			if _doigts.size() == 1 and _parcouru < 14 * _k: _toucher(e.position)
			_doigts.erase(e.index)
	elif e is InputEventScreenDrag and _doigts.has(e.index):
		var d: Vector2 = e.position - _doigts[e.index]; _parcouru += d.length()
		if _doigts.size() == 1: _pos -= d / _zoom
		else:
			var autre: Vector2 = _doigts.values()[0] if _doigts.keys()[0] != e.index else _doigts.values()[1]; var a := (_doigts[e.index] as Vector2).distance_to(autre); if a > 20: _grossir(e.position.distance_to(autre) / a, (e.position + autre) / 2)
		_doigts[e.index] = e.position; _cadrer(); queue_redraw()
	elif e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: _grossir(1.18 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 0.85, e.position)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.device != InputEvent.DEVICE_ID_EMULATION:
		if e.pressed: _doigts[-1] = e.position; _parcouru = 0.0
		elif _doigts.has(-1): _doigts.erase(-1); if _parcouru < 6: _toucher(e.position)
	elif e is InputEventMouseMotion and _doigts.has(-1): _parcouru += e.relative.length(); _pos -= e.relative / _zoom; _cadrer(); queue_redraw()
	accept_event()

func _input(e: InputEvent) -> void:
	if visible and _cherche.has_focus(): # on écrit : les touches du jeu se taisent
		if e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE: _cherche.release_focus(); _liste.visible = false; get_viewport().set_input_as_handled()
		return
	if visible and e is InputEventKey and e.pressed and e.physical_keycode in [KEY_ESCAPE, KEY_TAB, KEY_P] or visible and e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_M: fermer(); get_viewport().set_input_as_handled()

func _toucher(p: Vector2) -> void: # le point touché ; un groupe s'ouvre en zoomant
	var mieux := 30.0 * _k; var g: Array = []; _choisi = -1; _liste.visible = false; _cherche.release_focus()
	for x: Array in _groupes: var d := (x[0] as Vector2).distance_to(p); if d < mieux: mieux = d; g = x[1]
	if g.size() > 1 and _zoom < 5.5 * _k: _bas.visible = false; _grossir(1.9, p); return
	if g.size(): _choisi = g[0]
	_fiche()

func _notification(n: int) -> void: if n == NOTIFICATION_RESIZED and is_node_ready(): _cadrer(); queue_redraw()

func _texte(p: Vector2, t: String, z: int, c: Color, bord: Color) -> void: var f := get_theme_default_font(); draw_string_outline(f, p, t, 0, -1, z, int(5 * _k), bord); draw_string(f, p, t, 0, -1, z, c)
func _large(t: String, z: int) -> float:
	var k := t + str(z); if not _largeurs.has(k): _largeurs[k] = get_theme_default_font().get_string_size(t, 0, -1, z).x
	return _largeurs[k]

## Un repère rond avec le dessin de sa catégorie.
func _repere(p: Vector2, g: String, c: Color, gros: float, n: int) -> void:
	var r := 11.0 * _k * gros; draw_circle(p + Vector2(0, 1.5) * _k, r + 2.5 * _k, Color(0, 0, 0, 0.22), true, -1, true); draw_circle(p, r + 2.0 * _k, Color.WHITE, true, -1, true); draw_circle(p, r, c.darkened(0.22), true, -1, true); var b := Color.WHITE; var u := r * 0.5
	if n > 1: var t := str(n); var z := int(14 * _k * gros); draw_string(get_theme_default_font(), p + Vector2(-_large(t, z) / 2, z * 0.36), t, 0, -1, z, b); return
	match g:
		"monument":
			var e := PackedVector2Array(); for i in 10: e.append(p + Vector2.from_angle(-PI / 2 + i * PI / 5) * u * (1.35 if i % 2 == 0 else 0.58))
			draw_colored_polygon(e, b)
		"sante": draw_rect(Rect2(p - Vector2(u * 0.32, u * 1.1), Vector2(u * 0.64, u * 2.2)), b); draw_rect(Rect2(p - Vector2(u * 1.1, u * 0.32), Vector2(u * 2.2, u * 0.64)), b)
		"hotel": draw_rect(Rect2(p + Vector2(-1.2, -0.7) * u, Vector2(0.34, 1.6) * u), b); draw_rect(Rect2(p + Vector2(-1.2, 0.1) * u, Vector2(2.4, 0.42) * u), b); draw_rect(Rect2(p + Vector2(0.86, 0.1) * u, Vector2(0.34, 0.8) * u), b); draw_circle(p + Vector2(-0.4, -0.25) * u, 0.3 * u, b)
		"station": draw_rect(Rect2(p + Vector2(-0.85, -1.05) * u, Vector2(1.15, 2.1) * u), b); draw_rect(Rect2(p + Vector2(-0.6, -0.8) * u, Vector2(0.65, 0.55) * u), c.darkened(0.22)); draw_polyline(PackedVector2Array([p + Vector2(0.3, 0.0) * u, p + Vector2(0.75, 0.2) * u, p + Vector2(0.8, 0.85) * u, p + Vector2(1.1, 0.75) * u, p + Vector2(1.05, -0.45) * u, p + Vector2(0.65, -0.85) * u]), b, 0.24 * u)
		"societe": draw_rect(Rect2(p + Vector2(-0.8, -1.1) * u, Vector2(1.6, 2.2) * u), b); for i in 6: draw_rect(Rect2(p + Vector2(-0.45 + 0.55 * (i % 2), -0.8 + 0.6 * (i / 2)) * u, Vector2(0.34, 0.34) * u), c.darkened(0.22))
		"sortie": draw_colored_polygon(PackedVector2Array([p + Vector2(-0.85, -0.35) * u, p + Vector2(0.85, -0.35) * u, p + Vector2(1.05, 1.05) * u, p + Vector2(-1.05, 1.05) * u]), b); draw_arc(p + Vector2(0, -0.35) * u, 0.5 * u, PI, TAU, 10, b, 0.24 * u)
		_: draw_colored_polygon(PackedVector2Array([p + Vector2(-1.2, -0.1) * u, p + Vector2(0, -1.15) * u, p + Vector2(1.2, -0.1) * u]), b); draw_rect(Rect2(p + Vector2(-0.8, -0.1) * u, Vector2(1.6, 1.1) * u), b)

func _draw() -> void:
	var q: Quartier = jeu.quartier; var nuit: bool = jeu.nuit > 0.8; var m: ShaderMaterial = _fond.material; m.set_shader_parameter("taille", size); m.set_shader_parameter("centre", _pos); m.set_shader_parameter("zoom", _zoom); m.set_shader_parameter("sombre", 1.0 if nuit else 0.0)
	var enc := Color("#eef1f6") if nuit else Color("#2a2620"); var bord := Color(0.06, 0.07, 0.09, 0.9) if nuit else Color(1, 1, 1, 0.92); var gris := Color(enc, 0.72); var pris: Array[Rect2] = []; var ecran := Rect2(Vector2.ZERO, size)
	if jeu.trajet.size() > 1:
		var t := PackedVector2Array(); for p: Vector2 in jeu.trajet: t.append(_ecran(p))
		draw_polyline(t, Color("#0d3a86"), 9 * _k, true); draw_polyline(t, Color("#3f97ff"), 6 * _k, true)
	_groupes.clear(); var pts: Array = []; var ordre := []
	for i in q.lieux.size(): if (q.lieux[i][3] != "quartier" or _genre == "favori") and (i == _choisi or _visible_(q.lieux[i])): ordre.append(i)
	ordre.sort_custom(func(a: int, b: int) -> bool: return a == _choisi or b != _choisi and q.lieux[a][4] > q.lieux[b][4])
	for i: int in ordre:
		var p := _ecran(Vector2(q.lieux[i][1], q.lieux[i][2])); if not ecran.grow(30).has_point(p): continue
		var pres: Array = pts.filter(func(x: Array) -> bool: return (x[0] as Vector2).distance_to(p) < 27.0 * _k) if i != _choisi else []
		if pres.size(): pres[0][1].append(i)
		else: pts.append([p, [i]])
	_groupes.append_array(pts)
	for x: Array in pts: pris.append(Rect2(x[0] - Vector2.ONE * 13 * _k, Vector2.ONE * 26 * _k))
	# les noms de quartiers se glissent entre les repères
	var zq := int((21 if _zoom > 0.5 * _k else 17) * _k)
	if _genre in ["", "quartier"]:
		for i in q.lieux.size():
			var l: Array = q.lieux[i]; if l[3] != "quartier": continue
			var p := _ecran(Vector2(l[1], l[2])); if not ecran.grow(90).has_point(p): continue
			var w := _large(l[0], zq); var place := false; var o := Vector2.ZERO; var b := Rect2()
			for dy: float in [0.0, -26.0, 26.0]:
				o = p + Vector2(-w / 2, zq * 0.35 + dy * _k); b = Rect2(o.x - 6, o.y - zq, w + 12, zq * 1.4); place = not pris.any(func(x: Rect2) -> bool: return x.intersects(b)); if place: break
			if not place and i != _choisi: continue
			pris.append(b); _groupes.append([b.get_center(), [i]]); _texte(o, l[0], zq, Color("#d9541e") if i == _choisi else Color("#ffd678") if nuit else Color("#7a4a12"), bord)
	for x: Array in pts:
		var i: int = x[1][0]; var l: Array = q.lieux[i]; var c: Color = _couleur.get(l[3], Color.GRAY); _repere(x[0], _famille.get(l[3], "autre"), c, 1.35 if i == _choisi else 1.0, 1 if i == _choisi else x[1].size())
		if jeu.favoris.has(l[0]): var et := PackedVector2Array(); for n in 10: et.append(x[0] + Vector2(10, -10) * _k + Vector2.from_angle(-PI / 2 + n * PI / 5) * _k * (8.5 if n % 2 == 0 else 3.8)); if et.size() == 10: draw_colored_polygon(et, Color("#ffc930")); draw_polyline(et + PackedVector2Array([et[0]]), Color("#6b4a00"), 1.2 * _k, true)
		if x[1].size() > 1 and i != _choisi: continue
		var z := int(15 * _k); var w := _large(l[0], z); var o: Vector2 = x[0] + Vector2(17 * _k, z * 0.35); var b := Rect2(o.x, o.y - z, w + 4, z * 1.3)
		if i != _choisi and pris.any(func(y: Rect2) -> bool: return y.intersects(b)): continue
		pris.append(b); _texte(o, l[0], z, enc, bord)
	var noms := {}
	for t: Dictionary in q.troncons:
		if t.n == "" or _zoom < (0.62 if t.t == 0 else 1.0 if t.t == 1 else 1.9) * _k: continue
		var n: int = t.p.size(); var h: int = n / 2; var a := _ecran(t.p[maxi(h - 5, 0)]); var b2 := _ecran(t.p[mini(h + 5, n - 1)]); var c2 := _ecran(t.p[h]); if not ecran.has_point(c2): continue
		var z := int((14 if t.t < 2 else 12) * _k); var w := _large(t.n, z); if a.distance_to(b2) * n / 11.0 < w * 0.9 or absf((c2 - a).angle_to(b2 - c2)) > 0.3: continue
		if noms.get(t.n, []).any(func(v: Vector2) -> bool: return v.distance_to(c2) < 420 * _k): continue
		var an := (b2 - a).angle(); if absf(an) > PI / 2: an = wrapf(an + PI, -PI, PI)
		var d := Vector2(absf(cos(an)) * w + z, absf(sin(an)) * w + z); var r := Rect2(c2 - d / 2, d); if pris.any(func(y: Rect2) -> bool: return y.intersects(r)): continue
		pris.append(r); if not noms.has(t.n): noms[t.n] = []
		noms[t.n].append(c2); draw_set_transform(c2, an); _texte(Vector2(-w / 2, z * 0.35), t.n, z, gris, bord); draw_set_transform(Vector2.ZERO)
	var v: Voiture = jeu.voiture; var pv := _ecran(jeu.vie.foyer()); var a: float = -(jeu.avions.pilote.cap if jeu.avions.pilote else jeu.pieton.corps.cap if jeu.pieton.actif else v.global_rotation.y)
	draw_circle(pv, 21 * _k, Color(1.0, 0.45, 0.25, 0.25), true, -1, true)
	for e: Array in [[1.35, Color.WHITE], [1.0, Color("#f2602a")]]:
		var fl := PackedVector2Array(); for x: Vector2 in [Vector2(0, -15), Vector2(10, 11), Vector2(0, 5), Vector2(-10, 11)]: fl.append(pv + (x * e[0]).rotated(a) * _k)
		draw_colored_polygon(fl, e[1]); draw_polyline(fl + PackedVector2Array([fl[0]]), e[1], 1.2, true)
	_texte(Vector2(14 * _k, size.y - 12 * _k), "Rues © les contributeurs d'OpenStreetMap", int(12 * _k), gris, bord)

