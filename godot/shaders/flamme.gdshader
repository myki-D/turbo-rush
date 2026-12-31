// Flamme de nitro : cœur blanc brûlant, langues jaunes puis orange qui s'effilochent.
shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D grain : filter_linear, repeat_enable; uniform float force = 1.0; uniform vec3 coeur : source_color = vec3(1.0, 0.86, 0.62); uniform vec3 bord : source_color = vec3(1.0, 0.33, 0.03);
varying float u; varying flat float g;
void vertex() { u = VERTEX.z; g = fract(NODE_POSITION_WORLD.x + float(INSTANCE_ID) * 0.37); float n = textureLod(grain, vec2(u * 0.05 - TIME * 0.9, g + 0.1 * VERTEX.x), 0.0).r - 0.45, m = textureLod(grain, vec2(g * 3.0 + 0.1 * VERTEX.y, u * 0.05 - TIME * 0.8), 0.0).r - 0.45; VERTEX.xy *= 1.0 + 0.8 * n * u; VERTEX.xy += vec2(m, n) * u * u * 0.22; }
void fragment() {
	float k = abs(dot(normalize(NORMAL), VIEW)), n = texture(grain, vec2(UV.x * 0.06 + g, u * 0.035 - TIME * 1.6)).r * 0.6 + texture(grain, vec2(UV.x * 0.14 - g, u * 0.09 - TIME * 2.7)).r * 0.4;
	float a = pow(k, 1.1) * smoothstep(1.0, 0.10, u + (n - 0.5) * 1.1) * force; ALBEDO = mix(bord * 3.0, coeur * 7.0, smoothstep(0.30, 0.85, a * (1.2 - u * 0.95))) ; ALPHA = clamp(a * 1.5, 0.0, 1.0);
}
