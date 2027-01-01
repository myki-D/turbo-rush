class_name Corps
## Lit donnees/gens.bin (écrit par outils/gens.py) : deux maillages par passant et la texture de ses poses.
static var anim := {}
static var foulee := {} # modèle -> mètres parcourus par un cycle de marche ou de course
static var _os := {}
static var _im := {}
## Où se trouve un os du squelette (8 et 9 : mains gauche et droite) pour une image donnée, dans le repère du corps.
static func os(modele: String, rang: int, n: int) -> Transform3D:
	var im: Image = _im[modele]; var a := im.get_pixel(n * 3, rang); var b := im.get_pixel(n * 3 + 1, rang); var c := im.get_pixel(n * 3 + 2, rang); var q: Array = _os[modele][n]
	var ba := Basis(Vector3(a.r, b.r, c.r), Vector3(a.g, b.g, c.g), Vector3(a.b, b.b, c.b)); return Transform3D(ba, ba * Vector3(q[0], q[1], q[2]) + Vector3(a.a, b.a, c.a))
static var _faits := {}

static func tous() -> Dictionary: # nom -> [maillage proche, maillage lointain, hauteur]
	if not _faits.is_empty(): return _faits
	var o := FileAccess.get_file_as_bytes("res://donnees/gens.bin"); var n := o.decode_u32(0); var t: Dictionary = JSON.parse_string(o.slice(4, 4 + n).get_string_from_utf8()); var b := 4 + n; anim = t.anim
	for nom: String in t.modeles:
		var m: Dictionary = t.modeles[nom]; var os: int = t.os; var im := Image.create_from_data(os * 3, int(m.rangs), false, Image.FORMAT_RGBAH, o.slice(b + int(m.poses), b + int(m.poses) + int(m.rangs) * os * 24)); _im[nom] = im; _os[nom] = m.os; foulee[nom] = m.foulee; var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/gens.gdshader"); mat.set_shader_parameter("grain", load("res://textures/bruit.png")); mat.set_shader_parameter("poses", ImageTexture.create_from_image(im)); var tr: Array = m.traits; mat.set_shader_parameter("oeil", Vector4(tr[0], tr[1], tr[2], tr[3])); mat.set_shader_parameter("bouche", Vector4(tr[4], tr[5], tr[6], tr[7])); mat.set_shader_parameter("cou", Vector3(tr[8], tr[9], tr[10])); var r := []
		for v: Dictionary in m.niveaux:
			var k: int = v.sommets; var d: int = b + int(v.debut); var f := func(debut: int, nb: int) -> PackedFloat32Array: return o.slice(d + debut * 4, d + (debut + nb) * 4).to_float32_array()
			var c: PackedFloat32Array = f.call(k * 6, k * 4); var u: PackedFloat32Array = f.call(k * 10, k * 2); var p: PackedFloat32Array = f.call(0, k * 3); var q: PackedFloat32Array = f.call(k * 3, k * 3); var ps := PackedVector3Array(); var ns := PackedVector3Array(); var cs := PackedColorArray(); var us := PackedVector2Array()
			for i in k: ps.append(Vector3(p[i * 3], p[i * 3 + 1], p[i * 3 + 2])); ns.append(Vector3(q[i * 3], q[i * 3 + 1], q[i * 3 + 2])); cs.append(Color(sqrt(c[i * 4]), sqrt(c[i * 4 + 1]), sqrt(c[i * 4 + 2]), c[i * 4 + 3])); us.append(Vector2(u[i * 2], u[i * 2 + 1]))
			var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = ps; a[Mesh.ARRAY_NORMAL] = ns; a[Mesh.ARRAY_COLOR] = cs; a[Mesh.ARRAY_TEX_UV2] = us; a[Mesh.ARRAY_INDEX] = o.slice(d + k * 48, d + k * 48 + int(v.indices) * 4).to_int32_array(); var x := ArrayMesh.new(); x.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); x.surface_set_material(0, mat); r.append(x)
		r.append(float(m.haut)); _faits[nom] = r
	return _faits
