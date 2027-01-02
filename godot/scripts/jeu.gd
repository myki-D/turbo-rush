extends Node3D
## Lomé Driving : onze voitures, la ville de Lomé, trois heures du jour, image automatique pour rester fluide.
const HEURES := {
	"Jour": {soleil = Vector3(-46, 128, 0), force = 1.55, couleur = Color("#fff3df"), haut = Color("#2f6fb8"), bas = Color("#bcd2e2"), halo = Color("#ffe9c9"), ciel = 1.0, ambiant = 1.0, brume = Color("#c3d2dc"), nuit = 0.0, expo = 0.80, douce = 0.95, etoiles = 0.0, nues = 0.46, contre = 0.35, poudre = 0.0016, rais = 0.35},
	"Soir": {soleil = Vector3(-10, -70, 0), force = 3.2, couleur = Color("#ffb060"), haut = Color("#c08a5c"), bas = Color("#f3bd82"), halo = Color("#ffc266"), ciel = 0.95, ambiant = 0.9, brume = Color("#e0a068"), nuit = 0.16, expo = 0.95, douce = 1.05, etoiles = 0.0, nues = 0.40, contre = 1.0, poudre = 0.0040, rais = 1.0},
	"Nuit": {soleil = Vector3(-38, 60, 0), force = 0.10, couleur = Color("#9db8ff"), haut = Color("#0a1024"), bas = Color("#2a2f4a"), halo = Color("#6f7fb8"), ciel = 0.42, ambiant = 0.85, brume = Color("#1a2038"), nuit = 1.0, expo = 1.45, douce = 5.2, etoiles = 1.6, nues = 0.36, contre = 0.6, poudre = 0.0014, rais = 0.0},
	"Matin": {soleil = Vector3(-10, 112, 0), force = 1.35, couleur = Color("#ffcf9e"), haut = Color("#4f7fb8"), bas = Color("#f0d6bd"), halo = Color("#ffbf82"), ciel = 0.92, ambiant = 0.95, brume = Color("#e2cbb4"), nuit = 0.25, expo = 0.92, douce = 1.0, etoiles = 0.0, nues = 0.46, contre = 0.9, poudre = 0.0036, rais = 0.8},
}
## Une seconde réelle fait une minute dans le jeu : une journée entière passe en 24 minutes, lever et coucher du soleil compris.
const MOMENTS := [[0.0, "Nuit"], [5.2, "Nuit"], [6.6, "Matin"], [9.0, "Jour"], [16.0, "Jour"], [18.0, "Soir"], [19.6, "Nuit"], [24.1, "Nuit"]]
const JOURNEE := 1440.0
const QUALITES := ["Auto", "Léger", "Beau", "Ultra"]
## Du plus rapide au plus beau. haut : lignes d'image 3D ; ombre : portée ; coupes : cascades ; r : rayon des vrais modèles.
const NIVEAUX := [
	{haut = 600, msaa = 0, ombre = 32.0, coupes = 1, atlas = 1024, r = 85.0, lueur = false, autos = 9, gens = 14, riche = false},
	{haut = 720, msaa = 0, ombre = 42.0, coupes = 1, atlas = 1024, r = 105.0, lueur = false, autos = 13, gens = 22, riche = false},
	{haut = 900, msaa = 0, ombre = 52.0, coupes = 1, atlas = 2048, r = 130.0, lueur = true, autos = 17, gens = 32, riche = false},
	{haut = 1080, msaa = 0, ombre = 65.0, coupes = 1, atlas = 2048, r = 160.0, lueur = true, autos = 21, gens = 44, riche = false},
	{haut = 1080, msaa = 1, ombre = 90.0, coupes = 1, atlas = 2048, r = 175.0, lueur = true, autos = 26, gens = 60, riche = true},
	{haut = 1440, msaa = 1, ombre = 150.0, coupes = 2, atlas = 4096, r = 240.0, lueur = true, autos = 32, gens = 80, riche = true},
	{haut = 2160, msaa = 2, ombre = 300.0, coupes = 4, atlas = 4096, r = 330.0, lueur = true, autos = 38, gens = 120, riche = true},
]
const DEFINITIONS := [0, 720, 1080, 1440, 2160] # lignes d'image ; 0 : selon la machine
const REGLAGES := "user://reglages.cfg"

var voiture: Voiture
var camera: CameraSuiveuse
var hud: Hud
var env := Environment.new()
var soleil := DirectionalLight3D.new()
var sonde := ReflectionProbe.new()
var ciel: ShaderMaterial
var heure := "Cycle" # un nom de HEURES fige la lumière (essais seulement)
var qualite := 0 # 0 : automatique, puis Léger, Beau, Ultra
var niveau := 4
var definition := 0
var compteur := false
var puce := "" # carte graphique vue par le navigateur
var _lent := 0
var _plafond := 6
var _temps := PackedFloat32Array()
var _dernier := 0
var _stable := 0.0
var _pause := 5.0 # les premières secondes préparent les matières
var _debut := 0.0
var _fige := false
var _cle := "t2"
var _couleur := ""
var _jante := 0
var _finition := 0
var _lampes: Array[OmniLight3D] = []
var vie: Vie
var pieton := Pieton.new()
var vivants := Vivants.new()
var avions := Avions.new()
var effets := Effets.new()
var lumiere := Lumiere.new()
var conduite := "Facile"
var fleches := false
var son := true
var web := OS.has_feature("web")
var _retours: Array = [] # rappels du navigateur, à garder en mémoire
var _plouf := 0.0
@onready var quartier: Quartier = $Quartier

