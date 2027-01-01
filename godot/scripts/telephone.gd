class_name Telephone extends Control
## Le téléphone du joueur : il sonne, on décroche, on appelle, on lit ses messages, on regarde le calendrier et l'heure. T l'ouvre et le ferme.
const MOIS := ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
const JOURS := ["dimanche", "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]
const FETES := {"1-1": "Jour de l'An", "27-4": "Fête de l'Indépendance", "1-5": "Fête du Travail", "21-6": "Journée des Martyrs", "15-8": "Assomption", "1-11": "Toussaint", "25-12": "Noël"}
## Les contacts : couleur, puis ce qu'ils disent quand on les appelle. « > » : c'est le joueur qui parle. Le dernier mot est l'action.
const CONTACTS := {
	"Maman": {c = "#e0618a", l = ["Allô mon enfant ! Tu as mangé ?", "> Oui maman, t'inquiète.", "Bon. Conduis doucement, hein."], a = ""},
	"Kossi": {c = "#4f9bea", l = ["Gars ! On est où ?", "> En ville. Tu as un truc pour moi ?", "Un client attend. Je t'envoie l'adresse."], a = "Taxi"},
	"Le patron": {c = "#c9913c", l = ["Oui, allô ?", "> Patron, il y a du travail ?", "Un colis à livrer, et vite. Regarde ta carte."], a = "Livraison"},
	"Afi": {c = "#9a6ae0", l = ["Coucou toi !", "> On se voit où ?", "À la plage. Je t'y attends."], a = "Plage de Lomé"},
	"Dépannage": {c = "#57b37a", l = ["Garage Bè, bonjour.", "> Ma voiture est abîmée.", "Ne bouge pas, on s'en occupe."], a = "reparer"},
	"Voiturier": {c = "#6a7686", l = ["Oui chef ?", "> Amène-moi la voiture, s'il te plaît.", "Tout de suite. Regarde derrière toi !"], a = "voiture"},
}
## Les appels reçus, selon l'heure : qui, de quelle heure à quelle heure, ce qui se dit, puis l'action si on accepte.
const APPELS := [
	["Maman", 5, 11, ["Bonjour mon enfant ! Déjà debout ?", "> Oui maman, je sors la voiture.", "Passe au marché si tu peux. Et sois prudent !"], ""],
	["Le patron", 7, 17, ["Tu es libre ? J'ai un colis qui attend.", "> J'arrive, patron.", "Je t'ai mis l'adresse sur la carte."], "Livraison"],
	["Kossi", 9, 20, ["Gars, un client cherche un taxi !", "> Envoie, je prends.", "C'est sur ta carte. File !"], "Taxi"],
	["Afi", 15, 22, ["Tu fais quoi ce soir ?", "> Rien de spécial.", "Alors viens à la plage, il y a de la musique !"], "Plage de Lomé"],
	["Kossi", 18, 24, ["Course pressée, ça paie double !", "> Dis-moi tout.", "Regarde ta carte, et fonce… doucement."], "Express"],
	["Maman", 19, 24, ["Il est tard. Tu rentres quand ?", "> Bientôt maman.", "Ne traîne pas dans la rue, hein."], ""],
]
var jeu: Node3D
var page := "" # fermé si vide : accueil, contacts, messages, calendrier, attendre, sonne, appel
var messages: Array = [] # [qui, texte, heure, lu]
var _corps := PanelContainer.new()
var _v := VBoxContainer.new()
var _haut := Label.new()
var _sonnerie := AudioStreamPlayer.new()
var _bip := AudioStreamPlayer.new()
var _appel := {} # qui, l, a
var _ligne := 0
var _ligne_t := 0.0
var _sonne_t := 0.0
var _prochain := INF # secondes avant le prochain appel
var _mois := 0
var _texte: Label
var _ouverture := 0.0
var _vibre := 0.0

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; _corps.visible = false; add_child(_corps); _corps.add_theme_stylebox_override("panel", _fond(Color("#0d0f14"), 34, 12, Color(1, 1, 1, 0.28), 2)); _corps.custom_minimum_size = Vector2(290, 0)
	var t := VBoxContainer.new(); t.add_theme_constant_override("separation", 8); _corps.add_child(t); _haut.add_theme_font_size_override("font_size", 14); _haut.add_theme_color_override("font_color", Color(1, 1, 1, 0.85)); _haut.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; t.add_child(_haut); _v.add_theme_constant_override("separation", 7); _v.custom_minimum_size = Vector2(266, 400); t.add_child(_v)
	_sonnerie.stream = load("res://sons/sonnerie.wav"); _sonnerie.volume_db = -7; _bip.stream = load("res://sons/message.wav"); _bip.volume_db = -9; add_child(_sonnerie); add_child(_bip)
	messages.append(["Kossi", "Bienvenue à Lomé ! Ouvre tes contacts et appelle-moi si tu cherches du travail.", "", false])

static func _fond(c: Color, r: int, marge := 0, bord := Color.TRANSPARENT, ep := 0) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.set_corner_radius_all(r); s.set_content_margin_all(marge); s.border_color = bord; s.set_border_width_all(ep); return s
func _mot(t: String, z := 16, c := Color(1, 1, 1, 0.92), centre := true) -> Label: var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", z); l.add_theme_color_override("font_color", c); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if centre else HORIZONTAL_ALIGNMENT_LEFT; l.custom_minimum_size.x = 120; l.size_flags_horizontal = SIZE_EXPAND_FILL; return l
func _bouton(t: String, a: Callable, c := Color(1, 1, 1, 0.09), z := 16, h := 46) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = FOCUS_NONE; b.custom_minimum_size = Vector2(0, h); b.add_theme_font_size_override("font_size", z); b.size_flags_horizontal = SIZE_EXPAND_FILL; for e: String in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(e, _fond(c if e == "normal" else c.lightened(0.14), 14, 8))
	b.pressed.connect(a); return b
func _espace() -> Control: var c := Control.new(); c.size_flags_vertical = SIZE_EXPAND_FILL; c.mouse_filter = MOUSE_FILTER_IGNORE; return c

func ouvert() -> bool: return page != ""
func cadre() -> Rect2: return Rect2(_corps.position, _corps.size * _corps.scale)
func sous(p: Vector2) -> bool: return _corps.visible and cadre().grow(6).has_point(p)
func basculer() -> void:
	if page == "sonne": decrocher()
	elif page == "": aller("accueil")
	elif page == "appel": raccrocher()
	else: aller("")

func aller(p: String) -> void:
	page = p; for c in _v.get_children(): _v.remove_child(c); c.queue_free()
	_corps.visible = p != ""; _texte = null; if jeu.pieton.actif: if p == "": jeu.pieton.ranger_telephone()
	elif p not in ["sonne"]: jeu.pieton.sortir_telephone("appel" if p == "appel" else "ecran")
	if p == "": return
	jeu.hud.ouvrir_missions(false); jeu.hud._choix.visible = false; _corps.reset_size(); call("_page_" + p); _placer()

func _retour(titre: String) -> void:
	var h := HBoxContainer.new(); h.add_child(_bouton("‹", aller.bind("accueil"), Color(1, 1, 1, 0.09), 22, 38)); h.get_child(0).size_flags_horizontal = SIZE_FILL; h.get_child(0).custom_minimum_size.x = 42; h.add_child(_mot(titre, 19)); var z := Control.new(); z.custom_minimum_size.x = 42; h.add_child(z); _v.add_child(h)

func _page_accueil() -> void:
	_heure = _mot(jeu.heure_dite(), 46); _v.add_child(_heure); _v.add_child(_mot(date_dite(jeu.jour, true), 15, Color(1, 1, 1, 0.7))); _v.add_child(_espace()); var g := GridContainer.new(); g.columns = 3; g.add_theme_constant_override("h_separation", 20); g.add_theme_constant_override("v_separation", 12); g.size_flags_horizontal = SIZE_SHRINK_CENTER; _v.add_child(g); var nl := messages.filter(func(m: Array) -> bool: return not m[3]).size()
	for x: Array in [["Appels", "#3fbf6a", aller.bind("contacts")], ["Messages", "#4f9bea", aller.bind("messages")], ["Carte", "#e8784e", func() -> void: aller(""); jeu.hud.carte.ouvrir()], ["Agenda", "#e04f5f", func() -> void: _mois = 0; aller("calendrier")], ["Courses", "#d9a13a", func() -> void: aller(""); jeu.hud.ouvrir_missions(true)], ["Voitures", "#6a7686", func() -> void: aller(""); jeu.hud.ouvrir_choix(true)], ["Radio", "#9a6ae0", func() -> void: jeu.changer_radio()], ["Météo", "#3fa7c4", func() -> void: jeu.changer_meteo()], ["Attendre", "#54609c", aller.bind("attendre")]]:
		var c := VBoxContainer.new(); c.add_theme_constant_override("separation", 3); var b := _bouton("", x[2], Color(x[1]), 20, 62); b.custom_minimum_size.x = 62; b.size_flags_horizontal = SIZE_SHRINK_CENTER; for e: String in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(e, _fond(Color(x[1]) if e == "normal" else Color(x[1]).lightened(0.15), 17))
		var nom: String = x[0]; b.draw.connect(func() -> void: _icone(b, nom); if nom == "Messages" and nl: b.draw_circle(Vector2(56, 6), 10, Color("#ff4d3a")); b.draw_string(get_theme_default_font(), Vector2(52, 11), str(nl), 0, -1, 13)); c.add_child(b); var l := _mot(nom, 12, Color(1, 1, 1, 0.8)); l.custom_minimum_size.x = 62; l.autowrap_mode = TextServer.AUTOWRAP_OFF; c.add_child(l); g.add_child(c)
	_v.add_child(_espace()); _v.add_child(_mot(Missions.prix(jeu.missions.argent), 17, Color("#ffd28a")))

func _icone(b: Control, n: String) -> void:
	var o := b.size / 2; var w := Color.WHITE
	match n:
		"Appels": b.draw_arc(o + Vector2(9, -9), 22, PI * 0.56, PI * 0.94, 14, w, 6, true); for a: float in [0.56, 0.94]: b.draw_circle(o + Vector2(9, -9) + Vector2.from_angle(PI * a) * 20.5, 5.5, w, true, -1, true)
		"Messages": b.draw_style_box(_fond(w, 9), Rect2(o - Vector2(16, 14), Vector2(32, 23))); b.draw_colored_polygon(PackedVector2Array([o + Vector2(-9, 6), o + Vector2(2, 6), o + Vector2(-10, 17)]), w)
		"Carte": b.draw_circle(o - Vector2(0, 5), 11, w, true, -1, true); b.draw_colored_polygon(PackedVector2Array([o + Vector2(-9.5, 1), o + Vector2(9.5, 1), o + Vector2(0, 18)]), w); b.draw_circle(o - Vector2(0, 5), 4.5, Color("#e8784e"), true, -1, true)
		"Agenda": b.draw_style_box(_fond(w, 5), Rect2(o - Vector2(15, 14), Vector2(30, 29))); b.draw_rect(Rect2(o - Vector2(15, 7), Vector2(30, 3)), Color("#e04f5f")); var d := str(Time.get_datetime_dict_from_unix_time(jeu.jour * 86400).day); var f := get_theme_default_font(); b.draw_string(f, o + Vector2(-f.get_string_size(d, 0, -1, 16).x / 2, 11), d, 0, -1, 16, Color("#22252c"))
		"Courses": b.draw_circle(o, 16, w, true, -1, true); var f := get_theme_default_font(); b.draw_string(f, o + Vector2(-f.get_string_size("F", 0, -1, 22).x / 2, 8), "F", 0, -1, 22, Color("#d9a13a"))
		"Voitures": b.draw_colored_polygon(PackedVector2Array([o + Vector2(-18, 6), o + Vector2(-18, -2), o + Vector2(-12, -3), o + Vector2(-7, -11), o + Vector2(7, -11), o + Vector2(12, -3), o + Vector2(18, -1), o + Vector2(18, 6)]), w); for s: float in [-10.0, 10.0]: b.draw_circle(o + Vector2(s, 7), 5, w, true, -1, true)
		"Radio": b.draw_circle(o + Vector2(-8, 10), 5.5, w, true, -1, true); b.draw_circle(o + Vector2(9, 6), 5.5, w, true, -1, true); b.draw_polyline(PackedVector2Array([o + Vector2(-4, 10), o + Vector2(-4, -11), o + Vector2(13, -15), o + Vector2(13, 6)]), w, 3.5, true)
		"Météo": b.draw_circle(o + Vector2(7, -6), 9, Color("#ffd76a"), true, -1, true); for q: Array in [[-8, 5, 8], [2, 2, 10], [11, 6, 7]]: b.draw_circle(o + Vector2(q[0], q[1]), q[2], w, true, -1, true)
		"Attendre": b.draw_circle(o, 15, w, false, 3.5, true); b.draw_polyline(PackedVector2Array([o + Vector2(0, -9), o, o + Vector2(7, 4)]), w, 3.5, true)

func _page_contacts() -> void:
	_retour("Appels")
	for n: String in CONTACTS:
		var b := _bouton(n, appeler.bind(n)); var c := Color(CONTACTS[n].c); b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		for e: String in ["normal", "hover", "pressed"]: (b.get_theme_stylebox(e) as StyleBoxFlat).content_margin_left = 54
		b.draw.connect(func() -> void: b.draw_circle(Vector2(27, 23), 16, c, true, -1, true); var f := get_theme_default_font(); b.draw_string(f, Vector2(27 - f.get_string_size(n[0], 0, -1, 18).x / 2, 29), n[0], 0, -1, 18)); _v.add_child(b)
func _page_messages() -> void:
	_retour("Messages"); var l := messages.slice(-5); l.reverse()
	for m: Array in l: m[3] = true; var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", _fond(Color(1, 1, 1, 0.09), 14, 10)); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 1); p.add_child(v); v.add_child(_mot(m[0] + ("  ·  " + m[2] if m[2] else ""), 13, Color("#9fd0ff"), false)); v.add_child(_mot(m[1], 15, Color(1, 1, 1, 0.92), false)); _v.add_child(p)
func _page_attendre() -> void:
	_retour("Attendre"); _v.add_child(_mot("Passer le temps jusqu'à…", 15, Color(1, 1, 1, 0.7)))
	for x: Array in [["Une heure de plus", -1.0], ["Le matin · 7 h", 7.0], ["Midi · 12 h", 12.0], ["Le soir · 17 h 30", 17.5], ["La nuit · 21 h", 21.0]]: _v.add_child(_bouton(x[0], func() -> void: jeu.avancer(x[1] if x[1] >= 0 else fmod(jeu.horloge + 1.0, 24.0)); aller("accueil")))
func _page_calendrier() -> void:
	var d := Time.get_datetime_dict_from_unix_time(jeu.jour * 86400); var n: int = d.year * 12 + d.month - 1 + _mois; var an := n / 12; var mo := n % 12 + 1; _retour("Agenda"); var h := HBoxContainer.new(); _v.add_child(h); var pas := func(s: String, k: int) -> Button: var b := _bouton(s, func() -> void: _mois += k; aller("calendrier"), Color(1, 1, 1, 0.09), 18, 34); b.size_flags_horizontal = SIZE_FILL; b.custom_minimum_size.x = 38; return b
	h.add_child(pas.call("‹", -1)); h.add_child(_mot("%s %d" % [MOIS[mo - 1].capitalize(), an], 17)); h.add_child(pas.call("›", 1)); var g := GridContainer.new(); g.columns = 7; g.size_flags_horizontal = SIZE_SHRINK_CENTER; g.add_theme_constant_override("h_separation", 2); g.add_theme_constant_override("v_separation", 2); _v.add_child(g); var u0 := int(Time.get_unix_time_from_datetime_dict({year = an, month = mo, day = 1, hour = 0, minute = 0, second = 0}) / 86400); var u1 := int(Time.get_unix_time_from_datetime_dict({year = an + (1 if mo == 12 else 0), month = mo % 12 + 1, day = 1, hour = 0, minute = 0, second = 0}) / 86400)
	var case_ := func(t: String, fond: Color, c: Color) -> void: var l := _mot(t, 14, c); l.custom_minimum_size = Vector2(36, 32); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.size_flags_horizontal = SIZE_FILL; l.autowrap_mode = TextServer.AUTOWRAP_OFF; l.add_theme_stylebox_override("normal", _fond(fond, 16)); g.add_child(l)
	for s: String in ["L", "M", "M", "J", "V", "S", "D"]: case_.call(s, Color.TRANSPARENT, Color(1, 1, 1, 0.5))
	for i in (jour_semaine(u0) + 6) % 7: case_.call("", Color.TRANSPARENT, Color.WHITE)
	for u in range(u0, u1): var fe := fete(u) != ""; case_.call(str(u - u0 + 1), Color("#e04f5f") if u == jeu.jour else Color(1, 0.82, 0.45, 0.22) if fe else Color.TRANSPARENT, Color.WHITE if u == jeu.jour else Color("#ffd28a") if fe else Color(1, 1, 1, 0.9 if u > jeu.jour else 0.5))
	_v.add_child(_espace()); var s := 0
	for u in range(jeu.jour, jeu.jour + 370): if fete(u) != "" and s < 2: s += 1; _v.add_child(_mot("%s · %s" % [date_dite(u, false), fete(u)] if u != jeu.jour else "Aujourd'hui : " + fete(u), 14, Color("#ffd28a")))

static func jour_semaine(u: int) -> int: return posmod(u + 4, 7)
static func fete(u: int) -> String:
	var d := Time.get_datetime_dict_from_unix_time(u * 86400); var f: String = FETES.get("%d-%d" % [d.day, d.month], ""); if f or d.month < 3 or d.month > 6: return f
	var a: int = d.year; var b := a % 19; var c := a / 100; var e := a % 100; var g := (19 * b + c - c / 4 - (c - (c + 8) / 25 + 1) / 3 + 15) % 30; var k := (32 + 2 * (c % 4) + 2 * (e / 4) - g - e % 4) % 7; var m := (b + 11 * g + 22 * k) / 451; var q := g + k - 7 * m + 114; var p := int(Time.get_unix_time_from_datetime_dict({year = a, month = q / 31, day = q % 31 + 1, hour = 0, minute = 0, second = 0}) / 86400) # dimanche de Pâques
	return {p: "Pâques", p + 1: "Lundi de Pâques", p + 39: "Ascension", p + 50: "Lundi de Pentecôte"}.get(u, "")
static func date_dite(u: int, complet: bool) -> String: var d := Time.get_datetime_dict_from_unix_time(u * 86400); return "%s %d%s %s" % [JOURS[jour_semaine(u)] if complet else JOURS[jour_semaine(u)].left(3) + ".", d.day, "er" if d.day == 1 else "", MOIS[d.month - 1]] + (" %d" % d.year if complet else "")

# ------------------------------------------------------------------ appels
func _entete(qui: String, sous_: String) -> void:
	var ro := Control.new(); ro.custom_minimum_size = Vector2(0, 118); ro.draw.connect(func() -> void: var o := Vector2(ro.size.x / 2, 66); var c := Color(CONTACTS[qui].c); var r := 42.0 + (4.0 * sin(Time.get_ticks_msec() * 0.008) if page == "sonne" else 0.0); ro.draw_circle(o, r + 9, Color(c, 0.3), true, -1, true); ro.draw_circle(o, r, c, true, -1, true); var f := get_theme_default_font(); ro.draw_string(f, o + Vector2(-f.get_string_size(qui[0], 0, -1, 44).x / 2, 16), qui[0], 0, -1, 44)); _v.add_child(ro); _rond = ro; _v.add_child(_mot(qui, 26)); _v.add_child(_mot(sous_, 15, Color(1, 1, 1, 0.65)))
var _rond: Control
var _heure: Label
func _page_sonne() -> void:
	_entete(_appel.qui, "Appel entrant…"); _v.add_child(_espace()); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); h.add_child(_bouton("Refuser", raccrocher, Color("#d8413c"), 17, 56)); h.add_child(_bouton("Répondre", decrocher, Color("#33a85c"), 17, 56)); _v.add_child(h); if not jeu.hud.tactile: _v.add_child(_mot("T : répondre   ·   X : refuser", 13, Color(1, 1, 1, 0.55)))
