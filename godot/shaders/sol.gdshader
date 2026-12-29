// Tout le sol du quartier en une seule surface : routes, bordures, trottoirs, terre.
// Les fissures et nids-de-poule sont creusés par occlusion parallaxe, les flaques reflètent la ville.
shader_type spatial;
#include "commun.gdshaderinc"
uniform sampler2D carte : filter_linear, repeat_disable;
uniform sampler2D relief : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bitume : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D terre : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec2 origine; uniform vec2 etendue; uniform float longueur = 2000.0;
uniform vec3 bordure1 : source_color = vec3(0.04, 0.31, 0.53); uniform vec3 bordure2 : source_color = vec3(0.93);
uniform vec3 laterite : source_color = vec3(0.60, 0.36, 0.21); uniform vec3 herbe : source_color = vec3(0.33, 0.42, 0.18);
uniform int pas = 24; uniform float humide = 1.0;
varying vec3 monde;
void vertex() { monde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
const float RELIEF = 48.0; const float PROF = 0.13;
float creux(vec2 p, float l, float k) { vec4 t = textureLod(relief, p / RELIEF, l); return min(1.0, t.r * 0.3 + t.g * k); }
void fragment() {
	vec2 p = monde.xz; vec3 v = CAMERA_POSITION_WORLD - monde; float d = length(v); v /= d;
	vec4 c = texture(carte, (p - origine) / etendue); float px = max(fwidth(p.x) + fwidth(p.y), 0.002);
	float lat = abs(c.r), bl = lat - 12.5, br = c.b, e = min(bl, br);
	float gros = bruit(grain, p / 9.0), gros2 = nuage(grain, p / 34.0);
	float route = 1.0 - smoothstep(-px, px, e);
	float kerb = (1.0 - route) * (1.0 - smoothstep(1.15 - px, 1.15 + px, bl)) * step(0.3, br);
	float trottoir = (1.0 - route) * (1.0 - kerb) * (1.0 - smoothstep(3.1 - px, 3.1 + px, br)) * step(1.15, bl);
	vec3 n = vec3(0.0, 1.0, 0.0), col; float rug = 0.92, spec = 0.35, om = 1.0, mouille = 0.0;
	// terre battue et herbe
	vec4 t1 = texture(terre, p / 5.3), t2 = texture(terre, p / 23.0 + 0.37); float h = smoothstep(0.44, 0.60, gros2 + (t1.b - 0.5) * 0.25);
	vec3 sol = mix(laterite * (0.62 + 0.72 * t1.b), herbe * (0.45 + 1.0 * t1.b), h) * (0.72 + 0.56 * t2.b);
	n = normalize(vec3((t1.r - 0.5) * 1.5 + (t2.r - 0.5) * 0.7, 1.0, (t1.g - 0.5) * 1.5 + (t2.g - 0.5) * 0.7)); col = sol;
	if (trottoir > 0.0) { // pavés autobloquants
		vec2 q = p / vec2(0.5, 0.25); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = abs(fract(q) - 0.5); float net = 1.0 - smoothstep(0.02, 0.09, px); float j = max(smoothstep(0.455, 0.485, f.x), smoothstep(0.42, 0.47, f.y)) * net;
		vec3 pv = lin(vec3(0.60, 0.565, 0.52)) * (0.75 + 0.4 * bruit(grain, floor(q) * 7.3)) * (0.8 + 0.4 * gros2); pv *= 1.0 - 0.5 * j; pv = mix(pv, laterite, smoothstep(0.55, 0.8, gros) * 0.5);
		pv = mix(pv, vec3(0.55), 1.0 - smoothstep(0.22, 0.22 + px, br)); col = mix(col, pv, trottoir); n = normalize(mix(n, vec3(0.0, 1.0, 0.0), trottoir * 0.85)); rug = mix(rug, 0.8, trottoir);
	}
	if (kerb > 0.0) { float s = step(0.5, fract(c.g / 4.0)); vec3 k = mix(bordure1, bordure2, s) * (0.72 + 0.3 * gros); col = mix(col, k, kerb); n = normalize(mix(n, vec3(0.0, 1.0, 0.0), kerb * 0.9)); rug = mix(rug, 0.55, kerb); }
	if (route > 0.0) {
		float loin = 1.0 - smoothstep(45.0, 110.0, d), k = smoothstep(0.52, 0.64, bruit(grain, p / 47.0)); vec2 q = p; float cr = 0.0, l = max(0.0, log2(max(length(dFdx(p)), length(dFdy(p))) * 1024.0 / RELIEF));
		if (loin > 0.0 && pas > 0) { // parallaxe : on suit le regard jusqu'au fond du creux
			float s = 1.0 / float(pas), hh = 0.0; vec2 st = -v.xz / max(v.y, 0.14) * PROF * loin * s; float a = creux(q, l, k), b = a;
			for (int i = 0; i < pas; i++) { if (a <= hh) { break; } b = a; hh += s; q += st; a = creux(q, l, k); }
			if (hh > 0.0) { float u = a - hh, w = b - hh + s, z = w / max(1e-4, w - u); q += st * (z - 1.0); cr = hh + s * (z - 1.0); }
		}
		vec4 r = textureLod(relief, q / RELIEF, l); vec4 b1 = texture(bitume, q / 1.7), b2 = texture(bitume, q / 11.0); float eps = max(0.04, exp2(l) * 0.03);
		vec2 g = vec2(creux(q + vec2(eps, 0.0), l, k) - creux(q - vec2(eps, 0.0), l, k), creux(q + vec2(0.0, eps), l, k) - creux(q - vec2(0.0, eps), l, k)) * PROF / (2.0 * eps) * loin;
		vec3 as = lin(vec3(0.335, 0.33, 0.33)) * (0.55 + 0.95 * b1.b) * (0.7 + 0.6 * b2.a) * (0.85 + 0.35 * gros2);
		as = mix(as, as * 0.72, smoothstep(0.62, 0.66, bruit(grain, p / 13.0 + 40.0)) * 0.6); // rapiéçages
		as = mix(as, laterite * (0.5 + 0.7 * t1.b), smoothstep(-2.6, 0.2, e + (gros - 0.5) * 2.4) * 0.55); // poussière rouge au bord
		float usure = 0.55 + 0.45 * smoothstep(0.35, 0.6, b1.b + (gros2 - 0.4)); vec3 blanc = vec3(0.78, 0.76, 0.70);
		float li = 0.0, rue = step(br, 0.0);
		if (bl < 0.0) { li = (1.0 - smoothstep(0.11, 0.11 + px, abs(lat - 11.7))) * (1.0 - smoothstep(-0.6, 0.0, -br)); li = max(li, (1.0 - smoothstep(0.09, 0.09 + px, lat)) * step(fract(c.g / 10.0), 0.4) * (1.0 - rue)); }
		if (rue > 0.5 && bl > 0.0) { li = max(li, (1.0 - smoothstep(0.08, 0.08 + px, abs(abs(c.a) - 0.18)))); li = max(li, 1.0 - smoothstep(0.08, 0.08 + px, abs(br + 0.45))); if (lat < 20.0) { li *= 0.0; } }
		if (c.a > 40.0) { li *= step(bl, 0.0); }
		as = mix(as, blanc, li * usure * 0.9);
		float dl = c.g; if (bl < 0.0 && dl < 2.4 && dl > 0.4 && rue < 0.5) { vec2 dm = floor(vec2(c.r, dl) / 0.8); as = mix(vec3(0.03), vec3(0.8), mod(dm.x + dm.y, 2.0)) * (0.7 + 0.3 * usure); }
		float trou = smoothstep(0.12, 0.42, r.g * k) * loin; as = mix(as, laterite * (0.35 + 0.9 * t1.b), trou); as *= 1.0 - 0.8 * smoothstep(0.12, 0.7, r.r) * (1.0 - trou) * loin;
		// ombre du soleil dans le creux
		float fl = smoothstep(0.47, 0.60, bruit(grain, p / 61.0 + 37.3)) * humide, eau = max(smoothstep(0.46, 0.56, r.b * fl), smoothstep(0.55, 0.68, cr) * humide) * (1.0 - smoothstep(120.0, 260.0, d)); mouille = smoothstep(0.05, 0.45, max(r.b * fl, eau)); as *= 1.0 - 0.5 * mouille;
		vec3 nr = normalize(vec3(g.x + (b1.r - 0.5) * 0.9 * loin, 1.0, g.y + (b1.g - 0.5) * 0.9 * loin)); vec2 o = vec2(bruit(grain, p * 6.0 + TIME * vec2(1.7, 0.9)), bruit(grain, p.yx * 6.5 - TIME * vec2(1.1, 1.5))) - 0.5; nr = normalize(mix(nr, vec3(o.x * 0.035, 1.0, o.y * 0.035), eau));
		float ru = mix(mix(0.86, 0.6, b1.b * 0.6), 0.42, mouille); ru = mix(ru, 0.02, eau); col = mix(col, as, route); n = normalize(mix(n, nr, route)); rug = mix(rug, ru, route); spec = mix(spec, mix(0.5, 0.6, eau), route); om = mix(1.0, 1.0 - 0.55 * cr * (1.0 - eau), route);
	}
	ALBEDO = col; ROUGHNESS = rug; SPECULAR = spec; AO = om; AO_LIGHT_AFFECT = 0.7; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
