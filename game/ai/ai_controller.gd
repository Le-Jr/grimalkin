class_name AIController
extends CatController
## IA companheira mínima: segue o jogador líder em formação.
## Base para a Utility AI descrita em docs/03-gameplay.md e docs/07-tecnico.md.

const FORMATION_RADIUS := 2.4
const ARRIVE_DISTANCE := 0.5
const SLOW_RADIUS := 1.5
const CATCH_UP_DISTANCE := 9.0

var party: Party


func _init(p_party: Party) -> void:
	party = p_party


func update(cat: Cat, _delta: float) -> void:
	var i := Intent.new()
	var leader := party.get_leader()
	if leader != null and leader != cat:
		var target := leader.global_position + _slot_offset(cat)
		var to := target - cat.global_position
		to.y = 0.0
		var dist := to.length()
		if dist > ARRIVE_DISTANCE:
			var strength := clampf((dist - ARRIVE_DISTANCE) / SLOW_RADIUS, 0.2, 1.0)
			i.move = Vector2(to.x, to.z).normalized() * strength
			i.dash = dist > CATCH_UP_DISTANCE
	intent = i


func _slot_offset(cat: Cat) -> Vector3:
	# Cada gato tem um lugar fixo em volta do líder, para não se empilharem.
	var angle := TAU * float(party.cats.find(cat)) / float(maxi(party.cats.size(), 1)) + PI / 4.0
	return Vector3(cos(angle), 0.0, sin(angle)) * FORMATION_RADIUS
