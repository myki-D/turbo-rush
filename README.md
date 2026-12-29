# LOMÉ DRIVING

Jeu de course en navigateur, pensé pour le téléphone : 1 à 4 joueurs sur le même écran, un joystick tactile par joueur, objets, pièges et boosts.

**Jouer :** https://myki-d.github.io/turbo-rush/

Tout le jeu tient dans `index.html` (HTML + JavaScript, aucune installation).

**Trois modes :** Histoire (7 chapitres), Course libre et Balade (conduite libre : tout le quartier est ouvert, sans tours ni chrono). Les 15 quartiers y forment une seule grande ville (5 km sur 2), reliée par des boulevards.

## Graphismes

Menu : **Auto, Léger, Beau, Ultra**. Auto s'adapte à l'appareil et baisse tout seul si le jeu ralentit.
Beau et Ultra ajoutent : reflets de la ville sur les voitures, routes en relief, flaques qui ondulent, ombres en cascades, fumée en volume, brume, chaleur, rayons du soleil et flou de mouvement.

## Modéliser la ville dans Blender

`outils/ville_procedurale.py` fabrique les maisons, immeubles, arbres et rochers, puis les range dans `index.html`.

1. Ouvrir `outils/ville.blend`, modifier les modèles de la collection **KIT** (ou en ajouter, par exemple `maison_9`), enregistrer.
2. Les remettre dans le jeu (Python avec le module `bpy`, version 4.5) :

```bash
python outils/ville_procedurale.py --depuis outils/ville.blend
```

Sans `--depuis`, le script refait tout le kit à partir du code et remplace `ville.blend`.
