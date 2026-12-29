shader_type spatial;
render_mode cull_disabled;
#include "decor.gdshaderinc"
void fragment() { // tôle ondulée, un peu rouillée
	float x = loc.x * 38.0, net = 1.0 - smoothstep(0.02, 0.09, fwidth(loc.x)); NORMAL = normalize(NORMAL + axe * cos(x) * 0.5 * net); float r = smoothstep(0.55, 0.78, nuage(grain, loc.xz * 1.7 + monde.xz * 0.05)); ALBEDO = mix(COLOR.rgb * (0.85 + 0.2 * bruit(grain, loc.xz * 2.0)), lin(vec3(0.46, 0.25, 0.14)), r * 0.6); METALLIC = mix(0.55, 0.1, r); ROUGHNESS = mix(0.42, 0.9, r);
}
