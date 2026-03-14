from pathlib import Path

from vgrep.embedding.daemon_provider import DaemonEmbeddingProvider


class FakeFallbackProvider:
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [[float(len(text))] for text in texts]


def test_daemon_embedding_provider_falls_back_when_daemon_fails(monkeypatch) -> None:
    class FailingDaemonClient:
        def __init__(self, project_root: Path) -> None:
            _ = project_root

        def embed_texts(self, texts: list[str]) -> list[list[float]]:
            _ = texts
            raise RuntimeError("daemon unavailable")

    monkeypatch.setattr(
        "vgrep.embedding.daemon_provider.EmbeddingDaemonClient",
        FailingDaemonClient,
    )

    embedding_provider = DaemonEmbeddingProvider(
        project_root=Path("/tmp/project"),
        fallback_provider=FakeFallbackProvider(),
    )
    embeddings = embedding_provider.embed_texts(["alpha", "beta"])

    assert embeddings == [[5.0], [4.0]]
