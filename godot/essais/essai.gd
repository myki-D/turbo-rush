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
	var a := OS.get_cmdline_user_args(); jeu.hud.telephone.muet = true; await attendre(3); var s: String = a[2]; var v: Voiture = jeu.voiture
	if a.size() > 3: jeu.qualite = int(a[3]) + 1 if not OS.get_environment("NIV") else 0
	if a.size() > 4: jeu.heure = a[4]
	jeu.appliquer(); if OS.get_environment("NIV"): jeu.niveau = int(OS.get_environment("NIV")); jeu.reglage()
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
				if FileAccess.file_exists(a[1] + "/" + f.cle + ".png"): continue # effacer une image pour la refaire
				var sv := SubViewport.new(); sv.size = Vector2i(384, 216); sv.own_world_3d = true; sv.transparent_bg = true; sv.msaa_3d = Viewport.MSAA_4X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
				var e := Environment.new(); e.background_mode = Environment.BG_SKY; e.sky = Sky.new(); var ps := ProceduralSkyMaterial.new(); ps.sky_top_color = Color("#dfe6ee"); ps.sky_horizon_color = Color("#ffffff"); ps.ground_bottom_color = Color("#55585e"); ps.ground_horizon_color = Color("#9a9ea6"); e.sky.sky_material = ps; e.background_mode = Environment.BG_COLOR; e.background_color = Color(0, 0, 0, 0); e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
				var we := WorldEnvironment.new(); we.environment = e; sv.add_child(we); var l := DirectionalLight3D.new(); l.rotation_degrees = Vector3(-42, -150, 0); l.light_energy = 1.3; sv.add_child(l)
				var o := Voiture.new(); o.set_physics_process(false); sv.add_child(o); add_child(sv); o.set_physics_process(false); o.changer(f.cle); o._peinture.set_shader_parameter("paillettes", 0.0); var c := Camera3D.new(); c.fov = 11.5; c.position = Vector3(-7.6, 2.5, -10.2); sv.add_child(c); c.look_at_from_position(c.position * maxf(1.0, float(f.boite[4]) * 0.42), Vector3(0, float(f.boite[5]) * (0.43 if not f.has("penche") else 0.72), 0)); await attendre(6); await RenderingServer.frame_post_draw
				sv.get_texture().get_image().save_png(a[1] + "/" + f.cle + ".png"); print("vignette ", f.cle); sv.queue_free()
			for i in Jantes.STYLES.size():
				if FileAccess.file_exists(a[1] + "/jante_%d.png" % i): continue
				var sv := SubViewport.new(); sv.size = Vector2i(192, 192); sv.own_world_3d = true; sv.transparent_bg = true; sv.msaa_3d = Viewport.MSAA_4X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; var e := Environment.new(); e.sky = Sky.new(); var ps := ProceduralSkyMaterial.new(); ps.sky_top_color = Color("#dfe6ee"); ps.sky_horizon_color = Color("#ffffff"); ps.ground_bottom_color = Color("#55585e"); ps.ground_horizon_color = Color("#9a9ea6"); e.sky.sky_material = ps; e.background_mode = Environment.BG_COLOR; e.background_color = Color(0, 0, 0, 0); e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
				var we := WorldEnvironment.new(); we.environment = e; sv.add_child(we); var l := DirectionalLight3D.new(); l.rotation_degrees = Vector3(-38, 60, 0); l.light_energy = 1.3; sv.add_child(l); v.jante = i; v.finition = 0; v._chausser()
				for k: String in ["disque", "corps", "rotor"]: if v._jantes.has(k): var mi := MeshInstance3D.new(); mi.mesh = v._jantes[k].multimesh.mesh; mi.material_override = v._jantes[k].material_override.duplicate(); mi.material_override.set_shader_parameter("flou", 0.0); sv.add_child(mi)
				var pn := Jantes.new(); pn.encre("#17181a", 0.0, 0.0, 0.85); pn.tour([Vector2(0.262, 0.115), Vector2(0.30, 0.13), Vector2(0.37, 0.12), Vector2(0.392, 0.09), Vector2(0.392, -0.1)], 64); var mp := MeshInstance3D.new(); mp.mesh = pn.maille(); mp.material_override = Matieres.shader("jante").duplicate(); sv.add_child(mp)
				var c := Camera3D.new(); c.fov = 17; sv.add_child(c); add_child(sv); c.look_at_from_position(Vector3(2.45, 0.35, 0.95), Vector3.ZERO); await attendre(5); await RenderingServer.frame_post_draw; sv.get_texture().get_image().save_png(a[1] + "/jante_%d.png" % i); print("jante ", i); sv.queue_free()
		"jantes": # jantes <nom> <vitesse km/h> <finition> [heure] : toutes les jantes, vues de près
			var im: Image; v.placer(jeu.quartier.retour(Vector3(60, 0, 150), Vector3(0, 0, -1))); jeu.camera.set_process(false); jeu.hud.visible = false; await attendre(20); v.set_physics_process(false); jeu.vie.set_process(false)
			for i in Jantes.STYLES.size():
				v.chausser(i, int(a[7])); v._elan = 0.0; var vf := float(a[6]) / 3.6; v._chaleur = 0.9 if i % 2 and vf > 0 else 0.0; v._tour_rotor = -vf / v.rayon if vf else 6.0
				for k in 3: v._rot += 0.7; v._animer_jantes(0.016, vf); v._poser_roues()
				var o: Vector3 = v.to_global(v._roues[0].position); jeu.camera.fov = 34; jeu.camera.look_at_from_position(o + v.global_basis * Vector3(-1.75, 0.22, -0.55), o); await attendre(3); RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; var t := get_viewport().get_texture().get_image(); t.convert(Image.FORMAT_RGB8); t.resize(480, 270)
				if im == null: im = Image.create(480 * 4, 540, false, Image.FORMAT_RGB8)
				im.blit_rect(t, Rect2i(0, 0, 480, 270), Vector2i(i % 4 * 480, i / 4 * 270))
			im.save_png(a[1] + "/" + a[5] + ".png")
		"modeles": # modeles <nom> <colonnes> <modèle,modèle…> [lacet] : planche de modèles du kit
			var l := a[7].split(","); var nc := int(a[6]); var im: Image; var tw := 660; var th := 430
			for i in l.size():
				var sv := SubViewport.new(); sv.size = Vector2i(tw, th); sv.own_world_3d = true; sv.msaa_3d = Viewport.MSAA_4X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color("#a9c4dc"); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("#b9c8da"); e.ambient_light_energy = 0.42; e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
				var we := WorldEnvironment.new(); we.environment = e; sv.add_child(we); var so := DirectionalLight3D.new(); so.rotation_degrees = Vector3(-42, 38, 0); so.light_energy = 0.62; so.shadow_enabled = true; so.directional_shadow_max_distance = 260; sv.add_child(so)
				var me := Matieres.maille(l[i]); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = me; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D.IDENTITY); mm.set_instance_color(0, Color.WHITE); mm.set_instance_custom_data(0, Color(0.86, 0.78, 0.6, 0.4)); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; sv.add_child(mi)
				var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(400, 400); pm.material = Matieres.couleur(Color("#9c8468")); g.mesh = pm; sv.add_child(g)
				var b := me.get_aabb(); var c := Camera3D.new(); c.fov = 30; var o := b.get_center(); var r := b.size.length() * 0.5; var la := deg_to_rad(float(a[8]) if a.size() > 8 else 28.0); sv.add_child(c); c.far = 900; add_child(sv); c.look_at_from_position(o + Vector3(sin(la), 0.32, cos(la)).normalized() * r * 3.1, o); await attendre(4); await RenderingServer.frame_post_draw
				var t := sv.get_texture().get_image(); t.convert(Image.FORMAT_RGB8); if im == null: im = Image.create(tw * nc, th * ceili(l.size() / float(nc)), false, Image.FORMAT_RGB8)
				im.blit_rect(t, Rect2i(0, 0, tw, th), Vector2i(i % nc * tw, i / nc * th)); sv.queue_free()
			im.save_png(a[1] + "/" + a[5] + ".png")
		"dedans": # dedans <nom> <modèle> <x> <y> <z> <lacet°> <tangage°> <heure> <jour de semaine 0=dimanche> [champ]
			var l: Vivants.Lieu; for x: Vivants.Lieu in jeu.vivants.lieux: if x.modele == a[6]: l = x; break
			while Telephone.jour_semaine(jeu.jour) != int(a[13]) or Telephone.fete(jeu.jour) != "": jeu.jour += 1
			jeu.heure = "Cycle"; jeu.horloge = float(a[12]); jeu.eclairer(); var w := l.tr * Vector3(float(a[7]), float(a[8]), float(a[9])); v.placer(l.tr * Transform3D(Basis(Vector3.UP, PI), Vector3(5.5 if a[6] == "villa" else 0.0, 0.05, -11.5 if a[6] == "villa" else l.cadre.end.y + 9.0))); var yaw := l.a + deg_to_rad(float(a[10])); jeu.pieton.sortir(w + Basis(Vector3.UP, yaw) * Vector3(0, 0, 0.6), yaw); jeu.pieton.set_physics_process(false); jeu.hud.a_pied(true); jeu.hud.visible = false; jeu.camera.set_process(false); jeu.camera.near = 0.08; jeu.quartier.suivre(w, true)
			jeu.camera.fov = float(a[14]) if a.size() > 14 else 68.0; jeu.camera.global_position = w; jeu.camera.global_basis = Basis.from_euler(Vector3(deg_to_rad(float(a[11])), yaw, 0)); jeu.vie.nombre(6, 8); await attendre(30); jeu.camera.global_position = w; jeu.camera.global_basis = Basis.from_euler(Vector3(deg_to_rad(float(a[11])), yaw, 0)); await attendre(3); _qui(l); await photo(a[5])
		"piece": # piece <nom> <modèle> <niveau> <pièce> <x,y,z caméra> <lacet°> <tangage°> [heure] [jour] : une pièce d'un bâtiment à étages, dans le repère de la pièce
			var l: Vivants.Lieu; for x: Vivants.Lieu in jeu.vivants.lieux: if x.modele == a[6]: l = x; break
			while Telephone.jour_semaine(jeu.jour) != (int(a[13]) if a.size() > 13 else 2) or Telephone.fete(jeu.jour) != "": jeu.jour += 1
			jeu.heure = "Cycle"; jeu.horloge = float(a[12]) if a.size() > 12 else 10.2; jeu.eclairer(); v.placer(l.tr * Transform3D(Basis(Vector3.UP, PI), Vector3(0.0, 0.05, l.cadre.end.y + 9.0))); var k := int(a[7]); var c := a[9].split_floats(","); var q: Array = []
			for x: Array in l.fiche.niveaux[k].pieces: if x[0] == a[8]: q = x; break
			var t := l.tr * Transform3D(Basis(Vector3.UP, q[3]), Vector3(q[1], l.fiche.niveaux[k].y, q[2])); var w := t * Vector3(c[0], c[1], c[2]); var yaw := l.a + float(q[3]) + deg_to_rad(float(a[10])); jeu.pieton.sortir(t * Vector3(0.0, 0.1, 0.9), yaw); jeu.camera.set_process(false); await attendre(20)
			l.etages.charger(k); jeu.pieton.global_position = t * Vector3(c[0], 0.1, c[2]) - Basis(Vector3.UP, yaw) * Vector3(0, 0, -0.6); jeu.pieton.hide(); await attendre(30)
			jeu.camera.fov = 72.0; jeu.camera.global_position = w; jeu.camera.global_basis = Basis.from_euler(Vector3(deg_to_rad(float(a[11])), yaw, 0)); await attendre(4); print(a[5], " chez ", l.etages.chez.nom if l.etages.chez else "-", " hôtes ", l.hotes.size(), " niveau ", l.etages.niv); await photo(a[5])
		"chezsoi": # chezsoi <nom> <heure> <tactile 0/1> [téléphone 0/1] : début de la partie
			jeu.heure = "Cycle"; jeu.horloge = float(a[6]); jeu.eclairer(); jeu.chez_soi(); jeu.hud.tactile = a[7] == "1"; await attendre(25); if a.size() > 8 and a[8] == "1": jeu.hud.telephone.muet = false; jeu.hud.telephone.commencer(); jeu.hud.telephone._prochain = 0.1; await attendre(25)
			await photo(a[5])
		"interieurs": await _interieurs()
		"etages_a": await _etages(["cours_lumiere", "cours_lumiere_2"])
		"etages_b": await _etages(["hopital", "banque"])
		"etages_c": await _etages(["siege_gta", "salle_sport", "siege", "banque_tour", "yas_agence"])
		"etages_d": await _etages(["sarakawa", "palais_lome", "port_siege"])
		"etages_e": await _etages(["hotel_tour", "elfa", "harmonie"])
		"etages_f": await _etages(["patio", "ambassadors"])
		"chocs": # chocs <rien> : pousse une berline, une moto, un bus, une file ; rend les vitesses, les déplacements et les dégâts
			for c: Array in [["v_berline", 14.0, 0.0, 0.0], ["v_berline", 14.0, PI / 2, 1.2], ["v_zem", 12.0, 0.0, 0.0], ["v_bus", 16.0, 0.0, 0.3], ["v_taxi", 25.0, PI, 0.4], ["v_berline", 3.0, 0.0, 0.0]]:
				var x := await _heurt(c[0], c[1], c[2], c[3], 150); print("choc %-10s à %2.0f km/h -> moi %.0f km/h, lui parti à %.0f km/h, déplacé de %.1f m, tourné de %.0f°, couché %.1f, bosses lui %d moi %d, dégâts %.2f, hors route %s" % [c[0], c[1] * 3.6, x[0], x[1], x[2], x[3], x[4], x[5], v._bosses.size(), v.degats, x[6]])
			get_tree().quit()
		"choc": # choc <nom> <modèle> <vitesse m/s> <angle°> <décalage> <images> : photo après le choc
			await _heurt(a[6], float(a[7]), deg_to_rad(float(a[8])), float(a[9]), int(a[10])); var o := v.global_position - v.global_basis.z * 3.0; jeu.camera.set_process(false); jeu.camera.look_at_from_position(o + v.global_basis * Vector3(3.0, 1.5, -2.6), o + v.global_basis.z * 1.2 + Vector3.UP * 0.6); jeu.camera.fov = 62; jeu.vie.set_process(false); await attendre(6); await photo(a[5]); get_tree().quit()
		"calcul": # calcul <rien> : temps de script de chaque partie, au volant puis à pied (ms par image)
			for pied in 2:
				v.placer(jeu.quartier.retour(Vector3(-453, 0, 250), Vector3(0, 0, -1))); await attendre(90); if pied: v.velocity = Vector3.ZERO; await attendre(5); jeu.descendre(); await attendre(20)
				else: v.velocity = -v.global_basis.z * 15.0; v.gaz = 1.0; await attendre(5)
				var l := []; var d := 1.0 / 60.0
				for q: Array in [["trafic", jeu.vie._rouler.bind(d)], ["passants", jeu.vie._marcher.bind(d)], ["vivants", jeu.vivants.dessiner.bind(d)], ["objets", jeu.vie._objets_.bind(d)], ["glisse", jeu.vie._glisser.bind(d)], ["hud", jeu.hud._process.bind(d)], ["jeu", jeu._process.bind(d)], ["jeu phys", jeu._physics_process.bind(d)], ["camera", jeu.camera._process.bind(d)], ["effets", jeu.effets._process.bind(d)], ["lumiere", jeu.lumiere._process.bind(d)], ["quartier", func() -> void: jeu.quartier.suivre(v.global_position)], ["habillage", v._habillage.bind(d, 15.0, 0.0)], ["voiture", v._physics_process.bind(d)]]:
					if not (q[1] as Callable).is_valid(): l.append("%s ?" % q[0]); continue
					var u := Time.get_ticks_usec(); for i in 120: q[1].call()
					l.append("%s %.3f" % [q[0], (Time.get_ticks_usec() - u) / 120000.0])
				print("calcul ", "à pied : " if pied else "au volant : ", ", ".join(l), " | véhicules %d, gens %d, autres %d" % [jeu.vie._autos.size(), jeu.vie._gens.size(), jeu.vivants._nb.size()])
			get_tree().quit()
		"fluide": # fluide <rien> : régularité du calcul et de la conduite, 25 s au volant puis 12 s à pied
			for pied in 2:
				v.placer(Transform3D(Basis(Vector3.UP, jeu.quartier.angle_depart), jeu.quartier.depart + Vector3.UP * 0.05)); jeu.set_physics_process(pied == 1); await attendre(100); if pied: jeu.descendre(); await attendre(30); _touche(KEY_W, true); _touche(KEY_SHIFT, true)
				var l := []; var rang := -1; var air := 0; var u := Time.get_ticks_usec(); var vol := 0; var v0 := v.velocity.length(); var sec := 0.0; var s0 := 0.0; var k := ""; var ou := {}
				for i in (720 if pied else 1500):
					if not pied: rang = _piloter(rang)
					await get_tree().physics_frame; var n := Time.get_ticks_usec(); l.append([(n - u) / 1000.0, i]); u = n
					if pied: continue
					air += int(v.en_air); var v1 := v.velocity.length(); var a1 := (v1 - v0) * 60.0; var k1 := "%s %s" % [v.gaz > 0, v.frein]
					if k1 == k and absf(a1 - s0) > 4.0: vol += 1; var q1 := "rapport %d, route %s, gaz/frein %s, %d" % [v.rapport, v.sur_route, k1, int(a1 - s0) / 4 * 4]; ou[q1] = ou.get(q1, 0) + 1
					k = k1; s0 = a1; v0 = v1; sec = maxf(sec, v.vitesse_kmh())
				l.sort(); print("fluide %s : médiane %.2f ms, 99 %% %.2f, pires %s, en l'air %d, à-coups %d, max %.0f km/h" % ["à pied" if pied else "au volant", l[l.size() / 2][0], l[int(l.size() * 0.99)][0], l.slice(-6).map(func(q: Array) -> String: return "%.1f@%d" % q), air, vol, sec], " ", ou)
			get_tree().quit()
		"accrocs": # temps pris d'un coup quand un lieu se charge, puis pires images en approchant
			var vi: Vivants = jeu.vivants; jeu.heure = "Cycle"; jeu.horloge = 20.0 ; while Telephone.jour_semaine(jeu.jour) != 3: jeu.jour += 1
			jeu.monter(); await attendre(60)
			for g: String in ["villa", "restaurant", "lounge", "cours_lumiere", "yas_agence", "ceet_siege", "paillote", "bar"]:
				jeu.horloge = 9.5 if g in ["cours_lumiere", "yas_agence", "ceet_siege"] else 21.0; var li := vi.lieux.filter(func(x: Vivants.Lieu) -> bool: return x.modele == g and x.corps == null); if li.is_empty(): print(g, " rien"); continue
				var l: Vivants.Lieu = li[-1]; var u := Time.get_ticks_usec(); vi._corps(l); var t1 := Time.get_ticks_usec(); vi._ouvrir(l); var t2 := Time.get_ticks_usec(); jeu.voiture.global_position = l.tr * Vector3(0, 0.3, 14); vi.dessiner(0.016); var t3 := Time.get_ticks_usec(); var pire := 0; var t4 := t3; var som := 0
				for i in 60: vi._im += 1; vi.dessiner(0.016); var t5 := Time.get_ticks_usec(); pire = maxi(pire, t5 - t4); som += t5 - t4; t4 = t5
				print("accroc %-14s corps %.1f  ouvrir %.1f  1re scène %.1f  puis moyenne %.2f pire %.1f ms (%d murs, %d gens)" % [g, (t1 - u) / 1000.0, (t2 - t1) / 1000.0, (t3 - t2) / 1000.0, som / 60000.0, pire / 1000.0, l.fiche.murs.size(), l.hotes.size()])
			get_tree().quit()
		"cout": # cout <salon|rue|garage|resto|nuit> : image figée, complète puis sans chaque partie (ms, relatif) et temps de calcul
			var ou: String = a[5]; jeu.heure = "Cycle"; jeu.horloge = 13.0; jeu.eclairer(); var vi: Variant = jeu.get("vivants")
			if ou == "rue": jeu.aller(Vector2(-453, 250))
			elif ou == "resto" or ou == "nuit":
				if ou == "nuit": jeu.horloge = 23.0; jeu.jour += posmod(6 - Telephone.jour_semaine(jeu.jour), 7); jeu.eclairer()
				var l: Variant = vi.lieux.filter(func(x: Variant) -> bool: return x.modele == ("lounge" if ou == "nuit" else "restaurant"))[0]; jeu.chez_soi(); jeu.pieton.global_position = l.tr * Vector3(l.fiche.entrees[0][0], 0.1, l.fiche.entrees[0][1])
			else: jeu.chez_soi(); if ou == "garage": jeu.pieton.global_position = vi.villa.tr * Vector3(-36, 0.05, -18)
			jeu.qualite = 1; jeu.niveau = 3; jeu.reglage(); await attendre(75); var t0 := Time.get_ticks_usec(); RenderingServer.render_loop_enabled = false; for i in 240: await get_tree().process_frame
			print("cout %s calcul %.2f ms" % [ou, (Time.get_ticks_usec() - t0) / 240000.0]); jeu.vie.set_process(false); jeu.vie.set_physics_process(false); jeu.set_process(false); jeu.hud.set_process(false); if vi: vi.set_process(false)
			RenderingServer.render_loop_enabled = true; var g: Array = jeu.find_children("*", "GeometryInstance3D", true, false).filter(func(n: Node) -> bool: return n.is_visible_in_tree())
			var l := {"tout": func(_o: bool) -> void: pass, "sol léger": func(o: bool) -> void: Matieres.richesse(not o), "sans ombres": func(o: bool) -> void: jeu.soleil.shadow_enabled = not o, "sans vie": func(o: bool) -> void: jeu.vie.visible = not o, "sans sol": func(o: bool) -> void: jeu.quartier.get_node("Sol").visible = not o, "sans lueur": func(o: bool) -> void: jeu.env.glow_enabled = not o, "ville cachée": func(o: bool) -> void: jeu.quartier.visible = not o, "3D coupée": func(o: bool) -> void: get_viewport().disable_3d = o, "sans affichage": func(o: bool) -> void: jeu.hud.visible = not o}
			var q_: Quartier = jeu.quartier; var visibles := {}
			if vi: l["sans coque"] = func(o: bool) -> void: for x: Variant in vi.lieux: if x.coque: x.coque.visible = not o
			l["maisons"] = func(o: bool) -> void:
				for n: Node3D in q_._noeuds_mm.values():
					if o: visibles[n] = n.visible; n.visible = false
					elif visibles.has(n): n.visible = visibles[n]; visibles.erase(n)
			l["loin"] = func(o: bool) -> void:
				for n: Node in q_.get_children():
					if n is MultiMeshInstance3D and not n in q_._noeuds_mm.values() and n != q_.herbes: if o: visibles[n] = n.visible; n.visible = false
					elif visibles.has(n): n.visible = visibles[n]; visibles.erase(n)
			l["herbe"] = func(o: bool) -> void: if o: visibles[q_.herbes] = q_.herbes.visible; q_.herbes.visible = false
			l["_"] = func(o: bool) -> void: if not o and visibles.has(q_.herbes): q_.herbes.visible = visibles[q_.herbes]
			if vi: l["sans pièces"] = func(o: bool) -> void: vi.visible = not o; l["sans lampes"] = func(o: bool) -> void: for w: WeakRef in Matieres._pieces: var x: ShaderMaterial = w.get_ref(); if x: x.set_shader_parameter("nb_lampes", 0 if o else 12)
			if OS.get_environment("COURT"): for n: String in l.keys(): if not n in ["tout", "sans coque", "maisons", "loin", "herbe", "_", "sans pièces"]: l.erase(n)
			var m := "cout %s dessins %d, %d k" % [ou, RenderingServer.get_rendering_info(2), RenderingServer.get_rendering_info(1) / 1000]
			for n: String in l: l[n].call(true); for i in 2: await get_tree().process_frame
			for n: String in l:
				l[n].call(false); for x: String in l: l[x].call(x == n and n != "tout")
				for i in 2: await get_tree().process_frame
				var t1 := Time.get_ticks_usec(); for i in 4: await get_tree().process_frame
				m += " | %s %.0f" % [n, (Time.get_ticks_usec() - t1) / 4000.0]; if n != "tout": l[n].call(false)
			print(m); get_viewport().get_texture().get_image().save_png(a[0 + 1] + "/cout_" + ou + ".png") if a[1].begins_with("/") else null; get_tree().quit()
		"voitures": await _voitures()
		"menu": jeu.choisir(a[6], a[7] if a.size() > 7 else ""); jeu.hud.tactile = true; jeu.hud.ouvrir_choix(true); await attendre(8); await photo(a[5])
		"menujantes": # menujantes <nom> <voiture> <jante> <finition> <tactile 0/1>
			v.placer(jeu.quartier.retour(Vector3(60, 0, 150), Vector3(0, 0, -1))); jeu.choisir(a[6]); jeu.hud.tactile = a[9] == "1"; jeu.hud.ouvrir_choix(true, true); jeu.chausser(int(a[7]), int(a[8])); await attendre(70); await photo(a[5])
		"essaijantes":
			var ok := []; var q0 := [jeu._jante, jeu._finition, jeu._cle, jeu._couleur]
			for cle: String in ["t2", "x50", "taxi", "bus", "camion"]:
				jeu.choisir(cle); var bien := true
				for i in Jantes.STYLES.size(): jeu.chausser(i, (i + 1) % 8); await attendre(1); bien = bien and v._jantes.has("corps") and v._jantes.has("flou") and v._jantes.has("rotor") == (i == 6) and v._jantes.corps.multimesh.instance_count == (6 if cle == "camion" else 4)
				ok.append(["%s : toutes les jantes" % cle, bien and v._roues.size() == 4])
			jeu.choisir("moto"); jeu.chausser(3); await attendre(2); ok.append(["moto : ses roues à elle", v._jantes.is_empty() and v._roues.size() == 4])
			jeu.choisir("t2"); jeu.chausser(6, 4); jeu.set_physics_process(false); v.placer(jeu.quartier.retour(Vector3(60, 0, 150), Vector3(0, 0, -1))); await attendre(20); for i in 120: if v._apprete: await get_tree().physics_frame
			await attendre(2); ok.append(["à l'arrêt : pas de flou", not v._jantes.flou.visible])
			var o: Transform3D = v._jantes.corps.multimesh.get_instance_transform(0); var g: Transform3D = v._jantes.disque.multimesh.get_instance_transform(0)
			v.gaz = 1.0; await attendre(200); ok.append(["lancée à %d km/h : flou" % (v.velocity.length() * 3.6), v._jantes.flou.visible and v._jantes.flou_rotor.visible]); ok.append(["la jante tourne, pas le disque", not o.basis.is_equal_approx(v._jantes.corps.multimesh.get_instance_transform(0).basis) and g.basis.get_rotation_quaternion().angle_to(v._jantes.disque.multimesh.get_instance_transform(0).basis.get_rotation_quaternion()) < 0.3])
			ok.append(["le spinner suit la roue", signf(v._tour_rotor) == signf(v._tour) and absf(v._tour_rotor) > 10]); v.gaz = 0.0; v.frein = true; var chaud := 0.0
			for i in 200:
				await attendre(1); chaud = maxf(chaud, v._chaleur)
				if v.velocity.length() < 0.6: break
			v.frein = false; v.frein_main = true; ok.append(["le frein chauffe (%.2f)" % chaud, chaud > 0.15]); await attendre(30); ok.append(["arrêt : la roue s'arrête, le spinner continue (%.1f rad/s)" % absf(v._tour_rotor), absf(v._tour) < 1.5 and absf(v._tour_rotor) > 5]); v.frein_main = false
			jeu.set_physics_process(true); jeu.hud.ouvrir_choix(true, true); ok.append(["onglet jantes", jeu.hud._pages[1].visible and not jeu.hud._pages[0].visible and jeu.camera.vitrine]); jeu.hud._cartes["j2"].pressed.emit(); jeu.hud._cartes["f5"].pressed.emit(); ok.append(["boutons jante et finition", v.jante == 2 and v.finition == 5]); jeu.hud.ouvrir_choix(true); ok.append(["retour aux véhicules", jeu.hud._pages[0].visible and not jeu.camera.vitrine])
			_touche(KEY_U, true); _touche(KEY_U, false); await attendre(2); ok.append(["touche U : jante suivante", v.jante == 3]); var f := ConfigFile.new(); f.load(jeu.REGLAGES); ok.append(["choix enregistré", f.get_value("voiture", "jante") == 3 and f.get_value("voiture", "finition") == 5]); jeu.choisir("x70"); ok.append(["gardée en changeant de voiture", v.jante == 3 and v._jantes.has("corps")])
			jeu.choisir(q0[2], q0[3]); jeu.chausser(q0[0], q0[1])
			for x in ok: print("ok  " if x[1] else "RATÉ ", x[0])
		"entrees": await _entrees()
		"couronne": # couronne : poids des bâtiments proches et de la couronne allégée, à trois endroits
			var q: Quartier = jeu.quartier; var fa := func(m: Mesh) -> int: return range(m.get_surface_count()).reduce(func(n: int, i: int) -> int: return n + m.surface_get_array_index_len(i) / 3, 0)
			for ou in [Vector2(-576, -985), Vector2(-300, 60), Vector2(-453, 250)]:
				jeu.aller(ou); await attendre(12); var t := [0, 0]; var c := [0, 0]; var l := []
				for m: String in q._paquets:
					for k in 2:
						if k == 1 and not q._milieux.has(m): continue
						var mm: MultiMesh = q._paquets[m] if k == 0 else q._milieux[m][0]; var no: Node3D = q._noeuds_mm[m] if k == 0 else q._milieux[m][1]
						if not no.visible: continue
						var x: int = fa.call(mm.mesh) * mm.visible_instance_count; t[k] += x; c[k] += mm.mesh.get_surface_count(); if k: l.append([x / 1000, m, mm.visible_instance_count])
				l.sort(); l.reverse(); print("niveau %d %s : près %d k en %d appels, couronne %d k en %d appels ; image %d k, %d appels" % [jeu.niveau, ou, t[0] / 1000, c[0], t[1] / 1000, c[1], RenderingServer.get_rendering_info(1) / 1000, RenderingServer.get_rendering_info(2)]); print("   ", l.slice(0, 14)); var mi := q.milieu; q.milieu = 1.0 + q.rayon; q._centre = Vector2.INF; q.suivre(v.global_position, true); q.regarder(jeu.camera); jeu.set_process(false); await attendre(6); print("    sans couronne : %d k, %d appels" % [RenderingServer.get_rendering_info(1) / 1000, RenderingServer.get_rendering_info(2)]); q.milieu = mi; q._centre = Vector2.INF; jeu.set_process(true)
		"tournee": # tournee : s'arrête à six endroits, pour comparer le navigateur et la version normale
			for k in 6:
				var ou: Vector2 = [Vector2(-576, -985), Vector2(-300, 60), Vector2(-453, 250), Vector2(-100, 320), Vector2(700, -400), Vector2(-1000, -1250)][k]; jeu.aller(ou); await attendre(70); if OS.has_feature("web"): print("POSE ", k); await get_tree().create_timer(5.0).timeout
				else: await photo("tn%d" % k)
		"facades": await _facades(a[1]) # facades : peint les vraies façades sur une planche, pour les boîtes lointaines ; à refaire quand un modèle de bâtiment change (voir outils/facades.sh)
		"allege": # allege : ce que pèse chaque bâtiment, entier puis allégé
			var q: Quartier = jeu.quartier; var fa := func(m: Mesh) -> int: return range(m.get_surface_count()).reduce(func(n: int, i: int) -> int: return n + m.surface_get_array_index_len(i) / 3, 0)
			var l := []; var t := Vector2.ZERO
			for m: String in q._milieux:
				var nb := 0; for c: Vector2i in q._cases[m].values(): nb += c.y
				var a0: int = fa.call(q._paquets[m].mesh); var a1: int = fa.call(q._milieux[m][0].mesh); l.append([nb * a1 / 1000, m, nb, a0, a1]); t += Vector2(a0, a1) * nb / 1000.0
			l.sort(); l.reverse(); print("total ville : entier %d k, allégé %d k" % [t.x, t.y]); for x: Array in l.slice(0, 40): print(x)
			get_tree().quit()
		"nage": # entre dans la mer, la lagune et chaque piscine avec le bouton « Nager », avance, puis ressort
			jeu.vie.auto_max = 0; RenderingServer.render_loop_enabled = false; jeu.hud.visible = false; await attendre(10); var ou := _eaux()
			for e: Array in ou:
				await _au_bord(e); var pi: Pieton = jeu.pieton; var tx: String = jeu.vivants.offre.get("texte", "-"); var y0 := pi.global_position.y; if tx != "-": jeu.vivants.agir()
				var t := 0; while not pi.nage and t < 420: await get_tree().physics_frame; t += 1
				var de := pi.global_position; _touche(KEY_W, true); _touche(KEY_SHIFT, true); var cap: float = jeu.camera._cap; var bas := 9.0; var n_ := 0
				for i in 90: jeu.camera._cap = cap; await get_tree().physics_frame; bas = minf(bas, pi.global_position.y); n_ += int(pi.nage)
				var fait := Vector2(pi.global_position.x - de.x, pi.global_position.z - de.z).length(); var y1 := pi.global_position.y; var sf := pi.surface; var an := pi.anim; var k := 0
				while (pi.surface > -5.0 or pi.global_position.y < -0.1) and k < 1500: jeu.camera._cap = e[2] + PI; await get_tree().physics_frame; k += 1
				_touche(KEY_W, false); _touche(KEY_SHIFT, false); print("%-22s bouton %s, à l'eau en %.1f s, nage %d/90, %.1f m en 1,5 s (%s), y %.2f pour une eau à %.2f ; sorti en %.1f s à y %.2f" % [e[0], tx, t / 60.0, n_, fait, an, y1, sf, k / 60.0, pi.global_position.y])
		"quilles": # quilles [photo] : le joueur lance trois boules au bowling
			jeu.vie.auto_max = 0; RenderingServer.render_loop_enabled = false; var l: Vivants.Lieu; for x: Vivants.Lieu in jeu.vivants.lieux: if x.modele == "harmonie": l = x; break
			for k in l.fiche.niveaux.size(): for q: Array in l.fiche.niveaux[k].pieces:
				if q[0] != "bowling": continue
				var t := l.tr * Transform3D(Basis(Vector3.UP, q[3]), Vector3(q[1], l.fiche.niveaux[k].y, q[2])); jeu.voiture.placer(l.tr * Transform3D(Basis(Vector3.UP, PI), Vector3(0.0, 0.05, l.cadre.end.y + 9.0))); jeu.pieton.sortir(t * Vector3(3.5, 0.1, -4.7), l.a + float(q[3]) + PI / 2); jeu.hud.a_pied(true); await attendre(20); l.etages.charger(k); jeu.pieton.global_position = t * Vector3(3.5, 0.1, -4.7); jeu.camera._pret = false; await attendre(30)
				for i in 3:
					jeu.camera._cap = l.a + float(q[3]) + PI / 2; print("offre ", jeu.vivants.offre.get("texte", "-")); jeu.vivants.agir(); for j in 62: await get_tree().physics_frame
					if i == 2: RenderingServer.render_loop_enabled = true; await attendre(3); await photo(a[5]); RenderingServer.render_loop_enabled = false
					for j in 120: await get_tree().physics_frame; jeu.camera._cap = l.a + float(q[3]) + PI / 2
					print("affiché : ", jeu.hud._annonce.text if "_annonce" in jeu.hud else "?")
		"bain": # bain <nom> <rang dans la liste des eaux> <nage|crawl|flotte> <heure> [recul] : photo du joueur dans l'eau
			jeu.vie.auto_max = 0; jeu.heure = "Cycle"; jeu.horloge = float(a[8]); jeu.eclairer(); RenderingServer.render_loop_enabled = false; await attendre(8); var e: Array = _eaux()[int(a[6])]; await _au_bord(e); var pi: Pieton = jeu.pieton; jeu.vivants.agir(); var t := 0
			while not pi.nage and t < 420: await get_tree().physics_frame; t += 1
			if a[7] != "flotte": _touche(KEY_W, true)
			if a[7] == "crawl": _touche(KEY_SHIFT, true)
			for i in 70: jeu.camera._cap = float(e[2]) + 0.9; await get_tree().physics_frame
			jeu.camera._zoom = float(a[9]) if a.size() > 9 else 1.0; for i in 12: jeu.camera._cap = float(e[2]) + 0.9; await get_tree().physics_frame
			for n in 4:
				for i in 13: jeu.camera._cap = float(e[2]) + 0.9; await get_tree().physics_frame
				RenderingServer.render_loop_enabled = true; await attendre(3); await photo(a[5] + str(n)); RenderingServer.render_loop_enabled = false
		"trous": # trous : en roulant, avec des changements de qualité comme sur un téléphone lent, cherche les bâtiments dont ni la boîte ni le vrai modèle n'est affiché
			var q: Quartier = jeu.quartier; jeu.set_process(false); jeu.set_physics_process(false); jeu.vie.set_process(false); var mt: ShaderMaterial = q._mat_loin; var hz := func(k: Vector2i) -> Vector2: return (Vector2(k) + Vector2(0.5, 0.5)) * q.CASE + q.origine
			for e: Array in [[20.0, 60.0, 0], [33.0, 20.0, 0], [20.0, 20.0, 90], [6.0, 12.0, 40]]: # vitesse, images par seconde, changement de qualité toutes les n images
				var p := Vector3(-900, 0, -500); q.portee(85.0); q.suivre(p, true); var tr := {}; var pires := 0; var im := 0; var prof := 0; var dt: float = 1.0 / e[1]; var niv := [85.0, 105.0, 130.0, 85.0]; var att := 0
				for i in 420:
					p.x += e[0] * dt; if e[2] and i % int(e[2]) == int(e[2]) - 1: q.portee(niv[(i / int(e[2])) % 4])
					q.suivre(p, false, Vector3(e[0], 0, 0), dt); im += 1; if not q._file.is_empty(): att += 1
					var ce: Vector2 = mt.get_shader_parameter("centre"); var an: Vector2 = mt.get_shader_parameter("ancien"); var ra: float = mt.get_shader_parameter("rayon"); var ar: float = mt.get_shader_parameter("ancien_rayon"); var fo: float = mt.get_shader_parameter("fondu"); var nb := 0
					for m: String in q._cases:
						if not q._milieux.has(m): continue
						var f: float = q.ARBRES_MILIEU if q._famille(m) == 1 else q.BAS_MILIEU if q.fiches[m][5] else 1.0; var co: Array = q._contenu.get(m, [PackedInt32Array(), PackedInt32Array()])
						for k: Vector2i in q._cases[m]:
							var c: Vector2 = hz.call(k); if c.distance_to(Vector2(p.x, p.z)) > 330.0: continue
							var la := c.distance_to(ce) < ra * f; var avant := c.distance_to(an) < ar * f; if not (la and (avant or fo <= 0.0)): continue
							var o: int = q._cases[m][k].x; if not co[0].has(o) and not co[1].has(o): nb += q._cases[m][k].y; tr[m] = tr.get(m, 0) + 1
					if nb: prof += 1; pires = maxi(pires, nb)
				print("%2.0f m/s, %2.0f i/s, qualité changée toutes les %d images : images avec des trous %d sur %d, jusqu'à %d modèles absents ; en attente %d ; %s" % [e[0], e[1], e[2], prof, im, pires, att, tr.keys().slice(0, 6)])
			get_tree().quit()
		"pesee": # pesee : ce que chaque partie ajoute à l'image, en milliers de triangles et en appels
			var q: Quartier = jeu.quartier; jeu.aller(Vector2(-300, 60)); await attendre(12); jeu.vie.set_process(false); jeu.set_process(false); await attendre(6)
			var kt := RenderingServer.get_rendering_info(1) / 1000; var ap := RenderingServer.get_rendering_info(2); print("niveau %d : %d k, %d appels" % [jeu.niveau, kt, ap])
			var gr := {"voiture": [v], "vie": [jeu.vie], "vivants": [jeu.vivants], "près": q._noeuds_mm.values(), "couronne": q._milieux.values().map(func(x: Array) -> Node: return x[1]), "repères": q.get_children().filter(func(n: Node) -> bool: return n is MeshInstance3D and n.name != "Sol"), "sol": [q.get_node("Sol")], "herbes": [q.herbes], "lointain et ombres": q.get_children().filter(func(n: Node) -> bool: return n is MultiMeshInstance3D and not n in q._tous() and n != q.herbes), "soleil": [jeu.soleil]}
			for k: String in gr:
				var vu: Array = gr[k].filter(func(n: Node) -> bool: return n.get("visible") == true); for n: Node in vu: n.visible = false
				await attendre(5); print("   %-20s %5d k  %4d appels  (%d nœuds)" % [k, kt - RenderingServer.get_rendering_info(1) / 1000, ap - RenderingServer.get_rendering_info(2), vu.size()]); for n: Node in vu: n.visible = true
		"lieu": # lieu <nom> <caméra x,y,z> <cible x,y,z> [images] : une photo n'importe où ; « joueur » pose la voiture sous la cible
			var c := a[6].split_floats(","); var q := a[7].split_floats(","); v.placer(jeu.quartier.retour(Vector3(q[0], 0, q[2]), Vector3(q[0] - c[0], 0, q[2] - c[2]))); jeu.camera.set_process(false); jeu.camera.fov = 58; jeu.camera.global_position = Vector3(c[0], c[1], c[2]); jeu.camera.look_at(Vector3(q[0], q[1], q[2])); if OS.has_environment("LOIN"): var u: Quartier = jeu.quartier; u.portee(1.0); u.milieu = 1.0; u.suivre(v.global_position, true); u.regarder(jeu.camera) # tout en façades peintes
			await attendre(int(a[8]) if a.size() > 8 else 20); await photo(a[5])
		"habit": # habit <nom> <clé,clé…> <vues> : chaque habitacle, au volant (v), du siège passager (p), portière ouverte (o), de l'extérieur (e), vers l'arrière (a)
			jeu.hud.visible = false; jeu.vie.auto_max = 0; v.placer(Transform3D(Basis(Vector3.UP, jeu.quartier.angle_depart), jeu.quartier.depart + Vector3.UP * 0.05)); RenderingServer.render_loop_enabled = false; await attendre(40)
			for cle: String in a[6].split(","):
				jeu.choisir(cle); await attendre(3); var si := v.siege(); var hl := float(v.fiche.get("large", float(v.fiche.boite[3]) / 1.169)); var dl: float = v.fiche.get("demi_l", 0.93); var ht: float = v.fiche.boite[5]
				for q: String in a[7]:
					var dans := q in ["v", "p", "a"]; jeu.camera.mode = 3 if dans else 0; v.voir_dedans(dans); v.conducteur = q in ["v", "e"]; v.porte(q == "o"); jeu.camera.set_process(q == "v"); jeu.camera._pret = false; jeu.camera.recentrer(); jeu.camera.near = 0.05
					RenderingServer.render_loop_enabled = false # rien à dessiner pendant que la portière tourne
					for i in 45: await get_tree().physics_frame
					RenderingServer.render_loop_enabled = true
					var vues := {"r": [Vector3(-2.3, ht + 0.45, float(v.fiche.boite[4]) + 2.6), Vector3(0.15, ht * 0.62, 0.9), 44.0], "p": [Vector3(0.40 * hl, si.y + 1.50, si.z - 0.20), Vector3(-0.42 * hl, si.y + 1.02, si.z - 0.75), 78.0], "a": [Vector3(0.0, si.y + 1.56, si.z - 0.72), Vector3(0.0, si.y + 1.00, si.z + 1.2), 82.0], "o": [Vector3(-dl - 1.20, clampf(ht * 0.80, 0.95, 1.62), si.z + 1.12), Vector3(-0.10, 1.02 + si.y, si.z - 0.62), 62.0], "e": [Vector3(dl + 2.3, 1.35, -2.3), Vector3(0, 0.75, 0.1), 52.0]}
					if vues.has(q): jeu.camera.fov = vues[q][2]; jeu.camera.global_position = v.global_transform * (vues[q][0] as Vector3); jeu.camera.look_at(v.global_transform * (vues[q][1] as Vector3))
					await attendre(3); await photo("%s_%s_%s" % [a[5], cle, q])
		"montee": # montee <nom> <clé> <mode de vue> <images…> : le joueur monte en voiture, filmé image par image ; « d » en dernier : il descend
			jeu.hud.visible = false; jeu.vie.auto_max = 0; RenderingServer.render_loop_enabled = false; v.placer(Transform3D(Basis(Vector3.UP, jeu.quartier.angle_depart), jeu.quartier.depart + Vector3.UP * 0.05)); await attendre(20); jeu.choisir(a[6]); jeu.camera.mode = int(a[7]); v.voir_dedans(jeu.camera.mode == 3); await attendre(5)
			if a.size() > 9: jeu.changer_place()
			else: jeu.descendre(); jeu.pieton.global_position = v.global_transform * Vector3(float(v.fiche.get("demi_l", 0.93)) + 1.0, 0, -0.6); for i in 50: await get_tree().physics_frame
			if a.size() <= 9: jeu.changer_place()
			var n := 0
			for k: String in a[8].split(","):
				while n < int(k) - 2: await get_tree().process_frame; n += 1
				RenderingServer.render_loop_enabled = true
				for i in 2: await get_tree().process_frame; n += 1
				await photo("%s_%s" % [a[5], k]); RenderingServer.render_loop_enabled = false
			print("à pied ", jeu.pieton.actif, " porte ", v._ouvre, " plan ", jeu.camera.plan)
		"suivi": # suivi <nom> <x,z> <cap en degrés> [voiture] : la vue du joueur
			var c := a[6].split_floats(","); v.placer(jeu.quartier.retour(Vector3(c[0], 0, c[1]), Vector3(-sin(deg_to_rad(float(a[7]))), 0, -cos(deg_to_rad(float(a[7])))))); if a.size() > 8: jeu.choisir(a[8])
			jeu.camera._pret = false; await attendre(26); await photo(a[5])
		"tour": # tour <nom> <x,z> <cap> <voiture> <mode> <lacet> <pente> : n'importe quelle voiture, de l'extérieur (0) ou au volant (3)
			var c := a[6].split_floats(","); v.placer(jeu.quartier.retour(Vector3(c[0], 0, c[1]), Vector3(-sin(deg_to_rad(float(a[7]))), 0, -cos(deg_to_rad(float(a[7])))))); jeu.quartier.suivre(v.global_position, true); jeu.choisir(a[8]); jeu.camera.mode = int(a[9]); v.voir_dedans(jeu.camera.mode == 3); jeu.camera._pret = false; await attendre(20); if OS.get_environment("MOUILLE"): jeu.meteo.fixer(1.0); jeu.meteo.ciel = 0.0; jeu.meteo.pluie = 0.0; jeu.meteo._pousser(); jeu.eclairer(); jeu.meteo.set_process(false)
			jeu.camera.tenu = true; jeu.camera.tourner(Vector2(deg_to_rad(float(a[10])), deg_to_rad(float(a[11])))); if a.size() > 12: v.velocity = -v.global_basis.z * 30.0; v.nitro_on = true; v._jet_f = 1.0; v._battement = 0.9; v.set_physics_process(false); for i in 6: await get_tree().process_frame; v._jet(0.016)
			await attendre(4); await photo(a[5])
		"oeil": # oeil <nom> <x,y,z> <visée x,y,z> <pluie 0/1> : vue libre, voiture posée devant
			var p := a[6].split_floats(","); var c := a[7].split_floats(","); var o := Vector3(p[0], p[1], p[2]); var w := Vector3(c[0], c[1], c[2]); var dv := ((w - o) * Vector3(1, 0, 1)).normalized(); v.placer(Transform3D(Basis.looking_at(dv), Vector3(o.x, 0.05, o.z) + dv * 9.0)); v.set_physics_process(false); jeu.quartier.suivre(o, true); await attendre(12)
			if int(a[8]): jeu.meteo.fixer(1.0); jeu.meteo.ciel = 0.0; jeu.meteo.pluie = 0.0; jeu.meteo._pousser(); jeu.eclairer(); jeu.meteo.set_process(false)
			jeu.camera.set_process(false); jeu.camera.look_at_from_position(o, w); jeu.camera.fov = 62; await attendre(3); await photo(a[5])
		"sable": # sable <nom> <x,z> <cap> <voiture> : roule deux secondes hors route, nitro allumée
			var c := a[6].split_floats(","); jeu.choisir(a[8]); v.placer(Transform3D(Basis(Vector3.UP, deg_to_rad(float(a[7]))), Vector3(c[0], 0.05, c[1]))); jeu.quartier.suivre(v.global_position, true); jeu.set_process(false); jeu.set_physics_process(false); jeu.vie.set_process(false); v.nitro = 1.0; v.velocity = -v.global_basis.z * 20.0
			for i in 100: v.gaz = 1.0; v.nitro_on = true; v.volant = 0.35 * sin(i * 0.05); RenderingServer.render_loop_enabled = i > 60 and i % 3 == 0 or i > 95; await get_tree().process_frame
			await photo(a[5])
		"vie": await _vie()
		"pilotage": await _pilotage()
		"trafic": await _trafic()
		"vol": # vol <nom> <type> <s> <w> <hauteur> <mode> <lacet> <pente> [roulis] : une photo aux commandes
			var av: Avions = jeu.avions; var pl: Avion = av.flotte.filter(func(x: Avion) -> bool: return x.type == a[6])[0]; var o := av.m(float(a[7]), float(a[8]), float(a[9])); jeu.vie.set_process(false)
			if not jeu.pieton.actif: v.velocity = Vector3.ZERO; jeu.pieton.sortir(o, 0.0)
			av.piloter(pl); pl.poser(Transform3D(Basis(Vector3.UP, Avions.vers(av.U)), o)); pl.sol = float(a[9]) < 0.1; pl.marche = true; pl.regime = 0.8; pl.gaz = 0.7; pl.sorti = 1.0 if pl.sol or a.size() > 14 else 0.0; pl._montrer_train(); pl.v = 0.0 if pl.sol else 70.0; pl.roulis = float(a[13]) if a.size() > 13 else 0.0; pl.pente = 0.08 if not pl.sol else 0.0; pl._orienter(); av._fini = true
			jeu.camera.mode = int(a[10]); av.vue(); jeu.quartier.suivre(o, true); jeu.camera.tenu = true; jeu.camera.tourner(Vector2(deg_to_rad(float(a[11])), deg_to_rad(float(a[12])))); await attendre(14); await photo(a[5])
		"neuf":
			var ok := []; await _neuf(ok, jeu.hud, v)
			for x in ok: print("ok  " if x[1] else "RATÉ ", x[0])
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
		"appels": # nombre d'ordres de dessin par partie
			var q: Quartier = jeu.quartier; jeu.aller(Vector2(-576, -985)); await attendre(40); jeu.set_process(false); jeu.camera.set_process(false); RenderingServer.render_loop_enabled = true; var vp := get_viewport()
			var pr: Array = q._noeuds_mm.values().filter(func(n: Node3D) -> bool: return n.visible); var lo: Array = q.get_children().filter(func(n: Node) -> bool: return n is MultiMeshInstance3D and n.visibility_range_end > 0 and n.visible)
			var l := {"tout": func(_o: bool) -> void: pass, "modèles proches %d" % pr.size(): func(o: bool) -> void: for n: Node3D in pr: n.visible = not o, "lointain %d" % lo.size(): func(o: bool) -> void: for n: Node3D in lo: n.visible = not o, "vie": func(o: bool) -> void: jeu.vie.visible = not o, "voiture": func(o: bool) -> void: v.visible = not o, "effets": func(o: bool) -> void: jeu.effets.visible = not o, "affichage": func(o: bool) -> void: jeu.hud.visible = not o, "ombres": func(o: bool) -> void: jeu.soleil.shadow_enabled = not o}
			var base := 0; var base_t := 0
			for k: String in l:
				l[k].call(true); for i in 3: await get_tree().process_frame
				var n := RenderingServer.get_rendering_info(2); var tr := RenderingServer.get_rendering_info(1) / 1000; if k == "tout": base = n; base_t = tr
				print("appels %s : %d, %d k triangles" % [k, n if k == "tout" else base - n, tr if k == "tout" else base_t - tr]); l[k].call(false); for i in 2: await get_tree().process_frame
		"fabriques": # shaders fabriqués en jouant (lancer avec MESA_SHADER_DUMP_PATH) : tout doit déjà être prêt au départ
			var dos := OS.get_environment("MESA_SHADER_DUMP_PATH"); RenderingServer.render_loop_enabled = true; jeu.qualite = 0; jeu._fige = true
			var compte := func() -> int: return DirAccess.get_files_at(dos).size()
			var dessine := func(n: int) -> void: for i in n: await get_tree().process_frame
			await dessine.call(30); var n0: int = compte.call(); print("fabriques départ : %d" % n0); var l := {}
			for k in [2, 1, 0, 1, 2, 3, 4, 5]: l["niveau %d (%d)" % [k, l.size()]] = func() -> void: jeu._niveau(k)
			l["dérapage"] = func() -> void: v.velocity = -v.global_basis.z * 20 + v.global_basis.x * 9; v.frein_main = true
			l["turbo"] = func() -> void: v.frein_main = false; v.gaz = 1.0; v.nitro = 1.0; v.nitro_on = true
			l["roues vite"] = func() -> void: v.velocity = -v.global_basis.z * 45
			l["choc"] = func() -> void: jeu.effets.exploser(v.global_position + Vector3(0, 0, 0), 1.0, Color("#b0764a"))
			l["phares"] = func() -> void: jeu.heure = "Nuit"; jeu.eclairer()
			l["pluie"] = func() -> void: jeu.meteo.mode = "Pluie"; jeu.meteo.pluie = 1.0; jeu.meteo.ciel = 1.0; jeu.meteo.mouille = 1.0; jeu.meteo._pousser(); jeu.eclairer()
			l["trajet"] = func() -> void: jeu.heure = "Jour"; jeu.eclairer(); jeu.aller(Vector2(-300, 60))
			l["volant"] = func() -> void: jeu.camera.mode = 3
			l["hypercar"] = func() -> void: jeu.camera.mode = 0; jeu.choisir("keran")
			l["bus"] = func() -> void: jeu.choisir("bus")
			l["moto"] = func() -> void: jeu.choisir("moto")
			l["à pied"] = func() -> void: v.velocity = Vector3.ZERO; v.gaz = 0; v.nitro_on = false; jeu.descendre()
			for k: String in l: l[k].call(); await dessine.call(8); var n1: int = compte.call(); print("fabriques %s : +%d" % [k, n1 - n0]); n0 = n1
		"bascule": # à quelle distance devant le joueur les maisons basses deviennent détaillées, à 60 et 120 km/h, 30 et 60 images/s
			var q: Node = jeu.quartier; jeu.set_process(false); jeu.set_physics_process(false); jeu.vie.set_process(false); jeu._niveau(3); var bas := "" ; for m: String in q._cases: if q.fiches[m][4] < 11.0 and q.fiches[m][4] > 3.0 and not q.LIMITES.has(m.get_slice("_", 0)) and q._cases[m].size() > q._cases.get(bas, {}).size(): bas = m
			for e: Array in [[17.0, 60.0], [33.0, 60.0], [33.0, 30.0], [70.0, 30.0]]:
				var p := Vector3(-900, 0, -500); q.suivre(p, true); var avant := {}; var ds := []; var im := 0; var rec := 0; var pire := 0; var cpt := 0; var pas: float = e[0] / e[1]
				for i in int(1400.0 / pas):
					p.x += pas; var t0 := Time.get_ticks_usec()
					if q.has_method("elan"): q.suivre(p, false, Vector3(e[0], 0, 0), 1.0 / e[1])
					else: q.suivre(p)
					pire = maxi(pire, Time.get_ticks_usec() - t0); im += 1
					if not q._file.is_empty(): rec += 1; continue
					var c: Vector2 = q._mat_loin.get_shader_parameter("centre"); if avant.get("c") == c: continue
					avant.c = c; cpt += 1; var lim: float = q._portee(bas); var vu := {}
					var k := Vector2i(((c - q.origine) / q.CASE).floor())
					for x in range(k.x - 8, k.x + 9):
						for y in range(k.y - 8, k.y + 9): var o: Vector2 = (Vector2(x, y) + Vector2(0.5, 0.5)) * q.CASE + q.origine; if o.distance_to(c) < lim: vu[Vector2i(x, y)] = 1; if avant.has("v") and not avant.v.has(Vector2i(x, y)) and absf(o.y - p.z) < 40 and o.x > p.x: ds.append(o.x - p.x)
					avant.v = vu
				ds.sort(); print("bascule %d km/h %d im/s : devant à %d m (au pire %d), %d recompositions, %.1f images chacune, pire image %d µs, modèles %d" % [e[0] * 3.6, e[1], ds[ds.size() / 2], ds[0], cpt, float(rec) / cpt, pire, q._paquets.size()])
		"fondu": # fondu <nom> <x,z> <cap> <reste du fondu> : la même vue pendant que les boîtes laissent la place aux vrais bâtiments
			var p := a[6].split_floats(","); jeu.vie.set_process(false); jeu.aller(Vector2(p[0], p[1])); v.global_rotation.y = deg_to_rad(float(a[7])); jeu.camera.recentrer(); await attendre(30); var q: Quartier = jeu.quartier; var h := -v.global_basis.z
			jeu.set_process(false); jeu.set_physics_process(false); q.suivre(v.global_position - h * 48.0, true); while q._file.is_empty(): q.suivre(v.global_position, false, h * 33.0)
			while not q._file.is_empty(): q.suivre(v.global_position, false, h * 33.0)
			q._mat_loin.set_shader_parameter("fondu", float(a[8])); q.regarder(jeu.camera); await attendre(8); await photo(a[5])
		"depart1": # coût d'une image au niveau de départ, à trois endroits, scène figée
			jeu.qualite = 0; jeu._fige = true; jeu._niveau(int(a[5])); 
			for lieu in [Vector2(-576, -985), Vector2(-300, 60)]:
				jeu.aller(lieu); await attendre(40); jeu.vie.set_process(false); jeu.set_process(false); jeu.hud.set_process(false); RenderingServer.render_loop_enabled = true; for i in 4: await get_tree().process_frame
				var t0 := Time.get_ticks_usec(); for i in 3: await get_tree().process_frame
				print("cout niveau %s %s : %.0f ms, %d appels, %d k triangles" % [a[5], lieu, (Time.get_ticks_usec() - t0) / 3000.0, RenderingServer.get_rendering_info(2), RenderingServer.get_rendering_info(1) / 1000]); jeu.vie.set_process(true); jeu.set_process(true); jeu.hud.set_process(true)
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
		"poses": # poses <nom> : morphologies et gestes de bagarre, côte à côte
			var cp := Corps.tous(); jeu.vie.nombre(0, 0); var o := v.global_position; v.visible = false; var k := 0
			for m: Array in [["homme", "marche", 4], ["costaud", "garde", 2], ["gaillard", "droit", 7], ["costaud", "gauche", 6], ["costaud", "pied", 8], ["homme", "touche", 3], ["costaud", "esquive", 4], ["gaillard", "porte", 3], ["rond", "insulte", 3], ["femme", "insulte", 11]]:
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = cp[m[0]][0]; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D(Basis(Vector3.UP, PI - 0.6), o + Vector3((k % 5 - 2) * 1.35, 0, -2.2 * (k / 5)))); mm.set_instance_color(0, Color.WHITE)
				var l: float = Corps.anim[m[1]][0] + m[2]; mm.set_instance_custom_data(0, Color(l, l, fposmod(0.13 + k * 0.237, 1.0), 3.0 + k % 6)); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; jeu.add_child(mi); k += 1
			jeu.camera.set_process(false); jeu.camera.fov = 34; jeu.camera.global_position = o + Vector3(0, 2.6, 8.6); jeu.camera.look_at(o + Vector3(0, 0.7, -0.6)); await attendre(8); await photo(a[5])
		"eclats": # eclats <nom> <turbo|choc> <voiture> : bouffées de particules, vues de près
			jeu.choisir(a[7]); await attendre(20); jeu.camera._zoom = 0.7; jeu.camera.tourner(Vector2(0.5, -0.05)); jeu.camera.tenu = true; await attendre(20)
			if a[6] == "turbo": v.velocity = -v.global_basis.z * 20.0; jeu.set_physics_process(false); v.gaz = 1.0; v.nitro_on = true; await attendre(9)
			else: v.touche(16.0, v.to_global(Vector3(-0.95, 0.5, float(v.fiche.boite[4])))); await attendre(10)
			await photo(a[5])
		"mobile": # mobile <nom> <0 au volant, 1 à pied>
			jeu.hud.tactile = true; await attendre(10); jeu.choisir("t2"); if a[6] == "1": jeu.descendre()
			if a[6] == "2": jeu.descendre(); _touche(KEY_A, true); await attendre(26); _touche(KEY_A, false)
			await attendre(30); await photo(a[5])
		"tel": # tel <nom> <page> [à pied 0/1]
			if a.size() > 7 and a[7] == "1": jeu.descendre(); v.visible = false
			await attendre(8); var te: Telephone = jeu.hud.telephone
			if a[6] not in ["sonne", "appel"]: te.aller(a[6])
			else: te.sonner(Telephone.APPELS[0]); if a[6] == "appel": te.decrocher()
			if a.size() > 7 and a[7] == "1": jeu.camera._cap = jeu.pieton.corps.cap + PI - 0.5; jeu.camera.tenu = true; jeu.camera._zoom = 0.65
			await attendre(34); await photo(a[5])
		"telephone": # telephone : sonnerie, réponse, mission proposée, horloge et calendrier, sans image
			var te: Telephone = jeu.hud.telephone; var ok := []; var j0: int = jeu.jour; var h0: float = jeu.horloge; for i in 120: await get_tree().process_frame
			ok.append(["une seconde réelle = une minute du jeu (%.2f)" % ((jeu.horloge - h0) * 60.0 / 2.0), absf((jeu.horloge - h0) * 30.0 - 1.0) < 0.05]); te.muet = false; te.commencer(); var n := 0
			while te.page != "sonne" and n < 400: n += 1; await get_tree().process_frame
			ok.append(["il sonne après %.1f s" % (n / 60.0), te.page == "sonne" and te._sonnerie.playing]); _touche(KEY_T, true); _touche(KEY_T, false); await attendre(2); ok.append(["T décroche", te.page == "appel"]); n = 0
			while te.page != "" and n < 1200: n += 1; await get_tree().process_frame
			ok.append(["la conversation se termine seule (%.0f s)" % (n / 60.0), te.page == ""]); te.appeler("Kossi"); n = 0
			while te.page != "" and n < 1200: n += 1; await get_tree().process_frame
			ok.append(["Kossi donne une course", jeu.missions.etape == 1]); jeu.missions.arreter(); jeu.descendre(); await attendre(5); jeu.pieton.global_position += Vector3(30, 0, 0); te.appeler("Voiturier"); await attendre(30); ok.append(["téléphone à l'oreille", jeu.pieton.anim == "telephone"]); n = 0
			while te.page != "" and n < 1200: n += 1; await get_tree().process_frame
			ok.append(["la voiture arrive à %.0f m" % v.global_position.distance_to(jeu.pieton.global_position), v.global_position.distance_to(jeu.pieton.global_position) < 40.0]); for p: String in ["accueil", "contacts", "messages", "calendrier", "attendre"]: te.aller(p); await attendre(1)
			jeu.horloge = 23.99; for i in 90: await get_tree().process_frame
			ok.append(["minuit : jour suivant", jeu.jour == j0 + 1 and jeu.horloge < 1.0]); jeu.avancer(7.0); ok.append(["attendre le matin", jeu.jour == j0 + 1 and jeu.horloge == 7.0]); jeu.avancer(6.0); ok.append(["une heure passée : le lendemain", jeu.jour == j0 + 2])
			var u := func(an: int, mo: int, d: int) -> int: return int(Time.get_unix_time_from_datetime_dict({year = an, month = mo, day = d, hour = 0, minute = 0, second = 0}) / 86400)
			ok.append(["fêtes et jours justes", Telephone.fete(u.call(2027, 3, 28)) == "Pâques" and Telephone.fete(u.call(2026, 5, 14)) == "Ascension" and Telephone.fete(u.call(2027, 4, 27)) != "" and Telephone.jour_semaine(u.call(2027, 1, 1)) == 5]); for x: Array in ok: print("ok   " if x[1] else "RATÉ ", x[0])
		"film": # film <nom> <marche|combat|ko> : huit instants d'un même geste, réunis sur une planche
			jeu.hud.visible = false; jeu.vie.auto_max = 0; await attendre(10); jeu.descendre(); var pi: Pieton = jeu.pieton; var vues: Array[Image] = []; var adv: Vie.Passant
			for g: Vie.Passant in jeu.vie._gens: if adv == null and g.modele != "ecolier": adv = g; g.modele = "gaillard"; g.humeur = 3; g.pos = pi.corps.pos + pi._devant() * (1.3 if a[6] != "marche" else 5.0); g.ecart = Vector2.ZERO
			if a[6] != "marche": jeu.vie.enrager(adv); adv.etat = 7; adv.repli = 99.0
			RenderingServer.render_loop_enabled = false # rien à dessiner pendant que le geste avance (marche avec --fixed-fps)
			for i in 50: await get_tree().physics_frame
			jeu.camera.set_process(false); jeu.camera.fov = 32; var cote := Vector2(-pi._devant().y, pi._devant().x); v.visible = false
			for i in 12:
				if a[6] == "marche" and i == 0: _touche(KEY_D, true)
				if a[6] == "marche" and i == 6: _touche(KEY_SHIFT, true)
				if a[6] == "combat": pi.frapper(i >= 6)
				if a[6] == "ko" and i == 0: adv.pv = 1.0; pi.frapper()
				for k in {"marche": 9, "combat": 15, "ko": 30}[a[6]]: await get_tree().physics_frame
				var m := (pi.corps.pos + (adv.pos if a[6] != "marche" else pi.corps.pos)) * 0.5; jeu.camera.global_position = Vector3(m.x + cote.x * 5.0, 1.5, m.y + cote.y * 5.0); jeu.camera.look_at(Vector3(m.x, 0.95, m.y)); RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; var im := get_viewport().get_texture().get_image(); im.resize(im.get_width() / 2, im.get_height() / 2); vues.append(im)
			var w := vues[0].get_width() / 2; var h := vues[0].get_height(); var pl := Image.create(w * 6, h * 2, false, vues[0].get_format())
			for i in 12: pl.blit_rect(vues[i], Rect2i(w / 2, 0, w, h), Vector2i(w * (i % 6), h * (i / 6)))
			pl.save_png(OS.get_cmdline_user_args()[1] + "/" + a[5] + ".png"); print("film ", a[5])
		"gestes": # gestes : suite des gestes du joueur et de son adversaire, sans image
			await attendre(4); jeu.descendre(); var pi: Pieton = jeu.pieton; var adv: Vie.Passant
			for g: Vie.Passant in jeu.vie._gens: if adv == null and g.modele != "ecolier": adv = g; g.modele = "gaillard"; g.humeur = 3; g.pos = pi.corps.pos + pi._devant() * 1.4; g.ecart = Vector2.ZERO
			jeu.vie.enrager(adv); adv.etat = 7; adv.repli = 99.0
			for i in 40: await get_tree().physics_frame
			var vu := ""
			for i in 400:
				if i % 12 == 0 and i < 260: pi.frapper(i > 140)
				await get_tree().physics_frame; var l := "%s/%s  lui %s/%s pv %d d %.2f" % [pi.corps.acte, pi.corps.derniere, adv.acte, adv.derniere, adv.pv, adv.pos.distance_to(pi.corps.pos)]
				if l.get_slice(" d ", 0) != vu: vu = l.get_slice(" d ", 0); print(i, " ", l, " esq %.2f dem %d par %s" % [pi._esquive, pi._demande, pi.parade])
		"bagarre": # bagarre <nom> <étape 0..2> : portière secouée, puis combat à pied
			await attendre(10); var z := v.global_position + v.global_basis.x * -4.0 - v.global_basis.z * 5.0; var pris := 0
			for g: Vie.Passant in jeu.vie._gens: if pris < 3 and g.modele != "ecolier": g.modele = ["gaillard", "costaud", "homme"][pris]; g.pos = Vector2(z.x + pris * 1.2, z.z); g.ecart = Vector2.ZERO; g.humeur = 3; jeu.vie.enrager(g); pris += 1
			RenderingServer.render_loop_enabled = false; for i in 150: await get_tree().physics_frame
			if a[6] != "0":
				jeu.descendre(); for i in 90: await get_tree().physics_frame
				jeu.pieton.frapper(a[6] == "2"); for i in (6 if a[6] == "1" else 11): await get_tree().physics_frame
			await attendre(5)
			await photo(a[5])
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
func _heurt(modele: String, vit: float, angle: float, cote: float, images: int) -> Array:
	var v: Voiture = jeu.voiture; var vie: Vie = jeu.vie; var o: Vie.Vehicule; v.reparer(); vie.reparer(); var t := jeu.quartier.retour(Vector3(60, 0, 150), Vector3(0, 0, -1)) as Transform3D; v.placer(t); await attendre(3)
	for x in vie._autos: if x.modele == modele: o = x; break
	if o == null: o = vie._autos[0]; o.modele = modele; o.demi = Vie.VEHICULES[modele][1]; if o.corps: o.corps.free(); o.corps = null
	vie._ranger(); vie._remettre(o); var av: Vector3 = -t.basis.z; var p: Vector3 = t.origin + av * (v.fiche.boite[4] + o.demi + 3.0) + t.basis.x * cote; for x in vie._autos: if x != o and x.pos.distance_to(Vector2(p.x, p.z)) < 40: vie._naitre(x, 110, 235)
	o.pos = Vector2(p.x, p.z); o.cap = wrapf(t.basis.get_euler().y + angle, -PI, PI); o.dir = Vector2(-sin(o.cap), -cos(o.cap)); o.pts = PackedVector2Array([o.pos, o.pos + o.dir * 15.0, o.pos + o.dir * 30.0, o.pos + o.dir * 45.0, o.pos + o.dir * 60.0, o.pos + o.dir * 75.0]); o.vits = PackedFloat32Array([0, 0, 0, 0, 0, 0]); o.i = 0; o.v = 0.0; o.arret = 3.0; await attendre(4)
	var p0 := o.pos; var c0 := o.cap; v.velocity = av * vit; var moi := 0.0; var lui := 0.0; var couche := 0.0
	for i in images:
		RenderingServer.render_loop_enabled = false; await get_tree().process_frame; if lui == 0.0 and o.elan != Vector2.ZERO: lui = o.elan.length() * 3.6; moi = v.vitesse_kmh()
		couche = maxf(couche, absf(o.couche))
	return [moi, lui, (o.pos + o.recul).distance_to(p0), absf(rad_to_deg(angle_difference(c0, o.cap + o.tour))), couche, 0 if o.coque < 0 else vie._coques[o.coque][3].size(), not v.sur_route]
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
	var v: Voiture = jeu.voiture; var h: Hud = jeu.hud; var tick := get_tree().physics_frame; var ok := []; jeu.choisir("t2"); jeu.conduite = "Facile"; v.regler("Facile")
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
	_touche(KEY_PAGEDOWN, true); _touche(KEY_PAGEDOWN, false); await attendre(2); ok.append(["page suivante", v.fiche.cle == "dashing"]); ok.append(["4 roues, 1 caisse", v._roues.size() == 4 and v._caisse.get_children().filter(func(n: Node) -> bool: return String(n.name).begins_with("Caisse")).size() == 1]); await attendre(400); ok.append(["bande refermée seule", not h.choix_ouvert()])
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
	await attendre(4); ok.append(["vue au volant", v.dedans and v._direction != null and jeu.camera.global_position.distance_to(v.global_position) < 2.0]); jeu.choisir("s05"); await attendre(3); ok.append(["changer de voiture au volant", v._direction != null and v._caisse.get_children().filter(func(n: Node) -> bool: return String(n.name).begins_with("Caisse")).size() == 1]); jeu.camera.suivante(); await attendre(3); ok.append(["retour derrière", not v.dedans and v._caisse.get_children().filter(func(n: Node) -> bool: return String(n.name).begins_with("Caisse")).size() == 1])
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
		if OS.get_cmdline_user_args().size() > 6 and f.cle not in OS.get_cmdline_user_args()[6].split(","): continue
		v.changer(f.cle); v.placer(Transform3D(Basis(Vector3.UP, q.angle_depart), q.depart + Vector3.UP * 0.05)); v.gaz = 1; v.frein = false; v.volant = 0; var t := 0.0; var t100 := 0.0; var hors := 0; var bloque := 0; var vm := 0.0; var rang := -1; await pas
		while t < duree:
			rang = _piloter(rang); await pas; t += 1.0 / 60; vm = maxf(vm, v.vitesse_kmh()); hors += 0 if v.sur_route else 1; bloque += 1 if v.vitesse_kmh() < 3 and t > 2 else 0
			if bloque == 40:
				bloque += 1; print(f.nom, " coincé en ", v.global_position.snapped(Vector3.ONE * 0.1), " cap ", roundi(rad_to_deg(v.rotation.y)), " gaz ", v.gaz, " frein ", v.frein, " volant ", snappedf(v.volant, 0.1), " rang ", rang, " vit ", v.velocity.snapped(Vector3.ONE * 0.01), " proches ", jeu.vie._autos.filter(func(w: Vie.Vehicule) -> bool: return w.pos.distance_to(Vector2(v.global_position.x, v.global_position.z)) < 9).map(func(w: Vie.Vehicule) -> Array: return [w.modele, w.pos, w.recul, w.v]))
				for h in v.get_slide_collision_count(): var kc := v.get_slide_collision(h); print("   contre ", kc.get_collider(), " ", kc.get_position().snapped(Vector3.ONE * 0.1), " normale ", kc.get_normal().snapped(Vector3.ONE * 0.1))
			if t100 == 0 and v.vitesse_kmh() > 100: t100 = t
		v.gaz = 0; v.volant = 0; v.frein = false; v.placer(Transform3D(Basis(Vector3.UP, q.angle_depart), q.depart + Vector3.UP * 0.05)); for i in 60: await pas
		var r := 0.0
		for p: Node3D in v._roues: r = maxf(r, absf(p.position.y - v.rayon))
		print("%-17s 0-100 %.1f s, max %d, hors %d, bloqué %d, roues au sol à %.2f m (y %.3f, sol %s)" % [f.nom, t100, vm, hors, bloque, r, v.global_position.y, v.is_on_floor()])

