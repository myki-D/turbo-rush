extends SceneTree
## Un petit paquet par voiture pour la version web, téléchargé quand on la choisit. godot --headless --path . --script res://essais/paquets.gd
func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://export/voitures")
	for f in DirAccess.get_files_at("res://modeles/voitures"):
		if not f.ends_with(".glb.import") or f == "t2.glb.import": continue
		var ch := "res://modeles/voitures/" + f; var c := ConfigFile.new(); c.load(ch); var p := PCKPacker.new(); p.pck_start("res://export/voitures/%s.pck" % f.get_slice(".", 0)); p.add_file(ch, ch); var d: String = c.get_value("remap", "path"); p.add_file(d, d)
		var h := "res://modeles/habitacles/" + f; if c.load(h) == OK: p.add_file(h, h); d = c.get_value("remap", "path"); p.add_file(d, d)
		p.flush()
	var l := PCKPacker.new(); l.pck_start("res://export/voitures/lieux.pck") # le garage et les pièces où l'on entre, sauf la villa
	for f in DirAccess.get_files_at("res://modeles/kit"):
		if not f.ends_with(".glb.import") or not (f.begins_with("g_") or f.begins_with("i_") or f.begins_with("q_")) or f == "i_villa.glb.import": continue
		var ch := "res://modeles/kit/" + f; var c := ConfigFile.new(); c.load(ch); l.add_file(ch, ch); var d: String = c.get_value("remap", "path"); l.add_file(d, d)
	l.flush(); quit()
