from pathlib import Path

from vgrep.search.service import LocalSearchService
from vgrep.shared.types import SearchResultRecord


def test_local_search_service_uses_embedding_provider_and_gateway() -> None:
    class FakeEmbeddingProvider:
        def embed_texts(self, texts: list[str]) -> list[list[float]]:
            assert texts == ["queue backpressure strategy"]
            return [[0.1, 0.2, 0.3]]

    class FakeChromaGateway:
        def query_by_embedding(
            self,
            query_embedding: list[float],
            limit: int = 10,
        ) -> list[SearchResultRecord]:
            assert query_embedding == [0.1, 0.2, 0.3]
            assert limit == 4
            return [
                SearchResultRecord(
                    file_path=Path("src/queue.py"),
                    start_line=20,
                    end_line=44,
                    text="def handle_backpressure(...):",
                    score=0.91,
                )
            ]

    search_service = LocalSearchService(
        project_root=Path("."),
        embedding_provider=FakeEmbeddingProvider(),
        chroma_gateway=FakeChromaGateway(),
    )

    search_results = search_service.search("queue backpressure strategy", limit=4)

    assert len(search_results) == 1
    assert search_results[0].file_path == Path("src/queue.py")
