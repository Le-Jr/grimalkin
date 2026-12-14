class_name Cat
extends CharacterBody3D
## Gato jogável. Só executa a Intent do seu controller (jogador, IA ou rede).

signal controller_changed(cat: Cat)

const GRAVITY := 25.0
## Velocidade (m/s) em que a animação de corrida roda em 1x.
const WALK_ANIM_SPEED := 3.0

@export var data: CatData

var controller: CatController
var hp: float
var facing := Vector3.FORWARD

var _dash_time_left := 0.0
var _dash_cooldown_left := 0.0
var _iframes_left := 0.0
var _dash_dir := Vector3.ZERO
var _idle_intent := Intent.new()
var _anim: AnimationPlayer

@onready var _visual: Node3D = $Visual
@onready var _body: MeshInstance3D = $Visual/Body
@onready var _tag: Label3D = $Tag


func _ready() -> void:
	hp = data.max_hp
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


func display_name() -> String:
	return tr(data.name_key)


func _physics_process(delta: float) -> void:
	_dash_cooldown_left = maxf(0.0, _dash_cooldown_left - delta)
	_iframes_left = maxf(0.0, _iframes_left - delta)

	var intent: Intent = controller.intent if controller else _idle_intent
	# Câmera com yaw fixo olhando para -Z: "cima" na tela = -Z no mundo.
	var move := Vector3(intent.move.x, 0.0, intent.move.y)

	if _dash_time_left > 0.0:
		_dash_time_left -= delta
		velocity.x = _dash_dir.x * data.dash_speed
		velocity.z = _dash_dir.z * data.dash_speed
	else:
		if intent.dash and _dash_cooldown_left <= 0.0:
			_start_dash(move)
		var target := move * data.move_speed
		var horizontal := Vector3(velocity.x, 0.0, velocity.z).move_toward(target, data.acceleration * delta)
		velocity.x = horizontal.x
		velocity.z = horizontal.z

	var look := Vector3(intent.aim.x, 0.0, intent.aim.y)
	if look.length_squared() < 0.01:
		look = move
	if look.length_squared() > 0.01 and not is_dashing():
		facing = look.normalized()
	_visual.rotation.y = atan2(-facing.x, -facing.z)

	velocity.y = 0.0 if is_on_floor() else velocity.y - GRAVITY * delta
	move_and_slide()
	_update_animation()


func _update_animation() -> void:
	if _anim == null:
		return
	var speed := Vector2(velocity.x, velocity.z).length()
	var anim_name := &"idle"
	var anim_scale := 1.0
	if is_dashing():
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
