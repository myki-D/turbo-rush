class_name Hud extends Control
## Affichage discret (capsule, nitro, vitesse, plan) et commandes tactiles.
var jeu: Node3D
var tactile := false
var _doigts := {}   # doigt -> [rôle, départ, position]
var _menu: PanelContainer
var _mini := ColorRect.new()
var _cadran := ColorRect.new()
var _chiffres := Control.new()
var _signe: Array = [] # ce qui est affiché : on ne redessine que quand ça change
var _compte := Label.new()
var _images := 0
var _temps_im := 0.0
var _libre := false # double clic : la vue suit le curseur jusqu'au clic suivant
var _tourne := false
var _bouge := 0.0
var carte: Carte
var telephone := Telephone.new()
var _k := 1.0
var _large := 190.0  # largeur de la capsule
var _choix: PanelContainer
var _bureau: PanelContainer # les missions proposées
var _bureau_v: VBoxContainer
var _avis := Label.new()
var _avis_t := 0.0
var _cartes := {}
var _defile: ScrollContainer
var _reste := 0.0
var _onglet := 0 # 0 : véhicules et couleurs, 1 : jantes et finitions
var _pages := []
var _onglets := []
var _rue_n := "Lomé"
var _rue_t := 0
var _traits: Array = []
var _bulles: Array = [] # paroles des passants : [passant, étiquette, temps restant]
var _force := ProgressBar.new() # santé de l'adversaire
const COULEURS := ["", "#f2f2f2", "#17181c", "#c8102e", "#1f4fa0", "#e86a10", "#3d5a45", "#c9b48a", "#8fa3ad"]

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; tactile = jeu.doigts(); _faire_cadrans(); _faire_choix(); _faire_missions(); _faire_menu(); marquer(); telephone.jeu = jeu; add_child(telephone); carte = Carte.new(); carte.jeu = jeu; add_child(carte)
	for i in 4:
		var l := Label.new(); l.visible = false; l.mouse_filter = MOUSE_FILTER_IGNORE; l.add_theme_font_size_override("font_size", 17); l.add_theme_color_override("font_color", Color("#1b1d22")); var st := StyleBoxFlat.new(); st.bg_color = Color(1, 0.98, 0.94, 0.93); st.set_corner_radius_all(13); st.content_margin_left = 12; st.content_margin_right = 12; st.content_margin_top = 5; st.content_margin_bottom = 6; l.add_theme_stylebox_override("normal", st); add_child(l); move_child(l, 0); _bulles.append([null, l, 0.0])
	_force.visible = false; _force.show_percentage = false; _force.mouse_filter = MOUSE_FILTER_IGNORE; _force.size = Vector2(74, 7); add_child(_force); move_child(_force, 0)
	for e: Array in [["background", Color(0.05, 0.06, 0.08, 0.6)], ["fill", Color("#ff6a4d")]]: var s := StyleBoxFlat.new(); s.bg_color = e[1]; s.set_corner_radius_all(3); _force.add_theme_stylebox_override(e[0], s)

func a_pied(on: bool) -> void:
	_doigts.clear(); relacher(); _parti = false; _cadran.visible = not on; _chiffres.visible = not on; queue_redraw()
	if on and not tactile and not _appris: _appris = true; annoncer("Clic : poing · K : pied · Espace : esquive, gardé : parade · Entrée : remonter")
var _appris := false

## Ce que crie un passant, dans une bulle au-dessus de sa tête.
func dire(g: Vie.Passant, t: String) -> void:
	var b: Array = _bulles[0]
	for x: Array in _bulles: if x[0] == g: b = x; break
	if b[0] != g: for x: Array in _bulles: if x[2] < b[2]: b = x
	b[0] = g; b[1].text = t; b[1].size = Vector2.ZERO; b[2] = 2.6
func _tete(g: Vie.Passant, h: float) -> Vector2: # position à l'écran, hors champ si derrière nous
	var p := Vector3(g.pos.x + g.ecart.x, h, g.pos.y + g.ecart.y); var c: Camera3D = jeu.camera; if c.is_position_behind(p) or c.global_position.distance_to(p) > 45.0: return Vector2(-9999, 0)
	return c.unproject_position(p) * size / get_viewport().get_visible_rect().size
func _buller(dt: float) -> void:
	for b: Array in _bulles:
		if b[2] <= 0: b[1].visible = false; continue
		b[2] -= dt; var l: Label = b[1]; var p := _tete(b[0], 2.12); l.visible = p.x > -999; l.scale = Vector2.ONE * _k; l.modulate.a = clampf(b[2] * 3.0, 0, 1); l.position = Vector2(clampf(p.x - l.size.x * _k / 2, 8, size.x - l.size.x * _k - 8), maxf(70 * _k, p.y - l.size.y * _k))
	var q: Vie.Passant = jeu.vie.proche_agresseur(6.0) if jeu.pieton.actif else null; _force.visible = q != null and q.etat == 7
	if _force.visible: var p := _tete(q, 2.0); _force.scale = Vector2.ONE * _k; _force.position = p - Vector2(37, 0) * _k; _force.max_value = 130.0 if q.humeur == 3 else 80.0; _force.value = maxf(q.pv, 0.0)

## Le plan et le compteur sont calculés par la carte graphique : seuls quelques nombres changent à chaque image.
func _faire_cadrans() -> void:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/carte.gdshader"); Carte.preparer(m, jeu.quartier); m.set_shader_parameter("rond", true); m.set_shader_parameter("sombre", 1.0); m.set_shader_parameter("voile", 0.94); _mini.material = m
	var n := ShaderMaterial.new(); n.shader = load("res://shaders/cadran.gdshader"); _cadran.material = n
	for c: Control in [_mini, _cadran, _chiffres, _compte]: c.mouse_filter = MOUSE_FILTER_IGNORE; add_child(c)
	_chiffres.set_anchors_and_offsets_preset(PRESET_FULL_RECT); _chiffres.draw.connect(_dessiner_chiffres); _compte.add_theme_font_size_override("font_size", 15); _compte.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7)); _compte.add_theme_constant_override("outline_size", 5)
	var fl := Control.new(); fl.name = "Fleche"; fl.mouse_filter = MOUSE_FILTER_IGNORE; fl.draw.connect(func() -> void: fl.draw_colored_polygon(PackedVector2Array([Vector2(0, -12), Vector2(8.5, 10), Vector2(0, 5), Vector2(-8.5, 10)]), Color.WHITE); fl.draw_colored_polygon(PackedVector2Array([Vector2(0, -8.5), Vector2(6, 7), Vector2(0, 3), Vector2(-6, 7)]), Color("#ff7a45"))); _mini.add_child(fl)

