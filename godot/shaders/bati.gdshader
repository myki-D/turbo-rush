// Toute la ville bâtie en une seule matière. UV2.x donne le numéro (voir IDS dans outils/lome.py), les sommets donnent la couleur.
shader_type spatial;
render_mode cull_disabled;
#define LEGER
#define PIECES
#include "bati.gdshaderinc"
