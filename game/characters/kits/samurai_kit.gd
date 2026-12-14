class_name SamuraiKit
extends ClassKit
## Kage (Samurai): Corte Rápido + Iaijutsu + Foco (docs/03-gameplay.md).
## Ataque: combo rápido em arco curto.
## Especial: segura para embainhar e solta para um corte em linha que atravessa e leva o Kage
## até o fim da linha. Soltar na janela perfeita = crítico massivo; errar = recarga maior.
## Foco: cada Perfeito seguido dá +dano (até 5); tomar dano ou errar zera.

@export_group("Corte Rápido")
@export var slash_radius := 1.9
@export var slash_half_angle := 55.0

@export_group("Iaijutsu")
## Segundos segurando até a janela perfeita abrir e fechar
@export var perfect_start := 0.55
@export var perfect_end := 0.75
## Segurar mais que isso solta sozinho
@export var max_hold := 1.4
@export var iai_length := 7.0
@export var iai_width := 1.4
@export var iai_damage := 18.0
@export var perfect_mult := 3.0
@export var miss_cooldown_mult := 1.6
@export var charge_move_mult := 0.25

@export_group("Foco")
@export var focus_max := 5
@export var focus_bonus := 0.1 ## Dano extra por acúmulo

var focus := 0
var charging := false
var charge_t := 0.0

var _slash_left := 0.0
var _slash_dir := Vector3.ZERO
var _ring: MeshInstance3D

const SLASH_TIME := 0.1


func in_perfect_window() -> bool:
	return charging and charge_t >= perfect_start and charge_t <= perfect_end


func damage_mult() -> float:
	return 1.0 + focus_bonus * focus


func _can_special(_intent: Intent) -> bool:
	return false # O Iaijutsu é tratado em _tick_extra (segurar e soltar)


func _tick_extra(delta: float, intent: Intent) -> void:
	if _slash_left > 0.0:
		_slash_left -= delta
		return
	if not charging:
		if intent.special and special_left <= 0.0:
			charging = true
			charge_t = 0.0
			_ring = Fx.telegraph(cat, Fx.sector_mesh(180.0, 0.85, 40), cat.global_position, 0.0, Vector3.ONE * 0.4, Color(0.8, 0.85, 1.0, 0.6))
		return
	charge_t += delta
	_attack_left = maxf(_attack_left, 0.1) # sem Corte Rápido enquanto embainha
	var d := aim_dir(intent, iai_length + 2.0)
	cat.face(d)
	_update_ring()
	if not intent.special_held or charge_t >= max_hold:
		_release(d)


func _update_ring() -> void:
	if _ring == null:
		return
	# O anel fecha em volta do Kage e fica dourado na janela perfeita.
	var k := clampf(charge_t / perfect_start, 0.0, 1.0)
	_ring.scale = Vector3.ONE * lerpf(2.4, 0.9, k)
	var mat := _ring.material_override as StandardMaterial3D
	mat.albedo_color = Color(1.0, 0.85, 0.3, 0.95) if in_perfect_window() else Color(0.8, 0.85, 1.0, 0.35 + 0.3 * k)


func _release(dir: Vector3) -> void:
	var perfect := in_perfect_window()
	charging = false
	_clear_ring()
	if perfect:
		focus = mini(focus + 1, focus_max)
		special_left = special_cooldown
	else:
		focus = 0
		special_left = special_cooldown * miss_cooldown_mult
	var h := hit(iai_damage * (perfect_mult if perfect else 1.0))
	h.crit = perfect
	h.knockback = 4.0
	h.origin = cat.global_position
	var targets := Combat.in_line(Combat.enemies(cat.get_tree()), cat.global_position, dir, iai_length, iai_width)
	Combat.apply(targets, h)
	var color := Color(1.0, 0.85, 0.3, 0.9) if perfect else Color(0.85, 0.9, 1.0, 0.6)
	Fx.line(world(), cat.global_position, dir, iai_length, iai_width * (1.2 if perfect else 0.7), color, 0.35)
	if perfect:
		cat.shake(0.3)
	_slash_dir = dir
	_slash_left = SLASH_TIME
	if not targets.is_empty():
		on_dealt_damage(h.amount * targets.size())


func _do_attack(_step: int, intent: Intent) -> void:
	var dir := aim_dir(intent, 4.0)
	cat.face(dir)
	var h := hit(attack_damage)
	h.knockback = 1.5
	var targets := Combat.in_arc(Combat.enemies(cat.get_tree()), cat.global_position, dir, slash_radius, slash_half_angle)
	Combat.apply(targets, h)
	Fx.arc(world(), cat.global_position, dir, slash_radius, slash_half_angle, Color(0.85, 0.9, 1.0, 0.7), 0.12)
	if not targets.is_empty():
		on_dealt_damage(h.amount)


func velocity_override() -> Variant:
	if _slash_left > 0.0:
		# Atravessa a linha inteira no tempo do corte (para antes se houver parede).
		return _slash_dir * (iai_length / SLASH_TIME)
	return null


func is_locked() -> bool:
	return _slash_left > 0.0


func move_mult() -> float:
	return charge_move_mult if charging else super.move_mult()


func on_damaged(_amount: float) -> void:
	focus = 0


func on_dash() -> void:
	if charging:
		charging = false
		_clear_ring()


func on_downed() -> void:
	super.on_downed()
	on_dash()
	_slash_left = 0.0


func _clear_ring() -> void:
	if is_instance_valid(_ring):
		_ring.queue_free()
	_ring = null


func hud_resource() -> Dictionary:
	return {"text": tr("HUD_FOCUS"), "ratio": float(focus) / focus_max, "color": Color(0.95, 0.85, 0.4)}
