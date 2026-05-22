from __future__ import annotations
import io
import httpx
from PIL import Image
from ..config import HTTP_TIMEOUT, HTTP_HEADERS


async def get_image_dimensions(src: str) -> tuple[int | None, int | None, float | None]:
    """Return (width, height, size_kb). Returns (None, None, None) on failure."""
    try:
        async with httpx.AsyncClient(timeout=10, headers=HTTP_HEADERS) as client:
            r = await client.get(src)
        if r.status_code != 200:
            return None, None, None
        size_kb = round(len(r.content) / 1024, 1)
        img = Image.open(io.BytesIO(r.content))
        return img.width, img.height, size_kb
    except Exception:
        return None, None, None
