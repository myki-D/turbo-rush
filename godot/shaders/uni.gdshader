shader_type spatial;
render_mode cull_disabled;
#include "decor.gdshaderinc"
void fragment() { float g = nuage(grain, monde.xz * 3.0 + monde.y * 2.0); ALBEDO = COLOR.rgb * (0.86 + 0.28 * g); ROUGHNESS = 0.78; SPECULAR = 0.35; }
