class_name Jantes extends RefCounted
## Jantes au choix, dessinées par le code. Face extérieure vers +X, cotes de référence : rayon 0,264 m, face à 0,124 m ; la voiture les met à son échelle.
## Couleur du sommet : teinte ; alpha : part qui prend la finition choisie. UV : métal, rugosité. UV2 : branche (s'efface dans le flou), lumière.
const STYLES := ["Origine", "Étoile", "Turbine", "Rayons", "Creuse", "Tout-terrain", "Spinner", "Lumière"]
const FINITIONS := ["", "#d5d9df", "#17181b", "#8a5a34", "#d9a52e", "#b3131c", "#f2f2f0", "auto"] # d'origine, argent, noir, bronze, or, rouge, blanc, couleur de la voiture
const R := 0.264
static var _pretes := {}

var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var a := PackedVector2Array(); var b := PackedVector2Array()
var teinte := Color("#2b2d31"); var suit := 1.0; var mat := Vector2(0.85, 0.28); var branche := 0.0; var lumiere := 0.0

func encre(co: String, s: float, metal := 0.85, rug := 0.28, br := 0.0, lu := 0.0) -> Jantes: teinte = Color(co).srgb_to_linear(); suit = s; mat = Vector2(metal, rug); branche = br; lumiere = lu; return self
func _tri(p: Vector3, q: Vector3, r: Vector3, np: Vector3, nq: Vector3, nr: Vector3) -> void:
	for x in [[p, np], [q, nq], [r, nr]]: v.append(x[0]); n.append(x[1]); c.append(Color(teinte, suit)); a.append(mat); b.append(Vector2(branche, lumiere))
func face(p: Vector3, q: Vector3, r: Vector3, s: Vector3) -> void: var m := (r - p).cross(q - p); m = m.normalized() if m.length() > 1e-9 else Vector3.RIGHT; _tri(p, q, r, m, m, m); _tri(p, r, s, m, m, m)

## Pièce tournée : profil (rayon, x) balayé autour de l'axe, du centre vers le bord ou de l'extérieur vers l'intérieur.
func tour(profil: Array, seg := 40, centre := Vector2.ZERO) -> void:
	for i in profil.size() - 1:
		var p: Vector2 = profil[i]; var q: Vector2 = profil[i + 1]; var d := (q - p).normalized(); var m := Vector2(-d.y, d.x) # (radial, x)
		for k in seg:
			var u := TAU * k / seg; var w := TAU * (k + 1) / seg; var cu := Vector3(0, cos(u), sin(u)); var cw := Vector3(0, cos(w), sin(w)); var o := Vector3(0, centre.x, centre.y)
			var pu := o + cu * p.x + Vector3(p.y, 0, 0); var pw := o + cw * p.x + Vector3(p.y, 0, 0); var qu := o + cu * q.x + Vector3(q.y, 0, 0); var qw := o + cw * q.x + Vector3(q.y, 0, 0)
			var nu := cu * m.x + Vector3(m.y, 0, 0); var nw := cw * m.x + Vector3(m.y, 0, 0); var g := (qw - pu).cross(qu - pu)
			if g.dot(nu + nw) >= 0: _tri(pu, qu, qw, nu, nu, nw); _tri(pu, qw, pw, nu, nw, nw)
			else: _tri(pu, qw, qu, -nu, -nw, -nu); _tri(pu, pw, qw, -nu, -nw, -nw)

## Branche : sections [rayon, x du dessus, demi-largeur, épaisseur, décalage], tournée de l'angle voulu ; arêtes cassées pour accrocher la lumière.
func barre(sections: Array, angle: float, chanfrein := 0.005) -> void:
	var avant := []; var ca := cos(angle); var sa := sin(angle)
	for s: Array in sections:
		var f := minf(chanfrein, s[2] * 0.45); var l := []
		for q: Array in [[-s[2], s[1] - s[3]], [-s[2], s[1] - f], [-s[2] + f, s[1]], [s[2] - f, s[1]], [s[2], s[1] - f], [s[2], s[1] - s[3]]]: var t: float = q[0] + s[4]; l.append(Vector3(q[1], ca * s[0] - sa * t, sa * s[0] + ca * t))
		if avant:
			for i in 5: face(avant[i], avant[i + 1], l[i + 1], l[i])
		avant = l
	var f0 := avant; face(f0[0], f0[1], f0[4], f0[5]); face(f0[1], f0[2], f0[3], f0[4])

func maille() -> ArrayMesh:
	var t := []; t.resize(Mesh.ARRAY_MAX); t[Mesh.ARRAY_VERTEX] = v; t[Mesh.ARRAY_NORMAL] = n; t[Mesh.ARRAY_COLOR] = c; t[Mesh.ARRAY_TEX_UV] = a; t[Mesh.ARRAY_TEX_UV2] = b
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, t); return m