func _page_appel() -> void:
	_entete(_appel.qui, "En ligne"); _v.add_child(_espace()); _texte = _mot("", 18); _texte.custom_minimum_size.y = 96; _v.add_child(_texte); _v.add_child(_espace()); _v.add_child(_bouton("Raccrocher", raccrocher, Color("#d8413c"), 17, 52)); _ligne = -1; _ligne_t = 0.0

## Quelqu'un appelle le joueur.
func sonner(a: Array) -> void:
	if page in ["sonne", "appel"]: return
	_appel = {qui = a[0], l = a[3], a = a[4], recu = true}; _sonne_t = 0.0; _sonnerie.play(); aller("sonne")
func appeler(qui: String) -> void: _appel = {qui = qui, l = CONTACTS[qui].l, a = CONTACTS[qui].a, recu = false}; _bip.play(); aller("appel"); _ligne_t = -1.2
func decrocher() -> void: if page == "sonne": _sonnerie.stop(); aller("appel")
func raccrocher() -> void:
	_sonnerie.stop(); if page == "sonne": recevoir(_appel.qui, "Je t'ai appelé, rappelle-moi.")
	_appel = {}; _prochain = randf_range(200.0, 340.0); aller("")
func recevoir(qui: String, t: String) -> void: messages.append([qui, t, jeu.heure_dite(), false]); _bip.play()
func _finir() -> void:
	var a: String = _appel.a; raccrocher(); var m: Missions = jeu.missions
	match a:
		"": pass
		"reparer": jeu.voiture.reparer() if jeu.voiture.degats < 0.02 else jeu.reparer()
		"voiture": if jeu.pieton.actif: jeu.amener_voiture()
		"Taxi", "Livraison", "Express":
			if m.etape: jeu.hud.annoncer("Finis d'abord la course en cours")
			else: m.proposer(); m.accepter(m.offres[["Taxi", "Livraison", "Express"].find(a)])
		_: for l: Array in jeu.quartier.lieux: if l[0] == a: jeu.guider(Vector2(l[1], l[2]), a); jeu.hud.annoncer("Rendez-vous : " + a); break

