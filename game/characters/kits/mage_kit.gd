class_name MageKit
extends ClassKit
## Lumi (Mago): Faísca Estelar + Poção Arremessada (docs/03-gameplay.md).
## Ataque: projéteis; o último do combo se divide em três.
## Especial: frasco em parábola que deixa uma área. Os tipos se alternam: Ácida → Gélida → Fumaça.

enum Potion { ACID, FROST, SMOKE }

const POTION_KEYS := ["POTION_ACID", "POTION_FROST", "POTION_SMOKE"]
const POTION_COLORS := [Color(0.55, 1.0, 0.25, 0.4), Color(0.45, 0.8, 1.0, 0.4), Color(0.7, 0.68, 0.75, 0.5)]

@export_group("Faísca Estelar")
@export var bolt_speed := 22.0
@export var bolt_range := 13.0
@export var split_count := 3
@export var split_angle := 14.0

@export_group("Poção")
@export var potion_range := 10.0
@export var potion_default_range := 7.0
@export var potion_radius := 2.6
@export var potion_duration := 4.0
@export var potion_impact_damage := 8.0
@export var acid_dps := 8.0
@export var frost_slow_mult := 0.4
@export var smoke_seconds := 2.0

var next_potion := Potion.ACID


func _do_attack(step: int, intent: Intent) -> void:
	var dir := aim_dir(intent, bolt_range)
	var from := cat.global_position + Vector3(0, 1.0, 0) + dir * 0.5
	if step == combo_length - 1:
		for i in split_count:
			var a := deg_to_rad(split_angle * (i - (split_count - 1) * 0.5))
			_bolt(from, dir.rotated(Vector3.UP, a), 0.7)
	else:
		_bolt(from, dir, 1.0)


func _bolt(from: Vector3, dir: Vector3, mult: float) -> void:
	var p := Projectile.create(Color(0.75, 0.7, 1.0), 0.18 if mult < 1.0 else 0.24)
	p.direction = dir
	p.speed = bolt_speed
	p.max_range = bolt_range
	p.hit = hit(attack_damage * mult)
	p.on_hit = func(_t: Node3D) -> void: on_dealt_damage(attack_damage * mult)
	p.launch(world(), from)


func _do_special(intent: Intent) -> void:
	var potion := next_potion
	next_potion = ((next_potion + 1) % Potion.size()) as Potion
	var target := aim_point(intent, potion_default_range, potion_range)
	var p := Projectile.create(POTION_COLORS[potion], 0.2)
	p.lob = true
	p.target_point = target
	p.flight_time = 0.25 + 0.04 * Combat.flat_dist(cat.global_position, target)
	p.on_land = func(at: Vector3) -> void: _potion_land(potion, at)
	p.launch(world(), cat.global_position + Vector3(0, 1.2, 0))


func _potion_land(potion: Potion, at: Vector3) -> void:
	if not is_instance_valid(cat):
		return
	var color: Color = POTION_COLORS[potion]
	Fx.ring(world(), at, potion_radius, Color(color, 0.9), 0.35)
	var impact := hit(potion_impact_damage)
	impact.origin = at
	impact.knockback = 3.0
	Combat.apply(Combat.in_circle(Combat.enemies(cat.get_tree()), at, potion_radius), impact)
	var area := AreaEffect.spawn(world(), at, potion_radius, potion_duration, color)
	var mult := damage_mult()
	match potion:
		Potion.ACID:
			area.interval = 0.5
			area.on_tick = func(a: AreaEffect) -> void:
				for e in a.enemies_inside():
					var h := Hit.make(acid_dps * area.interval * mult, null)
					h.origin = e.global_position
					e.take_hit(h)
		Potion.FROST:
			area.interval = 0.2
			area.on_tick = func(a: AreaEffect) -> void:
				for e in a.enemies_inside():
					e.apply_slow(0.5, frost_slow_mult)
		Potion.SMOKE:
			area.interval = 0.2
			area.on_tick = func(a: AreaEffect) -> void:
				for e in a.enemies_inside():
					e.apply_smoke(smoke_seconds)


func hud_resource() -> Dictionary:
	return {"text": tr(POTION_KEYS[next_potion]), "color": Color(POTION_COLORS[next_potion], 1.0)}
