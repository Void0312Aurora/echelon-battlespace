# SPDX-License-Identifier: Apache-2.0
extends Node3D

const VIEW_A := Vector3(7.0, 5.0, 8.0)
const VIEW_B := Vector3(-7.0, 5.0, 8.0)
const FOCUS := Vector3(0.0, 0.75, 0.0)

@onready var camera: Camera3D = $Import/Room/Camera3D
@onready var label: Label = $Controls/Panel/Rows/Selection
@onready var view_button: Button = $Controls/Panel/Rows/Buttons/View
@onready var lamp_button: Button = $Controls/Panel/Rows/Buttons/Lamp
@onready var sphere_button: Button = $Controls/Panel/Rows/Buttons/Sphere
@onready var lamp: Node3D = $Import/Lamp
@onready var sphere: Node3D = $Import/Room/Sphere

var alternate_view: bool = false
var selected: Node3D


func _ready() -> void:
	view_button.pressed.connect(_change_view)
	lamp_button.pressed.connect(_select.bind(lamp, "Lamp"))
	sphere_button.pressed.connect(_select.bind(sphere, "Sphere"))
	_apply_view()
	lamp_button.pressed.emit()
	var first_position := camera.position
	view_button.pressed.emit()
	sphere_button.pressed.emit()
	if selected != sphere or label.text != "Selected: Sphere" or camera.position.is_equal_approx(first_position):
		push_error("Reference inspection controls did not update camera and selection")
		get_tree().quit(1)
		return
	view_button.pressed.emit()
	lamp_button.pressed.emit()
	if selected != lamp or label.text != "Selected: Lamp" or not camera.position.is_equal_approx(first_position):
		push_error("Reference inspection controls did not restore their initial state")
		get_tree().quit(1)
		return
	print("BATTLESPACE_REFERENCE_INSPECTION_READY")


func _change_view() -> void:
	alternate_view = not alternate_view
	_apply_view()


func _apply_view() -> void:
	camera.position = VIEW_B if alternate_view else VIEW_A
	camera.look_at(FOCUS, Vector3.UP)


func _select(object: Node3D, name_text: String) -> void:
	selected = object
	label.text = "Selected: " + name_text
