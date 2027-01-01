// Autour du nageur : ronds qui s'écartent, écume près du corps et sillage derrière lui.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float allure = 0.0; uniform float nuit = 0.0; uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
void fragment() {
	vec2 p = (UV - 0.5) * 5.0; float r = length(p), b = textureLod(grain, p * 0.16 + TIME * vec2(0.05, -0.04), 0.0).r, v = clamp(allure / 2.6, 0.0, 1.0);
	float onde = pow(0.5 + 0.5 * sin((r + b * 0.25) * 9.0 - TIME * (4.0 + 3.0 * v)), 6.0) * smoothstep(2.4, 0.5, r) * smoothstep(0.15, 0.5, r) * 0.22;
	float ecume = smoothstep(0.62, 0.20, length(p * vec2(1.0, 0.62))) * smoothstep(0.35, 0.72, b + 0.25 * v) * (0.35 + 0.5 * v);
	float s = abs(abs(p.x) - 0.16 - max(p.y, 0.0) * 0.34); float sillage = v * smoothstep(0.16, 0.0, s) * smoothstep(0.0, 0.3, p.y) * smoothstep(2.4, 0.7, p.y) * (0.3 + 0.7 * b) * 0.55;
	ALBEDO = vec3(0.90, 0.96, 1.0) * mix(1.0, 0.16, nuit); ALPHA = clamp(onde + ecume + sillage, 0.0, 0.85);
}