## Nouveautés 0.9 : familles de voitures, klaxon tenu, passants en colère, à pied, bagarre, touches du téléphone.
func _neuf(ok: Array, h: Hud, v: Voiture) -> void:
	var tick := get_tree().physics_frame; var vie: Vie = jeu.vie; var pi: Pieton = jeu.pieton; var vm := {}; var sons := {}; var garde: String = jeu.conduite; h.tactile = false; jeu.missions.arreter()
	for f: Dictionary in Voiture.fiches():
		v.changer(f.cle); sons[v.genre] = [v._son.moteur.stream, v._son.klaxon.stream]; if not vm.has(f.genre): vm[f.genre] = [INF, 0.0]
		vm[f.genre][0] = minf(vm[f.genre][0], v.vmax_base); vm[f.genre][1] = maxf(vm[f.genre][1], v.vmax_base)
	ok.append(["hypercars > 4x4 > berlines > crossovers", minf(vm.hypercar[0], vm.electrique[0]) > vm["4x4"][1] and vm["4x4"][0] > vm.berline[1] and vm.berline[0] > vm.crossover[1]]); ok.append(["4x4 > crossover > SUV > pick-up", vm["4x4"][0] > vm.crossover[1] and vm.crossover[0] > vm.suv[1] and vm.suv[0] > vm.pickup[1]]); var uniques := {}; for g: String in sons: uniques[sons[g][0]] = 1; uniques[sons[g][1]] = 1
	ok.append(["un moteur et un klaxon par famille (%d)" % sons.size(), uniques.size() == sons.size() * 2]); var maxi := 0.0
	for c: String in ["taxi", "moto", "bus", "camion"]:
		for k: String in Voiture.CONDUITES: v.changer(c); v.regler(k); maxi = maxf(maxi, v.vmax_base * 3.6)
	ok.append(["taxi, moto, bus, camion : 60 km/h au plus (%.0f)" % maxi, maxi < 60.5]); jeu.set_physics_process(false); v.regler("Sport"); var pic := 0.0
	for c: String in ["moto", "camion"]:
		v.changer(c); jeu.aller(Vector2(-576, -985)); v.gaz = 1.0; v.nitro = 1.0; v.nitro_on = true; for i in 300: await tick; pic = maxf(pic, v.vitesse_kmh())
	ok.append(["60 km/h tenus même avec la nitro (%.0f)" % pic, pic > 45 and pic < 62.5]); v.gaz = 0; v.nitro_on = false; jeu.set_physics_process(true); v.regler(garde); v.changer("t2"); jeu.aller(Vector2(-576, -985)); for i in 20: await tick
	_touche(KEY_K, true); for i in 70: await tick
	var tenu: bool = v._son.klaxon.playing; _touche(KEY_K, false); for i in 40: await tick
	ok.append(["K : le klaxon dure tant que la touche est tenue", tenu and not v._son.klaxon.playing]); var gs: Array = vie._gens.filter(func(g: Vie.Passant) -> bool: return g.modele != "ecolier").slice(0, 3); var o := Vector2(v.global_position.x, v.global_position.z); var av := Vector2(-v.global_basis.z.x, -v.global_basis.z.z); var dr := Vector2(-av.y, av.x)
	for i in 3: var g: Vie.Passant = gs[i]; g.etat = 0; g.colere = 0.6 if i == 2 else 0.3; g.humeur = i + 1; g.pos = o + av * 7.0 + dr * (3.6 + i); g.ecart = Vector2.ZERO; g.acte = ""; g.ancre = true
	jeu.klaxonner(); await tick
	ok.append(["klaxon : le peureux sursaute, le râleur insulte, le bagarreur arrive", gs[0].fuite > 0 and gs[1].etat == 4 and gs[2].etat == 5]); ok.append(["une bulle de parole s'affiche", h._bulles.any(func(b: Array) -> bool: return b[2] > 0)]); var secoue := false
	for i in 600:
		await tick; secoue = secoue or gs[2].etat == 6; if pi.actif: break
	ok.append(["il secoue la portière puis sort le joueur", secoue and pi.actif and not v.conducteur]); vie.apaiser(); for i in 3: await tick
	for g: Vie.Passant in gs: g.etat = 0; g.pos += dr * 60.0
	pi.global_position = v.global_position + Vector3(av.x, 0, av.y) * 8.0; var p0 := pi.global_position; _touche(KEY_W, true); for i in 60: await tick
	var lent := pi.global_position.distance_to(p0); _touche(KEY_SHIFT, true); p0 = pi.global_position; for i in 60: await tick
	var vite := pi.global_position.distance_to(p0); _touche(KEY_W, false); _touche(KEY_SHIFT, false); ok.append(["marche %.1f m/s, course %.1f m/s" % [lent, vite], lent > 1.2 and vite > lent * 1.7]); ok.append(["à pied, la voiture ne bouge pas", v.vitesse_kmh() < 1.0])
	var e: Vie.Passant = gs[1]; e.etat = 7; e.humeur = 3; e.pv = 60.0; e.repli = 99.0; e.pos = pi.corps.pos + pi._devant() * 1.3; var clic := Vector2(700, 330)
	for i in 10:
		_clic(MOUSE_BUTTON_LEFT, clic, true); _clic(MOUSE_BUTTON_LEFT, clic, false); for j in 32: await tick
		if e.etat in [1, 2]: break
	ok.append(["coups de poing au clic : adversaire au sol", e.etat in [1, 2, 3]]); for i in 640: await tick; if e.etat == 0: break
	ok.append(["il se relève et s'en va", e.etat == 0]); e.pos += dr * 60.0; var f2: Vie.Passant = gs[2]; f2.etat = 7; f2.pv = 500.0; f2.repli = 0.0; f2.humeur = 3; f2.pos = pi.corps.pos + pi._devant() * 1.3; pi.pv = 100.0; for i in 200: await tick
	ok.append(["l'adversaire frappe (santé %d)" % int(pi.pv), pi.pv < 100.0]); f2.pos = pi.corps.pos + pi._devant() * 1.2; var pv := pi.pv; pi._menaces.clear(); f2.repli = 99.0; pi.menace(f2, 0.2, 7.0); _touche(KEY_SPACE, true); _touche(KEY_SPACE, false); for i in 20: await tick
	ok.append(["Espace : coup esquivé", pi.pv == pv]); for i in 60: await tick
	jeu.missions.argent = 800; pi.pv = 3.0; f2.etat = 7; f2.pos = pi.corps.pos + pi._devant() * 1.2; pi.menace(f2, 0.05, 7.0); for i in 8: await tick
	var tombe := pi.ko; for i in 320: await tick
	ok.append(["K.-O. puis réveil devant l'hôpital, soins payés (%d, santé %d)" % [jeu.missions.argent, pi.pv], tombe and pi.actif and jeu.missions.argent == 0 and pi.pv > 90.0]); jeu.missions.argent = 0; jeu.remettre(); for i in 30: await tick
	for g: Vie.Passant in gs: g.etat = 0; g.pos += dr * 60.0
	_touche(KEY_ENTER, true); _touche(KEY_ENTER, false); await tick; for i in 60: if not pi.actif: await tick
	var sorti := pi.actif; for i in 50: await tick
	_touche(KEY_ENTER, true); _touche(KEY_ENTER, false); await tick; for i in 500: if pi.actif: await tick
	ok.append(["Entrée : descendre et remonter", sorti and not pi.actif]); h.tactile = true
	for pas in 2: # touches du téléphone : toutes à l'écran, aucune ne se chevauche
		await attendre(2); var bs := h._boutons(); var bon := true
		for a: String in bs:
			if a in ["carte"]: continue
			var ca: Vector2 = bs[a][0]; var ra: float = bs[a][1]; if ca.x < ra or ca.y < ra or ca.x > h.size.x - ra + 1 or ca.y > h.size.y - ra + 1: bon = false; print("  hors écran ", a)
			for b: String in bs: if b != a and ca.distance_to(bs[b][0]) < ra + bs[b][1] - 1.0 and b != "carte": bon = false; print("  chevauche ", a, " ", b)
		ok.append(["touches %s bien placées (%d)" % ["à pied" if pas else "au volant", bs.size()], bon]); if pas == 0: _doigt(4, bs.descendre[0], true); _doigt(4, bs.descendre[0], false); for i in 60: if not pi.actif: await tick
		if pas == 0: ok.append(["touche SORTIR", pi.actif])
	_doigt(5, Vector2(150, 600), true); var gl := InputEventScreenDrag.new(); gl.index = 5; gl.position = get_viewport().get_final_transform() * Vector2(150, 540); Input.parse_input_event(gl); Input.flush_buffered_events(); var pa := pi.global_position; for i in 40: await tick
	ok.append(["manche au doigt", pi.global_position.distance_to(pa) > 0.4]); _doigt(5, Vector2(150, 540), false); _doigt(6, h._boutons().poing[0], true); _doigt(6, h._boutons().poing[0], false); await tick; ok.append(["touche POING", pi.corps.acte in ["droit", "gauche"]]); jeu.monter(); h.tactile = false; jeu.bagarre = false; jeu.changer_bagarre()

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
func _qui(l: Vivants.Lieu) -> void:
	var n := {}; for h: Vivants.Hote in l.hotes: if h.la: n[h.role] = n.get(h.role, 0) + 1
	print(l.modele, " ", l.hotes.size(), " ", n, " ", jeu.heure_dite(), " ", jeu.vivants.affluence(l.genre, jeu.vivants.temps()), " ", l.ecart)

