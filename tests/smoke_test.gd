extends SceneTree
## Teste de fumaça do protótipo. Rodar:
##   godot --headless --path . --script res://tests/smoke_test.gd

var _failures := 0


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


func _run() -> void:
	var main: Node3D = load("res://game/main.tscn").instantiate()
	root.add_child(main)
	await _frames(10)

	var party: Party = main.party
	_check(party.cats.size() == 4, "quatro gatos no grupo")
	_check(party.humans.size() == 1 and party.cats[0].is_human(), "J1 (teclado) controla Lumi")
	_check(party.cats.slice(1).all(func(c: Cat) -> bool: return c.controller is AIController), "os outros três são IA")
	_check(party.cats.all(func(c: Cat) -> bool: return c.is_on_floor()), "todos no chão")

	# Troca de gato no solo
	var p1 := party.humans[0]
	_check(party.swap(p1, 1), "troca para o próximo gato")
	_check(p1.cat == party.cats[1] and party.cats[0].controller is AIController, "Potira com J1, Lumi volta para a IA")
	party.swap(p1, -1)
	_check(p1.cat == party.cats[0], "troca de volta para Lumi")

	# IA segue o líder
	var leader := p1.cat
	leader.global_position = Vector3(8, 0, -10)
	await _frames(180)
	var max_dist := 0.0
	for c in party.cats:
		max_dist = maxf(max_dist, c.global_position.distance_to(leader.global_position))
	_check(max_dist < 4.0, "IA alcançou o líder (maior distância %.2f m)" % max_dist)

	# Esquiva: deslocamento e i-frames
	var ai := party.cats[3]
	ai.set_controller(CatController.new())
	await _frames(2)
	var start := ai.global_position
	ai.facing = Vector3.RIGHT
	ai._start_dash(Vector3.ZERO)
	_check(ai.is_invulnerable(), "esquiva dá i-frames")
	await _frames(20)
	_check(ai.global_position.x - start.x > 2.0, "esquiva desloca o gato (%.2f m)" % (ai.global_position.x - start.x))

	# Jogador de controle sai: a IA assume
	var p2 := PlayerController.new(2, 0)
	party.assign_human(p2, party.cats[2])
	_check(party.cats[2].is_human() and party.humans.size() == 2, "J2 entra com Yaguara")
	party.remove_human(p2)
	_check(party.cats[2].controller is AIController, "J2 sai e a IA assume Yaguara")

	# Tradução
	TranslationServer.set_locale("pt_BR")
	_check(tr("ROLE_HEALER") == "Curandeira", "texto PT-BR")
	TranslationServer.set_locale("en")
	_check(tr("ROLE_HEALER") == "Healer", "texto EN")

	print("FALHAS: %d" % _failures)
	quit(1 if _failures > 0 else 0)
