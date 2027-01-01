# Repeint les façades des bâtiments lointains. À lancer après ville_lome.py et grandir.py, quand la liste ou l'allure des bâtiments change.
# Usage : sh outils/facades.sh <godot> <dossier temporaire>
cd "$(dirname "$0")/../godot"; "$1" --path . --rendering-method gl_compatibility --resolution 320x180 -- essai "$2" facades 0 Jour && cp "$2/facades.png" textures/ && cp "$2/facades.json" donnees/