func _dessiner_chiffres() -> void:
	var f := get_theme_default_font(); var k := _k; var c := Vector2(size.x / 2, size.y - 62 * k); var kmh := str(int(jeu.voiture.vitesse_kmh())); var zg := int(39 * k); var wk := f.get_string_size(kmh, 0, -1, zg).x
	for o in [Vector2(1.5, 1.5) * k, Vector2.ZERO]: var cl := Color(0, 0, 0, 0.45) if o != Vector2.ZERO else Color(0.96, 0.95, 0.94); _chiffres.draw_string(f, c + Vector2(-wk / 2, 12 * k) + o, kmh, 0, -1, zg, cl); _chiffres.draw_string(f, c + Vector2(-17 * k, 32 * k) + o, "km/h", 0, -1, int(14 * k), Color(cl, cl.a * 0.85))

func _actualiser(dt: float) -> void:
	var v: Voiture = jeu.voiture; var k := _k; var q: Quartier = jeu.quartier; var r := 76 * k; var pos: Vector2 = jeu.vie.foyer(); var pi_: Pieton = jeu.pieton; var ca: float = jeu.avions.pilote.cap if jeu.avions.pilote else v.global_rotation.y if not pi_.actif else pi_.corps.cap
	var m: ShaderMaterial = _mini.material; var t := Vector2.ONE * r * 2
	if _mini.size != t or _mini.position.x != size.x - r * 2 - 20 * k: _mini.size = t; _mini.position = Vector2(size.x - r * 2 - 20 * k, 18 * k); m.set_shader_parameter("taille", t); m.set_shader_parameter("zoom", 0.42 * k); m.set_shader_parameter("trait", 5.0 * k); var fl: Control = _mini.get_child(0); fl.position = t / 2; fl.scale = Vector2.ONE * k; _cadran.size = Vector2.ONE * 112 * k; _cadran.position = Vector2(size.x / 2 - 56 * k, size.y - 118 * k); (_cadran.material as ShaderMaterial).set_shader_parameter("taille", 112 * k)
	m.set_shader_parameter("centre", pos - q.origine); m.set_shader_parameter("cap", ca); Carte.tracer(m, jeu.trajet, q.origine, pos, 260.0)
	var rg := clampf((v.regime - 0.25) / 0.8, 0.01, 1); var c: ShaderMaterial = _cadran.material; c.set_shader_parameter("regime", rg); c.set_shader_parameter("teinte", Color("#ff8a73") if rg > 0.88 else Color("#e8784e") if rg > 0.62 else Color("#6faee6"))
	var doigts := []; for d: Array in _doigts.values(): doigts.append([d[0], (d[2] as Vector2).round()])
	var ar := v.arriere; var s := [size, k, tactile, jeu.fleches, _lieu(), jeu.heure_dite(), telephone.page != "", int(v.nitro * 60), v.nitro_on, jeu.camera.recul, int(ar * 5) if ar < 6 else -1, jeu.but_nom, int(jeu.reste / 10), doigts, v.feux_oranges if v.allume else 0, jeu.missions.ligne(), int(v.degats * 25), pi_.actif, int(pi_.pv), jeu.proche_voiture(), v.vitesse_kmh() < 9.0, jeu.avions.signe()]
	if s != _signe: _signe = s; queue_redraw()
	var vi := int(v.vitesse_kmh()); if vi != _vit_vue or size != _taille_vue: _vit_vue = vi; _taille_vue = size; _chiffres.queue_redraw()
	_images += 1; _temps_im += dt
	if _temps_im >= 0.5: # images par seconde et définition réelles
		var lent: bool = jeu.logiciel() and v.distance < 800; _compte.visible = jeu.compteur or lent
		if _compte.visible: _compte.text = "%d i/s · %s" % [roundi(_images / _temps_im), jeu.nom_image()] + ("\nLe navigateur n'utilise pas la carte graphique : activez l'accélération matérielle dans ses réglages." if lent else ""); _compte.position = Vector2(20, 70) * k; _compte.scale = Vector2.ONE * k
		_images = 0; _temps_im = 0.0
var _vit_vue := -1
var _taille_vue := Vector2.ZERO