## Ce que l'œil voit d'une roue qui tourne vite : pour chaque rayon, la part couverte par les branches et leur couleur moyenne.
func flou() -> ArrayMesh:
	const N := 20; var part := PackedFloat32Array(); var haut := PackedFloat32Array(); var lum := PackedFloat32Array(); var teint := PackedFloat32Array(); part.resize(N); haut.resize(N); lum.resize(N); teint.resize(N); var co := []; for i in N: co.append(Vector3.ZERO)
	var r0 := 0.03; var r1 := 0.238; var pas := (r1 - r0) / N; var al := RandomNumberGenerator.new(); al.seed = 7
	for i in range(0, v.size(), 3):
		if b[i].x < 0.5: continue
		var g := (v[i + 2] - v[i]).cross(v[i + 1] - v[i]); var aire := g.x * 0.5
		if aire <= 1e-8: continue
		var k := clampi(int(aire / 4e-6), 3, 40)
		for j in k:
			var x := al.randf(); var y := al.randf(); if x + y > 1: x = 1 - x; y = 1 - y
			var p := v[i] + (v[i + 1] - v[i]) * x + (v[i + 2] - v[i]) * y; var ra := Vector2(p.y, p.z).length(); var q := int((ra - r0) / pas); if ra < r0 or q >= N: continue
			var w := aire / k; part[q] += w; haut[q] += w * p.x; co[q] += Vector3(c[i].r, c[i].g, c[i].b) * w; teint[q] += w * c[i].a; lum[q] += w * b[i].y
	var o := Jantes.new(); var avant := []
	for q in N + 1:
		var i := mini(q, N - 1); var j := maxi(q - 1, 0); var s := part[i] + part[j]; var ra := r0 + pas * q; var e := {}
		if s > 1e-7: var k: Vector3 = (co[i] + co[j]) / s; e = {x = (haut[i] + haut[j]) / s + 0.004, c = Color(k.x, k.y, k.z, clampf(s / 2 / (TAU * ra * pas), 0.0, 0.94)), t = Vector2((teint[i] + teint[j]) / s, (lum[i] + lum[j]) / s)}
		else: e = {x = avant[0].x if avant else 0.08, c = Color(0, 0, 0, 0), t = Vector2.ZERO}
		e.r = ra
		if avant:
			var d: Dictionary = avant[0]; const S := 32; var nl := Vector2(-(e.x - d.x), e.r - d.r).normalized()
			for k in S:
				var u := TAU * k / S; var w := TAU * (k + 1) / S; var cu := Vector3(0, cos(u), sin(u)); var cw := Vector3(0, cos(w), sin(w))
				for z: Array in [[d, cu], [e, cu], [e, cw], [d, cu], [e, cw], [d, cw]]: o.v.append(z[1] * z[0].r + Vector3(z[0].x, 0, 0)); o.n.append(z[1] * nl.x + Vector3(nl.y, 0, 0)); o.c.append(z[0].c); o.a.append(z[0].t); o.b.append(Vector2.ZERO)
		avant = [e]
	return o.maille()

## Jante d'origine du modèle : ses matières réunies en un seul dessin.
static func origine(m: Mesh, ech: Vector3) -> Dictionary:
	var j := Jantes.new(); const CO := {"jante": ["#2b2d31", 1.0, 0.8, 0.28], "jante_usinee": ["#c8ccd4", 0.0, 0.95, 0.2], "laque": ["#050506", 0.0, 0.1, 0.12], "chrome": ["#e4e8ee", 0.0, 1.0, 0.1]}
	for s in m.get_surface_count():
		var nom := m.surface_get_material(s).resource_name; if not CO.has(nom): continue
		var e: Array = CO[nom]; j.encre(e[0], e[1], e[2], e[3]); var t := m.surface_get_arrays(s); var p: PackedVector3Array = t[Mesh.ARRAY_VERTEX]; var no: PackedVector3Array = t[Mesh.ARRAY_NORMAL]; var ix: PackedInt32Array = t[Mesh.ARRAY_INDEX]
		for i in range(0, ix.size(), 3):
			var x := p[ix[i]] / ech; var y := p[ix[i + 1]] / ech; var z := p[ix[i + 2]] / ech; var ra := [Vector2(x.y, x.z).length(), Vector2(y.y, y.z).length(), Vector2(z.y, z.z).length()]
			j.branche = 1.0 if ra.max() > 0.084 and ra.min() < 0.226 else 0.0; j._tri(x, y, z, (no[ix[i]] * ech).normalized(), (no[ix[i + 1]] * ech).normalized(), (no[ix[i + 2]] * ech).normalized())
	return {corps = j.maille(), flou = j.flou()}

