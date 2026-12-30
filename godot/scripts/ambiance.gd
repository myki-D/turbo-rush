class_name Ambiance extends Node3D
## Ce qu'on entend : la radio de bord, le marché, le moteur des voisins. Musiques composées par calcul (outils/radio.py).
const STATIONS := [["Éteinte", ""], ["Lagune FM", "radio_highlife"], ["Cocotier FM", "radio_afro"], ["Plage FM", "radio_zouk"]]
var jeu: Node3D
var station := 0
var _radio := AudioStreamPlayer.new()
var _marche := AudioStreamPlayer.new()
var _voisin := AudioStreamPlayer3D.new()
var _halles := PackedVector2Array()
var _t := 0.0
var _vol := 0.0
var _qui: Vie.Vehicule

func _ready() -> void:
	_radio.volume_db = -13; add_child(_radio); _marche.stream = Meteo.boucle("marche"); _marche.volume_db = -60; add_child(_marche)
	_voisin.stream = Meteo.boucle("moteur"); _voisin.unit_size = 5; _voisin.max_distance = 60; _voisin.volume_db = -60; add_child(_voisin)
	for l: Array in jeu.quartier.lieux: if l[3] in ["marche", "halle", "gare"]: _halles.append(Vector2(l[1], l[2]))
	regler(station)

func regler(i: int) -> void:
	station = posmod(i, STATIONS.size()); _radio.stop(); if station: _radio.stream = Meteo.boucle(STATIONS[station][1]); _radio.play(randf() * 8.0)
func nom() -> String: return STATIONS[station][0]

func suivre(dt: float) -> void:
	var p := Vector2(jeu.voiture.global_position.x, jeu.voiture.global_position.z); _t -= dt
	if _t <= 0:
		_t = 0.3; var d := INF; for h in _halles: d = minf(d, p.distance_to(h))
		_vol = clampf(1.0 - (d - 15.0) / 105.0, 0.0, 1.0) * (0.25 if jeu.nuit > 0.8 else 1.0); _qui = null; var m := 40.0
		for a: Vie.Vehicule in jeu.vie._autos: var e := a.pos.distance_to(p); if e < m: m = e; _qui = a
	var db := linear_to_db(maxf(_vol * _vol * 0.5, 0.0005)); _marche.volume_db = lerpf(_marche.volume_db, db, minf(1, dt * 2)); if (_marche.volume_db > -50) != _marche.playing: _marche.playing = not _marche.playing
	if _qui:
		_voisin.global_position = Vector3(_qui.pos.x, 0.6, _qui.pos.y); var zem := _qui.modele.begins_with("v_zem"); _voisin.pitch_scale = clampf((1.5 if zem else 0.62 if _qui.demi > 3 else 0.95) * (0.62 + _qui.v * 0.05), 0.3, 3.0); _voisin.volume_db = lerpf(_voisin.volume_db, -5.0 if zem else -9.0, minf(1, dt * 4))
		if not _voisin.playing: _voisin.play()
	elif _voisin.playing: _voisin.stop(); _voisin.volume_db = -60