func _faire_menu() -> void:
	_menu = PanelContainer.new(); _menu.visible = false; _menu.set_anchors_and_offsets_preset(PRESET_CENTER); _menu.grow_horizontal = GROW_DIRECTION_BOTH; _menu.grow_vertical = GROW_DIRECTION_BOTH; _menu.process_mode = PROCESS_MODE_WHEN_PAUSED
	var st := StyleBoxFlat.new(); st.bg_color = Color(0.05, 0.06, 0.08, 0.86); st.set_corner_radius_all(22); st.set_content_margin_all(24); st.border_color = Color(1, 1, 1, 0.14); st.set_border_width_all(1); _menu.add_theme_stylebox_override("panel", st)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 10); _menu.add_child(v); var t := Label.new(); t.text = "Lomé Driving"; t.add_theme_font_size_override("font_size", 30); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(t)
	var gr := GridContainer.new(); gr.columns = 2; gr.add_theme_constant_override("h_separation", 10); gr.add_theme_constant_override("v_separation", 10); v.add_child(gr)
	var b := func(texte: Callable, action: Callable) -> void:
		var x := Button.new(); x.text = texte.call(); x.custom_minimum_size = Vector2(320, 50); x.add_theme_font_size_override("font_size", 20); var s := StyleBoxFlat.new(); s.bg_color = Color(1, 1, 1, 0.09); s.set_corner_radius_all(26); x.add_theme_stylebox_override("normal", s); var s2 := s.duplicate(); s2.bg_color = Color("#e8784e"); x.add_theme_stylebox_override("pressed", s2); x.add_theme_stylebox_override("hover", s); x.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
		x.pressed.connect(func() -> void: action.call(); x.text = texte.call()); gr.add_child(x)
	b.call(func() -> String: return "Reprendre", basculer_menu)
	b.call(func() -> String: return "Carte de Lomé", func() -> void: basculer_menu(); carte.ouvrir())
	b.call(func() -> String: return "Image : " + jeu.nom_qualite(), func() -> void: jeu.changer_qualite())
	b.call(func() -> String: return "Définition : " + jeu.nom_definition(), func() -> void: jeu.changer_definition())
	b.call(func() -> String: return "Compteur d'images : " + ("Oui" if jeu.compteur else "Non"), func() -> void: jeu.changer_compteur())
	b.call(func() -> String: return "Heure : " + jeu.heure_dite(), func() -> void: jeu.changer_heure())
	b.call(func() -> String: return "Conduite : " + jeu.conduite, func() -> void: jeu.changer_conduite())
	b.call(func() -> String: return "Direction : " + ("Flèches" if jeu.fleches else "Volant"), func() -> void: jeu.changer_direction())
	b.call(func() -> String: return "Accélération au doigt : " + ("Seule" if jeu.gaz_auto else "Touche"), func() -> void: jeu.changer_gaz())
	b.call(func() -> String: return "Touches : " + ("Grandes" if jeu.grands else "Normales"), func() -> void: jeu.changer_touches())
	b.call(func() -> String: return "Météo : " + jeu.meteo.mode, func() -> void: jeu.changer_meteo())
	b.call(func() -> String: return "Radio : " + jeu.ambiance.nom(), func() -> void: jeu.changer_radio())
	b.call(func() -> String: return "Dégâts : " + ("Oui" if jeu.casse else "Non"), func() -> void: jeu.changer_casse())
	b.call(func() -> String: return "Bagarres : " + ("Oui" if jeu.bagarre else "Non"), func() -> void: jeu.changer_bagarre())
	b.call(func() -> String: return "Drapeau : " + ("Oui" if jeu.voiture.drapeau else "Non"), func() -> void: jeu.changer_drapeau())
	b.call(func() -> String: return "Son : " + ("Oui" if jeu.son else "Non"), func() -> void: jeu.changer_son())
	if not jeu.web: b.call(func() -> String: return "Quitter", func() -> void: get_tree().quit())
	add_child(_menu)

## Un mot bref en haut de l'écran.
func annoncer(t: String) -> void: _avis.text = t; _avis_t = 4.0; _avis.visible = true
func gain() -> void: _avis_t = 6.0; if tactile: Input.vibrate_handheld(60)

func _faire_missions() -> void:
	_avis.visible = false; _avis.mouse_filter = MOUSE_FILTER_IGNORE; _avis.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; _avis.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; _avis.add_theme_font_size_override("font_size", 24); _avis.add_theme_color_override("font_color", Color("#ffe2b8")); _avis.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75)); _avis.add_theme_constant_override("outline_size", 8); add_child(_avis)
	_bureau = PanelContainer.new(); _bureau.visible = false; var st := StyleBoxFlat.new(); st.bg_color = Color(0.047, 0.059, 0.078, 0.78); st.set_corner_radius_all(18); st.set_content_margin_all(12); st.border_color = Color(1, 1, 1, 0.13); st.set_border_width_all(1); _bureau.add_theme_stylebox_override("panel", st); add_child(_bureau); _bureau_v = VBoxContainer.new(); _bureau_v.add_theme_constant_override("separation", 7); _bureau.add_child(_bureau_v)

func missions_ouvertes() -> bool: return _bureau.visible
func ouvrir_missions(on: bool) -> void:
	_bureau.visible = on; if not on: return
	_choix.visible = false; _reste = 12.0; var m: Missions = jeu.missions
	for c in _bureau_v.get_children(): _bureau_v.remove_child(c); c.queue_free()
	var l := Label.new(); l.text = "%s   ·   %d course%s" % [Missions.prix(m.argent), m.faites, "s" if m.faites > 1 else ""]; l.add_theme_font_size_override("font_size", 18); l.add_theme_color_override("font_color", Color("#ffd28a")); _bureau_v.add_child(l)
	var b := func(t: String, a: Callable) -> void:
		var x := Button.new(); x.focus_mode = FOCUS_NONE; x.text = t; x.alignment = HORIZONTAL_ALIGNMENT_LEFT; x.custom_minimum_size = Vector2(430, 54); x.add_theme_font_size_override("font_size", 16)
		for e: String in ["normal", "hover", "pressed"]: var s := StyleBoxFlat.new(); s.bg_color = Color(1, 1, 1, 0.07 if e == "normal" else 0.14); s.set_corner_radius_all(12); s.content_margin_left = 14; s.content_margin_right = 14; x.add_theme_stylebox_override(e, s)
		x.pressed.connect(func() -> void: ouvrir_missions(false); a.call()); _bureau_v.add_child(x)
	if m.etape: b.call("Abandonner la course en cours", func() -> void: m.arreter(); annoncer("Course abandonnée"))
	else:
		m.proposer()
		for o: Dictionary in m.offres: var km := ("%.1f km" % (o.metres / 1000.0)).replace(".", ","); b.call("%s · %s · %s\n%s  →  %s" % [o.genre if o.genre != "Express" else "Taxi pressé", Missions.prix(o.prix), km, _court(o.de[0]), _court(o.vers[0])], m.accepter.bind(o))
	if jeu.voiture.degats > 0.02: b.call("Réparer la voiture · %s" % (Missions.prix(500) if m.argent >= 500 else "offert"), jeu.reparer)
func _court(s: String) -> String: return s if s.length() < 24 else s.left(22) + "…"

