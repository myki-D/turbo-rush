// fonctions partagées
vec3 lin(vec3 c) { return pow(c, vec3(2.2)); }
float bruit(sampler2D t, vec2 p) { return texture(t, p / 256.0).r; }
#ifdef LEGER
float nuage(sampler2D t, vec2 p) { return bruit(t, p) * 0.68 + bruit(t, p * 3.1 + 7.0) * 0.32; }
#else
float nuage(sampler2D t, vec2 p) { return bruit(t, p) * 0.55 + bruit(t, p * 2.3 + 7.0) * 0.3 + bruit(t, p * 5.1 + 19.0) * 0.15; }
#endif
// Le vent de mer : des rafales qui traversent la ville à 8 m/s. L'herbe, les arbres, l'eau et les feuilles volantes suivent la même vague.
const vec2 VENT = vec2(0.82, 0.57);
float souffle(vec2 p, float t) { float a = dot(p, VENT), b = dot(p, vec2(-0.57, 0.82)); return smoothstep(0.30, 1.0, 0.5 + 0.5 * sin(a * 0.11 - t * 0.9 + sin(b * 0.07 + t * 0.13) * 1.7)) * (0.72 + 0.28 * sin(a * 0.31 - t * 2.5)); }
// Contre-jour : le soleil bas dessine un liseré sur tout ce qui se trouve devant lui.
global uniform vec3 soleil_dir; global uniform vec3 soleil_col;
vec3 lisere(vec3 n, vec3 v, mat4 vm) { vec3 s = (vm * vec4(soleil_dir, 0.0)).xyz; float f = 1.0 - clamp(dot(n, v), 0.0, 1.0); return soleil_col * f * f * f * (0.12 + 0.88 * pow(max(dot(-v, s), 0.0), 2.0)) * smoothstep(-0.35, 0.5, dot(n, s)); }
