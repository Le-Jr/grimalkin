class_name Enemy
extends CharacterBody3D
## Base dos inimigos: vida, efeitos (atordoar, lentidão, fumaça, semente), perseguição e
## ataque telegrafado (aviso no chão → golpe → recuperação). Cada tipo sobrescreve os ganchos.
## Visual geométrico do protótipo: Apagados são silhuetas humanas cinzentas com olhos na
## cor da corrupção (docs/06-direcao-de-arte.md).

signal died(enemy: Enemy)

enum State { SPAWN, CHASE, WINDUP, ACTION, RECOVER }

const GRAVITY := 25.0
const SPAWN_TIME := 0.7
const CORRUPT_EYES := Color(0.95, 0.3, 1.0)

@export var data: EnemyData

## Multiplicador de vida (escala por número de jogadores, docs/03-gameplay.md)
var hp_mult := 1.0
var hp: float
var state := State.SPAWN
var target: Cat

var _state_t := 0.0
var _cooldown := 0.0
var _stun := 0.0
var _slow := 0.0
var _slow_mult := 1.0
var _smoke := 0.0
var _seed_heal := 0.0
var _flash := 0.0
var _knock := Vector3.ZERO
var _aim := Vector3.FORWARD
var _wander := Vector3.ZERO
var _wander_t := 0.0
var _telegraph: MeshInstance3D
var _telegraph_scale := Vector3.ONE
var _visual := Node3D.new()
var _body_mat := StandardMaterial3D.new()
var _hp_bar: HpBar


func _ready() -> void:
	add_to_group(Combat.ENEMIES)
	collision_layer = 4 # inimigos
	collision_mask = 1 | 4 # mundo e outros inimigos (não se empilham)
	hp = data.max_hp * hp_mult
	var shape := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = data.width
	cap.height = maxf(data.height, data.width * 2.0)
	shape.shape = cap
	shape.position.y = cap.height * 0.5
	add_child(shape)
	add_child(_visual)
	_body_mat.albedo_color = data.body_color
	_body_mat.roughness = 0.9
	_build_visual()
	_hp_bar = HpBar.create(0.9, Color(0.9, 0.3, 0.3), 0.11)
	_hp_bar.position.y = data.height + 0.35
	_hp_bar.hide_when_full = true
	add_child(_hp_bar)
	_visual.scale = Vector3(1, 0.05, 1)


func is_alive() -> bool:
	return hp > 0.0


func can_be_hit() -> bool:
	return is_alive()


func is_stunned() -> bool:
	return _stun > 0.0


func is_slowed() -> bool:
	return _slow > 0.0


## 0..1 durante a preparação do ataque; 0 fora dela.
func windup_progress() -> float:
	return clampf(_state_t / data.windup, 0.0, 1.0) if state == State.WINDUP else 0.0


func has_seed() -> bool:
	return _seed_heal > 0.0


# --- Efeitos ---

func take_hit(h: Hit) -> void:
	if not is_alive():
		return
	hp -= h.amount
	_flash = 0.12
	_hp_bar.ratio = hp / (data.max_hp * hp_mult)
	Fx.number(get_parent(), global_position, h.amount, Color(1.0, 0.85, 0.3) if h.crit else Color.WHITE, h.crit)
	var resist := 1.0 - data.knockback_resist
	if h.knockback > 0.0:
		var away := Combat.flat(global_position - h.origin)
		if away.length_squared() < 0.001:
			away = -_aim
		_knock += away.normalized() * h.knockback * resist
	if h.stun > 0.0:
		_stun = maxf(_stun, h.stun * resist)
		_cancel_attack()
	if h.slow > 0.0:
		apply_slow(h.slow, h.slow_mult)
	if h.smoke > 0.0:
		apply_smoke(h.smoke)
	if h.seed_heal > 0.0:
		_seed_heal = maxf(_seed_heal, h.seed_heal)
	if h.lifesteal > 0.0 and h.source is Cat:
		(h.source as Cat).heal(h.amount * h.lifesteal)
	if hp <= 0.0:
		_die()


func apply_slow(seconds: float, mult: float) -> void:
	_slow = maxf(_slow, seconds)
	_slow_mult = minf(mult, _slow_mult) if _slow > 0.0 else mult