func _ready() -> void:
	niveau = 1 if doigts() else 3
	var f := ConfigFile.new()
	if f.load(REGLAGES) == OK: definition = clampi(f.get_value("image", "definition", 0), 0, 4); compteur = f.get_value("image", "compteur", false); qualite = clampi(f.get_value("image", "mode", 0), 0, 3); niveau = clampi(f.get_value("image", "niveau10", niveau), 0, 4); horloge = clampf(f.get_value("temps", "horloge", 7.2), 0.0, 23.99); jour = f.get_value("temps", "jour", int(Time.get_unix_time_from_system() / 86400.0)); _cle = f.get_value("voiture", "cle", _cle); _couleur = f.get_value("voiture", "couleur", _couleur); _jante = f.get_value("voiture", "jante", 0); _finition = f.get_value("voiture", "finition", 0); conduite = f.get_value("jeu", "conduite", conduite); fleches = f.get_value("jeu", "fleches", fleches); gaz_auto = f.get_value("jeu", "gaz_auto", false); grands = f.get_value("jeu", "grands", false); favoris = Array(f.get_value("carte", "favoris", [])); son = f.get_value("jeu", "son", son)
	if not f.has_section_key("image", "niveau10"): definition = 0; qualite = 0 # nouvelle échelle : on repart du réglage automatique
	meteo.mode = f.get_value("jeu", "meteo", meteo.mode); if meteo.mode not in Meteo.MODES: meteo.mode = "Averses"
	ambiance.station = clampi(f.get_value("jeu", "radio", 0), 0, 3); missions.argent = maxi(0, f.get_value("jeu", "argent", 0)); missions.compte = maxi(0, f.get_value("jeu", "compte", 50000)); missions.dette = maxi(0, f.get_value("jeu", "dette", 0)); forme = f.get_value("jeu", "forme", 0.0); missions.faites = f.get_value("jeu", "courses", 0); casse = f.get_value("jeu", "casse", true); bagarre = f.get_value("jeu", "bagarre", true)
	var w := WorldEnvironment.new(); w.environment = env; add_child(w); add_child(soleil)
	ciel = ShaderMaterial.new(); ciel.shader = load("res://shaders/ciel.gdshader"); ciel.set_shader_parameter("grain", load("res://textures/bruit.png"))
	var sk := Sky.new(); sk.sky_material = ciel; sk.radiance_size = Sky.RADIANCE_SIZE_128; sk.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.background_mode = Environment.BG_SKY; env.sky = sk; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_ACES; env.adjustment_enabled = true; env.adjustment_contrast = 1.04; env.adjustment_saturation = 1.0
	sonde.size = Vector3(260, 90, 260); sonde.origin_offset = Vector3(0, 1.4, 0); sonde.max_distance = 420; sonde.cull_mask = 1; sonde.enable_shadows = false; sonde.update_mode = ReflectionProbe.UPDATE_ONCE; sonde.blend_distance = 20; add_child(sonde)
	voiture = Voiture.new(); voiture.quartier = quartier; voiture.conduite = conduite; voiture.drapeau = f.get_value("jeu", "drapeau", true); add_child(voiture); voiture.jante = _jante; voiture.finition = _finition; voiture.changer(_cle, _couleur); _telecharger(_cle); voiture.placer(Transform3D(Basis(Vector3.UP, quartier.angle_depart), quartier.depart + Vector3.UP * 0.05))
	camera = CameraSuiveuse.new(); camera.voiture = voiture; add_child(camera); camera.make_current(); voiture.choc.connect(func(x: float) -> void: camera.secouer(x); if x > 4.0 and hud.tactile: Input.vibrate_handheld(int(clampf(x * 6.0, 20, 120))))
	vie = Vie.new(); vie.voiture = voiture; vie.quartier = quartier; add_child(vie); voiture.trafic = vie; vie.klaxon.connect(_klaxon_rue); vie.cri.connect(_voix_rue)
	pieton.jeu = self; add_child(pieton); vie.joueur = pieton; camera.pieton = pieton; vie.portiere.connect(_arracher); vie.bagarre = bagarre; voiture.eclat.connect(effets.exploser)
	AudioServer.set_bus_mute(0, not son)
	for i in 6: var l := OmniLight3D.new(); l.omni_range = 19; l.light_color = Color("#ffc98a"); l.light_energy = 16; l.omni_attenuation = 1.3; l.visible = false; add_child(l); _lampes.append(l)
	_ambiance(); voiture.casse = casse
	for n: Node3D in [meteo, ambiance, missions, effets, lumiere, vivants, avions]: n.jeu = self; add_child(n)
	vie.vivants = vivants; vie.jeu_ = self
	if web: puce = str(JavaScriptBridge.eval("(()=>{try{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info'),n=e?String(g.getParameter(e.UNMASKED_RENDERER_WEBGL)):'';g.getExtension('WEBGL_lose_context')?.loseContext();const m=n.match(/ANGLE \\([^,]*, *(.*?)(?: Direct3D| \\(0x|, |$)/);return (m?m[1]:n).slice(0,48)}catch(e){return ''}})()", true))
	hud = Hud.new(); hud.jeu = self; var c := CanvasLayer.new(); c.add_child(hud); add_child(c); vie.parole.connect(hud.dire)
	if web and not f.has_section_key("image", "niveau10") and not doigts() and RegEx.create_from_string("(?i)intel|iris|uhd|vega|radeon\\(tm\\) graphics|radeon graphics").search(puce): niveau = 1 # puce intégrée : on part léger, et on monte si ça tient
	appliquer(); quartier.suivre(voiture.global_position, true); _echauffer()
	if "essai" in OS.get_cmdline_user_args() and ResourceLoader.exists("res://essais/essai.gd"): var e: Node = load("res://essais/essai.gd").new(); e.jeu = self; add_child(e)

## Attend que les images se suivent régulièrement (30 de suite sans à-coup, six secondes au plus).
func _images_regulieres() -> void:
	var t0 := Time.get_ticks_msec(); var av := Time.get_ticks_usec(); var l: Array[float] = []
	while Time.get_ticks_msec() - t0 < 6000:
		await get_tree().process_frame
		var t := Time.get_ticks_usec(); l.append((t - av) / 1000.0); av = t
		if l.size() >= 30: var d := l.slice(-30); d.sort(); if d[29] < d[15] * 2.0 + 4.0: return
var _reste := 0 # paquets encore attendus avant de jouer
var _gardes: Array[Resource] = [] # sons gardés en mémoire : aucun n'est lu pour la première fois en pleine rue
func _sons() -> void:
	for n in ResourceLoader.list_directory("res://sons"):
		if n.ends_with(".wav") and not n.begins_with("radio_"): _gardes.append(load("res://sons/" + n)); if _gardes.size() % 12 == 0: await get_tree().process_frame
## Version web : attend que le navigateur ait fini les programmes graphiques en cours (window.enCours, dans web/page.html).
func _programmes() -> void:
	for i in 1200:
		await get_tree().process_frame
		if int(JavaScriptBridge.eval("window.enCours?window.enCours():0")) == 0: return
