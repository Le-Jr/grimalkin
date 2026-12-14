extends SceneTree
## Teste do combate da Fase 1 (habilidades, Apagados, caído/reviver, ondas, IA). Rodar:
##   godot --headless --path . --script res://tests/combat_test.gd

## Controller de teste: o gato faz exatamente o que `next` mandar.
class Puppet extends CatController:
	var next := Intent.new()

	func update(_cat: Cat, _delta: float) -> void:
		intent = next


var _failures := 0
var main: Node3D
var party: Party
var waves: WaveDirector
var lumi: Cat
var potira: Cat
var yaguara: Cat
var kage: Cat


func _initialize() -> void:
	_run.call_deferred()


func _check(cond: bool, msg: String) -> void:
	if cond:
		print("  ok   ", msg)
	else:
		_failures += 1
		push_error("FALHOU " + msg)


func _frames(n: int) -> void:
	for i in n:
		await physics_frame


func _seconds(s: float) -> void:
	await _frames(roundi(s * Engine.physics_ticks_per_second))


func _puppet(cat: Cat) -> Puppet:
	var p := Puppet.new()
	cat.set_controller(p)
	return p


## Limpa a sala e põe os gatos parados, longe uns dos outros.
func _reset() -> void:
	waves.clear_enemies()
	for n in main.get_children():
		if n is AreaEffect or n is Projectile:
			n.queue_free()
	var spots := [Vector3(-10, 0, 10), Vector3(-4, 0, 10), Vector3(4, 0, 10), Vector3(10, 0, 10)]
	for i in party.cats.size():
		var c := party.cats[i]
		_puppet(c)
		c.revive(1.0)
		c.hp = c.data.max_hp
		c.kit.special_left = 0.0
		c._iframes_left = 0.0
		c.global_position = spots[i]
		c.velocity = Vector3.ZERO
	await _frames(3)


func _enemy(data_path: String, at: Vector3) -> Enemy:
	var e := waves.spawn(load(data_path), at)
	e.global_position = at
	await _frames(1)
	e.global_position = at
	e._set_state(Enemy.State.CHASE)
	e._visual.scale = Vector3.ONE
	return e


func _intent(attack := false, special := false, held := false, aim := Vector2.ZERO) -> Intent:
	var i := Intent.new()
	i.attack = attack
	i.special = special
	i.special_held = held
	i.aim = aim
	return i


func _run() -> void:
	main = load("res://game/main.tscn").instantiate()
	root.add_child(main)
	waves = main.waves
	waves.autostart = false
	party = main.party
	await _frames(5)
	lumi = party.cats[0]
	potira = party.cats[1]
	yaguara = party.cats[2]
	kage = party.cats[3]

	await _test_mage()
	await _test_healer()
	await _test_paladin()
	await _test_samurai()
	await _test_enemies()
	await _test_downed()
	await _test_waves_and_ai()

	print("FALHAS: %d" % _failures)
	quit(1 if _failures > 0 else 0)


func _test_mage() -> void:
	print("Lumi (Mago)")
	await _reset()
	var e := await _enemy("res://game/enemies/data/andarilho.tres", lumi.global_position + Vector3(0, 0, -6))
	e.data = e.data.duplicate()
	e.data.move_speed = 0.0
	var p := lumi.controller as Puppet
	p.next = _intent(true, false, false, Vector2(0, -1))
	await _seconds(0.5)
	p.next = Intent.new()
	await _seconds(0.3)
	_check(e.hp < e.data.max_hp * e.hp_mult, "Faísca Estelar acerta o inimigo à frente (%.0f de vida)" % e.hp)
	var kit := lumi.kit as MageKit
	_check(kit.next_potion == MageKit.Potion.ACID, "primeira poção é Ácida")
	kit.next_potion = MageKit.Potion.FROST
	var i := _intent(false, true)
	i.has_target_point = true
	i.target_point = e.global_position
	p.next = i
	await _frames(1)
	p.next = Intent.new()
	_check(kit.special_left > 0.0 and kit.next_potion == MageKit.Potion.SMOKE, "Poção Arremessada entra em recarga e alterna o tipo")
	await _seconds(0.8)
	_check(e.is_slowed(), "Poção Gélida deixa o inimigo lento")