func apply_smoke(seconds: float) -> void:
	_smoke = maxf(_smoke, seconds)
	if state == State.WINDUP:
		_cancel_attack()


func _die() -> void:
	hp = 0.0
	_cancel_attack()
	remove_from_group(Combat.ENEMIES)
	collision_layer = 0
	collision_mask = 1
	_hp_bar.hide()
	if _seed_heal > 0.0:
		# Semente da Potira: o inimigo solta uma cura em volta.
		Fx.ring(get_parent(), global_position, 3.5, Fx.C_HEAL, 0.5)
		for c in Combat.in_circle(Combat.cats_standing(get_tree()), global_position, 3.5):
			c.heal(_seed_heal)
	_on_death()
	died.emit(self)
	var tw := create_tween()
	tw.tween_property(_visual, "scale", Vector3(1.3, 0.02, 1.3), 0.25).set_ease(Tween.EASE_IN)
	tw.tween_callback(queue_free)


# --- Comportamento ---

func _physics_process(delta: float) -> void:
	if not is_alive():
		return
	_state_t += delta
	_cooldown = maxf(0.0, _cooldown - delta)
	_stun = maxf(0.0, _stun - delta)
	_slow = maxf(0.0, _slow - delta)
	if _slow <= 0.0:
		_slow_mult = 1.0
	_smoke = maxf(0.0, _smoke - delta)
	_flash = maxf(0.0, _flash - delta)
	_knock = _knock.move_toward(Vector3.ZERO, 25.0 * delta)

	var desired := Vector3.ZERO
	if state == State.SPAWN:
		# Sobe do chão.
		_visual.scale = Vector3(1.0, lerpf(0.05, 1.0, clampf(_state_t / SPAWN_TIME, 0.0, 1.0)), 1.0)
		if _state_t >= SPAWN_TIME:
			_visual.scale = Vector3.ONE
			_set_state(State.CHASE)
	elif _stun > 0.0:
		pass
	else:
		match state:
			State.CHASE:
				desired = _chase(delta)
			State.WINDUP:
				var k := clampf(_state_t / data.windup, 0.0, 1.0)
				_update_telegraph(k)
				if _state_t >= data.windup:
					_clear_telegraph()
					_perform_attack()
			State.ACTION:
				desired = _action_process(delta)
			State.RECOVER:
				if _state_t >= data.recover:
					_cooldown = data.attack_cooldown
					_set_state(State.CHASE)

	var horizontal := Vector3(velocity.x, 0.0, velocity.z)
	if state == State.ACTION and _stun <= 0.0:
		horizontal = desired
	else:
		horizontal = horizontal.move_toward(desired, data.acceleration * delta)
	velocity.x = horizontal.x + _knock.x
	velocity.z = horizontal.z + _knock.z
	velocity.y = 0.0 if is_on_floor() else velocity.y - GRAVITY * delta
	move_and_slide()
	_update_visual()


func _set_state(s: State) -> void:
	state = s
	_state_t = 0.0


func _speed() -> float:
	return data.move_speed * (_slow_mult if _slow > 0.0 else 1.0)


func _pick_target() -> Cat:
	if _smoke > 0.0:
		return null
	return Combat.nearest(global_position, Combat.cats_standing(get_tree())) as Cat


func _chase(delta: float) -> Vector3:
	target = _pick_target()
	if target == null:
		# Sem alvo (fumaça ou todos caídos): vaga devagar.
		_wander_t -= delta
		if _wander_t <= 0.0:
			_wander_t = randf_range(0.6, 1.4)
			_wander = Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU) * 0.4
		_aim = _wander.normalized()
		return _wander * _speed()
	var to := Combat.flat(target.global_position - global_position)
	var dist := to.length()
	if dist > 0.01:
		_aim = to / dist
	if dist <= data.attack_range and _cooldown <= 0.0:
		_start_windup()
		return Vector3.ZERO
	if dist < data.attack_range * 0.6:
		return Vector3.ZERO
	return _aim * _speed()


func _start_windup() -> void:
	_set_state(State.WINDUP)
	_telegraph = _make_telegraph()
	if _telegraph:
		_telegraph_scale = _telegraph.scale
		_update_telegraph(0.0)


