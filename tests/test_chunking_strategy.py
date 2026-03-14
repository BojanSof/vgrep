from pathlib import Path

from vgrep.indexing.chunking_strategy import create_chunks_for_file
from vgrep.shared.types import ChunkRecord


def test_create_chunks_for_file_prefers_code_chunks_for_code_files(monkeypatch) -> None:
    code_chunk_records = [
        ChunkRecord(
            file_path=Path("src/app.py"),
            start_line=1,
            end_line=3,
            text="def main():\n    return True",
        )
    ]
    fallback_chunk_records = [
        ChunkRecord(
            file_path=Path("src/app.py"),
            start_line=1,
            end_line=1,
            text="fallback chunk",
        )
    ]

    monkeypatch.setattr(
        "vgrep.indexing.chunking_strategy.get_code_parser_for_extension",
        lambda _: object(),
    )
    monkeypatch.setattr(
        "vgrep.indexing.chunking_strategy.create_code_symbol_chunks",
        lambda file_path, file_content, parser: code_chunk_records,
    )
    monkeypatch.setattr(
        "vgrep.indexing.chunking_strategy.create_fixed_size_chunks",
        lambda file_path, file_content: fallback_chunk_records,
    )

    chunk_records = create_chunks_for_file(
        file_path=Path("src/app.py"),
        file_content="def main():\n    return True",
    )

    assert chunk_records == code_chunk_records


def test_create_chunks_for_file_uses_text_chunking_for_markdown(monkeypatch) -> None:
    fallback_chunk_records = [
        ChunkRecord(
            file_path=Path("docs/guide.md"),
            start_line=1,
            end_line=4,
            text="# Guide\n\nSome content",
        )
    ]
    parser_calls: list[str] = []

    def fake_get_code_parser_for_extension(file_extension: str):
        parser_calls.append(file_extension)
        return None

    monkeypatch.setattr(
        "vgrep.indexing.chunking_strategy.get_code_parser_for_extension",
        fake_get_code_parser_for_extension,
    )
    monkeypatch.setattr(
        "vgrep.indexing.chunking_strategy.create_fixed_size_chunks",
        lambda file_path, file_content: fallback_chunk_records,
    )

    chunk_records = create_chunks_for_file(
        file_path=Path("docs/guide.md"),
        file_content="# Guide\n\nSome content",
    )

    assert parser_calls == []
    assert chunk_records == fallback_chunk_records


def test_create_chunks_for_file_falls_back_when_code_parser_is_unavailable(
    monkeypatch,
) -> None:
    fallback_chunk_records = [
        ChunkRecord(
            file_path=Path("src/app.py"),
            start_line=1,
            end_line=2,
            text="def app():\n    return True",
        )
    ]

    monkeypatch.setattr(
        "vgrep.indexing.chunking_strategy.get_code_parser_for_extension",
        lambda _: None,
    )
    monkeypatch.setattr(
        "vgrep.indexing.chunking_strategy.create_fixed_size_chunks",
        lambda file_path, file_content: fallback_chunk_records,
    )

    chunk_records = create_chunks_for_file(
        file_path=Path("src/app.py"),
        file_content="def app():\n    return True",
    )

    assert chunk_records == fallback_chunk_records
