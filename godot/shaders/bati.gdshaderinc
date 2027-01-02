// Corps commun de bati.gdshader (la rue) et de dedans.gdshader (les pièces où l'on entre, avec leurs lampes).
#include "commun.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform sampler2D murs : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D affiches : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float nuit = 0.0; uniform vec3 ciel_haut : source_color = vec3(0.30, 0.52, 0.78); uniform vec3 ciel_bas : source_color = vec3(0.76, 0.84, 0.90); uniform float feux = 0.0; uniform float mouille = 0.0;
varying vec3 loc; varying vec3 monde; varying vec3 nl; varying flat float id; varying flat vec4 tt; varying flat vec3 ax; varying flat vec3 ay; // ax, ay : axes du bâtiment dans le monde (dans fragment(), MODEL_MATRIX ignore la place de chaque exemplaire)
vec3 tourne(vec3 v) { return ax * v.x + ay * v.y + cross(ax, ay) * v.z; }
#ifdef DEDANS
uniform vec4 lampes[18]; uniform vec4 teintes[18]; uniform int nb_lampes = 0; uniform float occlusion = 0.55; // xyz et force ; couleur et fond
vec3 adouci(vec3 x) { float l = max(x.r, max(x.g, x.b)); return mix(vec3(dot(x, vec3(0.3, 0.55, 0.15))), x, 0.84) / (1.0 + 0.45 * l); }
vec3 eclairage(vec3 p, vec3 n) { vec3 s = vec3(0.0); for (int i = 0; i < nb_lampes; i++) { vec3 d = lampes[i].xyz - p; float l2 = dot(d, d); if (l2 < 110.0) { s += teintes[i].rgb * lampes[i].w * (0.30 + 0.70 * max(dot(n, d * inversesqrt(l2)), 0.0)) * (1.0 - smoothstep(30.0, 110.0, l2)) / (1.0 + 0.11 * l2) + teintes[i].rgb * lampes[i].w * teintes[i].w * 0.22 * (1.0 - smoothstep(40.0, 110.0, l2)); } } return s; }
#endif
#ifdef CHOC
uniform vec4 peint = vec4(1.0); uniform vec4 bosses[6]; uniform vec3 axes[6]; uniform int nb_bosses = 0; // chocs reçus : endroit, profondeur et sens de l'enfoncement
float coupe(vec3 p, int i) { float k = max(0.0, 1.0 - length((p - bosses[i].xyz) * vec3(1.0, 1.15, 1.0)) / (0.75 + 1.6 * bosses[i].w)); return k * k * (3.0 - 2.0 * k); }
#endif
void vertex() {
	float rg = floor(UV2.y); // immeubles : quelques étages en moins d'un bâtiment à l'autre (outils/grandir.py)
	if (rg > 0.5) { float h = floor((UV2.y - rg) * 160.0 + 0.5) * 0.05, r = floor(INSTANCE_CUSTOM.a * (floor((fract(UV2.x * 32.0) - 0.25) * 64.0 + 0.5) + 0.999)); if (rg > 98.5) { VERTEX.y -= r * h; } else if (rg <= r) { VERTEX = vec3(0.0, -30.0, 0.0); } }
#ifdef PIECES
	if (UV2.x * 32.0 >= 28.0) { float r = floor(INSTANCE_CUSTOM.a * (floor((fract(UV2.x * 32.0) - 0.25) * 64.0 + 0.5) + 0.999)); UV.x -= 64.0 * r; if (rg > 98.5) { UV.y -= r; } } // murs aveugles : moins d'étages, donc moins de fenêtres
#endif
	ax = normalize(MODEL_MATRIX[0].xyz); ay = normalize(MODEL_MATRIX[1].xyz); loc = VERTEX; nl = NORMAL; id = floor(UV2.x * 32.0); tt = INSTANCE_CUSTOM;
#ifdef CHOC
	tt = peint; for (int i = 0; i < nb_bosses; i++) { float k = coupe(loc, i); VERTEX += axes[i] * k * bosses[i].w * (0.8 + 0.5 * fract(dot(floor(loc * 7.0), vec3(0.37, 0.71, 0.53)))); }
#endif
	monde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float joint(vec2 q, vec2 t, float e, float px) { vec2 f = abs(fract(q / t) - 0.5) * t; return max(smoothstep(t.x * 0.5 - e, t.x * 0.5 - e * 0.4, f.x), smoothstep(t.y * 0.5 - e, t.y * 0.5 - e * 0.4, f.y)) * (1.0 - smoothstep(0.15, 0.6, px / min(t.x, t.y))); }
// pente d'un joint creusé entre deux carreaux ou deux briques
vec2 pente(vec2 q, vec2 t, float e, float px) { vec2 f = fract(q / t) - 0.5, a = abs(f) * t; return sign(f) * smoothstep(t * 0.5 - e * 1.8, t * 0.5 - e * 0.5, a) * (1.0 - smoothstep(0.10, 0.45, px / min(t.x, t.y))); }
void fragment() {
	int m = int(id + 0.5); vec3 n = normalize(nl); vec2 q = abs(n.y) > 0.6 ? loc.xz : vec2(dot(loc, normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-5))), loc.y);
	float px = max(length(dFdx(q)), length(dFdy(q))), pres = 1.0 - smoothstep(45.0, 130.0, -VERTEX.z); float g1 = bruit(grain, q * 9.0 + monde.xz * 0.3), g2 = nuage(grain, q * 1.3 + monde.xz * 0.21);
	vec3 c = COLOR.rgb, w = vec3(0.0); vec2 qm = q + (monde.xz - loc.xz) * 0.37; vec4 e = texture(murs, qm / 3.7), e2 = vec4(0.5); if (VERTEX.z > -38.0) { e2 = mix(textureLod(murs, qm.yx / 0.83 + 0.31, max(0.0, log2(px * 1234.0))), vec4(0.5), smoothstep(-28.0, -38.0, VERTEX.z)); } float fin = 0.0; float ru = 0.8, me = 0.0, sp = 0.35; vec3 em = vec3(0.0); bool enduit = false;
