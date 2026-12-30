// Nom d'un lieu peint sur sa façade : COLOR = fond ; INSTANCE_CUSTOM = colonne, rangée, rouge du texte + vert * 63 en partie entière, bleu
shader_type spatial;
render_mode cull_back;
uniform sampler2D noms : filter_linear_mipmap_anisotropic, repeat_disable; uniform vec2 cellule; uniform float nuit = 0.0;
varying flat vec4 q; varying flat vec3 fond;
void vertex() { q = INSTANCE_CUSTOM; fond = COLOR.rgb; }
void fragment() {
	vec2 c = (vec2(q.x, q.y) + clamp(UV, vec2(0.01), vec2(0.99))) * cellule; float t = smoothstep(0.25, 0.6, texture(noms, c).r); vec3 e = vec3(fract(q.z), floor(q.z) / 63.0, q.w);
	vec2 b = min(UV, 1.0 - UV) * vec2(7.0, 1.0); float cadre = 1.0 - smoothstep(0.03, 0.05, min(b.x, b.y)); vec3 f = fond * (0.86 + 0.14 * smoothstep(0.0, 0.5, UV.y));
	ALBEDO = mix(f, e, max(t, cadre * 0.7)); ROUGHNESS = 0.55; EMISSION = mix(f * 0.42, e * 2.3, t) * nuit;
}
