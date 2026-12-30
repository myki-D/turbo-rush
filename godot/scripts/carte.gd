class_name Carte extends Control
## Grande carte de Lomé : lieux par catégorie, zoom, « Y aller » (sur place) et « Me guider » (itinéraire sur le plan).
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
const GENRES := {"" : ["Tout", "#f4f1ea", []], "quartier": ["Quartiers", "#ffd678", ["quartier"]], "monument": ["Monuments", "#ff8f6b", ["cathedrale", "independance", "marche", "halle", "stade", "stade_petit", "grande_roue", "palais", "universite", "plage", "aeroport", "usine"]], "hotel": ["Hôtels", "#c79bff", ["hotel", "hotel_tour"]], "station": ["Stations", "#ff5d5d", ["station"]], "sante": ["Santé", "#4fd98a", ["pharmacie_2", "clinique", "hopital"]], "societe": ["Sociétés", "#7fc0ff", ["siege", "siege_gta", "banque", "banque_tour", "commissariat", "concession", "boutique"]], "sortie": ["Courses, bars", "#ffb14a", ["supermarche", "bar", "halle"]], "autre": ["Écoles, cultes, gares", "#d9d3c4", ["ecole", "eglise", "temple", "mosquee", "gare"]]}
const MOTS := {"quartier": "Quartier", "station": "Station-service", "hotel": "Hôtel", "hotel_tour": "Hôtel", "pharmacie_2": "Pharmacie", "clinique": "Clinique", "hopital": "Hôpital", "siege": "Société", "siege_gta": "Société", "banque": "Banque et finance", "banque_tour": "Banque", "commissariat": "Administration", "concession": "Automobiles", "boutique": "Boutique", "supermarche": "Supermarché", "bar": "Bar, restaurant", "halle": "Marché", "marche": "Marché", "ecole": "École", "universite": "Université", "eglise": "Église", "temple": "Église", "cathedrale": "Cathédrale", "mosquee": "Mosquée", "gare": "Gare routière", "independance": "Monument", "stade": "Stade", "stade_petit": "Stade", "grande_roue": "Loisirs", "palais": "Palais et parc", "plage": "Promenade", "aeroport": "Aéroport", "usine": "Industrie"}
var _couleur := {}

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); process_mode = PROCESS_MODE_WHEN_PAUSED; visible = false; clip_contents = true
	for g: String in GENRES: if g: for m: String in GENRES[g][2]: if not _couleur.has(m): _couleur[m] = Color(GENRES[g][1])
	_haut = HFlowContainer.new(); _haut.add_theme_constant_override("h_separation", 8); _haut.add_theme_constant_override("v_separation", 8); add_child(_haut)
	_haut.add_child(_bouton("Fermer", fermer, "#e8784e"))
	for g: String in GENRES: _haut.add_child(_bouton(GENRES[g][0], func() -> void: _genre = g; _choisi = -1; _bas.visible = false; queue_redraw(), GENRES[g][1]))
	_bas = PanelContainer.new(); var s := StyleBoxFlat.new(); s.bg_color = Color(0.05, 0.06, 0.08, 0.92); s.set_corner_radius_all(20); s.set_content_margin_all(16); s.border_color = Color(1, 1, 1, 0.16); s.set_border_width_all(1); _bas.add_theme_stylebox_override("panel", s); _bas.visible = false; add_child(_bas)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 6); _bas.add_child(v); _nom = Label.new(); _nom.add_theme_font_size_override("font_size", 24); v.add_child(_nom); _detail = Label.new(); _detail.add_theme_font_size_override("font_size", 17); _detail.modulate.a = 0.75; v.add_child(_detail)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); v.add_child(h); h.add_child(_bouton("Y aller", func() -> void: var l: Array = jeu.quartier.lieux[_choisi]; fermer(); jeu.aller(Vector2(l[1], l[2])), "#e8784e")); h.add_child(_bouton("Me guider", func() -> void: var l: Array = jeu.quartier.lieux[_choisi]; fermer(); jeu.guider(Vector2(l[1], l[2]), l[0]), "#6faee6"))

func _bouton(t: String, f: Callable, c: String) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = FOCUS_NONE; b.custom_minimum_size = Vector2(0, 42); b.add_theme_font_size_override("font_size", 17); b.pressed.connect(f)
	for e: String in ["normal", "hover", "pressed"]: var s := StyleBoxFlat.new(); s.bg_color = Color(0.09, 0.10, 0.13, 0.92) if e == "normal" else Color(0.18, 0.19, 0.23, 0.95); s.set_corner_radius_all(21); s.content_margin_left = 16; s.content_margin_right = 16; s.border_color = Color(Color(c), 0.8); s.set_border_width_all(2); b.add_theme_stylebox_override(e, s)
	return b

func ouvrir() -> void:
	var q: Quartier = jeu.quartier; var p: Vector3 = jeu.voiture.global_position; _pos = Vector2(p.x, p.z) - q.origine; visible = true; _choisi = -1; _bas.visible = false; _doigts.clear(); get_tree().paused = true; _k = clampf(minf(size.x, size.y) / 720.0, 0.7, 1.6); _zoom = maxf(size.x / q.etendue.x, 0.55 * _k); _cadrer(); queue_redraw()
func fermer() -> void: visible = false; get_tree().paused = false

