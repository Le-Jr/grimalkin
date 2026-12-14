extends Node3D
## Ponto de entrada do protótipo cinza (Fase 1): arena, os quatro gatos e ondas de Apagados.

const CAT_SCENE := preload("res://game/characters/cat.tscn")
const CAT_DATA: Array[CatData] = [
	preload("res://game/characters/data/lumi.tres"),
	preload("res://game/characters/data/potira.tres"),
	preload("res://game/characters/data/yaguara.tres"),
	preload("res://game/characters/data/kage.tres"),
]

var party := Party.new()
var waves := WaveDirector.new()


func _ready() -> void:
	add_child(ArenaCinza.new())

	party.name = "Party"
	add_child(party)
	var cats: Array[Cat] = []
	for i in CAT_DATA.size():
		var cat: Cat = CAT_SCENE.instantiate()
		cat.data = CAT_DATA[i]
		cat.name = String(CAT_DATA[i].id).capitalize()
		cat.position = Vector3(-3.0 + 2.0 * i, 0.0, 3.0)
		add_child(cat)
		cats.append(cat)
	party.setup(cats)

	waves.name = "Waves"
	waves.party = party
	waves.world = self
	add_child(waves)

	var rig := CameraRig.new()
	rig.party = party
	add_child(rig)

	var hud := Hud.new()
	hud.party = party
	hud.waves = waves
	add_child(hud)
