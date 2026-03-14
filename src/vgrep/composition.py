from pathlib import Path

from vgrep.daemon.client import EmbeddingDaemonClient
from vgrep.daemon.management import start_embedding_daemon
from vgrep.embedding.daemon_provider import DaemonEmbeddingProvider
from vgrep.embedding.provider import (
    EmbeddingProvider,
    SentenceTransformerEmbeddingProvider,
)
from vgrep.indexing.interfaces import IndexService
from vgrep.indexing.service import LocalIndexService
from vgrep.project.interfaces import ProjectInitializationService
from vgrep.project.service import LocalProjectInitializationService
from vgrep.search.interfaces import SearchService
from vgrep.search.service import LocalSearchService


def create_project_initialization_service() -> ProjectInitializationService:
    return LocalProjectInitializationService()


def create_index_service(project_root: Path, use_daemon: bool = True) -> IndexService:
    embedding_provider = create_embedding_provider(
        project_root=project_root,
        use_daemon=use_daemon,
    )
    return LocalIndexService(embedding_provider=embedding_provider)


def create_search_service(project_root: Path, use_daemon: bool = True) -> SearchService:
    embedding_provider = create_embedding_provider(
        project_root=project_root,
        use_daemon=use_daemon,
    )
    return LocalSearchService(
        project_root=project_root,
        embedding_provider=embedding_provider,
    )


def create_embedding_provider(
    project_root: Path,
    use_daemon: bool = True,
) -> EmbeddingProvider:
    if use_daemon:
        try:
            start_embedding_daemon(project_root=project_root)
            daemon_client = EmbeddingDaemonClient(project_root=project_root)
            if daemon_client.is_healthy():
                return DaemonEmbeddingProvider(project_root=project_root)
        except Exception:
            pass
    return SentenceTransformerEmbeddingProvider()
