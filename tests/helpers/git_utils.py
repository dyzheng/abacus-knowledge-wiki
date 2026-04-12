"""Git operations wrapper for drift detection."""

import subprocess
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, List
import hashlib
import json


@dataclass
class GitStatus:
    """Git repository status."""
    head_commit: str
    head_short: str
    has_changes: bool
    changed_files: List[str]


class GitUtils:
    """Git operations wrapper."""

    def __init__(self, repo_path: Path):
        self.repo_path = repo_path

    def run_git(self, args: List[str]) -> str:
        """Run git command and return output."""
        result = subprocess.run(
            ["git"] + args,
            cwd=self.repo_path,
            capture_output=True,
            text=True
        )
        return result.stdout.strip()

    def get_status(self) -> GitStatus:
        """Get current git status."""
        head = self.run_git(["rev-parse", "HEAD"])
        head_short = self.run_git(["rev-parse", "--short", "HEAD"])
        
        status_output = self.run_git(["status", "--porcelain"])
        has_changes = bool(status_output)
        changed_files = [line[3:] for line in status_output.split("\n") if line]
        
        return GitStatus(
            head_commit=head,
            head_short=head_short,
            has_changes=has_changes,
            changed_files=changed_files
        )

    def get_submodule_status(self, submodule_path: str) -> Optional[GitStatus]:
        """Get git status for a submodule."""
        submodule_full = self.repo_path / submodule_path
        if not submodule_full.exists():
            return None
        
        return GitUtils(submodule_full).get_status()

    def get_file_hash(self, file_path: Path) -> str:
        """Compute SHA256 hash of file."""
        if not file_path.exists():
            return ""
        content = file_path.read_bytes()
        return hashlib.sha256(content).hexdigest()

    def get_file_mtime(self, file_path: Path) -> float:
        """Get file modification time."""
        if not file_path.exists():
            return 0.0
        return file_path.stat().st_mtime

    def load_compile_state(self, state_path: Path) -> dict:
        """Load compile state JSON."""
        if not state_path.exists():
            return {}
        return json.loads(state_path.read_text())

    def save_compile_state(self, state_path: Path, state: dict):
        """Save compile state JSON."""
        state_path.write_text(json.dumps(state, indent=2))