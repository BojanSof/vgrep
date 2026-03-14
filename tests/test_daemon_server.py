from vgrep.daemon.server import _handle_request_payload


class FakeEmbeddingProvider:
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [[float(len(text))] for text in texts]


def test_handle_request_payload_health() -> None:
    response = _handle_request_payload(
        request_payload={"command": "health"},
        embedding_provider=FakeEmbeddingProvider(),
    )

    assert response.status == "ok"
    assert response.message == "alive"


def test_handle_request_payload_embed() -> None:
    response = _handle_request_payload(
        request_payload={"command": "embed", "texts": ["abc", "hello"]},
        embedding_provider=FakeEmbeddingProvider(),
    )

    assert response.status == "ok"
    assert response.embeddings == [[3.0], [5.0]]


def test_handle_request_payload_shutdown() -> None:
    response = _handle_request_payload(
        request_payload={"command": "shutdown"},
        embedding_provider=FakeEmbeddingProvider(),
    )

    assert response.status == "ok"
    assert response.message == "shutting down"
