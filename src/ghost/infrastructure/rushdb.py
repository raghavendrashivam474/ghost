"""RushDB knowledge graph adapter implementing KnowledgeGraphProtocol."""

from typing import Any

import httpx
from pydantic import SecretStr

from ghost.core.interfaces import KnowledgeGraphProtocol
from ghost.core.models import HealthCheckResult
from ghost.shared.exceptions import KnowledgeGraphError
from ghost.shared.logging import get_logger

logger = get_logger("infrastructure.rushdb")


class RushDBAdapter(KnowledgeGraphProtocol):
    """Resilient RushDB client adapter."""

    def __init__(
        self,
        base_url: str = "http://localhost:7687",
        api_key: SecretStr | None = None,
        timeout_seconds: float = 5.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or SecretStr("")
        self.timeout = timeout_seconds

        headers = {"Content-Type": "application/json"}
        secret_val = self.api_key.get_secret_value()
        if secret_val:
            headers["Authorization"] = f"Bearer {secret_val}"

        self._client = httpx.Client(
            base_url=self.base_url,
            headers=headers,
            timeout=self.timeout,
        )

    def health_check(self) -> HealthCheckResult:
        """Verify reachability and status of RushDB."""
        try:
            response = self._client.get("/health")
            if response.status_code == 200:
                return HealthCheckResult(
                    component="rushdb",
                    is_healthy=True,
                    details={"status_code": 200, "url": self.base_url},
                )
            return HealthCheckResult(
                component="rushdb",
                is_healthy=False,
                details={"status_code": response.status_code, "url": self.base_url},
            )
        except (httpx.ConnectError, httpx.TimeoutException, httpx.RequestError) as exc:
            return HealthCheckResult(
                component="rushdb",
                is_healthy=False,
                details={"error": str(exc), "url": self.base_url},
            )

    def execute_cypher(
        self,
        query: str,
        parameters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Execute a graph query or transaction against RushDB."""
        payload: dict[str, Any] = {"query": query, "parameters": parameters or {}}
        try:
            response = self._client.post("/cypher", json=payload)
            if response.status_code >= 400:
                err_msg = f"RushDB query failed (status {response.status_code}): {response.text}"
                raise KnowledgeGraphError(
                    err_msg,
                    details={"status_code": response.status_code, "query": query},
                )
            result = response.json()
            if isinstance(result, list):
                return result
            if isinstance(result, dict) and "data" in result:
                data = result["data"]
                if isinstance(data, list):
                    return data
            return []
        except httpx.RequestError as exc:
            raise KnowledgeGraphError(
                f"RushDB communication error: {exc}",
                details={"url": self.base_url, "error": str(exc)},
            ) from exc

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._client.close()
