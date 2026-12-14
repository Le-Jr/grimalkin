class_name CameraRig
extends Node3D
## Câmera top-down 3/4 fixa (docs/06-direcao-de-arte.md): segue o centro dos jogadores
## humanos e afasta quando eles se espalham (tela compartilhada do co-op local).

@export var pitch_degrees := 52.0
@export var fov := 40.0
@export var min_distance := 16.0
@export var max_distance := 30.0
@export var spread_zoom := 1.1
@export var follow_speed := 6.0

var party: Party

var _camera := Camera3D.new()
var _distance := min_distance
var _trauma := 0.0 ## Tremida de tela (0..1), cai com o tempo


func _ready() -> void:
	add_to_group(&"camera_rig")
	_camera.fov = fov
	_camera.rotation_degrees.x = -pitch_degrees
	add_child(_camera)
	_camera.make_current()
	global_position = _target_center()
	_place_camera()


func _process(delta: float) -> void:
	var t := 1.0 - exp(-follow_speed * delta)
	global_position = global_position.lerp(_target_center(), t)
	_distance = lerpf(_distance, clampf(min_distance + _spread() * spread_zoom, min_distance, max_distance), t)
	_place_camera()
	_trauma = maxf(0.0, _trauma - delta * 2.0)
	var k := _trauma * _trauma
	_camera.h_offset = k * 0.35 * sin(Time.get_ticks_msec() * 0.071)
	_camera.v_offset = k * 0.35 * sin(Time.get_ticks_msec() * 0.053 + 1.3)


## Tremida curta para golpes pesados e explosões.
func shake(amount: float) -> void:
	_trauma = minf(1.0, _trauma + amount)


func _place_camera() -> void:
	var p := deg_to_rad(pitch_degrees)
	_camera.position = Vector3(0.0, sin(p), cos(p)) * _distance


func _tracked() -> Array[Cat]:
	if party == null:
		return []
	var out: Array[Cat] = []
	for h in party.humans:
		out.append(h.cat)
	return out if not out.is_empty() else party.cats


func _target_center() -> Vector3:
	var cats := _tracked()
	if cats.is_empty():
		return Vector3.ZERO
	var sum := Vector3.ZERO
	for c in cats:
		sum += c.global_position
	return sum / cats.size()


func _spread() -> float:
	var cats := _tracked()
	var center := _target_center()
	var r := 0.0
	for c in cats:
		r = maxf(r, c.global_position.distance_to(center))
	return r
