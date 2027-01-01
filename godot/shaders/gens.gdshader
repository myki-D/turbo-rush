// Passants : corps humains dont le squelette est lu dans une texture de poses (une ligne par image, trois points par rangée d'os).
// INSTANCE_CUSTOM : ligne A, ligne B, graine des tissus, teint (0 à 9) + mélange entre les deux lignes. COLOR.a : matière.
shader_type spatial;
render_mode cull_disabled;
#include "commun.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform sampler2D poses : filter_nearest, repeat_disable;
uniform vec4 oeil; uniform vec4 bouche; uniform vec3 cou; // traits du visage : œil (écart, hauteur, avant, nuque), bouche (hauteur, demi-largeur, demi-hauteur) et nez
varying flat vec4 tt; varying float tissu; varying vec3 loc;
uniform vec4 lampes[18]; uniform vec4 teintes[18]; uniform int nb_lampes = 0; varying vec3 lueur; // lampes de la pièce où se trouve le joueur
vec3 rang(int os, int l, vec4 v) { return vec3(dot(texelFetch(poses, ivec2(os * 3, l), 0), v), dot(texelFetch(poses, ivec2(os * 3 + 1, l), 0), v), dot(texelFetch(poses, ivec2(os * 3 + 2, l), 0), v)); }
void vertex() {
	int k = int(UV2.x + 0.5), a = k % 16, b = k / 16, l0 = int(INSTANCE_CUSTOM.x + 0.5), l1 = int(INSTANCE_CUSTOM.y + 0.5); float w = UV2.y, m = fract(INSTANCE_CUSTOM.w) / 0.98; vec4 p = vec4(VERTEX, 1.0), n = vec4(NORMAL, 0.0);
	loc = VERTEX; tt = INSTANCE_CUSTOM; tissu = COLOR.a * 8.0; vec3 q = mix(rang(a, l0, p), rang(a, l1, p), m), r = rang(a, l0, n);
	if (w < 0.985) { q = mix(mix(rang(b, l0, p), rang(b, l1, p), m), q, w); r = mix(rang(b, l0, n), r, w); }
	VERTEX = q; NORMAL = normalize(r);
	lueur = vec3(0.0); if (nb_lampes > 0) { vec3 mo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, no = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); for (int i = 0; i < nb_lampes; i++) { vec3 d = lampes[i].xyz - mo; float l2 = dot(d, d); if (l2 < 110.0) { lueur += teintes[i].rgb * lampes[i].w * (0.30 + 0.70 * max(dot(no, d * inversesqrt(l2)), 0.0)) * (1.0 - smoothstep(30.0, 110.0, l2)) / (1.0 + 0.11 * l2) + teintes[i].rgb * lampes[i].w * teintes[i].w * 0.22 * (1.0 - smoothstep(40.0, 110.0, l2)); } } }
}
vec3 pal(float h) { h = fract(h) * 10.0; return h < 1.0 ? vec3(0.88, 0.86, 0.80) : h < 2.0 ? vec3(0.13, 0.28, 0.52) : h < 3.0 ? vec3(0.60, 0.14, 0.13) : h < 4.0 ? vec3(0.84, 0.62, 0.16) : h < 5.0 ? vec3(0.13, 0.38, 0.29) : h < 6.0 ? vec3(0.38, 0.17, 0.40) : h < 7.0 ? vec3(0.78, 0.38, 0.14) : h < 8.0 ? vec3(0.36, 0.55, 0.68) : h < 9.0 ? vec3(0.26, 0.27, 0.31) : vec3(0.72, 0.72, 0.74); }
void fragment() {
	vec3 c = COLOR.rgb * COLOR.rgb; int m = int(tissu + 0.5); float g = bruit(grain, loc.xy * 70.0 + loc.z * 31.0), ru = 0.85, sp = 0.25, pli = bruit(grain, vec2(loc.x * 22.0 + loc.z * 17.0, loc.y * 5.0));
	float px = length(fwidth(loc)), pres = 1.0 - smoothstep(0.0016, 0.0060, px), ht = 0.0, avant = smoothstep(0.02, 0.06, -loc.z), reflet = 0.0; // pres : le détail fin n'existe que de près ; ht : relief en mètres
	if (m == 0) { c *= 0.60 + 0.72 * floor(tt.w) / 9.0; c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 0.86); ru = 0.62; sp = 0.35; c *= 0.88 + 0.24 * g; float pore = bruit(grain, loc.xy * 190.0 + loc.z * 170.0); ht = (pore - 0.5) * 0.0002 * pres; ru = 0.54 + 0.14 * pore;
		if (loc.y > cou.x) {
			float x = abs(loc.x), y = loc.y, z = -loc.z, e = fwidth(y) + fwidth(x) + 0.0006, av = smoothstep(oeil.z - 0.055, oeil.z - 0.035, z); vec2 o = vec2(x - oeil.x, y - oeil.y);
			c *= 1.0 - 0.18 * av * exp(-dot(o, o) / 0.00045); c *= 1.0 + 0.10 * av * exp(-(x * x / 0.00012 + (y - bouche.w) * (y - bouche.w) / 0.0004)); c *= 1.0 - 0.22 * smoothstep(bouche.x - 0.028, bouche.x - 0.055, y) * smoothstep(oeil.z - 0.02, oeil.z - 0.06, z);
			float cil = length(o / vec2(0.0175, 0.0085)); c *= 1.0 - 0.72 * av * smoothstep(1.28, 1.0, cil) * step(-0.002, o.y);
			float so = abs(o.y - 0.0205 + o.x * o.x * 13.0 + 0.12 * max(o.x, 0.0)), la = mix(0.0034, 0.0014, clamp((o.x + 0.018) / 0.04, 0.0, 1.0)); c = mix(c, vec3(0.012, 0.009, 0.008), av * (1.0 - smoothstep(la, la + e, so)) * (1.0 - smoothstep(0.019, 0.019 + e, abs(o.x))) * 0.74 * (0.72 + 0.5 * bruit(grain, vec2(loc.x * 900.0 + y * 500.0, y * 90.0))));
			vec2 b = vec2(x / (bouche.y * 0.98), (y - bouche.x) / (bouche.z * 1.02)); float le = 1.0 - smoothstep(0.86, 1.05, length(b)); vec3 levre = mix(c * vec3(1.25, 0.72, 0.70), vec3(0.23, 0.075, 0.065), 0.45); c = mix(c, levre, le * av); ru = mix(ru, 0.40, le * av); c *= 1.0 - 0.72 * av * (1.0 - smoothstep(0.0008, 0.0008 + e, abs(y - bouche.x))) * (1.0 - smoothstep(0.85, 1.0, x / bouche.y));
			c *= 1.0 - 0.75 * av * (1.0 - smoothstep(0.0028, 0.0028 + e, length(vec2(x - 0.0085, y - bouche.w + 0.0095)))); // narines
			float li = oeil.y + 0.062 - 0.115 * clamp((oeil.z - 0.03 - z) / (oeil.z - oeil.w), 0.0, 1.0); li = max(li, mix(-9.0, oeil.y + 0.030, step(0.058, x) * step(oeil.z - 0.10, z))); float ti = smoothstep(-0.002 - e, 0.004 + e, y - li + 0.005 * (g - 0.5)); vec3 te = cou.y > 0.5 ? mix(lin(pal(tt.z * 3.7 + 0.13)), lin(pal(tt.z * 7.3 + 0.41)), step(0.5, fract((loc.x + loc.y * 1.5) * 16.0))) * (0.7 + 0.5 * pli) : vec3(0.010, 0.008, 0.007) * (0.6 + 1.1 * g); if (cou.y <= 0.5) { float bo = bruit(grain, vec2(atan(loc.x, loc.z + 0.02) * 60.0, y * 150.0)), deg = smoothstep(0.0, 0.030, y - li); ti *= mix(0.55 + 0.45 * bo, 1.0, deg); ht += (bo - 0.5) * 0.0035 * deg * pres; te *= 0.55 + 1.1 * bo; } c = mix(c, te, ti); ru = mix(ru, 0.95, ti); sp = mix(sp, 0.12, ti);
		}
	}
	else if (m == 1) { c = lin(pal(tt.z)); float r = fract(tt.z * 37.0); if (r > 0.92) { float fi = fwidth(loc.y) * 24.0; c = mix(c, vec3(0.62), smoothstep(0.28 - fi, 0.28 + fi, abs(fract(loc.y * 24.0) - 0.5)) * 0.7); } else if (r > 0.72) { c = mix(c, vec3(0.66), smoothstep(0.013, 0.008, abs(loc.y - 1.22)) * 0.8 + smoothstep(0.03, 0.025, abs(loc.y - 1.30)) * 0.55); } else if (r > 0.52) { vec2 q = abs(fract(vec2(loc.x + loc.z * 0.4, loc.y) * 9.0) - 0.5); c *= 1.0 - 0.35 * step(0.36, q.x) - 0.3 * step(0.36, q.y); } }
	if (m == 1 && pres > 0.0) { // col côtelé, boutonnière ou poche, piqûres
		float y = loc.y, x = loc.x, r2 = fract(tt.z * 53.0), pt = smoothstep(0.35, 0.5, abs(fract((x + loc.z) * 160.0) - 0.5) + 0.12);
		float ray = length(vec2(x, loc.z - 0.012)), col = (1.0 - smoothstep(0.088, 0.090, ray)) * smoothstep(cou.x - 0.10, cou.x - 0.09, y); c *= 1.0 - 0.22 * col * pres; ht += col * (0.0012 + 0.0005 * sin((atan(x, loc.z)) * 190.0) * pres);
		c *= 1.0 - 0.30 * pres * pt * (1.0 - smoothstep(0.0008, 0.0020, abs(ray - 0.094))) * smoothstep(cou.x - 0.10, cou.x - 0.09, y);
		if (r2 > 0.45) { float b = 1.0 - smoothstep(0.014, 0.0155, abs(x)); ht += 0.0014 * b * avant; c *= 1.0 - 0.25 * pres * avant * (1.0 - smoothstep(0.0008, 0.002, abs(abs(x) - 0.0125))) * smoothstep(0.35, 0.5, abs(fract(y * 160.0) - 0.5) + 0.12);
			float d = length(vec2(x, (fract(y / 0.088) - 0.5) * 0.088)), bo = (1.0 - smoothstep(0.0052, 0.0060, d)) * avant; c = mix(c, mix(vec3(0.62), c * 0.35, step(0.6, r2)), bo * pres); ht += 0.0016 * bo; ru = mix(ru, 0.35, bo); }
		if (fract(tt.z * 37.0) < 0.72 && (r2 < 0.30 || r2 > 0.70)) { vec2 q = vec2(x - 0.082, y - 1.265); float d = max(abs(q.x) - 0.045, abs(q.y) - 0.052 - 0.10 * (0.045 - abs(q.x)) * step(q.y, 0.0)); ht += 0.0012 * avant * (1.0 - smoothstep(-0.001, 0.001, d)); c *= 1.0 - 0.32 * pres * avant * (1.0 - smoothstep(0.0006, 0.0018, abs(d + 0.004))); }
	}
	else if (m == 2 || m == 6) { // pagne wax : médaillons et losanges ; le foulard prend les mêmes couleurs
		vec3 a = lin(pal(tt.z * 3.7 + 0.13)), b = lin(pal(tt.z * 7.3 + 0.41)), d = lin(pal(tt.z * 5.1 + 0.77)); vec2 q = vec2(atan(loc.x, loc.z) * 2.86, loc.y * 12.0); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = fract(q) - 0.5; float l = length(f), an = atan(f.y, f.x); c = mix(a, b, smoothstep(0.40, 0.37, l + 0.03 * sin(an * 8.0))); c = mix(c, d, smoothstep(0.24, 0.21, l)); c = mix(c, a, smoothstep(0.12, 0.10, l)); c = mix(c, d, step(0.44, max(abs(f.x), abs(f.y)))); if (m == 6) { c = mix(a, b, step(0.5, fract((loc.x + loc.y * 1.5) * 16.0))); } }
	else if (m == 3) { float h = fract(tt.z * 11.0); c = h < 0.4 ? vec3(0.060, 0.095, 0.170) : h < 0.6 ? vec3(0.040, 0.040, 0.046) : h < 0.8 ? vec3(0.30, 0.23, 0.14) : vec3(0.13, 0.145, 0.16); c *= 0.8 + 0.4 * g; }
	else if (m == 4) { c *= 0.7 + 0.8 * g; ru = 0.95; sp = 0.1; } else if (m == 5) { ru = 0.45; sp = 0.4; } else if (m == 8) { ru = 0.18; sp = 0.6; vec2 o = vec2(abs(loc.x) - oeil.x, loc.y - oeil.y); float r = length(o), e = fwidth(loc.y) * 0.8 + 0.0002, an = atan(o.y, o.x);
		vec3 iris = mix(vec3(0.085, 0.036, 0.016), vec3(0.020, 0.009, 0.005), smoothstep(0.0036, 0.0058, r)) * (0.75 + 0.5 * bruit(grain, vec2(an * 2.6, r * 40.0)) * pres) * (1.15 - 60.0 * o.y);
		c = mix(vec3(0.50, 0.455, 0.41) * (1.0 - 0.45 * smoothstep(0.006, 0.0125, abs(o.x))), iris, 1.0 - smoothstep(0.0058, 0.0058 + e, r)); c = mix(c, vec3(0.003), 1.0 - smoothstep(0.0024, 0.0024 + e, r)); reflet = 1.0 - smoothstep(0.0009, 0.0009 + e, length(vec2(loc.x - sign(loc.x) * oeil.x + 0.0016, o.y - 0.0019)));
		c *= 0.55 + 0.45 * smoothstep(0.006, -0.002, loc.y - oeil.y); }
	if (m == 1 || m == 2 || m == 3 || m == 7) { // tissu : plis larges, plis fins, trame visible de près
		vec2 u = vec2(loc.x + loc.z * 0.8, loc.y); float f1 = bruit(grain, vec2(u.x * 24.0 + u.y * 3.0, u.y * 12.0) + 9.0 * bruit(grain, u.yx * 16.0 + 40.0) + tt.z * 97.0), f2 = bruit(grain, vec2(u.x * 70.0 - u.y * 26.0, u.y * 24.0) + tt.z * 31.0);
		float trame = m == 3 ? sin((u.x + u.y * 1.6) * 1500.0) : sin(u.x * 1900.0) * sin(u.y * 1900.0), fin = 1.0 - smoothstep(0.0005, 0.0017, px); float creux = m == 3 ? 0.55 + 0.9 * exp(-pow((loc.y - 0.50) / 0.07, 2.0)) + 0.9 * exp(-pow((loc.y - 0.14) / 0.07, 2.0)) : 0.45 + 0.8 * smoothstep(1.22, 1.02, loc.y); ht += (f1 - 0.5) * 0.012 * creux + (f2 - 0.5) * 0.0045 * creux + trame * 0.00012 * fin;
		if (m == 3) { float co = abs(loc.z + 0.004); c *= 1.0 - 0.30 * pres * (1.0 - smoothstep(0.0008, 0.0024, co)); c = mix(c, vec3(0.42, 0.24, 0.07), 0.6 * pres * step(0.0, 0.4 - fract(tt.z * 11.0)) * (1.0 - smoothstep(0.0006, 0.0016, abs(co - 0.006))) * smoothstep(0.35, 0.5, abs(fract(u.y * 170.0) - 0.5) + 0.12)); }
		c *= (0.90 + 0.10 * pli + 0.16 * f2) * (1.0 + 0.20 * trame * fin); c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 0.80) * 0.90 + 0.004; ru = 0.90; }
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
	{ vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX), r1 = cross(dy, NORMAL), r2 = cross(NORMAL, dx); float de = dot(dx, r1); vec3 gr = sign(de) * (dFdx(ht) * r1 + dFdy(ht) * r2); NORMAL = normalize(abs(de) * NORMAL - gr * (1.0 - smoothstep(0.010, 0.022, px))); }
	ALBEDO = c; ROUGHNESS = ru; SPECULAR = sp; BACKLIGHT = c * (m == 0 ? vec3(0.26, 0.12, 0.08) : vec3(0.22)); EMISSION = lisere(NORMAL, VIEW, VIEW_MATRIX) * (c * 0.6 + 0.10) + c * soleil_col * 0.05 + (c * 0.92 + 0.015) * lueur / (1.0 + 0.3 * max(lueur.r, max(lueur.g, lueur.b)) * max(c.r, max(c.g, c.b))); EMISSION += vec3(0.55) * reflet; // un peu de lumière renvoyée par le sol
}
