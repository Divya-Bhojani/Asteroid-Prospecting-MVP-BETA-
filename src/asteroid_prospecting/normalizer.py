from __future__ import annotations

from typing import Any


def _to_float(value: Any) -> float | None:
    """
    Safely convert a value to float.

    API data often arrives as strings, numbers, blanks, or None.
    This helper makes numeric conversion consistent.
    """

    if value is None or value == "":
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _to_int(value: Any) -> int | None:
    """
    Safely convert a value to int.

    Some API fields may arrive as floats like 518.0.
    We convert them to int where appropriate.
    """

    if value is None or value == "":
        return None

    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _clean_text(value: Any) -> str | None:
    """
    Safely convert a value to clean text.

    Blank strings become None.
    """

    if value is None:
        return None

    text = str(value).strip()

    if not text:
        return None

    return text


def normalize_asterank_record(raw_record: dict[str, Any]) -> dict[str, Any]:
    """
    Convert one raw Asterank asteroid record into our internal MVP schema.

    This keeps Asterank's economic fields, but labels them as reference
    indicators rather than confirmed mineable value.
    """

    return {
        # Identity fields
        "object_fullname": _clean_text(raw_record.get("full_name")),
        "primary_designation": _clean_text(raw_record.get("prov_des")),
        "name": _clean_text(raw_record.get("name")),

        # Classification fields
        "neo": _clean_text(raw_record.get("neo")),
        "pha": _clean_text(raw_record.get("pha")),
        "orbit_class": _clean_text(raw_record.get("class")),

        # Orbital fields
        "semi_major_axis_au": _to_float(raw_record.get("a")),
        "eccentricity": _to_float(raw_record.get("e")),
        "inclination_deg": _to_float(raw_record.get("i")),
        "earth_moid_au": _to_float(raw_record.get("moid")),

        # Physical fields
        "absolute_magnitude_h": _to_float(raw_record.get("H")),
        "estimated_diameter_km": _to_float(raw_record.get("diameter")),
        "albedo": _to_float(raw_record.get("albedo")),

        # Spectral/taxonomy fields
        "selected_spectral_type": _clean_text(raw_record.get("spec")),
        "taxonomy_system": "Asterank/spec" if _clean_text(raw_record.get("spec")) else None,

        # Mission/accessibility reference fields
        "delta_v_reference": _to_float(raw_record.get("dv")),

        # Economic reference fields
        # These are retained for long-term resource-intelligence work,
        # but should not be interpreted as confirmed mineable value.
        "economic_value_reference": _to_float(raw_record.get("price")),
        "economic_profit_reference": _to_float(raw_record.get("profit")),
        "external_asterank_score": _to_float(raw_record.get("score")),

        # Confidence/data quality fields
        "condition_code": _to_float(raw_record.get("condition_code")),
        "data_arc_span_days": _to_float(raw_record.get("data_arc")),
        "observations_used_total": _to_int(raw_record.get("n_obs_used")),

        # Source tracking
        "source": "Asterank API",
    }


def normalize_jpl_cad_summary(cad_summary: dict[str, Any] | None) -> dict[str, Any]:
    """
    Convert a JPL CAD close-approach summary into our internal schema.

    The input should usually come from summarize_close_approach(...)
    in data_sources/jpl_cad.py.
    """

    if cad_summary is None:
        return {
            "selected_close_approach_body": None,
            "selected_close_approach_date": None,
            "selected_close_approach_distance_au": None,
            "selected_close_approach_relative_velocity_km_s": None,
            "close_approach_source": "JPL CAD API",
        }

    return {
        "selected_close_approach_body": _clean_text(
            cad_summary.get("selected_close_approach_body")
        ),
        "selected_close_approach_date": _clean_text(
            cad_summary.get("selected_close_approach_date")
        ),
        "selected_close_approach_distance_au": _to_float(
            cad_summary.get("selected_close_approach_distance_au")
        ),
        "selected_close_approach_relative_velocity_km_s": _to_float(
            cad_summary.get("selected_close_approach_relative_velocity_km_s")
        ),
        "close_approach_source": "JPL CAD API",
    }


def combine_normalized_records(
    asteroid_record: dict[str, Any],
    close_approach_record: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Combine normalized asteroid data and normalized close-approach data.

    This lets us build one internal asteroid profile from multiple sources.
    """

    combined = asteroid_record.copy()

    if close_approach_record is not None:
        combined.update(close_approach_record)

    return combined


def get_missing_fields(record: dict[str, Any], fields: list[str]) -> list[str]:
    """
    Return a list of fields that are missing or empty in a normalized record.
    """

    missing = []

    for field in fields:
        value = record.get(field)

        if value is None or value == "":
            missing.append(field)

    return missing