## Avant « Jouer », tout ce qui peut apparaître en route (fumée, pluie, nuit, sol fin ou allégé…) est dessiné une fois : les programmes graphiques sont prêts, sans gel en conduisant.
var pret := false
func _echauffer() -> void:
	if OS.get_environment("LD_VITE"): pret = true; return # photos d'essai : inutile de tout préparer
	var im := func(n: int) -> void: for i in n: await get_tree().process_frame
	if web: _telecharger_lieux()
	var vp := get_viewport(); var ech := vp.scaling_3d_scale; await im.call(1); vp.scaling_3d_scale = 0.25 # très petite image : seule la fabrication des programmes compte
	var lueur := env.glow_enabled; var riche: bool = NIVEAUX[niveau].riche; var vu: Array = _lampes.map(func(l: OmniLight3D) -> bool: return l.visible)
	for tour in 2 if web else 1: # dans le navigateur : un tour pour tout commander d'un coup, un tour pour tout dessiner une fois prêt
		if tour: await _programmes()
		lumiere.preparer(not doigts(), niveau, RenderingServer.get_current_rendering_method() == "gl_compatibility"); await im.call(1)
		voiture.echauffer(true); meteo.echauffer(true); vie.echauffer(true); missions.echauffer(true); env.glow_enabled = true; await im.call(2)
		voiture.echauffer(false); meteo.echauffer(false); vie.echauffer(false); missions.echauffer(false); Matieres.richesse(not riche); await im.call(2)
		Matieres.richesse(riche); env.glow_enabled = lueur
		effets._rochers.visible = true; quartier.herbes.visible = true; quartier.herbes.multimesh.visible_instance_count = maxi(900, quartier.herbes.multimesh.visible_instance_count); effets._vent.visible = true; effets._chauffe = 99
		for c: Array in [[true, true], [true, false], [false, true], [false, false]]: # lampadaires et phares, ensemble puis séparément
			for l in _lampes: l.omni_range = 900.0; l.light_energy = 0.001; l.visible = c[0]; l.position = foyer()
			voiture.phares(c[1], true)
			for r: Array in [[false, false], [true, false]] + ([] if doigts() else [[true, true]]): env.glow_enabled = r[0]; Matieres.richesse(r[1]); voiture.echauffer(true); meteo.echauffer(true); vie.echauffer(true); await im.call(1) # halo et sol fin : les trois familles de niveaux
	effets._chauffe = 1; reglage()
	for l in _lampes: l.omni_range = 19.0; l.light_energy = 16.0; l.visible = vu[0]
	voiture.echauffer(false); meteo.echauffer(false); vie.echauffer(false); voiture.phares(nuit > 0.2 or meteo.ciel > 0.6); lumiere.preparer(false, niveau, RenderingServer.get_current_rendering_method() == "gl_compatibility")
	if not "essai" in OS.get_cmdline_user_args(): chez_soi() # la route est prête : la partie commence au salon
	await im.call(4)
	if web: # rien ne doit plus arriver pendant la partie : pièces, grandes images, modèles et sons sont tous prêts avant « Jouer »
		while _reste > 0 and not JavaScriptBridge.eval("!!window.abandon"): await im.call(1)
		await vivants.tout_preparer(); await _sons()
		await im.call(4); await _programmes()
	vp.scaling_3d_scale = ech; await im.call(2)
	if web: await _programmes(); await _images_regulieres()
	pret = true; _temps.clear(); _pause = 2.0
	if web: JavaScriptBridge.eval("window.pret&&window.pret()")

func appliquer() -> void:
	if qualite: niveau = [0, 1, 4, 6][qualite]
	reglage(); var beau := 0 if niveau < 4 else 1 if niveau < 6 else 2
	var rd := RenderingServer.get_current_rendering_method(); var plein := rd == "forward_plus"
	soleil.light_angular_distance = 0.5 if beau == 2 else 0.0
	env.ambient_light_sky_contribution = 1.0; env.fog_enabled = true; env.fog_aerial_perspective = 0.55; env.fog_sun_scatter = 0.18; env.fog_sky_affect = 0.0
	env.glow_intensity = 0.62; env.glow_bloom = 0.04; env.glow_hdr_threshold = 0.95; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT if plein and false else Environment.GLOW_BLEND_MODE_SCREEN
	env.ssao_enabled = plein and beau > 0; env.ssao_radius = 1.6; env.ssao_intensity = 2.2; env.ssil_enabled = plein and beau == 2; env.ssil_intensity = 0.8
	env.ssr_enabled = plein and beau > 0; env.ssr_max_steps = 48 if beau < 2 else 96; env.ssr_fade_in = 0.1; env.ssr_fade_out = 1.6
	env.sdfgi_enabled = plein and beau == 2; env.sdfgi_cascades = 4; env.sdfgi_min_cell_size = 0.3; env.sdfgi_use_occlusion = true; env.sdfgi_energy = 0.9
	env.volumetric_fog_enabled = plein and beau > 0; env.volumetric_fog_density = 0.0045 if heure == "Soir" else 0.0022; env.volumetric_fog_length = 180; env.volumetric_fog_anisotropy = 0.7; env.volumetric_fog_ambient_inject = 0.15; env.volumetric_fog_sky_affect = 0.25
	if rd == "gl_compatibility": # vieux téléphones : lumière ambiante simple, sans sonde de reflets
		sonde.visible = false; env.sky.process_mode = Sky.PROCESS_MODE_QUALITY; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	eclairer()
	sonde.enable_shadows = beau == 2; sonde.update_mode = ReflectionProbe.UPDATE_ALWAYS if beau == 2 else ReflectionProbe.UPDATE_ONCE
	sauver()

## Lumière du moment : heure et nuages. Ne touche à rien de lourd, pour suivre la journée en roulant.
var nuit := 0.0
var horloge := 7.2
var jour := int(Time.get_unix_time_from_system() / 86400.0) # jours depuis 1970 ; la première partie commence à la vraie date
var _garde := 0.0
func heure_dite() -> String: return "%02d:%02d" % [int(horloge), int(fmod(horloge, 1.0) * 60.0)]
## Saute jusqu'à une heure donnée, le lendemain si elle est déjà passée.
func avancer(h: float) -> void:
	if h <= horloge: jour += 1
	horloge = h; heure = "Cycle"; eclairer(); sauver()
var meteo := Meteo.new()
var ambiance := Ambiance.new()
var missions := Missions.new()
var forme := 0.0 # de 0 à 10 : la salle de sport le rend plus rapide et plus fort
var casse := true # la carrosserie s'abîme
var _soleil_t := 0.0
func _moment() -> Dictionary:
	if heure != "Cycle": return HEURES[heure].duplicate()
	var i := 0
	while MOMENTS[i + 1][0] <= horloge: i += 1
	var a: Dictionary = HEURES[MOMENTS[i][1]]; var b: Dictionary = HEURES[MOMENTS[i + 1][1]]; var u := smoothstep(MOMENTS[i][0], MOMENTS[i + 1][0], horloge); var h := {}
	for k: String in a: h[k] = lerp(a[k], b[k], u)
	var an := (horloge - 6.0) / 12.0 * PI; var s := sin(an)
	if s > 0: var v := Vector3(cos(an), s * 0.95, 0.32).normalized(); h.soleil = Vector3(-rad_to_deg(asin(v.y)), rad_to_deg(atan2(v.x, v.z)), 0); h.force = maxf(h.force, 0.6) * smoothstep(0.0, 0.32, s)
	else: h.soleil = HEURES.Nuit.soleil; h.force = 0.10 * smoothstep(0.0, 0.12, -s); h.couleur = HEURES.Nuit.couleur # la lune
	return h
