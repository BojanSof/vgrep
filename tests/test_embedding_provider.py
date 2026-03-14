from vgrep.embedding.provider import SentenceTransformerEmbeddingProvider


def test_embedding_provider_loads_model_lazily_once(monkeypatch) -> None:
    loaded_model_names: list[str] = []
    loaded_devices: list[str | None] = []

    class FakeSentenceTransformer:
        def __init__(self, model_name: str, device: str | None = None) -> None:
            loaded_model_names.append(model_name)
            loaded_devices.append(device)

        def encode(
            self,
            texts: list[str],
            normalize_embeddings: bool = True,
        ) -> list[list[float]]:
            assert normalize_embeddings is True
            return [[float(index), float(index + 1)] for index, _ in enumerate(texts)]

    monkeypatch.setattr(
        "vgrep.embedding.provider._load_sentence_transformer_class",
        lambda: FakeSentenceTransformer,
    )

    embedding_provider = SentenceTransformerEmbeddingProvider(
        model_name="all-MiniLM-L6-v2",
        device="cpu",
    )

    first_embedding_batch = embedding_provider.embed_texts(["alpha", "beta"])
    second_embedding_batch = embedding_provider.embed_texts(["gamma"])

    assert loaded_model_names == ["all-MiniLM-L6-v2"]
    assert loaded_devices == ["cpu"]
    assert first_embedding_batch == [[0.0, 1.0], [1.0, 2.0]]
    assert second_embedding_batch == [[0.0, 1.0]]


def test_embedding_provider_returns_empty_result_for_empty_texts() -> None:
    embedding_provider = SentenceTransformerEmbeddingProvider()

    assert embedding_provider.embed_texts([]) == []
