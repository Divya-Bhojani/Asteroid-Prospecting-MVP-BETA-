from __future__ import annotations

import json
from typing import Any

import requests

from asteroid_prospecting.data_sources.cache import load_cache, save_cache


JPL_CAD_API_URL = "https://ssd-api.jpl.nasa.gov/cad.api"
DEFAULT_TIMEOUT_SECONDS = 15

DEFAULT_DATE_MIN = "2026-06-23"
DEFAULT_DATE_MAX = "2100-06-23"


class JPLCADError(RuntimeError):
    """
    Raised when a JPL CAD API request fails.
    """


def _make_cache_name(
    designation: str,
    date_min: str,
    date_max: str,
    body: str,
) -> str:
    """
    Create a stable cache filename for a JPL CAD request.
    """

    safe_designation = (
        designation.strip()
        .replace("/", "_")
        .replace("\\", "_")
        .replace(":", "_")
        .replace(" ", "_")
    )

    safe_body = body.strip().replace(" ", "_")

    return f"jpl_cad_{safe_designation}_{safe_body}_{date_min}_to_{date_max}"


def _records_from_jpl_response(response_json: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Convert JPL CAD's table-style JSON into a list of dictionaries.

    JPL CAD returns:
        {
            "fields": ["des", "orbit_id", "jd", "cd", "dist", ...],
            "data": [
                ["99942", "JPL 224", "2462240.5", "2029-Apr-13", "0.000254", ...]
            ]
        }

    This function turns each row into:
        {
            "des": "99942",
            "cd": "2029-Apr-13",
            "dist": "0.000254",
            ...
        }
    """

    fields = response_json.get("fields")
    data_rows = response_json.get("data", [])

    if not isinstance(fields, list):
        raise JPLCADError("JPL CAD response is missing a valid 'fields' list.")

    if not isinstance(data_rows, list):
        raise JPLCADError("JPL CAD response is missing a valid 'data' list.")

    records = []

    for row in data_rows:
        if not isinstance(row, list):
            continue

        record = dict(zip(fields, row))
        records.append(record)

    return records


def fetch_jpl_close_approaches(
    designation: str,
    date_min: str = DEFAULT_DATE_MIN,
    date_max: str = DEFAULT_DATE_MAX,
    dist_max_au: float = 1.0,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """
    Fetch close-approach events for one asteroid from the JPL CAD API.

    Parameters
    ----------
    designation:
        Asteroid designation or name accepted by JPL CAD.
        Examples: "Bennu", "99942", "Apophis", "1566".

    date_min:
        Start date for close-approach search in YYYY-MM-DD format.

    date_max:
        End date for close-approach search in YYYY-MM-DD format.

    body:
        Close-approach body. For this MVP, use "Earth".

    limit:
        Maximum number of events to return.
    """

    cleaned_designation = designation.strip()

    if not cleaned_designation:
        raise ValueError("designation cannot be empty")

    if limit <= 0:
        raise ValueError("limit must be greater than 0")

    cache_name = _make_cache_name(
        cleaned_designation,
        date_min,
        date_max,
        f"dist_{dist_max_au}",
    )

    cached_data = load_cache(cache_name)

    if cached_data is not None:
        if isinstance(cached_data, list):
            return cached_data

        raise JPLCADError(f"Cache file {cache_name} did not contain a list response.")

    params = {
        "des": cleaned_designation,
        "date-min": date_min,
        "date-max": date_max,
        "dist-max": str(dist_max_au),
        "sort": "date",
        "limit": limit,
    }

    try:
        response = requests.get(
            JPL_CAD_API_URL,
            params=params,
            timeout=DEFAULT_TIMEOUT_SECONDS,
        )
        response.raise_for_status()

    except requests.exceptions.Timeout as exc:
        raise JPLCADError("JPL CAD API request timed out.") from exc

    except requests.exceptions.ConnectionError as exc:
        raise JPLCADError("Network connection failed during JPL CAD request.") from exc

    except requests.exceptions.HTTPError as exc:
        raise JPLCADError(
            f"JPL CAD API returned a bad HTTP response: {response.status_code}"
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise JPLCADError("JPL CAD API request failed.") from exc

    try:
        response_json = response.json()

    except ValueError as exc:
        raise JPLCADError("JPL CAD API returned invalid JSON.") from exc

    records = _records_from_jpl_response(response_json)

    save_cache(cache_name, records)

    return records


def select_closest_earth_approach(
    records: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """
    Select the closest nominal Earth approach from JPL CAD records.

    The JPL CAD API returns distance values as strings, so we convert 'dist'
    to float before sorting.
    """

    if not records:
        return None

    valid_records = []

    for record in records:
        try:
            distance_au = float(record["dist"])
        except (KeyError, TypeError, ValueError):
            continue

        valid_records.append((distance_au, record))

    if not valid_records:
        return None

    valid_records.sort(key=lambda item: item[0])

    return valid_records[0][1]


def select_upcoming_earth_approaches(
    records: list[dict[str, Any]],
    count: int = 5,
) -> list[dict[str, Any]]:
    """
    Select the next upcoming Earth close approaches from JPL CAD records.

    JPL CAD records include a Julian date field called 'jd'.
    Sorting by 'jd' gives chronological order.
    """

    valid_records = []

    for record in records:
        try:
            julian_date = float(record["jd"])
        except (KeyError, TypeError, ValueError):
            continue

        valid_records.append((julian_date, record))

    valid_records.sort(key=lambda item: item[0])

    return [record for _, record in valid_records[:count]]



def summarize_close_approach(record: dict[str, Any] | None) -> dict[str, Any]:
    """
    Convert one JPL CAD close-approach record into the field names
    our MVP cares about.

    This is not the full normalizer yet. It is only a small summary helper.
    """

    if record is None:
        return {
            "selected_close_approach_body": None,
            "selected_close_approach_date": None,
            "selected_close_approach_distance_au": None,
            "selected_close_approach_relative_velocity_km_s": None,
        }

    return {
        "selected_close_approach_body": record.get("body") or "Earth",
        "selected_close_approach_date": record.get("cd"),
        "selected_close_approach_distance_au": record.get("dist"),
        "selected_close_approach_relative_velocity_km_s": record.get("v_rel"),
    }

def summarize_close_approaches(
    records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Convert multiple JPL CAD close-approach records into a cleaner summary format.
    """

    summaries = []

    for record in records:
        summaries.append(
            {
                "selected_close_approach_body": record.get("body") or "Earth",
                "selected_close_approach_date": record.get("cd"),
                "selected_close_approach_distance_au": record.get("dist"),
                "selected_close_approach_relative_velocity_km_s": record.get("v_rel"),
            }
        )

    return summaries