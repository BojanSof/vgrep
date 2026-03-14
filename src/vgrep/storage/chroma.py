from pathlib import Path

from vgrep.shared.config import VgrepPaths
from vgrep.shared.types import ChunkRecord, SearchResultRecord


class ChromaCollectionGateway:
    def __init__(
        self,
        project_root: Path,
        collection_name: str = "vgrep_chunks",
    ) -> None:
        self.project_root = project_root
        self.collection_name = collection_name

    def ensure_collection(self):
        vgrep_paths = VgrepPaths(project_root=self.project_root)
        vgrep_paths.chroma_directory.mkdir(parents=True, exist_ok=True)
        chromadb_module = _load_chromadb_module()
        persistent_client = chromadb_module.PersistentClient(
            path=str(vgrep_paths.chroma_directory)
        )
        return persistent_client.get_or_create_collection(name=self.collection_name)

    def upsert_chunks(
        self,
        chunk_records: list[ChunkRecord],
        embedding_vectors: list[list[float]],
    ) -> int:
        if len(chunk_records) != len(embedding_vectors):
            raise ValueError("chunk_records and embedding_vectors must have the same length")
        if not chunk_records:
            return 0

        collection = self.ensure_collection()
        chunk_ids: list[str] = []
        chunk_documents: list[str] = []
        chunk_metadata: list[dict[str, object]] = []

        for chunk_index, chunk_record in enumerate(chunk_records):
            chunk_ids.append(
                (
                    f"{chunk_record.file_path}:{chunk_record.start_line}:"
                    f"{chunk_record.end_line}:{chunk_index}"
                )
            )
            chunk_documents.append(chunk_record.text)
            chunk_metadata.append(
                {
                    "file_path": str(chunk_record.file_path),
                    "start_line": chunk_record.start_line,
                    "end_line": chunk_record.end_line,
                }
            )

        collection.upsert(
            ids=chunk_ids,
            documents=chunk_documents,
            metadatas=chunk_metadata,
            embeddings=embedding_vectors,
        )
        return len(chunk_records)

    def query_by_embedding(
        self,
        query_embedding: list[float],
        limit: int = 10,
    ) -> list[SearchResultRecord]:
        collection = self.ensure_collection()
        query_response = collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            include=["documents", "metadatas", "distances"],
        )

        documents = query_response.get("documents", [[]])[0]
        metadata_items = query_response.get("metadatas", [[]])[0]
        distances = query_response.get("distances", [[]])[0]
        search_results: list[SearchResultRecord] = []

        for document, metadata, distance in zip(documents, metadata_items, distances):
            search_results.append(
                SearchResultRecord(
                    file_path=Path(str(metadata["file_path"])),
                    start_line=int(metadata["start_line"]),
                    end_line=int(metadata["end_line"]),
                    text=str(document),
                    score=_distance_to_score(float(distance)),
                )
            )

        return search_results


def _load_chromadb_module():
    import chromadb

    return chromadb


def _distance_to_score(distance: float) -> float:
    return 1.0 / (1.0 + distance)
