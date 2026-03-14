from pathlib import Path

import typer

from vgrep.composition import (
    create_index_service,
    create_project_initialization_service,
    create_search_service,
)
from vgrep.indexing.interfaces import IndexService
from vgrep.project.interfaces import ProjectInitializationService
from vgrep.search.interfaces import SearchService
from vgrep.search.rendering import render_search_results
from vgrep.shared.types import SearchResultRecord


def run_init_command(
    project_root: Path,
    project_initialization_service: ProjectInitializationService,
) -> Path:
    return project_initialization_service.initialize(project_root=project_root)


def run_index_command(target_directory: Path, index_service: IndexService) -> int:
    return index_service.build_index(target_directory=target_directory)


def run_search_command(
    query: str,
    limit: int,
    search_service: SearchService,
) -> list[SearchResultRecord]:
    return search_service.search(query=query, limit=limit)


def create_cli_application() -> typer.Typer:
    root_application = typer.Typer(
        name="vgrep",
        no_args_is_help=True,
        help="Local semantic search for code and notes.",
    )
    project_commands = typer.Typer(help="Project setup commands.")
    indexing_commands = typer.Typer(help="Index management commands.")
    searching_commands = typer.Typer(help="Semantic search commands.")

    root_application.add_typer(project_commands, name="project")
    root_application.add_typer(indexing_commands, name="indexing")
    root_application.add_typer(searching_commands, name="searching")

    @root_application.command("init")
    def init_command(
        project_root: Path = typer.Argument(
            Path("."),
            exists=True,
            file_okay=False,
            dir_okay=True,
            resolve_path=True,
            help="Directory where .vgrep storage should be initialized.",
        ),
    ) -> None:
        initialized_directory = run_init_command(
            project_root=project_root,
            project_initialization_service=create_project_initialization_service(),
        )
        typer.echo(f"Initialized vgrep data directory at {initialized_directory}")

    @root_application.command("index")
    def index_command(
        target_directory: Path = typer.Argument(
            Path("."),
            exists=True,
            file_okay=False,
            dir_okay=True,
            resolve_path=True,
            help="Directory that should be indexed.",
        ),
        use_daemon: bool = typer.Option(
            True,
            "--daemon/--no-daemon",
            help="Use background daemon for embeddings when available.",
        ),
    ) -> None:
        indexed_chunk_count = run_index_command(
            target_directory=target_directory,
            index_service=create_index_service(
                project_root=target_directory,
                use_daemon=use_daemon,
            ),
        )
        typer.echo(
            f"Indexed {indexed_chunk_count} chunks from {target_directory}"
        )

    @root_application.command("search")
    def search_command(
        query: str = typer.Argument(..., help="Natural language query to run."),
        limit: int = typer.Option(10, min=1, help="Maximum number of results."),
        project_root: Path = typer.Option(
            Path("."),
            "--project-root",
            exists=True,
            file_okay=False,
            dir_okay=True,
            resolve_path=True,
            help="Project root containing .vgrep index data.",
        ),
        use_daemon: bool = typer.Option(
            True,
            "--daemon/--no-daemon",
            help="Use background daemon for embeddings when available.",
        ),
    ) -> None:
        formatted_results = run_search_command(
            query=query,
            limit=limit,
            search_service=create_search_service(
                project_root=project_root,
                use_daemon=use_daemon,
            ),
        )
        render_search_results(formatted_results)

    return root_application


app = create_cli_application()