## Bâtiments à étages : entrer à pied, prendre l'ascenseur et l'escalier, passer chaque sorte de porte, faire chaque geste.
func _etages(modeles: Array) -> void:
	var ok := []; var vi: Vivants = jeu.vivants; var pi: Pieton = jeu.pieton; var tick := get_tree().physics_frame; jeu.heure = "Cycle"; jeu.vie.nombre(2, 2); jeu.missions.argent = 90000; jeu.missions.compte = 900000
	while Telephone.jour_semaine(jeu.jour) != 3 or Telephone.fete(jeu.jour) != "": jeu.jour += 1
	jeu.horloge = 9.0; jeu.chez_soi(); for i in 30: await tick
	var vus := {}; var faits := {}
	for g: String in modeles:
		var li: Array = vi.lieux.filter(func(x: Vivants.Lieu) -> bool: return x.modele == g); if li.is_empty(): ok.append([g + " absent", false]); continue
		jeu.horloge = 9.0; var l: Vivants.Lieu = li[0]; var e: Array = l.fiche.entrees[0]; pi.pose = {}; pi.global_position = l.tr * Vector3(e[0], 0.05, e[1]); for i in 3: vi._charger(pi.global_position); await tick
		for i in 12: await get_tree().process_frame
		var et: Etages = l.etages; if et == null: ok.append([g + " : pas d'étages", false]); continue
		var r := await _aller_a(l, PackedVector2Array([Vector2(e[0], -1.6), Vector2(e[0] - 3.1, -2.9), Vector2(e[0] - 3.1, -10.5)]), 4.0 if l.fiche.niveaux[0].pieces.is_empty() else 24.0 + maxf(0.0, e[1] - 12.0) * 0.8); var p: Vector3 = l.inv * pi.global_position; ok.append(["%s : entré jusqu'au couloir (%.1f %.1f %.1f), pièces ouvertes %d" % [g, p.x, p.y, p.z, et.salles.filter(func(s: Etages.Salle) -> bool: return s.noeud != null).size()], r or l.fiche.niveaux[0].pieces.is_empty()])
		var haut: int = l.fiche.niveaux.size() - 1; var asc: Array = et.salles.filter(func(s: Etages.Salle) -> bool: return s.nom == "ascenseur");
		if haut > 0 and asc.size():
			var a: Etages.Salle = asc[0]
			pi.global_position = l.tr * (a.tr * Vector3(-2.1, 0.1, -1.2)); for i in 30: await get_tree().process_frame
			et.prendre(haut, a); for i in 600: if not et._course.is_empty(): await get_tree().process_frame
			p = l.inv * pi.global_position; ok.append(["%s : ascenseur au niveau %d, à %.2f m" % [g, et.niv, p.y], et.niv == haut and absf(p.y - l.fiche.niveaux[haut].y) < 0.3 and pi.pose.is_empty()])
			var a2: Array = et.salles.filter(func(s: Etages.Salle) -> bool: return s.nom == "ascenseur"); a = a2[0]; var q0: Vector3 = a.tr * Vector3(-2.1, 0, -1.5); var q1: Vector3 = a.tr * Vector3(-0.5, 0, 1.2); r = await _aller_a(l, PackedVector2Array([Vector2(q0.x, q0.z), Vector2(q1.x, q1.z)]), 8.0); ok.append(["%s : sorti de l'ascenseur" % g, r]); if not r: print("   coincé en ", a.inv * (l.inv * pi.global_position), " pose ", pi.pose, " course ", et._course)
			et.grimper(haut - 1); for i in 90: await get_tree().process_frame
			p = l.inv * pi.global_position; ok.append(["%s : escalier vers %d, à %.2f m" % [g, et.niv, p.y], et.niv == haut - 1 and absf(p.y - l.fiche.niveaux[haut - 1].y) < 0.3])
		for k in l.fiche.niveaux.size():
			var la: Array = l.fiche.niveaux[k].pieces.filter(func(q: Array) -> bool: return not vus.has(q[0]) and q[0] not in ["couloir", "bout"]); if la.is_empty(): continue
			et.charger(k)
			for q: Array in la:
				if vus.has(q[0]): continue
				if et.salles.filter(func(x: Etages.Salle) -> bool: return x.nom == q[0]).is_empty(): print("   étage perdu avant ", q[0], " : niveau ", et.niv, " au lieu de ", k, ", dernier geste ", faits.keys().back(), ", joueur ", l.inv * pi.global_position, " lieu ouvert ", l.corps != null, " ", vi.ici == l); et.charger(k)
				vus[q[0]] = 1; var s: Etages.Salle = et.salles.filter(func(x: Etages.Salle) -> bool: return x.nom == q[0])[0]; var dx := s.demi - 1.4; if str(q[0]).begins_with("accueil") or q[0] in ["guichets", "ascenseur"]: dx = 2.9 if q[0] == "guichets" else 0.0
				if q[0] == "cinema": dx = -dx
				pi.pose = {}; pi.global_position = l.tr * (s.tr * Vector3(dx, 0.1, 1.2)); pi._vy = 0.0; for i in 14: await get_tree().process_frame
				var c0: Vector3 = s.tr * Vector3(dx, 0, 0.3); var c1: Vector3 = s.tr * Vector3(dx, 0, -1.35); r = await _aller_a(l, PackedVector2Array([Vector2(c0.x, c0.z), Vector2(c1.x, c1.z)]), 5.0); p = s.inv * (l.inv * pi.global_position)
				if not r or s.noeud == null or et.chez != s or absf(p.y) > 0.4: ok.append(["porte %s (%s niveau %d) : arrivé %s en (%.1f %.2f %.1f), meublée %s, chez %s" % [q[0], g, k, r, p.x, p.y, p.z, s.noeud != null, et.chez.nom if et.chez else "-"], false])
				var ho := s.hotes.filter(func(h: Vivants.Hote) -> bool: return h.la).size()
				for ac: Array in et.actions.duplicate():
					if ac.size() < 8 or ac[7] != s or ac[0] in ["ascenseur", "escalier"] or faits.has(ac[0]): continue
					faits[ac[0]] = 1; pi.pose = {}; pi.global_position = l.tr * Vector3(ac[1], float(ac[2]) + 0.05, ac[3]); await get_tree().process_frame; var o := {texte = ac[5], genre = ac[0], lieu = l, ou = Vector3(ac[1], ac[2], ac[3]), cap = ac[4], extra = ac[6], salle = s}; vi.offre = {}; vi._proposer(); var off: String = vi.offre.get("genre", "-"); if off != "-": vi.agir()
					for i in 10: await get_tree().process_frame
					if off == "-": ok.append(["geste %s (%s) pas proposé" % [ac[0], q[0]], false])
					vi.fermer(); pi.pose = {}
				if ho == 0 and s.f.postes.size() > 0: print("   personne dans ", q[0], " (", s.f.postes.size(), " places)")
	ok.append(["%d sortes de pièces, gestes : %s" % [vus.size(), ", ".join(faits.keys())], true])
	for x in ok: print("ok  " if x[1] else "RATÉ ", x[0])
	get_tree().quit()
