## TCPSubscriber.gd
## Lightweight StreamPeerTCP client that connects to the Python
## NervousSystem on 127.0.0.1:5555, reads JSON payloads, and
## modifies the Avatar's material color based on agent state.

extends Node3D

const HOST: String = "127.0.0.1"
const PORT: int = 5555
const RECONNECT_INTERVAL: float = 3.0

## State → Color mapping (matches OODA-V cycle)
var STATE_COLORS: Dictionary = {
	"listening":         Color(0.2, 0.8, 0.4, 1.0),   # Green
	"thinking":          Color(0.2, 0.5, 1.0, 1.0),   # Blue
	"executing":         Color(0.9, 0.6, 0.1, 1.0),   # Orange
	"auditing":          Color(1.0, 0.4, 0.1, 1.0),   # Deep Orange
	"awaiting_approval": Color(1.0, 0.85, 0.0, 1.0),  # Yellow
	"error":             Color(1.0, 0.15, 0.15, 1.0),  # Red
	"idle":              Color(0.5, 0.5, 0.5, 1.0),   # Gray
}

var _tcp: StreamPeerTCP = StreamPeerTCP.new()
var _connected: bool = false
var _reconnect_timer: float = 0.0
var _buffer: String = ""


func _ready() -> void:
	_attempt_connect()


func _process(delta: float) -> void:
	_tcp.poll()

	var status = _tcp.get_status()

	if status == StreamPeerTCP.STATUS_CONNECTED:
		if not _connected:
			_connected = true
			print("[TCPSubscriber] Connected to NervousSystem.")
		_read_data()

	elif status == StreamPeerTCP.STATUS_NONE or status == StreamPeerTCP.STATUS_ERROR:
		if _connected:
			_connected = false
			print("[TCPSubscriber] Disconnected from NervousSystem.")
		_reconnect_timer += delta
		if _reconnect_timer >= RECONNECT_INTERVAL:
			_reconnect_timer = 0.0
			_attempt_connect()


func _attempt_connect() -> void:
	_tcp.disconnect_from_host()
	_tcp = StreamPeerTCP.new()
	var err = _tcp.connect_to_host(HOST, PORT)
	if err != OK:
		print("[TCPSubscriber] Connection attempt failed (error %d). Retrying..." % err)


func _read_data() -> void:
	var available = _tcp.get_available_bytes()
	if available <= 0:
		return

	var data = _tcp.get_utf8_string(available)
	_buffer += data

	# Process complete JSON lines (newline-delimited)
	while "\n" in _buffer:
		var idx = _buffer.find("\n")
		var line = _buffer.substr(0, idx).strip_edges()
		_buffer = _buffer.substr(idx + 1)

		if line.length() == 0:
			continue

		var json_parser = JSON.new()
		var parse_result = json_parser.parse(line)
		if parse_result != OK:
			print("[TCPSubscriber] JSON parse error: ", json_parser.get_error_message())
			continue

		var payload = json_parser.data
		_handle_payload(payload)


func _handle_payload(payload: Dictionary) -> void:
	var category = payload.get("category", "")

	# Apply color change based on state category
	if category in STATE_COLORS:
		var target_color: Color = STATE_COLORS[category]
		_set_avatar_color(target_color)


func _set_avatar_color(color: Color) -> void:
	var avatar = get_node_or_null("Avatar")
	if avatar == null:
		return

	var mat = avatar.get_surface_override_material(0)
	if mat == null:
		return

	# Clone to avoid shared resource issues
	if not mat.resource_local_to_scene:
		mat = mat.duplicate()
		avatar.set_surface_override_material(0, mat)

	mat.albedo_color = color
	mat.emission = color * 0.5
