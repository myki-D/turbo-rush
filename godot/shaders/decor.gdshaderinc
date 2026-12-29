// Décor du kit Blender : la couleur est dans les sommets, NATURE choisit la matière
#include "commun.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap, repeat_enable; uniform float nuit = 0.0;
instance uniform vec4 teinte : source_color = vec4(1.0);
varying vec3 monde; varying vec3 loc; varying vec3 axe; varying vec3 nl;
void vertex() {
	loc = VERTEX; nl = NORMAL;
#ifdef PLANTE
	float ph = TIME * 1.5 + MODEL_MATRIX[3].x * 0.13 + MODEL_MATRIX[3].z * 0.17; VERTEX.xz += vec2(sin(ph), cos(ph * 0.8)) * VERTEX.y * 0.012 + vec2(sin(ph * 3.1 + VERTEX.x * 4.0 + VERTEX.z * 3.0)) * 0.03;
#endif
	monde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; axe = normalize((MODELVIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz);
}