func _cancel_attack() -> void:
	_clear_telegraph()
	if state == State.WINDUP or state == State.ACTION:
		_cooldown = data.attack_cooldown * 0.5
		_set_state(State.RECOVER)


func _clear_telegraph() -> void:
	if is_instance_valid(_telegraph):
		_telegraph.queue_free()
	_telegraph = null


func _update_visual() -> void:
	_visual.rotation.y = atan2(-_aim.x, -_aim.z)
	var c := data.body_color
	if _flash > 0.0:
		c = Color(1, 1, 1)
	elif _stun > 0.0:
		c = c.lerp(Color(1.0, 0.95, 0.5), 0.35)
	elif _slow > 0.0:
		c = c.lerp(Color(0.5, 0.8, 1.0), 0.45)
	_body_mat.albedo_color = c
	# Inclina para a frente na preparação do golpe (leitura do aviso).
	var lean := 0.0
	if state == State.WINDUP:
		lean = -0.35 * clampf(_state_t / data.windup, 0.0, 1.0)
	_visual.rotation.x = lean
	if _stun > 0.0:
		_visual.rotation.z = sin(_state_t * 30.0) * 0.05


# --- Ganchos dos tipos ---

## Malha do aviso no chão (filha do inimigo). null = sem aviso.
func _make_telegraph() -> MeshInstance3D:
	return Fx.telegraph(self, Fx.sector_mesh(data.hit_half_angle), global_position, Fx.yaw_of(_aim), Vector3.ONE * data.hit_radius)


## k = 0..1 do tempo de preparação.
func _update_telegraph(k: float) -> void:
	if _telegraph == null:
		return
	var s := lerpf(0.35, 1.0, k)
	_telegraph.scale = Vector3(_telegraph_scale.x * s, 1.0, _telegraph_scale.z * s)
	(_telegraph.material_override as StandardMaterial3D).albedo_color.a = lerpf(0.2, 0.6, k)


func _perform_attack() -> void:
	var h := Hit.make(data.damage, self)
	h.knockback = data.hit_knockback
	Combat.apply(Combat.in_arc(Combat.cats_standing(get_tree()), global_position, _aim, data.hit_radius, data.hit_half_angle), h)
	Fx.arc(get_parent(), global_position, _aim, data.hit_radius, data.hit_half_angle, Color(1.0, 0.3, 0.25, 0.7), 0.2)
	_set_state(State.RECOVER)


func _action_process(_delta: float) -> Vector3:
	_set_state(State.RECOVER)
	return Vector3.ZERO


func _on_death() -> void:
	pass


## Silhueta do Apagado: tronco, cabeça, braços caídos para a frente e olhos de corrupção.
func _build_visual() -> void:
	var h := data.height
	var w := data.width
	_add_part(_capsule(w, h * 0.62), Vector3(0, h * 0.42, 0))
	_add_part(_sphere(w * 0.62), Vector3(0, h * 0.82, -0.04))
	for side in [-1.0, 1.0]:
		var arm := _add_part(_capsule(w * 0.24, h * 0.42), Vector3(side * w * 0.95, h * 0.55, -0.22))
		arm.rotation.x = -1.1
	_add_eyes(Vector3(0, h * 0.84, -w * 0.58), w * 0.2)


func _add_part(mesh: Mesh, pos: Vector3, mat: Material = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat if mat else _body_mat
	mi.position = pos
	_visual.add_child(mi)
	return mi


func _add_eyes(center: Vector3, spread: float) -> void:
	var eye_mat := StandardMaterial3D.new()
	eye_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	eye_mat.albedo_color = CORRUPT_EYES * 2.5
	for side in [-1.0, 1.0]:
		_add_part(_sphere(0.045), center + Vector3(side * spread, 0, 0), eye_mat)


static func _capsule(r: float, h: float) -> CapsuleMesh:
	var m := CapsuleMesh.new()
	m.radius = r
	m.height = maxf(h, r * 2.0)
	m.radial_segments = 12
	m.rings = 4
	return m


static func _sphere(r: float) -> SphereMesh:
	var m := SphereMesh.new()
	m.radius = r
	m.height = r * 2.0
	m.radial_segments = 12
	m.rings = 6
	return m
