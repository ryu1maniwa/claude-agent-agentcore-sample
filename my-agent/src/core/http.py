"""
HTTP client module.
"""

import httpx

from .config import config


class HttpClient:
    """HTTP client for external API calls."""

    def __init__(self, base_url: str, headers: dict | None = None):
        self.base_url = base_url
        self.headers = headers or {}

    async def get(self, path: str, **kwargs) -> dict:
        """Send GET request."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}{path}",
                headers=self.headers,
                **kwargs,
            )
            response.raise_for_status()
            return response.json()

    async def post(self, path: str, **kwargs) -> dict:
        """Send POST request."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}{path}",
                headers=self.headers,
                **kwargs,
            )
            response.raise_for_status()
            return response.json()


# Default HTTP client instance
http_client = HttpClient(
    base_url=config.API_BASE_URL,
    headers={
        "Authorization": f"Bearer {config.API_KEY}",
        "Content-Type": "application/json",
    },
)
