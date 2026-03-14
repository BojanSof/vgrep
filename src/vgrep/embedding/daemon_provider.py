from pathlib import Path

from vgrep.daemon.client import EmbeddingDaemonClient
from vgrep.embedding.provider import (
    EmbeddingProvider,
    SentenceTransformerEmbeddingProvider,
)


class DaemonEmbeddingProvider(EmbeddingProvider):
    def __init__(
        self,
        project_root: Path,
        fallback_provider: EmbeddingProvider | None = None,
    ) -> None:
        self.client = EmbeddingDaemonClient(project_root=project_root)
        self.fallback_provider = fallback_provider or SentenceTransformerEmbeddingProvider()

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        try:
            return self.client.embed_texts(texts)
        except Exception:
            return self.fallback_provider.embed_texts(texts)
