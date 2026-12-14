class_name AIController
extends CatController
## IA companheira do protótipo. Prioridades, nesta ordem:
## 1. reviver aliado caído (a Curandeira vai primeiro; os outros só se não houver inimigo perto);
## 2. esquivar de um aviso de ataque em cima dela;
## 3. lutar no alcance da própria classe e usar o especial quando vale a pena;
## 4. seguir o líder em formação.
## Primeiro passo rumo à Utility AI de docs/03-gameplay.md e docs/07-tecnico.md.

const FORMATION_RADIUS := 2.4
const ARRIVE_DISTANCE := 0.5
const SLOW_RADIUS := 1.5
const CATCH_UP_DISTANCE := 9.0
## Distância do líder em que a IA entra em combate (não corre atrás de inimigos pela sala toda)
const ENGAGE_RADIUS := 11.0
const DODGE_CHANCE := 0.5
## Chance de soltar o Iaijutsu na janela perfeita (dificuldade, docs/03-gameplay.md)
const PERFECT_CHANCE := 0.6

var party: Party

var _dodge_roll := {} # inimigo -> já decidiu esquivar deste aviso
var _iai_goal := 0.0 # tempo de segurar decidido no início do Iaijutsu
var _special_wait := 0.0 # pausa aleatória antes de reusar o especial


func _init(p_party: Party) -> void:
	party = p_party


func update(cat: Cat, delta: float) -> void:
	var i := Intent.new()
	intent = i
	if cat.is_downed():
		return
	_special_wait = maxf(0.0, _special_wait - delta)
	var leader := party.get_leader()
	var anchor := leader if leader != null and not leader.is_downed() else cat

	var downed_ally := _downed_ally_to_help(cat)
	if downed_ally:
		_go_to(cat, i, downed_ally.global_position, 0.8)
		if Combat.flat_dist(cat.global_position, downed_ally.global_position) <= Cat.REVIVE_RADIUS * 0.8:
			i.move = Vector2.ZERO
			i.interact = true
		return

	var target := _pick_target(cat, anchor)
	if target and _should_dodge(cat, i):
		return
	if target:
		_fight(cat, i, target)
	elif leader != null and leader != cat:
		_go_to(cat, i, leader.global_position + _slot_offset(cat), ARRIVE_DISTANCE)
		i.dash = Combat.flat_dist(cat.global_position, leader.global_position) > CATCH_UP_DISTANCE


# --- Decisões ---

func _downed_ally_to_help(cat: Cat) -> Cat:
	var downed := party.cats.filter(func(c: Cat) -> bool: return c != cat and c.is_downed())
	if downed.is_empty():
		return null
	var ally: Cat = Combat.nearest(cat.global_position, downed)
	if cat.kit is HealerKit:
		return ally
	# Os outros só vão se não houver inimigo encostado no caído nem neles.
	var threats := Combat.in_circle(Combat.enemies(cat.get_tree()), ally.global_position, 3.0)
	return ally if threats.is_empty() else null


func _pick_target(cat: Cat, anchor: Cat) -> Enemy:
	var best: Enemy = null
	var best_d := INF
	for e in Combat.enemies(cat.get_tree()):
		if e.state == Enemy.State.SPAWN:
			continue
		if Combat.flat_dist(e.global_position, anchor.global_position) > ENGAGE_RADIUS:
			continue
		var d := Combat.flat_dist(e.global_position, cat.global_position)
		if d < best_d:
			best_d = d
			best = e
	return best


func _should_dodge(cat: Cat, i: Intent) -> bool:
	for e in Combat.enemies(cat.get_tree()):
		if e.state != Enemy.State.WINDUP or e.target != cat:
			_dodge_roll.erase(e)
			continue
		if Combat.flat_dist(e.global_position, cat.global_position) > e.data.attack_range + 1.0:
			continue
		if not _dodge_roll.has(e):
			_dodge_roll[e] = randf() < DODGE_CHANCE
		# Espera o fim do aviso para os i-frames cobrirem o golpe.
		if _dodge_roll[e] and e.windup_progress() >= 0.55:
			var away := Combat.flat(cat.global_position - e.global_position).normalized()
			i.move = Vector2(away.x, away.z)
			i.dash = true
			_dodge_roll[e] = false
			return true
	return false


