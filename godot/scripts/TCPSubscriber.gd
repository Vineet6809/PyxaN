## TCPSubscriber.gd
##
## Lightweight StreamPeerTCP client that connects to the Python
## NervousSystem on 127.0.0.1:5555, reads newline-delimited JSON
## payloads, and modifies the Avatar's visual state accordingly.
##
## State categories:
##   "thinking"  → Blue emission
##   "auditing"  → Orange emission
##   "listening" → Green emission
##   "idle"      → Default soft blue
##   "error"     → Red emission

extends Node

## Address of the Python NervousSystem TCP publisher.
@export var host: String = "127.0.0.1"
@export var port: int = 5555

## How often to attempt reconnection (seconds).
@export var reconnect_interval: float = 2.0

# --- State colours ----------------------------------------------------

const STATE_COLORS: Dictionary = {
	"thinking":  Color(0.15, 0.4, 1.0, 1.0),   # Blue
	"auditing":  Color(1.0, 0.55, 0.1, 1.0),    # Orange
	"listening": Color(0.1, 0.9, 0.3, 1.0),     # Green
	"idle":      Color(0.2, 0.6, 1.0, 1.0),     # Default soft blue
	"error":     Color(1.0, 0.15, 0.15, 1.0),   # Red
}

# --- Internal state ---------------------------------------------------

var _tcp: StreamPeerTCP = StreamPeerTCP.new()
var _connected: bool = false
var _buffer: String = ""
var _reconnect_timer: float = 0.0
var _avatar: MeshInstance3D = null


func _ready() -> void:
	_avatar = get_node_or_null("../Avatar")
	_attempt_connect()


func _process(delta: float) -> void:
	_tcp.poll()

	var status := _tcp.get_status()

	if status == StreamPeerTCP.STATUS_CONNECTED:
		if not _connected:
			_connected = true
			print("[TCPSubscriber] Connected to NervousSystem.")
		_read_data()

	elif status == StreamPeerTCP.STATUS_NONE or status == StreamPeerTCP.STATUS_ERROR:
		if _connected:
			_connected = false
			print("[TCPSubscriber] Disconnected.")
		_reconnect_timer += delta
		if _reconnect_timer >= reconnect_interval:
			_reconnect_timer = 0.0
			_attempt_connect()


func _attempt_connect() -> void:
	_tcp.disconnect_from_host()
	var err := _tcp.connect_to_host(host, port)
	if err != OK:
		print("[TCPSubscriber] Connection attempt failed: ", err)


func _read_data() -> void:
	var available := _tcp.get_available_bytes()
	if available <= 0:
		return

	var data := _tcp.get_utf8_string(available)
	_buffer += data

	# Process complete lines (newline-delimited JSON).
	while "\n" in _buffer:
		var idx := _buffer.find("\n")
		var line := _buffer.substr(0, idx).strip_edges()
		_buffer = _buffer.substr(idx + 1)

		if line.length() > 0:
			_process_message(line)


func _process_message(json_str: String) -> void:
	var json := JSON.new()
	var err := json.parse(json_str)
	if err != OK:
		print("[TCPSubscriber] JSON parse error: ", json.get_error_message())
		return

	var msg: Dictionary = json.data
	var category: String = msg.get("category", "idle")

	# Apply the state colour to the Avatar's material.
	if _avatar and _avatar.mesh:
		var mat: StandardMaterial3D = _avatar.get_surface_override_material(0)
		if mat:
			var color: Color = STATE_COLORS.get(category, STATE_COLORS["idle"])
			mat.emission = color
			mat.albedo_color = Color(color.r, color.g, color.b, 0.9)

	print("[TCPSubscriber] State: ", category, " | Data: ", msg)