func _cadrer() -> void:
	if _bas == null: return
	_k = clampf(minf(size.x, size.y) / 720.0, 0.7, 1.6); _haut.scale = Vector2.ONE * _k; _haut.position = Vector2(14, 14) * _k; _haut.size = Vector2(size.x / _k - 28, 0); _bas.scale = Vector2.ONE * _k; _bas.reset_size(); _bas.position = Vector2((size.x - _bas.size.x * _k) / 2, size.y - (_bas.size.y + 18) * _k)
	var e: Vector2 = jeu.quartier.etendue; _zoom = clampf(_zoom, size.x / e.x * 0.8, 3.0 * _k); _pos = _pos.clamp(Vector2.ZERO, e)

func _ecran(p: Vector2) -> Vector2: return (p - jeu.quartier.origine - _pos) * _zoom + size / 2
func _grossir(f: float, o: Vector2) -> void: var a := (o - size / 2) / _zoom + _pos; _zoom *= f; _cadrer(); _pos = a - (o - size / 2) / _zoom; _cadrer(); queue_redraw()
func _visible_(l: Array) -> bool: return _genre == "" or l[3] in GENRES[_genre][2]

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
	if visible and e is InputEventKey and e.pressed and e.physical_keycode in [KEY_ESCAPE, KEY_TAB, KEY_P]: fermer(); get_viewport().set_input_as_handled()

func _toucher(p: Vector2) -> void: # le lieu le plus proche du doigt
	var mieux := 34.0 * _k; _choisi = -1; var l: Array = jeu.quartier.lieux
	for i in l.size(): if _visible_(l[i]): var d := _ecran(Vector2(l[i][1], l[i][2])).distance_to(p) + (0.0 if l[i][4] > 1 or _zoom > 0.9 * _k else 8.0 * _k); if d < mieux: mieux = d; _choisi = i
	_bas.visible = _choisi >= 0
	if _choisi >= 0: var v: Vector3 = jeu.voiture.global_position; _nom.text = l[_choisi][0]; _detail.text = "%s · à %d m" % [MOTS.get(l[_choisi][3], "Lieu"), roundi(Vector2(v.x, v.z).distance_to(Vector2(l[_choisi][1], l[_choisi][2])) / 10.0) * 10]; _cadrer()
	queue_redraw()

func _notification(n: int) -> void: if n == NOTIFICATION_RESIZED and is_node_ready(): _cadrer(); queue_redraw()

func _draw() -> void:
	var q: Quartier = jeu.quartier; var f := get_theme_default_font(); draw_rect(Rect2(Vector2.ZERO, size), Color("#23272e")); draw_texture_rect(jeu.hud._plan, Rect2(size / 2 - _pos * _zoom, q.etendue * _zoom), false)
	if jeu.trajet.size() > 1:
		var t := PackedVector2Array()
		for p: Vector2 in jeu.trajet: t.append(_ecran(p))
		draw_polyline(t, Color("#3fa0ff"), 6 * _k, true)
	var pris: Array[Rect2] = []; var ordre := range(q.lieux.size()); ordre.sort_custom(func(a: int, b: int) -> bool: return q.lieux[a][4] > q.lieux[b][4] if a != _choisi and b != _choisi else a == _choisi)
	for i: int in ordre:
		var l: Array = q.lieux[i]; if not _visible_(l): continue
		var p := _ecran(Vector2(l[1], l[2])); if not Rect2(-60, -20, size.x + 120, size.y + 40).has_point(p): continue
		var quart: bool = l[3] == "quartier"; var c: Color = _couleur.get(l[3], Color.WHITE); var r := (8.0 if i == _choisi else 5.5 if l[4] > 1 else 4.2) * _k
		if not quart or i == _choisi: draw_circle(p, r + 1.6 * _k, Color(0.05, 0.06, 0.08, 0.85), true, -1, true); draw_circle(p, r, c, true, -1, true)
		if i != _choisi and not quart and _genre == "" and _zoom < (0.85 if l[4] > 2 else 1.3 if l[4] > 1 else 1.9) * _k: continue
		var z := int((19 if quart else 15) * _k); var w := f.get_string_size(l[0], 0, -1, z).x; var o := p + (Vector2(-w / 2, z * 0.35) if quart else Vector2(r + 5 * _k, z * 0.35)); var b := Rect2(o.x - 2, o.y - z, w + 4, z * 1.3)
		if i != _choisi and pris.any(func(x: Rect2) -> bool: return x.intersects(b)): continue
		pris.append(b); draw_string_outline(f, o, l[0], 0, -1, z, int(5 * _k), Color(0.05, 0.06, 0.08, 0.9)); draw_string(f, o, l[0], 0, -1, z, c if quart else Color(0.97, 0.96, 0.94))
	var v: Voiture = jeu.voiture; var pv := _ecran(Vector2(v.global_position.x, v.global_position.z)); var a := -v.global_rotation.y; var fl := PackedVector2Array(); for x: Vector2 in [Vector2(0, -15), Vector2(10, 11), Vector2(0, 5), Vector2(-10, 11)]: fl.append(pv + x.rotated(a) * _k)
	draw_circle(pv, 17 * _k, Color(0.05, 0.06, 0.08, 0.55), true, -1, true); draw_colored_polygon(fl, Color("#ff8a5c"))
	draw_string_outline(f, Vector2(14 * _k, size.y - 12 * _k), "Données de rues © les contributeurs d'OpenStreetMap", 0, -1, int(12 * _k), 4, Color(0, 0, 0, 0.7)); draw_string(f, Vector2(14 * _k, size.y - 12 * _k), "Données de rues © les contributeurs d'OpenStreetMap", 0, -1, int(12 * _k), Color(1, 1, 1, 0.75))
