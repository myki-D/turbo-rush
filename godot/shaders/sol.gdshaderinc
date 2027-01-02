// Tout le sol de la ville en une seule surface : boulevards, rues pavées, rues de sable, piste, trottoirs, terre, plage, lagune et mer.
// carte : R bord de la route, G longueur, B écart au milieu, A type * 32 + distance au carrefour. zones : R eau, G sable, B herbe.
uniform sampler2D carte : filter_linear, repeat_disable;
uniform sampler2D zones : filter_linear, repeat_disable;
uniform sampler2D relief : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bitume : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D terre : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ombre : filter_linear, repeat_disable;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec2 origine; uniform vec2 etendue;
uniform vec3 laterite : source_color = vec3(0.69, 0.50, 0.36); uniform vec3 orange : source_color = vec3(0.70, 0.41, 0.25); uniform vec3 herbe : source_color = vec3(0.40, 0.43, 0.22); uniform vec3 plage : source_color = vec3(0.86, 0.77, 0.60);
uniform float nuit = 0.0; uniform vec3 soleil = vec3(0.0, 1.0, 0.0); uniform vec3 eclat = vec3(1.0); uniform int pas = 0; uniform float humide = 1.0; uniform float mouille = 0.0; uniform float pluie = 0.0;
uniform sampler2D plan : source_color, filter_linear, repeat_disable; uniform float miroir = 0.0; // la ville renversée, dessinée depuis dessous
float caustique(vec2 p, float t) { mat2 m = mat2(vec2(-2.0, -1.0), vec2(1.0, -2.0)) * 0.42; vec3 a = vec3(p, t); float r = 9.0; for (int i = 0; i < 3; i++) { a.xy = m * a.xy; a.z *= 1.05; r = min(r, length(0.5 - fract(a.xy + 0.35 * sin(a.yx * 1.7 + a.z)))); } return pow(r, 5.0) * 26.0; }
varying vec3 monde;
void vertex() { monde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
const float RELIEF = 48.0; const float PROF = 0.14;
float creux(vec2 p, float l, float k) { vec4 t = textureLod(relief, p / RELIEF, l); return min(1.0, t.r * 0.22 + t.g * k); }
vec3 bande(float s, float g) { return mix(lin(vec3(0.72, 0.20, 0.14)), lin(vec3(0.90, 0.88, 0.83)), step(0.5, fract(s / 3.2))) * (0.70 + 0.35 * g); }
#ifdef LEGER
#define TERREF vec4(0.5)
#define BF vec4(0.5)
#define TERRE2 t1
#define B2 b1
#else
#define TERREF textureLod(terre, p.yx / 1.27 + 0.19, max(0.0, log2(px * 560.0)))
#define BF textureLod(bitume, q.yx / 0.47 + 0.23, max(0.0, log2(px * 1500.0)))
#define TERRE2 texture(terre, p / 23.0 + 0.37)
#define B2 texture(bitume, q / 11.0)
#endif
// L'aéroport : repère de la piste (outils/aeroport.py), marquages blancs, jaunes et rouges calculés ici, sans texture ni maille.
const vec2 AU = vec2(0.62033, -0.78434); const vec2 AN = vec2(-0.78434, -0.62033); const vec2 AEO = vec2(273.235, -254.305);
float cad(vec2 q, vec2 a, vec2 b, float px) { vec2 k = max(a - q, q - b); return 1.0 - smoothstep(-px * 0.5, px * 0.5, max(k.x, k.y)); }
float trait(vec2 q, vec2 a, vec2 b, float l, float px) { vec2 d = b - a; float t = clamp(dot(q - a, d) / dot(d, d), 0.0, 1.0); return 1.0 - smoothstep(l - px * 0.5, l + px * 0.5, length(q - a - d * t)); }
float chiffre(vec2 q, int n, float px) { // 0, 2 ou 4, sept segments, 7 m sur 20
	float r = n == 4 ? 0.0 : max(cad(q, vec2(0.0, 18.2), vec2(7.0, 20.0), px), cad(q, vec2(0.0), vec2(7.0, 1.8), px)); r = max(r, cad(q, vec2(5.2, 9.1), vec2(7.0, 20.0), px)); if (n != 0) { r = max(r, cad(q, vec2(0.0, 9.1), vec2(7.0, 10.9), px)); }
	if (n != 2) { r = max(r, max(cad(q, vec2(0.0, 9.1), vec2(1.8, 20.0), px), cad(q, vec2(5.2, 0.0), vec2(7.0, 10.9), px))); } if (n != 4) { r = max(r, cad(q, vec2(0.0), vec2(1.8, 10.9), px)); } return r; }
vec3 marques(vec2 q, float px) { // blanc, jaune, rouge
	vec3 m = vec3(0.0); float s = q.x, w = q.y, aw = abs(w);
	if (aw < 34.0 && s > 60.0 && s < 1530.0) { float b = min(s - 90.0, 1500.0 - s); vec2 k = vec2(aw, b); m.r = 1.0 - smoothstep(0.45, 0.45 + px, abs(aw - 29.0)); m.r *= step(0.0, b);
		if (b > 6.0 && b < 42.0) { m.r = max(m.r, cad(vec2(mod(aw, 3.6), b), vec2(0.9, 6.0), vec2(2.7, 42.0), px) * step(aw, 27.0)); }
		if (b > 52.0 && b < 76.0 && aw < 12.0) { bool sud = s < 800.0; float x = sud ? -w : w; m.r = max(m.r, max(chiffre(vec2(x + 9.0, b - 54.0), sud ? 0 : 2, px), chiffre(vec2(x - 2.0, b - 54.0), sud ? 4 : 2, px))); }
		if (b > 88.0) { m.r = max(m.r, (1.0 - smoothstep(0.45, 0.45 + px, aw)) * step(fract((b - 88.0) / 50.0), 0.6)); }
		m.r = max(m.r, cad(k, vec2(9.0, 300.0), vec2(17.0, 350.0), px)); for (int i = 0; i < 3; i++) { float y = i == 0 ? 170.0 : i == 1 ? 235.0 : 420.0; int nb = 3 - i; if (b > y && b < y + 24.0 && aw > 9.0 && aw < 9.0 + 3.6 * float(nb)) { m.r = max(m.r, cad(vec2(mod(aw - 9.0, 3.6), b), vec2(0.5, y), vec2(3.1, y + 22.5), px)); } } }
	if (w > 0.0) { float l = 0.22; // voies de circulation
		float j = trait(q, vec2(322.0, 120.0), vec2(1478.0, 120.0), l, px); float sb[4] = float[](322.0, 690.0, 1090.0, 1478.0); for (int i = 0; i < 4; i++) { j = max(j, trait(q, vec2(sb[i], 2.0), vec2(sb[i], 120.0), l, px)); float ds = abs(s - sb[i]); if (ds < 13.0 && abs(w - 66.0) < 2.6) { j = max(j, max(1.0 - smoothstep(0.15, 0.15 + px, min(abs(w - 67.6), abs(w - 66.7))), (1.0 - smoothstep(0.15, 0.15 + px, min(abs(w - 65.6), abs(w - 64.7)))) * step(fract(s / 1.8), 0.5))); } }
		j = max(j, max(trait(q, vec2(470.0, 2.0), vec2(610.0, 120.0), l, px), trait(q, vec2(1290.0, 2.0), vec2(1150.0, 120.0), l, px))); j = max(j, (1.0 - smoothstep(0.12, 0.12 + px, min(abs(w - 108.8), abs(w - 109.3)))) * step(309.0, s) * step(s, 1491.0) * step(13.5, min(min(abs(s - 322.0), abs(s - 690.0)), min(abs(s - 1090.0), abs(s - 1478.0)))));
		if (w > 119.0) { j = max(j, trait(q, vec2(385.0, 186.0), vec2(1330.0, 186.0), l, px)); j = max(j, trait(q, vec2(512.0, 120.0), vec2(512.0, 186.0), l, px)); j = max(j, trait(q, vec2(1060.0, 120.0), vec2(1060.0, 186.0), l, px)); float sh = s < 448.0 ? 385.0 : s < 556.0 ? 512.0 : 600.0; if (s < 640.0) { j = max(j, trait(q, vec2(sh, 186.0), vec2(sh, 286.0), l, px)); }
			if (s > 688.0 && s < 1052.0) { float x = mod(s - 688.0, 52.0) - 26.0; j = max(j, trait(vec2(x, w), vec2(0.0, 186.0), vec2(0.0, 262.0), l, px)); j = max(j, trait(vec2(x, w), vec2(-4.0, 261.0), vec2(4.0, 261.0), 0.2, px)); j = max(j, trait(vec2(x, w), vec2(-3.0, 244.3), vec2(3.0, 244.3), 0.15, px));
				float bx = abs(abs(x) - 22.0); m.b = max(m.b, (1.0 - smoothstep(0.16, 0.16 + px, bx)) * step(204.0, w) * step(w, 272.0)); m.b = max(m.b, (1.0 - smoothstep(0.16, 0.16 + px, min(abs(w - 204.0), abs(w - 272.0)))) * step(abs(x), 22.0)); float hx = abs(x) - 22.9, zz = step(22.6, abs(x)) * step(abs(x), 25.4) * step(210.0, w) * step(w, 268.0); m.r = max(m.r, zz * step(fract((w + hx) / 3.0), 0.18)); }
			if (s > 1078.0 && s < 1302.0) { float x = mod(s - 1077.5, 55.0) - 27.5; if (s > 1297.5) { x = 40.0; } j = max(j, trait(vec2(x, w), vec2(0.0, 186.0), vec2(0.0, 222.0), l, px)); m.b = max(m.b, (1.0 - smoothstep(0.16, 0.16 + px, abs(length(vec2(x, w - 206.0)) - 22.0)))); }
			if (abs(w - 281.0) < 4.2 && s > 345.0 && s < 1340.0) { m.r = max(m.r, 1.0 - smoothstep(0.12, 0.12 + px, abs(abs(w - 280.8) - 3.4))); m.r = max(m.r, (1.0 - smoothstep(0.08, 0.08 + px, abs(w - 280.8))) * step(fract(s / 6.0), 0.5)); } }
		m.g = j; }
	return m; }
void fragment() {
	vec2 p = monde.xz; vec3 v = CAMERA_POSITION_WORLD - monde; float d = length(v); v /= d; vec2 uz = (p - origine) / etendue;
	vec4 c = texture(carte, uz), z = texture(zones, uz); { vec4 k = texelFetch(carte, clamp(ivec2(uz * vec2(textureSize(carte, 0))), ivec2(0), textureSize(carte, 0) - 1), 0); if (abs(k.a - c.a) > 2.0 || abs(k.g - c.g) > 2.5 || abs(k.b - c.b) > 2.5) { c.gba = k.gba; } } // pas de mélange entre deux rues
	 float px = max(fwidth(p.x) + fwidth(p.y), 0.002), e = c.r, am = abs(c.b); int ty = int(floor(c.a / 32.0)); float aut = c.a - float(ty) * 32.0 - 6.0; bool ds = all(greaterThan(uz, vec2(0.0))) && all(lessThan(uz, vec2(1.0))); if (!ds) { e = 40.0; ty = 0; aut = 20.0; }
	float gros = bruit(grain, p / 9.0), g2 = nuage(grain, p / 34.0), g3 = nuage(grain, p / 3.1); vec4 t1 = texture(terre, p / 5.3), t2 = TERRE2;
	float prs = 1.0 - smoothstep(0.006, 0.03, px); vec4 tf = vec4(0.5); if (prs > 0.01) { tf = TERREF; } // grain fin, de près
	// terre, sable de rue, herbe sèche, plage
	float vert = smoothstep(0.50, 0.66, g2 + (t1.b - 0.5) * 0.3 + z.b * 0.45 - 0.05); vec3 col = mix(mix(laterite, orange, smoothstep(0.42, 0.62, nuage(grain, p / 71.0 + 5.0))), plage, z.g) * (0.34 + 1.26 * t1.b) * (1.0 + (tf.b - 0.5) * 1.5 * prs); col = mix(col, mix(herbe, lin(vec3(0.62, 0.56, 0.36)), smoothstep(0.35, 0.7, g3) * (1.0 - z.b * 0.7)) * (0.16 + 1.63 * t1.b), vert * (1.0 - z.g)); col *= 0.64 + 0.72 * t2.b;
	float mir = 0.0, om = 1.0, rug = 0.95, spec = 0.2; vec3 n = normalize(vec3((t1.r - 0.5) * 1.9 + (t2.r - 0.5) * 0.9 + (tf.g - 0.5) * 1.1 * prs, 1.0, (t1.g - 0.5) * 1.9 + (t2.g - 0.5) * 0.9 + (tf.r - 0.5) * 1.1 * prs));
	if (z.g > 0.3) { col = mix(col, col * 0.62, smoothstep(0.40, 0.49, z.r)); rug = mix(rug, 0.45, smoothstep(0.43, 0.49, z.r)); }
	float loin = 1.0 - smoothstep(70.0, 170.0, d);
	if (e < 4.2) {
		bool goudron = ty < 2 || ty == 4; float bord = ty == 3 ? 1.4 * (gros - 0.5) + 0.8 * (g3 - 0.5) : 0.0, fl = ty == 3 ? 0.9 : px, route = 1.0 - smoothstep(-fl, fl, e + bord);
		float kerb = ty == 3 || ty == 4 ? 0.0 : (1.0 - route) * (1.0 - smoothstep(0.32 - px, 0.32 + px, e)), trot = goudron && ty != 4 ? (1.0 - route) * (1.0 - kerb) * (1.0 - smoothstep(3.0 - px, 3.0 + px, e + (gros - 0.5) * 0.5)) : 0.0;
		float tp = ty == 0 ? (1.0 - smoothstep(1.55 - px, 1.55 + px, am)) * step(7.0, aut) : 0.0; // terre-plein du boulevard
		if (trot > 0.0 || (tp > 0.0 && am < 1.35)) { vec2 q = p / vec2(0.4, 0.2); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = abs(fract(q) - 0.5); float j = max(smoothstep(0.455, 0.485, f.x), smoothstep(0.42, 0.47, f.y)) * (1.0 - smoothstep(0.02, 0.09, px)); vec3 pv = lin(vec3(0.66, 0.60, 0.53)) * (0.78 + 0.36 * bruit(grain, floor(q) * 7.3)) * (0.8 + 0.4 * g2) * (1.0 - 0.45 * j); pv *= mix(vec3(1.0), lin(vec3(0.86, 0.62, 0.52)) * 1.35, step(0.5, fract(floor(q.y) / 12.0)) * 0.55); pv = mix(pv, laterite * (0.6 + 0.6 * t1.b), smoothstep(0.38, 0.66, gros * 0.6 + g3 * 0.4) * 0.75); col = mix(col, pv, trot); n = normalize(mix(n, vec3(0.0, 1.0, 0.0), trot * 0.8)); }
		if (kerb > 0.0) { col = mix(col, ty == 2 ? lin(vec3(0.62, 0.58, 0.52)) * (0.7 + 0.4 * gros) : bande(c.g, gros), kerb); n = normalize(mix(n, vec3(0.0, 1.0, 0.0), kerb)); rug = mix(rug, 0.7, kerb); if (ty != 2) { col *= 1.0 - kerb * (0.34 * (1.0 - smoothstep(0.07, 0.07 + px, e)) - 0.16 * smoothstep(0.02 + px, 0.0, abs(e - 0.09))); } }
		if (route > 0.0) {
			vec3 as; vec3 nr = vec3(0.0, 1.0, 0.0); float ru = 0.9, eau = 0.0, so = 1.0; float poussiere = smoothstep(-2.6, 0.2, e + (gros - 0.5) * 2.6);
			if (goudron) {
				float can = (1.0 - smoothstep(0.42 - px, 0.42 + px, -e)) * (ty == 4 ? 0.0 : 1.0);
				vec2 q = p; float k = ty == 4 ? 0.0 : smoothstep(0.56, 0.66, bruit(grain, p / 47.0)), cr = 0.0, l = max(0.0, log2(max(length(dFdx(p)), length(dFdy(p))) * 1024.0 / RELIEF));
#ifndef LEGER
				if (loin > 0.0 && pas > 0) { float s = 1.0 / float(pas), hh = 0.0; vec2 st = -v.xz / max(v.y, 0.14) * PROF * loin * s; float a = creux(q, l, k), b = a; for (int i = 0; i < pas; i++) { if (a <= hh) { break; } b = a; hh += s; q += st; a = creux(q, l, k); } if (hh > 0.0) { float u = a - hh, w = b - hh + s, y = w / max(1e-4, w - u); q += st * (y - 1.0); cr = hh + s * (y - 1.0); } }
#endif
				vec4 r = textureLod(relief, q / RELIEF, l), b1 = texture(bitume, q / 1.7), b2 = B2, bf = vec4(0.5); if (prs > 0.01) { bf = BF; } float eps = max(0.04, exp2(l) * 0.03);
#ifdef LEGER
				vec2 g = vec2(0.0);
#else
				vec2 g = loin > 0.0 ? vec2(creux(q + vec2(eps, 0.0), l, k) - creux(q - vec2(eps, 0.0), l, k), creux(q + vec2(0.0, eps), l, k) - creux(q - vec2(0.0, eps), l, k)) * PROF / (2.0 * eps) * loin : vec2(0.0);
#endif
				as = lin(vec3(0.50, 0.485, 0.47)) * (0.30 + 1.38 * b1.b) * (0.64 + 0.72 * b2.a) * (1.0 + (bf.b - 0.5) * 1.3 * prs) * (0.84 + 0.34 * g2); float voie = ty == 0 ? abs(fract((am - 1.5) / 5.6) - 0.5) : abs(am / 4.0 - 1.0); as *= 1.0 - 0.13 * smoothstep(0.30, 0.10, abs(voie - 0.17)); // traces des roues
				as = mix(as, as * 0.8, smoothstep(0.64, 0.67, bruit(grain, p / 13.0 + 40.0)) * 0.6); as = mix(as, laterite * (0.55 + 0.6 * t1.b), poussiere * 0.6);
				float us = 0.45 + 0.55 * smoothstep(0.32, 0.6, b1.b + g2 - 0.45), li = 0.0;
				if (ty == 4) { vec2 aq = vec2(dot(p - AEO, AU), dot(p - AEO, AN)); vec3 mq = marques(aq, px); float be = smoothstep(131.0 - px, 131.0 + px, aq.y); vec2 dl = abs(fract(aq / 7.5) - 0.5) * 7.5; float jd = smoothstep(3.69 - px * 0.5, 3.71 + px * 0.5, max(dl.x, dl.y)) * (1.0 - smoothstep(0.10, 0.5, px)); // dalles de béton du tarmac, gomme des roues sur la piste
					as = mix(as, lin(vec3(0.66, 0.65, 0.62)) * (0.45 + 1.0 * b1.b) * (0.80 + 0.36 * g2) * (0.90 + 0.2 * bruit(grain, floor(aq / 7.5) * 5.3)) * (1.0 - 0.55 * jd), be); float aw = abs(aq.y), bt = min(aq.x - 90.0, 1500.0 - aq.x); as *= 1.0 - (1.0 - be) * 0.52 * smoothstep(13.0, 3.0, aw) * smoothstep(120.0, 260.0, bt) * smoothstep(620.0, 380.0, bt) * (0.55 + 0.6 * bruit(grain, vec2(aq.y * 3.0, aq.x * 0.05))); as *= 1.0 - be * 0.30 * smoothstep(0.55, 0.85, g3) * step(190.0, aq.y);
					as = mix(as, vec3(0.74, 0.73, 0.70), mq.r * (0.55 + 0.45 * us)); as = mix(as, lin(vec3(0.95, 0.74, 0.10)), mq.g * (0.6 + 0.4 * us)); as = mix(as, lin(vec3(0.80, 0.13, 0.10)), mq.b * (0.6 + 0.4 * us)); }
				else if (aut > 1.0) {
					if (ty == 0) { li = (1.0 - smoothstep(0.07, 0.07 + px, abs(am - 7.2))) * step(fract(c.g / 9.0), 0.36); li = max(li, 1.0 - smoothstep(0.07, 0.07 + px, abs(e + 0.6))); }
					else if (ty == 1) { li = (1.0 - smoothstep(0.07, 0.07 + px, am)) * step(fract(c.g / 9.0), 0.4); }
					if (ty < 2 && aut < 7.2) { li = step(2.4, aut) * step(aut, 5.6) * step(fract(c.b / 1.1), 0.5) * step(e, -0.7); li = max(li, step(6.3, aut) * step(aut, 6.75) * step(0.15, c.b) * step(e, -0.7)); } // passages piétons et ligne d'arrêt
				}
				as = mix(as, vec3(0.72, 0.70, 0.64), li * us * 0.85); float trou = smoothstep(0.12, 0.42, r.g * k) * loin; as = mix(as, laterite * (0.16 + 0.75 * t1.b * t2.b * 1.6) * (0.65 + 0.5 * g3), trou); as = mix(as, orange * (0.30 + 0.75 * t1.b), smoothstep(0.46, 0.74, g3 * 0.55 + g2 * 0.45 + 0.10 * poussiere) * 0.42 * (1.0 - trou)); // poussière de latérite que le vent pose sur le goudron
				 as *= 1.0 - 0.55 * smoothstep(0.16, 0.8, r.r) * (1.0 - trou) * loin;
				if (can > 0.0) { float jo = smoothstep(0.47, 0.49, abs(fract(c.g / 1.0) - 0.5)) * (1.0 - smoothstep(0.05, 0.2, px)), gr = step(fract(c.g / 17.0), 0.045) * step(0.08, -e) * step(-e, 0.38), ba = step(0.45, fract(c.g * 14.0)) * (1.0 - smoothstep(0.02, 0.06, px)); vec3 be = lin(vec3(0.60, 0.575, 0.53)) * (0.62 + 0.5 * b1.b) * (0.82 + 0.3 * g2) * (1.0 - 0.45 * jo); be = mix(be, laterite * 0.5, smoothstep(0.40, 0.70, g3) * 0.55); be *= 1.0 - 0.38 * smoothstep(0.16, 0.0, -e); be = mix(be, mix(vec3(0.012), vec3(0.10, 0.095, 0.09), ba), gr); as = mix(as, be, can); so = mix(so, 1.0, can); } // caniveau de béton, grilles, ombre de la bordure
				if (ty < 2 && aut > 9.0) { vec2 u = vec2(fract(c.g / 46.0 + 0.31) * 46.0 - 23.0, c.b - (ty == 0 ? 5.9 : 1.9)); float l1 = length(u); if (l1 < 0.40) { float mo2 = step(0.5, fract(u.x * 9.0)) * step(0.5, fract(u.y * 9.0)) * (1.0 - smoothstep(0.02, 0.05, px)); as = mix(as, vec3(0.055, 0.05, 0.048) * (1.0 + 1.2 * mo2), 1.0 - smoothstep(0.34, 0.34 + px, l1)); as *= 1.0 - 0.6 * smoothstep(0.03, 0.0, abs(l1 - 0.36)); } } // plaques d'égout
				if (ty < 2 && aut > 11.0) { float ca = fract(c.g / 83.0 + 0.6) * 83.0; float ra = step(ca, 6.5) * step(0.8, am) * step(am, 2.5 + 1.6 * bruit(grain, floor(vec2(c.g / 83.0, 3.0)) * 9.0)); float bo = min(min(ca, 6.5 - ca), am - 0.8); as = mix(as, lin(vec3(0.33, 0.325, 0.32)) * (0.7 + 0.6 * b1.b), ra * 0.8); as *= 1.0 - 0.5 * ra * (1.0 - smoothstep(0.03, 0.08 + px, bo)); } // tranchées rebouchées
				if (ty < 2 && aut > 0.0 && aut < 22.0) { as *= 1.0 - 0.30 * smoothstep(0.52, 0.72, g3) * smoothstep(22.0, 6.0, aut) * smoothstep(0.9, 0.2, abs(voie - 0.02)); } // huile avant les feux
				float fq = smoothstep(0.56, 0.66, bruit(grain, p / 61.0 + 37.3)) * humide; eau = ty == 4 ? 0.0 : max(smoothstep(0.50, 0.58, r.b * fq), smoothstep(0.62, 0.74, cr) * humide * fq) * (1.0 - smoothstep(120.0, 260.0, d)); float mo = smoothstep(0.05, 0.45, max(r.b * fq, eau)); as *= 1.0 - 0.45 * mo;
				nr = normalize(vec3(g.x + ((b1.r - 0.5) * 2.2 + (bf.g - 0.5) * 2.0 * prs) * loin, 1.0, g.y + ((b1.g - 0.5) * 2.2 + (bf.r - 0.5) * 2.0 * prs) * loin)); ru = mix(mix(0.9, 0.72, b1.b * 0.6), 0.45, mo); so = 1.0 - 0.5 * cr;
			} else if (ty == 2) { // pavés autobloquants
				vec2 q = p / vec2(0.26, 0.15); q.x += 0.5 * mod(floor(q.y), 2.0) + 0.10 * sin(p.y / 0.15 * 6.283); vec2 f = abs(fract(q) - 0.5); float net = 1.0 - smoothstep(0.02, 0.075, px), j = max(smoothstep(0.42, 0.475, f.x), smoothstep(0.37, 0.45, f.y)) * net; as = lin(vec3(0.60, 0.555, 0.50)) * (0.74 + 0.42 * bruit(grain, floor(q) * 7.3)) * (0.78 + 0.44 * g2) * (0.86 + 0.28 * t2.b); as = mix(as, laterite * 0.55, j * 0.75); as = mix(as, laterite * (0.6 + 0.6 * t1.b), max(poussiere * 0.8, smoothstep(0.56, 0.75, gros * 0.5 + g3 * 0.5) * 0.7)); nr = normalize(vec3((fract(q.x) - 0.5) * j * 0.9, 1.0, (fract(q.y) - 0.5) * j * 0.9)); ru = 0.86;
			} else { // rue de sable : ornières
				as = mix(laterite, plage, 0.45) * (0.70 + 0.5 * t1.b) * (0.85 + 0.3 * g2); as *= 1.0 - 0.16 * smoothstep(0.45, 0.15, abs(am - 1.3 + (gros - 0.5) * 0.7)); nr = n; ru = 0.97;
			}
			if (eau > 0.0) { vec2 o = vec2(bruit(grain, p * 6.0 + TIME * vec2(1.7, 0.9)), bruit(grain, p.yx * 6.5 - TIME * vec2(1.1, 1.5))) - 0.5; nr = normalize(mix(nr, vec3(o.x * 0.035, 1.0, o.y * 0.035), eau)); ru = mix(ru, 0.03, eau); mir = max(mir, eau * route); }
			col = mix(col, as, route); n = normalize(mix(n, nr, route)); rug = mix(rug, ru, route); spec = mix(spec, mix(0.4, 0.6, eau), route); om = mix(1.0, so, route);
		}
		if (tp > 0.0) { float bo = smoothstep(1.24 - px, 1.24 + px, am); vec3 k = mix(mix(laterite * (0.6 + 0.6 * t1.b), herbe * (0.5 + t1.b), smoothstep(0.45, 0.6, g3)), bande(c.g, gros), bo); col = mix(col, k, tp); rug = mix(rug, 0.85, tp); n = normalize(mix(n, vec3(0.0, 1.0, 0.0), tp * bo)); }
	}
	if (mouille > 0.0 && ds) { // après la pluie : tout fonce et luit, l'eau reste dans les creux
		bool dur = e < 0.0 && (ty < 2 || ty == 4); float fl = mouille * smoothstep(0.58, 0.64, bruit(grain, p / 23.0 + 71.0) * 0.62 + g3 * 0.38) * (1.0 - z.g) * (1.0 - smoothstep(130.0, 240.0, d)) * (ty == 4 ? 0.0 : 1.0);
		col *= 1.0 - (dur ? 0.42 : 0.34) * mouille * (1.0 - 0.6 * nuit); rug = mix(rug, dur ? 0.30 + 0.25 * nuit : 0.62, mouille); spec = mix(spec, 0.5, mouille); col = mix(col, dur ? col * 0.55 : laterite * (0.22 + 0.25 * nuit), fl);
		vec3 nf = vec3(0.0, 1.0, 0.0); if (pluie > 0.0 && d < 32.0) { vec2 o = vec2(0.0); for (int i = 0; i < 2; i++) { vec2 r = p * (2.1 + 0.9 * float(i)) + 17.0 * float(i), k = floor(r), f = fract(r) - 0.5; float h = fract(sin(dot(k, vec2(12.98, 78.23))) * 4375.85), t = fract(TIME * 1.4 + h), l = length(f), a = sin((l - t * 0.5) * 42.0) * smoothstep(0.10, 0.0, abs(l - t * 0.46)) * (1.0 - t); o += f / max(l, 0.02) * a; } nf = normalize(vec3(o.x * 0.30, 1.0, o.y * 0.30) ); }
		n = normalize(mix(n, nf, max(fl, mouille * (dur ? 0.45 : 0.1)))); rug = mix(rug, 0.05, fl); om = mix(om, 1.0, fl); mir = max(mir, max(fl, mouille * (dur ? 0.42 : 0.0)));
	}
	vec3 scint = vec3(0.0); float dw = (128.0 / 255.0 - z.r) * 255.0 / 4.0; // eau : distance à la rive
	if (dw < 2.0 && e > 0.6) {
		if (d < 260.0 && ds) { // de près : rive arrondie, sans les facettes de la carte
			vec2 tz = vec2(textureSize(zones, 0)), q0 = uz * tz - 0.5, k0 = floor(q0), f0 = q0 - k0, w0 = (1.0 - f0) * (1.0 - f0) * (1.0 - f0) / 6.0, w3 = f0 * f0 * f0 / 6.0, w1 = 2.0 / 3.0 - 0.5 * f0 * f0 * (2.0 - f0), g0 = w0 + w1, h0 = (k0 - 0.5 + w1 / g0) / tz, h1 = (k0 + 1.5 + w3 / (1.0 - g0)) / tz;
			float zr = mix(mix(texture(zones, h1).r, texture(zones, vec2(h0.x, h1.y)).r, g0.x), mix(texture(zones, vec2(h1.x, h0.y)).r, texture(zones, h0).r, g0.x), g0.y); dw = mix((128.0 / 255.0 - zr) * 255.0 / 4.0, dw, smoothstep(180.0, 260.0, d)); }
		float mer = z.g > 0.5 || uz.y > 1.0 || uz.x > 0.80 && uz.y > 0.66 ? 1.0 : 0.0; float va = mer * (sin(TIME * 0.7 + bruit(grain, p / 40.0) * 9.0) * 2.2 + (g3 - 0.5) * 3.0), q = smoothstep(0.35, -0.35, dw + va * 0.6);
		vec2 a1 = p / 7.0 + TIME * vec2(0.21, 0.13), a2 = p / 3.1 - TIME * vec2(0.17, 0.29); vec2 o = vec2(nuage(grain, a1 * 2.0) - 0.5, nuage(grain, a2.yx * 2.0) - 0.5) * mix(0.10, 0.38, mer) / (1.0 + d * 0.006); float f = smoothstep(0.0, -mix(6.0, 55.0, mer), dw);
		vec3 w = mix(mix(lin(vec3(0.42, 0.44, 0.34)), lin(vec3(0.25, 0.32, 0.27)), f), mix(lin(vec3(0.24, 0.58, 0.58)), lin(vec3(0.03, 0.27, 0.42)), f), mer); float rf = souffle(p, TIME); w *= 1.0 - 0.22 * rf; o *= 1.0 + 0.7 * rf; float ec = mer * (smoothstep(0.55, 0.8, g3 + 0.35 * smoothstep(-5.0, 0.0, dw + va)) * smoothstep(-9.0, -0.5, dw + va) + smoothstep(0.72, 0.85, sin((dw + va) * 0.33 + TIME * 0.55) * 0.5 + 0.35 + 0.35 * g3) * smoothstep(-42.0, -12.0, dw) * 0.8); ec = clamp(ec, 0.0, 1.0);
		if (ec > 0.0 && d < 140.0) { float de = 1.0 - smoothstep(40.0, 140.0, d); vec2 m1 = p + o * 1.6 + vec2(0.0, sin(TIME * 0.35)) * 0.4; float l1 = abs(bruit(grain, m1 * 13.0) - bruit(grain, m1.yx * 11.0 + 31.0)), l2 = abs(bruit(grain, m1 * 31.0 + TIME * 0.5) - bruit(grain, m1.yx * 27.0 + 9.0)); float de2 = max(smoothstep(0.20, 0.02, l1), 0.7 * smoothstep(0.16, 0.02, l2) * smoothstep(0.3, 0.9, ec)); ec = mix(ec, ec * (0.10 + 0.75 * de2), de); } // de près, l'écume est une dentelle sur l'eau claire
		w = mix(w, vec3(0.74, 0.77, 0.78), ec); col = mix(col, w, q); rug = mix(rug, mix(0.06, 0.6, clamp(ec, 0.0, 1.0)), q); spec = mix(spec, 0.6, q); n = normalize(mix(n, vec3(o.x, 1.0, o.y), q)); om = mix(om, 1.0, q); mir = mix(mir, 1.0 - clamp(ec, 0.0, 1.0), q);
		float fd = max(0.0, -dw) / mix(9.0, 24.0, mer), cl = q * exp(-fd * 1.7); if (cl > 0.01 && d < 160.0) { vec2 pr = p + v.xz / max(v.y, 0.25) * -min(fd, 1.0) * 0.8 + o * 0.6; vec4 f1 = texture(terre, pr / 4.1); vec3 fo = mix(laterite, plage, 0.35 + 0.65 * z.g) * (0.30 + 0.85 * f1.b); fo = mix(fo, vec3(0.20, 0.13, 0.09) * (0.5 + f1.b), smoothstep(0.56, 0.62, nuage(grain, pr / 2.3))); fo *= mix(vec3(1.0), mer > 0.5 ? vec3(0.30, 0.66, 0.64) : vec3(0.72, 0.82, 0.58), clamp(fd * 1.4, 0.0, 1.0)); fo += eclat * vec3(1.0, 0.95, 0.80) * mix(0.55, 0.34, mer) * caustique(pr * 0.55, TIME * 0.9) * smoothstep(0.02, 0.25, fd) * (1.0 - smoothstep(70.0, 160.0, d)); fo *= mix(1.0, 0.62, mer); col = mix(col, fo, cl * mix(0.85, 0.72, mer) * (1.0 - clamp(ec, 0.0, 1.0))); } // eau claire près du bord : on voit le fond, et la lumière y danse
		if (d < 420.0) { vec2 s1 = vec2(bruit(grain, p * 9.0 + TIME * 5.0), bruit(grain, p.yx * 11.0 - TIME * 6.0)) - 0.5; vec3 ns = normalize(vec3(o.x + s1.x * 0.5, 1.0, o.y + s1.y * 0.5)); scint = eclat * pow(max(dot(reflect(-v, ns), soleil), 0.0), 220.0) * 5.0 * q * smoothstep(420.0, 160.0, d); } // le soleil scintille sur l'eau
	}
	if (nuit > 0.0 && e < 12.0 && ty != 4) { // halos des lampadaires, posés tous les 39 m sur le terre-plein, tous les 26 à 34 m ailleurs
		float pl = ty == 0 ? 39.0 : ty == 1 ? 26.0 : 34.0, u = (fract((c.g - 10.0) / pl + 0.5) - 0.5) * pl, w = ty == 0 ? am - 4.0 : ty == 3 ? 99.0 : am * 0.7; EMISSION = col * vec3(1.0, 0.66, 0.34) * exp(-(u * u + w * w) / 62.0) * 1.7 * nuit; }
	if (ds) { float oc = texture(ombre, uz).r; col *= 1.0 - 0.55 * oc; om *= 1.0 - 0.5 * oc; }
	if (miroir > 0.0 && mir > 0.01 && d < 480.0) {
		vec3 r = reflect(-v, n); float cs = max(dot(v, n), 0.0), fr = mix(0.10, 1.0, pow(1.0 - cs, 3.0)); vec2 u = vec2(1.0 - SCREEN_UV.x, SCREEN_UV.y) + vec2(-(VIEW_MATRIX * vec4(n, 0.0)).x, 0.6 * n.z) * vec2(0.55, 0.75) * clamp(1.0 - d / 300.0, 0.15, 1.0); vec3 re = texture(plan, clamp(u, 0.002, 0.998)).rgb;
		float k = mir * fr; col *= 1.0 - k; spec *= 1.0 - mir; EMISSION += re * k * 0.95;
	}
	EMISSION += scint; ALBEDO = col; ROUGHNESS = rug; SPECULAR = spec; AO = om; AO_LIGHT_AFFECT = 0.7; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
