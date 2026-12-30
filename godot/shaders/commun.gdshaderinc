// fonctions partagées
vec3 lin(vec3 c) { return pow(c, vec3(2.2)); }
float bruit(sampler2D t, vec2 p) { return texture(t, p / 256.0).r; }
#ifdef LEGER
float nuage(sampler2D t, vec2 p) { return bruit(t, p) * 0.68 + bruit(t, p * 3.1 + 7.0) * 0.32; }
#else
float nuage(sampler2D t, vec2 p) { return bruit(t, p) * 0.55 + bruit(t, p * 2.3 + 7.0) * 0.3 + bruit(t, p * 5.1 + 19.0) * 0.15; }
#endif
