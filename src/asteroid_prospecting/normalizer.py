from __future__ import annotations

import re
from typing import Any
from asteroid_prospecting.composition import infer_composition_profile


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


def _derive_name_from_fullname(
    fullname: Any,
    primary_designation: Any,
) -> str | None:
    """
    Try to derive a common asteroid name from an SBDB full name.

    Example:
        "101955 Bennu (1999 RQ36)" -> "Bennu"

    If the object appears to only have a designation, return None.
    """

    clean_fullname = _clean_text(fullname)
    clean_designation = _clean_text(primary_designation)

    if clean_fullname is None:
        return None

    # Remove parenthetical provisional designation.
    without_parentheses = re.sub(r"\s*\(.*?\)\s*", "", clean_fullname).strip()

    # Remove leading primary designation if present.
    if clean_designation and without_parentheses.startswith(clean_designation):
        possible_name = without_parentheses[len(clean_designation):].strip()
    else:
        possible_name = without_parentheses

    if not possible_name:
        return None

    # If what remains still looks like only a designation, do not treat it as a name.
    if re.fullmatch(r"\d{4}\s+[A-Z]{1,2}\d*", possible_name):
        return None

    if clean_designation and possible_name == clean_designation:
        return None

    return possible_name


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


def normalize_jpl_sbdb_summary(sbdb_summary: dict[str, Any]) -> dict[str, Any]:
    """
    Convert a summarized JPL SBDB profile into our internal MVP schema.

    JPL SBDB is now treated as the primary asteroid profile source.
    Asterank remains useful as an optional enrichment/reference source.
    """



    derived_name = _clean_text(sbdb_summary.get("name")) or _derive_name_from_fullname(
        sbdb_summary.get("object_fullname"),
        sbdb_summary.get("primary_designation"),
    )

    selected_spectral_type = _clean_text(
        sbdb_summary.get("spectral_type_smassii")
    ) or _clean_text(
        sbdb_summary.get("spectral_type_tholen")
    )

    taxonomy_system = None
    if _clean_text(sbdb_summary.get("spectral_type_smassii")):
        taxonomy_system = "JPL SBDB/SMASSII"
    elif _clean_text(sbdb_summary.get("spectral_type_tholen")):
        taxonomy_system = "JPL SBDB/Tholen"

    composition_profile = infer_composition_profile(selected_spectral_type)


    return {
        # Identity fields
        "spkid": _clean_text(sbdb_summary.get("spkid")),
        "object_fullname": _clean_text(sbdb_summary.get("object_fullname")),
        "primary_designation": _clean_text(sbdb_summary.get("primary_designation")),
        "name": derived_name,

        # Classification fields
        "neo": _clean_text(sbdb_summary.get("neo")),
        "pha": _clean_text(sbdb_summary.get("pha")),
        "orbit_class": _clean_text(sbdb_summary.get("orbit_class")),

        # Orbit metadata / data quality fields
        "orbit_id": _clean_text(sbdb_summary.get("orbit_id")),
        "condition_code": _to_float(sbdb_summary.get("condition_code")),
        "data_arc_span_days": _to_float(sbdb_summary.get("data_arc_span_days")),
        "observations_used_total": _to_int(
            sbdb_summary.get("observations_used_total")
        ),
        "orbit_solution_date": _clean_text(sbdb_summary.get("orbit_solution_date")),

        # Orbital fields
        "semi_major_axis_au": _to_float(sbdb_summary.get("semi_major_axis_au")),
        "eccentricity": _to_float(sbdb_summary.get("eccentricity")),
        "inclination_deg": _to_float(sbdb_summary.get("inclination_deg")),
        "perihelion_au": _to_float(sbdb_summary.get("perihelion_au")),
        "aphelion_au": _to_float(sbdb_summary.get("aphelion_au")),
        "orbital_period_days": _to_float(sbdb_summary.get("orbital_period_days")),
        "earth_moid_au": _to_float(sbdb_summary.get("earth_moid_au")),

        # Physical fields
        "absolute_magnitude_h": _to_float(sbdb_summary.get("absolute_magnitude_h")),
        "estimated_diameter_km": _to_float(
            sbdb_summary.get("estimated_diameter_km")
        ),
        "albedo": _to_float(sbdb_summary.get("albedo")),
        "rotation_period_hours": _to_float(
            sbdb_summary.get("rotation_period_hours")
        ),

        # Resource/taxonomy fields
        "selected_spectral_type": selected_spectral_type,
        "taxonomy_system": taxonomy_system,
        "composition_reference": composition_profile["composition_reference"],
        "possible_minerals_reference": composition_profile[
            "possible_minerals_reference"
        ],
        "composition_note": composition_profile["composition_note"],

        # Asterank enrichment fields are not filled by SBDB.
        # They can be added later by optional Asterank enrichment.
        "delta_v_reference": None,
        "economic_value_reference": None,
        "economic_profit_reference": None,
        "external_asterank_score": None,

        # Source tracking
        "source": "JPL SBDB API",
    }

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