## Marche vers un point local du lieu en suivant le chemin, comme avec le manche ; rend vrai s'il arrive.
func _aller_a(l: Vivants.Lieu, pts: PackedVector2Array, secondes: float) -> bool:
	var pi: Pieton = jeu.pieton; var i := 0; var h: Hud = jeu.hud
	for n in int(secondes * 60):
		var p: Vector3 = l.inv * pi.global_position; var c := Vector2(p.x, p.z)
		while i < pts.size() - 1 and c.distance_to(pts[i]) < 0.55: i += 1
		if i >= pts.size() - 1 and c.distance_to(pts[i]) < 0.45: h._doigts.clear(); return true
		var d := (pts[i] - c).normalized(); var w: Vector3 = l.tr.basis * Vector3(d.x, 0, d.y); var yaw: float = jeu.camera.global_rotation.y; var r := Vector2(w.x * cos(yaw) - w.z * sin(yaw), w.x * sin(yaw) + w.z * cos(yaw)); h._doigts = {9: ["manche", Vector2.ZERO, r * 62.0 * h._k]}; await get_tree().physics_frame
	h._doigts.clear(); return false
func _interieurs() -> void:
	var ok := []; var vi: Vivants = jeu.vivants; var pi: Pieton = jeu.pieton; var tick := get_tree().physics_frame; jeu.heure = "Cycle"; jeu.vie.nombre(4, 6); jeu.missions.argent = 50000
	while Telephone.jour_semaine(jeu.jour) != 3 or Telephone.fete(jeu.jour) != "": jeu.jour += 1
	jeu.horloge = 9.0; jeu.chez_soi(); for i in 60: await tick
	var l := vi.villa; ok.append(["départ dans la villa (sol %.2f)" % pi.global_position.y, absf(pi.global_position.y - 0.32) < 0.06 and vi.ici == l]); ok.append(["abrité, la voiture dehors", vi.abrite and jeu.voiture.global_position.distance_to(pi.global_position) < 32.0])
	ok.append(["garage : %d voitures" % l.autos.size(), l.autos.size() == 30]); var v := await _aller_a(l, PackedVector2Array([Vector2(0, -32), Vector2(3.1, -26.9), Vector2(3.1, -34.6)]), 14.0); ok.append(["escalier : étage à %.2f m" % pi.global_position.y, v and absf(pi.global_position.y - 4.1) < 0.15])
	var faire := func(genre: String) -> bool:
		for a: Array in l.fiche.actions:
			if a[0] == genre: pi.quitter_pose(); pi.global_position = l.tr * (Vector3(a[1], a[2] + 0.02, a[3]) + Basis(Vector3.UP, a[4]) * Vector3(0.5, 0, -0.5)); vi._proposer(); if vi.offre.get("genre", "") == genre: vi.agir(); return true
		return false
	ok.append(["dormir", faire.call("dormir")]); for i in 190: await get_tree().process_frame
	ok.append(["réveil à %s" % jeu.heure_dite(), absf(jeu.horloge - 7.0) < 0.2 and pi.pose.is_empty()])
	for g: String in ["asseoir", "manger", "bronzer", "regarder"]: var f: bool = faire.call(g); for i in 20: await tick
	ok.append(["s'asseoir, manger, bronzer, regarder", not pi.pose.is_empty()]); vi.lever()
	ok.append(["panier", faire.call("panier")]); for i in 80: await get_tree().process_frame
	ok.append(["but", faire.call("but")]); for i in 90: await get_tree().process_frame
	ok.append(["%d but marqué" % vi._buts, vi._buts == 1]); var pl: bool = faire.call("plonger"); for i in 100: await tick
	ok.append(["plongeon : %.2f m" % pi.global_position.y, pl and pi.global_position.y < -0.9]); v = await _aller_a(l, PackedVector2Array([Vector2(2, -51), Vector2(2, -58)]), 14.0); ok.append(["sortie de l'eau : %.2f m" % pi.global_position.y, v and pi.global_position.y > 0.2])
	for g: String in ["ceet_agence", "ceet_siege", "yas_agence", "restaurant", "lounge", "paillote", "bar"]:
		var li: Array = vi.lieux.filter(func(x: Vivants.Lieu) -> bool: return x.modele == g); if li.is_empty(): ok.append([g + " absent", false]); continue
		l = li[0]; jeu.horloge = 22.0 if g == "lounge" else 19.5 if g == "bar" else 9.0 if l.genre in ["ecole", "ceet", "yas"] else 13.0; var e: Array = l.fiche.entrees[0]; pi.pose = {}; pi.global_position = l.tr * Vector3(e[0], 0.05, e[1]); vi._charger(pi.global_position); await tick; vi._charger(pi.global_position); await tick; vi._charger(pi.global_position); for i in 3: await get_tree().process_frame
		var but := Vector2.INF; if not l.fiche.actions.is_empty(): but = Vector2(l.fiche.actions[0][1], l.fiche.actions[0][3])
		else: for q: Array in l.fiche.postes: if q[4] == "table" and q[2] > -11: but = Vector2(q[0], q[2]); break
		var c: Array = vi.chemin(l, "essai", Vector2(e[0], e[1]), but); var p: PackedVector2Array = c[0]; p.remove_at(p.size() - 1); var arrive := await _aller_a(l, p, 32.0); vi._proposer()
		if vi.offre.is_empty(): print("   personne au repos : ", l.hotes.filter(func(h: Vivants.Hote) -> bool: return h.g.pos.distance_to(pi.corps.pos) < 1.6).map(func(h: Vivants.Hote) -> Array: return [h.role, h.la, h.bouge]))
		for i in 300: if vi.offre.is_empty(): await tick; vi._proposer()
		var n := l.hotes.filter(func(h: Vivants.Hote) -> bool: return h.la).size(); var loin: Vector3 = l.inv * pi.global_position; ok.append(["%s : entré (%.0f m), %d personnes, geste « %s »" % [g, c[1][c[1].size() - 1], n, vi.offre.get("texte", "")], arrive and n > 2 and not vi.offre.is_empty()])
		if not arrive: print("   bloqué en ", loin, " vers ", but)
		if l.genre in ["restaurant", "lounge", "paillote", "maquis"]:
			var libre: Array = l.hotes.filter(func(h: Vivants.Hote) -> bool: return h.role in ["table", "comptoir", "salon"] and not h.la); if libre.is_empty(): continue
			var h: Vivants.Hote = libre[0]; pi.pose = {}; pi.global_position = l.tr * (h.p + Basis(Vector3.UP, h.cap) * Vector3(0.4, 0, 0.5)); await get_tree().process_frame; vi.offre = {texte = "", genre = "place", lieu = l, hote = h, ou = h.p, cap = h.cap, extra = h.assise}; vi.agir(); var ar: int = jeu.missions.argent; var ouvert := vi._menu.visible; vi.touche(1); for i in 200: await get_tree().process_frame
			ok.append(["%s : carte, plat servi, payé %d" % [g, ar - jeu.missions.argent], ouvert and ar > jeu.missions.argent and pi.pose.get("objet", "") != ""]); vi.lever()
	l = vi.villa; pi.global_position = l.tr * Vector3(-36, 0.05, -20); vi._charger(pi.global_position); await tick; vi._charger(pi.global_position)
	for i in 45: await tick
	var a: Array = l.autos[2]; pi.global_position = l.tr * Vector3(a[3][0] + 2.3, 0.05, a[3][1]); vi._charger(pi.global_position); vi._proposer(); var auto: bool = vi.offre.get("genre", "") == "auto"; var w := get_viewport().get_world_3d().direct_space_state; var ga: Transform3D = a[2].global_transform; var qs := PhysicsRayQueryParameters3D.create(ga * Vector3(1.7, 0.7, 0), ga * Vector3(0, 0.7, 0), 7); ok.append(["voiture du garage solide", not w.intersect_ray(qs).is_empty()])
	if auto: vi.agir()
	for i in 420: if pi.actif: await tick
	ok.append(["prendre %s au garage" % a[0].nom, auto and not pi.actif and jeu.voiture.fiche.cle == a[0].cle]); var o: Vector3 = jeu.voiture.global_position; jeu.set_physics_process(false); jeu.voiture.gaz = 0.5; for i in 60: await tick
	ok.append(["elle roule (%.1f m)" % o.distance_to(jeu.voiture.global_position), o.distance_to(jeu.voiture.global_position) > 1.0]); var rate := 0
	for x: Array in ok: print("ok   " if x[1] else "RATÉ ", x[0]); rate += 0 if x[1] else 1
	print("intérieurs : %d / %d" % [ok.size() - rate, ok.size()]); get_tree().quit()

