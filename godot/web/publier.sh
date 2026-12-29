#!/bin/sh
# Prépare la version web : export Godot, puis compression des deux gros fichiers. Usage : web/publier.sh <godot>
cd "$(dirname "$0")/.." && rm -rf export/web export/page && mkdir -p export/web export/page && "$1" --headless --path . --export-release Web 2>&1 | grep -E "ERROR|WARNING"
"$1" --headless --path . --script res://essais/paquets.gd 2>&1 | grep ERROR
cp export/web/index.html export/web/index.js export/web/index.audio.worklet.js export/web/index.audio.position.worklet.js export/web/index.icon.png export/web/index.apple-touch-icon.png export/page/
gzip -9 -c export/web/index.wasm > export/page/moteur.bin & gzip -6 -c export/web/index.pck > export/page/ville.bin &
for f in export/voitures/*.pck; do gzip -9 -c "$f" > "export/page/voiture-$(basename "$f" .pck).bin" & done; wait
ls -l export/page
