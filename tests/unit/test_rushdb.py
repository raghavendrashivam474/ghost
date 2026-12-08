"""Unit tests for RushDB adapter with isolated mocked transport (G00-06)."""

from collections.abc import Generator

import httpx
import pytest
from pydantic import SecretStr

from ghost.core.interfaces import KnowledgeGraphProtocol
from ghost.infrastructure.rushdb import RushDBAdapter
from ghost.shared.exceptions import KnowledgeGraphError


@pytest.fixture
def mock_rushdb_healthy() -> Generator[RushDBAdapter, None, None]:
    """Adapter wired to a mock transport returning healthy 200 responses."""

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/health":
            return httpx.Response(200, json={"status": "ok"})
        if request.url.path == "/cypher":
            return httpx.Response(200, json=[{"node": {"id": 1, "name": "test"}}])
        return httpx.Response(404)

    adapter = RushDBAdapter(base_url="http://mock-rushdb:7687")
    adapter._client = httpx.Client(
        transport=httpx.MockTransport(handler),
        base_url="http://mock-rushdb:7687",
    )
    yield adapter
    adapter.close()


@pytest.mark.unit
def test_rushdb_implements_protocol(mock_rushdb_healthy: RushDBAdapter) -> None:
    """Verify RushDBAdapter satisfies KnowledgeGraphProtocol."""
    assert isinstance(mock_rushdb_healthy, KnowledgeGraphProtocol)


@pytest.mark.unit
def test_rushdb_health_check_healthy(mock_rushdb_healthy: RushDBAdapter) -> None:
    """Verify health_check passes with status 200."""
    health = mock_rushdb_healthy.health_check()
    assert health.is_healthy is True
    assert health.component == "rushdb"


@pytest.mark.unit
def test_rushdb_health_check_offline() -> None:
    """Verify health_check returns is_healthy=False when server is unreachable."""

    def error_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("Connection refused")

    adapter = RushDBAdapter(base_url="http://offline-rushdb:7687")
    adapter._client = httpx.Client(
        transport=httpx.MockTransport(error_handler),
        base_url="http://offline-rushdb:7687",
    )
    health = adapter.health_check()
    assert health.is_healthy is False
    assert health.component == "rushdb"
    assert "error" in health.details
    adapter.close()


@pytest.mark.unit
def test_rushdb_execute_cypher_success(mock_rushdb_healthy: RushDBAdapter) -> None:
    """Verify cypher execution returns formatted results."""
    results = mock_rushdb_healthy.execute_cypher("MATCH (n) RETURN n")
    assert len(results) == 1
    assert results[0]["node"]["name"] == "test"


@pytest.mark.unit
def test_rushdb_execute_cypher_error() -> None:
    """Verify non-200 responses raise KnowledgeGraphError."""

    def fail_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="Syntax Error in Cypher")

    adapter = RushDBAdapter(base_url="http://mock-rushdb:7687")
    adapter._client = httpx.Client(
        transport=httpx.MockTransport(fail_handler),
        base_url="http://mock-rushdb:7687",
    )
    with pytest.raises(KnowledgeGraphError):
        adapter.execute_cypher("INVALID SYNTAX")
    adapter.close()


@pytest.mark.unit
def test_rushdb_auth_header() -> None:
    """Verify Authorization header is attached when api_key is provided."""
    adapter = RushDBAdapter(
        base_url="http://mock-rushdb:7687",
        api_key=SecretStr("token-xyz"),
    )
    assert adapter._client.headers["Authorization"] == "Bearer token-xyz"
    adapter.close()
