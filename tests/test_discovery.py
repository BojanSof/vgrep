from pathlib import Path

from vgrep.indexing.discovery import FileTraversalOptions, discover_files_for_indexing


def test_discover_files_respects_ignore_files(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text("ignored.py\n", encoding="utf-8")
    (tmp_path / ".vgrepignore").write_text("notes/**\n", encoding="utf-8")
    (tmp_path / "ignored.py").write_text("ignored", encoding="utf-8")
    (tmp_path / "main.py").write_text("print('ok')", encoding="utf-8")
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "todo.md").write_text("todo", encoding="utf-8")

    discovered_paths = discover_files_for_indexing(target_directory=tmp_path)

    assert discovered_paths == [tmp_path / "main.py"]


def test_discover_files_applies_include_exclude_and_extension_filters(
    tmp_path: Path,
) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "src" / "engine.py").write_text("class Engine: ...", encoding="utf-8")
    (tmp_path / "src" / "engine_test.py").write_text("def test_engine(): ...", encoding="utf-8")
    (tmp_path / "docs" / "overview.md").write_text("# Overview", encoding="utf-8")

    traversal_options = FileTraversalOptions(
        include_globs=("src/**",),
        exclude_globs=("*_test.py",),
        include_extensions=(".py",),
    )

    discovered_paths = discover_files_for_indexing(
        target_directory=tmp_path,
        options=traversal_options,
    )

    assert discovered_paths == [tmp_path / "src" / "engine.py"]
