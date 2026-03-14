from pathlib import Path

import pytest

from vgrep.indexing.chunking import create_fixed_size_chunks


def test_create_fixed_size_chunks_returns_expected_chunk_count() -> None:
    file_content = "abcdefghijklmnopqrstuvwxyz"

    chunk_records = create_fixed_size_chunks(
        file_path=Path("sample.txt"),
        file_content=file_content,
        max_chunk_characters=10,
        chunk_overlap_characters=2,
    )

    assert len(chunk_records) == 3
    assert chunk_records[0].text == "abcdefghij"
    assert chunk_records[1].text == "ijklmnopqr"
    assert chunk_records[2].text == "qrstuvwxyz"


def test_create_fixed_size_chunks_captures_line_metadata() -> None:
    file_content = "line 1\nline 2\nline 3\nline 4"

    chunk_records = create_fixed_size_chunks(
        file_path=Path("sample.txt"),
        file_content=file_content,
        max_chunk_characters=12,
        chunk_overlap_characters=2,
    )

    assert chunk_records[0].start_line == 1
    assert chunk_records[0].end_line == 2
    assert chunk_records[1].start_line <= chunk_records[1].end_line
    assert chunk_records[-1].end_line == 4


@pytest.mark.parametrize(
    ("max_chunk_characters", "chunk_overlap_characters"),
    [(0, 0), (20, -1), (20, 20), (20, 21)],
)
def test_create_fixed_size_chunks_validates_arguments(
    max_chunk_characters: int,
    chunk_overlap_characters: int,
) -> None:
    with pytest.raises(ValueError):
        create_fixed_size_chunks(
            file_path=Path("sample.txt"),
            file_content="content",
            max_chunk_characters=max_chunk_characters,
            chunk_overlap_characters=chunk_overlap_characters,
        )