func _faire_choix() -> void: # bande discrète : les véhicules et leurs couleurs
	_choix = PanelContainer.new(); _choix.visible = false; var st := StyleBoxFlat.new(); st.bg_color = Color(0.047, 0.059, 0.078, 0.62); st.set_corner_radius_all(18); st.set_content_margin_all(8); st.border_color = Color(1, 1, 1, 0.13); st.set_border_width_all(1); _choix.add_theme_stylebox_override("panel", st); add_child(_choix)
	var tout := VBoxContainer.new(); tout.add_theme_constant_override("separation", 6); _choix.add_child(tout); var ong := HBoxContainer.new(); ong.alignment = BoxContainer.ALIGNMENT_CENTER; ong.add_theme_constant_override("separation", 6); tout.add_child(ong)
	for i in 2:
		var b := Button.new(); b.text = ["Véhicules", "Jantes"][i]; b.focus_mode = FOCUS_NONE; b.custom_minimum_size = Vector2(132, 34); b.add_theme_font_size_override("font_size", 14); b.pressed.connect(func() -> void: ouvrir_choix(true, i == 1)); ong.add_child(b); _onglets.append(b)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 6); tout.add_child(v); _pages.append(v); _defile = ScrollContainer.new(); _defile.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; _defile.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER; _defile.custom_minimum_size.y = 104; _defile.scroll_deadzone = 12; v.add_child(_defile)
	_defile.get_h_scroll_bar().value_changed.connect(func(_x: float) -> void: _reste = 6.0)
	var l := HBoxContainer.new(); l.add_theme_constant_override("separation", 6); _defile.add_child(l)
	for f: Dictionary in Voiture.fiches():
		var b := Button.new(); b.focus_mode = FOCUS_NONE; b.custom_minimum_size = Vector2(142, 104); b.text = f.nom.replace("Jetour ", "").replace("Soueast ", "").replace("JMC ", ""); b.add_theme_font_size_override("font_size", 14); b.mouse_filter = MOUSE_FILTER_PASS
		b.icon = _vignette(f.cle); b.expand_icon = true; b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		b.pressed.connect(func() -> void: _reste = 6.0; jeu.choisir(f.cle)); l.add_child(b); _cartes[f.cle] = b
	var c := HBoxContainer.new(); c.add_theme_constant_override("separation", 10); c.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_child(c)
	for h: String in COULEURS:
		var b := Button.new(); b.focus_mode = FOCUS_NONE; b.custom_minimum_size = Vector2(34, 34); b.set_meta("couleur", h); c.add_child(b); _cartes["c" + h] = b
		b.pressed.connect(func() -> void: _reste = 6.0; jeu.choisir(jeu.voiture.fiche.cle, h))
	var j := VBoxContainer.new(); j.add_theme_constant_override("separation", 6); j.visible = false; tout.add_child(j); _pages.append(j); var dj := ScrollContainer.new(); dj.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; dj.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER; dj.custom_minimum_size.y = 104; dj.scroll_deadzone = 12; j.add_child(dj)
	dj.get_h_scroll_bar().value_changed.connect(func(_x: float) -> void: _reste = 6.0); var lj := HBoxContainer.new(); lj.add_theme_constant_override("separation", 6); lj.alignment = BoxContainer.ALIGNMENT_CENTER; lj.size_flags_horizontal = SIZE_EXPAND_FILL; dj.add_child(lj)
	for i in Jantes.STYLES.size():
		var b := Button.new(); b.focus_mode = FOCUS_NONE; b.custom_minimum_size = Vector2(112, 104); b.text = Jantes.STYLES[i]; b.add_theme_font_size_override("font_size", 14); b.mouse_filter = MOUSE_FILTER_PASS; b.set_meta("jante", i)
		b.icon = load("res://vignettes/jante_%d.png" % i) if ResourceLoader.exists("res://vignettes/jante_%d.png" % i) else null; b.expand_icon = true; b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP; b.pressed.connect(func() -> void: _reste = 9.0; jeu.chausser(i)); lj.add_child(b); _cartes["j%d" % i] = b
	var cj := HBoxContainer.new(); cj.add_theme_constant_override("separation", 10); cj.alignment = BoxContainer.ALIGNMENT_CENTER; j.add_child(cj)
	for i in Jantes.FINITIONS.size():
		var b := Button.new(); b.focus_mode = FOCUS_NONE; b.custom_minimum_size = Vector2(34, 34); b.set_meta("finition", i); b.tooltip_text = ["D'origine", "Argent", "Noir", "Bronze", "Or", "Rouge", "Blanc", "Couleur de la voiture"][i]; cj.add_child(b); _cartes["f%d" % i] = b; b.pressed.connect(func() -> void: _reste = 9.0; jeu.chausser(jeu._jante, i))

func marquer() -> void: # la voiture et la couleur en cours sont entourées
	for n: String in _cartes:
		var b: Button = _cartes[n]; var rond: bool = b.has_meta("couleur") or b.has_meta("finition"); var on: bool = b.get_meta("couleur") == jeu._couleur if b.has_meta("couleur") else b.get_meta("finition") == jeu._finition if rond else b.get_meta("jante") == jeu._jante if b.has_meta("jante") else n == jeu.voiture.fiche.cle; var fo := Color.WHITE
		if b.has_meta("couleur"): fo = Color(b.get_meta("couleur") if b.get_meta("couleur") else jeu.voiture.fiche.couleur)
		elif rond: var f: String = Jantes.FINITIONS[b.get_meta("finition")]; fo = Color("#5b6068") if f == "" else jeu.voiture.teinte if f == "auto" else Color(f)
		for etat in ["normal", "hover", "pressed"]:
			var s := StyleBoxFlat.new(); s.set_corner_radius_all(17 if rond else 13); s.set_content_margin_all(0 if rond else 6); s.set_border_width_all((3 if rond else 2) if on else 1); s.border_color = (Color.WHITE if rond else Color("#e8784e")) if on else Color(1, 1, 1, 0.22 if rond else 0.0)
			s.bg_color = fo if rond else Color(1, 1, 1, 0.16 if on else 0.05 if etat == "normal" else 0.11); b.add_theme_stylebox_override(etat, s)

func choix_ouvert() -> bool: return _choix.visible
func _vignette(n: String) -> Texture2D: return load("res://vignettes/%s.png" % n) if ResourceLoader.exists("res://vignettes/%s.png" % n) else null
func revoir_vignettes() -> void: for c: String in _cartes: _cartes[c].icon = _vignette(c)
func ouvrir_choix(on: bool, jantes := false) -> void:
	_onglet = int(jantes)
	for i in 2: _pages[i].visible = i == _onglet; _onglets[i].modulate.a = 1.0 if i == _onglet else 0.55
	if on: _bureau.visible = false
	var avant := _choix.visible and _onglet == 0; _choix.visible = on; _reste = 9.0 if jantes else 6.0; jeu.camera.vitrine = on and jantes; _cadrer()
	if on:
		if not avant: await get_tree().process_frame
		if _onglet: return
		var b: Control = _cartes[jeu.voiture.fiche.cle]; _defile.scroll_horizontal = int(b.position.x + b.size.x / 2 - _defile.size.x / 2)

func _cadrer() -> void:
	_choix.scale = Vector2.ONE * _k; _choix.position = Vector2(20, 72) * _k; _choix.size = Vector2(minf((size.x - 220 * _k) / _k, Voiture.fiches().size() * 148 + 12), 0)

