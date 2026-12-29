shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
#define PLANTE
#include "decor.gdshaderinc"
void fragment() { // la lumière traverse la feuille
	vec3 c = COLOR.rgb * vec3(1.0, 0.82, 0.9) * (0.62 + 0.6 * bruit(grain, monde.xz * 5.0 + monde.y * 3.0)); ALBEDO = c; ROUGHNESS = 0.55; SPECULAR = 0.35; BACKLIGHT = c * vec3(1.1, 1.0, 0.35) * 0.7; if (!FRONT_FACING) { NORMAL = -NORMAL; }
}