#ifdef PIECES
	float creux = 1.0, bave = 1.0;
	if (m >= 28) { // côté aveugle (outils/murs_aveugles.py) : fenêtres dessinées ici, avec cadre, appui, ombre du tableau et coulures
		m = m == 28 ? 1 : m == 29 ? 2 : m == 30 ? 7 : 6; float nt = floor((UV.x + 0.5) / 64.0); vec2 g = vec2(UV.x - nt * 64.0, UV.y), k = floor(g), f = (g - k - 0.5) * vec2(3.3, 3.1) - vec2(0.0, 0.05);
		float ge = fract(tt.a * 13.0), hw = ge < 0.5 ? 0.62 : 0.86, hh = ge < 0.5 ? 0.64 : 0.60, seul = fract(sin(dot(vec2(k.x, floor(tt.a * 97.0)), vec2(41.3, 17.9))) * 917.3);
		if (k.y < nt && g.y > 0.0 && (seul > 0.18 || ge > 0.5)) { float dx = abs(f.x), dy = abs(f.y), bo = max(dx - hw, dy - hh);
			if (bo < 0.0) { if (dx < 0.025 || (ge > 0.5 && abs(f.y - 0.22) < 0.02) || bo > -0.045) { m = 0; c = lin(vec3(0.78, 0.77, 0.74)) * (bo > -0.045 ? 0.8 : 1.0); } else { m = 3; c = lin(vec3(0.11, 0.20, 0.25)); } creux = mix(0.42, 1.0, smoothstep(0.02, 0.20, hh - f.y)) * mix(0.7, 1.0, smoothstep(0.0, 0.10, hw - f.x)); }
			else if (dx < hw + 0.14 && f.y < -hh && f.y > -hh - 0.11) { m = 0; c = lin(vec3(0.74, 0.71, 0.66)); }
			else if (dx < hw + 0.10 && f.y < -hh) { float b = -hh - 0.11 - f.y; bave = mix(0.55, 1.0, smoothstep(0.0, 0.16, b)) * (1.0 - 0.24 * exp(-b * 1.5) * smoothstep(0.35, 0.7, bruit(grain, vec2(q.x * 9.0, q.y * 0.5)))); }
			else if (bo < 0.09 && f.y > 0.0) { bave = 0.90; } }
	}
