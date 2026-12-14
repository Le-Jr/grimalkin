class_name AreaEffect
extends Node3D
## Área circular no chão que dura um tempo e age em intervalos (poções, orvalho, poça de corrupção).
## `on_tick(area)` é chamado a cada `interval` segundos; use `cats_inside()` e `enemies_inside()`.

var radius := 2.5
var duration := 4.0
var interval := 0.5
var on_tick: Callable
var on_end: Callable

var _left := 0.0
var _tick_left := 0.0
var _mesh: MeshInstance3D
var _color: Color


static func spawn(parent: Node, center: Vector3, p_radius: float, p_duration: float, color: Color) -> AreaEffect:
	var a := AreaEffect.new()
	a.radius = p_radius
	a.duration = p_duration
	a._color = color
	parent.add_child(a)
	a.global_position = Vector3(center.x, 0.0, center.z)
	return a


func _ready() -> void:
	_left = duration
	_mesh = Fx.telegraph(self, Fx.sector_mesh(180.0, 0.0, 40), global_position, 0.0, Vector3.ONE * radius, _color)
	var edge := Fx.telegraph(self, Fx.sector_mesh(180.0, 0.92, 48), global_position, 0.0, Vector3.ONE * radius, Color(_color, minf(_color.a * 1.6, 1.0)))
	edge.position.y += 0.005


func cats_inside() -> Array:
	return Combat.in_circle(Combat.cats_standing(get_tree()), global_position, radius)


func enemies_inside() -> Array:
	return Combat.in_circle(Combat.enemies(get_tree()), global_position, radius)


func _physics_process(delta: float) -> void:
	_left -= delta
	_tick_left -= delta
	if _tick_left <= 0.0:
		_tick_left += interval
		if on_tick.is_valid():
			on_tick.call(self)
	# Pulsa de leve e some no último meio segundo.
	var fade := clampf(_left / 0.5, 0.0, 1.0)
	var mat := _mesh.material_override as StandardMaterial3D
	mat.albedo_color.a = _color.a * fade * (0.8 + 0.2 * sin(Time.get_ticks_msec() * 0.008))
	if _left <= 0.0:
		if on_end.is_valid():
			on_end.call(self)
		queue_free()
