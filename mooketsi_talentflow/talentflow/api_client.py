from __future__ import annotations

import httpx


class ApiError(Exception):
    """Failed API call; the message is safe to show to the user."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class ApiClient:
    """Async wrapper around the REST operations for any MockAPI resource."""

    def __init__(self, base_url: str, timeout: float = 10.0):
        self._http = httpx.AsyncClient(base_url=base_url.rstrip("/"), timeout=timeout)

    async def _request(self, method: str, path: str, **kwargs):
        """Send a request and turn any failure into an ApiError."""
        try:
            response = await self._http.request(method, path, **kwargs)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as err:
            code = err.response.status_code
            raise ApiError(f"{method} {path} failed with status {code}", code) from err
        except httpx.RequestError as err:
            raise ApiError(
                "Could not reach MockAPI. Check your internet connection and API_BASE_URL."
            ) from err
        except ValueError as err:
            raise ApiError(f"{method} {path} returned an unexpected response") from err

    async def get_all(self, resource: str) -> list[dict]:
        try:
            data = await self._request("GET", f"/{resource}")
        except ApiError as err:
            # MockAPI returns 404 for an empty collection
            if err.status == 404:
                return []
            raise
        return data if isinstance(data, list) else []

    async def create(self, resource: str, payload: dict) -> dict:
        return await self._request("POST", f"/{resource}", json=payload)

    async def update(self, resource: str, item_id: str, payload: dict) -> dict:
        return await self._request("PUT", f"/{resource}/{item_id}", json=payload)

    async def delete(self, resource: str, item_id: str) -> dict:
        return await self._request("DELETE", f"/{resource}/{item_id}")

    async def close(self) -> None:
        await self._http.aclose()
