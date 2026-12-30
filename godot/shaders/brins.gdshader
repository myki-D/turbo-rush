// Touffes d'herbe autour de la caméra : une grille fixe de touffes qui se replie sur elle-même. Aucun calcul du côté du jeu, un seul dessin.
// Les cartes disent où l'herbe pousse ; ailleurs la touffe est réduite à un point.
shader_type spatial;
render_mode cull_disabled, specular_disabled, diffuse_lambert_wrap;
#include "commun.gdshaderinc"
uniform sampler2D carte : filter_linear, repeat_disable; uniform sampler2D zones : filter_linear, repeat_disable; uniform sampler2D ombre : filter_linear, repeat_disable; uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec2 origine; uniform vec2 etendue; uniform vec3 voiture; uniform float cote = 50.0;
varying vec3 teinte;
void vertex() {
	vec2 b = INSTANCE_CUSTOM.xy * cote, k = CAMERA_POSITION_WORLD.xz, m = mod(b - k + cote * 0.5, cote) + k - cote * 0.5; vec2 uz = (m - origine) / etendue; float d = distance(m, k);
	vec3 z = textureLod(zones, uz, 0.0).rgb; float e = textureLod(carte, uz, 0.0).r, g = textureLod(grain, m / 34.0 / 256.0, 0.0).r * 0.55 + textureLod(grain, (m / 34.0 * 2.3 + 7.0) / 256.0, 0.0).r * 0.3 + 0.075, om = textureLod(ombre, uz, 0.0).r;
	float v = smoothstep(0.52, 0.72, g + z.b * 0.45 - 0.05) * step(z.g, 0.3) * step(0.51, 1.0 - z.r + 0.02) * step(om, 0.45), pres = min(smoothstep(0.7, 1.6, e), 1.0); if (e < -0.5) { pres = 0.0; }
	float h = INSTANCE_CUSTOM.z, t = step(h, v * 1.15) * pres * (1.0 - smoothstep(cote * 0.34, cote * 0.49, d)) * (0.55 + 0.75 * fract(h * 17.0)) * (0.6 + 0.5 * z.b);
	float a = h * 311.0, c = cos(a), s = sin(a); vec3 p = VERTEX; p.xz = vec2(c * p.x + s * p.z, -s * p.x + c * p.z); p *= t; float ra = souffle(m, TIME), ve = 0.05 + ra * 0.62 + sin(TIME * 5.3 + m.x * 1.9 + m.y) * (0.03 + 0.10 * ra); p.xz += ve * UV.y * UV.y * t * VENT * 0.55; p.y *= 1.0 - 0.22 * ra * UV.y;
	vec2 q = m - voiture.xz; float ec = 1.0 - smoothstep(0.9, 2.4, length(q)); p.y *= 1.0 - 0.8 * ec; p.xz += normalize(q + 1e-4) * ec * UV.y * 0.25 * t;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(m.x + p.x, p.y, m.y + p.z, 1.0)).xyz; NORMAL = vec3(0.0, 1.0, 0.0);
	float sec = fract(h * 53.0); teinte = mix(lin(vec3(0.50, 0.58, 0.27)), lin(vec3(0.76, 0.69, 0.42)), sec * sec * (1.15 - z.b * 0.55)) * (0.62 + 0.62 * UV.y) * (1.0 + 0.38 * ra * UV.y);
}
void fragment() { ALBEDO = teinte; ROUGHNESS = 1.0; NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); BACKLIGHT = teinte * vec3(0.7, 0.75, 0.3); }
