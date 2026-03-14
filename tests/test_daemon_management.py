from pathlib import Path

from vgrep.daemon.management import (
    is_embedding_daemon_healthy,
    shutdown_embedding_daemon,
    start_embedding_daemon,
)


def test_start_embedding_daemon_returns_existing_pid_when_healthy(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(
        "vgrep.daemon.management.is_embedding_daemon_healthy",
        lambda project_root: True,
    )
    monkeypatch.setattr(
        "vgrep.daemon.management._read_daemon_pid",
        lambda project_root: 4321,
    )

    daemon_pid = start_embedding_daemon(project_root=tmp_path)

    assert daemon_pid == 4321


def test_is_embedding_daemon_healthy_returns_false_on_transport_errors(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(
        "vgrep.daemon.management._send_request_payload",
        lambda project_root, request: (_ for _ in ()).throw(OSError("transport error")),
    )

    assert is_embedding_daemon_healthy(tmp_path) is False


def test_shutdown_embedding_daemon_returns_true_for_ok_response(
    monkeypatch,
    tmp_path: Path,
) -> None:
    (tmp_path / ".vgrep").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".vgrep" / "daemon.pid").write_text("555", encoding="utf-8")

    monkeypatch.setattr(
        "vgrep.daemon.management._send_request_payload",
        lambda project_root, request: {"status": "ok"},
    )

    shutdown_result = shutdown_embedding_daemon(tmp_path)

    assert shutdown_result is True
    assert (tmp_path / ".vgrep" / "daemon.pid").exists() is False
