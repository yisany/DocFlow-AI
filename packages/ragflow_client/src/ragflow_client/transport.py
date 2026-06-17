from typing import Any

import httpx

from ragflow_client.errors import RagflowNetworkError, RagflowResponseError, RagflowTimeoutError


class HttpxTransport:
    def __init__(self, base_url: str, api_key: str, timeout: float = 30.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.default_timeout = timeout
        self._client = httpx.Client(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=self.default_timeout,
        )

    def request(
        self,
        method: str,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> tuple[int, dict[str, Any]]:
        try:
            response = self._client.request(
                method=method,
                url=url,
                headers=headers,
                json=json,
                files=files,
                timeout=timeout if timeout is not None else self.default_timeout,
            )
        except httpx.TimeoutException as exc:
            raise RagflowTimeoutError("RAGFlow request timed out") from exc
        except httpx.NetworkError as exc:
            raise RagflowNetworkError("RAGFlow network request failed") from exc
        except httpx.HTTPError as exc:
            raise RagflowNetworkError("RAGFlow HTTP request failed") from exc

        try:
            body = response.json()
        except ValueError as exc:
            raise RagflowResponseError("RAGFlow response is not valid JSON") from exc

        if not isinstance(body, dict):
            raise RagflowResponseError("RAGFlow response JSON must be an object")

        return response.status_code, body

    def close(self) -> None:
        self._client.close()