## Disque de frein : une galette percée, commune à toutes les voitures.
static func disque() -> ArrayMesh:
	if not _pretes.has("disque"): var j := Jantes.new(); j.encre("#aeb3ba", 0.0, 0.9, 0.34); j.tour([Vector2(0.072, 0.014), Vector2(0.180, 0.014), Vector2(0.180, -0.014), Vector2(0.072, -0.014)], 40); _pretes["disque"] = j.maille()
	return _pretes["disque"]

func _fut(lisse := false) -> void: # le cylindre et la lèvre, communs à presque toutes
	encre("#2b2d31" if not lisse else "#d8dce2", 1.0 if not lisse else 0.0, 0.85, 0.3 if not lisse else 0.12); tour([Vector2(0.262, -0.11), Vector2(0.236, -0.10), Vector2(0.238, 0.06), Vector2(0.246, 0.108)], 48)
	encre("#c8ccd4", 0.0, 0.95, 0.16); tour([Vector2(0.246, 0.108), Vector2(0.254, 0.124), Vector2(0.264, 0.120), Vector2(0.262, 0.100)], 48)
func _moyeu(x: float, r := 0.05, co := "#2b2d31", s := 1.0) -> void:
	encre(co, s); tour([Vector2(r, x - 0.05), Vector2(r, x - 0.006), Vector2(r - 0.006, x), Vector2(0.030, x + 0.001)], 24); encre("#050506", 0.0, 0.1, 0.12); tour([Vector2(0.030, x + 0.001), Vector2(0.026, x + 0.007), Vector2(0.0, x + 0.008)], 20)
func _ecrous(k: int, x: float, r := 0.040) -> void:
	encre("#dfe3e9", 0.0, 1.0, 0.12, 1.0)
	for i in k: var u := TAU * (i + 0.5) / k; tour([Vector2(0.0075, x - 0.012), Vector2(0.0075, x + 0.005), Vector2(0.0, x + 0.007)], 6, Vector2(cos(u), sin(u)) * r)

