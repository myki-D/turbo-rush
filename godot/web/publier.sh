#!/bin/sh
# Prépare la version web : export Godot, puis compression serrée (web/paquet.py). Usage : web/publier.sh <godot>
cd "$(dirname "$0")/.." && rm -rf export/web export/page && mkdir -p export/web export/page && "$1" --headless --path . --export-release Web 2>&1 | grep -E "ERROR|WARNING"
"$1" --headless --path . --script res://essais/paquets.gd 2>&1 | grep ERROR
cp export/web/index.html export/web/index.js export/web/index.audio.worklet.js export/web/index.audio.position.worklet.js export/web/index.icon.png export/web/index.apple-touch-icon.png export/page/
python3 web/paquet.py || exit 1
ls -l export/page
