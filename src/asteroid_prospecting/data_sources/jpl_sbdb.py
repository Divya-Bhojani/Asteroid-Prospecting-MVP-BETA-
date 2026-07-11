from __future__ import annotations

from typing import Any

import requests

from asteroid_prospecting.data_sources.cache import load_cache, save_cache


JPL_SBDB_API_URL = "https://ssd-api.jpl.nasa.gov/sbdb.api"
DEFAULT_TIMEOUT_SECONDS = 15


class JPLSBDBError(RuntimeError):
    """
    Raised when a JPL SBDB API request fails.
    """


def _make_cache_name(identifier: str) -> str:
    """
    Create a stable cache filename for a JPL SBDB request.
    """

    safe_identifier = (
        identifier.strip()
        .replace("/", "_")
        .replace("\\", "_")
        .replace(":", "_")
        .replace(" ", "_")
        .replace("(", "_")
        .replace(")", "_")
    )

    return f"jpl_sbdb_{safe_identifier}"


def fetch_jpl_sbdb_profile(identifier: str) -> dict[str, Any]:
    """
    Fetch one asteroid/small-body profile from the JPL SBDB API.

    Parameters
    ----------
    identifier:
        Small-body identifier accepted by JPL SBDB.
        Examples:
        - "Bennu"
        - "101955"
        - "1991 VG"
        - "99942"
        - "Apophis"

    Returns
    -------
    dict[str, Any]
        Raw JSON response from JPL SBDB.
    """

    cleaned_identifier = identifier.strip()

    if not cleaned_identifier:
        raise ValueError("identifier cannot be empty")

    cache_name = _make_cache_name(cleaned_identifier)
    cached_data = load_cache(cache_name)

    if cached_data is not None:
        if isinstance(cached_data, dict):
            return cached_data

        raise JPLSBDBError(f"Cache file {cache_name} did not contain a dictionary.")

    params = {
        "sstr": cleaned_identifier,
        "phys-par": "true",
        "orbit-defs": "true",
    }

    try:
        response = requests.get(
            JPL_SBDB_API_URL,
            params=params,
            timeout=DEFAULT_TIMEOUT_SECONDS,
        )
        response.raise_for_status()

    except requests.exceptions.Timeout as exc:
        raise JPLSBDBError("JPL SBDB API request timed out.") from exc

    except requests.exceptions.ConnectionError as exc:
        raise JPLSBDBError("Network connection failed during JPL SBDB request.") from exc

    except requests.exceptions.HTTPError as exc:
        try:
            error_details = response.json()
        except ValueError:
            error_details = response.text

        raise JPLSBDBError(
            f"JPL SBDB API returned a bad HTTP response: "
            f"{response.status_code}. Details: {error_details}"
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise JPLSBDBError("JPL SBDB API request failed.") from exc

    try:
        response_json = response.json()

    except ValueError as exc:
        raise JPLSBDBError("JPL SBDB API returned invalid JSON.") from exc

    if not isinstance(response_json, dict):
        raise JPLSBDBError("JPL SBDB API returned an unexpected response type.")

    if "code" in response_json and str(response_json.get("code")) != "200":
        message = response_json.get("message", "No error message provided.")
        raise JPLSBDBError(f"JPL SBDB API error: {message}")

    save_cache(cache_name, response_json)

    return response_json


def _list_to_lookup(items: list[dict[str, Any]] | None) -> dict[str, Any]:
    """
    Convert a list of SBDB parameter dictionaries into a name/value lookup.

    SBDB often returns orbit elements and physical parameters as lists like:

        [
            {"name": "a", "value": "1.126"},
            {"name": "e", "value": "0.203"}
        ]

    This helper turns that into:

        {
            "a": "1.126",
            "e": "0.203"
        }
    """

    lookup = {}

    if not isinstance(items, list):
        return lookup

    for item in items:
        if not isinstance(item, dict):
            continue

        name = item.get("name")
        value = item.get("value")

        if name is not None:
            lookup[str(name)] = value

    return lookup


def get_sbdb_object_info(raw_profile: dict[str, Any]) -> dict[str, Any]:
    """
    Extract the basic object section from a raw SBDB response.
    """

    obj = raw_profile.get("object", {})

    if not isinstance(obj, dict):
        return {}

    return obj


def get_sbdb_orbit_info(raw_profile: dict[str, Any]) -> dict[str, Any]:
    """
    Extract the orbit section from a raw SBDB response.
    """

    orbit = raw_profile.get("orbit", {})

    if not isinstance(orbit, dict):
        return {}

    return orbit


def get_sbdb_orbit_elements(raw_profile: dict[str, Any]) -> dict[str, Any]:
    """
    Extract orbit elements from the raw SBDB response as a lookup dictionary.
    """

    orbit = get_sbdb_orbit_info(raw_profile)
    elements = orbit.get("elements")

    return _list_to_lookup(elements)


def get_sbdb_physical_parameters(raw_profile: dict[str, Any]) -> dict[str, Any]:
    """
    Extract physical parameters from the raw SBDB response as a lookup dictionary.
    """

    phys_par = raw_profile.get("phys_par")

    return _list_to_lookup(phys_par)


def summarize_jpl_sbdb_profile(raw_profile: dict[str, Any]) -> dict[str, Any]:
    """
    Create a readable summary of the most useful raw SBDB fields.

    This is not the full normalizer yet. It helps us inspect what SBDB returns.
    """

    obj = get_sbdb_object_info(raw_profile)
    orbit = get_sbdb_orbit_info(raw_profile)
    elements = get_sbdb_orbit_elements(raw_profile)
    phys = get_sbdb_physical_parameters(raw_profile)

    return {
        # Identity
        "spkid": obj.get("spkid"),
        "object_fullname": obj.get("fullname"),
        "primary_designation": obj.get("des"),
        "name": obj.get("name"),
        "neo": obj.get("neo"),
        "pha": obj.get("pha"),
        "orbit_class": obj.get("orbit_class", {}).get("code")
        if isinstance(obj.get("orbit_class"), dict)
        else obj.get("orbit_class"),

        # Orbit metadata / data quality
        "orbit_id": orbit.get("orbit_id"),
        "condition_code": orbit.get("condition_code"),
        "data_arc_span_days": orbit.get("data_arc"),
        "observations_used_total": orbit.get("n_obs_used"),
        "orbit_solution_date": orbit.get("soln_date"),
        "earth_moid_au": orbit.get("moid"),

        # Orbital elements
        "semi_major_axis_au": elements.get("a"),
        "eccentricity": elements.get("e"),
        "inclination_deg": elements.get("i"),
        "perihelion_au": elements.get("q"),
        "aphelion_au": elements.get("ad"),
        "orbital_period_days": elements.get("per"),

        # Physical parameters
        "absolute_magnitude_h": phys.get("H"),
        "estimated_diameter_km": phys.get("diameter"),
        "albedo": phys.get("albedo"),
        "rotation_period_hours": phys.get("rot_per"),

        # Spectral / taxonomy parameters
        "spectral_type_smassii": phys.get("spec_B"),
        "spectral_type_tholen": phys.get("spec_T"),

        # Source tracking
        "source": "JPL SBDB API",
    }