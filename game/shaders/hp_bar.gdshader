shader_type spatial;
// Barra de vida em billboard (protótipo). `fill` vai de 0 a 1.
render_mode unshaded, cull_disabled, depth_test_disabled, shadows_disabled;

uniform float fill : hint_range(0.0, 1.0) = 1.0;
uniform float ghost : hint_range(0.0, 1.0) = 1.0; // dano recente, some devagar
uniform vec4 fill_color : source_color = vec4(0.4, 0.9, 0.4, 1.0);
uniform vec4 back_color : source_color = vec4(0.05, 0.05, 0.06, 0.8);

void vertex() {
	// Sempre virada para a câmera, sem escalar com a distância.
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	vec2 px = UV;
	float border = step(px.y, 0.18) + step(0.82, px.y) + step(px.x, 0.02) + step(0.98, px.x);
	vec3 c = back_color.rgb;
	float a = back_color.a;
	if (border < 0.5) {
		float x = (px.x - 0.02) / 0.96;
		if (x <= fill) {
			c = fill_color.rgb;
			a = 1.0;
		} else if (x <= ghost) {
			c = vec3(1.0, 0.9, 0.7);
			a = 0.9;
		}
	}
	ALBEDO = c;
	ALPHA = a;
}
