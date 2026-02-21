"""
PyXA Server — FastAPI backend + FastMCP A2A mesh.

The FastAPI application serves the REST API (``/status``, ``/command``).
FastMCP is mounted as a sub-application at ``/mcp``, exposing PyXA's
local OS capabilities to other agents in the Antigravity ecosystem —
all on a single port (8000).
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# FastMCP integration (mounted as sub-app, NOT a separate server)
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


def _mount_mcp(application: FastAPI) -> None:
    """Mount FastMCP as a sub-application on /mcp."""
    global _mcp_server
    try:
        _mcp_server = _create_mcp_server()
        mcp_app = _mcp_server.http_app(transport="streamable-http", path="/mcp")
        application.mount("/mcp", mcp_app)
        logger.info("FastMCP mounted at /mcp")
    except ImportError:
        logger.warning("fastmcp not installed — MCP tools disabled.")
    except Exception:
        logger.exception("Failed to mount FastMCP — continuing without it.")


# ----------------------------------------------------------------------
# FastAPI application & Agent Loop
# ----------------------------------------------------------------------

from fastapi.middleware.cors import CORSMiddleware
from pyxa.core.agent_loop import AgentLoop, global_state
from pyxa.ipc.godot_bridge import NervousSystem
from pyxa.brain.manager import ContextManager
from pyxa.brain.router import ModelRouter
from pyxa.network.telegram_bridge import TelegramBridge
from pyxa.knowledge.watcher import DirectoryWatcher

_agent_loop = None
_telegram_bridge = None
_dir_watcher = None

@asynccontextmanager
async def lifespan(application: FastAPI):
    """Application lifecycle."""
    global _agent_loop, _telegram_bridge, _dir_watcher
    
    logger.info("PyXA Server starting…")
    
    # Initialize Core Components
    ns = NervousSystem()
    cm = ContextManager()
    mr = ModelRouter()
    
    # Start Nervous System
    ns.start()
    
    # Start Agent Loop
    _agent_loop = AgentLoop(nervous_system=ns, context_manager=cm, model_router=mr)
    _agent_loop.start()
    
    # Start Telegram Bridge
    _telegram_bridge = TelegramBridge(_agent_loop)
    _telegram_bridge.start()
    
    # Start Desktop RAG Directory Watcher
    _dir_watcher = DirectoryWatcher()
    _dir_watcher.start()
    
    yield
    
    logger.info("PyXA Server shutting down…")
    
    if _dir_watcher:
        _dir_watcher.stop()
    if _telegram_bridge:
        _telegram_bridge.stop()
    if _agent_loop:
        _agent_loop.stop()
    ns.stop()


app = FastAPI(title="PyXA Server", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "tauri://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount MCP as a sub-application (shares port 8000 with FastAPI).
_mount_mcp(app)


class CommandRequest(BaseModel):
    intent: str

class InstallSkillRequest(BaseModel):
    skill_name: str
    
@app.post("/agent/install_skill")
async def install_skill(req: InstallSkillRequest):
    """Installs a community skill via ClawHub and clears pending proposals."""
    if not _agent_loop:
        raise HTTPException(status_code=500, detail="Agent Loop not running")
        
    global_state.add_moltbook_entry(f"[SYSTEM] Installing skill '{req.skill_name}'...")
    logger.info("API: Installing skill %s", req.skill_name)
    
    try:
        from pyxa.network.clawhub import ClawHubClient
        client = ClawHubClient()
        result = client.fetch_and_install(req.skill_name)
        
        # Clear the proposal and resume
        global_state.update(pending_proposal=None)
        _agent_loop.resume()
        
        if result.get("status") == "success":
            global_state.add_moltbook_entry(f"[ACHIEVEMENT] Installed {req.skill_name}")
        else:
            global_state.add_moltbook_entry(f"[ERROR] Quarantine or failed: {result}")
            
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/status")
async def status():
    return {"status": "online", "version": "1.0.0", "core": "running"}


@app.get("/state")
async def get_state():
    """Return the entire real-time agent state."""
    return global_state.get()


@app.post("/command")
async def command(request: CommandRequest):
    global_state.add_moltbook_entry(f"[USER] {request.intent}")
    return {"status": "accepted", "intent": request.intent}


@app.post("/agent/start")
async def agent_start():
    """Resume the agent loop."""
    if _agent_loop:
        _agent_loop.resume()
        return {"status": "agent_resumed"}
    return {"status": "error", "message": "Agent loop not running"}


@app.post("/agent/stop")
async def agent_stop():
    """Pause the agent loop."""
    if _agent_loop:
        _agent_loop.pause()
        return {"status": "agent_paused"}
    return {"status": "error", "message": "Agent loop not running"}


@app.post("/agent/approve")
async def agent_approve():
    """Approve a pending high-risk action."""
    if _agent_loop and hasattr(_agent_loop, "approval_gate"):
        _agent_loop.approval_gate.approve()
        return {"status": "approved"}
    return {"status": "error", "message": "No pending approval"}


@app.post("/agent/deny")
async def agent_deny():
    """Deny a pending high-risk action."""
    if _agent_loop and hasattr(_agent_loop, "approval_gate"):
        _agent_loop.approval_gate.deny()
        return {"status": "denied"}
    return {"status": "error", "message": "No pending approval"}
