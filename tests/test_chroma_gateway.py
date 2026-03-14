from pathlib import Path

import pytest

from vgrep.storage.chroma import ChromaCollectionGateway
from vgrep.shared.types import ChunkRecord


def test_chroma_collection_gateway_initializes_persistent_collection(
    monkeypatch,
    tmp_path: Path,
) -> None:
    captured_client_paths: list[str] = []
    captured_collection_names: list[str] = []

    class FakePersistentClient:
        def __init__(self, path: str) -> None:
            captured_client_paths.append(path)

        def get_or_create_collection(self, name: str):
            captured_collection_names.append(name)
            return {"name": name}

    class FakeChromaModule:
        PersistentClient = FakePersistentClient

    monkeypatch.setattr(
        "vgrep.storage.chroma._load_chromadb_module",
        lambda: FakeChromaModule,
    )

    chroma_gateway = ChromaCollectionGateway(
        project_root=tmp_path,
        collection_name="semantic_chunks",
    )

    collection = chroma_gateway.ensure_collection()

    assert collection == {"name": "semantic_chunks"}
    assert captured_collection_names == ["semantic_chunks"]
    assert captured_client_paths == [str(tmp_path / ".vgrep" / "chroma")]
    assert (tmp_path / ".vgrep" / "chroma").is_dir()


def test_chroma_collection_gateway_upserts_chunk_records(
    monkeypatch,
    tmp_path: Path,
) -> None:
    captured_upsert_payload: dict[str, object] = {}

    class FakeCollection:
        def upsert(
            self,
            ids: list[str],
            documents: list[str],
            metadatas: list[dict[str, object]],
            embeddings: list[list[float]],
        ) -> None:
            captured_upsert_payload["ids"] = ids
            captured_upsert_payload["documents"] = documents
            captured_upsert_payload["metadatas"] = metadatas
            captured_upsert_payload["embeddings"] = embeddings

    class FakePersistentClient:
        def __init__(self, path: str) -> None:
            _ = path

        def get_or_create_collection(self, name: str):
            _ = name
            return FakeCollection()

    class FakeChromaModule:
        PersistentClient = FakePersistentClient

    monkeypatch.setattr(
        "vgrep.storage.chroma._load_chromadb_module",
        lambda: FakeChromaModule,
    )

    chroma_gateway = ChromaCollectionGateway(project_root=tmp_path)
    chunk_records = [
        ChunkRecord(
            file_path=Path("src/app.py"),
            start_line=1,
            end_line=4,
            text="def build_app():\n    return 'ok'",
        )
    ]
    embedding_vectors = [[0.1, 0.2, 0.3]]

    upserted_count = chroma_gateway.upsert_chunks(
        chunk_records=chunk_records,
        embedding_vectors=embedding_vectors,
    )

    assert upserted_count == 1
    assert captured_upsert_payload["documents"] == ["def build_app():\n    return 'ok'"]
    assert captured_upsert_payload["metadatas"] == [
        {"file_path": "src/app.py", "start_line": 1, "end_line": 4}
    ]
    assert captured_upsert_payload["embeddings"] == [[0.1, 0.2, 0.3]]


def test_chroma_collection_gateway_upsert_validates_lengths(tmp_path: Path) -> None:
    chroma_gateway = ChromaCollectionGateway(project_root=tmp_path)

    with pytest.raises(ValueError):
        chroma_gateway.upsert_chunks(
            chunk_records=[],
            embedding_vectors=[[0.1]],
        )


def test_chroma_collection_gateway_queries_by_embedding(
    monkeypatch,
    tmp_path: Path,
) -> None:
    captured_query_embedding: list[float] = []
    captured_query_limit: int = 0

    class FakeCollection:
        def query(
            self,
            query_embeddings: list[list[float]],
            n_results: int,
            include: list[str],
        ) -> dict[str, list[list[object]]]:
            nonlocal captured_query_embedding, captured_query_limit
            captured_query_embedding = query_embeddings[0]
            captured_query_limit = n_results
            assert include == ["documents", "metadatas", "distances"]
            return {
                "documents": [["def run():\n    return True"]],
                "metadatas": [[{"file_path": "src/app.py", "start_line": 10, "end_line": 12}]],
                "distances": [[0.25]],
            }

    class FakePersistentClient:
        def __init__(self, path: str) -> None:
            _ = path

        def get_or_create_collection(self, name: str):
            _ = name
            return FakeCollection()

    class FakeChromaModule:
        PersistentClient = FakePersistentClient

    monkeypatch.setattr(
        "vgrep.storage.chroma._load_chromadb_module",
        lambda: FakeChromaModule,
    )

    chroma_gateway = ChromaCollectionGateway(project_root=tmp_path)

    search_results = chroma_gateway.query_by_embedding(
        query_embedding=[0.2, 0.4, 0.6],
        limit=3,
    )

    assert captured_query_embedding == [0.2, 0.4, 0.6]
    assert captured_query_limit == 3
    assert len(search_results) == 1
    assert search_results[0].file_path == Path("src/app.py")
    assert search_results[0].start_line == 10
    assert search_results[0].end_line == 12
    assert search_results[0].text == "def run():\n    return True"
    assert search_results[0].score == pytest.approx(0.8)
