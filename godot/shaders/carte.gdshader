// Plan de Lomé calculé point par point à partir des distances aux rues : net à tous les zooms et sur tous les écrans.
// Sert à la grande carte et au petit plan rond. carte : R bord de la route, A type * 32. zones : R eau, G sable, B herbe. ombre : emprise des bâtiments.
shader_type canvas_item;
uniform sampler2D carte : filter_linear, repeat_disable; uniform sampler2D zones : filter_linear, repeat_disable; uniform sampler2D ombre : filter_linear, repeat_disable;
uniform vec2 etendue; uniform vec2 centre; // mètres
uniform vec2 taille; // du dessin, en points
uniform float zoom = 1.0; // points par mètre
uniform float cap = 0.0; uniform float sombre = 0.0; uniform bool rond = false; uniform float voile = 1.0;
uniform vec2 route[32]; uniform int points = 0; uniform float trait = 5.0;
float boul(ivec2 p, ivec2 t) { return floor(texelFetch(carte, clamp(p, ivec2(0), t - 1), 0).a / 32.0) < 0.5 ? 1.0 : 0.0; }
void fragment() {
	vec2 q = (UV - 0.5) * taille; float c = cos(cap), s = sin(cap); vec2 m = centre + vec2(c * q.x + s * q.y, -s * q.x + c * q.y) / zoom, uz = m / etendue;
	float px = max(length(vec2(dFdx(m.x), dFdy(m.x))), 1e-4), pp = 1.0 / zoom; // un pixel, un point, en mètres
	bool dans = all(greaterThan(uz, vec2(0.0))) && all(lessThan(uz, vec2(1.0)));
	vec4 z = texture(zones, clamp(uz, vec2(0.002), vec2(0.998))); vec2 tc = vec2(textureSize(carte, 0)); float e = texture(carte, uz).r;
	// type de la rue la plus proche : on regarde un peu vers elle, pour que le contour garde la bonne couleur
	vec2 g = vec2(texture(carte, uz + vec2(2.0 / tc.x, 0.0)).r - texture(carte, uz - vec2(2.0 / tc.x, 0.0)).r, texture(carte, uz + vec2(0.0, 2.0 / tc.y)).r - texture(carte, uz - vec2(0.0, 2.0 / tc.y)).r);
	vec2 uv2 = uz - (length(g) > 0.01 ? normalize(g) : vec2(0.0)) * (max(e, 0.0) + 2.0) / etendue; int ty = int(floor(texelFetch(carte, clamp(ivec2(uv2 * tc), ivec2(0), ivec2(tc) - 1), 0).a / 32.0));
	vec3 terre = mix(vec3(0.949, 0.937, 0.913), vec3(0.128, 0.145, 0.175), sombre), herbe = mix(vec3(0.760, 0.880, 0.710), vec3(0.135, 0.215, 0.175), sombre), plage = mix(vec3(0.965, 0.900, 0.735), vec3(0.330, 0.300, 0.225), sombre), eau = mix(vec3(0.560, 0.780, 0.915), vec3(0.090, 0.215, 0.340), sombre), bati = mix(vec3(0.865, 0.845, 0.810), vec3(0.190, 0.210, 0.245), sombre);
	vec3 col = mix(terre, herbe, smoothstep(0.35, 0.65, z.b)); col = mix(col, plage, smoothstep(0.35, 0.65, z.g));
	if (dans) { float b = smoothstep(0.52, 0.66, texture(ombre, uz).r) * smoothstep(0.35, 0.8, zoom); col = mix(col, bati, b); col *= 1.0 - 0.10 * b * smoothstep(0.9, 0.7, texture(ombre, uz + vec2(1.6, 1.6) / etendue).r); }
	float d = (128.0 / 255.0 - z.r) * 255.0 / 4.0, w = smoothstep(px * 0.7, -px * 0.7, d); vec3 ce = mix(eau, eau * mix(0.86, 0.72, sombre), smoothstep(0.0, -28.0, d)); col = mix(col, ce, w); col = mix(col, eau * mix(0.80, 1.5, sombre), (1.0 - smoothstep(0.5 * pp, 1.3 * pp, abs(d))) * 0.6);
	if (dans) {
		float mini = ty == 0 ? 3.2 : ty == 1 ? 2.2 : 1.0, demi = ty == 0 ? 13.0 : ty == 1 ? 8.0 : 5.0, plus = max(0.0, mini * pp - demi) + 0.35, fin = ty > 1 && ty != 4 ? smoothstep(0.16, 0.34, zoom) : 1.0;
		vec2 tq = uv2 * tc - 0.5, fq = fract(tq); ivec2 ti = ivec2(floor(tq)), tt = ivec2(tc); float bo = smoothstep(0.42, 0.58, mix(mix(boul(ti, tt), boul(ti + ivec2(1, 0), tt), fq.x), mix(boul(ti + ivec2(0, 1), tt), boul(ti + ivec2(1, 1), tt), fq.x), fq.y)); if (ty == 0) { ty = 1; } // jaune des boulevards fondu avec les rues voisines
		vec3 bord = mix(mix(vec3(0.740, 0.730, 0.715), vec3(0.850, 0.600, 0.180), bo), mix(vec3(0.070, 0.080, 0.100), vec3(0.380, 0.260, 0.080), bo), sombre), rue = mix(ty == 4 ? vec3(0.780, 0.800, 0.850) : ty == 3 ? vec3(0.985, 0.965, 0.925) : vec3(1.0), ty == 1 ? vec3(0.620, 0.650, 0.700) : ty == 4 ? vec3(0.300, 0.330, 0.400) : vec3(0.360, 0.390, 0.440), sombre);
		rue = mix(rue, mix(vec3(1.000, 0.835, 0.420), vec3(0.900, 0.680, 0.290), sombre), bo);
		col = mix(col, bord, (1.0 - smoothstep(plus + 0.9 * pp, plus + 0.9 * pp + px * 1.2, e)) * fin); col = mix(col, rue, (1.0 - smoothstep(plus - px * 0.6, plus + px * 0.6, e)) * fin);
	}
	if (points > 1) { float r = 1e9; for (int i = 0; i < points - 1; i++) { vec2 a = route[i], ab = route[i + 1] - a, ap = m - a; r = min(r, length(ap - ab * clamp(dot(ap, ab) / max(dot(ab, ab), 1e-4), 0.0, 1.0))); } float t = trait * 0.5 * pp; col = mix(col, vec3(0.05, 0.22, 0.55), 1.0 - smoothstep(t + 1.4 * pp - px, t + 1.4 * pp + px, r)); col = mix(col, vec3(0.20, 0.58, 1.0), 1.0 - smoothstep(t - px, t + px, r)); }
	float a = voile;
	if (rond) { float l = length(q), R = taille.x * 0.5, u = px * zoom; col = mix(col, vec3(1.0), (smoothstep(R - 2.2 - u, R - 2.2, l)) * 0.75); a *= 1.0 - smoothstep(R - u * 1.5, R, l); }
	COLOR = vec4(col, a);
}