func eclairer() -> void:
	var h := _moment(); var g := meteo.ciel; var gris := Color("#76828e").darkened(h.nuit * 0.74); nuit = h.nuit
	h.haut = h.haut.lerp(gris, 0.85 * g); h.bas = h.bas.lerp(gris.lightened(0.35 * (1.0 - h.nuit)), 0.8 * g); h.halo = h.halo.lerp(gris, 0.8 * g); h.brume = h.brume.lerp(gris.lightened(0.25 * (1.0 - h.nuit)), 0.8 * g); h.force *= 1.0 - 0.74 * g; h.couleur = h.couleur.lerp(Color("#dfe6ee"), 0.7 * g)
	soleil.rotation_degrees = h.soleil; soleil.light_energy = h.force; soleil.light_color = h.couleur
	for k in ["haut", "bas", "halo"]: ciel.set_shader_parameter(k, h[k])
	ciel.set_shader_parameter("energie", h.ciel); ciel.set_shader_parameter("etoiles", h.etoiles * (1.0 - g)); ciel.set_shader_parameter("couvert", lerpf(h.nues, 0.86, g)); ciel.set_shader_parameter("gris", g)
	env.tonemap_exposure = h.expo; env.fog_light_color = h.brume; env.fog_light_energy = lerpf(1.0, 0.5, smoothstep(0.55, 1.0, h.nuit)); env.fog_density = 0.00055 + 0.0022 * g; env.volumetric_fog_albedo = h.brume.lightened(0.4)
	if RenderingServer.get_current_rendering_method() == "gl_compatibility": env.ambient_light_color = h.haut.lerp(h.bas, 0.82).lerp(Color("#e6d3bd"), 0.25 * (1.0 - smoothstep(0.0, 0.3, h.nuit)) * (1.0 - g)); env.ambient_light_color.s *= 1.0 - 0.55 * h.nuit; env.ambient_light_color.v *= 1.0 - 0.22 * h.nuit; env.ambient_light_energy = h.douce * (1.0 + (0.12 + 1.1 * h.nuit) * g)
	else: env.ambient_light_energy = h.ambiant
	Matieres.nuit(h.nuit); quartier.nuit(h.nuit); Matieres.shader("sol").set_shader_parameter("nuit", h.nuit); Matieres.ciel(h.haut.lightened(0.15), h.bas)
	voiture.phares(h.nuit > 0.2 or g > 0.6); effets.eclairer(h.couleur, maxf(h.nuit, g * 0.4)); Matieres.shader("sol").set_shader_parameter("soleil", soleil.global_basis.z); var ec: Color = h.couleur.srgb_to_linear() * minf(h.force, 1.6); Matieres.shader("sol").set_shader_parameter("eclat", Vector3(ec.r, ec.g, ec.b))
	for l in _lampes: l.visible = h.nuit > 0.2
	lumiere.eclairer(h, g)

## Tout ce qui pèse sur la fluidité, d'un seul coup.
func reglage() -> void:
	var n: Dictionary = NIVEAUX[niveau].duplicate(); var simple := RenderingServer.get_current_rendering_method() == "gl_compatibility"; if simple: n.coupes = 1; n.ombre = minf(n.ombre, 130.0) # mêmes ombres à tous les niveaux : changer de qualité ne refabrique aucun programme graphique
	var plein := RenderingServer.get_current_rendering_method() == "forward_plus"; var v := get_viewport()
	v.scaling_3d_scale = _echelle(); v.mesh_lod_threshold = [2.0, 2.0, 1.6, 1.4, 1.0, 1.0, 1.0][niveau]; v.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][n.msaa]
	soleil.shadow_enabled = true; soleil.directional_shadow_mode = {1: DirectionalLight3D.SHADOW_ORTHOGONAL, 2: DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS, 4: DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS}[n.coupes]
	if avions.haut: n.r = minf(n.r, 65.0) # vue du ciel : la ville en vue d'ensemble
	if vivants.clos: n.ombre = minf(n.ombre, 30.0) # entre des murs, la ville lointaine ne se voit presque pas
	soleil.directional_shadow_max_distance = n.ombre; soleil.directional_shadow_split_1 = 0.22 if n.coupes == 2 else 0.07; soleil.directional_shadow_split_2 = 0.2; soleil.directional_shadow_split_3 = 0.48; soleil.directional_shadow_blend_splits = n.coupes > 1; soleil.directional_shadow_fade_start = 0.75; soleil.shadow_bias = 0.04; soleil.shadow_normal_bias = 1.4
	RenderingServer.directional_shadow_atlas_set_size(n.atlas, true); RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW if niveau < 4 or simple else RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM)
	env.glow_enabled = n.lueur; quartier.herbes.visible = niveau > 0 and not vivants.clos; quartier.herbes.multimesh.visible_instance_count = [0, 900, 1600, 2600, 3800, 5000, 5000][niveau]; quartier.portee_ombre = n.ombre; quartier.portee(minf(n.r, 65.0) if vivants.clos else n.r); vie.nombre(n.autos, n.gens); effets.niveau(niveau); lumiere.niveau(niveau, simple)
	Matieres.richesse(n.riche); quartier.ombres(niveau > 2); if web: JavaScriptBridge.eval("window.lignes=%d" % (DEFINITIONS[definition] if definition else [1080, 1080, 1080, 1440, 1440, 2160, 4320][niveau])); Matieres.shader("sol").set_shader_parameter("pas", 0 if web or doigts() or niveau < 4 else 16 if niveau < 6 else 32)

## Une définition choisie est respectée, même au-delà de l'écran (l'image est alors calculée plus fine puis réduite).
func _echelle() -> float: var h := maxf(1.0, get_window().size.y); var e := clampf(DEFINITIONS[definition] / h, 0.3, 2.0) if definition else clampf(NIVEAUX[niveau].haut / h, 0.4, 1.0); return maxf(0.3, e * _finesse)
func nom_definition() -> String: return ["Auto", "720p", "1080p", "1440p", "4K"][definition]
func changer_definition() -> void: definition = (definition + 1) % DEFINITIONS.size(); _reprendre(); appliquer()
func changer_compteur() -> void: compteur = not compteur; sauver()
func _reprendre() -> void: _finesse = 1.0; _essaye = {}; _attente = 45.0; _plafond = 6; _fige = false; _debut = 0.0; _pause = 2.0; _lent = 0; _temps.clear()
func nom_image() -> String:
	var s := get_window().size; var e := _echelle(); return "%d × %d · %s%s" % [roundi(s.x * e), roundi(s.y * e), nom_qualite() if qualite else "Auto %d/6" % (niveau + 1), " · " + puce if puce else ""]
## Sans carte graphique, le navigateur dessine au processeur : aucun réglage ne peut alors atteindre 60 images par seconde.
func logiciel() -> bool: return puce.to_lower().contains("swiftshader") or puce.to_lower().contains("llvmpipe") or puce.to_lower().contains("basic render")

func nom_qualite() -> String: return QUALITES[qualite]

