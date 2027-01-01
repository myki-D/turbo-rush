// Rochers et cailloux autour de la caméra : grille repliée comme l'herbe. Ils sortent sur les rives, la plage et la terre nue, jamais sur la route.
shader_type spatial;
render_mode diffuse_lambert_wrap;
#include "commun.gdshaderinc"
uniform sampler2D carte : filter_linear, repeat_disable; uniform sampler2D zones : filter_linear, repeat_disable; uniform sampler2D ombre : filter_linear, repeat_disable; uniform sampler2D grain : filter_linear_mipmap, repeat_enable; uniform sampler2D terre : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 origine; uniform vec2 etendue; uniform float cote = 110.0;
varying vec3 pl; varying flat float cas; varying vec3 mo;
void vertex() {
	vec4 h = INSTANCE_CUSTOM; vec2 k = CAMERA_POSITION_WORLD.xz, m = mod(h.xy * cote - k + cote * 0.5, cote) + k - cote * 0.5, uz = (m - origine) / etendue; vec3 z = textureLod(zones, uz, 0.0).rgb; float e = textureLod(carte, uz, 0.0).r, om = textureLod(ombre, uz, 0.0).r, d = distance(m, k);
	float rive = smoothstep(0.42, 0.47, z.r) * step(z.r, 0.53), am = textureLod(grain, m / 26.0 / 256.0, 0.0).r, la = step(h.w, max(rive * 0.85, smoothstep(0.60, 0.72, am) * 0.45 * (1.0 - z.b))) * step(5.2, e) * step(om, 0.25) * step(0.0, min(uz.x, uz.y)) * step(max(uz.x, uz.y), 1.0);
	float t = la * (0.09 + 0.20 * h.z * h.z + 0.85 * rive * h.z * h.z) * (1.0 - smoothstep(cote * 0.36, cote * 0.49, d)), a = h.z * 40.0; vec3 p = VERTEX * 2.0; vec3 q = p * 2.2 + h.xyz * 60.0; p *= 0.78 + 0.34 * sin(q.x * 1.3 + sin(q.y * 1.7)) * sin(q.z * 1.1 + q.y) + 0.16 * sin(q.y * 2.9 + q.x * 2.1); p.y *= 0.62; p.xz = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * p.xz; pl = p + h.xyz * 9.0; cas = h.z;
	mo = vec3(m.x, -0.10 * t, m.y) + p * t; VERTEX = (inverse(MODEL_MATRIX) * vec4(mo, 1.0)).xyz;
}
void fragment() {
	vec3 n = normalize(cross(dFdy(mo), dFdx(mo))); if (dot(n, CAMERA_POSITION_WORLD - mo) < 0.0) { n = -n; } vec4 t = texture(terre, (abs(n.y) > 0.6 ? pl.xz : pl.xy + pl.zz) * 0.33); n = normalize(n + vec3(t.r - 0.5, 0.0, t.g - 0.5) * 1.7);
	vec3 c = mix(lin(vec3(0.47, 0.44, 0.41)), lin(vec3(0.60, 0.45, 0.34)), cas) * (0.15 + 1.6 * t.b); c = mix(c, lin(vec3(0.36, 0.40, 0.20)), smoothstep(0.75, 0.95, n.y) * 0.35 * t.a); ALBEDO = c * smoothstep(-0.05, 0.12, mo.y + 0.03); ROUGHNESS = 0.82; SPECULAR = 0.35; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
