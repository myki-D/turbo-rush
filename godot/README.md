# Lomé Driving — prototype Godot

Les 11 voitures dans Lomé (3,5 × 2,8 km, rues et 327 lieux réels, échelle réduite), trois heures du jour. Le jeu web reste dans `../index.html`.

**Ouvrir :** Godot 4.8 → Importer → `godot/project.godot` → F5.

| | Clavier | Manette |
|---|---|---|
| Conduire | flèches ou ZQSD | gâchettes + stick gauche |
| Nitro / dérapage | Maj / Espace | A / B |
| Vue / remise en route | C / R | Y / X |
| Menu des voitures / voiture suivante | V / Page bas | Back / croix |
| Heure / image | N / G | menu |
| Grande carte | M (ou P, Tab) | menu |
| Tourner autour de la voiture | clic droit maintenu, ou double clic | — |
| Images par seconde / son | F / B | menu |
| Menu | Échap | Start |

**Modifier la ville**
- Les rues, l'eau et les lieux : `outils/reel/` (données réelles déjà choisies), puis `python3 outils/loin.py` et `python3 outils/ville_lome.py`.
- Un modèle : `python outils/lome.py <nom>` (Blender en module), défini dans `outils/lome.py`, `lome_lieux.py` ou `lome_vie.py`.
- Les matières : `outils/matieres_photo.py`. Les conducteurs de zem : `outils/cavaliers.py`.

**Modifier une voiture :** la changer dans `../outils/voitures_sapy.py`, puis `python outils/vers_godot.py voitures`. Les images du menu se refont avec `godot --path . -- essai "$PWD/vignettes" vignettes`.

**Fabriquer l'appli :** Projet → Exporter → Windows ou Android. Les fichiers vont dans `export/` (non suivi par Git).

**Essais automatiques :** `godot --headless --path . --fixed-fps 60 -- essai . physique` (conduite), `voitures` (les 11) ou `entrees` (commandes).

**Crédits**
- Rues, eau et terrains : © les contributeurs d'OpenStreetMap, licence ODbL, par Overture Maps. Lieux : Overture Maps Foundation. Les données dérivées (`outils/reel/`, `godot/donnees/lome.*`) restent sous ODbL.
- Photos de matières : Poly Haven (CC0). Corps humains : MakeHuman (CC0).
- Les noms des lieux sont écrits en simple texte peint : aucun logo, aucun lien avec les entreprises citées.
