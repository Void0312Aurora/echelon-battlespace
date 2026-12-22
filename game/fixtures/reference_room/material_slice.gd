# SPDX-License-Identifier: Apache-2.0
extends Node3D

const SURFACE: Shader = preload("res://fixtures/reference_room/stylized_surface.gdshader")
const PATTERN: Texture2D = preload("res://fixtures/reference_room/surface_pattern.png")


func _ready() -> void:
	if PATTERN.get_width() != 32 or PATTERN.get_height() != 32:
		push_error("Material slice has no expected 32x32 texture")
		get_tree().quit(1)
		return
	var lamp: Node3D = $Import/Lamp
	var base := _material(Color(0.16, 0.37, 0.36))
	var shade := _material(Color(0.8, 0.64, 0.39))
	# Reuse the same shader; the two authored parameters remain separately editable.
	for part_name: String in ["LampBase", "LampStem", "LampShade"]:
		var part := lamp.find_child(part_name, true, false) as MeshInstance3D
		if part == null:
			push_error("Material slice missing imported part: " + part_name)
			get_tree().quit(1)
			return
		part.material_override = shade if part_name == "LampShade" else base
		var applied := part.material_override as ShaderMaterial
		var expected := Color(0.8, 0.64, 0.39) if part_name == "LampShade" else Color(0.16, 0.37, 0.36)
		if applied == null or applied.shader != SURFACE or applied.get_shader_parameter("surface_pattern") != PATTERN or applied.get_shader_parameter("base_color") != expected:
			push_error("Stylized material was not applied: " + part_name)
			get_tree().quit(1)
			return
	print("BATTLESPACE_REFERENCE_MATERIAL_READY")


func _material(color: Color) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SURFACE
	material.set_shader_parameter("surface_pattern", PATTERN)
	material.set_shader_parameter("base_color", color)
	material.set_shader_parameter("shade_floor", 0.35)
	material.set_shader_parameter("band_threshold", 0.5)
	return material
