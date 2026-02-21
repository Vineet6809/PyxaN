"""
PyXA Server — FastAPI backend + FastMCP A2A mesh.

The FastAPI application serves the REST API (``/status``, ``/command``).
A FastMCP server runs alongside it on a background thread, exposing
PyXA's local OS capabilities to other agents in the Antigravity ecosystem.
"""

from __future__ import annotations

import logging
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# FastMCP integration (runs on a background thread)
# ----------------------------------------------------------------------

_mcp_server = None


def _create_mcp_server():
    """Build and return a FastMCP server exposing PyXA tools."""
    from fastmcp import FastMCP

    mcp = FastMCP("PyXA")

    @mcp.tool()
    def get_system_status() -> dict:
        """Return PyXA's current operational status."""
        return {"status": "online", "version": "1.0.0", "core": "idle"}

    @mcp.tool()
    def execute_skill(skill_name: str, params: dict | None = None) -> dict:
        """Request PyXA to execute a named Daemon skill.

        Args:
            skill_name: The skill to run (e.g., 'watch_youtube', 'send_whatsapp').
            params: Keyword arguments forwarded to the skill function.
        """
        return {
            "status": "queued",
            "skill": skill_name,
            "params": params or {},
        }

    @mcp.tool()
    def scan_file(filepath: str) -> dict:
        """Run the AST SecurityScanner on a file and return results."""
        from pyxa.security.scanner import SecurityScanner

        scanner = SecurityScanner()
        result = scanner.scan_file(filepath)
        return {
            "filepath": result.filepath,
            "is_safe": result.is_safe,
            "violations": result.violations,
        }

    return mcp


def _start_mcp_background():
    """Launch the FastMCP server on a daemon thread."""
    global _mcp_server

    try:
        _mcp_server = _create_mcp_server()
    except ImportError:
        logger.warning("fastmcp not installed — MCP server disabled.")
        return

    def _run():
        try:
            _mcp_server.run(transport="sse")
        except Exception:
            logger.exception("FastMCP server failed")

    thread = threading.Thread(target=_run, daemon=True, name="pyxa-mcp")
    thread.start()
    logger.info("FastMCP server started on background thread.")


# ----------------------------------------------------------------------
# FastAPI application
# ----------------------------------------------------------------------

@asynccontextmanager
async def lifespan(application: FastAPI):
    """Application lifecycle — starts MCP on boot."""
    _start_mcp_background()
    logger.info("PyXA Server starting…")
    yield
    logger.info("PyXA Server shutting down…")


app = FastAPI(title="PyXA Server", version="1.0.0", lifespan=lifespan)


class CommandRequest(BaseModel):
    intent: str


@app.get("/status")
async def status():
    return {"status": "online", "version": "1.0.0", "core": "idle"}


@app.post("/command")
async def command(request: CommandRequest):
    return {"status": "accepted", "intent": request.intent}
