# Lomé Driving sur Unreal Engine 5

1. `Sources/` doit contenir `modeles`, `sol`, `textures`, `voitures` et `placements.json` (`python outils/vers_unreal.py unreal/Sources`, ou l'archive toute faite).
2. Ouvrir `LomeDriving.uproject` et choisir la version d'Unreal.
3. En bas de l'éditeur, champ **Cmd** : `py construire.py quartier` (essai), puis `py construire.py` (toute la ville).

Repère : fichier (x, y haut, z sud, mètres) → Unreal (x, z, y haut, centimètres) ; lacet = −lacet du jeu. `construire.py` le vérifie avant de poser la ville.
Données par exemplaire : 0-2 teinte, 3 hasard. Matières : une mère `M_Lome`, une `MI_<genre>` par surface ; pour passer à Megascans, changer `Couleur` et `Relief` dans la `MI_`.
