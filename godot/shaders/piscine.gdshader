// Piscine : eau turquoise, carreaux du fond déformés, mailles de lumière, reflet du ciel.
shader_type spatial;
render_mode cull_disabled;
uniform float nuit = 0.0; uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec3 ciel_haut : source_color = vec3(0.30, 0.52, 0.78); uniform vec3 ciel_bas : source_color = vec3(0.76, 0.84, 0.90);
varying vec3 monde;
void vertex() { monde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float v(vec2 p) { return textureLod(grain, p / 64.0, 1.0).r; }
void fragment() {
	vec2 p = monde.xz; float t = TIME; vec2 w = vec2(v(p * 2.1 + t * vec2(0.9, 0.5)) - v(p * 2.1 + vec2(1.5, 0.0) + t * vec2(0.9, 0.5)), v(p * 2.1 + t * vec2(-0.6, 0.8)) - v(p * 2.1 + vec2(0.0, 1.5) + t * vec2(-0.6, 0.8)));
	vec3 vm = normalize(monde - CAMERA_POSITION_WORLD); vec3 n = normalize(vec3(w.x * 0.22, 1.0, w.y * 0.22)); vec2 q = p + vm.xz / max(-vm.y, 0.25) * 0.75 * 1.1 + w * 0.35; // fond vu à travers l'eau
	float px = length(fwidth(q)), net = 1.0 - smoothstep(0.05, 0.22, px); vec2 j = abs(fract(q / 0.30) - 0.5); float joint = max(smoothstep(0.455, 0.48, j.x), smoothstep(0.455, 0.48, j.y)) * net; vec3 c = mix(vec3(0.030, 0.42, 0.50), vec3(0.016, 0.27, 0.40), smoothstep(0.2, 0.9, v(q * 0.8))); c = mix(c, c * 1.5 + 0.02, joint * 0.35);
	float a = v(q * 3.3 + t * vec2(1.1, 0.7)), b = v(q * 3.9 + vec2(40.0) - t * vec2(0.8, 1.2)); float ca = pow(1.0 - clamp(abs(a - b) * 3.4, 0.0, 1.0), 9.0); // mailles de lumière
	vec3 re = reflect(vm, n); float f = 0.03 + 0.97 * pow(1.0 - clamp(dot(-vm, n), 0.0, 1.0), 5.0); vec3 ci = mix(ciel_bas, ciel_haut, smoothstep(0.0, 0.7, re.y)) * mix(1.0, 0.10, nuit);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); ALBEDO = c * (1.0 - f) * (1.0 + 0.32 * ca); EMISSION = ci * f + c * (1.0 + ca) * nuit * 1.1; ROUGHNESS = 0.06; SPECULAR = 0.5;
}
