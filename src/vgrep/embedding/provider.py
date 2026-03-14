from typing import Protocol


class EmbeddingProvider(Protocol):
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Embed text values into vector representations."""


class SentenceTransformerEmbeddingProvider:
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        device: str | None = None,
    ) -> None:
        self.model_name = model_name
        self.device = device
        self._model = None

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        model = self._get_model()
        encoded_vectors = model.encode(texts, normalize_embeddings=True)
        return [list(map(float, encoded_vector)) for encoded_vector in encoded_vectors]

    def _get_model(self):
        if self._model is None:
            sentence_transformer_class = _load_sentence_transformer_class()
            self._model = sentence_transformer_class(
                self.model_name,
                device=self.device,
            )
        return self._model


def _load_sentence_transformer_class():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer
