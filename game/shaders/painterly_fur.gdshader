shader_type spatial;
render_mode cull_back;
// Pele/pelo base dos gatos: cor de vértice (pintada no Blender) + iluminação pintada.

#include "res://game/shaders/painterly.gdshaderinc"

uniform vec3 albedo : source_color = vec3(1.0);

varying vec3 v_rest;

void vertex() {
	// Posição de repouso gravada nas UVs pelo script do Blender: não "nada" com a animação.
	v_rest = vec3(UV.x, UV.y, UV2.x);
}

void fragment() {
	ALBEDO = albedo * COLOR.rgb;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	v_brush = pt_brush(v_rest);
}

void light() {
	DIFFUSE_LIGHT += pt_light(NORMAL, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION);
}
