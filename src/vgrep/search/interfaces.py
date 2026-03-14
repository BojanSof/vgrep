from typing import Protocol

from vgrep.shared.types import SearchResultRecord


class SearchService(Protocol):
    def search(self, query: str, limit: int = 10) -> list[SearchResultRecord]:
        """Return ranked semantic matches for the query."""
