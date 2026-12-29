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
		"entrees": await _entrees()
		"saut":
			var tr: Marker3D = jeu.quartier.get_node("Tremplins/Tremplin_0"); jeu.set_physics_process(false); v.placer(Transform3D(tr.basis, tr.position + tr.basis.z * 90 + Vector3.UP * 0.05)); v.gaz = 1
			for i in 240:
				await get_tree().physics_frame
				if v.global_position.y > 0.1: print("%d y %.2f vy %.2f reel %.2f montee %.2f sol %s n %.3f v %d" % [i, v.global_position.y, v.velocity.y, v.get_real_velocity().y, v._montee, v.is_on_floor(), v.get_floor_normal().y, v.vitesse_kmh()])
		"vue": # vue x y z cap | caméra locale
			var q: Quartier = jeu.quartier; var r: Array = q.rues[int(a[6])]; var t := float(a[7]); var x := Vector2(r[0], r[1]).lerp(Vector2(r[2], r[3]), t); var d := (Vector2(r[2], r[3]) - Vector2(r[0], r[1])).normalized(); v.placer(Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.y)), Vector3(x.x, 0.05, x.y) + Vector3(-d.y, 0, d.x) * 3))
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
	print("fenêtre ", get_window().size, " affichage ", h.size)
	for x in ok: print("ok  " if x[1] else "RATÉ ", x[0])
