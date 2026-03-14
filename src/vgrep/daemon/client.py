import json
import socket
from pathlib import Path

from vgrep.daemon.protocol import DaemonRequest
from vgrep.shared.config import VgrepPaths


class EmbeddingDaemonClient:
    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root

    def is_healthy(self) -> bool:
        response_payload = self._send_request(
            DaemonRequest(command="health"),
            request_timeout_seconds=2.0,
        )
        return response_payload.get("status") == "ok"

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        response_payload = self._send_request(
            DaemonRequest(command="embed", texts=texts),
            request_timeout_seconds=120.0,
        )
        if response_payload.get("status") != "ok":
            raise RuntimeError(str(response_payload.get("message", "daemon embed failed")))
        embeddings = response_payload.get("embeddings", [])
        return [[float(value) for value in embedding] for embedding in embeddings]

    def shutdown(self) -> bool:
        response_payload = self._send_request(
            DaemonRequest(command="shutdown"),
            request_timeout_seconds=5.0,
        )
        return response_payload.get("status") == "ok"

    def _send_request(
        self,
        request: DaemonRequest,
        request_timeout_seconds: float,
    ) -> dict[str, object]:
        daemon_port = _read_daemon_port(self.project_root)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            client_socket.settimeout(request_timeout_seconds)
            client_socket.connect(("127.0.0.1", daemon_port))
            client_socket.sendall(json.dumps(request.to_payload()).encode("utf-8"))
            client_socket.shutdown(socket.SHUT_WR)
            response_payload = _read_response_payload(client_socket)
        return json.loads(response_payload.decode("utf-8"))


def _read_daemon_port(project_root: Path) -> int:
    port_file_path = VgrepPaths(project_root=project_root).data_directory / "daemon.port"
    if not port_file_path.exists():
        raise FileNotFoundError("daemon port file was not found")
    return int(port_file_path.read_text(encoding="utf-8").strip())


def _read_response_payload(client_socket: socket.socket) -> bytes:
    response_chunks: list[bytes] = []
    while True:
        response_chunk = client_socket.recv(65536)
        if not response_chunk:
            break
        response_chunks.append(response_chunk)
    if not response_chunks:
        raise RuntimeError("daemon returned an empty response payload")
    return b"".join(response_chunks)