func basculer_menu() -> void: _menu.pivot_offset = _menu.size / 2; _menu.scale = Vector2.ONE * minf(minf(_k, size.y / 620.0), size.x / 740.0); _menu.visible = not _menu.visible; get_tree().paused = _menu.visible; _doigts.clear(); relacher()

func relacher() -> void: _tourne = false; _libre = false; jeu.camera.tenu = false

func _notification(n: int) -> void:
	if n == NOTIFICATION_APPLICATION_FOCUS_OUT and _menu: relacher()
	if n == NOTIFICATION_WM_GO_BACK_REQUEST and _menu: basculer_menu()

func _boutons() -> Dictionary: # nom -> [centre, rayon]
	var s := size; var m := 26 * _k; var r := (80 if jeu.grands else 68) * _k; var d := {}
	d.auto = [Vector2(20 * _k + _large + 30 * _k, 37 * _k), 19 * _k]
	d.mission = [Vector2(20 * _k + _large + 76 * _k, 37 * _k), 19 * _k]
	d.tel = [Vector2(20 * _k + _large + 122 * _k, 37 * _k), 19 * _k]
	d.pause = [Vector2(maxf(s.x / 2, d.tel[0].x + 54 * _k), 30 * _k), 22 * _k]; d.carte = [Vector2(s.x - 96 * _k, 94 * _k), 76 * _k]
	if not tactile: return d
	var bas := s.y - m; var dte := s.x - m; var g := m + 32 * _k; var hg := s.y * 0.36 # colonne de gauche : ce qui sert à l'arrêt
	d.retour = [Vector2(g, hg), 29 * _k]
	if jeu.avions.pilote:
		var av: Avion = jeu.avions.pilote; d.vue = [Vector2(g + 70 * _k, hg), 29 * _k]; d.gaz = [Vector2(dte - r, bas - r * 2.9), r]; d.frein = [Vector2(dte - r, bas - r * 0.95), r * 0.9]
		if av.sol and absf(av.v) < 1.5: d.descendre = [Vector2(g + 148 * _k, hg), 34 * _k]
		return d
	if jeu.pieton.actif:
		d.poing = [Vector2(dte - r, bas - r * 1.05), r]; d.pied = [Vector2(dte - r * 2.95, bas - r * 0.8), r * 0.78]; d.esquive = [Vector2(dte - r * 2.45, bas - r * 2.42), r * 0.72]; d.courir = [Vector2(dte - r * 0.78, bas - r * 2.95), r * 0.68]
		if jeu.proche_voiture(): d.monter = [Vector2(g + 84 * _k, hg), 40 * _k]
		if not jeu.vivants.offre.is_empty(): d.agir = [Vector2(s.x / 2, bas - r * 0.55), r * 0.78]
		return d
	d.gaz = [Vector2(dte - r, bas - r * 1.05), r]; d.frein = [Vector2(dte - r * 3.0, bas - r * 0.86), r * 0.86]; d.nitro = [Vector2(dte - r * 2.5, bas - r * 2.5), r * 0.72]; d.main = [Vector2(dte - r * 0.78, bas - r * 2.95), r * 0.68]; d.klaxon = [Vector2(dte - r * 0.62, bas - r * 4.45), r * 0.56]
	d.vue = [Vector2(g + 70 * _k, hg), 29 * _k]; if jeu.voiture.vitesse_kmh() < 9.0: d.descendre = [Vector2(g + 148 * _k, hg), 34 * _k]
	if jeu.fleches: d.gauche = [Vector2(m + r * 0.95, bas - r * 1.0), r * 0.95]; d.droite = [Vector2(m + r * 3.1, bas - r * 1.0), r * 0.95]
	return d

func _input(e: InputEvent) -> void:
	if jeu.pret and (e is InputEventKey or e is InputEventMouseButton or e is InputEventScreenTouch): telephone.commencer() # la partie commence : le téléphone va sonner
	if get_tree().paused: return
	if e is InputEventScreenTouch:
		var p := (e as InputEventScreenTouch).position # déjà en coordonnées de l'affichage
		if e.pressed:
			tactile = true
			if _sur_panneau(p): return
			var role := _touche_sous(p)
			if role == "" and p.x < size.x * 0.40 and p.y > size.y * 0.42 and (jeu.pieton.actif or jeu.avions.pilote or not jeu.fleches): role = "manche" if jeu.pieton.actif or jeu.avions.pilote else "volant" # partout ailleurs, le doigt tourne autour de la voiture
			match role:
				"pause": basculer_menu(); return
				"carte": carte.ouvrir(); return
				"auto": ouvrir_choix(not _choix.visible); return
				"mission": ouvrir_missions(not _bureau.visible); return
				"tel": telephone.basculer(); return
				"retour": jeu.remettre(); return
				"vue": jeu.camera.suivante(); return
				"klaxon": jeu.klaxonner()
				"descendre", "monter": jeu.changer_place(); return
				"poing": jeu.pieton.frapper()
				"pied": jeu.pieton.frapper(true)
				"esquive": jeu.pieton.esquiver()
				"agir": jeu.vivants.agir(); return
			if role not in ["", "volant", "manche"]: Input.vibrate_handheld(12) # la touche répond sous le pouce
			if role == "": role = "regard" # ailleurs sur l'écran : on tourne autour de la voiture
			_doigts[e.index] = [role, p, p]
		else: _doigts.erase(e.index)
		jeu.camera.tenu = _doigts.values().any(func(d: Array) -> bool: return d[0] == "regard")
	elif e is InputEventScreenDrag and _doigts.has(e.index):
		var d: Array = _doigts[e.index]; var p1 := (e as InputEventScreenDrag).position
		if d[0] == "regard": jeu.camera.tourner((p1 - d[2]) / size.y * 3.4)
		if d[0] in GLISSE: var ro := _touche_sous(p1); if ro in GLISSE: d[0] = ro # le pouce glisse d'une pédale à l'autre sans se lever
		d[2] = p1
		if d[0] == "volant": d[1].x = clampf(d[1].x, p1.x - 96 * _k, p1.x + 96 * _k) # la base suit le pouce : on contre-braque aussitôt, sans tout refaire en arrière
	elif e is InputEventMouseMotion and e.device != InputEvent.DEVICE_ID_EMULATION:
		if _tourne or _libre: # le curseur seul ne fait rien : clic droit maintenu, ou double clic
			_bouge += e.relative.length(); if e.relative.length() < size.x * 0.25: jeu.camera.tourner(e.relative / size.x * TAU * 1.15)
	elif e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: jeu.camera.zoomer(0.93 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.075)
	elif e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		if not e.pressed:
			_tourne = false; _libre = _libre and _bouge <= 6.0 # double clic maintenu puis relâché : terminé
		else:
			var bs := _boutons(); _libre = false
			if e.button_index == MOUSE_BUTTON_LEFT:
				if e.position.distance_to(bs.pause[0]) < bs.pause[1] * 1.2: basculer_menu(); return
				if e.position.distance_to(bs.carte[0]) < bs.carte[1]: carte.ouvrir(); return
				if e.position.distance_to(bs.auto[0]) < bs.auto[1] * 1.2: ouvrir_choix(not _choix.visible); return
				if e.position.distance_to(bs.mission[0]) < bs.mission[1] * 1.2: ouvrir_missions(not _bureau.visible); return
				if e.position.distance_to(bs.tel[0]) < bs.tel[1] * 1.2: telephone.basculer(); return
				if jeu.pieton.actif: if not _sur_panneau(e.position): jeu.pieton.frapper(); return
				if not e.double_click or _sur_panneau(e.position): jeu.camera.tenu = false; return
				_libre = true
			_tourne = true; _bouge = 0.0
		jeu.camera.tenu = _tourne or _libre

