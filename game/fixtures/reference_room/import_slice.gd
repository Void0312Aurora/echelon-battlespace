# SPDX-License-Identifier: Apache-2.0
extends Node3D

func _ready() -> void:
	var lamp: Node3D = $Lamp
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
