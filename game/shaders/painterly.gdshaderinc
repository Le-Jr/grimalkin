// Iluminação "pintada" comum aos gatos (docs/06-direcao-de-arte.md):
// sombra em faixas suaves com tom arroxeado, bordas quebradas como pincelada e contraluz dourado.

uniform vec3 shadow_tint : source_color = vec3(0.56, 0.48, 0.58);
uniform float band_mid : hint_range(0.0, 1.0) = 0.45;
uniform float band_high : hint_range(0.0, 1.0) = 0.75;
uniform float band_softness : hint_range(0.001, 0.3) = 0.05;
uniform float brush_strength : hint_range(0.0, 0.5) = 0.14;
uniform float brush_scale = 22.0;
uniform vec3 rim_color : source_color = vec3(1.0, 0.78, 0.48);
uniform float rim_strength : hint_range(0.0, 2.0) = 0.8;
uniform float rim_width : hint_range(0.0, 1.0) = 0.35;

varying float v_brush;

float pt_hash(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float pt_noise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(mix(pt_hash(i), pt_hash(i + vec3(1, 0, 0)), f.x),
			mix(pt_hash(i + vec3(0, 1, 0)), pt_hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(pt_hash(i + vec3(0, 0, 1)), pt_hash(i + vec3(1, 0, 1)), f.x),
			mix(pt_hash(i + vec3(0, 1, 1)), pt_hash(i + vec3(1, 1, 1)), f.x), f.y),
		f.z);
}

// Ruído de pincelada em [-0.5, 0.5], em coordenadas estáveis (repouso ou UV).
float pt_brush(vec3 p) {
	return pt_noise(p * brush_scale) * 0.65 + pt_noise(p * brush_scale * 2.3) * 0.35 - 0.5;
}

vec3 pt_light(vec3 normal, vec3 light, vec3 view, vec3 light_color, float attenuation) {
	float ndl = dot(normal, light);
	float lit = clamp(ndl * 0.5 + 0.5 + v_brush * brush_strength, 0.0, 1.0) * attenuation;
	float t = smoothstep(band_mid - band_softness, band_mid + band_softness, lit) * 0.6
		+ smoothstep(band_high - band_softness, band_high + band_softness, lit) * 0.4;
	vec3 shade = mix(shadow_tint, vec3(1.0), t);
	float fres = 1.0 - clamp(dot(normal, view), 0.0, 1.0);
	float rim = smoothstep(1.0 - rim_width, 1.0 - rim_width + 0.15, fres + v_brush * 0.1)
		* clamp(ndl + 0.5, 0.0, 1.0) * attenuation;
	return light_color / PI * (shade + rim * rim_strength * rim_color);
}
