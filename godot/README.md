# Lomé Driving — prototype Godot

Les 11 voitures, un quartier (Tokoin), trois heures du jour. Le jeu web reste dans `../index.html`.

**Ouvrir :** Godot 4.8 → Importer → `godot/project.godot` → F5.

| | Clavier | Manette |
|---|---|---|
| Conduire | flèches ou ZQSD | gâchettes + stick gauche |
| Nitro / dérapage | Maj / Espace | A / B |
| Vue / remise en route | C / R | Y / X |
| Menu des voitures / voiture suivante | V / Page bas | Back / croix |
| Heure / image | N / G | menu |
| Menu | Échap | Start |

**Modifier la ville**
- Un bâtiment : ouvrir `quartiers/tokoin.tscn`, le déplacer, enregistrer.
- Un modèle : le changer dans `../outils/ville.blend`, puis `python outils/vers_godot.py kit`.
- `python outils/vers_godot.py quartier` replace tous les bâtiments : cela efface les déplacements faits à la main.

**Modifier une voiture :** la changer dans `../outils/voitures_sapy.py`, puis `python outils/vers_godot.py voitures`. Les images du menu se refont avec `godot --path . -- essai "$PWD/vignettes" vignettes`.

**Fabriquer l'appli :** Projet → Exporter → Windows ou Android. Les fichiers vont dans `export/` (non suivi par Git).

**Essais automatiques :** `godot --headless --path . --fixed-fps 60 -- essai . physique` (conduite), `voitures` (les 11) ou `entrees` (commandes).
