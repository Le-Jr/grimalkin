shader_type spatial;
render_mode cull_disabled;
// Tecido, couro e barbante: textura ou cor + iluminação pintada. Dupla face (capas esfarrapadas).

#include "res://game/shaders/painterly.gdshaderinc"

uniform vec3 albedo : source_color = vec3(1.0);
uniform sampler2D albedo_texture : source_color, hint_default_white, filter_linear_mipmap;

void fragment() {
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	ALBEDO = albedo * texture(albedo_texture, UV).rgb;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	v_brush = pt_brush(vec3(UV * 4.0, 0.0));
}

void light() {
	DIFFUSE_LIGHT += pt_light(NORMAL, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION);
}
