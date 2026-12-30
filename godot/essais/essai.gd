extends Node
## Essai automatique : pilote la voiture et prend des photos. Lancer : godot --path . -- essai <dossier> <scénario>
var jeu: Node3D
func _ready() -> void: _go()
# le dessin est coupé pendant l'attente, sauf les 5 dernières images : il faut --fixed-fps, et la fumée (particules) n'avance pas
func attendre(n: int) -> void:
	for i in n: RenderingServer.render_loop_enabled = i >= n - 5; await get_tree().process_frame
func photo(n: String) -> void:
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(OS.get_cmdline_user_args()[1] + "/" + n + ".png"); print("photo %s : %d objets, %d appels, %d k triangles" % [n, RenderingServer.get_rendering_info(0), RenderingServer.get_rendering_info(2), RenderingServer.get_rendering_info(1) / 1000])
func _go() -> void:
	var a := OS.get_cmdline_user_args(); await attendre(3); var s: String = a[2]; var v: Voiture = jeu.voiture
	if a.size() > 3: jeu.qualite = int(a[3]) + 1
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
		"modeles": # modeles <nom> <colonnes> <modèle,modèle…> [lacet] : planche de modèles du kit
			var l := a[7].split(","); var nc := int(a[6]); var im: Image; var tw := 400; var th := 270
			for i in l.size():
				var sv := SubViewport.new(); sv.size = Vector2i(tw, th); sv.own_world_3d = true; sv.msaa_3d = Viewport.MSAA_4X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color("#a9c4dc"); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("#b9c8da"); e.ambient_light_energy = 0.42; e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
				var we := WorldEnvironment.new(); we.environment = e; sv.add_child(we); var so := DirectionalLight3D.new(); so.rotation_degrees = Vector3(-42, 38, 0); so.light_energy = 0.62; so.shadow_enabled = true; so.directional_shadow_max_distance = 260; sv.add_child(so)
				var me := Matieres.maille(l[i]); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = me; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D.IDENTITY); mm.set_instance_color(0, Color.WHITE); mm.set_instance_custom_data(0, Color(0.86, 0.78, 0.6, 0.4)); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; sv.add_child(mi)
				var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(400, 400); pm.material = Matieres.couleur(Color("#9c8468")); g.mesh = pm; sv.add_child(g)
				var b := me.get_aabb(); var c := Camera3D.new(); c.fov = 30; var o := b.get_center(); var r := b.size.length() * 0.5; var la := deg_to_rad(float(a[8]) if a.size() > 8 else 28.0); sv.add_child(c); c.far = 900; add_child(sv); c.look_at_from_position(o + Vector3(sin(la), 0.32, cos(la)).normalized() * r * 3.1, o); await attendre(4); await RenderingServer.frame_post_draw
				var t := sv.get_texture().get_image(); t.convert(Image.FORMAT_RGB8); if im == null: im = Image.create(tw * nc, th * ceili(l.size() / float(nc)), false, Image.FORMAT_RGB8)
				im.blit_rect(t, Rect2i(0, 0, tw, th), Vector2i(i % nc * tw, i / nc * th)); sv.queue_free()
			im.save_png(a[1] + "/" + a[5] + ".png")
		"voitures": await _voitures()
		"menu": jeu.choisir(a[6], a[7] if a.size() > 7 else ""); jeu.hud.tactile = true; jeu.hud.ouvrir_choix(true); await attendre(8); await photo(a[5])
		"entrees": await _entrees()
		"lieu": # lieu <nom> <caméra x,y,z> <cible x,y,z> [images] : une photo n'importe où ; « joueur » pose la voiture sous la cible
			var c := a[6].split_floats(","); var q := a[7].split_floats(","); v.placer(jeu.quartier.retour(Vector3(q[0], 0, q[2]), Vector3(q[0] - c[0], 0, q[2] - c[2]))); jeu.camera.set_process(false); jeu.camera.fov = 58; jeu.camera.global_position = Vector3(c[0], c[1], c[2]); jeu.camera.look_at(Vector3(q[0], q[1], q[2])); await attendre(int(a[8]) if a.size() > 8 else 20); await photo(a[5])
		"suivi": # suivi <nom> <x,z> <cap en degrés> [voiture] : la vue du joueur
			var c := a[6].split_floats(","); v.placer(jeu.quartier.retour(Vector3(c[0], 0, c[1]), Vector3(-sin(deg_to_rad(float(a[7]))), 0, -cos(deg_to_rad(float(a[7])))))); if a.size() > 8: jeu.choisir(a[8])
			jeu.camera._pret = false; await attendre(26); await photo(a[5])
		"vie": await _vie()
		"remplir": # remplir <n> : coût du dessin seul (scène figée), image complète puis sans certaines parties
			var q: Quartier = jeu.quartier; var n := int(a[5])
			for lieu in [Vector2(-576, -985), Vector2(-517, -1784), Vector2(-300, -300)]:
				jeu.aller(lieu); await attendre(40); jeu.vie.set_process(false); jeu.set_process(false); jeu.hud.set_process(false); RenderingServer.render_loop_enabled = true; for i in 3: await get_tree().process_frame
				var t0 := Time.get_ticks_usec(); for i in n: await get_tree().process_frame
				print("remplir %s : %.0f ms par image" % [lieu, (Time.get_ticks_usec() - t0) / 1000.0 / n]); jeu.vie.set_process(true); jeu.set_process(true); jeu.hud.set_process(true)
		"poids_image": # ce que coûte chaque partie du dessin, au même endroit
			var q: Quartier = jeu.quartier; jeu.aller(Vector2(-576, -985)); await attendre(40); jeu.vie.set_process(false); jeu.set_process(false); jeu.hud.set_process(false); RenderingServer.render_loop_enabled = true
			var sol: Node3D = q.get_node("Sol"); var vp := get_viewport(); var pr: Array = q._noeuds_mm.values().filter(func(n: Node3D) -> bool: return n.visible)
			var l := {"tout": func(_o: bool) -> void: pass, "sans sol": func(o: bool) -> void: sol.visible = not o, "sol léger": func(o: bool) -> void: Matieres.richesse(not o), "sans modèles proches": func(o: bool) -> void: for n: Node3D in pr: n.visible = not o, "sans MSAA": func(o: bool) -> void: vp.msaa_3d = Viewport.MSAA_DISABLED if o else Viewport.MSAA_2X, "sans ombres": func(o: bool) -> void: jeu.soleil.shadow_enabled = not o, "sans lueur": func(o: bool) -> void: jeu.env.glow_enabled = not o, "sans vie": func(o: bool) -> void: jeu.vie.visible = not o, "sans voiture": func(o: bool) -> void: v.visible = not o, "ciel seul": func(o: bool) -> void: q.visible = not o; jeu.vie.visible = not o; v.visible = not o}
			for k: String in l:
				l[k].call(true); for i in 3: await get_tree().process_frame
				var t0 := Time.get_ticks_usec(); for i in 5: await get_tree().process_frame
				print("poids %s : %.0f ms" % [k, (Time.get_ticks_usec() - t0) / 5000.0]); l[k].call(false)
		"calcul": # temps de calcul par image, sans dessin, en roulant : tout, puis chaque partie arrêtée
			var q: Quartier = jeu.quartier; jeu.aller(Vector2(-576, -985)); v.gaz = 1.0; for i in 200: await get_tree().process_frame
			var l := {"tout": func(_o: bool) -> void: pass, "sans vie": func(o: bool) -> void: jeu.vie.set_process(not o); jeu.vie.set_physics_process(not o), "sans passants": func(o: bool) -> void: jeu.vie.nombre(28, 0 if o else 66), "sans affichage": func(o: bool) -> void: jeu.hud.set_process(not o), "sans voiture": func(o: bool) -> void: v.set_physics_process(not o), "sans caméra": func(o: bool) -> void: jeu.camera.set_process(not o), "sans jeu": func(o: bool) -> void: jeu.set_process(not o)}
			for tour in 2:
				for k: String in l:
					l[k].call(true); for i in 5: await get_tree().process_frame
					var t0 := Time.get_ticks_usec(); var pire := 0; var t1 := t0
					for i in 240: await get_tree().process_frame; var t2 := Time.get_ticks_usec(); pire = maxi(pire, t2 - t1); t1 = t2
					print("calcul %s : %.2f ms par image, pire %.1f" % [k, (Time.get_ticks_usec() - t0) / 240000.0, pire / 1000.0]); l[k].call(false); for i in 60: await get_tree().process_frame
		"postes": # postes : ce que coûte chaque partie, en dessins et en triangles, à trois endroits
			var q: Quartier = jeu.quartier; var g := {"voiture": [v], "hud": [jeu.hud], "près": q._noeuds_mm.values(), "repères et lointain": q.get_children().filter(func(n: Node) -> bool: return n is GeometryInstance3D and n.name != "Sol" and not q._noeuds_mm.values().has(n)), "vie": [jeu.vie], "sol": [q.get_node("Sol")]}
			var lire := func() -> Array: return [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000]
			for lieu in [Vector2(-576, -985), Vector2(200, 350), Vector2(-517, -1784)]:
				jeu.aller(lieu); await attendre(50); jeu.vie.set_process(false); jeu.set_process(false); await attendre(3); var t: Array = lire.call(); var m := "%s total %d dessins %d k" % [lieu, t[0], t[1]]
				for k: String in g:
					var vus: Array = g[k].filter(func(n: Node) -> bool: return n.visible)
					for n: Node in vus: n.visible = false
					await attendre(3); var u: Array = lire.call(); m += " | %s %d, %d k" % [k, t[0] - u[0], t[1] - u[1]]
					for n: Node in vus: n.visible = true
				jeu.soleil.shadow_enabled = false; await attendre(3); var u: Array = lire.call(); m += " | ombres %d, %d k" % [t[0] - u[0], t[1] - u[1]]; jeu.soleil.shadow_enabled = true; print(m); jeu.vie.set_process(true); jeu.set_process(true)
			var l := []; for n in v.find_children("*", "MeshInstance3D", true, false): if n.is_visible_in_tree(): l.append([n.name, n.mesh.get_surface_count()])
			print("pièces de la voiture ", l)
		"lieux": # « Y aller » et « Me guider » pour chaque lieu : sur la route, sans tomber, itinéraire trouvé
			var q: Quartier = jeu.quartier; var rate := []; var o := Vector2(q.depart.x, q.depart.z); var loin := 0.0; var t0 := Time.get_ticks_usec(); var trop := 0
			for l: Array in q.lieux:
				var p := Vector2(l[1], l[2]); jeu.aller(p); for _k in 15: await get_tree().physics_frame
				var g := v.global_position; var d := p.distance_to(Vector2(g.x, g.z)); loin = maxf(loin, d); trop += 1 if d > 60 else 0
				var it := q.itineraire(o, p); var saut := 0.0; for i in it.size() - 1: saut = maxf(saut, it[i].distance_to(it[i + 1]))
				if not q.sur_route(g) or g.y < -0.2 or it.size() < 2 and o.distance_to(p) > 60 or saut > 60: rate.append([l[0], roundi(d), it.size(), roundi(saut), snappedf(g.y, 0.1)])
			print("lieux %d, ratés %d %s, plus loin %.0f m, à plus de 60 m : %d, %.1f ms par lieu" % [q.lieux.size(), rate.size(), rate.slice(0, 8), loin, trop, (Time.get_ticks_usec() - t0) / 1000.0 / q.lieux.size()])
		"carte": # carte <nom> [zoom] [genre] [lieu] : la grande carte
			await attendre(6); jeu.hud.carte.ouvrir(); var c: Carte = jeu.hud.carte; c._genre = a[7] if a.size() > 7 and a[7] != "-" else ""
			if a.size() > 8: for l: Array in jeu.quartier.lieux: if a[8].replace("_", " ") in l[0]: jeu.guider(Vector2(l[1], l[2]), l[0]); c._pos = Vector2(l[1], l[2]) - jeu.quartier.origine; c._zoom = float(a[6]); c._cadrer(); c._toucher(c.size / 2); break
			process_mode = PROCESS_MODE_ALWAYS; c._zoom = float(a[6]) if a.size() > 6 else c._zoom; c._cadrer(); c.queue_redraw(); await attendre(8); await photo(a[5])
		"cherche": # cherche <nom> <texte> [montrer] : la recherche de la carte
			await attendre(6); jeu.hud.carte.ouvrir(); var c: Carte = jeu.hud.carte; jeu.favoris = ["Cathédrale du Sacré-Cœur", "Colombe de la Paix", "Aéroport de Lomé-Tokoin"]; process_mode = PROCESS_MODE_ALWAYS; await attendre(3); c._cherche.text = a[6]; c._proposer(a[6])
			if a.size() > 7: c.montrer(c._trouves[0])
			await attendre(8); await photo(a[5])
		"doigts": # doigts <nom> [menu] : les touches de l'écran tactile
			jeu.hud.tactile = true; jeu.grands = true; await attendre(6); jeu.hud._doigts = {0: ["volant", Vector2(170, 560), Vector2(215, 556)]}
			if a.size() > 6: process_mode = PROCESS_MODE_ALWAYS; jeu.hud.basculer_menu()
			await attendre(8); await photo(a[5])
		"orbite": # orbite <nom> <x,z> <cap> <lacet> <pente> [heure] : la voiture vue de côté
			var c := a[6].split_floats(","); v.placer(jeu.quartier.retour(Vector3(c[0], 0, c[1]), Vector3(-sin(deg_to_rad(float(a[7]))), 0, -cos(deg_to_rad(float(a[7])))))); jeu.quartier.suivre(v.global_position, true); jeu.camera._pret = false; await attendre(20); jeu.camera.tenu = true; jeu.camera.tourner(Vector2(deg_to_rad(float(a[8])), deg_to_rad(float(a[9])))); await attendre(4); await photo(a[5])
		"poids": # faces affichées par modèle au départ
			var l := []
			for m: String in jeu.quartier._paquets:
				var n := 0; var me: Mesh = jeu.quartier._paquets[m].mesh; for i in me.get_surface_count(): n += me.surface_get_array_index_len(i) / 3
				l.append([n * jeu.quartier._paquets[m].visible_instance_count / 1000, m, n, jeu.quartier._paquets[m].visible_instance_count])
			l.sort(); l.reverse(); print(l.slice(0, 22)); var tot := 0; for x in l: tot += x[0]
			print("total k ", tot)
		"recul": # marche arrière : la caméra passe devant
			var c := a[6].split_floats(","); v.placer(jeu.quartier.retour(Vector3(c[0], 0, c[1]), Vector3(-1, 0, 0))); jeu.quartier.suivre(v.global_position, true); jeu.set_physics_process(false); v.frein = true; await attendre(70); await photo(a[5]); print("recul ", jeu.camera.recul, " vitesse ", v.vitesse_kmh())
		"gens": # gens <nom> <proche 0/1> : tous les passants alignés
			var co := Corps.tous(); var i := 0; jeu.vie.nombre(0, 0); var o := v.global_position; var dr := v.global_basis.x; var av := -v.global_basis.z; v.visible = false
			for m: String in co:
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = co[m][int(a[6])]; mm.instance_count = 1; var ps: Array = [[Corps.anim.marche[0] + 3], [Corps.anim.repos[0]], [Corps.anim.marche[0] + 8], [Corps.anim.repos[0] + 4], [Corps.anim.course[0] + 4], [Corps.anim.fache[0]], [Corps.anim.repos[0]]]
				var l: float = ps[i][0] if a.size() < 8 else float(a[7]); mm.set_instance_transform(0, Transform3D(Basis(Vector3.UP, v.rotation.y + (PI + 0.35 if a.size() < 9 else deg_to_rad(float(a[8])))), o + dr * (i - 3) * 0.85 + av * 1.0)); mm.set_instance_color(0, Color.WHITE); mm.set_instance_custom_data(0, Color(l, l, 0.13 + i * 0.137, 2.0 + i)); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; jeu.add_child(mi); i += 1
			jeu.camera.set_process(false); jeu.camera.fov = 34; jeu.camera.global_position = o - av * 4.6 + Vector3.UP * 1.35; jeu.camera.look_at(o + av * 1.0 + Vector3.UP * 0.92); await attendre(8); await photo(a[5])
		"tetes": # tetes <nom> : gros plan sur trois visages
			var cp := Corps.tous(); var k := 0; jeu.vie.nombre(0, 0); var o := v.global_position; v.visible = false
			for m: String in ["homme", "femme", "tresses"]:
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = cp[m][0]; mm.instance_count = 1; var h: float = cp[m][2]
				mm.set_instance_transform(0, Transform3D(Basis(Vector3.UP, -0.35 + k * 0.45), o + Vector3((k - 1) * 0.55, 1.7 - h, 0))); mm.set_instance_color(0, Color.WHITE); var l: float = Corps.anim.repos[0]; mm.set_instance_custom_data(0, Color(l, l, 0.13 + k * 0.237, 4.0 + k)); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; jeu.add_child(mi); k += 1
			jeu.camera.set_process(false); jeu.camera.fov = 24; jeu.camera.global_position = o + Vector3(0, 1.6, -2.4); jeu.camera.look_at(o + Vector3(0, 1.5, 0)); await attendre(8); await photo(a[5])
		"temps": # temps <nom> <x,z> <cap> <pluie 0..1> [heure du cycle] [mode de vue] : météo et heure
			var c := a[6].split_floats(","); v.placer(jeu.quartier.retour(Vector3(c[0], 0, c[1]), Vector3(-sin(deg_to_rad(float(a[7]))), 0, -cos(deg_to_rad(float(a[7]))))));
			if a.size() > 9: jeu.heure = "Cycle"; jeu.horloge = float(a[9])
			if a.size() > 10: jeu.camera.mode = int(a[10]); v.voir_dedans(jeu.camera.mode == 3)
			jeu.meteo.mode = "Pluie" if float(a[8]) > 0 else "Beau temps"; jeu.meteo.fixer(float(a[8])); jeu.camera._pret = false; await attendre(26); await photo(a[5])
		"abime": # abime <nom> <voiture> : la carrosserie après des chocs, clignotants allumés
			jeu.choisir(a[6]); await attendre(3); for q: Vector3 in [Vector3(-0.8, 0.7, -2.2), Vector3(0.95, 0.8, -1.2), Vector3(0.9, 0.75, 1.1)]: v.touche(20.0, v.to_global(q))
			v.clignoter(2); jeu.camera._zoom = 0.72; jeu.camera.tourner(Vector2(float(a[7]), -0.02)); jeu.camera.tenu = true; await attendre(20); v._cligno_t = 0.05; await attendre(2); await photo(a[5])
		"mission": # mission <nom> <étape 0..2> : panneau, rendez-vous, course
			await attendre(6); jeu.missions.argent = 12450; jeu.missions.faites = 7; if a[6] == "0": v.degats = 0.3; jeu.hud.ouvrir_missions(true)
			else:
				jeu.missions.proposer(); var o: Dictionary = jeu.missions.offres[0]; jeu.missions.accepter(o); var bz: Vector3 = jeu.missions._balise.position; v.placer(jeu.quartier.retour(Vector3(bz.x, 0, bz.z), Vector3.FORWARD)); v.global_position += v.global_basis.z * (16.0 if a[6] == "1" else 0.0); jeu.camera._pret = false
				if a[6] == "2": await attendre(50)
			await attendre(30); await photo(a[5])
		"percute": # percute <nom> <vitesse> <images après> : un passant devant la voiture
			var vie: Vie = jeu.vie; vie.nombre(0, 4); await attendre(6); jeu.set_physics_process(false); var av := -v.global_basis.z; var g: Vie.Passant = vie._gens[0]; var o := v.global_position + av * 9.0; g.ancre = true; g.etat = 0; g.pos = Vector2(o.x, o.z); g.ecart = Vector2.ZERO; g.alerte = 0; v.velocity = av * float(a[6]); v.gaz = 0.6
			var k := 0; while g.etat == 0 and k < 120: g.pos = Vector2(o.x, o.z); g.ecart = Vector2.ZERO; await get_tree().physics_frame; k += 1
			print("percuté après %d images, état %d, vitesse %.0f km/h" % [k, g.etat, v.vitesse_kmh()]); v.gaz = 0; jeu.camera.set_process(false)
			for z in int(a[7]): await get_tree().physics_frame; v.frein = v.vitesse_kmh() > 3; if z % 30 == 0: print("  %.1f s : état %d, hauteur %.2f" % [z / 60.0, g.etat, g.y])
			var pg := Vector3(g.pos.x, 0.8, g.pos.y); jeu.camera.fov = 45; jeu.camera.global_position = pg - av * 2.0 + v.global_basis.x * 4.2 + Vector3.UP * 1.0; jeu.camera.look_at(pg); await attendre(3); await photo(a[5])
		"mesure": # mesure <images> : temps moyen d'une image, dessin et calcul, à trois endroits de la ville
			for lieu in [Vector4(-293, 160, 90, 0), Vector4(60, 9, 90, 0), Vector4(-395, 539, 90, 0)]:
				v.placer(jeu.quartier.retour(Vector3(lieu.x, 0, lieu.y), Vector3(-1, 0, 0))); jeu.camera._pret = false; await attendre(12); var t0 := Time.get_ticks_usec(); var cpu := 0.0; var nb := int(a[6])
				for i in nb: await get_tree().process_frame; cpu += Performance.get_monitor(Performance.TIME_PROCESS) + Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)
				print("mesure %s : %.1f ms par image, scripts %.2f ms, %d appels, %d k triangles" % [lieu, (Time.get_ticks_usec() - t0) / 1000.0 / nb, cpu * 1000 / nb, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
	get_tree().quit()
func _physique() -> void:
	if OS.get_cmdline_user_args().size() > 6: jeu.voiture.regler(OS.get_cmdline_user_args()[6]); jeu.vie.nombre(0, 0)
	print("conduite ", jeu.voiture.conduite)
	var v: Voiture = jeu.voiture; var q: Quartier = jeu.quartier; jeu.set_physics_process(false); var pas := get_tree().physics_frame; var t := 0.0; var res := []
	v.gaz = 1; var i := 0; var t100 := 0.0; var y0 := v.rotation.y; var vm := 0.0
	while t < 5: await pas; t += 1.0 / 60; vm = maxf(vm, v.vitesse_kmh()); if t100 == 0 and v.vitesse_kmh() > 100: t100 = t
	res.append("0-100 %.1fs, vmax5s %d" % [t100, vm]); v.gaz = 0; v.frein = true; t = 0
	while v.vitesse_kmh() > 5 and t < 8: await pas; t += 1.0 / 60
	res.append("freinage %.1fs" % t); v.frein = false
	# suivre le circuit tout seul
	v.placer(Transform3D(Basis(Vector3.UP, q.angle_depart), q.depart + Vector3.UP * 0.05)); t = 0; var d0 := v.distance; var hors := 0; var n := 0; var bloque := 0; var ymin := 9.0; var ymax := -9.0; var chocs := [0]; v.choc.connect(func(_f: float) -> void: chocs[0] += 1)
	var rang := -1; var attente := 0
	while t < 150 and v.distance - d0 < q.longueur * 1.02:
		rang = _piloter(rang); if v.vitesse_kmh() < 3 and t > 2:
			attente += 1
			if attente == 60: print("coincé en ", v.global_position.round(), " rang ", rang)
		else: attente = 0
		if attente > 150: attente = 0; jeu.remettre()
		await pas; t += 1.0 / 60; n += 1; hors += 0 if v.sur_route else 1; bloque += 1 if v.vitesse_kmh() < 3 and t > 2 else 0; ymin = minf(ymin, v.global_position.y); ymax = maxf(ymax, v.global_position.y)
	res.append("tour %.1fs sur %d m, hors route %d%%, bloqué %d, chocs %d, y %.2f/%.2f" % [t, q.longueur, 100 * hors / n, bloque, chocs[0], ymin, ymax])
	# foncer dans un mur puis en sortir
	v.placer(Transform3D(Basis(Vector3.UP, 0.4), v.global_position * Vector3(1, 0, 1) + Vector3.UP * 0.05)); t = 0; v.gaz = 1; v.nitro_on = true
	while t < 6: await pas; t += 1.0 / 60; v.volant = sin(t * 2.0)
	var b := q.origine; var h := b + Vector2(q.taille) * q.resolution; var g := v.global_position; res.append("dans les limites %s, sol %.2f" % [g.x > b.x and g.x < h.x and g.z > b.y and g.z < h.y, g.y]); jeu.remettre(); await pas; await pas; res.append("retour sur la route %s" % v.sur_route)
	print("\n".join(res))
func _doigt(i: int, p: Vector2, on: bool) -> void: var e := InputEventScreenTouch.new(); e.index = i; e.position = get_viewport().get_final_transform() * p; e.pressed = on; Input.parse_input_event(e); Input.flush_buffered_events()
func _touche(k: Key, on: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = on; Input.parse_input_event(e); Input.flush_buffered_events()
func _clic(b: MouseButton, p: Vector2, on: bool, double := false) -> void: var e := InputEventMouseButton.new(); e.button_index = b; e.position = get_viewport().get_final_transform() * p; e.pressed = on; e.double_click = double; Input.parse_input_event(e); Input.flush_buffered_events()
func _glisse(p: Vector2, d: Vector2) -> void: var e := InputEventMouseMotion.new(); e.position = get_viewport().get_final_transform() * p; e.relative = get_viewport().get_final_transform().basis_xform(d); Input.parse_input_event(e); Input.flush_buffered_events()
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
	ok.append(["drift", v.frein_main]); _doigt(4, f.call("main"), false); var m: int = jeu.camera.mode; _doigt(5, f.call("vue"), true); _doigt(5, f.call("vue"), false); ok.append(["vue", jeu.camera.mode == (m + 1) % 4])
	_doigt(6, f.call("retour"), true); _doigt(6, f.call("retour"), false); for i in 3: await tick
	ok.append(["remise en route", v.vitesse_kmh() < 5 and v.sur_route]); _doigt(7, f.call("pause"), true); _doigt(7, f.call("pause"), false); ok.append(["pause", get_tree().paused])
	for q in 4: jeu.changer_qualite(); await attendre(2)
	for q in 3: jeu.changer_heure(); await attendre(2)
	h.basculer_menu(); ok.append(["reprise", not get_tree().paused]); _touche(KEY_W, true); _touche(KEY_A, true); for i in 60: await tick
	ok.append(["clavier", v.vitesse_kmh() > 20 and v.volant < -0.9]); _touche(KEY_W, false); _touche(KEY_A, false)
	ok.append(["bande fermée", not h.choix_ouvert()]); var pa: Vector2 = h._boutons().auto[0]; _doigt(8, pa, true); _doigt(8, pa, false); await attendre(3); ok.append(["bande ouverte au doigt", h.choix_ouvert()])
	var carte: Control = h._cartes["x90plus"]; h._defile.scroll_horizontal = int(carte.position.x) - 100; await attendre(3); var pc := carte.get_global_rect().get_center(); _doigt(9, pc, true); await attendre(2); _doigt(9, pc, false); await attendre(3)
	ok.append(["carte touchée", v.fiche.cle == "x90plus"]); ok.append(["volant ignoré sur la bande", h._doigts.is_empty()]); pc = (h._cartes["c#c8102e"] as Control).get_global_rect().get_center(); _doigt(9, pc, true); await attendre(2); _doigt(9, pc, false); await attendre(3); ok.append(["couleur touchée", v.teinte.is_equal_approx(Color("#c8102e"))])
	_touche(KEY_PAGEDOWN, true); _touche(KEY_PAGEDOWN, false); await attendre(2); ok.append(["page suivante", v.fiche.cle == "dashing"]); ok.append(["4 roues, 1 caisse", v._roues.size() == 4 and v._caisse.get_child_count() == 3]); await attendre(400); ok.append(["bande refermée seule", not h.choix_ouvert()])
	# vue : le curseur seul ne tourne rien ; clic droit maintenu, double clic et doigt tournent
	h.tactile = false; var cam: Node3D = jeu.camera; var c := Vector2(700, 300); cam.recentrer(); _glisse(c, Vector2(90, 0)); ok.append(["curseur seul : la vue ne bouge pas", cam._lacet == 0.0])
	_clic(MOUSE_BUTTON_LEFT, c, true); _glisse(c, Vector2(90, 0)); _clic(MOUSE_BUTTON_LEFT, c, false); ok.append(["clic simple : la vue ne bouge pas", cam._lacet == 0.0])
	_clic(MOUSE_BUTTON_RIGHT, c, true); var tot := 0.0; var av: float = cam._lacet; for i in 20: _glisse(c, Vector2(60, 0)); tot += absf(wrapf(cam._lacet - av, -PI, PI)); av = cam._lacet
	ok.append(["clic droit maintenu : tour complet", tot > TAU and cam.tenu]); _clic(MOUSE_BUTTON_RIGHT, c, false); av = cam._lacet; _glisse(c, Vector2(90, 0)); ok.append(["clic droit relâché", cam._lacet == av and not cam.tenu])
	_clic(MOUSE_BUTTON_LEFT, c, true, true); _clic(MOUSE_BUTTON_LEFT, c, false); _glisse(c, Vector2(90, 0)); ok.append(["double clic : vue libre", cam._lacet != av and cam.tenu]); _clic(MOUSE_BUTTON_LEFT, c, true); _clic(MOUSE_BUTTON_LEFT, c, false); av = cam._lacet; _glisse(c, Vector2(90, 0)); ok.append(["clic suivant : fin de la vue libre", cam._lacet == av])
	_clic(MOUSE_BUTTON_LEFT, c, true, true); _glisse(c, Vector2(90, 0)); _clic(MOUSE_BUTTON_LEFT, c, false); ok.append(["double clic maintenu puis relâché", cam._lacet != av and not cam.tenu])
	h.tactile = true; _doigt(3, Vector2(700, 250), true); av = cam._lacet; var g2 := InputEventScreenDrag.new(); g2.index = 3; g2.position = get_viewport().get_final_transform() * Vector2(850, 250); g2.relative = Vector2(150, 0); Input.parse_input_event(g2); Input.flush_buffered_events(); ok.append(["doigt : tourne autour de la voiture", cam._lacet != av]); _doigt(3, Vector2(850, 250), false); ok.append(["doigt levé", not cam.tenu])
	_touche(KEY_M, true); _touche(KEY_M, false); await attendre(2); ok.append(["M ouvre la carte", h.carte.visible and get_viewport().disable_3d])
	var ca: Carte = h.carte; var fav: Array = jeu.favoris.duplicate(); ca._cherche.grab_focus(); ca._cherche.text = "cathedrale"; ca._proposer("cathedrale"); await attendre(2); ok.append(["recherche sans accent", ca._trouves.size() > 0 and "Cathédrale" in jeu.quartier.lieux[ca._trouves[0]][0] and ca._liste.visible])
	_touche(KEY_M, true); _touche(KEY_M, false); await attendre(2); ok.append(["M dans la recherche ne ferme pas la carte", ca.visible]); ca._proposer("zzzz"); ok.append(["recherche sans résultat", ca._trouves.is_empty() and ca._liste.visible]); ca._proposer("colombe"); var ic: int = ca._trouves[0]; ca.montrer(ic); await attendre(2); ok.append(["lieu montré", ca._choisi == ic and ca._bas.visible and not ca._liste.visible])
	jeu.favoris.clear(); ca._favori(); ok.append(["favori ajouté", jeu.favoris.size() == 1]); ca.choisir_genre("favori"); await attendre(3); ok.append(["seul le favori est affiché", ca._groupes.size() == 1]); ca.montrer(ic); ca._favori(); ok.append(["favori retiré", jeu.favoris.is_empty()]); jeu.favoris = fav; jeu.sauver(); ca.choisir_genre("")
	ca.fermer(); await attendre(2); jeu.gaz_auto = true; h.tactile = true; h._parti = false; ok.append(["accélération seule : attend le premier appui", h.commandes().gaz == 0.0]); _doigt(0, h._boutons().gaz[0], true); h.commandes(); _doigt(0, h._boutons().gaz[0], false); ok.append(["accélération seule", h.commandes().gaz > 0.5]); _doigt(0, h._boutons().frein[0], true); ok.append(["le frein coupe l'accélération seule", h.commandes().gaz == 0.0 and h.commandes().frein]); _doigt(0, h._boutons().frein[0], false); jeu.gaz_auto = false; h._parti = false; jeu.sauver(); ca.ouvrir(); await attendre(2)
	var pts: int = h.carte._groupes.size(); h.carte._zoom = 0.01; h.carte._cadrer(); h.carte.queue_redraw(); await attendre(3); ok.append(["points filtrés : %d repères au départ, %d de loin, sur %d lieux" % [pts, h.carte._groupes.size(), jeu.quartier.lieux.size()], pts < 60 and h.carte._groupes.size() < 90])
	_touche(KEY_M, true); _touche(KEY_M, false); await attendre(2); ok.append(["M ferme la carte", not h.carte.visible and not get_viewport().disable_3d and not get_tree().paused])
	for i in 5: jeu.changer_definition(); await attendre(1); print("définition ", jeu.nom_definition(), " : ", jeu.nom_image())
	# nouveautés 0.8 : course complète, clignotants, vue au volant, dégâts, pluie, cycle du jour, radio
	h.tactile = false; var mi: Missions = jeu.missions; mi.argent = 0; mi.faites = 0; var pm: Vector2 = h._boutons().mission[0]; _clic(MOUSE_BUTTON_LEFT, pm, true); _clic(MOUSE_BUTTON_LEFT, pm, false); await attendre(3); ok.append(["le bouton ouvre les courses", h.missions_ouvertes() and mi.offres.size() == 3])
	(h._bureau_v.get_child(1) as Button).pressed.emit(); await attendre(2); ok.append(["course acceptée, itinéraire tracé", mi.etape == 1 and jeu.trajet.size() > 1 and not h.missions_ouvertes() and mi._corps.visible])
	for et in [1, 2]:
		var bp := mi._balise.position; v.placer(Transform3D(v.global_basis, Vector3(bp.x, 0.05, bp.z))); for i in 60: await tick
		ok.append(["étape %d : arrêt dans la lumière" % et, mi.etape == (2 if et == 1 else 0) and v.sur_route])
	ok.append(["payé : " + Missions.prix(mi.argent), mi.argent > 300 and mi.faites == 1 and jeu.but_nom == "" and not mi._balise.visible]); mi.proposer(); mi.accepter(mi.offres[1]); jeu.aller(Vector2(-300, -300)); ok.append(["« Y aller » annule la course", mi.etape == 0])
	_touche(KEY_Q, true); _touche(KEY_Q, false); await attendre(4); ok.append(["clignotant gauche", v.feux_oranges == -1 and v.allume]); _touche(KEY_H, true); _touche(KEY_H, false); await attendre(4); ok.append(["feux de détresse", v.feux_oranges == 2]); _touche(KEY_H, true); _touche(KEY_H, false)
	while jeu.camera.mode != 3: jeu.camera.suivante()
	await attendre(4); ok.append(["vue au volant", v.dedans and v._direction != null and jeu.camera.global_position.distance_to(v.global_position) < 2.0]); jeu.choisir("s05"); await attendre(3); ok.append(["changer de voiture au volant", v._direction != null and v._caisse.get_child_count() == 4]); jeu.camera.suivante(); await attendre(3); ok.append(["retour derrière", not v.dedans and v._direction == null and v._caisse.get_child_count() == 3])
	jeu.casse = true; v.casse = true; for i in 9: v.touche(18.0, v.to_global(Vector3(0.9, 0.7, -2.2 + i * 0.6)))
	ok.append(["carrosserie abîmée", v.degats > 0.5 and v._bosses.size() == 6]); mi.argent = 900; jeu.reparer(); ok.append(["réparée pour 500 F", v.degats == 0.0 and mi.argent == 400]); mi.argent = 0; mi.faites = 0
	var mt: Meteo = jeu.meteo; mt.fixer(0.0); mt.mode = "Pluie"; for i in 1500: mt.suivre(1.0 / 30.0)
	ok.append(["la pluie arrive, le sol se mouille", mt.pluie == 1.0 and v.mouille == 1.0 and mt._gouttes.visible]); mt.mode = "Beau temps"; for i in 3600: mt.suivre(1.0 / 30.0)
	ok.append(["le beau temps revient", mt.pluie == 0.0 and mt.mouille == 0.0 and not mt._gouttes.visible]); mt.mode = "Averses"; jeu.heure = "Cycle"; var saut := 0.0; var fo := -1.0; var midi := 0.0
	for i in 1440:
		jeu.horloge = i / 60.0; jeu.eclairer(); if fo >= 0: saut = maxf(saut, absf(jeu.soleil.light_energy - fo))
		fo = jeu.soleil.light_energy; midi = fo if i == 720 else midi
	ok.append(["un jour entier sans saut de lumière (%.3f par minute)" % saut, saut < 0.08 and midi > 1.4]); jeu.heure = "Jour"; jeu.appliquer()
	for i in 4: _touche(KEY_O, true); _touche(KEY_O, false); await attendre(1)
	ok.append(["quatre stations de radio", jeu.ambiance.station == 0]); jeu.sauver()
	print("fenêtre ", get_window().size, " affichage ", h.size)
	for x in ok: print("ok  " if x[1] else "RATÉ ", x[0])
func _voitures() -> void:
	var duree := float(OS.get_cmdline_user_args()[5]) if OS.get_cmdline_user_args().size() > 5 else 22.0
	var v: Voiture = jeu.voiture; var q: Quartier = jeu.quartier; jeu.set_physics_process(false); var pas := get_tree().physics_frame
	for f: Dictionary in Voiture.fiches():
		v.changer(f.cle); v.placer(Transform3D(Basis(Vector3.UP, q.angle_depart), q.depart + Vector3.UP * 0.05)); v.gaz = 1; v.frein = false; v.volant = 0; var t := 0.0; var t100 := 0.0; var hors := 0; var bloque := 0; var vm := 0.0; var rang := -1; await pas
		while t < duree:
			rang = _piloter(rang); await pas; t += 1.0 / 60; vm = maxf(vm, v.vitesse_kmh()); hors += 0 if v.sur_route else 1; bloque += 1 if v.vitesse_kmh() < 3 and t > 2 else 0
			if bloque == 40:
				bloque += 1; print(f.nom, " coincé en ", v.global_position.snapped(Vector3.ONE * 0.1), " cap ", roundi(rad_to_deg(v.rotation.y)), " gaz ", v.gaz, " frein ", v.frein, " volant ", snappedf(v.volant, 0.1), " rang ", rang)
				for h in v.get_slide_collision_count(): var kc := v.get_slide_collision(h); print("   contre ", kc.get_collider(), " ", kc.get_position().snapped(Vector3.ONE * 0.1), " normale ", kc.get_normal().snapped(Vector3.ONE * 0.1))
			if t100 == 0 and v.vitesse_kmh() > 100: t100 = t
		v.gaz = 0; v.volant = 0; v.frein = false; v.placer(Transform3D(Basis(Vector3.UP, q.angle_depart), q.depart + Vector3.UP * 0.05)); for i in 60: await pas
		var r := 0.0
		for p: Node3D in v._roues: r = maxf(r, absf(p.position.y - v.rayon))
		print("%-17s 0-100 %.1f s, max %d, hors %d, bloqué %d, roues au sol à %.2f m (y %.3f, sol %s)" % [f.nom, t100, vm, hors, bloque, r, v.global_position.y, v.is_on_floor()])

func _vie() -> void: # une minute de ville : personne n'est percuté, rien ne se bloque
	var v: Voiture = jeu.voiture; var q: Quartier = jeu.quartier; var vie: Vie = jeu.vie; jeu.set_physics_process(false); var pas := get_tree().physics_frame; var t := 0.0; var croix := 0; var hors := 0; var n := 0; var immobile := 0; var ecr := 0
	for i in 60: await pas
	print("véhicules %d, passants %d" % [vie._autos.size(), vie._gens.size()])
	var rang := -1
	while t < 60:
		rang = _piloter(rang)
		await pas; t += 1.0 / 60; n += 1; if v.vitesse_kmh() < 2 and t > 3 and int(t * 60) % 120 == 0: jeu.remettre()
		ecr = vie.renverses
		if int(t * 60) % 30 == 0:
			for a in vie._autos:
				if q.lire(Vector3(a.pos.x, 0, a.pos.y)).x > 0.5: hors += 1
				if a.v < 0.3: immobile += 1
				for b in vie._autos: if a != b and a.pos.distance_to(b.pos) < 1.6: croix += 1; if "detail" in OS.get_cmdline_user_args(): print("  %.1f %s %s v %.1f force %.1f arret %.1f dir %s / %s %s v %.1f force %.1f dir %s fin %d,%d" % [t, a.modele, a.pos.round(), a.v, a.force, a.arret, a.dir.snapped(Vector2(0.1,0.1)), b.modele, b.pos.round(), b.v, b.force, b.dir.snapped(Vector2(0.1,0.1)), a.fin, b.fin])
	print("1 min : passants touchés %d, véhicules hors route %d, à l'arrêt %.0f %%, superposés %d, objets renversés %d, joueur %.0f m" % [ecr, hors, 100.0 * immobile / (120.0 * vie._autos.size()), croix / 2, vie._chutes.size(), v.distance])

func _piloter(rang: int) -> int: # conducteur d'essai : vise un peu devant et ralentit avant les virages
	var v: Voiture = jeu.voiture; var c: PackedVector2Array = jeu.quartier.circuit; var p := Vector2(v.global_position.x, v.global_position.z); var n := c.size(); var m := maxi(rang, 0); var best := INF
	var nb: int = n if rang < 0 else 40
	for j in nb:
		var h: int = (maxi(rang, 0) + j) % n; var dd := p.distance_squared_to(c[h])
		if dd < best: best = dd; m = h
	var vis := v.vitesse_kmh(); var but := 110.0; var parcours := 0.0; var i := m
	while parcours < 12 + vis * 0.55:
		var a := c[i]; var b := c[(i + 1) % n]; var d := c[(i + 2) % n]; parcours += a.distance_to(b); i = (i + 1) % n
		if a != b and b != d: but = minf(but, maxf(24, 110 - 95 * absf((b - a).angle_to(d - b))))
	var loin := 0.0; i = m
	while loin < 7 + vis * 0.14: loin += c[i].distance_to(c[(i + 1) % n]); i = (i + 1) % n
	var l := v.to_local(Vector3(c[i].x, 0, c[i].y)); var an := atan2(l.x, -l.z); v.volant = clampf(an * 2.4, -1, 1); v.gaz = 1.0 if vis < but else 0.0; v.frein = vis > but + 12; return m
