class_name Cat
extends CharacterBody3D
## Gato jogável. Só executa a Intent do seu controller (jogador, IA ou rede).
## As habilidades da classe ficam no `kit` (cópia de `data.kit`).

signal controller_changed(cat: Cat)
signal downed(cat: Cat)
signal revived(cat: Cat)

const GRAVITY := 25.0
## Velocidade (m/s) em que a animação de corrida roda em 1x.
const WALK_ANIM_SPEED := 3.0
## Caído: aliado a esta distância segurando Interagir revive em REVIVE_TIME segundos.
const REVIVE_RADIUS := 1.8
const REVIVE_TIME := 3.0
const REVIVE_HP := 0.4
const REVIVE_IFRAMES := 1.5
## Depois de mudar a direção por um ataque, o movimento não vira o gato por este tempo.
const FACE_LOCK := 0.3

@export var data: CatData

var controller: CatController
var kit: ClassKit
var hp: float
var facing := Vector3.FORWARD
var revive_progress := 0.0 ## 0..1 enquanto caído

var _downed := false
var _dash_time_left := 0.0
var _dash_cooldown_left := 0.0
var _iframes_left := 0.0
var _dash_dir := Vector3.ZERO
var _face_lock := 0.0
var _knock := Vector3.ZERO
var _hurt_left := 0.0
var _idle_intent := Intent.new()
var _anim: AnimationPlayer
var _hp_bar: HpBar

@onready var _visual: Node3D = $Visual
@onready var _body: MeshInstance3D = $Visual/Body
@onready var _tag: Label3D = $Tag


func _ready() -> void:
	add_to_group(Combat.CATS)
	hp = data.max_hp
	kit = data.kit.duplicate() if data.kit else ClassKit.new()
	kit.setup(self)
	if data.model:
		var model: Node3D = data.model.instantiate()
		model.scale = Vector3.ONE * data.model_scale
		_visual.add_child(model)
		FurShells.apply(model, data.fur_shells, data.fur_length)
		_anim = model.find_child("AnimationPlayer", true, false)
		_body.hide()
		$Visual/Nose.hide()
	else:
		var mat := StandardMaterial3D.new()
		mat.albedo_color = data.proto_color
		_body.material_override = mat
	_hp_bar = HpBar.create(1.0, Color(0.45, 0.9, 0.45))
	_hp_bar.position = Vector3(0, 2.05 * data.model_scale, 0)
	add_child(_hp_bar)
	_tag.position.y = _hp_bar.position.y + 0.3
	_refresh_tag()


func set_controller(c: CatController) -> void:
	controller = c
	_refresh_tag()
	controller_changed.emit(self)


func is_human() -> bool:
	return controller != null and controller.is_human()


func is_dashing() -> bool:
	return _dash_time_left > 0.0


func is_invulnerable() -> bool:
	return _iframes_left > 0.0


func is_downed() -> bool:
	return _downed


func can_be_hit() -> bool:
	return not _downed


func display_name() -> String:
	return tr(data.name_key)


func hp_ratio() -> float:
	return hp / data.max_hp


## Vira o gato para `dir` agora (ataques), segurando a direção um instante.
func face(dir: Vector3) -> void:
	var d := Combat.flat(dir)
	if d.length_squared() > 0.001:
		facing = d.normalized()
		_face_lock = FACE_LOCK


func shake(amount: float) -> void:
	get_tree().call_group(&"camera_rig", &"shake", amount)


# --- Vida ---

func take_hit(h: Hit) -> void:
	if _downed or is_invulnerable():
		return
	hp -= h.amount
	_hurt_left = 0.15
	if h.knockback > 0.0:
		var away := Combat.flat(global_position - h.origin)
		if away.length_squared() > 0.001:
			_knock += away.normalized() * h.knockback * 0.5
	Fx.number(get_parent(), global_position, h.amount, Color(1.0, 0.35, 0.3))
	kit.on_damaged(h.amount)
	if hp <= 0.0:
		_go_down()
	_hp_bar.ratio = hp_ratio()


func heal(amount: float) -> void:
	if _downed or amount <= 0.0:
		return
	var before := hp
	hp = minf(data.max_hp, hp + amount)
	if hp - before >= 0.5:
		Fx.number(get_parent(), global_position, hp - before, Color(0.5, 1.0, 0.5))
	_hp_bar.ratio = hp_ratio()


func _go_down() -> void:
	hp = 0.0
	_downed = true
	revive_progress = 0.0
	_dash_time_left = 0.0
	_knock = Vector3.ZERO
	kit.on_downed()
	for c in get_tree().get_nodes_in_group(Combat.CATS):
		if c != self:
			c.kit.on_ally_downed(self)
	_refresh_tag()
	downed.emit(self)