#endif
	if (m == 1 || m == 2) { // enduit peint
		c *= m == 1 ? tt.rgb * 0.90 : vec3(0.82 + 0.10 * tt.a); float vieux = 0.25 + 0.75 * fract(tt.a * 5.3); // certains murs viennent d'être repeints
		if (m == 1 && fract(tt.a * 9.7) < 0.45 && abs(n.y) < 0.5) { c = mix(c, mix(c * c * 0.55, lin(vec3(0.42, 0.20, 0.14)), step(0.3, fract(tt.a * 23.0)) * 0.7), 1.0 - smoothstep(0.93 - px, 0.95 + px, loc.y)); } // soubassement peint
		float us = smoothstep(0.60, 0.80, e.a * 0.55 + g2 * 0.55 + 0.10 * tt.a - 0.05 + 0.10 * (1.0 - smoothstep(0.0, 1.6, loc.y))) * vieux; c *= (1.0 + (e.b - 0.5) * (0.22 + 0.34 * vieux)) * (0.90 + 0.20 * e2.b) * (0.88 + 0.16 * g2); c = mix(c, c * 0.45 + lin(vec3(0.62, 0.58, 0.51)) * (0.25 + 0.7 * e.a) * 0.62, us * 0.42); // peinture passée, ciment qui reparaît
		ru = 0.84; sp = 0.3; w = vec3(e.r - 0.5, e.g - 0.5, 0.0) * 0.8; fin = 0.32; enduit = true;
	} else if (m == 3) { // vitres
		vec3 nf = n, dv = normalize(monde - CAMERA_POSITION_WORLD), nw = tourne(n); if (dot(nw, dv) > 0.0) { nw = -nw; nf = -n; } float cl3 = max(c.g, c.b); ru = 0.10; sp = 0.5;
		vec3 k = floor(monde / vec3(1.7, 3.3, 1.7)); float h = fract(sin(dot(k, vec3(12.7, 78.2, 37.7))) * 4375.5); nw = normalize(nw + (vec3(h, fract(h * 7.0), fract(h * 13.0)) - 0.5) * 0.014);
		// le reflet : ciel, nuages, silhouette des toits d'en face, éclat du soleil
		vec3 re = reflect(dv, nw); float az = atan(re.x, re.z), li = 0.02 + 0.13 * bruit(grain, vec2(floor(az * 26.0) * 0.9, 3.5)), nua = smoothstep(0.45, 0.62, nuage(grain, re.xz / (abs(re.y) + 0.25) * 2.2 + 9.0)); vec3 cr = mix(mix(ciel_bas, ciel_haut, smoothstep(0.0, 0.7, re.y)), vec3(0.95), nua * 0.55 * (1.0 - nuit)); cr = mix(ciel_bas * vec3(0.34, 0.31, 0.27), cr, smoothstep(li - 0.01, li + 0.01, re.y)); float fr = 0.24 + 0.70 * pow(1.0 - max(dot(nw, -dv), 0.0), 3.0);
		vec3 piece = c * (0.35 + 0.3 * h); float ecl = nuit * nuit * step(0.66, h) * (0.9 + 0.65 * fract(h * 31.0)); vec3 lampe = mix(vec3(1.0, 0.62, 0.26), vec3(0.45, 0.75, 1.0), step(0.96, h));
#ifdef PIECES
		float pi = (1.0 - smoothstep(38.0, 70.0, -VERTEX.z)) * step(abs(n.y), 0.5) * (1.0 - smoothstep(0.14, 0.22, cl3));
		if (pi > 0.0) { // une pièce derrière chaque vitre : murs, sol, plafond et fond, calculés sans aucun triangle
			vec3 ta3 = normalize(cross(vec3(0.0, 1.0, 0.0), nf) + vec3(1e-5)), d = vec3(dot(dv, tourne(ta3)), dot(dv, ay), max(-dot(dv, tourne(nf)), 0.02)); d.xy += vec2(1e-4); vec3 R = vec3(3.7, 3.1, 4.2); vec2 p0 = vec2(dot(loc, ta3), loc.y), ce = floor(p0 / R.xy), f0 = p0 - ce * R.xy;
			float hp = fract(sin(dot(vec4(ce, floor(monde.xz * 0.02)), vec4(12.7, 78.2, 37.7, 11.3))) * 4375.5); vec2 tm = (step(vec2(0.0), d.xy) * R.xy - f0) / d.xy; float tz = R.z / d.z, t = min(tz, min(tm.x, tm.y)); vec3 h3 = vec3(f0 + d.xy * t, d.z * t);
			vec3 mu = mix(mix(vec3(0.62, 0.55, 0.42), vec3(0.50, 0.60, 0.58), step(0.4, hp)), vec3(0.66, 0.42, 0.33), step(0.78, hp)), co = mu;
			if (t == tm.y) { co = d.y > 0.0 ? vec3(0.72) + 1.6 * step(abs(h3.x - 1.85), 0.5) * step(abs(h3.z - 1.9), 0.10) * nuit : mix(vec3(0.34, 0.23, 0.15), vec3(0.48, 0.45, 0.41), step(0.5, hp)) * (0.85 + 0.15 * step(0.5, fract((h3.x + floor(h3.z / 0.6) * 0.3) / 0.6))); }
			else if (t == tz) { float xp = 0.5 + 1.6 * fract(hp * 7.0); co *= 1.0 - 0.55 * step(abs(h3.x - xp - 0.45), 0.45) * step(h3.y, 2.1); co = mix(co, mix(vec3(0.55, 0.20, 0.10), vec3(0.12, 0.28, 0.42), step(0.5, fract(hp * 13.0))), step(abs(h3.x - 2.9), 0.36) * step(abs(h3.y - 1.75), 0.26)); }
			else { co *= 0.82 - 0.35 * step(h3.y, 1.9) * step(abs(h3.z - 2.6), 0.8) * step(0.5, fract(hp * 17.0)); }
			co = mix(co, vec3(0.20, 0.13, 0.09) * (1.0 + hp), step(t == tz ? h3.y : 9.0, 0.85) * step(0.4, fract(hp * 5.0))); // un meuble au fond
			float jour = 0.09 + 0.62 * exp(-h3.z * 0.60), on = step(0.60, hp); vec3 lu = mix(vec3(1.0, 0.66, 0.32), vec3(0.72, 0.86, 1.0), step(0.90, hp)); vec3 pc = co * jour * (1.0 - nuit);
			float ri = fract(hp * 3.0), cv = ri < 0.45 ? 0.0 : 0.16 + 0.34 * fract(hp * 19.0), pl = 0.75 + 0.25 * sin(f0.x * 42.0); float vo = max(step(f0.x, cv * R.x), step(R.x * (1.0 - cv * 0.8), f0.x)) * step(0.01, cv); vec3 tis = mix(vec3(0.60, 0.56, 0.48), mix(vec3(0.42, 0.13, 0.10), vec3(0.20, 0.32, 0.36), step(0.5, fract(hp * 23.0))), step(0.6, fract(hp * 29.0))) * pl;
			pc = mix(pc, tis * 0.34 * (1.0 - nuit), vo); piece = mix(piece, pc, pi); ecl = mix(ecl, 0.0, pi); em += pi * on * nuit * nuit * lu * mix(co * (1.25 - 0.10 * h3.z), tis * 0.55 + 0.08, vo) * 1.4; }
#endif
		c = piece * (1.0 - fr); em = em * (1.0 - fr) + cr * fr * mix(0.95, 0.10, nuit) + ecl * lampe * 0.95 + soleil_col * 3.0 * pow(max(dot(re, soleil_dir), 0.0), 900.0);
	} else if (m == 4 || m == 18) { // tôles
		float p = m == 4 ? 38.0 : 22.0, net = 1.0 - smoothstep(0.02, 0.09, px); w.x = cos((m == 4 ? loc.x : q.x) * p) * 0.85 * net; fin = 0.5; float r = m == 4 ? smoothstep(0.46, 0.72, nuage(grain, loc.xz * 1.7 + monde.xz * 0.05)) : 0.0; c = mix(c * (0.85 + 0.2 * g1), lin(vec3(0.46, 0.26, 0.15)), r * 0.7); me = mix(0.45, 0.05, r); ru = mix(0.45, 0.92, r); c *= 1.0 - 0.18 * (0.5 - 0.5 * sin((m == 4 ? loc.x : q.x) * p)) * net;
	} else if (m == 5) { float j = joint(q, vec2(0.62, 0.42), 0.012, px); vec2 k = floor(q / vec2(0.62, 0.42)); c *= (0.84 + 0.30 * bruit(grain, k * 5.3)) * (1.0 - 0.6 * j) * (0.86 + 0.28 * g2) * (0.84 + 0.32 * e2.b); w.xy = pente(q, vec2(0.62, 0.42), 0.016, px) * 0.8; fin = 0.25; ru = mix(0.22, 0.85, j); sp = 0.6; enduit = true; }
	else if (m == 6) { vec2 t = vec2(0.24, 0.085), k = q; k.x += 0.12 * mod(floor(q.y / t.y), 2.0); float j = joint(k, t, 0.012, px); c = mix(c * (0.60 + 0.8 * bruit(grain, floor(k / t) * 7.7)) * (0.60 + 0.8 * e2.b), vec3(0.34, 0.30, 0.26), j * 0.8); w.xy = pente(k, t, 0.016, px) * 1.2; fin = 1.3; ru = 0.85; enduit = true; }
	else if (m == 7 || m == 13) { c *= (0.84 + 0.26 * g2) * (0.74 + 0.52 * e.a) * (0.84 + 0.32 * e2.b); w = vec3(e.r - 0.5, e.g - 0.5, 0.0) * 1.2; fin = 0.9; if (abs(n.y) < 0.6) { float cl = bruit(grain, vec2(q.x * 5.0, q.y * 0.4)); c *= 1.0 - 0.15 * smoothstep(0.52, 0.8, cl); if (m == 7) { c *= (0.91 + 0.18 * bruit(grain, floor(q / vec2(2.4, 1.55)) * 5.7)) * (1.0 - 0.34 * joint(q, vec2(2.4, 1.55), 0.03, px)); w.xy += pente(q, vec2(2.4, 1.55), 0.035, px) * 0.6; } } ru = m == 7 ? 0.9 : 0.72; enduit = m == 7; }
	else if (m == 8) { float v = bruit(grain, vec2(q.x * 3.0, q.y * 40.0)), v2 = bruit(grain, vec2(q.x * 3.0, q.y * 40.0 + 1.3)); c *= (0.46 + 1.02 * v) * (0.84 + 0.32 * e2.b); w.y = (v - v2) * 1.6 * (1.0 - smoothstep(0.01, 0.05, px)) + pente(q, vec2(2.2, 0.16), 0.010, px).y * 0.9; sp = 0.45; c *= 1.0 - 0.4 * joint(q, vec2(2.2, 0.16), 0.008, px); ru = 0.50 + 0.2 * v; }
	else if (m == 9) { vec2 t = UV * vec2(4.2, 3.0); float s = fract(t.x), r = fract(t.y), net = 1.0 - smoothstep(0.10, 0.35, px); w.x = cos(s * 6.283) * 1.25 * net; fin = 0.9; c *= (0.66 + 0.62 * bruit(grain, floor(t) * 6.1)) * (0.74 + 0.52 * e2.b) * mix(1.0, 0.62 + 0.45 * smoothstep(0.0, 0.25, r), net); ru = 0.8; }
	else if (m == 10) { vec2 k = q * 4.5, i = floor(k); float d = 9.0, h = 0.0; for (int a = -1; a < 2; a++) { for (int b = -1; b < 2; b++) { vec2 o = i + vec2(float(a), float(b)); vec2 r = vec2(bruit(grain, o * 7.1), bruit(grain, o * 5.3 + 90.0)); float l = length(k - o - r); if (l < d) { d = l; h = r.x; } } } float net = 1.0 - smoothstep(0.05, 0.2, px); c = mix(c, mix(lin(vec3(0.82, 0.66, 0.42)), lin(vec3(0.52, 0.42, 0.33)), h * 1.4) * (1.0 - 0.72 * smoothstep(0.42, 0.62, d)) * (0.62 + 0.76 * e2.b), net * 0.9); w.xy = (e.rg - 0.5) * 2.2; fin = 1.8; ru = 0.8; }
	else if (m == 11) { float s = fract(UV.y * 9.0), net = 1.0 - smoothstep(0.03, 0.12, px); c *= mix(0.8, 0.60 + 0.5 * s, net) * (0.9 + 0.2 * g2); w.y = (s - 0.5) * 1.2 * net; me = 0.45; ru = 0.42; }
	else if (m == 12) { c = texture(affiches, UV).rgb * 0.92; ru = 0.55; em = c * 0.55 * nuit; }
	else if (m == 14) { c *= 0.5 + 1.1 * bruit(grain, q * 60.0 + loc.z * 40.0); ru = 0.35; sp = 0.5; }
	else if (m == 15) { me = 0.85; ru = 0.24 + 0.16 * e2.b; sp = 0.6; }
	else if (m == 16) { c *= 0.8 + 0.35 * g2; ru = 0.95; sp = 0.1; em = c * max(dot(n, vec3(0.0, -1.0, 0.0)), 0.0) * 0.25 * (1.0 - nuit); }
	else if (m == 25) { float a = abs(feux - tt.r) < 0.25 ? 0.0 : abs(feux - 2.0 - tt.r) < 0.25 ? 1.0 : 2.0, l = c.g > c.r ? 0.0 : c.g > 0.2 ? 1.0 : 2.0; float on = step(abs(a - l), 0.1); em = c * on * 4.0; c *= 0.12 + 0.6 * on; ru = 0.3; }
	else if (m == 17) { em = c * 2.2; }
	else if (m == 19) { c *= tt.rgb; ru = 0.24; me = 0.25; sp = 0.6; c = mix(c, vec3(0.33, 0.22, 0.14), 0.45 * (1.0 - smoothstep(0.25, 0.75, loc.y)) * g2); }
	else if (m == 20) { em = c * mix(0.35, 5.0, nuit); ru = 0.2; } else if (m == 21) { em = c * mix(0.25, 3.0, nuit) + c * tt.a * 5.0; ru = 0.2; }
	else if (m == 22) { fin = 1.6; c *= 0.35 + 1.3 * bruit(grain, vec2(q.x * 26.0, q.y * 7.0)); ru = 0.95; sp = 0.15; }
	else if (m == 26 || m == 27) { // monuments : pierre de taille (murs) ou pierre sculptée, sans étirement sur les formes rondes ; éclairée par des projecteurs la nuit
		vec3 pw = pow(abs(n), vec3(4.0)); pw /= pw.x + pw.y + pw.z; vec4 t = texture(murs, loc.zy / 2.9) * pw.x + texture(murs, loc.xz / 2.9) * pw.y + texture(murs, loc.xy / 2.9) * pw.z, t2 = vec4(0.5);
		if (VERTEX.z > -45.0) { t2 = mix(texture(murs, loc.zy / 0.61 + 0.3) * pw.x + texture(murs, loc.xz / 0.61 + 0.3) * pw.y + texture(murs, loc.xy / 0.61 + 0.3) * pw.z, vec4(0.5), smoothstep(-25.0, -45.0, VERTEX.z)); }
		float v = nuage(grain, loc.xz * 0.45 + loc.y * 0.31), cote = 1.0 - smoothstep(0.35, 0.8, abs(n.y)); c *= (0.82 + 0.36 * t.b) * (0.84 + 0.32 * t2.b) * (0.90 + 0.20 * v) * 1.06;
		w = vec3(t.r - 0.5, t.g - 0.5, 0.0) * 1.5; w.xy += (t2.rg - 0.5) * 1.1 * (1.0 - smoothstep(0.004, 0.02, px)); c *= 1.0 - 0.17 * cote * smoothstep(0.58, 0.86, bruit(grain, vec2(q.x * 2.4, loc.y * 0.22)));
		if (m == 26) { vec2 b = vec2(1.44, 0.62), k = q; k.x += 0.72 * mod(floor(q.y / b.y), 2.0); c *= (0.93 + 0.14 * bruit(grain, floor(k / b) * 5.9)) * (1.0 - 0.34 * joint(k, b, 0.014, px) * cote); w.xy += pente(k, b, 0.022, px) * 0.9 * cote; }
		c = mix(c, c * vec3(0.70, 0.73, 0.60), 0.55 * smoothstep(0.55, 0.95, n.y) * v); ru = 0.74 + 0.16 * t.a; sp = 0.38; em = c * vec3(1.0, 0.74, 0.45) * nuit * (0.16 + 1.05 * exp(-loc.y * 0.050)) * (0.60 + 0.25 * cote - 0.30 * n.y);
	}
	else { c *= (0.82 + 0.36 * g2) * (0.80 + 0.40 * e2.b); fin = 0.7; ru = 0.62 + 0.2 * e2.a; }
