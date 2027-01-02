// La coque d'un avion : peinture vernie, rivets et joints de tôle, livrée calculée (UV : distance au nez, angle depuis le haut ; UV.x < 0 : la dérive).
shader_type spatial;
#include "commun.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec3 clair : source_color = vec3(0.95); uniform vec3 fond : source_color = vec3(0.06, 0.30, 0.20); uniform vec3 accent : source_color = vec3(0.95, 0.75, 0.10); uniform float longueur = 44.5; uniform float queue = 29.0; uniform float nuit = 0.0;
varying vec3 loc;
void vertex() { loc = VERTEX; }
void fragment() {
	float d = UV.x, a = abs(UV.y), px = max(fwidth(loc.y), fwidth(loc.z)); vec3 c = clair; float j = 0.0;
	if (d >= 0.0) { float h = cos(UV.y), v = (d - queue) / (longueur - queue), b = v * 1.9 - 0.55 + 0.35 * h; // la couleur du ventre remonte vers la queue
		float k = smoothstep(-0.02, 0.02, b * 0.9 - 0.0) , l = smoothstep(-0.02, 0.02, b + 0.16) - k; c = mix(c, accent, l); c = mix(c, fond, k); float lg = 1.0 - smoothstep(0.035, 0.035 + px, abs(a - 1.98)); c = mix(c, fond, lg * (1.0 - k)); c = mix(c, vec3(0.62, 0.65, 0.68), smoothstep(2.28 - px, 2.28 + px, a) * (1.0 - k) * 0.55);
		vec2 f = vec2(abs(fract(d / 2.35) - 0.5) * 2.35, abs(fract(a / 0.52) - 0.5) * 0.52); j = max(smoothstep(1.160, 1.172, f.x), smoothstep(0.252, 0.259, f.y)) * (1.0 - smoothstep(0.01, 0.06, px)); vec2 r = vec2(fract(d / 0.09), f.y); j = max(j, 0.35 * smoothstep(0.36, 0.22, length(vec2(r.x - 0.5, 0.0))) * smoothstep(0.215, 0.225, f.y) * (1.0 - smoothstep(0.225, 0.235, f.y)) * (1.0 - smoothstep(0.004, 0.02, px))); }
	else if (d < -5.0) { c = d < -7.0 ? fond : fond; }
	else { float t = -d - 1.0, u = UV.y, o = u + t * 0.55; c = fond; c = mix(c, accent, smoothstep(0.0, 0.01, 0.07 - abs(o - 0.62))); c = mix(c, clair, smoothstep(0.0, 0.01, 0.03 - abs(o - 0.78))); vec2 q = vec2((u - 0.42) * 1.5, t - 0.62); float ray = length(q); c = mix(c, accent, smoothstep(0.165 + 0.02, 0.165, ray)); c = mix(c, fond, smoothstep(0.02, 0.0, abs(q.x - 0.3 * q.y) - 0.022) * step(ray, 0.165)); c = mix(c, fond, smoothstep(0.02, 0.0, abs(q.y + 0.03 - abs(q.x) * 0.5) - 0.018) * step(ray, 0.165)); j = (1.0 - smoothstep(0.004, 0.008, abs(u - 0.70))) * (1.0 - smoothstep(0.02, 0.1, px)); }
	float sal = bruit(grain, vec2(loc.z * 0.6, a * 9.0)); c = lin(pow(c, vec3(1.0 / 2.2))) ; c *= (1.0 - 0.45 * j) * (0.94 + 0.10 * sal); if (!FRONT_FACING) { NORMAL = -NORMAL; }
	ALBEDO = c; ROUGHNESS = 0.24 + 0.1 * sal; METALLIC = 0.0; SPECULAR = 0.55; CLEARCOAT = 0.7; CLEARCOAT_ROUGHNESS = 0.08; EMISSION = lisere(NORMAL, VIEW, VIEW_MATRIX) * (c + 0.03) * 0.45;
}
