class_name Intent
extends RefCounted
## O que um gato quer fazer neste frame de física.
## Jogador, IA e (futuramente) rede produzem a mesma Intent: o gato não sabe quem o controla.

var move := Vector2.ZERO ## Direção no plano da tela (x = direita, y = baixo), comprimento 0..1
var aim := Vector2.ZERO ## Direção de mira; zero = usar a direção em que o gato está virado
var has_target_point := false ## Mouse ou IA apontaram um lugar no chão
var target_point := Vector3.ZERO ## Ponto no chão (poções, áreas)
var attack := false ## Segurado: repete o combo
var special := false ## Disparo no frame (just pressed)
var special_held := false ## Especial segurado (Iaijutsu)
var skill2 := false
var dash := false ## Disparo no frame (just pressed)
var ultimate := false
var interact := false ## Segurado (reviver)
var swap := 0 ## -1/+1: pedir troca de gato (só jogador humano)
var leave := false ## Jogador de controle pediu para sair; a IA assume o gato
