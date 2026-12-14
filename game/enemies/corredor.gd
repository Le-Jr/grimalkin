class_name Corredor
extends Enemy
## Apagado rápido e frágil: mira, mostra a linha no chão e investe em linha reta (docs/04-inimigos.md).
## Acerta o primeiro gato no caminho e para.

var _lunge_hit := false


func _make_telegraph() -> MeshInstance3D:
	var length := data.lunge_speed * data.lunge_time
	return Fx.telegraph(self, Fx.line_mesh(), global_position, Fx.yaw_of(_aim), Vector3(data.width * 2.4, 1.0, length))


func _update_telegraph(k: float) -> void:
	if _telegraph == null:
		return
	# A linha cresce até o alcance total da investida.
	_telegraph.scale = Vector3(_telegraph_scale.x, 1.0, _telegraph_scale.z * lerpf(0.2, 1.0, k))
	(_telegraph.material_override as StandardMaterial3D).albedo_color.a = lerpf(0.2, 0.55, k)


func _perform_attack() -> void:
	_lunge_hit = false
	_set_state(State.ACTION)


func _action_process(_delta: float) -> Vector3:
	if not _lunge_hit:
		var cats := Combat.in_circle(Combat.cats_standing(get_tree()), global_position, data.width + 0.35)
		if not cats.is_empty():
			_lunge_hit = true
			var h := Hit.make(data.damage, self)
			h.knockback = data.hit_knockback
			cats[0].take_hit(h)
			_set_state(State.RECOVER)
			return Vector3.ZERO
	if _state_t >= data.lunge_time or (is_on_wall() and _state_t > 0.05):
		_set_state(State.RECOVER)
		return Vector3.ZERO
	return _aim * data.lunge_speed


## Mais magro e inclinado para a frente.
func _build_visual() -> void:
	super._build_visual()
	_visual.get_child(0).rotation.x = -0.3
