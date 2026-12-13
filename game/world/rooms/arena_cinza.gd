class_name ArenaCinza
extends Node3D
## Sala de arena do protótipo cinza (Fase 1): chão, paredes e pilares.
## As salas finais serão cenas feitas à mão (docs/05-mundo-e-mapas.md).

const SIZE := 32.0
const WALL_HEIGHT := 2.0
const WALL_THICKNESS := 1.0

var _floor_mat := _mat(Color(0.42, 0.42, 0.44))
var _wall_mat := _mat(Color(0.3, 0.3, 0.33))


func _ready() -> void:
	_add_block(Vector3(0, -0.5, 0), Vector3(SIZE, 1.0, SIZE), _floor_mat)
	var h := SIZE / 2.0
	var y := WALL_HEIGHT / 2.0
	_add_block(Vector3(0, y, -h), Vector3(SIZE, WALL_HEIGHT, WALL_THICKNESS), _wall_mat)
	_add_block(Vector3(0, y, h), Vector3(SIZE, WALL_HEIGHT, WALL_THICKNESS), _wall_mat)
	_add_block(Vector3(-h, y, 0), Vector3(WALL_THICKNESS, WALL_HEIGHT, SIZE), _wall_mat)
	_add_block(Vector3(h, y, 0), Vector3(WALL_THICKNESS, WALL_HEIGHT, SIZE), _wall_mat)
	for p in [Vector3(-7, 0, -6), Vector3(7, 0, -6), Vector3(-7, 0, 6), Vector3(7, 0, 6)]:
		_add_block(p + Vector3(0, 1, 0), Vector3(1.6, 2.0, 1.6), _wall_mat)
	_add_lighting()


func _add_block(pos: Vector3, size: Vector3, mat: Material) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = 1
	body.collision_mask = 0
	body.position = pos
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mesh.mesh = bm
	mesh.material_override = mat
	body.add_child(mesh)
	add_child(body)


func _add_lighting() -> void:
	# Luz quente de fim de tarde, como na key art.
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55, -35, 0)
	sun.light_color = Color(1.0, 0.86, 0.68)
	sun.shadow_enabled = true
	add_child(sun)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.12, 0.1, 0.12)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.55, 0.5, 0.6)
	env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	# Céu de pôr do sol só para reflexos (metal do chapéu, latão); o fundo continua cor sólida.
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.35, 0.38, 0.5)
	sky_mat.sky_horizon_color = Color(0.95, 0.7, 0.45)
	sky_mat.ground_horizon_color = Color(0.5, 0.42, 0.38)
	sky_mat.ground_bottom_color = Color(0.25, 0.22, 0.22)
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env.sky = sky
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.glow_enabled = true
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)


static func _mat(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	return m
