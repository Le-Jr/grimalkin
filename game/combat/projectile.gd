class_name Projectile
extends Node3D
## Projétil geométrico. Dois modos:
## - reto: anda em linha, acerta inimigos (grupo `target_group`) e some na parede;
## - arremesso (`lob`): voa em parábola até `target_point` e chama `on_land`.

var target_group := Combat.ENEMIES
var direction := Vector3.FORWARD
var speed := 20.0
var max_range := 12.0
var radius := 0.35
var pierce := 0 ## Quantos alvos extras atravessa
var hit: Hit ## Modelo do golpe; cada alvo recebe este Hit
var on_hit: Callable ## (alvo) -> void, opcional
var on_land: Callable ## (posição) -> void, para arremessos e fim de alcance

var lob := false
var target_point := Vector3.ZERO
var flight_time := 0.6
var lob_height := 2.5

var _traveled := 0.0
var _t := 0.0
var _start := Vector3.ZERO
var _hit_already := {}


static func create(color: Color, size := 0.22) -> Projectile:
	var p := Projectile.new()
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = size
	sm.height = size * 2.0
	sm.radial_segments = 12
	sm.rings = 6
	mi.mesh = sm
	var mat := Fx.material(color, 2.0)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_DISABLED
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.add_child(mi)
	return p


func launch(parent: Node, from: Vector3) -> void:
	parent.add_child(self)
	global_position = from
	_start = from
	direction = Combat.flat(direction).normalized()


func _physics_process(delta: float) -> void:
	if lob:
		_t += delta
		var k := minf(_t / flight_time, 1.0)
		var p := _start.lerp(target_point, k)
		p.y = lerpf(_start.y, target_point.y, k) + sin(k * PI) * lob_height
		global_position = p
		if k >= 1.0:
			_finish(target_point)
		return

	var step := direction * speed * delta
	var from := global_position
	var to := from + step
	# Parede: para no primeiro obstáculo do mundo.
	var q := PhysicsRayQueryParameters3D.create(from, to, 1)
	var res := get_world_3d().direct_space_state.intersect_ray(q)
	if not res.is_empty():
		_finish(res.position)
		return
	global_position = to
	_traveled += step.length()
	for t in get_tree().get_nodes_in_group(target_group):
		if _hit_already.has(t) or not t.has_method("take_hit") or not t.call("can_be_hit"):
			continue
		if Combat.flat_dist(t.global_position, global_position) <= radius + 0.4:
			_hit_already[t] = true
			if hit:
				var h: Hit = hit
				h.origin = global_position - direction
				t.take_hit(h)
			if on_hit.is_valid():
				on_hit.call(t)
			if pierce <= 0:
				_finish(global_position)
				return
			pierce -= 1
	if _traveled >= max_range:
		_finish(global_position)


func _finish(at: Vector3) -> void:
	if on_land.is_valid():
		on_land.call(Vector3(at.x, 0.0, at.z))
	queue_free()
