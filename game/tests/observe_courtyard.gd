# SPDX-License-Identifier: Apache-2.0
extends SceneTree

# Opt-in evidence for appearance and pose; this does not exercise physical input.
const COURTYARD := "res://scenes/showcase_courtyard.tscn"
const WOOD := Color(0.51, 0.35, 0.24)
const TEAL := Color(0.12, 0.52, 0.55)
var output: String
var player: AnimationPlayer
var form: MeshInstance3D
var seat: MeshInstance3D
var back: MeshInstance3D
var camera: Camera3D
var camera_transform: Transform3D
var camera_size: float
var frames := {}
var pixels: Array[PackedByteArray] = []


func _initialize() -> void:
	call_deferred("_observe")


func _fail(message: String) -> void:
	push_error(message)
	quit(1)


func _observe() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1 or not DirAccess.dir_exists_absolute(args[0]):
		_fail("Expected one existing fresh output directory")
		return
	output = args[0]
	if DisplayServer.get_name().to_lower() == "headless":
		_fail("Courtyard observation requires a graphical display")
		return
	if change_scene_to_file(COURTYARD) != OK:
		_fail("Could not load the courtyard")
		return
	await scene_changed
	await process_frame
	await RenderingServer.frame_post_draw
	var overlay := current_scene.get_node_or_null("Overlay") as CanvasLayer
	var finish := current_scene.get_node_or_null("Overlay/PresentationPanel/Margin/Rows/Finish") as Button
	var playback := current_scene.get_node_or_null("Overlay/PresentationPanel/Margin/Rows/Playback") as Button
	player = current_scene.get_node_or_null("Props/Sculpture/AnimationPlayer") as AnimationPlayer
	form = current_scene.get_node_or_null("Props/Sculpture/Form") as MeshInstance3D
	seat = current_scene.get_node_or_null("Props/Bench/Seat") as MeshInstance3D
	back = current_scene.get_node_or_null("Props/Bench/Back") as MeshInstance3D
	camera = current_scene.get_node_or_null("Camera") as Camera3D
	if not (overlay and finish and playback and player and form and seat and back and camera):
		_fail("Missing courtyard presentation nodes")
		return
	if finish.text != "Switch bench to teal" or playback.text != "Pause sculpture" or not player.is_playing() or player.assigned_animation != "sway":
		_fail("Unexpected initial courtyard presentation")
		return
	playback.pressed.emit()
	if playback.text != "Play sculpture" or player.is_playing():
		_fail("Sculpture did not pause through its presentation control")
		return
	# Freeze the animation at the same instant for the two appearances. Hide
	# all overlay labels so that UI text changes cannot account for the pixels.
	overlay.hide()
	camera_transform = camera.global_transform
	camera_size = camera.size
	if not await _capture("appearance-wood", 2.0, WOOD):
		return
	var fixed_pose := form.rotation
	finish.pressed.emit()
	if finish.text != "Switch bench to wood":
		_fail("Bench appearance control did not update")
		return
	if not await _capture("appearance-teal", 2.0, TEAL):
		return
	if not form.rotation.is_equal_approx(fixed_pose):
		_fail("Appearance phases have different sculpture poses")
		return
	print("BATTLESPACE_COURTYARD_APPEARANCE_OBSERVED")
	if not await _capture("animation-positive", 1.0, TEAL):
		return
	var positive_pose := form.rotation
	if not await _capture("animation-negative", 3.0, TEAL):
		return
	if form.rotation.is_equal_approx(positive_pose):
		_fail("Animation phases have identical sculpture poses")
		return
	print("BATTLESPACE_COURTYARD_ANIMATION_OBSERVED")
	var report := {
		"scene": COURTYARD,
		"version": Engine.get_version_info().get("string"),
		"engine_hash": Engine.get_version_info().get("hash"),
		"os": OS.get_name(),
		"display_backend": DisplayServer.get_name(),
		"renderer": RenderingServer.get_current_rendering_method(),
		"adapter": RenderingServer.get_video_adapter_name(),
		"overlay_hidden": not overlay.visible,
		"animation_clip": player.assigned_animation,
		"frames": frames,
	}
	var path := output.path_join("observation.json")
	if FileAccess.file_exists(path):
		_fail("Refusing to replace an existing observation")
		return
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		_fail("Could not write observation")
		return
	file.store_string(JSON.stringify(report, "  "))
	file.close()
	print("BATTLESPACE_COURTYARD_GRAPHICS_OBSERVATION_READY")
	quit()


func _capture(name: String, phase: float, expected: Color) -> bool:
	player.seek(phase, true)
	await process_frame
	await RenderingServer.frame_post_draw
	var seat_material := seat.get_active_material(0) as StandardMaterial3D
	var back_material := back.get_active_material(0) as StandardMaterial3D
	var fixed_phase := not player.is_playing() and is_equal_approx(player.current_animation_position, phase)
	var fixed_view := camera.global_transform.is_equal_approx(camera_transform) and is_equal_approx(camera.size, camera_size)
	var correct_finish := (seat_material and back_material
		and seat_material.albedo_color.is_equal_approx(expected)
		and back_material.albedo_color.is_equal_approx(expected))
	if not (fixed_phase and fixed_view and correct_finish):
		_fail("Unexpected appearance, animation phase or camera: " + name)
		return false
	var image := root.get_texture().get_image()
	var path := output.path_join(name + ".png")
	if FileAccess.file_exists(path) or image == null or image.is_empty() or image.get_width() < 32 or image.get_height() < 32:
		_fail("Could not acquire a fresh rendered observation: " + name)
		return false
	var first := image.get_pixel(0, 0)
	var varied := false
	for y: int in range(0, image.get_height(), 16):
		for x: int in range(0, image.get_width(), 16):
			if not first.is_equal_approx(image.get_pixel(x, y)):
				varied = true
				break
		if varied:
			break
	var data := image.get_data()
	if not varied or data in pixels or image.save_png(path) != OK:
		_fail("Uniform, repeated or unsavable rendered observation: " + name)
		return false
	pixels.append(data)
	var color := seat_material.albedo_color
	frames[name] = {"phase": player.current_animation_position,
		"albedo": [color.r, color.g, color.b], "rotation": [form.rotation.x, form.rotation.y, form.rotation.z],
		"width": image.get_width(), "height": image.get_height()}
	return true
