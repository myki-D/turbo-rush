// Écrans : tableau interactif des classes, film, présentation, caméras, moniteur, distributeur. Une seule planche d'images (textures/ecrans.png, 4 x 4 cases).
shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform sampler2D planche : source_color, filter_linear_mipmap, repeat_disable;
uniform int mode = 0; uniform float graine = 0.0; uniform float ecrit = 0.0; uniform float forme = 2.0;
vec3 cellule(vec2 u, float c) { c = floor(c + 0.01); vec2 o = vec2(mod(c, 4.0), floor(c / 4.0)); return textureGrad(planche, (o + clamp(u, 0.004, 0.996)) / 4.0, dFdx(u) / 4.0, dFdy(u) / 4.0).rgb; }
float h1(float x) { return fract(sin(x * 91.7 + 3.1) * 4375.5); }
void fragment() {
	vec2 u = UV; vec3 c; float t = TIME + graine * 37.0;
	if (mode == 0) { // la leçon, puis ce que le joueur écrit
		c = cellule(u, 4.0 + mod(floor(graine * 8.0) + floor(t / 90.0), 4.0)); float e = clamp(ecrit, 0.0, 1.0);
		for (int i = 0; i < 5; i++) { float f = float(i), y = 0.16 + 0.085 * f + 0.018 * sin(u.x * 46.0 + f * 9.0) * sin(u.x * 17.0 + f) + 0.012 * sin(u.x * 91.0 + f * 4.0), a = clamp(e * 5.0 - f, 0.0, 1.0); c = mix(c, vec3(0.75, 0.05, 0.08), (1.0 - smoothstep(0.004, 0.008, abs(u.y - y))) * step(0.56, u.x) * step(u.x, 0.56 + 0.38 * a) * step(0.25, h1(floor(u.x * 26.0) + f * 7.0))); }
	} else if (mode == 1) { // film : plans qui avancent doucement, fondus enchaînés, bandes noires
		float k = t / 7.0, a = floor(k), f = fract(k); vec2 d = vec2(h1(a) - 0.5, h1(a + 9.0) - 0.5) * 0.10; vec2 v = (u - 0.5) * (0.90 - 0.10 * f) + 0.5 + d * (f - 0.5); vec2 v2 = (u - 0.5) * 0.90 + 0.5 - vec2(h1(a + 1.0) - 0.5, h1(a + 10.0) - 0.5) * 0.05;
		c = mix(cellule(v, mod(a, 4.0)), cellule(v2, mod(a + 1.0, 4.0)), smoothstep(0.90, 1.0, f)); c = mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), c, 1.12) * vec3(1.05, 1.0, 0.94); c *= step(0.09, u.y) * step(u.y, 0.91) * (0.96 + 0.04 * sin(t * 31.0));
	} else if (mode == 2) { c = cellule(u, 8.0 + mod(floor(t / 12.0 + graine * 4.0), 4.0)); }
	else if (mode == 3) { // caméras : la ville en gris, balayage et neige
		vec2 v = (u - 0.5) * 0.7 + 0.5 + vec2(0.13 * sin(t * 0.22 + graine * 9.0), 0.0); float g = dot(cellule(v, mod(floor(graine * 16.0), 4.0)), vec3(0.3, 0.6, 0.1)); c = vec3(0.80, 0.95, 0.90) * g * (0.86 + 0.14 * sin(u.y * 190.0 - t * 5.0)) + 0.05 * h1(floor(u.x * 90.0) + floor(u.y * 60.0) * 7.0 + floor(t * 12.0)); c = mix(c, vec3(0.9, 0.1, 0.1), step(length((u - vec2(0.93, 0.1)) * vec2(forme, 1.0)), 0.03) * step(0.5, fract(t)));
	} else if (mode == 4) { // moniteur du cœur
		float x = u.x * 2.4 - t * 0.9, b = fract(x), y = 0.35 + 0.02 * sin(b * 6.3) - 0.24 * exp(-pow((b - 0.5) * 38.0, 2.0)) + 0.08 * exp(-pow((b - 0.56) * 42.0, 2.0)) - 0.05 * exp(-pow((b - 0.74) * 15.0, 2.0)); float q = fract(u.x - t * 0.375); c = vec3(0.01, 0.03, 0.04) + vec3(0.1, 1.0, 0.4) * (1.0 - smoothstep(0.010, 0.030, abs(u.y - y))) * (0.3 + 0.7 * q); c += vec3(0.2, 0.7, 1.0) * (1.0 - smoothstep(0.010, 0.028, abs(u.y - 0.74 - 0.07 * sin(u.x * 20.0 - t * 5.0)))) * (0.3 + 0.7 * q);
	} else { c = cellule(u, 12.0 + mod(floor(t / 8.0), 2.0)); }
	vec2 b = min(u, 1.0 - u) * vec2(forme, 1.0); ALBEDO = c * smoothstep(0.0, 0.012, min(b.x, b.y)) * 0.95;
}
