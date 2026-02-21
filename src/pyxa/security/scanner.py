"""
SecurityScanner — AST-based zero-trust skill quarantine.

Statically analyses Python source files for risky imports and
dangerous patterns.  Files downloaded from external sources that
violate the security policy are moved into a quarantine directory
instead of being executed.
"""

from __future__ import annotations

import ast
import logging
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Imports considered dangerous in untrusted code.
RISKY_MODULES: frozenset[str] = frozenset(
    {
        "os",
        "subprocess",
        "ctypes",
        "socket",
        "shutil",
        "sys",
        "importlib",
        "pickle",
        "marshal",
        "shelve",
        "multiprocessing",
        "signal",
        "webbrowser",
    }
)

# Built-in functions that can execute arbitrary code.
RISKY_BUILTINS: frozenset[str] = frozenset(
    {"exec", "eval", "compile", "__import__"}
)

QUARANTINE_DIR = Path("data/quarantine")


@dataclass
class ScanResult:
    """Result of a security scan on a Python file."""

    filepath: str
    is_safe: bool
    violations: list[str] = field(default_factory=list)
    risky_imports: list[str] = field(default_factory=list)
    risky_calls: list[str] = field(default_factory=list)

    def summary(self) -> str:
        if self.is_safe:
            return f"✓ SAFE: {self.filepath}"
        lines = [f"✗ UNSAFE: {self.filepath}"]
        for v in self.violations:
            lines.append(f"  - {v}")
        return "\n".join(lines)


class SecurityScanner:
    """AST-based static analyser for untrusted Python files."""

    def __init__(
        self,
        extra_risky_modules: Optional[set[str]] = None,
        quarantine_dir: Optional[Path] = None,
    ) -> None:
        self._risky_modules = RISKY_MODULES | (extra_risky_modules or set())
        self._quarantine_dir = quarantine_dir or QUARANTINE_DIR

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def scan_file(self, filepath: str | Path) -> ScanResult:
        """Parse *filepath* and return a ScanResult."""
        filepath = Path(filepath)
        result = ScanResult(filepath=str(filepath), is_safe=True)

        if not filepath.exists():
            result.is_safe = False
            result.violations.append("File does not exist.")
            return result

        if filepath.suffix != ".py":
            result.is_safe = False
            result.violations.append(f"Not a Python file: {filepath.suffix}")
            return result

        try:
            source = filepath.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(filepath))
        except SyntaxError as exc:
            result.is_safe = False
            result.violations.append(f"SyntaxError: {exc}")
            return result

        self._check_imports(tree, result)
        self._check_calls(tree, result)

        result.is_safe = len(result.violations) == 0
        logger.info(result.summary())
        return result

    def scan_and_quarantine(self, filepath: str | Path) -> ScanResult:
        """Scan a file; if unsafe, move it to quarantine."""
        result = self.scan_file(filepath)
        if not result.is_safe:
            self._quarantine(Path(filepath))
        return result

    # ------------------------------------------------------------------
    # AST visitors
    # ------------------------------------------------------------------

    def _check_imports(self, tree: ast.AST, result: ScanResult) -> None:
        """Walk the AST for ``import`` and ``from … import`` nodes."""
        for node in ast.walk(tree):
            # import os, subprocess
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_module = alias.name.split(".")[0]
                    if root_module in self._risky_modules:
                        msg = (
                            f"Line {node.lineno}: risky import `{alias.name}`"
                        )
                        result.violations.append(msg)
                        result.risky_imports.append(alias.name)

            # from os import path
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    root_module = node.module.split(".")[0]
                    if root_module in self._risky_modules:
                        msg = (
                            f"Line {node.lineno}: risky import "
                            f"`from {node.module} import ...`"
                        )
                        result.violations.append(msg)
                        result.risky_imports.append(node.module)

    def _check_calls(self, tree: ast.AST, result: ScanResult) -> None:
        """Walk the AST for calls to dangerous builtins like exec/eval."""
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func_name: str | None = None

                if isinstance(node.func, ast.Name):
                    func_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    func_name = node.func.attr

                if func_name and func_name in RISKY_BUILTINS:
                    msg = (
                        f"Line {node.lineno}: risky builtin call `{func_name}()`"
                    )
                    result.violations.append(msg)
                    result.risky_calls.append(func_name)

    # ------------------------------------------------------------------
    # Quarantine
    # ------------------------------------------------------------------

    def _quarantine(self, filepath: Path) -> None:
        """Move the unsafe file into the quarantine directory."""
        self._quarantine_dir.mkdir(parents=True, exist_ok=True)
        dest = self._quarantine_dir / filepath.name

        # Avoid overwriting a previously quarantined file.
        counter = 0
        while dest.exists():
            counter += 1
            dest = self._quarantine_dir / f"{filepath.stem}_{counter}{filepath.suffix}"

        shutil.move(str(filepath), str(dest))
        logger.warning(
            "QUARANTINED: %s → %s",
            filepath,
            dest,
        )