#if !defined(CHOC) && !defined(DEDANS)
	if (m <= 2 && n.y > 0.8 && loc.y > 2.6) { float fl = smoothstep(0.40, 0.64, g2), cla = smoothstep(0.10, 0.45, max(c.r, max(c.g, c.b))); c = mix(c, lin(vec3(0.60, 0.57, 0.53)) * (0.66 + 0.55 * e.b) * mix(1.0, 0.56, fl) * (1.0 - 0.25 * joint(q, vec2(4.0), 0.03, px)), 0.85 * cla); ru = 0.9; } // toit-terrasse : chape grise, auréoles d'eau
#endif
#ifdef CHOC
	float ab = 0.0; for (int i = 0; i < nb_bosses; i++) { ab = max(ab, coupe(loc, i) * min(1.0, bosses[i].w * 7.0)); }
	if (ab > 0.01) { float a1 = bruit(grain, q * 7.0), a2 = bruit(grain, q * 7.0 + 0.37), a3 = bruit(grain, vec2(q.x * 3.0, q.y * 34.0));
		if (m == 3) { c = mix(c, vec3(0.55, 0.60, 0.62), ab * smoothstep(0.50, 0.62, max(a1, a3))); em *= 1.0 - ab; ru = mix(ru, 0.7, ab); }
		else { c = mix(c, vec3(0.20, 0.19, 0.18), smoothstep(0.52, 0.66, a3 + ab * 0.22) * ab * 1.3); c *= 1.0 - 0.55 * ab * smoothstep(0.35, 0.7, a1); w.xy += (vec2(a1, a2) - 0.5) * 6.5 * ab; em *= 1.0 - 0.9 * ab; ru = mix(ru, 0.62, ab); } }
