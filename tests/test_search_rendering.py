from pathlib import Path

from rich.console import Console

from vgrep.search.rendering import render_search_results
from vgrep.shared.types import SearchResultRecord


def test_render_search_results_includes_path_line_range_and_score() -> None:
    recording_console = Console(record=True, width=120)
    search_results = [
        SearchResultRecord(
            file_path=Path("src/worker.py"),
            start_line=11,
            end_line=30,
            text="def process_jobs(queue):\n    return queue.size()",
            score=0.8412,
        )
    ]

    render_search_results(search_results=search_results, console=recording_console)
    rendered_output = recording_console.export_text()

    assert "src/worker.py:11-30" in rendered_output
    assert "score=0.8412" in rendered_output
    assert "process_jobs" in rendered_output


def test_render_search_results_handles_empty_result_set() -> None:
    recording_console = Console(record=True)

    render_search_results(search_results=[], console=recording_console)

    assert "No matches found." in recording_console.export_text()
