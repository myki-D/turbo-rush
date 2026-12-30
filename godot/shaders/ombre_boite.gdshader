// Ombre des bâtiments : une boîte par bâtiment, un seul dessin pour toute la ville. Seule la face opposée au soleil porte l'ombre, pour ne pas assombrir la façade.
shader_type spatial;
render_mode cull_front, unshaded;
void vertex() { float k = floor(INSTANCE_CUSTOM.z); if ((k == 0.0 || k == 2.0) && VERTEX.y > 0.7) { if (VERTEX.y > 0.9) { VERTEX.xz *= 2.5; } VERTEX.y = 1.0; } VERTEX.xz *= 0.97; }
void fragment() { ALBEDO = vec3(0.0); }
