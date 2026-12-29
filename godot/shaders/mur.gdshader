shader_type spatial;
render_mode cull_disabled;
#include "decor.gdshaderinc"
uniform sampler2D terre : filter_linear_mipmap_anisotropic, repeat_enable;
void fragment() { // enduit peint : grain, coulures sous les toits, terre rouge en bas
	vec2 q = abs(nl.x) > 0.6 ? loc.zy : abs(nl.y) > 0.6 ? loc.xz : loc.xy; vec4 e = texture(terre, q / 1.9), e2 = texture(terre, q / 7.0); float col = bruit(grain, vec2((loc.x + loc.z) * 4.0, loc.y * 0.35)), gr = nuage(grain, q * 1.3 + monde.xz * 0.2);
	vec3 c = COLOR.rgb * teinte.rgb * (0.80 + 0.30 * e2.b) * (0.90 + 0.2 * gr); c *= 1.0 - 0.22 * smoothstep(0.55, 0.85, col) * smoothstep(0.3, 2.5, loc.y); c = mix(c, lin(vec3(0.55, 0.36, 0.24)), (1.0 - smoothstep(0.1, 1.3, loc.y + 0.9 * gr - 0.4)) * 0.55);
	ALBEDO = c; ROUGHNESS = 0.88; SPECULAR = 0.3; vec3 n = NORMAL; vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), nl) + vec3(1e-4, 0.0, 0.0)); vec3 w = (e.r - 0.5) * 0.35 * t + (e.g - 0.5) * 0.35 * vec3(0.0, 1.0, 0.0); NORMAL = normalize(n + (VIEW_MATRIX * MODEL_MATRIX * vec4(w, 0.0)).xyz * (1.0 - smoothstep(20.0, 60.0, -VERTEX.z)));
}
