from bisect import bisect_right
from pathlib import Path

from vgrep.shared.types import ChunkRecord


def create_fixed_size_chunks(
    file_path: Path,
    file_content: str,
    max_chunk_characters: int = 1000,
    chunk_overlap_characters: int = 200,
) -> list[ChunkRecord]:
    if max_chunk_characters <= 0:
        raise ValueError("max_chunk_characters must be greater than zero")
    if chunk_overlap_characters < 0:
        raise ValueError("chunk_overlap_characters must be zero or greater")
    if chunk_overlap_characters >= max_chunk_characters:
        raise ValueError("chunk_overlap_characters must be less than max_chunk_characters")
    if not file_content:
        return []

    line_start_indices = _compute_line_start_indices(file_content)
    chunk_stride = max_chunk_characters - chunk_overlap_characters
    chunk_records: list[ChunkRecord] = []

    for chunk_start_index in range(0, len(file_content), chunk_stride):
        chunk_end_index = min(chunk_start_index + max_chunk_characters, len(file_content))
        chunk_text = file_content[chunk_start_index:chunk_end_index].strip()
        if not chunk_text:
            continue
        chunk_records.append(
            ChunkRecord(
                file_path=file_path,
                start_line=_char_index_to_line_number(
                    line_start_indices=line_start_indices,
                    char_index=chunk_start_index,
                ),
                end_line=_char_index_to_line_number(
                    line_start_indices=line_start_indices,
                    char_index=max(chunk_end_index - 1, chunk_start_index),
                ),
                text=chunk_text,
            )
        )
        if chunk_end_index == len(file_content):
            break

    return chunk_records


def _compute_line_start_indices(file_content: str) -> list[int]:
    line_start_indices = [0]
    for character_index, character in enumerate(file_content):
        if character == "\n" and character_index + 1 < len(file_content):
            line_start_indices.append(character_index + 1)
    return line_start_indices


def _char_index_to_line_number(line_start_indices: list[int], char_index: int) -> int:
    return bisect_right(line_start_indices, char_index)
