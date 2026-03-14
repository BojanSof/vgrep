from math import sqrt
from pathlib import Path

from vgrep.indexing.service import LocalIndexService
from vgrep.search.service import LocalSearchService
from vgrep.shared.types import ChunkRecord, SearchResultRecord


class DeterministicKeywordEmbeddingProvider:
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_text(text) for text in texts]

    def _embed_text(self, text: str) -> list[float]:
        normalized_text = text.lower()
        return [
            float(
                any(
                    keyword in normalized_text
                    for keyword in ("database", "postgres", "sql", "pool")
                )
            ),
            float(any(keyword in normalized_text for keyword in ("queue", "worker"))),
            float(any(keyword in normalized_text for keyword in ("auth", "login"))),
        ]


class InMemoryVectorGateway:
    def __init__(self) -> None:
        self.rows: list[tuple[ChunkRecord, list[float]]] = []

    def upsert_chunks(
        self,
        chunk_records: list[ChunkRecord],
        embedding_vectors: list[list[float]],
    ) -> int:
        for chunk_record, embedding_vector in zip(chunk_records, embedding_vectors):
            self.rows.append((chunk_record, embedding_vector))
        return len(chunk_records)

    def query_by_embedding(
        self,
        query_embedding: list[float],
        limit: int = 10,
    ) -> list[SearchResultRecord]:
        ranked_results: list[SearchResultRecord] = []
        for chunk_record, embedding_vector in self.rows:
            distance = sqrt(
                sum(
                    (embedding_value - query_value) ** 2
                    for embedding_value, query_value in zip(
                        embedding_vector,
                        query_embedding,
                    )
                )
            )
            ranked_results.append(
                SearchResultRecord(
                    file_path=chunk_record.file_path,
                    start_line=chunk_record.start_line,
                    end_line=chunk_record.end_line,
                    text=chunk_record.text,
                    score=1.0 / (1.0 + distance),
                )
            )
        ranked_results.sort(key=lambda result: result.score, reverse=True)
        return ranked_results[:limit]


def test_index_and_search_happy_path_with_temporary_project_fixture(
    tmp_path: Path,
) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "db.py").write_text(
        "def open_pool():\n    return 'postgres database pool'",
        encoding="utf-8",
    )
    (tmp_path / "src" / "queue.py").write_text(
        "def start_workers():\n    return 'queue worker pipeline'",
        encoding="utf-8",
    )

    embedding_provider = DeterministicKeywordEmbeddingProvider()
    in_memory_vector_gateway = InMemoryVectorGateway()
    index_service = LocalIndexService(
        embedding_provider=embedding_provider,
        chroma_gateway_factory=lambda _: in_memory_vector_gateway,
    )
    indexed_chunk_count = index_service.build_index(target_directory=tmp_path)

    search_service = LocalSearchService(
        project_root=tmp_path,
        embedding_provider=embedding_provider,
        chroma_gateway=in_memory_vector_gateway,
    )
    search_results = search_service.search(
        "database connection pool strategy",
        limit=2,
    )

    assert indexed_chunk_count >= 2
    assert len(search_results) == 2
    assert search_results[0].file_path == Path("src/db.py")


def test_index_and_search_includes_cpp_files(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "engine.cpp").write_text(
        "int open_pool() {\n    return 1; // postgres database pool\n}",
        encoding="utf-8",
    )

    embedding_provider = DeterministicKeywordEmbeddingProvider()
    in_memory_vector_gateway = InMemoryVectorGateway()
    index_service = LocalIndexService(
        embedding_provider=embedding_provider,
        chroma_gateway_factory=lambda _: in_memory_vector_gateway,
    )
    indexed_chunk_count = index_service.build_index(target_directory=tmp_path)

    search_service = LocalSearchService(
        project_root=tmp_path,
        embedding_provider=embedding_provider,
        chroma_gateway=in_memory_vector_gateway,
    )
    search_results = search_service.search(
        "database connection pool strategy",
        limit=1,
    )

    assert indexed_chunk_count >= 1
    assert len(search_results) == 1
    assert search_results[0].file_path == Path("src/engine.cpp")


def test_index_and_search_includes_unknown_text_extensions(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "worker.customlang").write_text(
        "task worker queue pipeline",
        encoding="utf-8",
    )

    embedding_provider = DeterministicKeywordEmbeddingProvider()
    in_memory_vector_gateway = InMemoryVectorGateway()
    index_service = LocalIndexService(
        embedding_provider=embedding_provider,
        chroma_gateway_factory=lambda _: in_memory_vector_gateway,
    )
    indexed_chunk_count = index_service.build_index(target_directory=tmp_path)

    search_service = LocalSearchService(
        project_root=tmp_path,
        embedding_provider=embedding_provider,
        chroma_gateway=in_memory_vector_gateway,
    )
    search_results = search_service.search("queue worker", limit=1)

    assert indexed_chunk_count >= 1
    assert len(search_results) == 1
    assert search_results[0].file_path == Path("src/worker.customlang")


def test_index_service_skips_binary_files(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "artifact.bin").write_bytes(b"\x00\x01\x02\x03")

    embedding_provider = DeterministicKeywordEmbeddingProvider()
    in_memory_vector_gateway = InMemoryVectorGateway()
    index_service = LocalIndexService(
        embedding_provider=embedding_provider,
        chroma_gateway_factory=lambda _: in_memory_vector_gateway,
    )
    indexed_chunk_count = index_service.build_index(target_directory=tmp_path)

    assert indexed_chunk_count == 0
