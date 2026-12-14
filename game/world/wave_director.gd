class_name WaveDirector
extends Node
## Ondas de Apagados na arena do protótipo. Cada onda cresce; terminou, pausa e vem a próxima.
## Time inteiro caído: recomeça da onda 1 com todos de pé (o sistema de Vidas é da Fase 2).

signal wave_started(number: int)
signal wave_cleared(number: int)
signal team_wiped

const WALKER := preload("res://game/enemies/data/andarilho.tres")
const RUNNER := preload("res://game/enemies/data/corredor.tres")
const BLOATED := preload("res://game/enemies/data/inchado.tres")

## Pontos de entrada nas bordas da arena (dentro das paredes).
const SPAWN_POINTS: Array[Vector3] = [
	Vector3(-12, 0, -12), Vector3(0, 0, -13), Vector3(12, 0, -12),
	Vector3(-13, 0, 0), Vector3(13, 0, 0),
	Vector3(-12, 0, 12), Vector3(0, 0, 13), Vector3(12, 0, 12),
]
const FIRST_DELAY := 3.0
const BREAK_TIME := 4.0
const SPAWN_GAP := 0.3
const WIPE_DELAY := 2.5
## Proposta (docs/03-gameplay.md): a IA conta como 0,7 jogador; base = 1 humano + 3 IA.
const AI_WEIGHT := 0.7
const BASELINE_PLAYERS := 1.0 + 3.0 * AI_WEIGHT

var party: Party
var world: Node3D
var autostart := true
var wave := 0
var alive: Array[Enemy] = []

var _queue: Array[EnemyData] = []
var _spawn_left := 0.0
var _break_left := FIRST_DELAY
var _wipe_left := -1.0
var _cleared := false


func _physics_process(delta: float) -> void:
	if party and _wipe_left < 0.0 and not party.cats.is_empty() and party.cats.all(func(c: Cat) -> bool: return c.is_downed()):
		_wipe_left = WIPE_DELAY
		team_wiped.emit()
	if _wipe_left >= 0.0:
		_wipe_left -= delta
		if _wipe_left < 0.0:
			_reset_after_wipe()
		return

	if not _queue.is_empty():
		_spawn_left -= delta
		if _spawn_left <= 0.0:
			_spawn_left = SPAWN_GAP
			spawn(_queue.pop_front(), _spawn_point())
		return
	if not alive.is_empty():
		return
	if wave > 0 and not _cleared:
		_cleared = true
		wave_cleared.emit(wave)
	if autostart:
		_break_left -= delta
		if _break_left <= 0.0:
			start_wave(wave + 1)


## Composição da onda n: andarilhos sempre, corredores a partir da 2, inchados a partir da 3.
static func composition(n: int) -> Array[EnemyData]:
	var out: Array[EnemyData] = []
	for i in 3 + n:
		out.append(WALKER)
	for i in maxi(0, n - 1) + maxi(0, n - 3):
		out.append(RUNNER)
	for i in maxi(0, n - 2):
		out.append(BLOATED)
	out.shuffle()
	return out


func start_wave(n: int) -> void:
	wave = n
	_cleared = false
	_break_left = BREAK_TIME
	_queue = composition(n)
	_spawn_left = 0.0
	wave_started.emit(n)


func spawn(data: EnemyData, at: Vector3) -> Enemy:
	var e := data.spawn()
	e.hp_mult = hp_mult()
	e.died.connect(_on_enemy_died)
	world.add_child(e)
	e.global_position = at + Vector3(randf_range(-1.0, 1.0), 0.0, randf_range(-1.0, 1.0))
	alive.append(e)
	return e


func hp_mult() -> float:
	if party == null:
		return 1.0
	var humans := float(party.humans.size())
	var ai := float(party.cats.size()) - humans
	return (humans + ai * AI_WEIGHT) / BASELINE_PLAYERS


func clear_enemies() -> void:
	for e in alive:
		if is_instance_valid(e):
			e.queue_free()
	alive.clear()
	_queue.clear()


func _spawn_point() -> Vector3:
	# Longe dos gatos: escolhe entre os pontos mais distantes do centro do grupo.
	var center := Vector3.ZERO
	if party and not party.cats.is_empty():
		for c in party.cats:
			center += c.global_position
		center /= party.cats.size()
	var points := SPAWN_POINTS.duplicate()
	points.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_to(center) > b.distance_to(center))
	return points[randi() % 4]


func _on_enemy_died(e: Enemy) -> void:
	alive.erase(e)


func _reset_after_wipe() -> void:
	clear_enemies()
	for c in party.cats:
		c.revive(1.0)
	wave = 0
	_break_left = FIRST_DELAY
