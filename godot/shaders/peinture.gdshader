// Peinture de voiture : vernis épais et deux couches de paillettes métalliques dessous
shader_type spatial;
uniform vec3 teinte : source_color = vec3(0.79, 0.70, 0.54); uniform float paillettes = 1.0; uniform vec4 bosses[6]; uniform int nb_bosses = 0; // chocs reçus : endroit et profondeur
global uniform vec3 soleil_dir; global uniform vec3 soleil_col;
varying vec3 loc; varying vec3 vloc; varying float coup;
vec3 h33(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
void vertex() { loc = VERTEX; coup = 0.0;
	for (int i = 0; i < nb_bosses; i++) { vec3 q = loc - bosses[i].xyz; float k = max(0.0, 1.0 - length(q * vec3(1.0, 1.3, 1.0)) / 0.80); k *= k; vec3 r = h33(floor(loc * 9.0) + 200.0) - 0.5; VERTEX -= normalize(vec3(loc.x * 0.9, 0.0, loc.z * 0.5) + 1e-3) * k * bosses[i].w * (0.75 + 0.8 * r.x); NORMAL = normalize(NORMAL + r * k * bosses[i].w * 9.0); coup = max(coup, k * bosses[i].w * 20.0); }
	 vloc = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz - VERTEX; }
void fragment() {
	vec3 vv = normalize(vloc); float w = max(length(dFdx(loc)), length(dFdy(loc))), s = exp2(ceil(log2(max(w * 1.1, 0.0016)))); vec3 g = vec3(0.0); float br = 0.0;
	for (int i = 0; i < 2; i++) { float f = float(i); vec3 h = h33(floor((loc - vv * (0.004 + 0.008 * f)) / (s * (1.0 + 0.5 * f))) + 911.0 * f + 400.0); g += (h - 0.5) * (0.30 - 0.10 * f); br += step(0.965, h.x) * (1.0 - 0.4 * f); }
	float pr = (1.0 - smoothstep(0.002, 0.009, w)) * paillettes; float fr = pow(1.0 - max(dot(NORMAL, VIEW), 0.0), 3.0);
	float po = (1.0 - smoothstep(0.18, 0.78, loc.y)) * (0.45 + 0.55 * h33(floor(loc * 60.0) + 300.0).x) * 0.55 + 0.05 * smoothstep(0.5, 1.0, NORMAL.y); // poussière de latérite en bas de caisse
	ALBEDO = teinte * 0.86 * mix(1.0, 0.62, fr) * (1.0 + br * 0.34 * pr); METALLIC = 0.76; ROUGHNESS = 0.28; NORMAL = normalize(NORMAL + g * pr); CLEARCOAT = 1.0; CLEARCOAT_ROUGHNESS = 0.015; SPECULAR = 0.75;
	vec3 re = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz; float az = atan(re.x, re.z), li = 0.06 + 0.05 * sin(az * 5.0) + 0.04 * sin(az * 13.0 + 1.0), hz = smoothstep(li - 0.05, li + 0.05, re.y); // la rue et les maisons se reflètent sous l'horizon
	CLEARCOAT *= mix(0.25, 1.0, hz); METALLIC *= mix(0.45, 1.0, hz); ALBEDO *= mix(vec3(0.62, 0.57, 0.52), vec3(1.0), hz);
	ALBEDO = mix(ALBEDO, vec3(0.36, 0.22, 0.13), po); METALLIC *= 1.0 - po; ROUGHNESS = mix(ROUGHNESS, 0.85, po); CLEARCOAT *= 1.0 - po;
	if (coup > 0.01) { float ra = h33(floor(vec3(loc.x * 14.0, loc.y * 90.0, loc.z * 14.0)) + 77.0).x, rb = h33(floor(loc * vec3(40.0, 160.0, 40.0)) + 31.0).y, u = smoothstep(1.0 - 0.75 * min(coup, 1.0), 1.0, ra * 0.7 + rb * 0.3); ALBEDO = mix(ALBEDO, mix(vec3(0.30, 0.30, 0.31), vec3(0.05), step(0.6, rb)), u * 0.85); METALLIC = mix(METALLIC, 0.3, u); ROUGHNESS = mix(ROUGHNESS, 0.7, u); CLEARCOAT *= 1.0 - u; } // peinture éraflée
	if (!FRONT_FACING) { NORMAL = -NORMAL; ALBEDO = vec3(0.045, 0.045, 0.05); METALLIC = 0.0; ROUGHNESS = 0.95; SPECULAR = 0.1; CLEARCOAT = 0.0; } // garnitures vues de l'intérieur
	if (FRONT_FACING) { vec3 so = (VIEW_MATRIX * vec4(soleil_dir, 0.0)).xyz; float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0); EMISSION = soleil_col * f * f * f * (0.15 + 0.85 * pow(max(dot(-VIEW, so), 0.0), 2.0)) * smoothstep(-0.3, 0.6, dot(NORMAL, so)) * 0.55 * (1.0 - 0.5 * po); } // liseré du soleil bas
}