## Chaque bâtiment photographié de face, des côtés, de dos et d'en haut, à plat, avec ses ombres : textures/facades.png (transparence : 0 vide, 0,5 couleur du modèle, 1 couleur propre à chaque maison) et donnees/facades.json.
func _facades(dossier: String) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/lome.json")); var F: Dictionary = jeu.quartier.fiches; var FL: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://donnees/loin.json"))
	jeu.process_mode = Node.PROCESS_MODE_DISABLED; jeu.visible = false; RenderingServer.render_loop_enabled = true; var fiches := {}; var bandes := []
	var inc := FileAccess.get_file_as_string("res://shaders/bati.gdshaderinc"); inc = inc.replace("\"commun.gdshaderinc\"", "\"res://shaders/commun.gdshaderinc\""); var masque := Shader.new(); masque.code = "shader_type spatial;\nrender_mode cull_disabled, unshaded;\n" + inc.replace("ALBEDO = c; ROUGHNESS = ru;", "c = vec3(m == 1 ? 1.0 : 0.0); em = vec3(0.0); ALBEDO = c; ROUGHNESS = ru;").replace("EMISSION = em + lisere(NORMAL, VIEW, VIEW_MATRIX) * (c + 0.03) * 0.55 * (1.0 - 0.7 * nuit);", "")
	var noir := ShaderMaterial.new(); noir.shader = Shader.new(); noir.shader.code = "shader_type spatial;\nrender_mode cull_disabled, unshaded;\nvoid fragment() { ALBEDO = vec3(0.0); }"
	for k: String in d.facades:
		if k.get_slice("_", 0) in ["cocotier", "palmier", "parasol", "etal", "kiosque", "pirogue", "conteneurs", "manguier", "flamboyant", "v", "moto", "haie", "panneau", "poteau", "lampe", "feu"]: fiches[k] = [0, 0, 0, 0, 0, 0, 0, 0, 0]; continue
		var f: Array = F[k]; var l := Vector3(f[2] - f[0], f[4], f[3] - f[1]); var o := Vector3((f[0] + f[2]) / 2, 0, -(f[1] + f[3]) / 2); var s := minf(5.0, minf(236.0 / l.y, 150.0 / maxf(l.x, l.z))); var pente: bool = FL[k].pente == 1 and not k.begins_with("villa_")
		var vues := [[Vector3(0, 0, 1), l.x, l.y, l.z], [Vector3(1, 0, 0), l.z, l.y, l.x], [Vector3(0, 0, -1), l.x, l.y, l.z], [Vector3(-1, 0, 0), l.z, l.y, l.x], [Vector3(0, 1, 0), l.x, l.z, l.y]]; var vp := []
		for v: Array in vues:
			for passe in 2:
				var sv := SubViewport.new(); var t := Vector2i(ceili(v[1] * s) + 8, ceili(v[2] * s) + 8); sv.size = t * 3; sv.own_world_3d = true; sv.transparent_bg = true; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
				var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.50, 0.62, 0.78); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color.WHITE; e.ambient_light_energy = 0.34; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; var we := WorldEnvironment.new(); we.environment = e; sv.add_child(we)
				var mm: MultiMesh = jeu.quartier._paquet(Matieres.maille(k)); mm.instance_count = 1; mm.set_instance_transform(0, Transform3D(Basis(), -o)); mm.set_instance_color(0, Color.WHITE); mm.set_instance_custom_data(0, Color(1, 1, 1, 0)); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; sv.add_child(mi)
				if passe:
					var me: Mesh = mm.mesh.duplicate(); mm.mesh = me
					for i in me.get_surface_count():
						var m: Material = me.surface_get_material(i); var n: ShaderMaterial = noir
						if m is ShaderMaterial and m.shader.resource_path.ends_with("bati.gdshader"): n = m.duplicate(); n.shader = masque
						me.surface_set_material(i, n)
				var c := Camera3D.new(); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.keep_aspect = Camera3D.KEEP_HEIGHT; c.size = t.y / s; sv.add_child(c); var mil := Vector3(0, l.y / 2, 0); var haut := Vector3(0, 0, -1) if v[0].y > 0 else Vector3.UP
				# le coin haut gauche de l'image, à 4 points du bord, tombe exactement sur le coin du bâtiment
				var droite: Vector3 = haut.cross(v[0]); mil += droite * (t.x - 8 - v[1] * s) / 2 / s - haut * (t.y - 8 - v[2] * s) / 2 / s
				c.look_at_from_position(mil + v[0] * (v[3] / 2 + 20.0), mil, haut); c.near = 1.0; c.far = 20.0 + (v[3] * 0.25 if v[0].y > 0 and not pente else v[3] + 5.0); c.current = true
				var so := DirectionalLight3D.new(); so.shadow_enabled = true; so.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; so.directional_shadow_max_distance = v[3] + 60.0; so.light_energy = 0.46; sv.add_child(so); so.look_at_from_position(Vector3.ZERO, -(v[0] + haut * 0.9 - droite * 0.55), haut); add_child(sv); vp.append(sv)
		for i in 4: await get_tree().process_frame
		await RenderingServer.frame_post_draw; var larg := 0; var ht := 0; var im := []; var debut := []; var vide := 0.0; var total := 0.0
		for i in 5:
			var x: Image = vp[i * 2].get_texture().get_image(); var y: Image = vp[i * 2 + 1].get_texture().get_image(); var t := x.get_size() / 3
			for q: Image in [x, y]: q.convert(Image.FORMAT_RGBA8); q.fix_alpha_edges(); q.resize(t.x, t.y, Image.INTERPOLATE_TRILINEAR if false else Image.INTERPOLATE_LANCZOS)
			for a in t.x: for b in t.y:
				var w := Vector2i(clampi(a, 4, t.x - 5), clampi(b, 4, t.y - 5)); var c := x.get_pixelv(w); var plein := c.a; if i < 4 and a >= 4 and b >= 4 and a < t.x - 4 and b < t.y - 4: total += 1.0; vide += 1.0 - plein
				c.a = plein * (0.5 + 0.5 * y.get_pixelv(w).r); y.set_pixel(a, b, c) if a >= 4 and b >= 4 and a < t.x - 4 and b < t.y - 4 else x.set_pixel(a, b, c)
			var fini := Image.create(t.x, t.y, false, Image.FORMAT_RGBA8)
			for a in t.x: for b in t.y: fini.set_pixel(a, b, y.get_pixel(clampi(a, 4, t.x - 5), clampi(b, 4, t.y - 5)))
			debut.append(larg); larg += t.x; ht = maxi(ht, t.y); im.append(fini)
		for sv: Node in vp: sv.queue_free()
		bandes.append([ht, larg, k, im, debut]); fiches[k] = [0, 0, snappedf(s, 0.0001), l.y, debut[1], debut[2], debut[3], debut[4], snappedf(vide / total, 0.01)]; print(k, " ", fiches[k])
	bandes.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0]); var L := 2048; var rangs := [] # rangées : [y, x suivant, hauteur]
	var bas := 0
	for b: Array in bandes:
		var mis := false
		for r: Array in rangs:
			if r[1] + b[1] <= L: fiches[b[2]][0] = r[1]; fiches[b[2]][1] = r[0]; r[1] += b[1]; mis = true; break
		if not mis: fiches[b[2]][1] = bas; rangs.append([bas, b[1], b[0]]); bas += b[0]
	var H := ceili(bas / 64.0) * 64; var pl := Image.create(L, H, false, Image.FORMAT_RGBA8)
	for b: Array in bandes: for i in 5: pl.blit_rect(b[3][i], Rect2i(Vector2i.ZERO, b[3][i].get_size()), Vector2i(fiches[b[2]][0] + b[4][i], fiches[b[2]][1]))
	pl.save_png(dossier + "/facades.png"); var w := FileAccess.open(dossier + "/facades.json", FileAccess.WRITE); w.store_string(JSON.stringify({"taille": [L, H], "liste": d.facades.map(func(k: String) -> Array: return fiches[k])})); w.close(); print("planche ", L, " x ", H); get_tree().quit()
