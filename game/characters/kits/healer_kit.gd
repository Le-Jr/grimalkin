class_name HealerKit
extends ClassKit
## Potira (Curandeira): Tapinha de Pata + Chuva de Orvalho (docs/03-gameplay.md).
## Ataque: tapa curto de dano mínimo que planta uma Semente; inimigo com Semente
## solta uma cura em área ao morrer. Especial: área de cura contínua.

@export_group("Tapinha de Pata")
@export var swipe_radius := 1.7
@export var swipe_half_angle := 65.0
@export var seed_heal := 8.0

@export_group("Chuva de Orvalho")
@export var dew_range := 8.0
@export var dew_radius := 3.2
@export var dew_duration := 5.0
@export var dew_hps := 7.0 ## Cura por segundo para cada gato dentro


func _do_attack(_step: int, intent: Intent) -> void:
	var dir := aim_dir(intent, 4.0)
	cat.face(dir)
	var h := hit(attack_damage)
	h.seed_heal = seed_heal
	h.knockback = 1.5
	var targets := Combat.in_arc(Combat.enemies(cat.get_tree()), cat.global_position, dir, swipe_radius, swipe_half_angle)
	Combat.apply(targets, h)
	Fx.arc(world(), cat.global_position, dir, swipe_radius, swipe_half_angle, Color(0.6, 1.0, 0.5, 0.7))
	if not targets.is_empty():
		on_dealt_damage(h.amount)


func _do_special(intent: Intent) -> void:
	# Sem ponto mirado, a chuva cai em volta dela mesma.
	var at := cat.global_position
	if intent.has_target_point:
		at = aim_point(intent, 0.0, dew_range)
	var area := AreaEffect.spawn(world(), at, dew_radius, dew_duration, Fx.C_HEAL)
	area.interval = 0.5
	var amount := dew_hps * area.interval
	area.on_tick = func(a: AreaEffect) -> void:
		for c in a.cats_inside():
			c.heal(amount)
