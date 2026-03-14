from pathlib import Path
from typing import Callable

from vgrep.embedding.provider import (
    EmbeddingProvider,
    SentenceTransformerEmbeddingProvider,
)
from vgrep.indexing.chunking_strategy import create_chunks_for_file
from vgrep.indexing.discovery import discover_files_for_indexing
from vgrep.indexing.interfaces import IndexService
from vgrep.storage.chroma import ChromaCollectionGateway
from vgrep.shared.types import ChunkRecord


class LocalIndexService(IndexService):
    def __init__(
        self,
        embedding_provider: EmbeddingProvider | None = None,
        chroma_gateway_factory: (
            Callable[[Path], ChromaCollectionGateway] | None
        ) = None,
    ) -> None:
        self.embedding_provider = embedding_provider or SentenceTransformerEmbeddingProvider()
        self.chroma_gateway_factory = chroma_gateway_factory or (
            lambda project_root: ChromaCollectionGateway(project_root=project_root)
        )

    def build_index(self, target_directory: Path) -> int:
        discovered_files = discover_files_for_indexing(target_directory=target_directory)
        chunk_records = _extract_chunk_records(
            target_directory=target_directory,
            discovered_files=discovered_files,
        )
        if not chunk_records:
            return 0

        embedding_vectors = self.embedding_provider.embed_texts(
            [chunk_record.text for chunk_record in chunk_records]
        )
        chroma_gateway = self.chroma_gateway_factory(target_directory)
        return chroma_gateway.upsert_chunks(
            chunk_records=chunk_records,
            embedding_vectors=embedding_vectors,
        )


def _extract_chunk_records(
    target_directory: Path,
    discovered_files: list[Path],
) -> list[ChunkRecord]:
    chunk_records: list[ChunkRecord] = []
    for discovered_file in discovered_files:
        file_content = _read_text_file_for_indexing(discovered_file)
        if file_content is None:
            continue
        relative_file_path = discovered_file.relative_to(target_directory)
        chunk_records.extend(create_chunks_for_file(relative_file_path, file_content))
    return chunk_records


def _read_text_file_for_indexing(file_path: Path) -> str | None:
    raw_bytes = file_path.read_bytes()
    if b"\x00" in raw_bytes:
        return None
    return raw_bytes.decode("utf-8", errors="ignore")