func _eaux() -> Array: # [nom, point au bord, cap vers l'eau]
	var l := []; var q: Quartier = jeu.quartier
	for c: Array in [["mer", Vector3(300, 0, 300), Vector3(0, 0, 1)], ["mer à l'est", Vector3(1700, 0, -330), Vector3(0, 0, 1)], ["lagune", Vector3(960, 0, -520), Vector3(0, 0, 1)]]:
		var p: Vector3 = c[1]; var k := 0; while (q.rive(p) > 5.0 or q.rive(p) < 2.0) and k < 400: p += c[2]; k += 1
		var m := 99.0; var v := Vector3.BACK; for i in 16: var d := Vector3(sin(i * TAU / 16), 0, cos(i * TAU / 16)); if q.rive(p + d * 12.0) < m: m = q.rive(p + d * 12.0); v = d
		l.append([c[0], p, atan2(-v.x, -v.z)])
	for m: String in ["sarakawa", "hotel_tour", "patio", "ambassadors", "harmonie", "cascade", "cours_lumiere", "cours_lumiere_2"]:
		for x: Vivants.Lieu in jeu.vivants.lieux:
			if x.modele != m: continue
			for a: Array in x.fiche.actions: if a[0] == "plonger": l.append([m, x.tr * Vector3(a[1], a[2] + 0.05, a[3]), x.a + float(a[4])]); break
			break
	return l
