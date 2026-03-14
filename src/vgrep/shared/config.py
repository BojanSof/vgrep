from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class VgrepPaths:
    project_root: Path
    vgrep_directory_name: str = ".vgrep"

    @property
    def data_directory(self) -> Path:
        return self.project_root / self.vgrep_directory_name

    @property
    def chroma_directory(self) -> Path:
        return self.data_directory / "chroma"

