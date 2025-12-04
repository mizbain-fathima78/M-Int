import asyncio
import httpx
import mimetypes
# from constants import DEFAULT_API_ENDPOINT, API_PATHS, DEFAULT_TIMEOUT, DEFAULT_POLLING_INTERVAL, DEFAULT_MAX_ATTEMPTS
from realitydefender.core.constants import (
    DEFAULT_API_ENDPOINT,
    API_PATHS,
    DEFAULT_TIMEOUT,
    DEFAULT_POLLING_INTERVAL,
    DEFAULT_MAX_ATTEMPTS
)

class RealityDefenderAsyncClient:

    def __init__(self, api_key: str):
        self.base_url = DEFAULT_API_ENDPOINT
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    async def _request(self, method: str, path: str, json=None):
        url = self.base_url + path

        async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT / 1000) as client:
            response = await client.request(method, url, headers=self.headers, json=json)
            response.raise_for_status()
            print("REQUEST URL:", url)
            print("PAYLOAD:", json)
            print("HEADERS:", self.headers)

            return response.json()

    # -----------------------
    # SIGNED URL API
    # -----------------------
    
    async def get_signed_url(self, filename: str):
        mime, _ = mimetypes.guess_type(filename)

        # payload = {"filename": filename}
        payload = {
        "file_name": filename,
        "content_type": mime or "application/octet-stream"
        }

        return await self._request(
            "POST",
            API_PATHS["SIGNED_URL"],
            json=payload
        )

    # -----------------------
    # SOCIAL MEDIA API
    # -----------------------
    async def submit_social_link(self, url: str):
        payload = {"url": url}

        return await self._request(
            "POST",
            API_PATHS["SOCIAL_MEDIA"],
            json=payload
        )

    # -----------------------
    # MEDIA RESULT
    # -----------------------
    async def get_result(self, media_id: str):
        return await self._request(
            "GET",
            f"{API_PATHS['MEDIA_RESULT']}/{media_id}"
        )

    # -----------------------
    # FETCH ALL
    # -----------------------
    async def get_all_results(self, page=1):
        return await self._request(
            "GET",
            f"{API_PATHS['ALL_MEDIA_RESULTS']}?page={page}"
        )

    # -----------------------
    # POLL RESULT
    # -----------------------
    async def poll_result(self, media_id: str):
        for attempt in range(DEFAULT_MAX_ATTEMPTS):
            result = await self.get_result(media_id)

            if result["status"] in ("done", "failed"):
                return result

            print(f"Polling attempt {attempt+1}...")
            await asyncio.sleep(DEFAULT_POLLING_INTERVAL / 1000)

        raise TimeoutError("Polling timeout exceeded.")
