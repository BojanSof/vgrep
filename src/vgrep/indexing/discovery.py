from dataclasses import dataclass, field
from pathlib import Path

import pathspec


@dataclass(frozen=True)
class FileTraversalOptions:
    include_globs: tuple[str, ...] = field(default_factory=tuple)
    exclude_globs: tuple[str, ...] = field(default_factory=tuple)
    include_extensions: tuple[str, ...] = field(default_factory=tuple)


def discover_files_for_indexing(
    target_directory: Path,
    options: FileTraversalOptions | None = None,
) -> list[Path]:
    traversal_options = options or FileTraversalOptions()
    normalized_extensions = {
        extension.lower() for extension in traversal_options.include_extensions
    }
    ignore_matcher = load_ignore_matcher(target_directory=target_directory)
    discovered_files: list[Path] = []

    for file_path in target_directory.rglob("*"):
        if not file_path.is_file():
            continue
        relative_path = file_path.relative_to(target_directory)
        if relative_path.name in {".gitignore", ".vgrepignore"}:
            continue
        if relative_path.parts[0] == ".vgrep":
            continue
        if ignore_matcher.match_file(relative_path.as_posix()):
            continue
        if traversal_options.include_globs and not any(
            relative_path.match(include_pattern)
            for include_pattern in traversal_options.include_globs
        ):
            continue
        if any(
            relative_path.match(exclude_pattern)
            for exclude_pattern in traversal_options.exclude_globs
        ):
            continue
        if normalized_extensions and file_path.suffix.lower() not in normalized_extensions:
            continue
        discovered_files.append(file_path)

    discovered_files.sort()
    return discovered_files


def load_ignore_matcher(target_directory: Path) -> pathspec.PathSpec:
    combined_ignore_patterns: list[str] = []
    for ignore_filename in (".gitignore", ".vgrepignore"):
        ignore_file_path = target_directory / ignore_filename
        if not ignore_file_path.exists():
            continue
        for raw_line in ignore_file_path.read_text(encoding="utf-8").splitlines():
            normalized_line = raw_line.strip()
            if not normalized_line or normalized_line.startswith("#"):
                continue
            combined_ignore_patterns.append(normalized_line)
    return pathspec.PathSpec.from_lines("gitignore", combined_ignore_patterns)
