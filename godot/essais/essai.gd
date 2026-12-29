extends Node
## Essai automatique : pilote la voiture et prend des photos. Lancer : godot --path . -- essai <dossier> <scénario>
var jeu: Node3D
func _ready() -> void: _go()
func attendre(n: int) -> void: for i in n: await get_tree().process_frame
func photo(n: String) -> void:
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(OS.get_cmdline_user_args()[1] + "/" + n + ".png"); print("photo %s : %d objets, %d appels, %d k triangles" % [n, RenderingServer.get_rendering_info(0), RenderingServer.get_rendering_info(2), RenderingServer.get_rendering_info(1) / 1000])
func _go() -> void:
	var a := OS.get_cmdline_user_args(); await attendre(3); var s: String = a[2]; var v: Voiture = jeu.voiture
	if a.size() > 3: jeu.qualite = int(a[3])
	if a.size() > 4: jeu.heure = a[4]
	jeu.appliquer()
	match s:
		"depart": await attendre(10); await photo(a[5])
		"physique": await _physique()
		"roule": # roule <nom> <images> <dérapage 0/1> <tactile 0/1>
			var q: Quartier = jeu.quartier; jeu.set_physics_process(false); v.gaz = 1; v.velocity = -v.global_basis.z * 32; v.nitro_on = true
			if int(a[8]): jeu.hud.tactile = true; jeu.hud._doigts = {0: ["volant", Vector2(150, 560), Vector2(195, 556)], 1: ["gaz", Vector2(1190, 620), Vector2(1190, 620)]}
			if int(a[7]): v.volant = 1; v.frein_main = true
			await attendre(int(a[6])); await photo(a[5])
		"vignettes": # refait les images du menu : -- essai <dossier godot/vignettes> vignettes
			for f: Dictionary in Voiture.fiches():
				var sv := SubViewport.new(); sv.size = Vector2i(384, 216); sv.own_world_3d = true; sv.transparent_bg = true; sv.msaa_3d = Viewport.MSAA_4X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
				var e := Environment.new(); e.background_mode = Environment.BG_SKY; e.sky = Sky.new(); var ps := ProceduralSkyMaterial.new(); ps.sky_top_color = Color("#dfe6ee"); ps.sky_horizon_color = Color("#ffffff"); ps.ground_bottom_color = Color("#55585e"); ps.ground_horizon_color = Color("#9a9ea6"); e.sky.sky_material = ps; e.background_mode = Environment.BG_COLOR; e.background_color = Color(0, 0, 0, 0); e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
				var we := WorldEnvironment.new(); we.environment = e; sv.add_child(we); var l := DirectionalLight3D.new(); l.rotation_degrees = Vector3(-42, -150, 0); l.light_energy = 1.3; sv.add_child(l)
				var o := Voiture.new(); o.set_physics_process(false); sv.add_child(o); add_child(sv); o.set_physics_process(false); o.changer(f.cle); o._peinture.set_shader_parameter("paillettes", 0.0); var c := Camera3D.new(); c.fov = 11.5; c.position = Vector3(-7.6, 2.5, -10.2); sv.add_child(c); c.look_at_from_position(c.position, Vector3(0, 0.78, 0)); await attendre(6); await RenderingServer.frame_post_draw
				sv.get_texture().get_image().save_png(a[1] + "/" + f.cle + ".png"); print("vignette ", f.cle); sv.queue_free()
		"voitures": await _voitures()
		"menu": jeu.choisir(a[6], a[7] if a.size() > 7 else ""); jeu.hud.tactile = true; jeu.hud.ouvrir_choix(true); await attendre(8); await photo(a[5])
		"entrees": await _entrees()
		"saut":
			var tr: Marker3D = jeu.quartier.get_node("Tremplins/Tremplin_0"); jeu.set_physics_process(false); v.placer(Transform3D(tr.basis, tr.position + tr.basis.z * 90 + Vector3.UP * 0.05)); v.gaz = 1
			for i in 240:
				await get_tree().physics_frame
				if v.global_position.y > 0.1: print("%d y %.2f vy %.2f reel %.2f montee %.2f sol %s n %.3f v %d" % [i, v.global_position.y, v.velocity.y, v.get_real_velocity().y, v._montee, v.is_on_floor(), v.get_floor_normal().y, v.vitesse_kmh()])
		"vue": # vue x y z cap | caméra locale
			var q: Quartier = jeu.quartier; var r: Array = q.rues[int(a[6])]; var t := float(a[7]); var x := Vector2(r[0], r[1]).lerp(Vector2(r[2], r[3]), t); var d := (Vector2(r[2], r[3]) - Vector2(r[0], r[1])).normalized(); v.placer(Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.y)), Vector3(x.x, 0.05, x.y) + Vector3(-d.y, 0, d.x) * 3)); if a.size() > 9: jeu.choisir(a[9])
			if a.size() > 8 and a[8] != "-": var c: PackedFloat64Array = a[8].split_floats(","); jeu.camera.set_process(false); jeu.camera.fov = 50; jeu.camera.global_position = v.to_global(Vector3(c[0], c[1], c[2])); jeu.camera.look_at(v.to_global(Vector3(c[3], c[4], c[5])))
			else: jeu.camera._pret = false
			await attendre(14); await photo(a[5])
	get_tree().quit()
