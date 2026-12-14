class_name EnemyData
extends Resource
## Dados de um tipo de inimigo (data-driven). Valores do protótipo cinza: ajustar em playtest.

@export var id: StringName
@export var name_key: String
## Script do comportamento (Andarilho, Corredor, Inchado...), que estende Enemy.
@export var behavior: Script

@export_group("Vida e movimento")
@export var max_hp := 40.0
@export var move_speed := 2.5
@export var acceleration := 20.0
## 0 = voa com qualquer empurrão, 1 = não se mexe
@export_range(0.0, 1.0) var knockback_resist := 0.0

@export_group("Ataque")
@export var damage := 10.0
## Distância em que começa a preparar o ataque
@export var attack_range := 1.6
## Telegrafia: tempo do aviso no chão antes do golpe (docs/04-inimigos.md: todo ataque forte é telegrafado)
@export var windup := 0.6
@export var recover := 0.6
@export var attack_cooldown := 1.2
## Raio e abertura (graus, metade) do golpe em arco
@export var hit_radius := 1.7
@export var hit_half_angle := 70.0
@export var hit_knockback := 4.0

@export_group("Investida (Corredor)")
@export var lunge_speed := 15.0
@export var lunge_time := 0.4

@export_group("Explosão (Inchado)")
@export var explode_radius := 2.8
@export var death_explode_radius := 2.2
@export var death_damage := 14.0
## Fração do dano da explosão que atinge outros inimigos
@export var explode_enemy_mult := 0.5
@export var puddle_radius := 2.2
@export var puddle_duration := 4.0
@export var puddle_dps := 6.0

@export_group("Visual (protótipo)")
@export var body_color := Color(0.45, 0.43, 0.42)
@export var height := 1.7
@export var width := 0.38


func spawn() -> Enemy:
	var e: Enemy = behavior.new() if behavior else Enemy.new()
	e.data = self
	return e