const GLISSE := ["gaz", "frein", "nitro", "main", "gauche", "droite"]
func _touche_sous(p: Vector2) -> String: # la touche la plus proche du doigt, avec un peu de marge
	var n := ""; var m := 1.35; var bs := _boutons()
	for k: String in bs: var e: float = p.distance_to(bs[k][0]) / bs[k][1]; if e < m: m = e; n = k
	return n
func _sur_panneau(p: Vector2) -> bool: return telephone.sous(p) or jeu.vivants.sous(p) or _choix.visible and _choix.get_global_rect().has_point(p) or _bureau.visible and _bureau.get_global_rect().has_point(p)
var _parti := false # l'accélération seule commence au premier appui
func commandes() -> Dictionary:
	var c := {volant = 0.0, gaz = 0.0, frein = false, main = false, nitro = false, klaxon = false, manche = Vector2.ZERO, courir = false, parade = false}
	for d: Array in _doigts.values():
		match d[0]:
			"volant": var x: float = (d[2].x - d[1].x) / (90 * _k); c.volant = signf(x) * pow(minf(maxf(0.0, absf(x) - 0.05) / 0.95, 1), 1.25 if jeu.conduite == "Sport" else 1.5)
			"manche": c.manche = ((d[2] - d[1]) / (66 * _k)).limit_length(1.0)
			"courir": c.courir = true
			"esquive": c.parade = true
			"gaz": c.gaz = 1.0
			"gauche": c.volant = -1.0
			"droite": c.volant = 1.0
			"nitro": c.nitro = true; c.gaz = 1.0
			"main": c.main = true
			"klaxon": c.klaxon = true
			"frein": c.frein = true
	_parti = tactile and (_parti or c.gaz > 0) and not (c.frein and jeu.voiture.vitesse_kmh() < 4.0) # freiner jusqu'à l'arrêt : on reste arrêté
	if _parti and jeu.gaz_auto and not jeu.avions.pilote and not c.frein and not c.main: c.gaz = maxf(c.gaz, 0.75)
	return c

func _process(dt: float) -> void:
	_k = clampf(minf(size.x, size.y) / 720.0, 0.7, 1.6); _actualiser(dt); _buller(dt)
	if _choix.visible:
		_reste -= dt; _cadrer()
		if _reste <= 0: _choix.visible = false
	elif jeu.camera.vitrine: jeu.camera.vitrine = false
	if _bureau.visible: _bureau.scale = Vector2.ONE * _k; _bureau.size = Vector2.ZERO; _bureau.position = Vector2(20, 72) * _k
	if _avis_t > 0: _avis_t -= dt; _avis.modulate.a = clampf(_avis_t * 1.6, 0, 1); _avis.scale = Vector2.ONE * _k; _avis.size = Vector2(size.x * 0.72 / _k, 0); _avis.position = Vector2(size.x * 0.14, size.y * 0.21); _avis.visible = _avis_t > 0

func _lieu() -> String: # le lieu tout proche, sinon le grand carrefour, sinon la rue où l'on roule
	_rue_t -= 1
	if _rue_t <= 0:
		_rue_t = 30; var q: Quartier = jeu.quartier; var p: Vector2 = jeu.vie.foyer(); var mieux := 1.0; var quart := ""; var dq := INF; var nom := ""
		for l: Array in q.lieux:
			var d := p.distance_to(Vector2(l[1], l[2])); if l[3] == "quartier" and d < dq: dq = d; quart = l[0]
			var r: float = 72.0 if l[3] == "quartier" else 62.0 if l[4] > 2 else 40.0; if d / r < mieux: mieux = d / r; nom = l[0]
		if nom == "":
			var m := 24.0; nom = quart
			for k in q.proches(p):
				var t: Dictionary = q.troncons[k]; if t.n == "" or not t.cadre.has_point(p): continue
				for i in range(0, t.p.size() - 1, 2): var d := p.distance_to(Geometry2D.get_closest_point_to_segment(p, t.p[i], t.p[mini(i + 2, t.p.size() - 1)])); if d < m: m = d; nom = t.n
		_rue_n = nom
	return _rue_n

func _pilule(r: Rect2, a: float) -> void:
	var s := StyleBoxFlat.new(); s.bg_color = Color(0.047, 0.059, 0.078, a); s.set_corner_radius_all(int(r.size.y / 2)); s.border_color = Color(1, 1, 1, 0.13); s.set_border_width_all(1); s.anti_aliasing_size = 0.7; draw_style_box(s, r)

