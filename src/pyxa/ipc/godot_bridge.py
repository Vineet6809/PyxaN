"""
NervousSystem — Sub-5ms TCP publisher for Python → Godot IPC.

Publishes JSON-serialised state updates over a raw TCP socket on
``127.0.0.1:5555``.  Nagle's algorithm is disabled (``TCP_NODELAY``)
so that every ``send_state()`` call flushes immediately, keeping
latency well under 5 ms on loopback.
"""

from __future__ import annotations

import json
import logging
import socket
import threading
from typing import Any, Optional

logger = logging.getLogger(__name__)

_DEFAULT_HOST = "127.0.0.1"
_DEFAULT_PORT = 5555


class NervousSystem:
    """TCP publisher that streams state updates to the Godot sidecar.

    The server accepts a single client (the Godot ``TCPSubscriber``).
    Each message is a UTF-8 JSON line terminated by ``\\n``.
    """

    def __init__(
        self,
        host: str = _DEFAULT_HOST,
        port: int = _DEFAULT_PORT,
    ) -> None:
        self._host = host
        self._port = port
        self._server_sock: Optional[socket.socket] = None
        self._client_sock: Optional[socket.socket] = None
        self._lock = threading.Lock()
        self._running = False

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Bind, listen, and accept connections on a background thread."""
        self._server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server_sock.bind((self._host, self._port))
        self._server_sock.listen(1)
        self._server_sock.settimeout(1.0)  # Allow clean shutdown checks
        self._running = True

        thread = threading.Thread(
            target=self._accept_loop, daemon=True, name="nervous-system"
        )
        thread.start()
        logger.info(
            "NervousSystem listening on %s:%d", self._host, self._port
        )

    def stop(self) -> None:
        """Shut down the server and disconnect the client."""
        self._running = False
        with self._lock:
            if self._client_sock:
                try:
                    self._client_sock.close()
                except OSError:
                    pass
                self._client_sock = None
        if self._server_sock:
            try:
                self._server_sock.close()
            except OSError:
                pass
            self._server_sock = None
        logger.info("NervousSystem stopped.")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def send_state(self, category: str, data: dict[str, Any]) -> bool:
        """Serialize *data* as JSON and push it to the Godot client.

        Returns ``True`` if the message was sent, ``False`` otherwise.
        """
        payload = json.dumps({"category": category, **data}) + "\n"
        with self._lock:
            if self._client_sock is None:
                logger.debug("No Godot client connected — dropping message.")
                return False
            try:
                self._client_sock.sendall(payload.encode("utf-8"))
                return True
            except (BrokenPipeError, ConnectionResetError, OSError) as exc:
                logger.warning("Client disconnected: %s", exc)
                self._client_sock = None
                return False

    @property
    def is_connected(self) -> bool:
        with self._lock:
            return self._client_sock is not None

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _accept_loop(self) -> None:
        """Block-wait for a single Godot client connection."""
        while self._running:
            try:
                client, addr = self._server_sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break

            # Disable Nagle's algorithm for sub-5ms latency.
            client.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

            with self._lock:
                # Replace any stale connection.
                if self._client_sock:
                    try:
                        self._client_sock.close()
                    except OSError:
                        pass
                self._client_sock = client

            logger.info("Godot client connected from %s:%d", *addr)
