"""Netlify operations for deploy-tool."""

import subprocess
from pathlib import Path


def is_linked() -> bool:
    """Check if the current directory is linked to Netlify."""
    result = subprocess.run(
        ["netlify", "status"],
        capture_output=True, text=True, cwd=Path.cwd()
    )
    return result.returncode == 0


def deploy(directory: str = ".", prod: bool = False) -> bool:
    """Deploy to Netlify."""
    cmd = ["netlify", "deploy", f"--dir={directory}"]
    if prod:
        cmd.append("--prod")

    result = subprocess.run(cmd, cwd=Path.cwd())
    return result.returncode == 0
