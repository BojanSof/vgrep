from dataclasses import asdict, dataclass
from typing import Any, Literal


DaemonCommand = Literal["health", "embed", "shutdown"]
DaemonStatus = Literal["ok", "error"]


@dataclass(frozen=True)
class DaemonRequest:
    command: DaemonCommand
    texts: list[str] | None = None

    def to_payload(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class DaemonResponse:
    status: DaemonStatus
    embeddings: list[list[float]] | None = None
    message: str | None = None

    def to_payload(self) -> dict[str, Any]:
        return asdict(self)


def build_error_response(message: str) -> DaemonResponse:
    return DaemonResponse(status="error", message=message)


def build_health_response() -> DaemonResponse:
    return DaemonResponse(status="ok", message="alive")
