# SPDX-License-Identifier: Apache-2.0
extends Node3D
## A bounded, local visual sample. Scene nodes are not authoritative world objects.

const FOCUS := Vector3(0.0, 0.25, 0.0)
const DISTANCE := 18.0
const ELEVATION := 42.0
const DEFAULT_YAW := 28.0
const MIN_YAW := -35.0
const MAX_YAW := 65.0
const DEFAULT_SIZE := 9.0
const MIN_SIZE := 6.5
const MAX_SIZE := 12.5
const ROTATION_PER_PIXEL := 0.24
const ZOOM_STEP := 0.8
const PICK_LAYER := 1

@onready var camera: Camera3D = $Camera
@onready var props: Node3D = $Props
@onready var selection_cue: MeshInstance3D = $SelectionCue
@onready var selection_label: Label = $Overlay/SelectionPanel/Margin/Rows/Selection
@onready var clear_button: Button = $Overlay/SelectionPanel/Margin/Rows/Clear

var _yaw: float = DEFAULT_YAW
var _view_size: float = DEFAULT_SIZE
var _pending_pick: bool = false
var _pick_origin: Vector3
var _pick_end: Vector3


func _ready() -> void:
	clear_button.pressed.connect(_clear_selection)
	_apply_view()
	_clear_selection()
	print("BATTLESPACE_SHOWCASE_COURTYARD_READY")


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_LEFT:
				# Preserve the clicked view if it changes before the next physics step.
				_pick_origin = camera.project_ray_origin(event.position)
				_pick_end = _pick_origin + camera.project_ray_normal(event.position) * camera.far
				_pending_pick = true
			MOUSE_BUTTON_WHEEL_UP:
				_view_size = clampf(_view_size - ZOOM_STEP, MIN_SIZE, MAX_SIZE)
				_apply_view()
			MOUSE_BUTTON_WHEEL_DOWN:
				_view_size = clampf(_view_size + ZOOM_STEP, MIN_SIZE, MAX_SIZE)
				_apply_view()
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
		_yaw = clampf(_yaw - event.relative.x * ROTATION_PER_PIXEL, MIN_YAW, MAX_YAW)
		_apply_view()
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_ESCAPE:
				_clear_selection()
			KEY_R:
				_yaw = DEFAULT_YAW
				_view_size = DEFAULT_SIZE
				_apply_view()


func _physics_process(_delta: float) -> void:
	if not _pending_pick:
		return
	_pending_pick = false
	var query := PhysicsRayQueryParameters3D.create(_pick_origin, _pick_end, PICK_LAYER)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	var object := hit.get("collider") as StaticBody3D
	if object != null and object.get_parent() == props:
		selection_label.text = "Selected: " + String(object.name)
		selection_cue.global_position = object.global_position + Vector3(0.0, 0.05, 0.0)
		selection_cue.visible = true
		clear_button.disabled = false
	else:
		_clear_selection()


func _clear_selection() -> void:
	_pending_pick = false
	selection_label.text = "No object selected"
	selection_cue.visible = false
	clear_button.disabled = true


func _apply_view() -> void:
	var yaw := deg_to_rad(_yaw)
	var elevation := deg_to_rad(ELEVATION)
	var horizontal := cos(elevation)
	var offset := Vector3(sin(yaw) * horizontal, sin(elevation), cos(yaw) * horizontal)
	camera.position = FOCUS + offset * DISTANCE
	camera.look_at(FOCUS, Vector3.UP)
	camera.size = _view_size
