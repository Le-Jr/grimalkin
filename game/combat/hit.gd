class_name Hit
extends RefCounted
## Um golpe: quanto dano, de onde veio e que efeitos aplica.
## Gatos e inimigos recebem golpes por `take_hit(hit)`.

var amount := 0.0
var source: Node3D ## Quem causou (gato, inimigo ou efeito). Pode ser null.
var origin := Vector3.ZERO ## De onde o empurrão parte
var knockback := 0.0 ## Força do empurrão (m/s iniciais)
var stun := 0.0 ## Segundos atordoado
var slow := 0.0 ## Segundos lento
var slow_mult := 1.0 ## Multiplicador de velocidade enquanto lento
var smoke := 0.0 ## Segundos sem enxergar o alvo
var seed_heal := 0.0 ## Semente da Potira: cura que o inimigo solta ao morrer (0 = sem semente)
var crit := false ## Só para o número de dano
var lifesteal := 0.0 ## Fração do dano devolvida como cura a `source`


static func make(p_amount: float, p_source: Node3D) -> Hit:
	var h := Hit.new()
	h.amount = p_amount
	h.source = p_source
	if p_source:
		h.origin = p_source.global_position
	return h
