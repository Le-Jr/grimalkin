class_name Party
extends Node
## O grupo dos quatro gatos: quem controla quem, troca de gato no solo
## e controles entrando/saindo do co-op local no meio da run.

signal roster_changed

## Proposta (docs/03-gameplay.md): recarga curta na troca para evitar abuso.
const SWAP_COOLDOWN := 1.0
const MAX_PLAYERS := 4

var cats: Array[Cat] = []
var humans: Array[PlayerController] = []

var _pad_prev := {} # device -> {JoyButton: bool}, só para controles fora do jogo


func _ready() -> void:
	# Controllers decidem antes de os gatos se moverem.
	process_physics_priority = -10


func setup(p_cats: Array[Cat]) -> void:
	cats = p_cats
	for cat in cats:
		cat.set_controller(AIController.new(self))
	assign_human(PlayerController.new(1, PlayerController.KEYBOARD), cats[0])


func get_leader() -> Cat:
	return humans[0].cat if not humans.is_empty() else null


func assign_human(h: PlayerController, cat: Cat) -> void:
	if h.cat != null:
		h.cat.set_controller(AIController.new(self))
	h.cat = cat
	cat.set_controller(h)
	if not humans.has(h):
		humans.append(h)
	roster_changed.emit()


func remove_human(h: PlayerController) -> void:
	humans.erase(h)
	if h.cat != null:
		h.cat.set_controller(AIController.new(self))
		h.cat = null
	roster_changed.emit()


## Troca o jogador para o próximo gato livre (controlado pela IA) na direção pedida.
func swap(h: PlayerController, direction: int) -> bool:
	var start := cats.find(h.cat)
	for step in range(1, cats.size()):
		var candidate := cats[posmod(start + step * direction, cats.size())]
		if not candidate.is_human():
			assign_human(h, candidate)
			h.swap_cooldown_left = SWAP_COOLDOWN
			return true
	return false


func _physics_process(delta: float) -> void:
	_poll_pad_joins()
	for cat in cats:
		cat.controller.update(cat, delta)
	for h in humans.duplicate():
		if h.intent.leave:
			remove_human(h)
		elif h.intent.swap != 0 and h.swap_cooldown_left <= 0.0:
			swap(h, h.intent.swap)


func _poll_pad_joins() -> void:
	var used := {}
	for h in humans:
		used[h.device] = true
	for device in Input.get_connected_joypads():
		if used.has(device):
			_pad_prev.erase(device)
			continue
		var prev: Dictionary = _pad_prev.get_or_add(device, {})
		var now := Input.is_joy_button_pressed(device, JOY_BUTTON_START)
		if now and not prev.get(JOY_BUTTON_START, false):
			_join(device)
		prev[JOY_BUTTON_START] = now


func _join(device: int) -> void:
	if humans.size() >= MAX_PLAYERS:
		return
	for cat in cats:
		if not cat.is_human():
			assign_human(PlayerController.new(_free_player_index(), device), cat)
			return


func _free_player_index() -> int:
	for n in range(1, MAX_PLAYERS + 1):
		if humans.all(func(h: PlayerController) -> bool: return h.player_index != n):
			return n
	return MAX_PLAYERS
