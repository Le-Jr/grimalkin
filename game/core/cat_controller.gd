class_name CatController
extends RefCounted
## Base dos controllers. A Party chama update() uma vez por frame de física,
## antes dos gatos se moverem; o gato só lê `intent`.

var intent := Intent.new()


func update(_cat: Cat, _delta: float) -> void:
	intent = Intent.new()


func is_human() -> bool:
	return false
