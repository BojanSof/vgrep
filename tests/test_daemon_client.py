import json
from pathlib import Path

import pytest

from vgrep.daemon.client import EmbeddingDaemonClient


class FakeClientSocket:
    def __init__(
        self,
        response_payload: dict[str, object],
        response_chunks: list[bytes] | None = None,
    ) -> None:
        self.response_payload = response_payload
        self.response_chunks = response_chunks
        self.response_payload_sent = False
        self.sent_payload: dict[str, object] = {}
        self.connected_address: tuple[str, int] | None = None
        self.timeout: float | None = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        return None

    def settimeout(self, timeout: float) -> None:
        self.timeout = timeout

    def connect(self, address: tuple[str, int]) -> None:
        self.connected_address = address

    def sendall(self, payload: bytes) -> None:
        self.sent_payload = json.loads(payload.decode("utf-8"))

    def shutdown(self, how: int) -> None:
        _ = how

    def recv(self, max_bytes: int) -> bytes:
        _ = max_bytes
        if self.response_chunks is not None:
            if not self.response_chunks:
                return b""
            return self.response_chunks.pop(0)
        if self.response_payload_sent:
            return b""
        self.response_payload_sent = True
        return json.dumps(self.response_payload).encode("utf-8")


def test_embedding_daemon_client_embed_texts(monkeypatch) -> None:
    fake_socket = FakeClientSocket(
        response_payload={"status": "ok", "embeddings": [[0.1, 0.2], [0.3, 0.4]]}
    )
    monkeypatch.setattr(
        "vgrep.daemon.client._read_daemon_port",
        lambda project_root: 45551,
    )
    monkeypatch.setattr(
        "vgrep.daemon.client.socket.socket",
        lambda *args, **kwargs: fake_socket,
    )

    daemon_client = EmbeddingDaemonClient(project_root=Path("/tmp/project"))
    embeddings = daemon_client.embed_texts(["alpha", "beta"])

    assert fake_socket.connected_address == ("127.0.0.1", 45551)
    assert fake_socket.sent_payload == {"command": "embed", "texts": ["alpha", "beta"]}
    assert fake_socket.timeout == 120.0
    assert embeddings == [[0.1, 0.2], [0.3, 0.4]]


def test_embedding_daemon_client_raises_for_error_response(monkeypatch) -> None:
    fake_socket = FakeClientSocket(
        response_payload={"status": "error", "message": "unavailable"}
    )
    monkeypatch.setattr(
        "vgrep.daemon.client._read_daemon_port",
        lambda project_root: 45551,
    )
    monkeypatch.setattr(
        "vgrep.daemon.client.socket.socket",
        lambda *args, **kwargs: fake_socket,
    )

    daemon_client = EmbeddingDaemonClient(project_root=Path("/tmp/project"))

    with pytest.raises(RuntimeError):
        daemon_client.embed_texts(["alpha"])


def test_embedding_daemon_client_reads_multi_chunk_response(monkeypatch) -> None:
    response_chunks = [b'{"status":"ok","embeddings":[[0.1,0.2],', b"[0.3,0.4]]}", b""]
    fake_socket = FakeClientSocket(
        response_payload={},
        response_chunks=response_chunks,
    )
    monkeypatch.setattr(
        "vgrep.daemon.client._read_daemon_port",
        lambda project_root: 45551,
    )
    monkeypatch.setattr(
        "vgrep.daemon.client.socket.socket",
        lambda *args, **kwargs: fake_socket,
    )

    daemon_client = EmbeddingDaemonClient(project_root=Path("/tmp/project"))
    embeddings = daemon_client.embed_texts(["alpha", "beta"])

    assert embeddings == [[0.1, 0.2], [0.3, 0.4]]
