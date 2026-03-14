from pathlib import Path

from vgrep.composition import create_embedding_provider
from vgrep.embedding.daemon_provider import DaemonEmbeddingProvider
from vgrep.embedding.provider import SentenceTransformerEmbeddingProvider


def test_create_embedding_provider_returns_daemon_provider_when_healthy(
    monkeypatch,
) -> None:
    monkeypatch.setattr("vgrep.composition.start_embedding_daemon", lambda project_root: 1234)

    class FakeDaemonClient:
        def __init__(self, project_root: Path) -> None:
            _ = project_root

        def is_healthy(self) -> bool:
            return True

    monkeypatch.setattr("vgrep.composition.EmbeddingDaemonClient", FakeDaemonClient)

    embedding_provider = create_embedding_provider(
        project_root=Path("/tmp/project"),
        use_daemon=True,
    )

    assert isinstance(embedding_provider, DaemonEmbeddingProvider)


def test_create_embedding_provider_falls_back_to_sentence_transformer(
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        "vgrep.composition.start_embedding_daemon",
        lambda project_root: (_ for _ in ()).throw(RuntimeError("failed")),
    )

    embedding_provider = create_embedding_provider(
        project_root=Path("/tmp/project"),
        use_daemon=True,
    )

    assert isinstance(embedding_provider, SentenceTransformerEmbeddingProvider)


def test_create_embedding_provider_skips_daemon_when_disabled(monkeypatch) -> None:
    daemon_start_calls: list[Path] = []

    monkeypatch.setattr(
        "vgrep.composition.start_embedding_daemon",
        lambda project_root: daemon_start_calls.append(project_root),
    )

    embedding_provider = create_embedding_provider(
        project_root=Path("/tmp/project"),
        use_daemon=False,
    )

    assert isinstance(embedding_provider, SentenceTransformerEmbeddingProvider)
    assert daemon_start_calls == []