func _au_bord(e: Array) -> void:
	var p: Vector3 = e[1]; jeu.voiture.placer(jeu.quartier.retour(p, Vector3.FORWARD)); jeu.pieton.sortir(p, e[2]); jeu.hud.a_pied(true); jeu.camera._pret = false; jeu.camera.recentrer(); await attendre(3); jeu.camera._cap = e[2]; for i in 50: jeu.camera._cap = e[2]; await get_tree().physics_frame

## Un vol complet : sortir de la porte, rouler, décoller, tourner, se poser, sortir.
func _pilotage() -> void:
	var av: Avions = jeu.avions; jeu.vie.set_process(false); var dt := 1.0 / 60.0; var voiture_: Voiture = jeu.voiture
	for ty: String in (["ligne", "jet", "helice"] if OS.get_environment("MUR") == "" else []):
		var pl: Avion = av.flotte.filter(func(x: Avion) -> bool: return x.type == ty)[0]
		if not jeu.pieton.actif: voiture_.velocity = Vector3.ZERO; jeu.pieton.sortir(pl.porte(), 0.0)
		jeu.pieton.sortir(pl.porte(), 0.0); await attendre(20); var of := av.proposer(jeu.pieton); print(ty, " proposé : ", of.get("texte", "RIEN"), " ", (jeu.pieton.global_position - pl.porte()).snapped(Vector3.ONE * 0.1), " sol ", pl.sol); av.piloter(pl); av.set_physics_process(false)
		var p0 := pl.position; for i in 60 * 14: av.commander(dt, 0, 0, 0, -1, false); await_(i)
		print("  recul : ", "%.1f m" % pl.position.distance_to(p0), " vitesse %.1f" % pl.v, " avis ", av._avis)
		av.en_piste(); var t := 0.0; while pl.sol and t < 60: av.commander(dt, 0, 1.0 if pl.v > pl.f.vr * 0.95 else 0.0, 0, 1, false); pl.vivre(dt, 50); t += dt; await_(int(t * 60))
		var s: Vector2 = av.sw(pl.position); print("  décollage en %.1f s à s=%.0f, %.0f km/h" % [t, s.x, pl.v * 3.6])
		t = 0.0; while pl.position.y < 160 and t < 60: av.commander(dt, 0, 0.7, 0, 1, false); pl.vivre(dt, 50); t += dt
		print("  160 m en %.1f s, %.0f km/h, train %.1f" % [t, pl.v * 3.6, pl.sorti]); var c0 := pl.cap; for i in 60 * 6: av.commander(dt, 1, 0, 0, 0, false)
		print("  virage de %.0f° en 6 s, hauteur %.0f" % [rad_to_deg(absf(angle_difference(c0, pl.cap))), pl.position.y])
		# finale : approche à la main
		pl.poser(Transform3D(Basis(Vector3.UP, Avions.vers(av.U)), av.m(-1500, 6, 120))); pl.marche = true; pl.sol = false; pl.v = pl.f.vr * 1.3; pl.vol_t = 40.0; pl.gaz = 0.25; var arg: int = jeu.missions.argent; t = 0.0
		while not pl.sol and t < 90 and not av._fini: var q: Vector2 = av.sw(pl.position); var h := maxf(0.0, (150.0 - q.x) * 0.075); av.commander(dt, clampf(-angle_difference(pl.cap, Avions.vers(av.U)) * 2.0 + clampf(q.y * 0.012, -0.25, 0.25), -0.6, 0.6), clampf((h - pl.position.y) * 0.06 - 0.16, -1, 1), 0, (0.6 if pl.v < pl.f.vr * 1.05 else -0.6), false); pl.vivre(dt, 50); t += dt
		s = av.sw(pl.position); print("  posé : ", pl.sol, " accident : ", av._fini, " s=%.0f w=%.0f v=%.0f gain %d" % [s.x, s.y, pl.v * 3.6, jeu.missions.argent - arg])
		t = 0.0; while pl.v > 0.1 and t < 60: av.commander(dt, 0, 0, 0, -1, true); t += dt
		print("  arrêt en %.1f s à s=%.0f" % [t, av.sw(pl.position).x]); av.set_physics_process(true); av.sortir(); await attendre(5); print("  à pied : ", jeu.pieton.actif, " pilote ", av.pilote)
	# accident contre l'aérogare
	var pj: Avion = av.flotte[0]; pj.poser(pj.place); voiture_.velocity = Vector3.ZERO; if not jeu.pieton.actif: jeu.pieton.sortir(pj.porte(), 0.0)
	await attendre(20); av.embarquer(0); await attendre(60); print("embarqué porte 21 : ", av.pilote != null); av.sortir(); await attendre(5); print("  sortie sur la passerelle, hauteur %.1f" % jeu.pieton.global_position.y); await attendre(60); print("  après une seconde %.1f" % jeu.pieton.global_position.y)
	av.piloter(pj); pj.poser(Transform3D(Basis(Vector3.UP, Avions.vers(av.N)), av.m(870, 150, 8))); pj.sol = false; pj.v = 70; pj.marche = true
	var la: Vivants.Lieu = av._aerogare()
	for i in 200:
		await get_tree().physics_frame
		if i % 15 == 0: print("   w=%.0f h=%.1f corps %s formes %d écart %.0f touche %s" % [av.sw(pj.position).y, pj.position.y, la.corps != null, la.corps.get_child_count() if la.corps else 0, la.ecart, pj.touche(av._bords())])
		if av._fini: break
	print("accident : ", av._fini, av.sw(pj.position), pj.position.y, " v ", pj.v, " pilote ", av.pilote == pj); await attendre(80); print("  à pied ", jeu.pieton.actif, " avion réparé ", pj.position.distance_to(pj.place.origin) < 1)
	print("FIN")
