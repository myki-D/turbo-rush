class_name Matieres
## Matières partagées par toute la ville.
static var m := {}
const TEXTURES := {"bati": ["murs", "affiches"], "sol": ["terre", "relief", "bitume", "ombre"], "gens": [], "feuillage": [], "brins": ["ombre"], "rochers": ["ombre", "terre"], "habitacle": [], "vitre": []}

static func shader(nom: String) -> ShaderMaterial:
	if not m.has(nom):
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/%s.gdshader" % nom)
		if nom == "feuillage": s.set_shader_parameter("planche", load("res://textures/feuillage.png"))
		elif nom not in ["peinture", "vent"]: s.set_shader_parameter("grain", load("res://textures/bruit.png"))
		for t: String in TEXTURES.get(nom, []): s.set_shader_parameter(t, load("res://textures/%s.png" % t))
		s.render_priority = {"sol": 2, "peinture": -2}.get(nom, 0) # le sol, le plus lourd, se dessine derrière tout le reste
		m[nom] = s
	return m[nom]

## Le sol existe en deux versions : complète, ou allégée pour les machines modestes.
static func richesse(oui: bool) -> void: shader("sol").shader = load("res://shaders/sol.gdshader" if oui else "res://shaders/sol_leger.gdshader")

static func nuit(v: float) -> void:
	for x in ["habitacle", "vitre"]: shader(x).set_shader_parameter("nuit", v)
	shader("bati").set_shader_parameter("nuit", v); if m.has("enseigne"): m["enseigne"].set_shader_parameter("nuit", v)

static func couleur(c: Color, rugosite := 0.7, metal := 0.0) -> StandardMaterial3D:
	var s := StandardMaterial3D.new()
	s.albedo_color = c; s.roughness = rugosite; s.metallic = metal
	return s

## Maillage d'un modèle du kit, avec les matières du jeu.
static var _mailles := {}
static func maille(nom: String) -> Mesh:
	if not _mailles.has(nom):
		var sc: Node = load("res://modeles/kit/%s.glb" % nom).instantiate(); var x: Mesh = (sc.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh.duplicate(); sc.free()
		for i in x.get_surface_count(): var o := x.surface_get_material(i); x.surface_set_material(i, shader(o.resource_name if o and TEXTURES.has(o.resource_name) else "bati"))
		_mailles[nom] = x
	return _mailles[nom]

## Remplace les matières du fichier Blender par celles du jeu, d'après leur nom.
static func habiller(noeud: Node, table: Dictionary) -> void:
	for mi: MeshInstance3D in noeud.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var o := mi.mesh.surface_get_material(i)
			if o and table.has(o.resource_name): mi.set_surface_override_material(i, table[o.resource_name])