func _physique() -> void:
	var v: Voiture = jeu.voiture; var q: Quartier = jeu.quartier; jeu.set_physics_process(false); var pas := get_tree().physics_frame; var t := 0.0; var res := []
	v.gaz = 1; var i := 0; var t100 := 0.0; var y0 := v.rotation.y; var vm := 0.0
	while t < 5: await pas; t += 1.0 / 60; vm = maxf(vm, v.vitesse_kmh()); if t100 == 0 and v.vitesse_kmh() > 100: t100 = t
	res.append("0-100 %.1fs, vmax5s %d" % [t100, vm]); v.gaz = 0; v.frein = true; t = 0
	while v.vitesse_kmh() > 5 and t < 8: await pas; t += 1.0 / 60
	res.append("freinage %.1fs" % t); v.frein = false
	# suivre le circuit tout seul
	v.placer(Transform3D(Basis(Vector3.UP, q.angle_depart), q.depart + Vector3.UP * 0.05)); t = 0; var d0 := v.distance; var hors := 0; var n := 0; var bloque := 0; var ymin := 9.0; var ymax := -9.0; var chocs := [0]; v.choc.connect(func(_f: float) -> void: chocs[0] += 1)
	while t < 60 and v.distance - d0 < q.longueur * 1.02:
		var p := Vector2(v.global_position.x, v.global_position.z); var m := 0; var best := INF
		for j in q.circuit.size(): var dd := p.distance_squared_to(q.circuit[j]); if dd < best: best = dd; m = j
		var cible: Vector2 = q.circuit[(m + 5 + int(v.vitesse_kmh() / 22)) % q.circuit.size()]; var l := v.to_local(Vector3(cible.x, 0, cible.y)); var an := atan2(l.x, -l.z); v.volant = clampf(an * 2.2, -1, 1); v.gaz = 1.0 if absf(an) < 0.35 else 0.3; v.frein = absf(an) > 0.6 and v.vitesse_kmh() > 70
		await pas; t += 1.0 / 60; n += 1; hors += 0 if v.sur_route else 1; bloque += 1 if v.vitesse_kmh() < 3 and t > 2 else 0; ymin = minf(ymin, v.global_position.y); ymax = maxf(ymax, v.global_position.y)
	res.append("tour %.1fs, hors route %d%%, bloqué %d, chocs %d, y %.2f/%.2f" % [t, 100 * hors / n, bloque, chocs[0], ymin, ymax])
	for tr: Marker3D in q.get_node("Tremplins").get_children():
		v.placer(Transform3D(tr.basis, tr.position + tr.basis.z * 90 + Vector3.UP * 0.05)); v.volant = 0; v.gaz = 1; v.frein = false; t = 0; var hm := 0.0; var air := 0.0
		while t < 6: await pas; t += 1.0 / 60; hm = maxf(hm, v.global_position.y); air += 1.0 / 60 if v.en_air and v.global_position.y > 0.3 else 0.0
		res.append("%s haut %.1f m, en l'air %.1f s, vitesse %d" % [tr.name, hm, air, v.vitesse_kmh()])
	# foncer dans un mur puis en sortir
	v.placer(Transform3D(Basis(Vector3.UP, 0.4), v.global_position * Vector3(1, 0, 1) + Vector3.UP * 0.05)); t = 0; v.gaz = 1; v.nitro_on = true
	while t < 6: await pas; t += 1.0 / 60; v.volant = sin(t * 2.0)
	var b := q.origine; var h := b + Vector2(q.taille) * q.resolution; var g := v.global_position; res.append("dans les limites %s, sol %.2f" % [g.x > b.x and g.x < h.x and g.z > b.y and g.z < h.y, g.y]); jeu.remettre(); await pas; await pas; res.append("retour sur la route %s" % v.sur_route)
	print("\n".join(res))
