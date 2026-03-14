from pathlib import Path

from vgrep.embedding.provider import (
    EmbeddingProvider,
    SentenceTransformerEmbeddingProvider,
)
from vgrep.search.interfaces import SearchService
from vgrep.storage.chroma import ChromaCollectionGateway
from vgrep.shared.types import SearchResultRecord


class LocalSearchService(SearchService):
    def __init__(
        self,
        project_root: Path,
        embedding_provider: EmbeddingProvider | None = None,
        chroma_gateway: ChromaCollectionGateway | None = None,
    ) -> None:
        self.embedding_provider = embedding_provider or SentenceTransformerEmbeddingProvider()
        self.chroma_gateway = chroma_gateway or ChromaCollectionGateway(
            project_root=project_root
        )

    def search(self, query: str, limit: int = 10) -> list[SearchResultRecord]:
        query_embedding_batch = self.embedding_provider.embed_texts([query])
        if not query_embedding_batch:
            return []
        return self.chroma_gateway.query_by_embedding(
            query_embedding=query_embedding_batch[0],
            limit=limit,
        )
