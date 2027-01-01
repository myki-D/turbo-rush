// Feuillage découpé dans la planche textures/feuillage.png, éclairé comme une masse ronde et traversé par le soleil
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
#include "commun.gdshaderinc"
uniform sampler2D planche : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying flat float v;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float ph = TIME * 1.4 + o.x * 0.13 + o.z * 0.17; float ra = souffle(o.xz, TIME); vec3 vl = transpose(mat3(MODEL_MATRIX)) * vec3(VENT.x, 0.0, VENT.y); VERTEX.xz += vec2(sin(ph), cos(ph * 0.8)) * VERTEX.y * 0.008 + vl.xz * VERTEX.y * 0.045 * ra + vec2(sin(ph * 3.1 + VERTEX.x * 4.0 + VERTEX.z * 3.0), cos(ph * 3.7 + VERTEX.y * 5.0)) * (0.018 + 0.05 * ra) * step(0.3, VERTEX.y); v = fract(sin(dot(o.xz, vec2(12.98, 78.23))) * 437.58);
}
void fragment() {
	vec4 t = texture(planche, UV); vec2 d = fwidth(UV * 1024.0); float l = max(0.0, log2(max(d.x, d.y)));
	ALPHA = t.a * (1.0 + l * 0.28); ALPHA_SCISSOR_THRESHOLD = 0.45;
	vec3 c = t.rgb * COLOR.r * mix(vec3(0.92, 1.0, 0.86), vec3(1.12, 1.02, 0.80), v) * 1.15; c = max(mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 1.25), 0.0) * (0.55 + 1.9 * dot(t.rgb, vec3(0.33))); ALBEDO = c; ROUGHNESS = 0.8; BACKLIGHT = c * vec3(0.95, 0.95, 0.28) * 1.1; EMISSION = lisere(NORMAL, VIEW, VIEW_MATRIX) * c * 0.9;
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
}
