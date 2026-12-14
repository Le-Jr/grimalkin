class_name PlayerController
extends CatController
## Controller de jogador humano. `device` = KEYBOARD (teclado, via ações do InputMap)
## ou o índice de um controle (lido direto, para o co-op local separar os jogadores).

const KEYBOARD := -1
const DEADZONE := 0.2

var player_index: int
var device: int
var cat: Cat
var swap_cooldown_left := 0.0
## Teclado + mouse: a mira segue o mouse depois que ele se mexe ou clica;
## atacar pelas teclas volta para a mira pela direção do movimento.
var mouse_aim := false

var _prev_buttons := {}
var _prev_mouse := Vector2(-1, -1)


func _init(p_index: int, p_device: int) -> void:
	player_index = p_index
	device = p_device


func is_human() -> bool:
	return true


func update(cat_: Cat, delta: float) -> void:
	swap_cooldown_left = maxf(0.0, swap_cooldown_left - delta)
	var i := Intent.new()
	if device == KEYBOARD:
		i.move = Input.get_vector("move_left", "move_right", "move_up", "move_down")
		i.dash = Input.is_action_just_pressed("dash")
		i.attack = Input.is_action_pressed("attack")
		i.special = Input.is_action_just_pressed("special")
		i.special_held = Input.is_action_pressed("special")
		_keyboard_aim(cat_, i)
		i.skill2 = Input.is_action_just_pressed("skill2")
		i.ultimate = Input.is_action_just_pressed("ultimate")
		i.interact = Input.is_action_pressed("interact")
		i.swap = int(Input.is_action_just_pressed("swap_next")) - int(Input.is_action_just_pressed("swap_prev"))
	else:
		i.move = _stick(JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y)
		i.aim = _stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y)
		i.dash = _just_pressed(JOY_BUTTON_B)
		i.attack = Input.is_joy_button_pressed(device, JOY_BUTTON_X)
		i.special = _just_pressed(JOY_BUTTON_Y)
		i.special_held = Input.is_joy_button_pressed(device, JOY_BUTTON_Y)
		i.skill2 = _just_pressed(JOY_BUTTON_A)
		i.ultimate = _just_pressed(JOY_BUTTON_RIGHT_STICK)
		i.interact = Input.is_joy_button_pressed(device, JOY_BUTTON_A)
		i.swap = int(_just_pressed(JOY_BUTTON_RIGHT_SHOULDER)) - int(_just_pressed(JOY_BUTTON_LEFT_SHOULDER))
		i.leave = _just_pressed(JOY_BUTTON_BACK)
	intent = i


func _keyboard_aim(cat_: Cat, i: Intent) -> void:
	var vp := cat_.get_viewport()
	var cam := vp.get_camera_3d()
	if cam == null:
		return
	var mouse := vp.get_mouse_position()
	var clicked := Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)
	if clicked or (_prev_mouse.x >= 0.0 and mouse.distance_to(_prev_mouse) > 2.0):
		mouse_aim = true
	elif (Input.is_action_just_pressed("attack") or Input.is_action_just_pressed("special")) and not clicked:
		mouse_aim = false
	_prev_mouse = mouse
	if not mouse_aim:
		return
	# Raio da câmera até o plano do chão (y = 0).
	var origin := cam.project_ray_origin(mouse)
	var normal := cam.project_ray_normal(mouse)
	if absf(normal.y) < 0.001:
		return
	var t := -origin.y / normal.y
	if t <= 0.0:
		return
	var point := origin + normal * t
	i.has_target_point = true
	i.target_point = point
	var to := Combat.flat(point - cat_.global_position)
	if to.length() > 0.2:
		i.aim = Vector2(to.x, to.z).normalized()


func label() -> String:
	var who := tr("CTRL_PLAYER") % player_index
	var dev := tr("CTRL_KEYBOARD") if device == KEYBOARD else tr("CTRL_GAMEPAD") % (device + 1)
	return "%s (%s)" % [who, dev]


func _stick(ax: JoyAxis, ay: JoyAxis) -> Vector2:
	var v := Vector2(Input.get_joy_axis(device, ax), Input.get_joy_axis(device, ay))
	if v.length() < DEADZONE:
		return Vector2.ZERO
	return v.limit_length(1.0)


func _just_pressed(button: JoyButton) -> bool:
	var now := Input.is_joy_button_pressed(device, button)
	var was: bool = _prev_buttons.get(button, false)
	_prev_buttons[button] = now
	return now and not was
