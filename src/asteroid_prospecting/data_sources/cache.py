from __future__ import annotations

import json
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[3]
CACHE_DIR = PROJECT_ROOT / "data" / "cache"


def _safe_cache_path(cache_name: str) -> Path:
    """
    Convert a cache name into a safe JSON file path inside data/cache/.

    Example:
        "asterank_bennu" becomes data/cache/asterank_bennu.json
    """

    if not cache_name.endswith(".json"):
        cache_name = f"{cache_name}.json"

    safe_name = (
        cache_name.replace("/", "_")
        .replace("\\", "_")
        .replace(":", "_")
        .replace(" ", "_")
    )

    return CACHE_DIR / safe_name


def load_cache(cache_name: str) -> dict[str, Any] | list[Any] | None:
    """
    Load cached JSON data.

    Returns None if the cache file does not exist.
    """

    cache_path = _safe_cache_path(cache_name)

    if not cache_path.exists():
        return None

    with cache_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_cache(cache_name: str, data: dict[str, Any] | list[Any]) -> None:
    """
    Save data to a local JSON cache file.
    """

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    cache_path = _safe_cache_path(cache_name)

    with cache_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)