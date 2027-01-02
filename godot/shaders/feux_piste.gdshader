// Feux de piste et d'avion : des points de lumière tournés vers l'œil, jamais plus petits que deux points d'écran.
// COLOR : couleur ; INSTANCE_CUSTOM : genre (0 fixe, 1 dirigé vers +z, 2 éclat, 3 pente d'approche), phase ou angle, taille, force de jour
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float nuit = 0.0;
varying flat vec3 teinte;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz, v = CAMERA_POSITION_WORLD - o; float d = length(v), g = floor(INSTANCE_CUSTOM.x + 0.5), f = mix(INSTANCE_CUSTOM.w, 1.0, nuit); vec3 c = COLOR.rgb;
	if (g == 1.0) { f *= smoothstep(-0.05, 0.35, dot(normalize(MODEL_MATRIX[2].xyz), v / d)); }
	if (g == 2.0) { float t = fract(TIME * 0.83 + INSTANCE_CUSTOM.y); f *= step(t, 0.05) + step(0.12, t) * step(t, 0.17); }
	if (g == 3.0) { f *= smoothstep(0.0, 0.3, dot(normalize(MODEL_MATRIX[2].xyz), v / d)); c = mix(vec3(1.0, 0.06, 0.03), vec3(1.0, 0.95, 0.85), smoothstep(-0.0015, 0.0015, asin(v.y / d) - INSTANCE_CUSTOM.y)); }
	float px = 2.0 * d / (VIEWPORT_SIZE.y * abs(PROJECTION_MATRIX[1][1])); float r = max(INSTANCE_CUSTOM.z * (1.0 + 0.7 * nuit), px * 2.4); f *= 1.0 - smoothstep(1800.0, 3200.0, d);
	teinte = c * f; vec4 p = VIEW_MATRIX * vec4(o, 1.0); p.xyz *= 1.0 - min(0.6 / max(d, 1.0), 0.5); p.xy += VERTEX.xy * r * 2.0; POSITION = PROJECTION_MATRIX * p; if (f < 0.01) { POSITION = vec4(2.0, 2.0, 2.0, 1.0); }
}
void fragment() { float a = length(UV - 0.5) * 2.0; ALBEDO = teinte * (smoothstep(0.34, 0.16, a) * 1.6 + pow(max(0.0, 1.0 - a), 2.2) * 0.75 * (0.35 + 0.65 * nuit)); }