## Vise 60 images par seconde : descend vite quand ça rame, remonte prudemment, et retient ce qui n'a pas tenu.
func _surveiller() -> void:
	var t := Time.get_ticks_usec(); var ms := (t - _dernier) / 1000.0; _dernier = t
	if _fige or ms > 400: _temps.clear(); return
	if _pause > 0: _pause -= ms / 1000.0; return
	if _essaye: # on vient d'alléger l'image : si ça n'a presque rien changé, le frein est ailleurs, et on rend la netteté
		_temps.append(ms); if _temps.size() < 40: return
		var e := _temps.duplicate(); e.sort(); _temps.clear(); var r := _essaye; _essaye = {}
		if e[e.size() / 2] > _avant * 0.9: _finesse = r.finesse; _plafond = maxi(_plafond, r.niveau); _niveau(r.niveau); _pause = 90.0
		return
	_temps.append(ms); if _temps.size() < 40 and not (_temps.size() == 12 and Array(_temps).min() > 27.0): return # nettement trop lent : on réagit en 12 images
	var l := _temps.duplicate(); l.sort(); var med: float = l[l.size() / 2]; var haut: float = l[int(l.size() * 0.85)]; _temps.clear()
	if med > 18.6 or haut > 30.0:
		_lent += 1; if _lent < (2 if med < 23 else 1): return # un à-coup isolé ne compte pas
		_lent = 0
		if _debut == 0.0: _debut = med
		if qualite: # réglage choisi : les matières restent, seule la finesse de l'image suit la machine
			if _finesse > 0.8: _essaye = {finesse = _finesse, niveau = niveau}; _avant = med; _finesse = maxf(0.8, _finesse * 0.88); _pause = 1.0; _stable = 0.0; get_viewport().scaling_3d_scale = _echelle()
			return
		_stable = 0.0
		_attente = minf(_attente * 2.0, 1200.0) # chaque essai raté espace les suivants : pas d'à-coups répétés
		if niveau > 0: _essaye = {finesse = _finesse, niveau = niveau}; _avant = med; _plafond = niveau - 1; _niveau(maxi(0, niveau - (3 if med > 45 else 2 if med > 27 else 1)))
		elif definition: definition = 0; hud.annoncer("Image en Auto pour rester fluide"); _niveau(1)
		elif med > _debut * 0.9 and _debut > 0: _fige = true; _niveau(1) # l'écran ou la machine bloque ailleurs : inutile d'enlaidir
		else: _fige = true
	else:
		if qualite:
			_lent = 0; _stable += 40.0 * med / 1000.0
			if _stable > 20.0 and _finesse < 1.0 and med < 17.2: _stable = 0.0; _finesse = minf(1.0, _finesse * 1.12); _pause = 1.0; get_viewport().scaling_3d_scale = _echelle()
			return
		_lent = 0; _stable += 40.0 * med / 1000.0; _calme += 40.0 * med / 1000.0
		if _calme > _attente: _calme = 0.0; _plafond = mini(_plafond + 1, 5) # on réessaie plus beau de temps en temps
		if _stable > 7.0 and niveau < mini(_plafond, 5): _stable = 0.0; _niveau(niveau + 1)
var _calme := 0.0
var _finesse := 1.0
var _essaye := {}
var _avant := 0.0
var _attente := 45.0
func _niveau(n: int) -> void: _calme = 0.0; niveau = n; _pause = 1.2; appliquer()

func sauver() -> void:
	var f := ConfigFile.new(); f.set_value("image", "mode", qualite); f.set_value("image", "niveau10", niveau); f.set_value("image", "definition", definition); f.set_value("image", "compteur", compteur); f.set_value("temps", "horloge", horloge); f.set_value("temps", "jour", jour); f.set_value("jeu", "drapeau", voiture.drapeau); f.set_value("jeu", "conduite", conduite); f.set_value("jeu", "fleches", fleches); f.set_value("jeu", "son", son); f.set_value("jeu", "gaz_auto", gaz_auto); f.set_value("jeu", "grands", grands); f.set_value("carte", "favoris", favoris); f.set_value("jeu", "meteo", meteo.mode); f.set_value("jeu", "radio", ambiance.station); f.set_value("jeu", "argent", missions.argent); f.set_value("jeu", "compte", missions.compte); f.set_value("jeu", "dette", missions.dette); f.set_value("jeu", "forme", forme); f.set_value("jeu", "courses", missions.faites); f.set_value("jeu", "casse", casse); f.set_value("jeu", "bagarre", bagarre); f.set_value("voiture", "cle", _cle); f.set_value("voiture", "couleur", _couleur); f.set_value("voiture", "jante", _jante); f.set_value("voiture", "finition", _finition); f.save(REGLAGES)

func choisir(cle: String, couleur := "") -> void: _cle = cle; _couleur = couleur; voiture.changer(cle, couleur); hud.marquer(); sauver(); _telecharger(cle)
## Jantes et finition : gardées pour tous les véhicules (la moto a ses roues à rayons).
func chausser(style: int, fini := _finition) -> void: _jante = posmod(style, Jantes.STYLES.size()); _finition = fini; voiture.chausser(_jante, _finition); hud.marquer(); sauver()
func voisine(pas: int) -> void:
	var l := Voiture.fiches(); var i := 0
	for k in l.size(): if l[k].cle == _cle: i = k
	choisir(l[posmod(i + pas, l.size())].cle); hud.ouvrir_choix(true)

## Écran tactile : téléphone ou tablette, dans l'application comme dans le navigateur.
static func doigts() -> bool: return OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios")

## Dans le navigateur, les autres voitures sont téléchargées quand on les choisit.
func _telecharger(cle: String) -> void:
	if not web or Voiture.presente(cle): return
	var ok := JavaScriptBridge.create_callback(func(a: Array) -> void:
		var d := JavaScriptBridge.js_buffer_to_packed_byte_array(a[0]); var ch := "user://%s.pck" % cle; var f := FileAccess.open(ch, FileAccess.WRITE); if f == null: return
		f.store_buffer(d); f.close(); if ProjectSettings.load_resource_pack(ch) and voiture.fiche.cle == cle: voiture.changer(cle, _couleur))
	_retours.append(ok); JavaScriptBridge.get_interface("window").chargerVoiture(cle, ok)
## Le garage, les pièces des autres lieux et les grandes images arrivent pendant la préparation, avant « Jouer ».
func _telecharger_lieux() -> void:
	if ResourceLoader.exists("res://modeles/kit/g_t2.glb"): vivants.reserver(); return
	_reste = 2
	var hd := JavaScriptBridge.create_callback(func(a: Array) -> void:
		var f := FileAccess.open("user://hd.pck", FileAccess.WRITE)
		if f == null: _reste -= 1; return
		f.store_buffer(JavaScriptBridge.js_buffer_to_packed_byte_array(a[0])); f.close(); if ProjectSettings.load_resource_pack("user://hd.pck"): await _images()
		_reste -= 1)
	_retours.append(hd); JavaScriptBridge.get_interface("window").chargerVoiture("hd", hd)
	var ok := JavaScriptBridge.create_callback(func(a: Array) -> void:
		var f := FileAccess.open("user://lieux.pck", FileAccess.WRITE)
		if f == null: _reste -= 1; return
		f.store_buffer(JavaScriptBridge.js_buffer_to_packed_byte_array(a[0])); f.close(); if ProjectSettings.load_resource_pack("user://lieux.pck"): vivants.meubler(); hud.revoir_vignettes(); if ambiance.station: ambiance.regler(ambiance.station)
		_reste -= 1)
	_retours.append(ok); JavaScriptBridge.get_interface("window").chargerVoiture("lieux", ok)

## Les grandes images du décor : légères pour démarrer le moteur, puis les vraies, une par une (web/paquet.py).
func _images() -> void:
	for n: String in ["bitume", "murs", "feuillage", "terre", "affiches", "ombre", "facades"]:
		if FileAccess.file_exists("res://hd/%s.ctex" % n): (load("res://textures/%s.png" % n) as CompressedTexture2D).load("res://hd/%s.ctex" % n); await get_tree().process_frame
	print("images complètes")

