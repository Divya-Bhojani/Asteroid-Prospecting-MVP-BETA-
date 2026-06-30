from __future__ import annotations

import json
from typing import Any

import requests

from asteroid_prospecting.data_sources.cache import load_cache, save_cache


ASTERANK_API_URL = "http://asterank.com/api/asterank"
DEFAULT_TIMEOUT_SECONDS = 15


class AsterankAPIError(RuntimeError):
    """
    Raised when an Asterank API request fails.
    """


def _make_cache_name(prefix: str, query: dict[str, Any], limit: int) -> str:
    """
    Create a stable cache filename from a query.
    """

    query_text = json.dumps(query, sort_keys=True)

    safe_query_text = (
        query_text.replace("{", "")
        .replace("}", "")
        .replace('"', "")
        .replace(":", "_")
        .replace(",", "_")
        .replace("$", "")
        .replace(" ", "")
        .replace("/", "_")
        .replace("\\", "_")
    )

    return f"{prefix}_{safe_query_text}_limit_{limit}"


def _request_asterank(
    query: dict[str, Any],
    limit: int,
    cache_name: str | None = None,
) -> list[dict[str, Any]]:
    """
    Request asteroid data from the Asterank API.

    Asterank expects Mongo-style JSON in the query parameter.
    """

    if limit <= 0:
        raise ValueError("limit must be greater than 0")

    if cache_name is not None:
        cached_data = load_cache(cache_name)

        if cached_data is not None:
            if isinstance(cached_data, list):
                return cached_data

            raise AsterankAPIError(
                f"Cache file {cache_name} did not contain a list response."
            )

    params = {
        "query": json.dumps(query),
        "limit": limit,
    }

    try:
        response = requests.get(
            ASTERANK_API_URL,
            params=params,
            timeout=DEFAULT_TIMEOUT_SECONDS,
        )
        response.raise_for_status()

    except requests.exceptions.Timeout as exc:
        raise AsterankAPIError("Asterank API request timed out.") from exc

    except requests.exceptions.ConnectionError as exc:
        raise AsterankAPIError(
            "Network connection failed during Asterank request."
        ) from exc

    except requests.exceptions.HTTPError as exc:
        raise AsterankAPIError(
            f"Asterank API returned a bad HTTP response: {response.status_code}"
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise AsterankAPIError("Asterank API request failed.") from exc

    try:
        data = response.json()

    except ValueError as exc:
        raise AsterankAPIError("Asterank API returned invalid JSON.") from exc

    if not isinstance(data, list):
        raise AsterankAPIError("Asterank API response was not a list.")

    if cache_name is not None:
        save_cache(cache_name, data)

    return data


def search_asterank_by_name(query: str, limit: int = 5) -> list[dict[str, Any]]:
    """
    Search Asterank by asteroid name, full name, or provisional designation.

    Uses Mongo-style regex matching on common identity fields.
    """

    cleaned_query = query.strip()

    if not cleaned_query:
        raise ValueError("Search query cannot be empty.")

    mongo_query = {
        "$or": [
            {"full_name": {"$regex": cleaned_query, "$options": "i"}},
            {"name": {"$regex": cleaned_query, "$options": "i"}},
            {"prov_des": {"$regex": cleaned_query, "$options": "i"}},
        ]
    }

    cache_name = _make_cache_name(
        prefix=f"asterank_search_{cleaned_query}",
        query=mongo_query,
        limit=limit,
    )

    return _request_asterank(
        query=mongo_query,
        limit=limit,
        cache_name=cache_name,
    )


def fetch_asterank_low_dv(limit: int = 10) -> list[dict[str, Any]]:
    """
    Fetch a small test list of lower-delta-v near-Earth asteroid entries.

    This is not a mission recommendation. It is only a convenient API test
    query for objects with accessible-looking Asterank delta-v values.
    """

    mongo_query = {
        "dv": {"$gt": 0, "$lt": 6},
        "neo": "Y",
        "a": {"$gt": 0.7, "$lt": 1.8},
        "i": {"$lt": 15},
    }

    cache_name = _make_cache_name(
        prefix="asterank_low_dv",
        query=mongo_query,
        limit=limit,
    )

    return _request_asterank(
        query=mongo_query,
        limit=limit,
        cache_name=cache_name,
    )