class_name PaladinKit
extends ClassKit
## Yaguara (Paladino berserker): Golpe de Espadão + Bote da Onça + Fúria (docs/03-gameplay.md).
## Ataque: combo lento de 3 golpes em arco largo; o último atordoa.
## Especial: investida em linha que empurra e derruba.
## Fúria: enche ao apanhar, ao acertar e quando um aliado cai; dá dano, velocidade
## de ataque e, a partir de 50%, roubo de vida. Esvazia fora de combate.
## Ainda não: golpe carregado, Fera Desperta (supremo).

@export_group("Golpe de Espadão")
@export var swing_radius := 2.5
@export var swing_half_angle := 80.0
@export var finisher_mult := 1.5
@export var finisher_stun := 1.0
@export var finisher_knockback := 7.0

@export_group("Bote da Onça")
@export var pounce_speed := 16.0
@export var pounce_time := 0.38
@export var pounce_damage := 14.0
@export var pounce_knockback := 11.0
@export var pounce_stun := 0.9

@export_group("Fúria")
@export var fury_max := 100.0
@export var fury_per_damage_taken := 0.8 ## Por ponto de dano recebido
@export var fury_per_hit := 3.0 ## Por inimigo acertado
@export var fury_ally_downed := 35.0
@export var fury_decay := 5.0 ## Por segundo, fora de combate
@export var fury_decay_delay := 3.0
@export var fury_max_damage_bonus := 0.5
@export var fury_max_speed_bonus := 0.3
@export var fury_lifesteal := 0.12 ## A partir de 50% de Fúria

var fury := 0.0

var _since_combat := 99.0
var _pounce_left := 0.0
var _pounce_dir := Vector3.ZERO
var _pounced := {}


func fury_ratio() -> float:
	return fury / fury_max


func add_fury(amount: float) -> void:
	fury = clampf(fury + amount, 0.0, fury_max)
	_since_combat = 0.0


func damage_mult() -> float:
	return 1.0 + fury_max_damage_bonus * fury_ratio()


func attack_speed_mult() -> float:
	return 1.0 + fury_max_speed_bonus * fury_ratio()


func hit(amount: float) -> Hit:
	var h := super.hit(amount)
	if fury_ratio() >= 0.5:
		h.lifesteal = fury_lifesteal
	return h


func _tick_extra(delta: float, _intent: Intent) -> void:
	_since_combat += delta
	if _since_combat > fury_decay_delay:
		fury = maxf(0.0, fury - fury_decay * delta)
	if _pounce_left > 0.0:
		_pounce_left -= delta
		var h := hit(pounce_damage)
		h.knockback = pounce_knockback
		h.stun = pounce_stun
		for e in Combat.in_circle(Combat.enemies(cat.get_tree()), cat.global_position, 1.0):
			if _pounced.has(e):
				continue
			_pounced[e] = true
			# Empurra para o lado da investida, não só para trás.
			h.origin = e.global_position - (_pounce_dir * 2.0 + Combat.flat(e.global_position - cat.global_position)).normalized()
			e.take_hit(h)
			_on_hits(1, h.amount)


func _do_attack(step: int, intent: Intent) -> void:
	var dir := aim_dir(intent, 5.0)
	cat.face(dir)
	var finisher := step == combo_length - 1
	var h := hit(attack_damage * (finisher_mult if finisher else 1.0))
	h.knockback = finisher_knockback if finisher else 2.5
	h.stun = finisher_stun if finisher else 0.0
	var targets := Combat.in_arc(Combat.enemies(cat.get_tree()), cat.global_position, dir, swing_radius, swing_half_angle)
	Combat.apply(targets, h)
	Fx.arc(world(), cat.global_position, dir, swing_radius, swing_half_angle, Color(1.0, 0.75, 0.35, 0.8 if finisher else 0.6), 0.22)
	if finisher:
		cat.shake(0.25 if not targets.is_empty() else 0.1)
	_on_hits(targets.size(), h.amount)


func _do_special(intent: Intent) -> void:
	_pounce_dir = aim_dir(intent, 8.0)
	cat.face(_pounce_dir)
	_pounce_left = pounce_time
	_pounced.clear()
	Fx.line(world(), cat.global_position, _pounce_dir, pounce_speed * pounce_time, 1.6, Color(1.0, 0.7, 0.3, 0.45), 0.4)


func _on_hits(count: int, amount: float) -> void:
	if count > 0:
		add_fury(fury_per_hit * count)
		on_dealt_damage(amount * count)


func velocity_override() -> Variant:
	if _pounce_left > 0.0:
		return _pounce_dir * pounce_speed
	return null


func is_locked() -> bool:
	return _pounce_left > 0.0


func on_damaged(amount: float) -> void:
	add_fury(amount * fury_per_damage_taken)


func on_ally_downed(_ally: Cat) -> void:
	add_fury(fury_ally_downed)


func on_downed() -> void:
	super.on_downed()
	_pounce_left = 0.0


func hud_resource() -> Dictionary:
	return {"text": tr("HUD_FURY"), "ratio": fury_ratio(), "color": Color(1.0, 0.45, 0.2)}
