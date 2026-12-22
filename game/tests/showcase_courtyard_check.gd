# SPDX-License-Identifier: Apache-2.0
extends SceneTree
## Independent headless check of local viewer/appearance/animation behavior, not graphical evidence.

const VIEWER := preload("res://scenes/showcase_courtyard.tscn")
const FOCUS := Vector3(0.0, 0.25, 0.0)
const POINTER := Vector2(650.0, 80.0)

var failures: PackedStringArray = []


func _initialize() -> void:
	call_deferred("_run")


func _expect(condition: bool, description: String) -> void:
	if not condition:
		failures.append(description)


func _yaw(camera: Camera3D) -> float:
	var offset := camera.position - FOCUS
	return rad_to_deg(atan2(offset.x, offset.z))


func _mouse_button(button: MouseButton, point: Vector2, pressed: bool) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = button
	event.position = point
	event.global_position = point
	event.pressed = pressed
	root.push_input(event, true)


func _click(point: Vector2) -> void:
	_mouse_button(MOUSE_BUTTON_LEFT, point, true)
	_mouse_button(MOUSE_BUTTON_LEFT, point, false)


func _motion(relative: Vector2, mask: MouseButtonMask) -> void:
	var event := InputEventMouseMotion.new()
	event.position = POINTER
	event.relative = relative
	event.button_mask = mask
	root.push_input(event, true)


