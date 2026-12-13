@tool
extends EditorScenePostImport
## Pós-importação dos modelos de gato vindos do Blender (art/blender/).
## O glTF traz a pelagem como cor de vértice (COLOR_0), mas o Godot não a liga
## ao albedo sozinho: aqui ligamos em toda superfície que tem cores de vértice.


func _post_import(scene: Node) -> Object:
	_fix(scene)
	return scene


func _fix(node: Node) -> void:
	if node is ImporterMeshInstance3D or node is MeshInstance3D:
		var mesh = node.mesh
		if mesh != null:
			for i in mesh.get_surface_count():
				var mat = mesh.get_surface_material(i) if mesh is ImporterMesh else mesh.surface_get_material(i)
				var arrays = mesh.get_surface_arrays(i) if mesh is ImporterMesh else mesh.surface_get_arrays(i)
				if mat is StandardMaterial3D and arrays[Mesh.ARRAY_COLOR] != null:
					mat.vertex_color_use_as_albedo = true
	for child in node.get_children():
		_fix(child)