## Luta conforme a classe: distância preferida, ataque no alcance, especial quando compensa.
func _fight(cat: Cat, i: Intent, target: Enemy) -> void:
	var to := Combat.flat(target.global_position - cat.global_position)
	var dist := to.length()
	var dir := to / maxf(dist, 0.001)
	i.aim = Vector2(dir.x, dir.z)
	i.has_target_point = true
	i.target_point = target.global_position

	var kit := cat.kit
	var keep := 1.5 # distância preferida
	var reach := 1.8 # alcance do ataque
	if kit is MageKit:
		keep = 7.0
		reach = (kit as MageKit).bolt_range * 0.85
	elif kit is HealerKit:
		keep = 4.5
		reach = (kit as HealerKit).swipe_radius + 0.3
	elif kit is PaladinKit:
		keep = 1.6
		reach = (kit as PaladinKit).swing_radius + 0.2
	elif kit is SamuraiKit:
		keep = 1.4
		reach = (kit as SamuraiKit).slash_radius + 0.2

	_special(cat, i, target, dist)

	# Mantém distância: aproxima, recua ou circula.
	if dist > keep + 0.5:
		i.move = Vector2(dir.x, dir.z)
	elif dist < keep - 1.0:
		i.move = -Vector2(dir.x, dir.z)
	if kit is HealerKit:
		# A Curandeira só bate se o inimigo chegar perto; senão fica com o grupo.
		var weakest := _weakest_ally(cat)
		if weakest and weakest != cat and Combat.flat_dist(cat.global_position, weakest.global_position) > 4.0:
			_go_to(cat, i, weakest.global_position, 2.5)
	i.attack = dist <= reach


func _special(cat: Cat, i: Intent, target: Enemy, dist: float) -> void:
	var kit := cat.kit
	if kit is SamuraiKit:
		var sk := kit as SamuraiKit
		if sk.charging:
			# Decide no início quanto segurar: no meio da janela perfeita, ou fora dela.
			i.special_held = sk.charge_t < _iai_goal
			return
		if sk.special_left <= 0.0 and _special_wait <= 0.0 and dist <= sk.iai_length * 0.8:
			i.special = true
			i.special_held = true
			_iai_goal = lerpf(sk.perfect_start, sk.perfect_end, 0.5) if randf() < PERFECT_CHANCE else sk.perfect_start * randf_range(0.3, 0.8)
			_special_wait = randf_range(0.5, 2.0)
		return
	if kit.special_left > 0.0 or _special_wait > 0.0:
		return
	var use := false
	if kit is MageKit:
		var near_target := Combat.in_circle(Combat.enemies(cat.get_tree()), target.global_position, (kit as MageKit).potion_radius)
		use = dist <= (kit as MageKit).potion_range and near_target.size() >= 2
	elif kit is HealerKit:
		var hurt := party.cats.filter(func(c: Cat) -> bool: return not c.is_downed() and c.hp_ratio() < 0.65)
		if not hurt.is_empty():
			var who: Cat = Combat.nearest(cat.global_position, hurt)
			if Combat.flat_dist(cat.global_position, who.global_position) <= (kit as HealerKit).dew_range:
				use = true
				i.target_point = who.global_position
	elif kit is PaladinKit:
		use = dist >= 2.5 and dist <= 6.0
	if use:
		i.special = true
		_special_wait = randf_range(0.3, 1.5)


func _weakest_ally(cat: Cat) -> Cat:
	var best: Cat = null
	for c in party.cats:
		if c.is_downed():
			continue
		if best == null or c.hp_ratio() < best.hp_ratio():
			best = c
	return best if best and best.hp_ratio() < 0.9 else cat


func _go_to(cat: Cat, i: Intent, target: Vector3, arrive: float) -> void:
	var to := Combat.flat(target - cat.global_position)
	var dist := to.length()
	if dist > arrive:
		var strength := clampf((dist - arrive) / SLOW_RADIUS, 0.2, 1.0)
		i.move = Vector2(to.x, to.z).normalized() * strength
	else:
		i.move = Vector2.ZERO


func _slot_offset(cat: Cat) -> Vector3:
	# Cada gato tem um lugar fixo em volta do líder, para não se empilharem.
	var angle := TAU * float(party.cats.find(cat)) / float(maxi(party.cats.size(), 1)) + PI / 4.0
	return Vector3(cos(angle), 0.0, sin(angle)) * FORMATION_RADIUS
