class_name HpBar
extends MeshInstance3D
## Barra de vida sobre a cabeça (gatos e inimigos). Sem texto.

const SHADER := preload("res://game/shaders/hp_bar.gdshader")

var ratio := 1.0:
	set(v):
		ratio = clampf(v, 0.0, 1.0)
		_mat.set_shader_parameter("fill", ratio)
## Esconde quando cheia (inimigos)
var hide_when_full := false

var _ghost := 1.0
var _mat := ShaderMaterial.new()


static func create(width: float, color: Color, height := 0.14) -> HpBar:
	var b := HpBar.new()
	var q := QuadMesh.new()
	q.size = Vector2(width, height)
	b.mesh = q
	b._mat.shader = SHADER
	b._mat.set_shader_parameter("fill_color", color)
	b.material_override = b._mat
	b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	b.sorting_offset = 10.0
	return b


func set_color(c: Color) -> void:
	_mat.set_shader_parameter("fill_color", c)


func _process(delta: float) -> void:
	_ghost = maxf(ratio, move_toward(_ghost, ratio, delta * 0.8))
	_mat.set_shader_parameter("ghost", _ghost)
	visible = not (hide_when_full and ratio >= 0.999)
