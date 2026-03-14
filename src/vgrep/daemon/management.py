import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

from vgrep.daemon.protocol import DaemonRequest
from vgrep.shared.config import VgrepPaths


def start_embedding_daemon(
    project_root: Path,
    startup_timeout_seconds: float = 8.0,
) -> int:
    if is_embedding_daemon_healthy(project_root):
        existing_pid = _read_daemon_pid(project_root)
        return existing_pid or -1

    vgrep_paths = VgrepPaths(project_root=project_root)
    vgrep_paths.data_directory.mkdir(parents=True, exist_ok=True)
    daemon_process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "vgrep.daemon.server",
            "--project-root",
            str(project_root),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=_build_daemon_environment(project_root),
    )
    _write_daemon_pid(project_root, daemon_process.pid)

    deadline = time.time() + startup_timeout_seconds
    while time.time() < deadline:
        if is_embedding_daemon_healthy(project_root):
            return daemon_process.pid
        time.sleep(0.1)
    raise RuntimeError("embedding daemon did not become healthy within timeout")


def shutdown_embedding_daemon(project_root: Path) -> bool:
    response_payload = _send_request_payload(
        project_root=project_root,
        request=DaemonRequest(command="shutdown"),
    )
    _remove_daemon_pid(project_root)
    return response_payload.get("status") == "ok"


def is_embedding_daemon_healthy(project_root: Path) -> bool:
    try:
        response_payload = _send_request_payload(
            project_root=project_root,
            request=DaemonRequest(command="health"),
        )
    except (ConnectionRefusedError, FileNotFoundError, OSError, TimeoutError):
        return False
    return response_payload.get("status") == "ok"


def _send_request_payload(
    project_root: Path,
    request: DaemonRequest,
) -> dict[str, object]:
    daemon_port = _read_daemon_port(project_root)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.settimeout(1.0)
        client_socket.connect(("127.0.0.1", daemon_port))
        client_socket.sendall(json.dumps(request.to_payload()).encode("utf-8"))
        client_socket.shutdown(socket.SHUT_WR)
        response_payload = client_socket.recv(65536)
        return json.loads(response_payload.decode("utf-8"))


def _write_daemon_pid(project_root: Path, pid: int) -> None:
    pid_file_path = VgrepPaths(project_root=project_root).data_directory / "daemon.pid"
    pid_file_path.write_text(str(pid), encoding="utf-8")


def _read_daemon_pid(project_root: Path) -> int | None:
    pid_file_path = VgrepPaths(project_root=project_root).data_directory / "daemon.pid"
    if not pid_file_path.exists():
        return None
    return int(pid_file_path.read_text(encoding="utf-8").strip())


def _remove_daemon_pid(project_root: Path) -> None:
    pid_file_path = VgrepPaths(project_root=project_root).data_directory / "daemon.pid"
    if pid_file_path.exists():
        pid_file_path.unlink()


def _read_daemon_port(project_root: Path) -> int:
    port_file_path = VgrepPaths(project_root=project_root).data_directory / "daemon.port"
    if not port_file_path.exists():
        raise FileNotFoundError("daemon port file was not found")
    return int(port_file_path.read_text(encoding="utf-8").strip())


def _build_daemon_environment(project_root: Path) -> dict[str, str]:
    environment = os.environ.copy()
    source_directory = str(project_root / "src")
    existing_python_path = environment.get("PYTHONPATH")
    if existing_python_path:
        environment["PYTHONPATH"] = f"{source_directory}:{existing_python_path}"
    else:
        environment["PYTHONPATH"] = source_directory
    return environment