#endif
#ifdef PIECES
	c *= creux * bave; em *= mix(1.0, creux, 0.6);
#endif
	w.xy += (e2.rg - 0.5) * fin * (1.0 - smoothstep(0.004, 0.02, px));
	if (enduit) { if (abs(n.y) < 0.5) { float cl = bruit(grain, vec2(q.x * 4.0, loc.y * 0.35)); c *= 1.0 - 0.12 * smoothstep(0.55, 0.85, cl) * smoothstep(0.3, 2.5, loc.y); c = mix(c, lin(vec3(0.60, 0.42, 0.29)), (1.0 - smoothstep(0.05, 1.1, loc.y + 0.9 * g2 - 0.4)) * 0.5); } }
	float lum = float(m != 17 && m != 20 && m != 21 && m != 12 && m != 3 && m != 25), pied = exp(-max(loc.y, 0.0) * 1.9) * (1.0 - smoothstep(0.35, 0.75, abs(n.y))); // ombre de contact, dessous sombres, chaleur renvoyée par la latérite
	c *= 1.0 - lum * (0.44 * pied + 0.40 * smoothstep(0.35, 0.95, -n.y)); em += c * vec3(0.30, 0.19, 0.11) * lum * (1.0 - nuit) * (1.0 - abs(n.y)) * exp(-loc.y * 0.30) * (1.0 - pied);
	if (mouille > 0.0 && m != 17 && m != 20 && m != 21) { c *= 1.0 - 0.24 * mouille * step(0.3, ru); ru = mix(ru, ru * 0.55, mouille); }
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
	if (dot(w, w) > 0.0 && pres > 0.0) { vec3 a = abs(n.y) > 0.6 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), n)), b = cross(n, a); NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(tourne(a * w.x + b * w.y), 0.0)).xyz * pres); }
	ALBEDO = c; ROUGHNESS = ru; METALLIC = me; SPECULAR = sp; EMISSION = em + lisere(NORMAL, VIEW, VIEW_MATRIX) * (c + 0.03) * 0.55 * (1.0 - 0.7 * nuit);
#ifdef DEDANS
	vec3 nm = normalize(tourne(FRONT_FACING ? n : -n)); EMISSION = em + (m == 17 || m == 20 || m == 21 ? vec3(0.0) : adouci((c * 0.90 + 0.035) * eclairage(monde, nm))); AO = occlusion; AO_LIGHT_AFFECT = 0.0;
#endif
}
