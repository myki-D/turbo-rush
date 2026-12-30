// Vitres des voitures : teintées, claires de face, miroir du ciel et de la rue de biais. Au volant, presque invisibles.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform float dedans = 0.0; uniform float nuit = 0.0; uniform float teinte = 0.5; uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec3 ciel_haut : source_color = vec3(0.30, 0.52, 0.78); uniform vec3 ciel_bas : source_color = vec3(0.76, 0.84, 0.90);
void fragment() {
	vec3 re = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz; float az = atan(re.x, re.z), li = 0.05 + 0.10 * textureLod(grain, vec2(az * 0.35, 0.3), 2.0).r, nu = smoothstep(0.42, 0.66, textureLod(grain, re.xz / (abs(re.y) + 0.3) * 0.055, 2.0).r);
	vec3 c = mix(mix(ciel_bas, ciel_haut, smoothstep(0.0, 0.8, re.y)), vec3(0.96), nu * 0.5 * (1.0 - nuit)); c = mix(ciel_bas * vec3(0.30, 0.27, 0.24), c, smoothstep(li - 0.03, li + 0.03, re.y)) * mix(1.0, 0.08, nuit);
	float f = 0.10 + 0.90 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0), k = mix(f, f * 0.05, dedans), a = mix(teinte, 0.03, dedans);
	ALPHA = clamp(a + k * (1.0 - a), 0.0, 1.0); ALBEDO = vec3(0.006, 0.009, 0.010); EMISSION = (c * k + vec3(0.004, 0.006, 0.007) * a) / max(ALPHA, 0.02); ROUGHNESS = 0.04; SPECULAR = mix(0.6, 0.1, dedans); METALLIC = 0.0;
}