var _rue: AudioStreamPlayer3D
var _voix: AudioStreamPlayer3D
func _voix_rue(ou: Vector3, genre: String) -> void:
	if _voix.playing and genre != "mal": return
	_voix.stream = load("res://sons/voix_%s.wav" % ("mal" if genre == "mal" else ["f1", "f2"].pick_random() if genre == "f" else ["h1", "h2", "h3"].pick_random())); _voix.global_position = ou; _voix.pitch_scale = randf_range(0.9, 1.14); _voix.play()
func _klaxon_rue(ou: Vector3, genre: String) -> void: if not _rue.playing: _rue.stream = load("res://sons/klaxon_%s.wav" % genre); _rue.global_position = ou; _rue.pitch_scale = randf_range(0.85, 1.25); _rue.play()
func _ambiance() -> void:
	_rue = AudioStreamPlayer3D.new(); _rue.unit_size = 14; _rue.volume_db = -6; add_child(_rue)
	_voix = AudioStreamPlayer3D.new(); _voix.unit_size = 12; add_child(_voix)
	var a := AudioStreamPlayer.new(); var w: AudioStreamWAV = load("res://sons/ville.wav").duplicate(); w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = int(w.get_length() * w.mix_rate); a.stream = w; a.volume_db = -20; add_child(a); a.play()

func _process(_dt: float) -> void:
	meteo.suivre(_dt); ambiance.suivre(_dt); missions.suivre(_dt)
	hud.telephone.suivre(_dt); horloge += _dt * 24.0 / JOURNEE; if horloge >= 24.0: horloge -= 24.0; jour += 1
	_garde += _dt; if _garde > 90.0: _garde = 0.0; sauver()
	if heure == "Cycle":
		_soleil_t -= _dt; if _soleil_t <= 0: _soleil_t = 1.0; eclairer()
	_suivre_trajet(_dt); var p := foyer(); quartier.suivre(p, false, Vector3.ZERO if pieton.actif else avions.pilote.avant() * avions.pilote.v if avions.pilote else voiture.velocity, _dt); quartier.regarder(camera); Matieres.shader("brins").set_shader_parameter("voiture", p); _surveiller(); var but := (p / 12.0).round() * 12.0 if niveau < 6 else p
	but.y = 0
	if sonde.position.distance_to(but) > 0.01: sonde.position = but
	if _lampes[0].visible and Engine.get_process_frames() % 12 == 0: # les six lampadaires les plus proches éclairent vraiment
		var t := Array(quartier.lampes(p)); var o := p - (camera if pieton.actif else voiture as Node3D).global_basis.z * (6 if pieton.actif else 14); t.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_squared_to(o) < b.distance_squared_to(o))
		for i in mini(_lampes.size(), t.size()): _lampes[i].position = t[i]

func _physics_process(dt: float) -> void:
	_plouf = _plouf + dt if quartier.eau(voiture.global_position) < -1.5 else 0.0
	if _plouf > 0: voiture.velocity *= 0.94; if _plouf > 0.9: remettre()
	if pieton.actif or avions.pilote: voiture.volant = 0.0; voiture.gaz = 0.0; voiture.frein = false; voiture.frein_main = true; voiture.nitro_on = false; voiture.klaxon_tenu = false; return
	var c := hud.commandes()
	voiture.volant = clampf(_touches(KEY_RIGHT) - _touches(KEY_LEFT) + _touches(KEY_D) - _touches(KEY_A) + _axe(JOY_AXIS_LEFT_X) + c.volant, -1, 1)
	voiture.gaz = clampf(_touches(KEY_UP) + _touches(KEY_W) + maxf(0, _axe(JOY_AXIS_TRIGGER_RIGHT)) + c.gaz, 0, 1)
	voiture.frein = Input.is_physical_key_pressed(KEY_DOWN) or Input.is_physical_key_pressed(KEY_S) or _axe(JOY_AXIS_TRIGGER_LEFT) > 0.2 or c.frein
	voiture.frein_main = Input.is_physical_key_pressed(KEY_SPACE) or Input.is_joy_button_pressed(0, JOY_BUTTON_B) or c.main
	voiture.klaxon_tenu = Input.is_physical_key_pressed(KEY_K) or c.klaxon
	if voiture.klaxon_tenu: _klaxon_t -= dt; if _klaxon_t <= 0: _klaxon_t = 0.7; vie.avertir()
	voiture.nitro_on = Input.is_physical_key_pressed(KEY_SHIFT) or Input.is_joy_button_pressed(0, JOY_BUTTON_A) or c.nitro

## Le joueur, au volant ou à pied.
func foyer() -> Vector3: return avions.pilote.position if avions.pilote else pieton.global_position if pieton.actif else voiture.global_position
var bagarre := true # les passants en colère peuvent venir se battre
func changer_bagarre() -> void:
	bagarre = not bagarre; vie.bagarre = bagarre; if not bagarre: vie.apaiser()
	sauver()

## Descendre : portière du conducteur, sinon l'autre côté, sinon derrière. Rien si la voiture roule.
func descendre(cote := -1.0, ecart := 0.75) -> bool:
	if pieton.actif or avions.pilote or voiture.vitesse_kmh() > 9.0: return false
	var t := voiture.global_transform; var dl: float = voiture.fiche.get("demi_l", 0.93); var z: float = voiture.siege().z - 0.1; var b: Array = voiture.fiche.boite; var sp := get_world_3d().direct_space_state; var f := SphereShape3D.new(); f.radius = 0.3
	for l: Vector3 in [Vector3(cote * (dl + ecart), 0, z), Vector3(-cote * (dl + 0.75), 0, z), Vector3(cote * (dl + 0.6), 0, z + 1.4), Vector3(0, 0, float(b[4]) + 0.8), Vector3(0, 0, float(b[1]) - 0.8)]:
		var o := t * l; var q := PhysicsShapeQueryParameters3D.new(); q.shape = f; q.transform = Transform3D(Basis(), Vector3(o.x, 0.95, o.z)); q.collision_mask = 7
		if quartier.eau(o) < -0.4 or not sp.intersect_shape(q, 1).is_empty(): continue
		voiture.velocity = Vector3.ZERO; voiture.klaxon_tenu = false; voiture.conducteur = false; voiture.voir_dedans(false); if voiture._ouvre == 0.0: voiture.claquer()
		pieton.sortir(o, voiture.global_rotation.y + (PI / 2 if l.x < 0 else -PI / 2)); camera._pret = false; camera.recentrer(); camera.near = 0.08; hud.a_pied(true); return true
	hud.annoncer("Pas la place d'ouvrir la portière"); return false
## Le voiturier gare la voiture dans la rue la plus proche du joueur.
func amener_voiture() -> void:
	var t: Transform3D = quartier.retour(pieton.global_position, -camera.global_basis.z); if Vector2(t.origin.x - pieton.global_position.x, t.origin.z - pieton.global_position.z).length() < 2.6: t.origin += t.basis.z * 5.0
	vie.degager(Vector2(t.origin.x, t.origin.z)); voiture.placer(t); hud.annoncer("Ta voiture est là")
