class_name FurShells
extends RefCounted
## Pelo estilizado por camadas (shells): para cada superfície com o shader de pelo, cria cópias
## infladas com fios recortados (game/shaders/fur_shell.gdshader). Funciona com esqueleto.
## TODO: menos camadas quando a câmera se afasta (LOD, docs/07-tecnico.md).

const FUR_SHADER := preload("res://game/shaders/painterly_fur.gdshader")
const SHELL_SHADER := preload("res://game/shaders/fur_shell.gdshader")


static func apply(model: Node, count: int = 8, fur_length: float = 0.02) -> int:
	var created := 0
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		for s in mi.mesh.get_surface_count():
			var mat := mi.get_active_material(s)
			if mat is ShaderMaterial and (mat as ShaderMaterial).shader == FUR_SHADER:
				created += _build(mi, s, count, fur_length)
	return created


static func _build(mi: MeshInstance3D, surface: int, count: int, fur_length: float) -> int:
	var shell_mesh := ArrayMesh.new()
	shell_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mi.mesh.surface_get_arrays(surface))
	for i in count:
		var mat := ShaderMaterial.new()
		mat.shader = SHELL_SHADER
		mat.set_shader_parameter("shell_t", float(i + 1) / count)
		mat.set_shader_parameter("fur_length", fur_length)
		var shell := MeshInstance3D.new()
		shell.name = "%s_Pelo%d" % [mi.name, i]
		shell.mesh = shell_mesh
		shell.material_override = mat
		shell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		shell.skin = mi.skin
		mi.get_parent().add_child(shell)
		shell.transform = mi.transform
		shell.skeleton = mi.skeleton # irmão do original: o caminho relativo continua valendo
	return count
