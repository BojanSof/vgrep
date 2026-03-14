from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.text import Text

from vgrep.shared.types import SearchResultRecord


def render_search_results(
    search_results: list[SearchResultRecord],
    console: Console | None = None,
) -> None:
    target_console = console or Console()
    if not search_results:
        target_console.print("No matches found.")
        return

    for result_index, search_result in enumerate(search_results, start=1):
        header_text = Text()
        header_text.append(f"[{result_index}] ", style="bold cyan")
        header_text.append(str(search_result.file_path), style="bold")
        header_text.append(
            f":{search_result.start_line}-{search_result.end_line}",
            style="magenta",
        )
        header_text.append(f"  score={search_result.score:.4f}", style="green")

        syntax_block = Syntax(
            search_result.text,
            _guess_language_from_path(search_result.file_path),
            line_numbers=False,
            word_wrap=True,
            theme="monokai",
        )

        target_console.print(Panel(syntax_block, title=header_text, expand=True))


def _guess_language_from_path(file_path: Path) -> str:
    extension_to_language = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".tsx": "tsx",
        ".jsx": "jsx",
        ".md": "markdown",
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".toml": "toml",
    }
    return extension_to_language.get(file_path.suffix.lower(), "text")
