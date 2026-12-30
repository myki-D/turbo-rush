// Explosion de particules en volume : des grains éclairés comme de petites sphères partent dans toutes les directions, freinent, tourbillonnent et dérivent au vent.
shader_type spatial;
render_mode depth_draw_never, cull_disabled, specular_disabled, diffuse_lambert_wrap, shadows_disabled;
#include "commun.gdshaderinc"
uniform float age = 9.0; uniform float force = 1.0; uniform vec3 couleur : source_color = vec3(0.8, 0.7, 0.55); uniform vec3 feu : source_color = vec3(0.0);
varying float opa; varying flat float doux; varying flat float chaud;
void vertex() {
	vec4 h = INSTANCE_CUSTOM; float z = h.x * 2.0 - 1.0, a = h.y * TAU + age * (h.z - 0.5) * 3.0, r = sqrt(max(0.0, 1.0 - z * z)); vec3 d = vec3(r * cos(a), z * 0.75 + 0.35, r * sin(a)); doux = step(0.90, h.w); chaud = exp(-age * 5.0);
	float e = 1.0 - exp(-age * 3.4), vie = 1.0 - smoothstep(0.45 + 0.5 * h.z, 1.1 + 0.5 * h.z, age); vec3 o = NODE_POSITION_WORLD + d * force * e * (0.25 + 0.75 * pow(h.z, 0.4)) * mix(1.0, 0.55, doux);
	o += vec3(sin(age * 5.0 + h.x * 30.0), cos(age * 4.0 + h.y * 30.0), sin(age * 4.5 + h.z * 30.0)) * 0.07 * force * e; o.xz += VENT * age * age * 0.9; o.y -= age * age * mix(1.5, -0.25, doux) * (0.4 + h.z); o.y = max(o.y, 0.03);
	float t = mix(0.005 + 0.011 * h.x * h.x, 0.30 + 0.70 * e, doux) * (0.6 + 0.4 * force); vec2 c = (UV - 0.5) * 2.0; vec3 p = o + (INV_VIEW_MATRIX[0].xyz * c.x - INV_VIEW_MATRIX[1].xyz * c.y) * t; opa = vie * mix(0.55, 0.06, doux) * smoothstep(0.0, 0.03, age); if (opa < 0.002) { p = CAMERA_POSITION_WORLD - vec3(0.0, 50.0, 0.0); }
	VERTEX = (inverse(MODEL_MATRIX) * vec4(p, 1.0)).xyz;
}
void fragment() { vec2 c = vec2(UV.x - 0.5, 0.5 - UV.y) * 2.0; float r = dot(c, c); if (r > 1.0) { discard; } NORMAL = normalize(vec3(c, sqrt(1.0 - r) + 0.1)); ALBEDO = couleur; EMISSION = feu * chaud * mix(1.1, 0.12, doux); ALPHA = opa * mix(smoothstep(1.0, 0.7, r), (1.0 - r) * (1.0 - r), doux); }
