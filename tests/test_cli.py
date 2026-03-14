from pathlib import Path

from typer.testing import CliRunner

import vgrep.cli
from vgrep.shared.types import SearchResultRecord


command_runner = CliRunner()


def test_init_command_calls_service_boundary(
    monkeypatch,
    tmp_path: Path,
) -> None:
    expected_vgrep_directory = tmp_path / ".vgrep"

    def fake_run_init_command(
        project_root: Path,
        project_initialization_service,
    ) -> Path:
        assert project_root == tmp_path
        assert project_initialization_service is not None
        return expected_vgrep_directory

    monkeypatch.setattr(vgrep.cli, "run_init_command", fake_run_init_command)

    result = command_runner.invoke(vgrep.cli.app, ["init", str(tmp_path)])

    assert result.exit_code == 0
    assert str(expected_vgrep_directory) in result.stdout


def test_index_command_calls_service_boundary(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(vgrep.cli, "create_index_service", lambda **kwargs: object())

    def fake_run_index_command(target_directory: Path, index_service) -> int:
        assert target_directory == tmp_path
        assert index_service is not None
        return 7

    monkeypatch.setattr(vgrep.cli, "run_index_command", fake_run_index_command)

    result = command_runner.invoke(vgrep.cli.app, ["index", str(tmp_path)])

    assert result.exit_code == 0
    assert "Indexed 7 chunks" in result.stdout


def test_search_command_calls_service_boundary(monkeypatch) -> None:
    monkeypatch.setattr(vgrep.cli, "create_search_service", lambda **kwargs: object())

    def fake_run_search_command(
        query: str,
        limit: int,
        search_service,
    ) -> list[SearchResultRecord]:
        assert query == "async queue implementation"
        assert limit == 3
        assert search_service is not None
        return [
            SearchResultRecord(
                file_path=Path("src/queue.py"),
                start_line=10,
                end_line=42,
                text="async def process_queue(): ...",
                score=0.9321,
            )
        ]

    monkeypatch.setattr(vgrep.cli, "run_search_command", fake_run_search_command)

    captured_rendered_results: list[object] = []

    def fake_render_search_results(search_results) -> None:
        captured_rendered_results.extend(search_results)

    monkeypatch.setattr(vgrep.cli, "render_search_results", fake_render_search_results)

    result = command_runner.invoke(
        vgrep.cli.app,
        ["search", "async queue implementation", "--limit", "3"],
    )

    assert result.exit_code == 0
    assert len(captured_rendered_results) == 1
