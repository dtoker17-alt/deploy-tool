"""Git operations for deploy-tool."""

import subprocess
from pathlib import Path


def get_git_root() -> Path:
    """Find the git repository root."""
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, cwd=Path.cwd()
    )
    if result.returncode != 0:
        raise RuntimeError("Not inside a git repository")
    return Path(result.stdout.strip())


def has_remote() -> bool:
    """Check if a git remote is configured."""
    result = subprocess.run(
        ["git", "remote", "-v"],
        capture_output=True, text=True, cwd=get_git_root()
    )
    return result.returncode == 0 and bool(result.stdout.strip())


def get_branch() -> str:
    """Get current branch name."""
    result = subprocess.run(
        ["git", "branch", "--show-current"],
        capture_output=True, text=True, cwd=get_git_root()
    )
    return result.stdout.strip() or "(detached)"


def has_changes() -> bool:
    """Check if there are uncommitted changes."""
    result = subprocess.run(
        ["git", "status", "--short"],
        capture_output=True, text=True, cwd=get_git_root()
    )
    return bool(result.stdout.strip())


def stage_all() -> bool:
    """Stage all changes."""
    result = subprocess.run(
        ["git", "add", "-A"],
        capture_output=True, text=True, cwd=get_git_root()
    )
    return result.returncode == 0