## La partie commence dans le salon de la villa, la voiture garée devant la maison.
func chez_soi() -> void:
	var l := vivants.villa; if l == null: return
	monter(); voiture.placer(l.tr * Transform3D(Basis(Vector3.UP, PI), Vector3(5.5, 0.05, -11.5))); var o := l.tr * Vector3(-3.0, 0.32, -32.0)
	voiture.velocity = Vector3.ZERO; voiture.conducteur = false; pieton.sortir(o, l.a + PI); camera._pret = false; camera.near = 0.08; hud.a_pied(true); quartier.suivre(o, true); vivants.ici = l; vivants._corps(l) if l.corps == null else null
	if l.dedans == null: vivants._ouvrir(l) # le salon est meublé avant la première image
	vivants.abrite = true; vivants._clos = 6; vivants.clos = true; reglage()
func proche_voiture() -> bool: # assez près pour remonter
	var l := voiture.global_transform.affine_inverse() * pieton.global_position; var b: Array = voiture.fiche.boite; return pieton.actif and not pieton.ko and absf(l.x) < float(voiture.fiche.get("demi_l", 0.93)) + 1.7 and l.z > float(b[1]) - 1.3 and l.z < float(b[4]) + 1.3
func monter() -> void:
	if avions.pilote: var o := avions.pilote.porte(); avions.lacher(); pieton.sortir(o, 0.0)
	if not pieton.actif: return
	pieton.rentrer(); voiture.conducteur = true; voiture.voir_dedans(camera.mode == 3); if voiture._ouvre > 0.0: voiture.porte(false)
	else: voiture.claquer()
	camera.plan = {}; camera._pret = false; camera.recentrer(); camera.near = 0.05 if camera.mode == 3 else 0.12; hud.a_pied(false)
func changer_place() -> void:
	if avions.pilote: avions.sortir(); return
	if not pieton.actif:
		if voiture.vitesse_kmh() > 9.0: hud.annoncer("Arrête-toi pour descendre")
		elif voiture.a_porte(): _debarquer()
		else: descendre()
	elif pieton.pose.get("genre", "") == "voiture": monter() # deuxième appui : on ne regarde pas la scène
	elif proche_voiture(): embarquer()
	elif not pieton.ko: hud.annoncer("Rapproche-toi de la voiture")
## Monter en voiture : il fait le tour jusqu'à la portière, l'ouvre, s'assied ; la vue entre avec lui, puis la portière claque.
var _scene := 0
func embarquer() -> void:
	if not pieton.actif or not pieton.pose.is_empty() and pieton.pose.genre == "voiture": return
	var t := voiture.global_transform; var b: Array = voiture.fiche.boite; var dl: float = voiture.fiche.get("demi_l", 0.93); var s := voiture.siege(); var r := voiture.global_rotation.y; var seuil := t * Vector3(-dl - 0.50, 0, s.z + 0.30)
	var q := PhysicsShapeQueryParameters3D.new(); var f := SphereShape3D.new(); f.radius = 0.25; q.shape = f; q.transform = Transform3D(Basis(), Vector3(seuil.x, voiture.global_position.y + 0.95, seuil.z)); q.collision_mask = 7; q.exclude = [voiture.get_rid()]
	if not voiture.a_porte() or not get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty(): monter(); return
	_scene += 1; var n := _scene; voiture.velocity = Vector3.ZERO; var l := t.affine_inverse() * pieton.global_position; var pas: Array[Vector3] = []
	if l.x > -dl * 0.8: # de l'autre côté : il passe devant ou derrière
		var z := float(b[1]) - 0.55 if l.z < 0.0 else float(b[4]) + 0.55
		if l.x > dl * 0.5 and l.z > float(b[1]) - 0.3 and l.z < float(b[4]) + 0.3: pas.append(t * Vector3(dl + 0.5, 0, z))
		pas.append(t * Vector3(-dl - 0.5, 0, z))
	pas.append(seuil); vivants.lever(); pieton.poser({genre = "voiture", anim = "marche", ou = seuil, cap = r - PI / 2, lieu = null, objet = "", retour = pieton.global_position, t = 0.0, pas = pas})
	var suit := func() -> bool: return n == _scene and pieton.actif and not pieton.ko and pieton.pose.get("genre", "") == "voiture"
	while suit.call() and pieton.pose.has("pas"):
		if pieton.pose.pas.size() == 1 and pieton.global_position.distance_to(seuil) < 1.3: voiture.porte(true)
		await get_tree().physics_frame
	if suit.call(): voiture.porte(true); camera.entrer(Vector3(-dl - 1.20, clampf(float(b[5]) * 0.80, 0.95, 1.62), s.z + 1.12), Vector3(-0.10, 1.02 + s.y, s.z - 0.62)); await get_tree().create_timer(0.55, false).timeout
	if suit.call():
		pieton.pose.ou = t * Vector3(-0.38 * float(b[3]) / 1.169, minf(0.80 + s.y - 0.46, float(b[5]) - 1.56), s.z - 0.02); pieton.pose.anim = "assis"; pieton.pose.cap = r; pieton.pose.t = 0.0; camera.entrer(Vector3(-dl - 0.45, minf(1.46 + s.y, float(b[5]) * 0.93), s.z - 0.02), Vector3(0.08, 1.04 + s.y, s.z - 0.85)); await get_tree().create_timer(0.85, false).timeout
	if suit.call(): monter(); camera.raccorder()
	elif n == _scene: camera.plan = {}; camera._pret = false; voiture.porte(false)
func _debarquer() -> void:
	_scene += 1; var n := _scene; voiture.porte(true); await get_tree().create_timer(0.50, false).timeout
	if n != _scene or pieton.actif: return
	if descendre(): camera.raccorder(); await get_tree().create_timer(0.65, false).timeout
	if n == _scene: voiture.porte(false)
func _arracher(cote: float) -> void: # un passant a ouvert la portière et tire le joueur dehors
	if pieton.actif: return
	if descendre(cote, 1.45): camera.secouer(12.0); pieton.velocity = voiture.global_basis.x * cote * 2.0; hud.annoncer("On t'a sorti de la voiture !")
func reveiller() -> void: # après un K.-O. : il se réveille devant l'hôpital le plus proche, soins à payer
	var p := mini(2000, missions.argent); missions.argent -= p; pieton.pv = 100.0; pieton.bilan = 100.0; pieton.corps.etat = 0; var h: Vivants.Lieu = null
	for l in vivants.lieux: if l.genre == "hopital" and (h == null or l.tr.origin.distance_to(pieton.global_position) < h.tr.origin.distance_to(pieton.global_position)): h = l
	if h == null: monter(); vie.degager(Vector2(voiture.global_position.x, voiture.global_position.z))
	else: pieton.ko = true; vivants.rideau(func() -> void: var o := h.tr * Vector3(h.fiche.entrees[0][0], 0.05, 2.6); pieton.sortir(o, h.a + PI); pieton.corps.dpos = Vector2.INF; camera._pret = false; camera.recentrer(); vie.apaiser(); quartier.suivre(o, true))
	sauver(); hud.annoncer(("Soigné à l'hôpital" if h else "Tu reprends tes esprits") + (" · soins " + Missions.prix(p) if p else ""))