func _key(keycode: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = keycode
	event.pressed = true
	root.push_input(event, true)


func _run() -> void:
	root.size = Vector2i(960, 540)
	var viewer: Node3D = VIEWER.instantiate()
	root.add_child(viewer)

	await process_frame
	await physics_frame
	await physics_frame

	var camera: Camera3D = viewer.get_node("Camera")
	var props: Node3D = viewer.get_node("Props")
	var cue: MeshInstance3D = viewer.get_node("SelectionCue")
	var label: Label = viewer.get_node("Overlay/SelectionPanel/Margin/Rows/Selection")
	var clear: Button = viewer.get_node("Overlay/SelectionPanel/Margin/Rows/Clear")
	var initial := camera.position
	var prop_names: PackedStringArray = []
	var initial_prop_transforms: Dictionary = {}
	for object: Node3D in props.get_children():
		prop_names.append(String(object.name))
		initial_prop_transforms[object] = object.transform
	prop_names.sort()
	_expect(prop_names == PackedStringArray(["Bench", "Fountain", "Planter", "Sculpture"]),
		"Unexpected local sample objects")

	_expect(root.get_visible_rect().size.is_equal_approx(Vector2(960, 540)), "Unexpected test viewport")
	_expect(camera.is_current() and camera.projection == Camera3D.PROJECTION_ORTHOGONAL,
		"Expected an active orthographic camera")
	_expect(is_equal_approx(camera.size, 9.0) and is_equal_approx(_yaw(camera), 28.0),
		"Default view differs from the documented sample")
	_expect(initial.y > FOCUS.y and camera.global_basis.z.dot(initial - FOCUS) > 17.9,
		"Default camera does not face the sample from above")
	_expect(not cue.visible and clear.disabled and label.text == "No object selected",
		"Selection must begin empty")

	# Exercise the actual input dispatch, including very large deltas.
	_motion(Vector2(100.0, 0.0), 0)
	_expect(camera.position.is_equal_approx(initial), "Ordinary mouse motion moved the view")
	_motion(Vector2(10000.0, 0.0), MOUSE_BUTTON_MASK_RIGHT)
	_expect(is_equal_approx(_yaw(camera), -35.0), "Orbit did not stop at its lower limit")
	_motion(Vector2(-10000.0, 0.0), MOUSE_BUTTON_MASK_RIGHT)
	_expect(is_equal_approx(_yaw(camera), 65.0), "Orbit did not stop at its upper limit")
	_expect(is_equal_approx(camera.position.distance_to(FOCUS), initial.distance_to(FOCUS))
		and is_equal_approx(camera.position.y, initial.y), "Orbit changed camera height or distance")
	for _step: int in range(32):
		_mouse_button(MOUSE_BUTTON_WHEEL_UP, POINTER, true)
	_expect(is_equal_approx(camera.size, 6.5), "Zoom did not stop at its nearest limit")
	for _step: int in range(32):
		_mouse_button(MOUSE_BUTTON_WHEEL_DOWN, POINTER, true)
	_expect(is_equal_approx(camera.size, 12.5), "Zoom did not stop at its farthest limit")
	_key(KEY_R)
	_expect(camera.position.is_equal_approx(initial) and is_equal_approx(camera.size, 9.0),
		"Reset did not restore the initial view")

	# Screen coordinates are projected from the local visible sample, then handled
	# through the viewer's pointer path and physics-space query.
	for object: Node3D in props.get_children():
		var target: Node3D = object.get_node("Pick")
		_click(camera.unproject_position(target.global_position))
		await physics_frame
		await physics_frame
		_expect(cue.visible and not clear.disabled and label.text == "Selected: " + String(object.name),
			"Pointer did not select " + String(object.name))
		_expect(cue.global_position.is_equal_approx(object.global_position + Vector3(0.0, 0.05, 0.0)),
			"Selection cue did not follow " + String(object.name))

	_key(KEY_ESCAPE)
	_expect(not cue.visible and clear.disabled and label.text == "No object selected",
		"Escape did not clear selection")
	# Select a prop with an altered view to also exercise transformed camera rays.
	_motion(Vector2(-45.0, 0.0), MOUSE_BUTTON_MASK_RIGHT)
	var target: Node3D = props.get_node("Bench/Pick")
	_click(camera.unproject_position(target.global_position))
	await physics_frame
	await physics_frame
	_expect(cue.visible and label.text == "Selected: Bench", "Orbit broke local pointer selection")
	_click(clear.get_global_rect().get_center())
	await physics_frame
	await physics_frame
	_expect(not cue.visible and clear.disabled and label.text == "No object selected",
		"Clear button did not clear selection")
	_key(KEY_R)
	_click(camera.unproject_position(target.global_position))
	await physics_frame
	await physics_frame
	_expect(cue.visible, "Could not reselect after clearing")
	var fountain_target: Node3D = props.get_node("Fountain/Pick")
	_click(camera.unproject_position(fountain_target.global_position))
	_motion(Vector2(10000.0, 0.0), MOUSE_BUTTON_MASK_RIGHT)
	await physics_frame
	await physics_frame
	_expect(cue.visible and label.text == "Selected: Fountain",
		"Queued selection was reprojected after a camera change")
	_click(Vector2(930.0, 15.0))
	await physics_frame
	await physics_frame
	_expect(not cue.visible and clear.disabled and label.text == "No object selected",
		"Clicking the empty background did not clear selection")

	# The presentation controls should change actual scene instances, not merely
	# their button text. Reuse the real pointer/physics path to select the bench.
	_key(KEY_R)
	var bench: StaticBody3D = props.get_node("Bench")
	var bench_pick: CollisionShape3D = bench.get_node("Pick")
	var pick_shape := bench_pick.shape
	var pick_transform := bench_pick.transform
	var seat: MeshInstance3D = bench.get_node("Seat")
	var back: MeshInstance3D = bench.get_node("Back")
	var soil: MeshInstance3D = props.get_node("Planter/Soil")
	var wood := seat.get_active_material(0) as StandardMaterial3D
	var wood_color := Color(0.51, 0.35, 0.24, 1.0)
	var finish: Button = viewer.get_node("Overlay/PresentationPanel/Margin/Rows/Finish")
	var playback: Button = viewer.get_node("Overlay/PresentationPanel/Margin/Rows/Playback")
	_expect(wood != null and wood.albedo_color.is_equal_approx(wood_color)
		and back.get_active_material(0) == wood and soil.get_active_material(0) == wood,
		"Expected the original shared wood material before appearance replacement")
	_expect(finish.text == "Switch bench to teal", "Unexpected initial finish control")
	_click(camera.unproject_position(bench_pick.global_position))
	await physics_frame
	await physics_frame
	_expect(cue.visible and label.text == "Selected: Bench", "Could not select the bench for replacement")
	var bench_cue_transform := cue.global_transform
	_click(finish.get_global_rect().get_center())
	await process_frame
	await physics_frame
	var paint := seat.get_active_material(0) as StandardMaterial3D
	_expect(paint != null and paint != wood and paint.albedo_color.is_equal_approx(Color(0.12, 0.52, 0.55, 1.0))
		and back.get_active_material(0) == paint and finish.text == "Switch bench to wood",
		"Finish control did not replace the seat and back with the intended paint")
	_expect(soil.get_active_material(0) == wood and wood.albedo_color.is_equal_approx(wood_color),
		"Changing bench appearance modified another prop's shared material")
	_expect(cue.visible and not clear.disabled and label.text == "Selected: Bench"
		and cue.global_transform.is_equal_approx(bench_cue_transform),
		"Appearance control disturbed local bench selection")
	_expect(props.get_node("Bench") == bench and bench.get_node("Pick") == bench_pick
		and bench_pick.shape == pick_shape and bench_pick.transform.is_equal_approx(pick_transform)
		and bench.collision_layer == 1 and bench.collision_mask == 0,
		"Appearance replacement changed the bench identity or collision shape")
	_click(clear.get_global_rect().get_center())
	await physics_frame
	await physics_frame
	_expect(not cue.visible and clear.disabled, "Could not clear selection with the alternate finish")
	_click(camera.unproject_position(bench_pick.global_position))
	await physics_frame
	await physics_frame
	_expect(cue.visible and label.text == "Selected: Bench", "Alternate finish broke bench picking")
	_click(finish.get_global_rect().get_center())
	await process_frame
	await physics_frame
	_expect(seat.get_active_material(0) == wood and back.get_active_material(0) == wood
		and seat.material_override == null and back.material_override == null
		and finish.text == "Switch bench to teal" and cue.visible and label.text == "Selected: Bench",
		"Return to the original visual finish disturbed material identity or selection")

	# Drive the actual looping clip on the render-only sculpture child. Pause
	# first to inspect exact sampled poses independently of host frame cadence.
	var sculpture: StaticBody3D = props.get_node("Sculpture")
	var sculpture_pick: CollisionShape3D = sculpture.get_node("Pick")
	var sculpture_shape := sculpture_pick.shape
	var sculpture_pick_transform := sculpture_pick.transform
	var form: MeshInstance3D = sculpture.get_node("Form")
	var player: AnimationPlayer = sculpture.get_node("AnimationPlayer")
	_expect(player.has_animation("sway") and player.get_animation("sway").loop_mode == Animation.LOOP_LINEAR
		and player.is_playing() and player.assigned_animation == "sway" and playback.text == "Pause sculpture",
		"Expected the looping sculpture clip to play on launch")
	_click(playback.get_global_rect().get_center())
	_expect(not player.is_playing() and playback.text == "Play sculpture",
		"Playback control did not pause the sculpture")
	player.seek(1.0, true)
	var positive := form.rotation
	player.seek(3.0, true)
	var negative := form.rotation
	_expect(positive.is_equal_approx(Vector3(0.20944, 1.118505, 0.245841))
		and negative.is_equal_approx(Vector3(0.20944, -0.001495, -0.874159))
		and not positive.is_equal_approx(negative), "Actual clip did not drive both expected visual poses")
	var paused_time := player.current_animation_position
	await create_timer(0.15).timeout
	_expect(is_equal_approx(player.current_animation_position, paused_time) and form.rotation.is_equal_approx(negative),
		"Paused sculpture did not hold its sampled visual pose")
	_click(playback.get_global_rect().get_center())
	_expect(player.is_playing() and playback.text == "Pause sculpture"
		and is_equal_approx(player.current_animation_position, paused_time),
		"Playback control did not resume the paused clip")
	await create_timer(0.15).timeout
	_expect(not is_equal_approx(player.current_animation_position, paused_time)
		and not form.rotation.is_equal_approx(negative), "Resumed sculpture did not advance its visual pose")
	player.seek(3.75, true)
	player.advance(0.5)
	_expect(is_equal_approx(player.current_animation_position, 0.25), "Sculpture clip did not loop")
	_expect(cue.visible and not clear.disabled and label.text == "Selected: Bench",
		"Animation controls disturbed local selection")
	_expect(props.get_node("Sculpture") == sculpture and sculpture.get_node("Pick") == sculpture_pick
		and sculpture_pick.shape == sculpture_shape
		and sculpture_pick.transform.is_equal_approx(sculpture_pick_transform)
		and sculpture.collision_layer == 1 and sculpture.collision_mask == 0,
		"Animation changed the sculpture identity or collision shape")

	for object: Node3D in props.get_children():
		_expect(object.transform.is_equal_approx(initial_prop_transforms[object]),
			"Viewer interaction moved a local sample prop")

	if not failures.is_empty():
		for failure: String in failures:
			push_error(failure)
		quit(1)
		return
	print("BATTLESPACE_SHOWCASE_COURTYARD_CHECK_PASSED")
	quit(0)
