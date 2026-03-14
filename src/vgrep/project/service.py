from pathlib import Path

from vgrep.project.interfaces import ProjectInitializationService
from vgrep.shared.config import VgrepPaths


class LocalProjectInitializationService(ProjectInitializationService):
    def initialize(self, project_root: Path) -> Path:
        vgrep_paths = VgrepPaths(project_root=project_root)
        vgrep_paths.data_directory.mkdir(parents=True, exist_ok=True)
        vgrep_paths.chroma_directory.mkdir(parents=True, exist_ok=True)
        return vgrep_paths.data_directory
