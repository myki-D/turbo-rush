// Baies des lieux où l'on entre : miroir de loin, claires de près, pour voir la pièce et la rue.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
uniform float nuit = 0.0; uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec3 ciel_haut : source_color = vec3(0.30, 0.52, 0.78); uniform vec3 ciel_bas : source_color = vec3(0.76, 0.84, 0.90);
varying vec3 monde;
void vertex() { monde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 n = FRONT_FACING ? NORMAL : -NORMAL, re = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.0)).xyz; float az = atan(re.x, re.z), li = 0.03 + 0.12 * textureLod(grain, vec2(az * 0.35, 0.3), 2.0).r, nu = smoothstep(0.42, 0.66, textureLod(grain, re.xz / (abs(re.y) + 0.3) * 0.055, 2.0).r), loin = smoothstep(26.0, 42.0, -VERTEX.z);
	vec3 c = mix(mix(ciel_bas, ciel_haut, smoothstep(0.0, 0.8, re.y)), vec3(0.96), nu * 0.5 * (1.0 - nuit)); c = mix(ciel_bas * vec3(0.32, 0.30, 0.26), c, smoothstep(li - 0.03, li + 0.03, re.y)) * mix(1.0, 0.07, nuit);
	vec3 k = floor(monde / vec3(2.6, 3.3, 2.6)); float h = fract(sin(dot(k, vec3(12.7, 78.2, 37.7))) * 4375.5), f = 0.05 + 0.75 * pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 5.0), a = mix(0.05, 0.97, loin);
	ALPHA = clamp(a + f * 0.8 * (1.0 - a), 0.0, 1.0); ALBEDO = COLOR.rgb * 0.25; vec3 fond = vec3(0.010, 0.016, 0.018) + vec3(1.0, 0.66, 0.34) * nuit * step(0.35, h) * 0.55;
	EMISSION = (c * f * 0.8 + fond * a * loin + COLOR.rgb * 0.02 * a) / max(ALPHA, 0.02); ROUGHNESS = 0.05; SPECULAR = 0.6;
}
