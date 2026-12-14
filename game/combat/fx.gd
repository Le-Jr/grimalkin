class_name Fx
extends RefCounted
## Efeitos geométricos do protótipo cinza: arcos, discos, linhas e números de dano.
## Tudo sem arte final (docs/08-roadmap.md, Fase 1). Cada efeito se apaga sozinho.

const Y := 0.06 ## Altura dos efeitos no chão, acima do piso para não piscar

## Cores de leitura: aliado (ouro/âmbar), cura (verde), inimigo (vermelho de aviso).
const C_ALLY := Color(1.0, 0.82, 0.45, 0.75)
const C_HEAL := Color(0.45, 1.0, 0.5, 0.55)
const C_DANGER := Color(1.0, 0.25, 0.2, 0.45)
const C_CORRUPT := Color(0.85, 0.2, 0.95, 0.5)


static func material(color: Color, glow := 1.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.no_depth_test = false
	m.albedo_color = Color(color.r * glow, color.g * glow, color.b * glow, color.a)
	return m


## Malha de setor circular no plano XZ, apontando para -Z, de raio 1.
static func sector_mesh(half_angle_deg: float, inner := 0.0, segments := 24) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var a0 := -deg_to_rad(half_angle_deg)
	var a1 := deg_to_rad(half_angle_deg)
	for i in segments:
		var t0 := lerpf(a0, a1, float(i) / segments)
		var t1 := lerpf(a0, a1, float(i + 1) / segments)
		var o0 := Vector3(sin(t0), 0, -cos(t0))
		var o1 := Vector3(sin(t1), 0, -cos(t1))
		if inner <= 0.0:
			st.add_vertex(Vector3.ZERO)
			st.add_vertex(o0)
			st.add_vertex(o1)
		else:
			st.add_vertex(o0 * inner)
			st.add_vertex(o0)
			st.add_vertex(o1)
			st.add_vertex(o0 * inner)
			st.add_vertex(o1)
			st.add_vertex(o1 * inner)
	return st.commit()


static func _spawn(parent: Node, mesh: Mesh, color: Color, pos: Vector3, yaw: float, scale: Vector3) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = material(color)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	mi.global_position = Vector3(pos.x, Y, pos.z)
	mi.rotation.y = yaw
	mi.scale = scale
	return mi


static func yaw_of(dir: Vector3) -> float:
	return atan2(-dir.x, -dir.z)


static func _fade(mi: MeshInstance3D, duration: float, grow := 1.0) -> void:
	var tw := mi.create_tween()
	tw.set_parallel()
	var mat := mi.material_override as StandardMaterial3D
	tw.tween_property(mat, "albedo_color:a", 0.0, duration).set_ease(Tween.EASE_IN)
	if grow != 1.0:
		tw.tween_property(mi, "scale", mi.scale * grow, duration).set_ease(Tween.EASE_OUT)
	tw.chain().tween_callback(mi.queue_free)


## Rastro de um golpe em arco.
static func arc(parent: Node, origin: Vector3, dir: Vector3, radius: float, half_angle: float, color := C_ALLY, duration := 0.18) -> void:
	var mi := _spawn(parent, sector_mesh(half_angle, 0.55), color, origin, yaw_of(dir), Vector3.ONE * radius)
	_fade(mi, duration, 1.08)


## Disco no chão (explosão, área). Some em `duration`.
static func disc(parent: Node, center: Vector3, radius: float, color: Color, duration := 0.3, grow := 1.15) -> void:
	var mi := _spawn(parent, sector_mesh(180.0, 0.0, 32), color, center, 0.0, Vector3.ONE * radius)
	_fade(mi, duration, grow)


static func ring(parent: Node, center: Vector3, radius: float, color: Color, duration := 0.3, grow := 1.2) -> void:
	var mi := _spawn(parent, sector_mesh(180.0, 0.82, 40), color, center, 0.0, Vector3.ONE * radius)
	_fade(mi, duration, grow)


## Retângulo no chão de `origin` até `length` na direção `dir`.
static func line(parent: Node, origin: Vector3, dir: Vector3, length: float, width: float, color: Color, duration := 0.25) -> void:
	var mi := _spawn(parent, line_mesh(), color, origin, yaw_of(dir), Vector3(width, 1, length))
	_fade(mi, duration)


## Retângulo de largura 1 e comprimento 1 saindo da origem para -Z.
static func line_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v in [Vector3(-0.5, 0, 0), Vector3(0.5, 0, 0), Vector3(0.5, 0, -1), Vector3(-0.5, 0, 0), Vector3(0.5, 0, -1), Vector3(-0.5, 0, -1)]:
		st.add_vertex(v)
	return st.commit()


## Aviso persistente (telegrafia de inimigo). Quem cria controla e apaga.
static func telegraph(parent: Node, mesh: Mesh, pos: Vector3, yaw: float, scale: Vector3, color := C_DANGER) -> MeshInstance3D:
	return _spawn(parent, mesh, color, pos, yaw, scale)


## Número de dano/cura que sobe e some.
static func number(parent: Node, pos: Vector3, value: float, color := Color.WHITE, big := false) -> void:
	var l := Label3D.new()
	l.text = str(roundi(value))
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.font_size = 56 if big else 40
	l.outline_size = 12
	l.modulate = color
	parent.add_child(l)
	l.global_position = pos + Vector3(randf_range(-0.3, 0.3), 2.0, 0.0)
	var tw := l.create_tween()
	tw.set_parallel()
	tw.tween_property(l, "global_position:y", l.global_position.y + 1.0, 0.6).set_ease(Tween.EASE_OUT)
	tw.tween_property(l, "modulate:a", 0.0, 0.6).set_delay(0.2)
	tw.chain().tween_callback(l.queue_free)
