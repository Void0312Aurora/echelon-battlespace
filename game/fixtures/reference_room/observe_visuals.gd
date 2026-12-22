# SPDX-License-Identifier: Apache-2.0
extends SceneTree

# Explicit source-fixture observation; ordinary startup is unchanged.
const ROOM := "res://fixtures/reference_room/"
const WARMUP_FRAMES := 60
const SAMPLE_FRAMES := 120
var output: String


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
		_fail("Reference visual observation requires a graphical display")
		return
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if not await _load_slice("import_slice"):
		return
	if not await _capture("import"):
		return
	if not await _load_slice("material_slice"):
		return
	if not await _capture("material"):
		return
	if not await _baseline():
		return
	if not await _load_slice("animation_slice"):
		return
	if not await _observe_animation():
		return
	if not await _load_slice("inspection_slice"):
		return
	if not await _observe_controls():
		return
	print("BATTLESPACE_REFERENCE_VISUAL_OBSERVATION_READY")
	quit()


func _load_slice(name: String) -> bool:
	if change_scene_to_file(ROOM + name + ".tscn") != OK:
		_fail("Could not load reference slice " + name)
		return false
	await scene_changed
	await process_frame
	await RenderingServer.frame_post_draw
	return true


func _capture(name: String) -> bool:
	await RenderingServer.frame_post_draw
	return _save_frame(name)


func _save_frame(name: String) -> bool:
	# Call immediately after frame_post_draw, with no intervening animation tick.
	var path := output.path_join(name + ".png")
	var image := root.get_texture().get_image()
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
	if not varied or image.save_png(path) != OK:
		_fail("Uniform or unsavable rendered observation: " + name)
		return false
	return true


func _baseline() -> bool:
	for i: int in range(WARMUP_FRAMES):
		await RenderingServer.frame_post_draw
	var elapsed_ms: Array[float] = []
	var process_ms: Array[float] = []
	var last := Time.get_ticks_usec()
	for i: int in range(SAMPLE_FRAMES):
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		elapsed_ms.append((now - last) / 1000.0)
		process_ms.append(1000.0 * Performance.get_monitor(Performance.TIME_PROCESS))
		last = now
	var viewport_size := root.get_visible_rect().size
	var report := {
		"scene": "material_slice",
		"warmup_frames": WARMUP_FRAMES,
		"sample_frames": SAMPLE_FRAMES,
		"frame_interval_ms": elapsed_ms,
		"engine_process_ms": process_ms,
		"version": Engine.get_version_info().get("string"),
		"engine_hash": Engine.get_version_info().get("hash"),
		"os": OS.get_name(),
		"cpu": OS.get_processor_name(),
		"logical_cpu_count": OS.get_processor_count(),
		"display_backend": DisplayServer.get_name(),
		"renderer": RenderingServer.get_current_rendering_method(),
		"adapter": RenderingServer.get_video_adapter_name(),
		"width": viewport_size.x,
		"height": viewport_size.y,
		"max_fps": Engine.max_fps,
		"vsync_mode": DisplayServer.window_get_vsync_mode(),
		"static_memory_bytes": Performance.get_monitor(Performance.MEMORY_STATIC),
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"rendered_primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		"reported_video_memory_bytes": Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)
	}
	var path := output.path_join("baseline.json")
	if FileAccess.file_exists(path):
		_fail("Refusing to replace an existing baseline")
		return false
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		_fail("Could not write baseline")
		return false
	file.store_string(JSON.stringify(report, "  "))
	file.close()
	print("BATTLESPACE_REFERENCE_BASELINE_RECORDED")
	return true


func _observe_animation() -> bool:
	var player := current_scene.get_node("AnimationPlayer") as AnimationPlayer
	var shade := current_scene.get_node("Import/Lamp/LampShade") as Node3D
	# Start from a known rest position, then let the actual player advance and wrap.
	player.seek(0.0, true)
	var positive := false
	var negative := false
	var wrapped := false
	var last_position := 0.0
	var deadline := Time.get_ticks_msec() + 12000
	while Time.get_ticks_msec() < deadline:
		await RenderingServer.frame_post_draw
		var position := player.current_animation_position
		if not positive and position >= 0.35 and position <= 0.65 and shade.rotation.x >= 0.15:
			if not _save_frame("animation-positive"):
				return false
			positive = true
			print("Positive animation observation: angle=", shade.rotation.x,
				  " phase=", player.current_animation_position)
		if not negative and position >= 1.35 and position <= 1.65 and shade.rotation.x <= -0.15:
			if not _save_frame("animation-negative"):
				return false
			negative = true
			print("Negative animation observation: angle=", shade.rotation.x,
				  " phase=", player.current_animation_position)
		if positive and negative and position < last_position:
			wrapped = true
			break
		last_position = position
	if not positive or not negative or not wrapped:
		_fail("Natural animation playback did not demonstrate both poses and a wrap")
		return false
	print("BATTLESPACE_REFERENCE_ANIMATION_OBSERVED")
	return true


func _click(button: Button) -> void:
	# Feed pointer events through Godot's GUI dispatch rather than directly emitting
	# a Button signal. This is scripted engine input, not a physical mouse action.
	var center := button.get_global_rect().get_center()
	var motion := InputEventMouseMotion.new()
	motion.position = center
	motion.global_position = center
	Input.parse_input_event(motion)
	await process_frame
	for is_pressed: bool in [true, false]:
		var event := InputEventMouseButton.new()
		event.position = center
		event.global_position = center
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = is_pressed
		event.button_mask = MOUSE_BUTTON_MASK_LEFT if is_pressed else 0
		Input.parse_input_event(event)
		await process_frame
	await process_frame


func _observe_controls() -> bool:
	var rows := current_scene.get_node("Controls/Panel/Rows")
	var label := rows.get_node("Selection") as Label
	var camera := current_scene.get_node("Import/Room/Camera3D") as Camera3D
	var first := camera.global_transform
	if not await _capture("inspection-lamp"):
		return false
	await _click(rows.get_node("Buttons/View") as Button)
	await _click(rows.get_node("Buttons/Sphere") as Button)
	if label.text != "Selected: Sphere" or camera.global_transform.is_equal_approx(first):
		_fail("Scripted pointer input did not update visible controls")
		return false
	if not await _capture("inspection-sphere"):
		return false
	await _click(rows.get_node("Buttons/View") as Button)
	await _click(rows.get_node("Buttons/Lamp") as Button)
	if label.text != "Selected: Lamp" or not camera.global_transform.is_equal_approx(first):
		_fail("Scripted pointer input did not restore visible controls")
		return false
	print("BATTLESPACE_REFERENCE_POINTER_DISPATCH_OBSERVED")
	return true
