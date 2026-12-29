// Passants : la marche est calculée par la carte graphique. UV2 = membre et tissu. INSTANCE_CUSTOM = décalage, allure, graine, teint
shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "commun.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
varying flat vec4 tt; varying flat float tissu; varying vec3 loc;
void vertex() {
	float m = floor(UV2.x * 8.0 + 0.5); tissu = floor((1.0 - UV2.y) * 8.0 + 0.5); tt = INSTANCE_CUSTOM; loc = VERTEX; float al = tt.y, ph = TIME * (5.2 + al * 2.6) + tt.x * 6.283, s = sin(ph) * min(al, 1.6), k = 0.0, y0 = 0.9;
	if (m == 1.0) { k = s * 0.55; } else if (m == 2.0) { k = -s * 0.55; } else if (m == 3.0) { k = -s * 0.6 - 0.05; y0 = 1.38; } else if (m == 4.0) { k = s * 0.6 - 0.05; y0 = 1.38; } else if (m == 5.0) { VERTEX.z += s * 0.09 * (1.0 - VERTEX.y); }
	if (k != 0.0) { float c = cos(k), n = sin(k); vec2 p = vec2(VERTEX.y - y0, VERTEX.z); VERTEX.y = y0 + p.x * c - p.y * n; VERTEX.z = p.x * n + p.y * c; }
	VERTEX.y += abs(cos(ph)) * 0.035 * min(al, 1.5) + (1.0 - min(al, 1.0)) * 0.006 * sin(TIME * 1.6 + tt.x * 6.0);
}
vec3 pal(float h) { h = fract(h) * 9.0; return h < 1.0 ? vec3(0.86, 0.84, 0.78) : h < 2.0 ? vec3(0.13, 0.30, 0.56) : h < 3.0 ? vec3(0.66, 0.14, 0.12) : h < 4.0 ? vec3(0.90, 0.66, 0.12) : h < 5.0 ? vec3(0.12, 0.42, 0.30) : h < 6.0 ? vec3(0.42, 0.17, 0.44) : h < 7.0 ? vec3(0.84, 0.40, 0.12) : h < 8.0 ? vec3(0.30, 0.55, 0.72) : vec3(0.20, 0.20, 0.23); }
void fragment() {
	vec3 c = COLOR.rgb; if (c.r > 0.05 && c.r < 0.14 && c.b < 0.03) { c *= 0.55 + 0.9 * tt.w; } // teint de peau
	if (c.r > 0.9 && c.g > 0.9) {
		if (tissu == 1.0) { c = lin(pal(tt.z)); float r = step(0.72, fract(tt.z * 37.0)); c = mix(c, vec3(0.75), r * step(0.5, fract(loc.y * 11.0)) * 0.8); }
		else { // pagne wax : motifs ronds et losanges
			vec3 a = lin(pal(tt.z * 3.7 + 0.13)), b = lin(pal(tt.z * 7.3 + 0.41)), d = lin(pal(tt.z * 5.1 + 0.77)); vec2 q = vec2(atan(loc.x, loc.z) * 1.9, loc.y * 6.0); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = fract(q) - 0.5; float l = length(f); c = mix(a, b, smoothstep(0.36, 0.33, l)); c = mix(c, d, smoothstep(0.21, 0.18, l)); c = mix(c, b, step(abs(f.x) + abs(f.y), 0.10)); }
	}
	ALBEDO = c * (0.9 + 0.2 * bruit(grain, loc.xy * 30.0)); ROUGHNESS = 0.9; if (!FRONT_FACING) { NORMAL = -NORMAL; }
}
