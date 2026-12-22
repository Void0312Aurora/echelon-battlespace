# SPDX-License-Identifier: Apache-2.0
extends Node3D

@onready var player: AnimationPlayer = $AnimationPlayer


func _ready() -> void:
	var shade := $Import/Lamp.find_child("LampShade", true, false) as Node3D
	if shade == null or not player.has_animation("tilt"):
		push_error("Animation slice missing imported target or clip")
		get_tree().quit(1)
		return
	if player.get_animation("tilt").loop_mode != Animation.LOOP_LINEAR:
		push_error("Animation slice requires its looping clip")
		get_tree().quit(1)
		return
	player.play("tilt")
	# Seek the actual clip at fixed samples, independent of frame rate or display.
	player.seek(0.5, true)
	var positive := shade.rotation.x
	player.seek(1.5, true)
	var negative := shade.rotation.x
	player.seek(0.0, true)
	if not is_equal_approx(positive, 0.22) or not is_equal_approx(negative, -0.22) or not shade.rotation.is_equal_approx(Vector3.ZERO):
		push_error("Animation clip did not drive both expected poses")
		get_tree().quit(1)
		return
	print("BATTLESPACE_REFERENCE_ANIMATION_READY")
