# SPDX-License-Identifier: Apache-2.0
extends Node3D

func _ready() -> void:
	# Reposition only the reference fixture instances, never the shared GLB or
	# qualified application foundation. Both inspection views see the lamp.
	var lamp: Node3D = $Lamp
	lamp.position = Vector3(0.0, 0.0, 0.8)
	$Room/Cube.position = Vector3(-2.0, 0.6, -0.55)
	$Room/Sphere.position = Vector3(2.0, 0.65, -0.55)
	var camera: Camera3D = $Room/Camera3D
	camera.position = Vector3(4.0, 5.0, 9.0)
	camera.look_at(Vector3(0.0, 0.75, 0.0), Vector3.UP)
	camera.size = 7.6
	for part_name: String in ["LampBase", "LampStem", "LampShade"]:
		var part := lamp.find_child(part_name, true, false) as MeshInstance3D
		if part == null or part.mesh == null or part.mesh.get_surface_count() == 0:
			push_error("Reference import missing mesh: " + part_name)
			get_tree().quit(1)
			return
		if part.mesh.surface_get_material(0) == null:
			push_error("Reference import missing material: " + part_name)
			get_tree().quit(1)
			return
	print("BATTLESPACE_REFERENCE_IMPORT_READY")
