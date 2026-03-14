from pathlib import Path
from typing import Protocol


class IndexService(Protocol):
    def build_index(self, target_directory: Path) -> int:
        """Index supported files and return number of indexed chunks."""

