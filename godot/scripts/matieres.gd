class_name Matieres
## Matières partagées par tout le décor.
static var m := {}

static func shader(nom: String) -> ShaderMaterial:
	if not m.has(nom):
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/%s.gdshader" % nom)
		if nom != "peinture": s.set_shader_parameter("grain", load("res://textures/bruit.png"))
		if nom in ["mur", "sol"]: s.set_shader_parameter("terre", load("res://textures/terre.png"))
		if nom == "sol":
			s.set_shader_parameter("relief", load("res://textures/relief.png"))
			s.set_shader_parameter("bitume", load("res://textures/bitume.png"))
		m[nom] = s
	return m[nom]

static func nuit(v: float) -> void:
	shader("vitre").set_shader_parameter("nuit", v)

static func couleur(c: Color, rugosite := 0.7, metal := 0.0) -> StandardMaterial3D:
	var s := StandardMaterial3D.new()
	s.albedo_color = c; s.roughness = rugosite; s.metallic = metal
	return s

## Remplace les matières du fichier Blender par celles du jeu, d'après leur nom.
static func habiller(noeud: Node, table: Dictionary) -> void:
	for mi: MeshInstance3D in noeud.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var o := mi.mesh.surface_get_material(i)
			if o and table.has(o.resource_name): mi.set_surface_override_material(i, table[o.resource_name])