func _touches(k: Key) -> float: return 1.0 if Input.is_physical_key_pressed(k) else 0.0
func _axe(a: JoyAxis) -> float: var v := Input.get_joy_axis(0, a); return v if absf(v) > 0.12 else 0.0

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_T: hud.telephone.basculer(); return
		if e.physical_keycode == KEY_X and hud.telephone.page in ["sonne", "appel"]: hud.telephone.raccrocher(); return
		if e.keycode == KEY_M: hud.carte.ouvrir(); return # la touche marquée M, sur tous les claviers
		if e.physical_keycode in [KEY_ENTER, KEY_KP_ENTER]: changer_place(); return
		if avions.pilote and e.physical_keycode in [KEY_K, KEY_F, KEY_J, KEY_Q, KEY_E, KEY_H, KEY_U, KEY_V, KEY_PAGEDOWN, KEY_PAGEUP]: return
		if pieton.actif:
			match e.physical_keycode:
				KEY_J: pieton.frapper(); return
				KEY_K: pieton.frapper(true); return
				KEY_SPACE: pieton.esquiver(); return
				KEY_F: if not vivants.offre.is_empty(): vivants.agir(); return
				KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6: if vivants.touche(e.physical_keycode - KEY_0): return
				KEY_C, KEY_Q, KEY_E, KEY_H: return
		match e.physical_keycode:
			KEY_C: camera.suivante()
			KEY_R: remettre()
			KEY_N: changer_heure()
			KEY_G: changer_qualite()
			KEY_K: klaxonner()
			KEY_B: changer_son()
			KEY_F: changer_compteur()
			KEY_O: changer_radio()
			KEY_J: hud.ouvrir_missions(not hud.missions_ouvertes())
			KEY_L: changer_meteo()
			KEY_Q: voiture.clignoter(-1)
			KEY_E: voiture.clignoter(1)
			KEY_H: voiture.clignoter(2)
			KEY_TAB, KEY_P: hud.carte.ouvrir()
			KEY_U: # jante suivante
				chausser(_jante + 1); hud.ouvrir_choix(true, true)
			KEY_V: hud.ouvrir_choix(not hud.choix_ouvert())
			KEY_PAGEDOWN: voisine(1)
			KEY_PAGEUP: voisine(-1)
			KEY_ESCAPE: hud.basculer_menu()
	elif e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_LEFT_SHOULDER: changer_place()
	elif e is InputEventJoypadButton and e.pressed and pieton.actif and e.button_index in [JOY_BUTTON_A, JOY_BUTTON_B, JOY_BUTTON_X]: (pieton.esquiver if e.button_index == JOY_BUTTON_A else pieton.frapper.bind(e.button_index == JOY_BUTTON_B)).call()
	elif e is InputEventJoypadButton and e.pressed:
		if e.button_index == JOY_BUTTON_Y: camera.suivante()
		elif e.button_index == JOY_BUTTON_X: remettre()
		elif e.button_index == JOY_BUTTON_BACK: hud.ouvrir_choix(not hud.choix_ouvert())
		elif e.button_index == JOY_BUTTON_DPAD_RIGHT: voisine(1)
		elif e.button_index == JOY_BUTTON_DPAD_LEFT: voisine(-1)
		elif e.button_index == JOY_BUTTON_START: hud.basculer_menu()

var _klaxon_t := 0.0
func klaxonner() -> void: _klaxon_t = 0.7; voiture.klaxonner(); vie.avertir()
## Itinéraire : suit les rues jusqu'au lieu choisi, recalculé quand on s'en écarte.
var but := Vector2.ZERO
var but_nom := ""
var reste := 0.0
var trajet := PackedVector2Array()
var _guide_t := 0.0
func guider(p: Vector2, n: String) -> void: but = p; but_nom = n; _guide_t = 0.0; trajet = quartier.itineraire(vie.foyer(), but)
func _suivre_trajet(dt: float) -> void:
	_guide_t -= dt; if but_nom == "" or _guide_t > 0: return
	_guide_t = 0.4; var p := vie.foyer(); var m := INF; var k := 0
	for i in trajet.size(): var d := p.distance_squared_to(trajet[i]); if d < m: m = d; k = i
	if m > 45 * 45: trajet = quartier.itineraire(p, but); k = 0
	elif k > 0: trajet = trajet.slice(k)
	reste = 0.0; for i in trajet.size() - 1: reste += trajet[i].distance_to(trajet[i + 1])
	if reste < 25 or p.distance_to(but) < 45: but_nom = ""; trajet = PackedVector2Array()
func aller(p: Vector2) -> void: monter(); missions.arreter(); but_nom = ""; trajet = PackedVector2Array(); voiture.placer(quartier.retour(Vector3(p.x, 0, p.y), -voiture.global_basis.z)); camera._pret = false; camera.recentrer(); quartier.suivre(voiture.global_position, true); vie.degager(Vector2(voiture.global_position.x, voiture.global_position.z)); hud._rue_t = 0
func remettre() -> void:
	if avions.pilote: avions.en_piste(); return
	monter(); voiture.placer(quartier.retour(voiture.global_position, -voiture.global_basis.z)); camera._pret = false; camera.recentrer(); quartier.suivre(voiture.global_position, true)
func changer_conduite() -> void: var k := Voiture.CONDUITES.keys(); conduite = k[(k.find(conduite) + 1) % k.size()]; voiture.regler(conduite); sauver()
var gaz_auto := false # au doigt : la voiture accélère seule
var grands := false # grandes touches
var favoris: Array = [] # noms des lieux marqués d'une étoile
func changer_gaz() -> void: gaz_auto = not gaz_auto; sauver()
func changer_touches() -> void: grands = not grands; sauver()
func changer_direction() -> void: fleches = not fleches; sauver()
func changer_son() -> void: son = not son; AudioServer.set_bus_mute(0, not son); sauver()
func changer_heure() -> void:
	var h := 7.0
	for x: float in [7.0, 12.0, 17.5, 21.0]: if x > horloge + 0.05: h = x; break
	avancer(h); hud.annoncer("Il est " + heure_dite())
func changer_meteo() -> void: meteo.changer(); hud.annoncer("Météo : " + meteo.mode); sauver()
func changer_radio() -> void: ambiance.regler(ambiance.station + 1); hud.annoncer("Radio : " + ambiance.nom()); sauver()
func changer_drapeau() -> void: voiture.drapeau = not voiture.drapeau; voiture.planter(); sauver()
func changer_casse() -> void:
	casse = not casse; voiture.casse = casse; if not casse: voiture.reparer(); vie.reparer()
	sauver()
func reparer() -> void: # 500 F au garage, offert quand la caisse est vide
	if voiture.degats < 0.02: return
	var p := mini(500, missions.argent); missions.argent -= p; voiture.reparer(); sauver(); hud.annoncer("Voiture réparée" + (" · " + Missions.prix(p) if p else ""))
func changer_qualite() -> void:
	qualite = (qualite + 1) % 4; _reprendre(); if qualite == 0: niveau = 1 if doigts() else 3
	appliquer()
