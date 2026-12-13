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

var _prev_buttons := {}


func _init(p_index: int, p_device: int) -> void:
	player_index = p_index
	device = p_device


func is_human() -> bool:
	return true


func update(_cat: Cat, delta: float) -> void:
	swap_cooldown_left = maxf(0.0, swap_cooldown_left - delta)
	var i := Intent.new()
	if device == KEYBOARD:
		i.move = Input.get_vector("move_left", "move_right", "move_up", "move_down")
		i.dash = Input.is_action_just_pressed("dash")
		i.attack = Input.is_action_pressed("attack")
		i.special = Input.is_action_just_pressed("special")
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
		i.skill2 = _just_pressed(JOY_BUTTON_A)
		i.ultimate = _just_pressed(JOY_BUTTON_RIGHT_STICK)
		i.interact = Input.is_joy_button_pressed(device, JOY_BUTTON_A)
		i.swap = int(_just_pressed(JOY_BUTTON_RIGHT_SHOULDER)) - int(_just_pressed(JOY_BUTTON_LEFT_SHOULDER))
		i.leave = _just_pressed(JOY_BUTTON_BACK)
	intent = i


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
