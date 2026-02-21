"""
WindowsSandboxManager — Isolated code execution via Windows Sandbox.

Dynamically generates a `.wsb` configuration file that maps a host folder
into the sandbox guest OS. A logon command inside the sandbox executes the
task script and writes results back to the shared folder.
"""

from __future__ import annotations

import logging
import os
import subprocess
import textwrap
import time
from typing import Optional

logger = logging.getLogger(__name__)

_PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)
_SANDBOX_IO = os.path.join(_PROJECT_ROOT, "data", "sandbox_io")

# Template for the .wsb XML configuration
_WSB_TEMPLATE = textwrap.dedent("""\
    <Configuration>
        <VGpu>Disable</VGpu>
        <Networking>Disable</Networking>
        <MappedFolders>
            <MappedFolder>
                <HostFolder>{host_folder}</HostFolder>
                <SandboxFolder>C:\\SandboxIO</SandboxFolder>
                <ReadOnly>false</ReadOnly>
            </MappedFolder>
        </MappedFolders>
        <LogonCommand>
            <Command>{logon_command}</Command>
        </LogonCommand>
    </Configuration>
""")


class WindowsSandboxManager:
    """Manages isolated task execution inside Windows Sandbox."""

    def __init__(self, io_dir: str = _SANDBOX_IO) -> None:
        self.io_dir = io_dir
        os.makedirs(self.io_dir, exist_ok=True)
        logger.info("WindowsSandboxManager initialized (io=%s)", self.io_dir)

    def generate_wsb(
        self,
        task_script: str,
        wsb_filename: str = "pyxa_task.wsb",
    ) -> str:
        """Generate a .wsb file that runs the given script inside the sandbox.

        Args:
            task_script: The content of the Python/batch script to execute.
            wsb_filename: Name for the generated .wsb file.

        Returns:
            Absolute path to the generated .wsb file.
        """
        # Write the task script into the shared IO folder
        script_path = os.path.join(self.io_dir, "task_script.bat")
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(task_script)

        # Build logon command that runs the script and writes result
        logon_cmd = (
            "cmd.exe /c "
            "\"C:\\SandboxIO\\task_script.bat > C:\\SandboxIO\\result.txt 2>&1 "
            "&& echo __DONE__ >> C:\\SandboxIO\\result.txt\""
        )

        # Generate the .wsb XML
        wsb_content = _WSB_TEMPLATE.format(
            host_folder=self.io_dir,
            logon_command=logon_cmd,
        )

        wsb_path = os.path.join(self.io_dir, wsb_filename)
        with open(wsb_path, "w", encoding="utf-8") as f:
            f.write(wsb_content)

        logger.info("Generated sandbox config: %s", wsb_path)
        return wsb_path

    def execute(
        self,
        task_script: str,
        timeout: int = 120,
    ) -> Optional[str]:
        """Run a script inside Windows Sandbox and wait for the result.

        Args:
            task_script: Batch/command script content to execute.
            timeout: Max seconds to wait for the sandbox to finish.

        Returns:
            Contents of `result.txt` from the sandbox, or None on failure.
        """
        # Clean previous results
        result_path = os.path.join(self.io_dir, "result.txt")
        if os.path.exists(result_path):
            os.remove(result_path)

        wsb_path = self.generate_wsb(task_script)

        try:
            logger.info("Launching Windows Sandbox…")
            subprocess.Popen(
                ["cmd", "/c", "start", wsb_path],
                shell=True,
            )
        except Exception as exc:
            logger.error("Failed to launch sandbox: %s", exc)
            return None

        # Poll for results
        elapsed = 0
        while elapsed < timeout:
            time.sleep(2)
            elapsed += 2
            if os.path.exists(result_path):
                with open(result_path, "r", encoding="utf-8") as f:
                    content = f.read()
                if "__DONE__" in content:
                    logger.info("Sandbox task completed in %ds.", elapsed)
                    return content.replace("__DONE__", "").strip()

        logger.warning("Sandbox task timed out after %ds.", timeout)
        return None
