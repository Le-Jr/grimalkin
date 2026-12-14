shader_type spatial;
render_mode cull_back;
// Uma camada (shell) de pelo: a malha do pelo inflada ao longo da normal, com fios recortados por ruído.
// FurShells cria várias camadas com shell_t de 0 a 1.

#include "res://game/shaders/painterly.gdshaderinc"

uniform float shell_t = 0.5;
uniform float fur_length = 0.02;
uniform float strand_density = 240.0;

varying vec3 v_rest;
varying float v_mask;

void vertex() {
	v_rest = vec3(UV.x, UV.y, UV2.x);
	v_mask = 1.0 - UV2.y; // máscara de comprimento gravada no Blender (o glTF inverte o V)
	VERTEX += NORMAL * fur_length * shell_t * v_mask;
}

void fragment() {
	// Cada célula é um fio; fios mais curtos somem nas camadas de fora.
	if (v_mask < 0.05 || pt_hash(floor(v_rest * strand_density)) < shell_t / max(v_mask, 0.05)) {
		discard;
	}
	ALBEDO = COLOR.rgb * mix(0.9, 1.08, shell_t);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	v_brush = pt_brush(v_rest);
}

void light() {
	DIFFUSE_LIGHT += pt_light(NORMAL, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION);
}