func _test_healer() -> void:
	print("Potira (Curandeira)")
	await _reset()
	var p := potira.controller as Puppet
	var e := await _enemy("res://game/enemies/data/andarilho.tres", potira.global_position + Vector3(0, 0, -1.2))
	p.next = _intent(true, false, false, Vector2(0, -1))
	await _frames(2)
	p.next = Intent.new()
	_check(e.has_seed(), "Tapinha de Pata planta Semente")
	_check(e.hp > e.data.max_hp * e.hp_mult - 10.0, "Tapinha dá dano mínimo")
	lumi.global_position = e.global_position + Vector3(1.5, 0, 0)
	lumi.hp = 20.0
	e.take_hit(Hit.make(999.0, null))
	await _frames(2)
	_check(lumi.hp > 20.0, "inimigo com Semente cura ao morrer (Lumi %.0f)" % lumi.hp)
	lumi.hp = 20.0
	lumi.global_position = potira.global_position + Vector3(1, 0, 0)
	p.next = _intent(false, true)
	await _frames(1)
	p.next = Intent.new()
	await _seconds(1.2)
	_check(lumi.hp > 24.0, "Chuva de Orvalho cura quem está na área (Lumi %.0f)" % lumi.hp)


func _test_paladin() -> void:
	print("Yaguara (Paladino)")
	await _reset()
	var p := yaguara.controller as Puppet
	var e := await _enemy("res://game/enemies/data/andarilho.tres", yaguara.global_position + Vector3(0, 0, -1.6))
	e.hp = 999.0
	p.next = _intent(true, false, false, Vector2(0, -1))
	var stunned := false
	for f in 150:
		await physics_frame
		e.global_position = yaguara.global_position + Vector3(0, 0, -1.6)
		if e.is_stunned():
			stunned = true
			break
	p.next = Intent.new()
	_check(stunned, "terceiro Golpe de Espadão atordoa")
	var kit := yaguara.kit as PaladinKit
	_check(kit.fury > 0.0, "acertar enche a Fúria (%.0f)" % kit.fury)
	var before := kit.fury
	yaguara.take_hit(Hit.make(20.0, null))
	_check(kit.fury > before, "apanhar enche a Fúria")
	kit.fury = kit.fury_max
	_check(is_equal_approx(kit.damage_mult(), 1.5), "Fúria cheia dá +50% de dano")
	await _reset()
	p = yaguara.controller as Puppet
	var start := yaguara.global_position
	p.next = _intent(false, true, false, Vector2(1, 0))
	await _frames(1)
	p.next = Intent.new()
	await _seconds(0.5)
	_check(yaguara.global_position.x - start.x > 4.0, "Bote da Onça avança (%.1f m)" % (yaguara.global_position.x - start.x))


func _test_samurai() -> void:
	print("Kage (Samurai)")
	await _reset()
	var p := kage.controller as Puppet
	var kit := kage.kit as SamuraiKit
	var e := await _enemy("res://game/enemies/data/andarilho.tres", kage.global_position + Vector3(0, 0, -4))
	e.hp = 999.0
	e.data = e.data.duplicate()
	e.data.move_speed = 0.0
	# Perfeito: solta no meio da janela.
	p.next = _intent(false, true, true, Vector2(0, -1))
	await _frames(1)
	p.next = _intent(false, false, true, Vector2(0, -1))
	_check(kit.charging, "segurar o especial embainha")
	while kit.charge_t < (kit.perfect_start + kit.perfect_end) * 0.5:
		await physics_frame
	p.next = Intent.new()
	await _frames(2)
	var perfect_dmg := 999.0 - e.hp
	_check(perfect_dmg >= kit.iai_damage * kit.perfect_mult * 0.99, "Iaijutsu perfeito dá dano massivo (%.0f)" % perfect_dmg)
	_check(kit.focus == 1, "Perfeito acumula Foco")
	var perfect_cd := kit.special_left
	await _reset()
	kit.special_left = 0.0
	p = kage.controller as Puppet
	e = await _enemy("res://game/enemies/data/andarilho.tres", kage.global_position + Vector3(0, 0, -4))
	e.hp = 999.0
	p.next = _intent(false, true, true, Vector2(0, -1))
	await _frames(3)
	p.next = Intent.new()
	await _frames(2)
	_check(999.0 - e.hp < perfect_dmg * 0.5, "Iaijutsu fora da janela dá dano normal")
	_check(kit.special_left > perfect_cd and kit.focus == 0, "errar o tempo aumenta a recarga e zera o Foco")


