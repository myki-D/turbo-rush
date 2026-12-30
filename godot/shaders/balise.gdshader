// Colonne de lumière qui marque un rendez-vous.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, blend_add;
uniform vec3 teinte : source_color = vec3(1.0, 0.62, 0.25);
void fragment() { float b = UV.y; ALBEDO = teinte; ALPHA = b * b * 0.62 + smoothstep(0.985, 1.0, b) * 0.4 + 0.10 * b * smoothstep(0.7, 1.0, sin((b + TIME * 0.12) * 60.0)); }
