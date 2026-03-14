from pathlib import Path

from vgrep.indexing.chunking import create_fixed_size_chunks
from vgrep.indexing.code_chunking import create_code_symbol_chunks
from vgrep.indexing.code_parsing import (
    SUPPORTED_CODE_LANGUAGE_BY_EXTENSION,
    get_code_parser_for_extension,
)
from vgrep.shared.types import ChunkRecord


def create_chunks_for_file(file_path: Path, file_content: str) -> list[ChunkRecord]:
    if file_path.suffix.lower() in SUPPORTED_CODE_LANGUAGE_BY_EXTENSION:
        parser = get_code_parser_for_extension(file_path.suffix)
        if parser is not None:
            code_symbol_chunks = create_code_symbol_chunks(
                file_path=file_path,
                file_content=file_content,
                parser=parser,
            )
            if code_symbol_chunks:
                return code_symbol_chunks
    return create_fixed_size_chunks(file_path=file_path, file_content=file_content)
