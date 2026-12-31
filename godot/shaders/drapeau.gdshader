// Drapeau du Togo sur la voiture : le tissu ondule avec la vitesse et s'allume quand le soleil passe derrière.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
#include "commun.gdshaderinc"
uniform float elan = 0.0; uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
varying float pli;
void vertex() { // UV.x : de la hampe au bord libre ; le tissu retombe à l'arrêt
	float u = UV.x, f = TIME * 9.0, am = u * (0.05 + 0.07 * min(elan + 0.3, 1.0)); float w = sin(u * 8.0 - f) + 0.45 * sin(u * 15.0 - f * 1.6 + UV.y * 2.5); pli = cos(u * 8.0 - f + 0.6) * u;
	VERTEX.x += w * am; VERTEX.y -= u * u * mix(0.34, 0.05, clamp(elan * 1.6, 0.0, 1.0)) + 0.02 * sin(u * 6.0 - f * 0.7) * u; VERTEX.z *= mix(0.86, 1.0, clamp(elan * 1.6, 0.0, 1.0)); NORMAL = normalize(vec3(1.0, 0.0, -(cos(u * 8.0 - f) * 8.0 + 6.75 * cos(u * 15.0 - f * 1.6)) * am * 1.1));
}
void fragment() {
	vec2 q = UV * vec2(1.618, 1.0); vec3 c = mod(floor(q.y * 5.0), 2.0) < 0.5 ? vec3(0.0, 0.30, 0.12) : vec3(0.95, 0.62, 0.0);
	if (q.x < 0.6 && q.y < 0.6) { c = vec3(0.68, 0.012, 0.035); vec2 s = q - vec2(0.3); s.y = -s.y; s.x = abs(s.x); const vec2 k1 = vec2(0.809016994, -0.587785252), k2 = vec2(-0.809016994, -0.587785252); s -= 2.0 * max(dot(k1, s), 0.0) * k1; s -= 2.0 * max(dot(k2, s), 0.0) * k2; s.x = abs(s.x); s.y -= 0.2; vec2 ba = 0.4 * vec2(0.587785252, 0.809016994) - vec2(0.0, 1.0); float he = clamp(dot(s, ba) / dot(ba, ba), 0.0, 0.2), l = length(s - ba * he) * sign(s.y * ba.x - s.x * ba.y); c = mix(c, vec3(0.86), 1.0 - smoothstep(-0.003, 0.003, l)); }
	float tr = 0.90 + 0.2 * texture(grain, UV * vec2(1.6, 1.0)).r; c *= tr * (0.80 + 0.28 * pli); ALBEDO = c * 0.8; ROUGHNESS = 0.9; BACKLIGHT = c * c * 1.6; if (!FRONT_FACING) { NORMAL = -NORMAL; }
	vec3 s2 = (VIEW_MATRIX * vec4(soleil_dir, 0.0)).xyz; EMISSION = c * soleil_col * 0.75 * pow(max(dot(-VIEW, s2), 0.0), 2.0) * (0.75 + 0.35 * pli) + lisere(NORMAL, VIEW, VIEW_MATRIX) * 0.15;
}
