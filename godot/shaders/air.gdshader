// L'air de la ville, posé sur toute l'image d'après la profondeur : poussière en volume, rayons du soleil entre les murs, ombre dans chaque recoin.
shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
uniform sampler2D profondeur : hint_depth_texture, filter_nearest, repeat_disable; uniform sampler2D grain : filter_linear, repeat_enable;
global uniform vec3 soleil_dir;
uniform vec3 clair : source_color = vec3(1.0, 0.75, 0.45); uniform vec3 sombre : source_color = vec3(0.6, 0.4, 0.3);
uniform float dense = 0.006; uniform float haut = 9.0; uniform float recoins = 1.0; uniform float rais = 1.0; uniform vec4 astre = vec4(0.5, 0.5, 0.0, 0.0); // place du soleil à l'écran, puis présence
void vertex() { POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
vec3 lieu(vec2 uv, float d, mat4 ip) {
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 p = ip * vec4(vec3(uv, d) * 2.0 - 1.0, 1.0);
#else
	vec4 p = ip * vec4(uv * 2.0 - 1.0, d, 1.0);
#endif
	return p.xyz / p.w;
}
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
#define VIDE(d) step(0.999999, d)
#else
#define VIDE(d) step(d, 0.000001)
#endif
void fragment() {
	vec2 uv = SCREEN_UV; float z = textureLod(profondeur, uv, 0.0).r, ciel = VIDE(z), al = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))); vec3 p = lieu(uv, z, INV_PROJECTION_MATRIX); float d = length(p);
	float ao = 0.0;
	if (recoins > 0.0 && ciel < 0.5 && d < 90.0) { // recoins : douze points autour de chaque pixel, seuls comptent ceux qui dépassent devant la surface
		vec3 n = normalize(cross(dFdx(p), dFdy(p))); if (dot(n, p) > 0.0) { n = -n; } float r = clamp(0.55 * PROJECTION_MATRIX[1][1] / d, 0.006, 0.16), as = VIEWPORT_SIZE.y / VIEWPORT_SIZE.x;
		for (int i = 0; i < 12; i++) { float f = (float(i) + 0.35 + 0.5 * al) / 12.0, a = float(i) * 2.39996 + al * 1.6; vec2 u = uv + vec2(cos(a) * as, sin(a)) * r * sqrt(f); vec3 q = lieu(u, textureLod(profondeur, u, 0.0).r, INV_PROJECTION_MATRIX) - p; float l = dot(q, q); ao += max(dot(q, n) - 0.02 - 0.0025 * d, 0.0) / (l + 0.06) * smoothstep(2.6, 0.4, l); }
		ao = clamp(ao / 12.0 * 1.9, 0.0, 0.72) * recoins * smoothstep(90.0, 45.0, d);
	}
	float ra = 0.0; vec2 vs = astre.xy - uv; if (astre.z * rais > 0.0) { for (int i = 0; i < 12; i++) { float f = (float(i) + al) / 12.0; vec2 u = uv + vs * f * 0.92; ra += u.x < 0.0 || u.x > 1.0 || u.y < 0.0 || u.y > 1.0 ? 0.5 : VIDE(textureLod(profondeur, u, 0.0).r); } ra /= 12.0; }
	vec3 dv = (INV_VIEW_MATRIX * vec4(normalize(p), 0.0)).xyz, o = CAMERA_POSITION_WORLD; float lo = mix(min(d, 420.0), 420.0, ciel), od = 0.0, pas = lo / 7.0;
	for (int i = 0; i < 7; i++) { float t = (float(i) + al) * pas; vec3 q = o + dv * t; float n = textureLod(grain, (q.xz + vec2(q.y * 1.7) - vec2(0.82, 0.57) * TIME * 3.0) / 5200.0, 0.0).r * 0.6 + textureLod(grain, (q.xz - q.y - vec2(0.82, 0.57) * TIME * 5.0) / 1700.0, 0.0).r * 0.4; od += exp(-max(q.y, 0.0) / haut) * (0.35 + 1.9 * smoothstep(0.32, 0.72, n)); }
	float s = max(dot(dv, soleil_dir), 0.0), br = 1.0 - exp(-od * pas * dense), hg = 0.16 * s * s + 0.84 * pow(s, 14.0); vec3 c = mix(sombre, clair, clamp(0.18 + 0.82 * hg * mix(1.0, ra * 1.25, astre.z), 0.0, 1.0));
	float jet = astre.z * rais * ra * ra * pow(s, 9.0) * 0.42; float a = 1.0 - (1.0 - br) * (1.0 - jet); c = mix(c, clair * 1.25, jet / max(a, 0.001)); // rayons : la lumière reste dans l'air, même devant une façade à l'ombre
	float t = (1.0 - a) * (1.0 - ao); ALPHA = 1.0 - t; ALBEDO = c * a / max(1.0 - t, 0.001);
}
