shader_type spatial;
render_mode cull_disabled;
#include "decor.gdshaderinc"
void fragment() { // vitres : reflètent la rue le jour, s'allument la nuit
	ALBEDO = COLOR.rgb * 0.45; METALLIC = 0.55; ROUGHNESS = 0.06; SPECULAR = 0.9; vec3 c = floor(monde / vec3(1.7, 3.3, 1.7)); float h = fract(sin(dot(c, vec3(12.7, 78.2, 37.7))) * 4375.5); EMISSION = step(0.52, h) * mix(vec3(1.0, 0.62, 0.26), vec3(0.45, 0.75, 1.0), step(0.88, h)) * 1.6 * nuit;
}
