shader_type spatial;
varying vec3 l;
void vertex() { l = VERTEX; }
void fragment() { float c = step(0.5, fract((l.z + abs(l.x) * 0.9) / 2.4)); float b = step(3.1, abs(l.x)); ALBEDO = mix(mix(vec3(0.09, 0.09, 0.10), vec3(0.85, 0.24, 0.05), c), vec3(0.7), b); ROUGHNESS = 0.55; METALLIC = 0.1; }
