// Pluie : des traits placés par la carte graphique autour de la caméra, un seul dessin.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
uniform vec3 chute = vec3(1.2, -11.0, 0.6); // vitesse des gouttes vue de la caméra
uniform float force = 0.0; uniform float clarte = 0.6; uniform vec3 boite = vec3(30.0, 16.0, 30.0); uniform vec3 defile = vec3(0.0);
varying float a;
void vertex() {
	vec3 k = CAMERA_POSITION_WORLD, m = mod(INSTANCE_CUSTOM.xyz * boite + defile - k + boite * 0.5, boite) + k - boite * 0.5, v = k - m; float d = length(v), l = 0.30 + 0.35 * INSTANCE_CUSTOM.w; vec3 s = normalize(chute), c = normalize(cross(s, v)); float w = max(0.006, d * 0.0014);
	vec3 p = m + s * VERTEX.y * l * (0.7 + length(chute) * 0.035) + c * VERTEX.x * w; a = smoothstep(0.6, 2.2, d) * (1.0 - smoothstep(9.0, 15.0, d)) * step(0.0, p.y) * (0.5 + 0.5 * INSTANCE_CUSTOM.w);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(p, 1.0)).xyz;
}
void fragment() { ALBEDO = vec3(0.80, 0.86, 0.92) * clarte; ALPHA = a * force * 0.62 * (1.0 - abs(UV.y * 2.0 - 1.0)); }
