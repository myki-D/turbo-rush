class_name Lumiere extends Node3D
## Lumière de cinéma : air chargé de poussière, rayons, recoins sombres, et la ville renversée dans l'eau.
var jeu: Node3D
var air := MeshInstance3D.new()
var miroir := SubViewport.new()
var _oeil := Camera3D.new()
var _env := Environment.new()
var _astre := DirectionalLight3D.new() # le même soleil, sans ombres portées : pour le reflet seulement
var taille := 0.0
const MIR := 1 << 10
const SEUL := 1 << 11 # le sol et l'air : jamais dans le reflet

func _ready() -> void:
	var q := QuadMesh.new(); q.size = Vector2(2, 2); air.mesh = q; var m := ShaderMaterial.new(); m.shader = load("res://shaders/air.gdshader"); m.set_shader_parameter("grain", load("res://textures/bruit.png")); m.render_priority = -100; air.material_override = m; air.custom_aabb = AABB(Vector3(-9000, -9000, -9000), Vector3(18000, 18000, 18000)); air.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; air.layers = SEUL; air.visible = false; add_child(air)
	_env.background_mode = Environment.BG_SKY; _env.sky = jeu.env.sky; _env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; _env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; _env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; _env.fog_enabled = true
	miroir.size = Vector2i(64, 36); miroir.render_target_update_mode = SubViewport.UPDATE_DISABLED; miroir.positional_shadow_atlas_size = 0; miroir.audio_listener_enable_3d = false; miroir.gui_disable_input = true; add_child(miroir); miroir.add_child(_oeil); _oeil.environment = _env; _oeil.cull_mask = 1 | 2 | MIR; _oeil.current = true; _oeil.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_astre.layers = MIR; _astre.shadow_enabled = false; _astre.visible = false; add_child(_astre); jeu.camera.cull_mask = 0xFFFFF & ~MIR
	Matieres.shader("sol").set_shader_parameter("plan", miroir.get_texture())

## n : niveau d'image. Le reflet et l'air coûtent : les petites machines gardent la poussière simple du moteur.
func niveau(n: int, compat: bool) -> void:
	if _prep: return # la fin du chargement remettra le bon niveau
	air.visible = n >= 3 and compat; taille = [0.0, 0.0, 0.0 if jeu.doigts() else 0.25, 0.34, 0.45, 0.5, 0.5][n]; loin = 260.0 if n < 4 else 380.0 if n < 5 else 520.0; _oeil.cull_mask = 1 | MIR | (2 if n > 3 else 0); _attente = 0.0; _allumer(taille > 0)
	air.material_override.set_shader_parameter("recoins", 1.0)

var _prep := false
## Pendant le chargement : air et reflet dessinés une fois, même s'ils ne servent pas encore.
func preparer(oui: bool, n: int, compat: bool) -> void:
	_prep = false; niveau(n, compat); _prep = oui and compat; if _prep: air.visible = true; _oeil.cull_mask = 3 | MIR; _allumer(true)
var loin := 380.0
func _allumer(oui: bool) -> void:
	actif = oui; _astre.visible = oui; miroir.render_target_update_mode = SubViewport.UPDATE_ALWAYS if oui else SubViewport.UPDATE_DISABLED; Matieres.shader("sol").set_shader_parameter("miroir", float(oui))

## h : moment du jour ; g : part de nuages.
func eclairer(h: Dictionary, g: float) -> void:
	var s: Color = h.couleur.srgb_to_linear() * h.force; var bas: float = h.contre * (1.0 - 0.8 * g); RenderingServer.global_shader_parameter_set("soleil_dir", jeu.soleil.global_basis.z); RenderingServer.global_shader_parameter_set("soleil_col", Vector3(s.r, s.g, s.b) * bas)
	var m: ShaderMaterial = air.material_override; m.set_shader_parameter("clair", h.halo.lerp(Color.WHITE, 0.10)); m.set_shader_parameter("sombre", h.brume); m.set_shader_parameter("dense", h.poudre * (1.0 + 1.2 * g)); m.set_shader_parameter("rais", h.rais * (1.0 - g))
	jeu.env.fog_density += h.poudre * (0.12 if air.visible else 0.45); jeu.env.fog_sun_scatter = 0.18 if air.visible else 0.18 + 0.35 * h.contre * (1.0 - g)
	_astre.rotation = jeu.soleil.rotation; _astre.light_energy = jeu.soleil.light_energy; _astre.light_color = jeu.soleil.light_color
	var e: Environment = jeu.env; _env.ambient_light_color = e.ambient_light_color; _env.ambient_light_energy = e.ambient_light_energy; _env.fog_light_color = e.fog_light_color; _env.fog_light_energy = e.fog_light_energy; _brume = e.fog_density; _env.fog_density = _brume * 1.4; _env.fog_sun_scatter = e.fog_sun_scatter

var _brume := 0.0
## Vue d'en haut, l'air est plus clair : la ville reste nette depuis un avion.
func altitude(y: float) -> void: if _brume > 0.0: jeu.env.fog_density = _brume * lerpf(1.0, 0.36, smoothstep(18.0, 130.0, y))

## Le reflet ne se dessine que s'il y a de l'eau devant : lagune, mer, flaques ou route mouillée.
var _bruit: Image
var _attente := 0.0
var actif := false
func _eau_devant() -> bool:
	if jeu.meteo.mouille > 0.04: return true
	if _bruit == null: _bruit = (load("res://textures/bruit.png") as Texture2D).get_image(); if _bruit.is_compressed(): _bruit.decompress()
	var o: Vector3 = jeu.camera.global_position; var a: Vector3 = -jeu.camera.global_basis.z; var cap := atan2(a.x, a.z); var n := Vector2(_bruit.get_size())
	for r: float in [3.0, 9.0, 18.0, 32.0, 50.0, 85.0, 130.0, 190.0, 270.0]:
		for k in 5:
			var an := cap + (k - 2) * 0.27; var p := o + Vector3(sin(an), 0, cos(an)) * r
			if jeu.quartier.eau(p) < 3.0: return true
			if r < 60.0: var u := Vector2(fposmod((p.x / 61.0 + 37.3) / 256.0, 1.0), fposmod((p.z / 61.0 + 37.3) / 256.0, 1.0)) * n; if _bruit.get_pixel(int(u.x) % int(n.x), int(u.y) % int(n.y)).r > 0.585: return true
	return false

func _process(dt: float) -> void:
	var c: Camera3D = jeu.camera; var d: Vector3 = jeu.soleil.global_basis.z; var de := -c.global_basis.z.dot(d)
	if air.visible:
		var p := Vector2(0.5, 0.5); var t := Vector2(get_viewport().get_visible_rect().size)
		if de > 0.05: p = c.unproject_position(c.global_position + d * 900.0) / t
		air.material_override.set_shader_parameter("astre", Vector4(p.x, 1.0 - p.y, smoothstep(0.35, 0.75, de), 0))
	_attente -= dt
	if _attente <= 0.0: _attente = 0.25; _allumer(_prep or taille > 0 and _eau_devant())
	if actif:
		var w: Vector2 = Vector2(get_window().size) * get_viewport().scaling_3d_scale * maxf(taille, 0.2); var s := Vector2i(maxi(64, roundi(w.x / 16.0) * 16), maxi(36, roundi(w.y / 16.0) * 16)); if miroir.size != s: miroir.size = s
		var b := c.global_basis; var r := Vector3(1, -1, 1); _oeil.global_transform = Transform3D(Basis(-b.x * r, b.y * r, b.z * r), c.global_position * r); _oeil.fov = c.fov; _oeil.near = 0.2; _oeil.far = loin
