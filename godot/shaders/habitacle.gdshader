// Intérieur : une seule matière pour cuir, plastique grainé, métal brossé, tissu, compteurs et navigation. COLOR.a donne la matière (x / 20), COLOR.rgb la racine de la couleur, ombres des creux comprises.
shader_type spatial;
render_mode cull_disabled, unshaded; // la lumière entre par les vitres : elle est calculée ici, pas par les lampadaires au-dessus du toit
#include "commun.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap, repeat_enable; uniform sampler2D carte : filter_linear, repeat_disable; uniform sampler2D planche : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 origine; uniform vec2 etendue; uniform float regime = 0.2; uniform float vitesse = 0.0; uniform float vmax = 240.0; uniform vec2 centre; uniform float cap = 0.0; uniform float nuit = 0.0; uniform float charge = 1.0;
uniform vec3 accent : source_color = vec3(0.95, 0.42, 0.16); uniform vec3 jour : source_color = vec3(0.90, 0.91, 0.92);
varying vec3 loc; varying vec3 nl; varying vec3 vue;
void vertex() { loc = VERTEX; nl = NORMAL; vue = VERTEX - (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; }
vec3 vitres(vec3 r) { // ce que renvoient les surfaces polies : bandeau clair des vitres, pavillon et plancher sombres
	float b = smoothstep(0.02, 0.14, r.y) * smoothstep(0.66, 0.40, r.y), m = 1.0 - 0.75 * smoothstep(0.10, 0.02, abs(abs(r.x) - 0.72)); return jour * (0.10 + 0.95 * b * m + 0.10 * max(r.y, 0.0)); }
float seg(vec2 p, vec2 a, vec2 b, float r) { vec2 u = p - a, v = b - a; return length(u - v * clamp(dot(u, v) / dot(v, v), 0.0, 1.0)) - r; }
float chiffre(vec2 p, int n) { // sept segments, centrés, hauteur 2
	int m = n == 0 ? 63 : n == 1 ? 6 : n == 2 ? 91 : n == 3 ? 79 : n == 4 ? 102 : n == 5 ? 109 : n == 6 ? 125 : n == 7 ? 7 : n == 8 ? 127 : 111; float d = 9.0, x = 0.46, y = 0.9;
	if ((m & 1) != 0) { d = min(d, seg(p, vec2(-x, y), vec2(x, y), 0.09)); } if ((m & 2) != 0) { d = min(d, seg(p, vec2(x, y), vec2(x, 0.0), 0.09)); } if ((m & 4) != 0) { d = min(d, seg(p, vec2(x, 0.0), vec2(x, -y), 0.09)); }
	if ((m & 8) != 0) { d = min(d, seg(p, vec2(-x, -y), vec2(x, -y), 0.09)); } if ((m & 16) != 0) { d = min(d, seg(p, vec2(-x, 0.0), vec2(-x, -y), 0.09)); } if ((m & 32) != 0) { d = min(d, seg(p, vec2(-x, y), vec2(-x, 0.0), 0.09)); } if ((m & 64) != 0) { d = min(d, seg(p, vec2(-x, 0.0), vec2(x, 0.0), 0.09)); }
	return d; }
vec3 cadran(vec2 p, float v, vec3 k, float px) { // anneau gradué, aiguille lumineuse
	float l = length(p), a = (mod(degrees(atan(p.y, p.x)) + 225.0 + 720.0, 360.0)), t = (270.0 - mod(a - 0.0, 360.0)) / 270.0; t = 1.0 - (mod(degrees(atan(p.y, p.x)) + 45.0 + 360.0, 360.0)) / 270.0;
	vec3 c = vec3(0.010, 0.012, 0.016) * smoothstep(1.02, 0.98, l); if (t < 0.0 || t > 1.0) { return c; }
	float gr = step(abs(fract(t * 8.0 + 0.5) - 0.5), 0.045) * step(0.74, l) * step(l, 0.90), pe = step(abs(fract(t * 40.0 + 0.5) - 0.5), 0.09) * step(0.83, l) * step(l, 0.90), an = smoothstep(px, -px, abs(l - 0.95) - 0.028);
	c += vec3(0.55) * max(gr, pe * 0.6) + mix(vec3(0.05), k, step(t, v)) * an * (t > 0.86 ? 1.2 : 1.0); float d = abs(t - v) * 4.71 * l; c = mix(c, k * 1.5, smoothstep(0.035 + px, 0.0, d) * step(0.42, l) * step(l, 0.88)); c += k * 0.20 * exp(-d * 9.0) * step(t, v) * step(l, 0.9) * l; return c; }
void fragment() {
	int m = int(COLOR.a * 20.0 + 0.5); vec3 c = COLOR.rgb * COLOR.rgb, n = normalize(nl), em = vec3(0.0); vec3 a = abs(n); vec2 q = a.y > a.x && a.y > a.z ? loc.xz : a.x > a.z ? loc.zy : loc.xy; float ru = 0.8, me = 0.0, sp = 0.3;
	float po = 0.0; float g = bruit(grain, q * 900.0), g2 = bruit(grain, q * 260.0);
	float ciel = 0.30 + 0.42 * max(n.y, 0.0) + 0.24 * max(n.z, 0.0) + 0.10 * a.x - 0.12 * max(-n.y, 0.0); ciel *= mix(1.0, 0.72, smoothstep(0.0, 0.55, 1.05 - loc.y)); // jour qui entre par les vitres
	if (m == 3) { vec2 u = (UV - 0.5) * vec2(3.6, 1.0) * 2.12; float px = fwidth(u.x); c = cadran(u + vec2(2.55, 0.0), clamp((regime - 0.18) / 0.85, 0.0, 1.0), regime > 0.95 ? vec3(1.0, 0.10, 0.05) : accent, px); c += cadran(u - vec2(2.55, 0.0), clamp(vitesse / vmax, 0.0, 1.0), vec3(0.30, 0.62, 1.0), px);
		int v = int(vitesse + 0.5); vec2 w = (u - vec2(0.0, -0.30)) / 0.36; vec3 b = vec3(0.92, 0.95, 1.0); if (v > 99) { c += b * smoothstep(px * 2.5, 0.0, chiffre(w + vec2(1.5, 0.0), (v / 100) % 10)); } if (v > 9) { c += b * smoothstep(px * 2.5, 0.0, chiffre(w, (v / 10) % 10)); } c += b * smoothstep(px * 2.5, 0.0, chiffre(w - vec2(1.5, 0.0), v % 10));
		c += mix(vec3(0.03), vec3(0.25, 0.85, 0.55), step((u.x + 1.1) / 2.2, charge)) * step(abs(u.x), 1.1) * step(abs(u.y + 0.88), 0.05); em = c * 1.1; c = vec3(0.01); ru = 0.12; sp = 0.5; }
	else if (m == 2) { vec2 u = UV - 0.5; float s = sin(cap), k = cos(cap); vec2 e = vec2(u.x * 1.75, -(u.y + 0.22)) * 190.0; vec2 p = centre + vec2(e.x * k + e.y * s, -e.x * s + e.y * k); vec2 uz = (p - origine) / etendue; vec4 r = texture(carte, uz); float ty = floor(r.a / 32.0), px = fwidth(e.x);
		vec3 f = vec3(0.030, 0.042, 0.060) * (0.9 + 0.3 * step(0.5, fract(sin(dot(floor(p / 22.0), vec2(12.9, 78.2))) * 437.5))); float ro = 1.0 - smoothstep(-px, px, r.r); f = mix(f, vec3(0.16, 0.19, 0.23), 1.0 - smoothstep(0.0, 2.0 + px, r.r)); f = mix(f, ty < 0.5 ? vec3(0.95, 0.62, 0.20) : ty < 1.5 ? vec3(0.62, 0.68, 0.76) : vec3(0.36, 0.41, 0.48), ro);
		vec2 h = vec2(u.x * 1.75, u.y + 0.22) * 9.0; float fl = max(abs(h.x) * 1.5 + h.y * 0.8 - 0.5, -h.y - 0.45 + abs(h.x) * 0.6); f = mix(f, vec3(1.0), smoothstep(0.12, 0.05, fl)); f = mix(f, vec3(0.10, 0.45, 1.0), smoothstep(0.03, -0.03, fl)); f = mix(f, vec3(0.014, 0.017, 0.022), step(0.42, u.y)); f += vec3(0.7) * step(abs(u.y - 0.46), 0.008) * step(0.30, u.x) * step(u.x, 0.42) + accent * step(abs(u.y - 0.46), 0.012) * step(-0.44, u.x) * step(u.x, -0.30);
		em = f * 0.9; c = vec3(0.01); ru = 0.10; sp = 0.5; }
	else if (m == 1) { em = c * mix(0.9, 2.2, nuit); }
	else if (m == 4) { em = mix(vec3(0.30, 0.27, 0.23), jour, smoothstep(0.35, 0.60, UV.y)) * mix(0.75, 0.06, nuit); c = vec3(0.02); ru = 0.05; }
	else if (m == 9 || m == 12) { float gf = mix(bruit(grain, q * 2300.0), 0.5, smoothstep(0.0006, 0.003, fwidth(q.x) + fwidth(q.y))); c *= 0.84 + 0.22 * gf + 0.10 * g; ru = 0.46 + 0.2 * gf; sp = 0.4; po = 0.05; n = normalize(n + (vec3(gf, g, 1.0 - gf) - 0.5) * 0.10);
		if (UV.x < -0.01) { vec2 w = UV * 40.0; vec2 k = vec2(fract(w.x + w.y), fract(w.x - w.y)) - 0.5; float d = min(abs(abs(k.x) - 0.5), abs(abs(k.y) - 0.5)), px = fwidth(w.x) + fwidth(w.y); c *= mix(0.42, 1.0, smoothstep(0.0, 0.05 + px, d)) * (0.90 + 0.22 * (1.0 - 2.0 * max(abs(k.x), abs(k.y)))); n = normalize(n + vec3(k.x + k.y, k.x + k.y, k.x - k.y) * 0.35 * smoothstep(0.9, 0.1, px)); } // matelassage en losanges
		if (m == 12) { vec2 t = fract(q * 190.0) - 0.5; float px = fwidth(q.x) * 190.0 + fwidth(q.y) * 190.0; c *= mix(0.84, 1.0 - 0.72 * smoothstep(0.26, 0.16, length(t)), smoothstep(1.1, 0.35, px)); } }
	else if (m == 0) { c *= 0.88 + 0.24 * g2; ru = 0.55; sp = 0.35; }
	else if (m == 8) { c *= 0.80 + 0.35 * bruit(grain, vec2(q.x * 30.0, q.y * 2600.0)); c *= 0.62; me = 0.75; ru = 0.34; sp = 0.5; po = 0.26; }
	else if (m == 15) { c *= 0.55; me = 1.0; ru = 0.10; po = 0.80; }
	else if (m == 7) { vec2 t = q * 210.0; float w = mod(floor(t.x) + floor(t.y), 4.0) < 2.0 ? 1.0 : 0.45; w = mix(w, 0.72, smoothstep(0.4, 1.2, fwidth(t.x) + fwidth(t.y))); c = mix(c, vec3(0.090, 0.095, 0.105) * w, 0.9); ru = 0.16; sp = 0.6; po = 0.16; }
	else if (m == 10) { ru = 0.06; sp = 0.8; po = 0.20; }
	else if (m == 11) { float w = bruit(grain, vec2(q.x * 7.0 + g2 * 0.10, q.y * 120.0)), w2 = bruit(grain, vec2(q.x * 22.0, q.y * 520.0)); c *= 0.50 + 0.62 * w + 0.30 * w2; c = mix(c, c * vec3(1.18, 0.94, 0.72), w); ru = 0.20; sp = 0.6; po = 0.10; }
	else if (m == 13 || m == 16) { vec3 e = texture(planche, UV).rgb; float l = max(e.r, max(e.g, e.b)); if (m == 16) { em = e * mix(1.05, 0.80, nuit); c = vec3(0.01); ru = 0.08; sp = 0.6; po = 0.07; } else { c = e * 0.34; em = e * smoothstep(0.30, 0.75, l) * mix(0.25, 0.85, nuit); ru = 0.35; po = 0.04; } }
	else if (m == 14) { c *= 0.70 + 0.60 * g; ru = 1.0; sp = 0.0; float f = pow(1.0 - abs(dot(normalize(vue), n)), 2.0); c *= 0.85 + 1.1 * f; }
	else if (m == 17) { c *= 0.80 + 0.2 * g; ru = 0.85; sp = 0.15; }
	else if (m == 18) { c *= 0.52 + 0.95 * bruit(grain, q * 620.0); ru = 1.0; sp = 0.0; }
	else if (m == 19) { vec2 t = q * 260.0; t.x += 0.5 * mod(floor(t.y), 2.0); float px = fwidth(t.x) + fwidth(t.y); c *= mix(0.62, mix(1.15, 0.12, smoothstep(0.38, 0.26, length(fract(t) - 0.5))), smoothstep(1.3, 0.4, px)); me = 0.3; ru = 0.4; po = 0.05; }
	else if (m == 20) { float t = fract((loc.x + loc.y + loc.z) * 95.0); c *= mix(0.72, step(0.24, t) * 0.85 + 0.15, smoothstep(0.9, 0.3, fwidth((loc.x + loc.y + loc.z) * 95.0))); ru = 0.8; }
	else if (m == 6) { c *= 0.90 + 0.20 * g; ru = 0.95; sp = 0.1; }
	else { c *= 0.86 + 0.28 * g; ru = 0.70; sp = 0.25; po = 0.03; n = normalize(n + (vec3(g, g2, 1.0 - g) - 0.5) * 0.10); }
	vec3 nv = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(FRONT_FACING ? n : -n, 0.0)).xyz), v = -normalize(VERTEX); float fr = pow(1.0 - abs(dot(nv, v)), 4.0), br = pow(max(dot(normalize(reflect(-v, nv)), normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(0.25, 0.75, -0.6, 0.0)).xyz)), 0.0), mix(60.0, 6.0, ru)) * (1.0 - ru);
	vec3 dl = normalize(vue), nf = FRONT_FACING ? n : -n; float fn = pow(1.0 - abs(dot(dl, nf)), 5.0); vec3 re = vitres(reflect(dl, nf)) * (po + (1.0 - po) * fn * (0.55 * step(0.01, po))) * mix(vec3(1.0), clamp(c * 2.6, 0.0, 1.0) + 0.25, me) * mix(1.0, 0.12, nuit);
	float mat_ = float(m > 4 || m == 0); vec3 li = jour * ciel * mix(1.75, 0.22, nuit) + vec3(0.36, 0.42, 0.52) * 0.62 * nuit * (0.3 + max(n.z, 0.0)); c = mix(vec3(dot(c, vec3(0.30, 0.59, 0.11))), c, 0.74); ALBEDO = em + (c * 4.2 / (1.0 + c * 1.9) + 0.016 + (0.014 + 0.05 * fr + 0.30 * br * (0.4 + me)) * mat_) * li + re * mat_;
}
