class_name Inchado
extends Enemy
## Apagado inchado de corrupção (docs/04-inimigos.md): anda devagar até os gatos, avisa com
## um círculo e explode. Também explode ao morrer (menor) e deixa uma poça de corrupção.
## Matar de longe é a jogada; a explosão também fere outros inimigos.

var _exploded := false


func _make_telegraph() -> MeshInstance3D:
	return Fx.telegraph(self, Fx.sector_mesh(180.0, 0.0, 36), global_position, 0.0, Vector3.ONE * data.explode_radius, Fx.C_CORRUPT)


func _update_telegraph(k: float) -> void:
	super._update_telegraph(k)
	# Incha antes de estourar.
	_visual.scale = Vector3.ONE * (1.0 + 0.25 * k + 0.05 * sin(k * 40.0))


func _cancel_attack() -> void:
	super._cancel_attack()
	_visual.scale = Vector3.ONE


func _perform_attack() -> void:
	_explode(data.damage, data.explode_radius)
	hp = 0.0
	_die()


func _on_death() -> void:
	if not _exploded:
		_explode(data.death_damage, data.death_explode_radius)


func _explode(amount: float, radius: float) -> void:
	_exploded = true
	var at := global_position
	Fx.disc(get_parent(), at, radius, Color(Fx.C_CORRUPT, 0.7), 0.35)
	var h := Hit.make(amount, self)
	h.knockback = 8.0
	Combat.apply(Combat.in_circle(Combat.cats_standing(get_tree()), at, radius), h)
	var he := Hit.make(amount * data.explode_enemy_mult, self)
	he.origin = at
	he.knockback = 6.0
	var others := Combat.in_circle(Combat.enemies(get_tree()), at, radius).filter(func(e: Enemy) -> bool: return e != self)
	Combat.apply(others, he)
	get_tree().call_group(&"camera_rig", &"shake", 0.25)
	var puddle := AreaEffect.spawn(get_parent(), at, data.puddle_radius, data.puddle_duration, Color(Fx.C_CORRUPT, 0.35))
	puddle.interval = 0.5
	var dmg := data.puddle_dps * puddle.interval
	puddle.on_tick = func(a: AreaEffect) -> void:
		for c in a.cats_inside():
			c.take_hit(Hit.make(dmg, null))


## Corpo redondo com manchas de corrupção acesas.
func _build_visual() -> void:
	var h := data.height
	var w := data.width
	_add_part(_sphere(w), Vector3(0, w * 0.95, 0))
	_add_part(_sphere(w * 0.42), Vector3(0, w * 1.85, -0.05))
	for side in [-1.0, 1.0]:
		var arm := _add_part(_capsule(w * 0.2, h * 0.35), Vector3(side * w * 0.95, w * 1.1, -0.1))
		arm.rotation.z = side * 0.5
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = CORRUPT_EYES * 1.6
	for i in 6:
		var a := TAU * i / 6.0 + 0.4
		var p := Vector3(cos(a) * w * 0.92, w * (0.8 + 0.35 * sin(a * 2.0)), sin(a) * w * 0.92)
		_add_part(_sphere(w * 0.16), p, glow)
	_add_eyes(Vector3(0, w * 1.9, -w * 0.4), w * 0.14)