static func modele(style: int) -> Dictionary:
	if _pretes.has(style): return _pretes[style]
	var j := Jantes.new(); var d := {}
	match style:
		1: # Étoile : cinq larges branches creusées, face polie
			j._fut(); j._moyeu(0.062, 0.058); j._ecrous(5, 0.062, 0.043)
			for i in 5:
				var u := TAU * i / 5; j.encre("#24262a", 1.0, 0.85, 0.25, 1.0); j.barre([[0.045, 0.060, 0.026, 0.05, 0.0], [0.10, 0.064, 0.021, 0.045, 0.0], [0.17, 0.080, 0.023, 0.04, 0.0], [0.215, 0.098, 0.033, 0.04, 0.0], [0.246, 0.110, 0.050, 0.04, 0.0]], u, 0.007)
				j.encre("#ccd0d7", 0.0, 0.95, 0.18, 1.0); for s: float in [-1.0, 1.0]: j.barre([[0.075, 0.0645, 0.004, 0.004, s * 0.013], [0.17, 0.0825, 0.0045, 0.004, s * 0.014], [0.215, 0.100, 0.005, 0.004, s * 0.022], [0.244, 0.1115, 0.006, 0.004, s * 0.038]], u, 0.001)
		2: # Turbine : quinze pales courbes
			j._fut(); j._moyeu(0.080, 0.056); j._ecrous(5, 0.080, 0.042)
			for i in 15:
				var l := []; for k in 7: var q := lerpf(0.050, 0.247, k / 6.0); l.append([q, lerpf(0.078, 0.110, pow(k / 6.0, 1.5)), 0.0065 + 0.0065 * k / 6.0, 0.032, 0.078 * pow(k / 6.0, 1.6) - 0.004])
				j.encre("#b9bec6", 1.0, 0.92, 0.2, 1.0); j.barre(l, TAU * i / 15, 0.004)
		3: # Rayons : dix branches fines qui se dédoublent
			j._fut(); j._moyeu(0.074, 0.050); j._ecrous(5, 0.074, 0.038)
			for i in 10:
				var u := TAU * i / 10; j.encre("#8c6a3f", 1.0, 0.9, 0.26, 1.0); j.barre([[0.044, 0.072, 0.010, 0.036, 0.0], [0.135, 0.084, 0.0075, 0.03, 0.0]], u, 0.004)
				for s: float in [-1.0, 1.0]: j.barre([[0.128, 0.083, 0.006, 0.028, s * 0.003], [0.19, 0.095, 0.0055, 0.026, s * 0.017], [0.247, 0.110, 0.0065, 0.026, s * 0.037]], u, 0.003)
		4: # Creuse : lèvre polie profonde, voile en retrait à dix alvéoles
			j._fut(true); j.encre("#dfe3e8", 0.0, 1.0, 0.07); j.tour([Vector2(0.246, 0.112), Vector2(0.236, 0.10), Vector2(0.214, 0.022)], 56); j._moyeu(0.040, 0.062); j._ecrous(5, 0.040, 0.046)
			for i in 10:
				var u := TAU * i / 10; j.encre("#c9992f", 1.0, 0.95, 0.2, 1.0); j.barre([[0.055, 0.038, 0.016, 0.03, 0.0], [0.12, 0.042, 0.011, 0.026, 0.0], [0.19, 0.032, 0.016, 0.022, 0.0], [0.220, 0.026, 0.026, 0.02, 0.0]], u, 0.005)
			j.encre("#e9ecef", 0.0, 1.0, 0.1); for i in 20: var u := TAU * (i + 0.5) / 20; j.tour([Vector2(0.004, 0.030), Vector2(0.003, 0.048), Vector2(0.0, 0.049)], 6, Vector2(cos(u), sin(u)) * 0.222)
		5: # Tout-terrain : cerclage vissé, six branches massives
			j._fut(); j.encre("#3a3d42", 0.6, 0.6, 0.45); j.tour([Vector2(0.226, 0.104), Vector2(0.230, 0.126), Vector2(0.262, 0.128), Vector2(0.266, 0.110)], 48); j._moyeu(0.092, 0.066); j._ecrous(6, 0.092, 0.050)
			for i in 6: j.encre("#1d1e21", 1.0, 0.55, 0.5, 1.0); j.barre([[0.055, 0.090, 0.030, 0.06, 0.0], [0.11, 0.092, 0.021, 0.055, 0.0], [0.17, 0.098, 0.023, 0.05, 0.0], [0.236, 0.106, 0.040, 0.05, 0.0]], TAU * i / 6, 0.008)
			j.encre("#d3d7dd", 0.0, 1.0, 0.18); for i in 24: var u := TAU * i / 24; j.tour([Vector2(0.0062, 0.124), Vector2(0.0058, 0.134), Vector2(0.0, 0.1345)], 6, Vector2(cos(u), sin(u)) * 0.247)
		6: # Spinner : voile chromé et étoile libre qui continue de tourner à l'arrêt
			j._fut(true); j.encre("#4a4e55", 0.6, 0.95, 0.22, 1.0); for i in 8: j.barre([[0.03, 0.066, 0.024, 0.02, 0.0], [0.14, 0.078, 0.026, 0.02, 0.0], [0.246, 0.100, 0.040, 0.02, 0.0]], TAU * i / 8, 0.004)
			var r := Jantes.new()
			for i in 5:
				r.encre("#e6eaf0", 1.0, 1.0, 0.07, 1.0); r.barre([[0.0, 0.128, 0.026, 0.012, 0.0], [0.06, 0.130, 0.017, 0.012, 0.004], [0.14, 0.130, 0.030, 0.010, 0.016], [0.20, 0.128, 0.022, 0.008, 0.030], [0.236, 0.125, 0.004, 0.006, 0.044]], TAU * i / 5, 0.004)
			r.encre("#f2f4f7", 0.0, 1.0, 0.06); r.tour([Vector2(0.034, 0.112), Vector2(0.034, 0.134), Vector2(0.022, 0.146), Vector2(0.0, 0.149)], 24); d.rotor = r.maille(); d.flou_rotor = r.flou()
		7: # Lumière : lames noires soulignées de lumière, anneau lumineux au bord
			j._fut(); j._moyeu(0.076, 0.052); j._ecrous(5, 0.076, 0.039)
			for i in 7:
				var u := TAU * i / 7; j.encre("#121316", 0.0, 0.7, 0.25, 1.0); j.barre([[0.045, 0.074, 0.017, 0.04, 0.0], [0.14, 0.084, 0.014, 0.034, 0.008], [0.247, 0.108, 0.026, 0.034, 0.028]], u, 0.005)
				j.encre("#ffffff", 0.0, 0.0, 0.4, 1.0, 1.0); j.barre([[0.062, 0.0785, 0.0035, 0.004, 0.0], [0.14, 0.0868, 0.0035, 0.004, 0.008], [0.232, 0.1070, 0.0045, 0.004, 0.026]], u, 0.001)
			j.encre("#ffffff", 0.0, 0.0, 0.4, 0.0, 1.0); j.tour([Vector2(0.240, 0.100), Vector2(0.245, 0.110)], 48)
	d.corps = j.maille(); d.flou = j.flou(); _pretes[style] = d; return d
