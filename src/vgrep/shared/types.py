from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ChunkRecord:
    file_path: Path
    start_line: int
    end_line: int
    text: str


@dataclass(frozen=True)
class SearchResultRecord:
    file_path: Path
    start_line: int
    end_line: int
    text: str
    score: float

