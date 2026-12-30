shader_type sky;
uniform sampler2D grain : filter_linear, repeat_enable; uniform vec3 haut : source_color = vec3(0.13, 0.33, 0.66); uniform vec3 bas : source_color = vec3(0.66, 0.78, 0.88); uniform vec3 halo : source_color = vec3(1.0, 0.82, 0.6); uniform float energie = 1.0; uniform float etoiles = 0.0; uniform float couvert = 0.5; uniform float gris = 0.0;
float b(vec2 p) { return texture(grain, p / 256.0).r; }
float f(vec2 p) { return b(p) * 0.5 + b(p * 2.1 + 3.0) * 0.26 + b(p * 4.4 + 9.0) * 0.14 + b(p * 9.1 + 21.0) * 0.1; }
void sky() {
	vec3 d = EYEDIR; float y = max(d.y, 0.0), s = LIGHT0_ENABLED ? max(dot(d, LIGHT0_DIRECTION), 0.0) : 0.0; vec3 c = mix(bas, haut, pow(y, 0.45)); c = mix(c, halo, pow(s, 6.0) * 0.35 * (1.0 - y * 0.6)); c += halo * pow(s, 60.0) * 0.5;
	if (d.y > 0.015) { vec2 p = d.xz / (d.y + 0.20) * 1.9; float a = b(p * 0.45 + 31.0) * 0.5 + 0.25, n = f(p) + a - 0.5, m = f(p + (LIGHT0_ENABLED ? normalize(LIGHT0_DIRECTION.xz + 1e-4) : vec2(0.0)) * 0.30) + a - 0.5, q = smoothstep(1.0 - couvert, 1.07 - couvert, n); q = mix(q * q * (3.0 - 2.0 * q), smoothstep(0.30, 0.70, b(p * 0.8 + 60.0)) * 0.22, 1.0 - q); vec3 nu = mix(mix(bas, vec3(1.0), 0.88) * 1.12, mix(bas, vec3(0.62), 0.45) * 0.92, clamp((m - 0.50) * 2.6 + (n - 0.62) * 0.8, 0.0, 1.0)); nu = mix(nu, bas * (0.62 + 0.55 * n), gris * 0.85); nu += halo * pow(s, 8.0) * 0.5 * (1.0 - gris); c = mix(c, nu, q * smoothstep(0.015, 0.13, d.y) * 0.95); }
	c *= energie; if (etoiles > 0.0) { vec2 u = d.xz / (abs(d.y) + 0.3) * 90.0; float h = fract(sin(dot(floor(u), vec2(12.98, 78.23))) * 43758.5); c += vec3(step(0.9955, h) * (0.4 + 0.6 * fract(h * 911.0)) * smoothstep(0.35, 0.05, length(fract(u) - 0.5)) * etoiles * smoothstep(0.05, 0.3, d.y)); }
	if (LIGHT0_ENABLED && !AT_CUBEMAP_PASS && gris < 0.6) { c += LIGHT0_COLOR * smoothstep(0.99985, 0.99995, s) * 12.0; }
	COLOR = d.y < 0.0 ? mix(bas, vec3(0.30, 0.24, 0.18), smoothstep(0.0, -0.25, d.y)) * energie : c;
}
