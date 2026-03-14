import argparse
import json
import socket
from pathlib import Path

from vgrep.daemon.protocol import (
    DaemonRequest,
    DaemonResponse,
    build_error_response,
    build_health_response,
)
from vgrep.embedding.provider import (
    EmbeddingProvider,
    SentenceTransformerEmbeddingProvider,
)
from vgrep.shared.config import VgrepPaths


def run_embedding_daemon(
    project_root: Path,
    embedding_provider: EmbeddingProvider | None = None,
) -> None:
    provider = embedding_provider or SentenceTransformerEmbeddingProvider()
    vgrep_paths = VgrepPaths(project_root=project_root)
    vgrep_paths.data_directory.mkdir(parents=True, exist_ok=True)
    port_file_path = vgrep_paths.data_directory / "daemon.port"

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind(("127.0.0.1", 0))
        daemon_port = server_socket.getsockname()[1]
        port_file_path.write_text(str(daemon_port), encoding="utf-8")
        server_socket.listen()
        should_exit = False
        while not should_exit:
            connection, _ = server_socket.accept()
            with connection:
                request_payload = _receive_json_payload(connection)
                response = _handle_request_payload(
                    request_payload=request_payload,
                    embedding_provider=provider,
                )
                _send_json_payload(connection, response.to_payload())
                should_exit = request_payload.get("command") == "shutdown"

    if port_file_path.exists():
        port_file_path.unlink()


def _handle_request_payload(
    request_payload: dict[str, object],
    embedding_provider: EmbeddingProvider,
) -> DaemonResponse:
    command = request_payload.get("command")
    if command == "health":
        return build_health_response()
    if command == "shutdown":
        return DaemonResponse(status="ok", message="shutting down")
    if command == "embed":
        request = DaemonRequest(
            command="embed",
            texts=list(request_payload.get("texts", [])),
        )
        embeddings = embedding_provider.embed_texts(request.texts or [])
        return DaemonResponse(status="ok", embeddings=embeddings)
    return build_error_response("unsupported command")


def _receive_json_payload(connection: socket.socket) -> dict[str, object]:
    received_chunks: list[bytes] = []
    while True:
        received_data = connection.recv(4096)
        if not received_data:
            break
        received_chunks.append(received_data)
    if not received_chunks:
        return {}
    return json.loads(b"".join(received_chunks).decode("utf-8"))


def _send_json_payload(connection: socket.socket, payload: dict[str, object]) -> None:
    connection.sendall(json.dumps(payload).encode("utf-8"))


def main() -> None:
    argument_parser = argparse.ArgumentParser(description="vgrep embedding daemon")
    argument_parser.add_argument(
        "--project-root",
        required=True,
        help="Project root where the daemon socket should be created.",
    )
    parsed_arguments = argument_parser.parse_args()
    run_embedding_daemon(project_root=Path(parsed_arguments.project_root).resolve())


if __name__ == "__main__":
    main()
