from vgrep.daemon.protocol import (
    DaemonRequest,
    build_error_response,
    build_health_response,
)


def test_daemon_request_serializes_to_payload() -> None:
    request = DaemonRequest(command="embed", texts=["alpha", "beta"])

    assert request.to_payload() == {"command": "embed", "texts": ["alpha", "beta"]}


def test_daemon_protocol_response_helpers() -> None:
    error_response = build_error_response("invalid request")
    health_response = build_health_response()

    assert error_response.status == "error"
    assert error_response.message == "invalid request"
    assert health_response.status == "ok"
    assert health_response.message == "alive"
