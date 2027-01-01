// Tôles enfoncées par les chocs : même déformation pour la peinture, les phares, la calandre et les pare-chocs.
uniform vec4 bosses[6]; uniform int nb_bosses = 0; // endroit et profondeur
vec3 h33(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
float creux(vec3 p, int i) { vec3 q = p - bosses[i].xyz; float k = max(0.0, 1.0 - length(q * vec3(0.9, 1.2, 1.0)) / (0.80 + 1.3 * bosses[i].w)); return k * k * (3.0 - 2.0 * k); }
void enfoncer(vec3 p, inout vec3 v, inout vec3 n, inout float coup) {
	for (int i = 0; i < nb_bosses; i++) { float k = creux(p, i), w = bosses[i].w; if (k <= 0.0) { continue; } vec3 r = h33(floor(p * 9.0) + 200.0) - 0.5; v -= normalize(vec3(p.x * 0.9, 0.0, p.z * 0.5) + 1e-3) * k * w * (1.0 + 0.55 * sin(p.x * 11.0 + p.y * 17.0) * 0.5 + 0.35 * r.x); v.y += k * w * (0.55 * sin(p.z * 9.0 + p.x * 3.0) * smoothstep(0.75, 0.95, p.y) - 0.12); // le capot se plie
		n = normalize(n + r * k * w * 5.0); coup = max(coup, k * min(1.0, w * 9.0)); }
}
vec3 plis(vec3 p) { return vec3(cos(p.x * 13.0 + sin(p.z * 8.0) * 2.0), cos(p.y * 15.0 + p.x * 5.0), cos(p.z * 14.0 + sin(p.x * 7.0) * 2.0)); }