func _test_enemies() -> void:
	print("Apagados")
	await _reset()
	var e := await _enemy("res://game/enemies/data/andarilho.tres", lumi.global_position + Vector3(0, 0, -3))
	await _seconds(2.5)
	_check(lumi.hp < lumi.data.max_hp, "Andarilho alcança e bate depois do aviso (Lumi %.0f)" % lumi.hp)
	waves.clear_enemies()

	await _reset()
	var r := await _enemy("res://game/enemies/data/corredor.tres", kage.global_position + Vector3(6, 0, 0))
	var saw_windup := false
	for f in 150:
		await physics_frame
		saw_windup = saw_windup or r.state == Enemy.State.WINDUP
		if kage.hp < kage.data.max_hp:
			break
	_check(saw_windup and kage.hp < kage.data.max_hp, "Corredor avisa e acerta a investida")
	waves.clear_enemies()

	await _reset()
	var b := await _enemy("res://game/enemies/data/inchado.tres", yaguara.global_position + Vector3(1.5, 0, 0))
	var other := await _enemy("res://game/enemies/data/andarilho.tres", yaguara.global_position + Vector3(2.5, 0, 0.8))
	b.take_hit(Hit.make(999.0, null))
	await _frames(2)
	_check(yaguara.hp < yaguara.data.max_hp, "Inchado explode ao morrer e fere os gatos")
	_check(other.hp < other.data.max_hp * other.hp_mult, "explosão também fere outros inimigos")
	var puddles := main.get_children().filter(func(n: Node) -> bool: return n is AreaEffect)
	_check(puddles.size() == 1, "deixa poça de corrupção")

	await _reset()
	e = await _enemy("res://game/enemies/data/andarilho.tres", lumi.global_position + Vector3(0, 0, -1.2))
	e._start_windup()
	(lumi.controller as Puppet).next = Intent.new()
	await _seconds(e.data.windup * 0.8)
	var dash := Intent.new()
	dash.dash = true
	dash.move = Vector2(1, 0)
	(lumi.controller as Puppet).next = dash
	await _frames(1)
	(lumi.controller as Puppet).next = Intent.new()
	await _seconds(0.3)
	_check(is_equal_approx(lumi.hp, lumi.data.max_hp), "esquiva no fim do aviso evita o golpe")


func _test_downed() -> void:
	print("Caído e reviver")
	await _reset()
	lumi.take_hit(Hit.make(999.0, null))
	_check(lumi.is_downed(), "gato com vida zerada fica caído")
	_check(not lumi.can_be_hit(), "caído não toma mais golpes")
	_check((yaguara.kit as PaladinKit).fury >= 35.0, "aliado caído enche a Fúria da Yaguara")
	potira.global_position = lumi.global_position + Vector3(1, 0, 0)
	var i := Intent.new()
	i.interact = true
	(potira.controller as Puppet).next = i
	await _seconds(Cat.REVIVE_TIME / 2.0 + 0.2)
	_check(not lumi.is_downed(), "Potira revive em metade do tempo")
	_check(is_equal_approx(lumi.hp, lumi.data.max_hp * Cat.REVIVE_HP), "revivido volta com 40% de vida")
	(potira.controller as Puppet).next = Intent.new()


func _test_waves_and_ai() -> void:
	print("Ondas e IA")
	await _reset()
	var wiped := [false]
	waves.team_wiped.connect(func() -> void: wiped[0] = true)
	for c in party.cats:
		c.take_hit(Hit.make(999.0, null))
	await _frames(2)
	_check(wiped[0], "time inteiro caído é detectado")
	await _seconds(WaveDirector.WIPE_DELAY + 0.2)
	_check(party.cats.all(func(c: Cat) -> bool: return not c.is_downed()), "depois do time cair, todos voltam de pé")

	# IA de verdade nos quatro gatos (o líder humano fica parado).
	await _reset()
	for c in party.cats:
		c.set_controller(AIController.new(party))
	party.humans[0].cat.set_controller(party.humans[0])
	party.humans[0].cat.global_position = Vector3(0, 0, 6)
	var cleared := [false]
	waves.wave_cleared.connect(func(_n: int) -> void: cleared[0] = true)
	waves.start_wave(1)
	_check(WaveDirector.composition(1).size() == 4, "onda 1 tem 4 Andarilhos")
	var t := 0.0
	while not cleared[0] and t < 45.0:
		await _seconds(0.5)
		t += 0.5
	_check(cleared[0], "IA vence a onda 1 sozinha (%.0f s)" % t)
	var comp := WaveDirector.composition(4)
	var kinds := {}
	for d in comp:
		kinds[d.id] = true
	_check(kinds.size() == 3, "onda 4 mistura os três Apagados")