func await_(_i: int) -> void: pass
func _trafic() -> void:
	var av: Avions = jeu.avions; jeu.vie.set_process(false); av.set_physics_process(false); var dt := 1.0 / 30.0; var avant := {}; var t := 0.0; jeu.voiture.placer(Transform3D(Basis(), av.m(870, 420, 0.1))); await attendre(10); var haut := 0.0; var mini := INF
	for i in 30 * 1500:
		t += dt
		for vo: Avions.Vol in av.vols:
			vo.avancer(dt); vo.a.vivre(dt, 3000.0)
			if avant.get(vo, "") != vo.phase: avant[vo] = vo.phase; if t < 800: print("%4.0f s %s -> %s  s=%.0f w=%.0f h=%.0f v=%.0f" % [t, vo.a.type, vo.phase, av.sw(vo.a.position).x, av.sw(vo.a.position).y, vo.a.position.y, vo.a.v * 3.6])
			if vo.phase == "finale" and vo.s > -600: haut = vo.a.position.y
		for x in av._tous(): for y in av._tous(): if x != y and x.visible and y.visible and x.position.y < 3 and y.position.y < 3: mini = minf(mini, x.position.distance_to(y.position) - x.f.env - y.f.env)
		if i % 60 == 0:
			for vo: Avions.Vol in av.vols: if vo.phase in ["arrivee", "repousse", "depart"]: await get_tree().physics_frame; if vo.a.touche([]): print("   TOUCHE %s %s s=%.0f w=%.0f" % [vo.a.type, vo.phase, av.sw(vo.a.position).x, av.sw(vo.a.position).y])
	print("écart le plus petit entre ailes : %.1f" % mini); print("FIN")
