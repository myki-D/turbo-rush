shader_type spatial;
// Jantes et disques de frein. Les branches s'effacent par un tramage quand la roue tourne vite : le voile flou prend leur place.
render_mode cull_disabled, shadows_disabled;
uniform float flou = 0.0;
uniform vec4 finition : source_color = vec4(0.0);
uniform vec3 led : source_color = vec3(0.1, 0.7, 1.0);
uniform float arc = 1.0; // 1 : les couleurs défilent
uniform float eclat = 1.6;
uniform float chaud = 0.0;
uniform bool disque = false;
varying vec3 p;
varying vec2 br;
vec3 teinte(float h) { return clamp(abs(fract(h + vec3(0.0, 0.667, 0.333)) * 6.0 - 3.0) - 1.0, 0.0, 1.0); }
void vertex() { p = VERTEX; br = UV2; }
void fragment() {
	if (flou > 0.01 && br.x > 0.5 && fract(52.98 * fract(dot(FRAGCOORD.xy, vec2(0.0671, 0.00584)))) < flou) discard;
	float r = length(p.yz), a = atan(p.z, p.y) / 6.28318;
	ALBEDO = mix(COLOR.rgb, finition.rgb, COLOR.a * finition.a); METALLIC = UV.x; ROUGHNESS = UV.y;
	if (br.y > 0.5) { vec3 l = mix(led, teinte(a + r * 1.5 - TIME * 0.35), arc); float onde = 0.55 + 0.45 * sin((a * 2.0 + r * 5.0 - TIME * 1.1) * 6.28318); ALBEDO = l * 0.3; EMISSION = (l * 0.9 + 0.1) * eclat * (0.4 + onde); }
	if (disque) { // perçages en arc et rougeur
		float k = a * 24.0 + r * 30.0; vec2 q = vec2(fract(k) - 0.5, fract(r * 34.0) - 0.5) * vec2(r * 0.262, 0.0294); float t = r > 0.09 && r < 0.172 ? smoothstep(0.0046, 0.0034, length(q)) : 0.0;
		ALBEDO *= 1.0 - 0.9 * t; ROUGHNESS = mix(ROUGHNESS, 0.9, t); EMISSION = vec3(1.0, 0.16, 0.02) * chaud * chaud * 1.3 * smoothstep(0.08, 0.13, r) * (1.0 - 0.6 * t); }
}
