shader_type spatial;
// Voile d'une roue lancée : la part couverte à chaque rayon, avec de légères traînées qui dérivent.
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
uniform float flou = 0.0;
uniform vec4 finition : source_color = vec4(0.0);
uniform vec3 led : source_color = vec3(0.1, 0.7, 1.0);
uniform float arc = 1.0;
uniform float eclat = 1.6;
uniform float derive = 0.0;
varying vec3 p;
vec3 teinte(float h) { return clamp(abs(fract(h + vec3(0.0, 0.667, 0.333)) * 6.0 - 3.0) - 1.0, 0.0, 1.0); }
void vertex() { p = VERTEX; }
void fragment() {
	float a = atan(p.z, p.y); float s = 0.5 + 0.5 * sin(a * 5.0 + derive); float s2 = 0.5 + 0.5 * sin(a * 11.0 - derive * 1.7);
	ALBEDO = mix(COLOR.rgb, finition.rgb, UV.x * finition.a); METALLIC = 0.8; ROUGHNESS = 0.36;
	ALPHA = clamp(pow(COLOR.a, 0.6) * (0.84 + 0.24 * s * s + 0.08 * s2), 0.0, 0.97) * flou;
	vec3 l = mix(led, teinte(a / 6.28318 * 2.0 + length(p.yz) * 3.0 - TIME * 0.5), arc); EMISSION = l * eclat * 2.2 * UV.y;
}
