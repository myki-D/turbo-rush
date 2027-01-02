# Lancé par Unreal à l'ouverture du projet : remet le réglage choisi avec fluide.py, une fois l'éditeur prêt.
import unreal
def _remettre():
    import fluide
    m = fluide.lu()
    if not m: return
    etat = {"n": 0}
    def image(_dt):
        etat["n"] += 1
        if etat["n"] == 120: unreal.unregister_slate_post_tick_callback(etat["h"]); fluide.appliquer(m); unreal.log(f"LOMÉ  réglage « {m} » remis")
    etat["h"] = unreal.register_slate_post_tick_callback(image)
_remettre()