func _draw() -> void:
	var f := get_theme_default_font(); var v: Voiture = jeu.voiture; var k := _k; var blanc := Color(0.96, 0.95, 0.94)
	# capsule : quartier et distance, puis filet de nitro
	var t1: String = _lieu(); var t2: String = Telephone.date_dite(jeu.jour, false) + "  " + jeu.heure_dite(); var z := int(19 * k); var w1 := f.get_string_size(t1, 0, -1, z).x; var w2 := f.get_string_size(t2, 0, -1, z).x; var x := 20 * k; var y := 18 * k; var h := 38 * k; var w := w1 + w2 + 62 * k; _large = w
	_pilule(Rect2(x, y, w, h), 0.5); draw_string(f, Vector2(x + 18 * k, y + h * 0.68), t1, 0, -1, z, blanc); draw_rect(Rect2(x + 31 * k + w1, y + h * 0.28, 1, h * 0.44), Color(1, 1, 1, 0.25)); draw_string(f, Vector2(x + 44 * k + w1, y + h * 0.68), t2, 0, -1, z, Color(blanc, 0.8))
	var n := Rect2(x + 18 * k, y + h + 7 * k, w - 36 * k, 4.5 * k); draw_rect(n, Color(0.05, 0.06, 0.08, 0.45)); var pi_: Pieton = jeu.pieton; var vole: bool = jeu.avions.pilote != null; var pied := pi_.actif or vole; if vole: jeu.avions.dessiner(self, f, k)
	if pi_.actif: draw_rect(Rect2(n.position, Vector2(n.size.x * pi_.pv / 100.0, n.size.y)), Color("#ff5b45") if pi_.pv < 35 else Color("#6fdc84")) # à pied, le filet montre la santé
	elif not vole: draw_rect(Rect2(n.position, Vector2(n.size.x * v.nitro, n.size.y)), Color("#cfe9ff") if v.nitro_on and v.nitro > 0 else Color("#4f9bea"))
	var of: Dictionary = jeu.vivants.offre
	if pi_.actif and (not tactile and jeu.proche_voiture() or not of.is_empty()): var te: String = ("" if tactile else "F : ") + of.texte if not of.is_empty() else "Entrée : monter"; var ze := int(17 * k); var we := f.get_string_size(te, 0, -1, ze).x; _pilule(Rect2(size.x / 2 - we / 2 - 16 * k, size.y - 66 * k, we + 32 * k, 34 * k), 0.6); draw_string(f, Vector2(size.x / 2 - we / 2, size.y - 43 * k), te, 0, -1, ze, blanc)
	var c := Vector2(size.x / 2, size.y - 62 * k)
	if jeu.voiture.arriere < 6.0 and not pied: # radar de recul : trois arcs et la distance
		var dr: float = maxf(0.0, jeu.voiture.arriere); var cr := Color("#ff4d3a") if dr < 1.2 else Color("#ffb02e") if dr < 2.8 else Color("#5fe08a")
		for i in 3: draw_arc(c + Vector2(0, -78 * k), (14 + i * 9) * k, PI * 0.2, PI * 0.8, 16, Color(cr, 1.0 if dr < 1.2 + i * 1.8 or i == 2 else 0.22), 4 * k, true)
		var td := ("%.1f m" % dr).replace(".", ","); draw_string_outline(f, c + Vector2(-22 * k, -84 * k), td, 0, -1, int(17 * k), 4, Color(0, 0, 0, 0.6)); draw_string(f, c + Vector2(-22 * k, -84 * k), td, 0, -1, int(17 * k), cr)
	if jeu.but_nom != "": # destination sous le petit plan
		var zb := int(15 * k); var t := "%s · %s" % [jeu.but_nom, ("%d m" % (int(jeu.reste / 10) * 10)) if jeu.reste < 1000 else ("%.1f km" % (jeu.reste / 1000)).replace(".", ",")]; var wt := f.get_string_size(t, 0, -1, zb).x; var r := Rect2(size.x - 20 * k - wt - 24 * k, 180 * k, wt + 24 * k, 28 * k); _pilule(r, 0.55); draw_string(f, r.position + Vector2(12, 19.5) * k, t, 0, -1, zb, Color("#9fd0ff"))
	var vo: int = v.feux_oranges if v.allume else 0
	for s: float in [-1.0, 1.0]: if not pied and (vo == 2 or vo == int(s)): var o := c + Vector2(s * 76, 4) * k; draw_colored_polygon(PackedVector2Array([o + Vector2(s * 13, 0) * k, o + Vector2(0, -11) * k, o + Vector2(0, -4.5) * k, o + Vector2(-s * 11, -4.5) * k, o + Vector2(-s * 11, 4.5) * k, o + Vector2(0, 4.5) * k, o + Vector2(0, 11) * k]), Color("#58e07a"))
	if v.degats > 0.04 and not pied: draw_arc(c, 60 * k, PI * 0.25, PI * (0.25 + 0.5 * v.degats), 24, Color("#ff5b45") if v.degats > 0.65 else Color("#ffb02e"), 3.5 * k, true) # état de la carrosserie
	var li: String = jeu.missions.ligne()
	if li != "" and not jeu.camera.recul: var zl := int(17 * k); var wl := f.get_string_size(li, 0, -1, zl).x; _pilule(Rect2(size.x / 2 - wl / 2 - 16 * k, 62 * k, wl + 32 * k, 34 * k), 0.6); draw_string(f, Vector2(size.x / 2 - wl / 2, 85 * k), li, 0, -1, zl, Color("#ff8f78") if "retard" in li else Color("#ffd28a"))
	if jeu.camera.recul: # rappel discret : on regarde vers l'arrière
		var tr := "MARCHE ARRIÈRE"; var zr := int(16 * k); var wr := f.get_string_size(tr, 0, -1, zr).x; _pilule(Rect2(size.x / 2 - wr / 2 - 16 * k, 66 * k, wr + 32 * k, 32 * k), 0.55); draw_string(f, Vector2(size.x / 2 - wr / 2, 88 * k), tr, 0, -1, zr, Color("#ffb39c"))
	# touches
	var bs := _boutons(); var tenu := {}
	for d: Array in _doigts.values(): tenu[d[0]] = true
	for nom: String in bs:
		if nom == "carte": continue
		var b: Array = bs[nom]; var o: Vector2 = b[0]; var r: float = b[1]; var on := tenu.has(nom); draw_circle(o, r, Color(1, 1, 1, 0.26) if on else Color(0.05, 0.06, 0.08, 0.34), true, -1, true); draw_arc(o, r, 0, TAU, 48, Color(1, 1, 1, 0.32), 1.6 * k, true); var i := r * 0.42
		match nom:
			"pause": draw_rect(Rect2(o + Vector2(-0.8, -0.8) * i, Vector2(0.5, 1.6) * i), blanc); draw_rect(Rect2(o + Vector2(0.3, -0.8) * i, Vector2(0.5, 1.6) * i), blanc)
			"auto":
				var q0 := PackedVector2Array()
				for a0: Vector2 in [Vector2(-1.5, 0.45), Vector2(-1.5, -0.1), Vector2(-1.15, -0.2), Vector2(-0.8, -0.85), Vector2(0.55, -0.85), Vector2(1.0, -0.2), Vector2(1.5, 0.0), Vector2(1.5, 0.45)]: q0.append(o + a0 * i * 0.9)
				draw_colored_polygon(q0, blanc); draw_circle(o + Vector2(-0.8, 0.45) * i, i * 0.4, blanc, true, -1, true); draw_circle(o + Vector2(0.8, 0.45) * i, i * 0.4, blanc, true, -1, true)
			"mission": draw_circle(o, i * 1.05, Color("#ffc36b"), true, -1, true); draw_circle(o, i * 0.78, Color(0.05, 0.06, 0.08, 0.55), false, 1.6 * k, true); var zf := int(i * 1.5); draw_string(f, o + Vector2(-f.get_string_size("F", 0, -1, zf).x / 2, zf * 0.36), "F", 0, -1, zf, Color("#3a2408"))
			"tel": var bt := StyleBoxFlat.new(); bt.bg_color = Color("#8fe0a8") if telephone.page == "sonne" else blanc; bt.set_corner_radius_all(int(3 * k)); draw_style_box(bt, Rect2(o - Vector2(0.62, 1.15) * i, Vector2(1.24, 2.3) * i)); draw_rect(Rect2(o - Vector2(0.44, 0.85) * i, Vector2(0.88, 1.5) * i), Color(0.05, 0.06, 0.08, 0.85)); draw_circle(o + Vector2(0, 0.9) * i, i * 0.13, Color(0.05, 0.06, 0.08, 0.85), true, -1, true)
			"gaz": draw_polyline(PackedVector2Array([o + Vector2(-i, i * 0.35), o + Vector2(0, -i * 0.65), o + Vector2(i, i * 0.35)]), blanc, 5 * k, true)
			"frein": draw_polyline(PackedVector2Array([o + Vector2(-i, -i * 0.35), o + Vector2(0, i * 0.65), o + Vector2(i, -i * 0.35)]), Color("#ff8a73"), 5 * k, true)
			"gauche", "droite": var sg := -1.0 if nom == "gauche" else 1.0; draw_polyline(PackedVector2Array([o + Vector2(-0.35 * sg, -1) * i, o + Vector2(0.65 * sg, 0) * i, o + Vector2(-0.35 * sg, 1) * i]), blanc, 5 * k, true)
			"klaxon": draw_colored_polygon(PackedVector2Array([o + Vector2(-0.9, -0.3) * i, o + Vector2(-0.3, -0.3) * i, o + Vector2(0.5, -0.95) * i, o + Vector2(0.5, 0.95) * i, o + Vector2(-0.3, 0.3) * i, o + Vector2(-0.9, 0.3) * i]), blanc); draw_arc(o + Vector2(0.4, 0) * i, i * 0.8, -0.7, 0.7, 10, blanc, 2 * k, true)
			"vue": draw_rect(Rect2(o - Vector2(i, i * 0.7), Vector2(i * 2, i * 1.4)), blanc, false, 2 * k); draw_circle(o, i * 0.4, blanc, false, 2 * k, true)
			"retour": draw_arc(o, i, -PI * 0.35, PI * 1.35, 24, blanc, 2.5 * k, true); draw_colored_polygon(PackedVector2Array([o + Vector2(0.05, -1.55) * i, o + Vector2(0.95, -0.95) * i, o + Vector2(0.1, -0.35) * i]), blanc)
			_: var tx: String = MOTS[nom]; var zt := int(minf(r * 0.42, r * 0.42 * r * 1.55 / f.get_string_size(tx, 0, -1, int(r * 0.42)).x)); var wt := f.get_string_size(tx, 0, -1, zt).x; draw_string(f, o + Vector2(-wt / 2, zt * 0.36), tx, 0, -1, zt, blanc)
		if nom == "nitro": draw_arc(o, r + 5 * k, -PI / 2, -PI / 2 + TAU * maxf(v.nitro, 0.01), 48, Color("#7fc0ff"), 4 * k, true)
	for d: Array in _doigts.values():
		if d[0] == "volant": _volant(d[1], 84 * k, commandes().volant, 0.75)
	if pied and tactile:
		var o0 := Vector2(130 * k, size.y - 120 * k); var man := Vector2.ZERO; for d: Array in _doigts.values(): if d[0] == "manche": o0 = d[1]; man = commandes().manche
		draw_circle(o0, 74 * k, Color(0.05, 0.06, 0.08, 0.3), true, -1, true); draw_arc(o0, 74 * k, 0, TAU, 48, Color(1, 1, 1, 0.35), 2 * k, true); draw_circle(o0 + man * 50 * k, 32 * k, Color(1, 1, 1, 0.55), true, -1, true)
	if tactile and not pied and not jeu.fleches and not tenu.has("volant"): _volant(Vector2(130 * k, size.y - 120 * k), 70 * k, 0.0, 0.38)

const MOTS := {"nitro": "N2O", "main": "DRIFT", "poing": "POING", "pied": "PIED", "esquive": "ESQUIVE", "courir": "COURIR", "monter": "MONTER", "descendre": "SORTIR", "agir": "OK"}

## Un vrai volant sous le pouce : il tourne avec le doigt.
func _volant(o: Vector2, r: float, v: float, a: float) -> void:
	var t := v * 1.9; var c := Color(1, 1, 1, a); draw_circle(o, r * 1.08, Color(0.05, 0.06, 0.08, a * 0.45), true, -1, true); draw_arc(o, r, 0, TAU, 56, Color(0.05, 0.06, 0.08, a), r * 0.24, true); draw_arc(o, r, 0, TAU, 56, c, r * 0.13, true)
	for x: float in [0.0, PI, PI / 2]: draw_line(o + Vector2.from_angle(t + x) * r * 0.26, o + Vector2.from_angle(t + x) * r * 0.95, c, r * 0.12, true)
	draw_circle(o, r * 0.28, c, true, -1, true); draw_arc(o, r, t - PI / 2 - 0.12, t - PI / 2 + 0.12, 8, Color("#e8784e"), r * 0.15, true)
