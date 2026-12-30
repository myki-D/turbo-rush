// Compteur de vitesse : l'arc du régime, sans rien recalculer d'une image à l'autre
shader_type canvas_item;
uniform float regime = 0.3; uniform vec3 teinte : source_color = vec3(0.43, 0.68, 0.90); uniform float taille = 112.0;
void fragment() {
	vec2 q = (UV - 0.5) * taille; float l = length(q), px = max(fwidth(q.x), 1e-3), k = taille / 112.0, an = mod(degrees(atan(q.y, q.x)) - 140.0 + 720.0, 360.0) / 260.0;
	float arc = 1.0 - smoothstep(3.0 * k - px * 0.5, 3.0 * k + px * 0.5, abs(l - 50.0 * k)); COLOR = vec4(an <= regime ? teinte : vec3(0.0), arc * (an <= regime ? 1.0 : an <= 1.0 ? 0.35 : 0.0)); COLOR.a += (1.0 - smoothstep(20.0 * k, 47.0 * k, l)) * 0.22 * (1.0 - COLOR.a);
}
