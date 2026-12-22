# SPDX-License-Identifier: Apache-2.0
extends SceneTree
## Independent headless check of the local viewer, not a graphical/hardware receipt.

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
