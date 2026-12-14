class_name ClassKit
extends Resource
## Habilidades de uma classe (ataque + especial). Os valores de balanceamento ficam
## no .tres; cada gato usa uma cópia (`duplicate()`) com o próprio estado.
## O gato chama `tick()` todo frame de física com a Intent do controller.

@export_group("Ataque")
@export var attack_damage := 10.0
## Segundos entre ataques do combo
@export var attack_interval := 0.35
## Golpes no combo antes de recomeçar
@export var combo_length := 3
## Se parar de atacar por este tempo, o combo recomeça
@export var combo_reset := 0.8
## Velocidade de movimento enquanto ataca (fração)
@export var attack_move_mult := 0.5

@export_group("Especial")
@export var special_cooldown := 6.0

var cat: Cat
var special_left := 0.0 ## Recarga restante do especial

var _attack_left := 0.0
var _combo := 0
var _since_attack := 99.0
var _busy_left := 0.0 ## Tempo de golpe em andamento (reduz a velocidade)


func setup(p_cat: Cat) -> void:
	cat = p_cat


func tick(delta: float, intent: Intent) -> void:
	special_left = maxf(0.0, special_left - delta)
	_attack_left = maxf(0.0, _attack_left - delta)
	_busy_left = maxf(0.0, _busy_left - delta)
	_since_attack += delta
	if _since_attack > combo_reset:
		_combo = 0
	_tick_extra(delta, intent)
	if is_locked():
		return
	if intent.special and special_left <= 0.0 and _can_special(intent):
		special_left = special_cooldown
		_do_special(intent)
	elif intent.attack and _attack_left <= 0.0:
		_attack_left = attack_interval / attack_speed_mult()
		_busy_left = _attack_left * 0.8
		_since_attack = 0.0
		_do_attack(_combo, intent)
		_combo = (_combo + 1) % maxi(combo_length, 1)


## Direção de mira: Intent.aim, senão a direção em que o gato está virado; com ajuda de mira.
func aim_dir(intent: Intent, assist_range := 10.0) -> Vector3:
	var d := Vector3(intent.aim.x, 0.0, intent.aim.y)
	if d.length_squared() < 0.01:
		d = cat.facing
	return Combat.assist(cat.get_tree(), cat.global_position, d.normalized(), assist_range)


## Ponto mirado no chão, limitado a `max_range`.
func aim_point(intent: Intent, default_range: float, max_range: float) -> Vector3:
	if intent.has_target_point:
		var to := Combat.flat(intent.target_point - cat.global_position).limit_length(max_range)
		return cat.global_position + to
	return cat.global_position + aim_dir(intent, max_range) * default_range


func world() -> Node:
	return cat.get_parent()


## Multiplicador de dano de saída (Fúria, Foco...).
func damage_mult() -> float:
	return 1.0


func attack_speed_mult() -> float:
	return 1.0


## Velocidade de movimento enquanto o kit age.
func move_mult() -> float:
	return attack_move_mult if _busy_left > 0.0 else 1.0


## Kit controla a velocidade do gato (investida, corte em linha). null = não controla.
func velocity_override() -> Variant:
	return null


## Ação em andamento que não pode ser cancelada pela esquiva.
func is_locked() -> bool:
	return false


func hit(amount: float) -> Hit:
	return Hit.make(amount * damage_mult(), cat)


## Para a HUD: texto curto (chave já traduzida) e fração 0..1 de um recurso da classe. Vazio = nada.
func hud_resource() -> Dictionary:
	return {}


# --- Ganchos de eventos ---

func on_damaged(_amount: float) -> void:
	pass


func on_dealt_damage(_amount: float) -> void:
	pass


func on_ally_downed(_ally: Cat) -> void:
	pass


func on_downed() -> void:
	_busy_left = 0.0


## A esquiva cancela o que estiver sendo preparado.
func on_dash() -> void:
	pass


# --- Para as subclasses ---

func _tick_extra(_delta: float, _intent: Intent) -> void:
	pass


func _can_special(_intent: Intent) -> bool:
	return true


func _do_attack(_step: int, _intent: Intent) -> void:
	pass


func _do_special(_intent: Intent) -> void:
	pass