## Premier appel peu après le début de la partie, puis toutes les quatre ou cinq minutes.
var muet := false # essais : personne n'appelle
func commencer() -> void: if not muet and _prochain == INF: _prochain = 4.0
func suivre(dt: float) -> void:
	_prochain -= dt; _haut.text = "%s        %s" % [jeu.heure_dite(), "Togo 4G"]
	if _prochain <= 0:
		_prochain = 60.0; var h: float = jeu.horloge; var l := APPELS.filter(func(a: Array) -> bool: return h >= a[1] and h < a[2] and not (jeu.missions.etape and a[4] in ["Taxi", "Livraison", "Express"]))
		if not l.is_empty() and page == "" and jeu.vie.proche_agresseur(8.0) == null and not jeu.pieton.ko: sonner(l[0] if _premier else l.pick_random()); _premier = false
	if page == "accueil": _heure.text = jeu.heure_dite()
	if page == "sonne":
		_sonne_t += dt; _vibre -= dt; if _rond: _rond.queue_redraw()
		if not _sonnerie.playing and _sonne_t < 14.0: _sonnerie.play()
		if _vibre <= 0: _vibre = 1.3; if jeu.hud.tactile: Input.vibrate_handheld(260)
		if _sonne_t > 16.0: raccrocher()
	elif page == "appel":
		_ligne_t += dt
		if _ligne_t > (3.4 if _ligne >= 0 else 0.3):
			_ligne += 1; _ligne_t = 0.0
			if _ligne >= _appel.l.size(): _finir()
			else: var t: String = _appel.l[_ligne]; var moi := t.begins_with("> "); _texte.text = t.trim_prefix("> "); _texte.add_theme_color_override("font_color", Color("#9fd0ff") if moi else Color.WHITE)
	if _corps.visible: _placer()
var _premier := true
func _placer() -> void:
	var k: float = jeu.hud._k; var s := minf(k, (size.y - 24 * k) / maxf(_corps.size.y, 1.0)); _corps.scale = Vector2.ONE * s; var w := _corps.size * s; var tr := sin(_sonne_t * 44.0) * 1.5 * k if page == "sonne" and fmod(_sonne_t, 1.3) < 0.5 else 0.0
	_corps.position = Vector2((size.x - w.x) * 0.5 if jeu.hud.tactile else size.x - w.x - 20 * k, size.y - w.y - (12 if jeu.hud.tactile else 20) * k) + Vector2(tr, 0)
