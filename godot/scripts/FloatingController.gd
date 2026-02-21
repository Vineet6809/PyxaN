## FloatingController.gd
## Procedural "Levitating Kinematics" — sine-wave harmonic oscillation
## and velocity-based tilt to make the Avatar float seamlessly
## without rigid body physics.

extends MeshInstance3D

## Amplitude of the vertical float oscillation (meters).
@export var float_amplitude: float = 0.15
## Speed of the primary sine-wave cycle.
@export var float_speed: float = 1.8
## Secondary harmonic multiplier for organic feel.
@export var harmonic_ratio: float = 0.3
## Maximum tilt angle (degrees) when the avatar moves vertically.
@export var tilt_max_deg: float = 8.0
## Damping factor for the tilt spring.
@export var tilt_damping: float = 5.0

var _base_y: float = 0.0
var _time: float = 0.0
var _prev_y: float = 0.0
var _current_tilt: float = 0.0


func _ready() -> void:
	_base_y = position.y
	_prev_y = position.y


func _process(delta: float) -> void:
	_time += delta

	# --- Primary sine wave + secondary harmonic ---
	var primary = sin(_time * float_speed * TAU) * float_amplitude
	var secondary = sin(_time * float_speed * TAU * 2.0) * float_amplitude * harmonic_ratio
	var new_y = _base_y + primary + secondary

	# --- Velocity-based tilt ---
	var velocity_y = (new_y - _prev_y) / max(delta, 0.0001)
	var target_tilt = clampf(velocity_y * 2.0, -deg_to_rad(tilt_max_deg), deg_to_rad(tilt_max_deg))
	_current_tilt = lerp(_current_tilt, target_tilt, delta * tilt_damping)

	# Apply position
	position.y = new_y

	# Apply tilt around Z axis for a gentle sway
	rotation.z = _current_tilt

	# Slow idle spin around Y
	rotation.y += delta * 0.3

	_prev_y = new_y