func revive(ratio := REVIVE_HP) -> void:
	if not _downed:
		return
	_downed = false
	hp = data.max_hp * ratio
	_iframes_left = REVIVE_IFRAMES
	revive_progress = 0.0
	_hp_bar.ratio = hp_ratio()
	Fx.ring(get_parent(), global_position, 1.6, Fx.C_HEAL, 0.5)
	_refresh_tag()
	revived.emit(self)


func _process_downed(delta: float) -> void:
	var rate := 0.0
	for c in Combat.cats_standing(get_tree()):
		if c.controller and c.controller.intent.interact and Combat.flat_dist(c.global_position, global_position) <= REVIVE_RADIUS:
			rate += c.data.revive_speed
	if rate > 0.0:
		revive_progress += rate * delta / REVIVE_TIME
		if revive_progress >= 1.0:
			revive()
			return
	_tag.text = "%s · %s %d%%" % [display_name(), tr("HUD_DOWNED"), roundi(revive_progress * 100.0)]


# --- Movimento ---

func _physics_process(delta: float) -> void:
	_dash_cooldown_left = maxf(0.0, _dash_cooldown_left - delta)
	_iframes_left = maxf(0.0, _iframes_left - delta)
	_face_lock = maxf(0.0, _face_lock - delta)
	_hurt_left = maxf(0.0, _hurt_left - delta)
	_knock = _knock.move_toward(Vector3.ZERO, 30.0 * delta)

	var intent: Intent = controller.intent if controller else _idle_intent

	if _downed:
		_process_downed(delta)
		velocity.x = 0.0
		velocity.z = 0.0
	else:
		kit.tick(delta, intent)
		_move(intent, delta)

	velocity.y = 0.0 if is_on_floor() else velocity.y - GRAVITY * delta
	move_and_slide()
	_update_visual(delta)
	_update_animation()


func _move(intent: Intent, delta: float) -> void:
	# Câmera com yaw fixo olhando para -Z: "cima" na tela = -Z no mundo.
	var move := Vector3(intent.move.x, 0.0, intent.move.y)
	var override: Variant = kit.velocity_override()
	if override != null:
		velocity.x = override.x
		velocity.z = override.z
	elif _dash_time_left > 0.0:
		_dash_time_left -= delta
		velocity.x = _dash_dir.x * data.dash_speed
		velocity.z = _dash_dir.z * data.dash_speed
	else:
		if intent.dash and _dash_cooldown_left <= 0.0 and not kit.is_locked():
			kit.on_dash()
			_start_dash(move)
		var target := move * data.move_speed * kit.move_mult() + _knock
		var horizontal := Vector3(velocity.x, 0.0, velocity.z).move_toward(target, data.acceleration * delta)
		velocity.x = horizontal.x
		velocity.z = horizontal.z

	if _face_lock <= 0.0 and not is_dashing():
		var look := Vector3(intent.aim.x, 0.0, intent.aim.y)
		if look.length_squared() < 0.01:
			look = move
		if look.length_squared() > 0.01:
			facing = look.normalized()


func _update_visual(delta: float) -> void:
	_visual.rotation.y = atan2(-facing.x, -facing.z)
	# Caído: deitado de lado. Golpe recebido: tremida rápida.
	var lie := -1.35 if _downed else 0.0
	_visual.rotation.z = lerpf(_visual.rotation.z, lie, 1.0 - exp(-10.0 * delta))
	_visual.position.y = lerpf(_visual.position.y, 0.25 if _downed else 0.0, 1.0 - exp(-10.0 * delta))
	_visual.position.x = sin(_hurt_left * 120.0) * 0.06 if _hurt_left > 0.0 else 0.0
	# Piscar durante a invulnerabilidade do reviver.
	_visual.visible = not (_iframes_left > 0.4 and not is_dashing() and int(_iframes_left * 12.0) % 2 == 0)


func _update_animation() -> void:
	if _anim == null:
		return
	var speed := Vector2(velocity.x, velocity.z).length()
	var anim_name := &"idle"
	var anim_scale := 1.0
	if _downed:
		anim_scale = 0.3
	elif is_dashing() or kit.is_locked():
		anim_name = &"dash"
	elif speed > 0.4:
		anim_name = &"walk"
		anim_scale = clampf(speed / WALK_ANIM_SPEED, 0.6, 2.2)
	if _anim.current_animation != anim_name:
		_anim.play(anim_name, 0.12)
	_anim.speed_scale = anim_scale


func _start_dash(move: Vector3) -> void:
	_dash_dir = move.normalized() if move.length_squared() > 0.01 else facing
	facing = _dash_dir
	_dash_time_left = data.dash_duration
	_dash_cooldown_left = data.dash_cooldown + data.dash_duration
	_iframes_left = data.iframe_duration


func _refresh_tag() -> void:
	if not is_node_ready():
		return
	var who := tr("CTRL_AI")
	if controller is PlayerController:
		who = (controller as PlayerController).label()
	_tag.text = "%s · %s" % [display_name(), who]
	_tag.modulate = Color.WHITE if is_human() else Color(1, 1, 1, 0.55)
