// Phares, calandre, pare-chocs et garnitures d'une voiture accidentée : même aspect qu'avant, mais enfoncés, éraflés, feux éteints là où ça a cogné.
shader_type spatial;
uniform vec4 couleur : source_color = vec4(1.0); uniform vec4 lueur : source_color = vec4(0.0); uniform float force = 0.0; uniform float rugosite = 0.5; uniform float metal = 0.0; uniform float vernis = 0.0;
#include "res://shaders/bosses.gdshaderinc"
varying vec3 loc; varying float coup;
void vertex() { loc = VERTEX; coup = 0.0; enfoncer(loc, VERTEX, NORMAL, coup); }
void fragment() {
	float c = min(coup, 1.0), r = h33(floor(vec3(loc.x * 22.0, loc.y * 46.0, loc.z * 22.0)) + 50.0).x, u = smoothstep(1.0 - 0.7 * c, 1.05, r); if (c > 0.02) { NORMAL = normalize(NORMAL + (VIEW_MATRIX * MODEL_MATRIX * vec4(plis(loc * 1.4), 0.0)).xyz * 0.5 * c); }
	ALBEDO = mix(couleur.rgb, vec3(0.05), u * 0.85); METALLIC = metal * (1.0 - u); ROUGHNESS = mix(rugosite, 0.8, max(u, c * 0.35)); CLEARCOAT = vernis * (1.0 - u); CLEARCOAT_ROUGHNESS = 0.03; EMISSION = lueur.rgb * force * (1.0 - smoothstep(0.15, 0.6, c));
}
