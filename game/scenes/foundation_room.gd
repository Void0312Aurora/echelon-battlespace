# SPDX-License-Identifier: Apache-2.0
extends Node3D


func _ready() -> void:
	# A bounded startup witness after the checked-in main scene enters the tree.
	print("BATTLESPACE_FOUNDATION_READY")
	var args := OS.get_cmdline_user_args()
	if not args.has("--capture-frame"):
		return
	if args.size() != 2 or args[0] != "--capture-frame":
		push_error("Expected --capture-frame PATH")
		get_tree().quit(1)
		return
	_capture_frame(args[1])


func _capture_frame(path: String) -> void:
	# Explicit desktop qualification mode; ordinary startup is unchanged.
	var backend := DisplayServer.get_name()
	if backend.to_lower() == "headless":
		push_error("Graphical capture requires a real display backend")
		get_tree().quit(1)
		return
	# Wait for the parent fixture's setup and two completed rendering frames.
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	if image == null or image.is_empty() or image.get_width() < 32 or image.get_height() < 32:
		push_error("Graphical capture returned no usable viewport image")
		get_tree().quit(1)
		return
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
		push_error("Graphical capture was uniform or could not be saved")
		get_tree().quit(1)
		return
	print(JSON.stringify({
		"display_backend": backend,
		"renderer": RenderingServer.get_current_rendering_method(),
		"adapter": RenderingServer.get_video_adapter_name(),
		"width": image.get_width(),
		"height": image.get_height()
	}))
	print("BATTLESPACE_GRAPHICS_FRAME_CAPTURED")
	get_tree().quit(0)
