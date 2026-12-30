// Fumée et poussière en volume : chaque bouffée est éclairée comme une boule et s'effiloche avec l'âge ; elle se fond dans le sol.
shader_type spatial;
render_mode depth_draw_never, cull_disabled, specular_disabled, diffuse_lambert_wrap, shadows_disabled;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
varying float hy; varying flat vec2 deca; varying flat vec2 rot;
void vertex() {
	float a = INSTANCE_CUSTOM.x; rot = vec2(cos(a), sin(a)); deca = fract(MODEL_MATRIX[3].xz * 0.02 + a) * 200.0; mat4 m = mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); float e = length(MODEL_MATRIX[0].xyz);
	hy = (m * vec4(VERTEX * e, 1.0)).y; MODELVIEW_MATRIX = VIEW_MATRIX * m * mat4(vec4(e, 0.0, 0.0, 0.0), vec4(0.0, e, 0.0, 0.0), vec4(0.0, 0.0, e, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
}
void fragment() {
	vec2 c = vec2(UV.x - 0.5, 0.5 - UV.y) * 2.0; float r = length(c); if (r > 1.0) { discard; } vec2 q = vec2(c.x * rot.x - c.y * rot.y, c.x * rot.y + c.y * rot.x); float n = texture(grain, (q * 17.0 + deca) / 256.0).r * 0.62 + texture(grain, (q * 43.0 - deca) / 256.0).r * 0.38;
	NORMAL = normalize(vec3(c + (n - 0.5) * 0.9, sqrt(1.0 - r * r) + 0.25)); ALBEDO = COLOR.rgb * (0.86 + 0.28 * n); ALPHA = COLOR.a * smoothstep(1.0, 0.25, r + (n - 0.45) * 0.9) * smoothstep(-0.02, 0.40, hy);
}
