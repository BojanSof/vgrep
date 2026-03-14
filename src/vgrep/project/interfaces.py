from pathlib import Path
from typing import Protocol


class ProjectInitializationService(Protocol):
    def initialize(self, project_root: Path) -> Path:
        """Create and return the vgrep data directory path."""