func _doigt(i: int, p: Vector2, on: bool) -> void: var e := InputEventScreenTouch.new(); e.index = i; e.position = get_viewport().get_final_transform() * p; e.pressed = on; Input.parse_input_event(e); Input.flush_buffered_events()
func _touche(k: Key, on: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = on; Input.parse_input_event(e); Input.flush_buffered_events()
func _entrees() -> void:
	var v: Voiture = jeu.voiture; var h: Hud = jeu.hud; var tick := get_tree().physics_frame; var ok := []
	h.tactile = true; await attendre(2); var b := h._boutons(); var f := func(n: String) -> Vector2: return b[n][0]
	_doigt(0, f.call("gaz"), true); _doigt(1, Vector2(150, 650), true)
	var g := InputEventScreenDrag.new(); g.index = 1; g.position = get_viewport().get_final_transform() * Vector2(150 + 90 * h._k, 650); Input.parse_input_event(g); Input.flush_buffered_events()
	for i in 90: await tick
	ok.append(["gaz+volant au doigt", v.vitesse_kmh() > 30 and v.volant > 0.9]); _doigt(1, Vector2(230, 650), false); _doigt(0, f.call("gaz"), false); for i in 5: await tick
	ok.append(["doigts relâchés", v.gaz == 0 and v.volant == 0]); var n := v.nitro; _doigt(2, f.call("nitro"), true); for i in 30: await tick
	ok.append(["nitro", v.nitro < n and v.gaz == 1.0]); _doigt(2, f.call("nitro"), false); _doigt(3, f.call("frein"), true); for i in 5: await tick
	ok.append(["frein", v.frein]); _doigt(3, f.call("frein"), false); _doigt(4, f.call("main"), true); for i in 5: await tick
	ok.append(["drift", v.frein_main]); _doigt(4, f.call("main"), false); var m: int = jeu.camera.mode; _doigt(5, f.call("vue"), true); _doigt(5, f.call("vue"), false); ok.append(["vue", jeu.camera.mode == (m + 1) % 3])
	_doigt(6, f.call("retour"), true); _doigt(6, f.call("retour"), false); for i in 3: await tick
	ok.append(["remise en route", v.vitesse_kmh() < 5 and v.sur_route]); _doigt(7, f.call("pause"), true); _doigt(7, f.call("pause"), false); ok.append(["pause", get_tree().paused])
	for q in 3: jeu.changer_qualite(); await attendre(2)
	for q in 3: jeu.changer_heure(); await attendre(2)
	h.basculer_menu(); ok.append(["reprise", not get_tree().paused]); _touche(KEY_W, true); _touche(KEY_A, true); for i in 60: await tick
	ok.append(["clavier", v.vitesse_kmh() > 20 and v.volant < -0.9]); _touche(KEY_W, false); _touche(KEY_A, false)
	ok.append(["bande fermée", not h.choix_ouvert()]); var pa: Vector2 = h._boutons().auto[0]; _doigt(8, pa, true); _doigt(8, pa, false); await attendre(3); ok.append(["bande ouverte au doigt", h.choix_ouvert()])
	var carte: Control = h._cartes["x90plus"]; h._defile.scroll_horizontal = int(carte.position.x) - 100; await attendre(3); var pc := carte.get_global_rect().get_center(); _doigt(9, pc, true); await attendre(2); _doigt(9, pc, false); await attendre(3)
	ok.append(["carte touchée", v.fiche.cle == "x90plus"]); ok.append(["volant ignoré sur la bande", h._doigts.is_empty()]); pc = (h._cartes["c#c8102e"] as Control).get_global_rect().get_center(); _doigt(9, pc, true); await attendre(2); _doigt(9, pc, false); await attendre(3); ok.append(["couleur touchée", v.teinte.is_equal_approx(Color("#c8102e"))])
	_touche(KEY_PAGEDOWN, true); _touche(KEY_PAGEDOWN, false); await attendre(2); ok.append(["page suivante", v.fiche.cle == "dashing"]); ok.append(["4 roues, 1 caisse", v._roues.size() == 4 and v._caisse.get_child_count() == 1]); await attendre(400); ok.append(["bande refermée seule", not h.choix_ouvert()])
	print("fenêtre ", get_window().size, " affichage ", h.size)
	for x in ok: print("ok  " if x[1] else "RATÉ ", x[0])
func _voitures() -> void:
	var duree := float(OS.get_cmdline_user_args()[5]) if OS.get_cmdline_user_args().size() > 5 else 22.0
	var v: Voiture = jeu.voiture; var q: Quartier = jeu.quartier; jeu.set_physics_process(false); var pas := get_tree().physics_frame
	for f: Dictionary in Voiture.fiches():
		v.changer(f.cle); v.placer(Transform3D(Basis(Vector3.UP, q.angle_depart), q.depart + Vector3.UP * 0.05)); v.gaz = 1; v.frein = false; v.volant = 0; var t := 0.0; var t100 := 0.0; var hors := 0; var bloque := 0; var vm := 0.0; await pas
		while t < duree:
			var p := Vector2(v.global_position.x, v.global_position.z); var m := 0; var best := INF
			for j in q.circuit.size(): var dd := p.distance_squared_to(q.circuit[j]); if dd < best: best = dd; m = j
			var cible: Vector2 = q.circuit[(m + 5 + int(v.vitesse_kmh() / 22)) % q.circuit.size()]; var l := v.to_local(Vector3(cible.x, 0, cible.y)); var an := atan2(l.x, -l.z); v.volant = clampf(an * 2.2, -1, 1); v.gaz = 1.0 if absf(an) < 0.35 else 0.3; v.frein = absf(an) > 0.6 and v.vitesse_kmh() > 70
			await pas; t += 1.0 / 60; vm = maxf(vm, v.vitesse_kmh()); hors += 0 if v.sur_route else 1; bloque += 1 if v.vitesse_kmh() < 3 and t > 2 else 0
			if t100 == 0 and v.vitesse_kmh() > 100: t100 = t
		var tr: Marker3D = q.get_node("Tremplins/Tremplin_0"); v.placer(Transform3D(tr.basis, tr.position + tr.basis.z * 90 + Vector3.UP * 0.05)); v.volant = 0; v.gaz = 1; v.frein = false; t = 0; var hm := 0.0
		while t < 5: await pas; t += 1.0 / 60; hm = maxf(hm, v.global_position.y)
		v.gaz = 0; v.placer(Transform3D(Basis(Vector3.UP, q.angle_depart), q.depart + Vector3.UP * 0.05)); for i in 60: await pas
		var r := 0.0
		for p: Node3D in v._roues: r = maxf(r, absf(p.position.y - v.rayon))
		print("%-17s 0-100 %.1f s, max %d, hors %d, bloqué %d, saut %.1f m, roues au sol à %.2f m (y %.3f, sol %s, moyeu %.3f, rayon %.3f)" % [f.nom, t100, vm, hors, bloque, hm, r, v.global_position.y, v.is_on_floor(), v._roues[0].get_meta("base").y, v.rayon])
