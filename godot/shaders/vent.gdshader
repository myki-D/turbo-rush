// Le vent qu'on voit : fins rubans de poussière et feuilles emportées, repliés autour de la caméra. Un seul dessin, à peine visible hors des rafales.
shader_type spatial;
render_mode cull_disabled, depth_draw_never, unshaded, shadows_disabled;
#include "commun.gdshaderinc"
uniform float cote = 38.0; uniform float force = 1.0; uniform vec3 lumiere : source_color = vec3(1.0);
varying float opa; varying flat float feuille; varying flat vec3 teinte;
void vertex() {
	vec4 h = INSTANCE_CUSTOM; float f = step(h.w, 0.42), vi = 6.0 + 3.0 * h.z; vec2 k = CAMERA_POSITION_WORLD.xz, b = h.xy * cote + VENT * TIME * vi, m = mod(b - k + cote * 0.5, cote) + k - cote * 0.5;
	float l = mix(3.2 + 3.0 * h.z, 0.11 + 0.06 * h.z, f), u = UV.x - 0.5, ph = h.x * 40.0 + TIME * (1.6 + h.z), y = mix(0.25 + 2.6 * fract(h.w * 13.0), 0.12 + 1.9 * fract(h.w * 7.0) * (0.6 + 0.4 * sin(ph)), f);
	vec3 t = vec3(VENT.x, 0.0, VENT.y), n = vec3(-VENT.y, 0.0, VENT.x), o = vec3(m.x, y, m.y); o += n * sin(ph * 0.7) * 0.5 * f;
	vec3 p = o + t * u * l + (vec3(0.0, 0.16, 0.0) * sin(u * 5.0 + ph) + n * 0.22 * sin(u * 4.0 + ph * 0.7)) * (1.0 - f); vec3 w = normalize(cross(CAMERA_POSITION_WORLD - p, t) + 1e-4);
	if (f > 0.5) { float a = TIME * (5.0 + 6.0 * h.z) + h.x * 50.0; w = normalize(vec3(sin(a) * 0.5, cos(a), sin(a * 0.7))); } // la feuille tournoie
	p += w * (UV.y - 0.5) * mix(0.028, 0.085, f); float d = distance(p, CAMERA_POSITION_WORLD), g = souffle(m, TIME);
	opa = force * smoothstep(1.2, 3.5, d) * (1.0 - smoothstep(cote * 0.30, cote * 0.48, d)) * mix(g * 0.26 * (1.0 - 4.0 * u * u), smoothstep(0.12, 0.35, g) * 0.92, f); if (opa < 0.004) { p = CAMERA_POSITION_WORLD - vec3(0.0, 50.0, 0.0); }
	feuille = f; teinte = mix(vec3(0.93, 0.84, 0.70), mix(vec3(0.42, 0.36, 0.10), vec3(0.50, 0.24, 0.08), h.z), f) * lumiere; VERTEX = (inverse(MODEL_MATRIX) * vec4(p, 1.0)).xyz;
}
void fragment() { vec2 c = UV * 2.0 - 1.0; float a = feuille > 0.5 ? step(abs(c.y), 1.0 - c.x * c.x) * (0.8 + 0.2 * step(0.08, abs(c.y))) : 1.0 - c.y * c.y; ALBEDO = teinte; ALPHA = opa * a; }
