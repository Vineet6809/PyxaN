## FloatingController.gd
##
## Levitating Kinematics — procedural sine-wave harmonic oscillation
## with velocity-based tilt.  Attaches to the Avatar MeshInstance3D.
## No rigid body physics; pure transform manipulation.

extends MeshInstance3D

## Oscillation amplitude (units up/down from rest position).
@export var amplitude: float = 0.15

## Oscillation frequency (cycles per second).
@export var frequency: float = 0.8

## Maximum tilt angle (degrees) applied when moving horizontally.
@export var max_tilt_deg: float = 8.0

## Secondary harmonic multiplier for organic feel.
@export var harmonic_ratio: float = 0.35

## Smoothing factor for tilt interpolation.
@export var tilt_lerp_speed: float = 4.0

# --- Internal state ---------------------------------------------------

var _time: float = 0.0
var _rest_y: float = 0.0
var _prev_x: float = 0.0
var _current_tilt: float = 0.0


func _ready() -> void:
	_rest_y = position.y
	_prev_x = position.x


func _process(delta: float) -> void:
	_time += delta

	# --- Vertical: compound sine oscillation -------------------------
	var primary   := sin(_time * frequency * TAU) * amplitude
	var secondary := sin(_time * frequency * TAU * 2.3) * amplitude * harmonic_ratio
	position.y = _rest_y + primary + secondary

	# --- Tilt: velocity-based lean -----------------------------------
	var velocity_x := (position.x - _prev_x) / max(delta, 0.001)
	_prev_x = position.x

	var target_tilt := clamp(velocity_x * 2.0, -1.0, 1.0) * deg_to_rad(max_tilt_deg)
	_current_tilt = lerp(_current_tilt, target_tilt, tilt_lerp_speed * delta)
	rotation.z = _current_tilt

	# --- Subtle breathing scale pulse --------------------------------
	var breath := 1.0 + sin(_time * 1.2 * TAU) * 0.02
	scale = Vector3(breath, breath, breath)
