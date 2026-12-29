extends SceneTree
## Un petit paquet par voiture pour la version web, téléchargé quand on la choisit. godot --headless --path . --script res://essais/paquets.gd
func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://export/voitures")
	for f in DirAccess.get_files_at("res://modeles/voitures"):
		if not f.ends_with(".glb.import") or f == "t2.glb.import": continue
		var ch := "res://modeles/voitures/" + f; var c := ConfigFile.new(); c.load(ch); var p := PCKPacker.new(); p.pck_start("res://export/voitures/%s.pck" % f.get_slice(".", 0)); p.add_file(ch, ch); var d: String = c.get_value("remap", "path"); p.add_file(d, d); p.flush()
	quit()
