// Lointain : chaque bâtiment ou arbre devient une boîte de quelques faces, effacée en fondu quand le vrai modèle est affiché.
// INSTANCE_CUSTOM : case x, case z, genre (0 toit plat, 1 toit en pente, 2 mur, 3 feuillage, 4 palmier) + graine, rouge du toit ; COLOR : murs, alpha = 2 x numéro de façade + 1 si le bâtiment est haut
shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform vec2 origine; uniform float carre = 48.0; uniform vec2 centre; uniform float rayon = 0.0; uniform vec2 ancien = vec2(1e6); uniform float ancien_rayon = 0.0; uniform float fondu = 0.0; uniform float bas = 0.62; uniform float arbres = 0.6; uniform float nuit = 0.0;
uniform sampler2D facades : source_color, filter_linear_mipmap, repeat_disable; uniform vec4 plan[96]; uniform vec4 debuts[96]; // planche des façades : coin, points par mètre, hauteur (négative si le bâtiment a des vides) ; début des quatre autres vues
varying vec3 loc; varying vec3 nl; varying flat vec3 teinte; varying flat vec4 g; varying flat float reste; varying flat vec4 pl; varying flat vec4 de; varying flat vec3 ta;
void vertex() {
	g = INSTANCE_CUSTOM; vec2 c = (g.xy + 0.5) * carre + origine; vec3 t = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz)); float k = floor(g.z);
	if ((k == 0.0 || k == 2.0) && VERTEX.y > 0.7) { if (VERTEX.y > 0.9) { VERTEX.xz *= 2.5; } VERTEX.y = 1.0; }
	if (k == 2.0 && t.y < 1.0) { float e = mix(0.55, 1.0, VERTEX.y); VERTEX.xz = vec2(VERTEX.x - VERTEX.z, VERTEX.x + VERTEX.z) * e * vec2(1.25, 1.0); VERTEX.z *= 0.5; VERTEX.x *= 0.5; VERTEX.y += VERTEX.y * 0.9 * VERTEX.z * VERTEX.z * 4.0; NORMAL = normalize(vec3(NORMAL.x - NORMAL.z, NORMAL.y, NORMAL.x + NORMAL.z)); } // pirogue : coque en amande, les deux bouts relevés
	loc = VERTEX * t; nl = NORMAL; teinte = COLOR.rgb;
	int nf = k > 1.5 ? 0 : int(COLOR.a * 0.5 + 0.1); pl = nf > 0 ? plan[nf - 1] : vec4(0.0); de = nf > 0 ? debuts[nf - 1] : vec4(0.0); ta = t;
	float f = k > 2.5 ? arbres : mod(floor(COLOR.a + 0.5), 2.0) < 0.5 ? bas : 1.0; bool la = distance(c, centre) < rayon * f, avant = distance(c, ancien) < ancien_rayon * f; reste = la && !avant ? fondu : 1.0;
	if (la && (avant || fondu <= 0.0)) { VERTEX = vec3(0.0, -50.0, 0.0); }
}
void fragment() {
	if (reste < 0.999 && fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))) >= reste) { discard; }
	float k = floor(g.z), h = fract(g.z); vec3 c = teinte, em = vec3(0.0);
	if (pl.z > 0.0) { // la vraie façade, peinte une fois pour toutes
		float ht = abs(pl.w), y = loc.y; if (ta.y < ht - 1.0 && y > ta.y - 1.3) { y += ht - ta.y; } vec2 m, p; float d = 0.0; // étages en moins : la corniche reste en haut
		if (nl.y > 0.3) { m = loc.xz + ta.xz * 0.5; d = de.w; }
		else if (abs(nl.z) > 0.5) { m = vec2(nl.z > 0.0 ? loc.x + ta.x * 0.5 : ta.x * 0.5 - loc.x, ht - y); d = nl.z > 0.0 ? 0.0 : de.y; }
		else { m = vec2(nl.x > 0.0 ? ta.z * 0.5 - loc.z : loc.z + ta.z * 0.5, ht - y); d = nl.x > 0.0 ? de.x : de.z; }
		vec3 ax = dFdx(loc), ay = dFdy(loc); float a = length(ax), b = length(ay); p = pl.xy + vec2(d + 4.0, 4.0) + m * pl.z; vec4 x = textureLod(facades, p / vec2(textureSize(facades, 0)), clamp(log2(mix(min(a, b), max(a, b), 0.5) * pl.z) - 0.4, 0.0, 3.0));
		if (x.a < 0.25) { if (pl.w < 0.0) { discard; } x = vec4(0.45, 0.42, 0.38, 0.5); }
		c = x.rgb * 1.16 * mix(vec3(1.0), teinte, clamp(x.a * 2.0 - 1.0, 0.0, 1.0)); vec2 ca = floor(m / vec2(2.7, 3.2)); em = vec3(1.0, 0.62, 0.26) * step(abs(nl.y), 0.3) * (1.0 - smoothstep(0.05, 0.12, dot(x.rgb, vec3(0.33)))) * step(0.52, fract(sin(dot(ca + h * 91.0, vec2(12.98, 78.23))) * 437.5)) * nuit * 1.3;
	} else if (k < 1.5) {
		if (abs(nl.y) < 0.3) { vec2 q = vec2(abs(nl.x) > 0.5 ? loc.z : loc.x, loc.y); vec2 p = q / vec2(2.7, 3.1); vec2 f = abs(fract(p) - vec2(0.5, 0.52)); float px = max(fwidth(p.x), fwidth(p.y)), w = step(f.x, 0.23) * step(f.y, 0.22) * (1.0 - smoothstep(0.35, 1.0, px)); float a = fract(sin(dot(floor(p) + h * 91.0, vec2(12.98, 78.23))) * 437.5); c = mix(c * (0.92 + 0.10 * a), vec3(0.03, 0.045, 0.06), w * 0.85); c *= 0.82 + 0.18 * smoothstep(0.0, 2.0, loc.y); em = vec3(1.0, 0.62, 0.26) * w * step(0.55, a) * nuit * 1.3; }
		else if (k > 0.5) { c = mix(vec3(0.26, 0.06, 0.03), vec3(0.30, 0.27, 0.25), step(0.6, g.w)); if (g.w < 0.25) { c = vec3(0.05, 0.13, 0.30); } } else { c = c * 0.6 + 0.12; }
	} else if (k > 2.5) { c *= (0.55 + 0.5 * smoothstep(-0.6, 0.9, nl.y)) * (0.85 + 0.3 * fract(sin(dot(floor(loc * 3.0), vec3(12.9, 78.2, 37.7))) * 43.5)); if (loc.y < 0.0) { c = vec3(0.12, 0.08, 0.05); } }
	ALBEDO = c; ROUGHNESS = 0.9; EMISSION = em;
}
