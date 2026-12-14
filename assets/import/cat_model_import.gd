@tool
extends EditorScenePostImport
## Pós-importação dos modelos de gato vindos do Blender (art/blender/).
## - Troca os materiais pelos shaders pintados (game/shaders/): "pelo" -> pelo, "pano_*" -> tecido/couro/folha.
## - Deixa as animações de ciclo (idle, walk, dash) em loop.
## Metais, vidro e olhos continuam com o material PBR do glTF.

const FUR_SHADER := preload("res://game/shaders/painterly_fur.gdshader")
const CLOTH_SHADER := preload("res://game/shaders/painterly_cloth.gdshader")
const FUR_MATERIALS := ["pelo"]
const CLOTH_PREFIX := "pano_"
const LOOPING := ["idle", "walk", "dash"]


func _post_import(scene: Node) -> Object:
	_fix_materials(scene)
	for player in scene.find_children("*", "AnimationPlayer", true, false):
		for anim_name in LOOPING:
			if player.has_animation(anim_name):
				player.get_animation(anim_name).loop_mode = Animation.LOOP_LINEAR
	return scene


func _fix_materials(node: Node) -> void:
	if node is MeshInstance3D and node.mesh is ArrayMesh:
		var mesh: ArrayMesh = node.mesh
		for i in mesh.get_surface_count():
			var replacement := _replacement(mesh.surface_get_material(i))
			if replacement:
				mesh.surface_set_material(i, replacement)
	elif node is ImporterMeshInstance3D and node.mesh != null:
		var imesh: ImporterMesh = node.mesh
		for i in imesh.get_surface_count():
			var replacement := _replacement(imesh.get_surface_material(i))
			if replacement:
				imesh.set_surface_material(i, replacement)
	for child in node.get_children():
		_fix_materials(child)


func _replacement(old: Material) -> Material:
	if not old is StandardMaterial3D:
		return null
	var std := old as StandardMaterial3D
	var name := std.resource_name
	var mat := ShaderMaterial.new()
	mat.resource_name = name
	if name in FUR_MATERIALS:
		mat.shader = FUR_SHADER
	elif name.begins_with(CLOTH_PREFIX):
		mat.shader = CLOTH_SHADER
		mat.set_shader_parameter("albedo", std.albedo_color)
		if std.albedo_texture:
			mat.set_shader_parameter("albedo_texture", std.albedo_texture)
	else:
		return null
	return mat
