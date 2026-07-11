from __future__ import annotations

from typing import Any


def _pick_fields(
    source: dict[str, Any],
    fields: list[str],
) -> dict[str, Any]:
    """
    Return a smaller dictionary containing only selected fields.
    """

    return {field: source.get(field) for field in fields}


def build_profile_view(profile_result: dict[str, Any]) -> dict[str, Any]:
    """
    Convert the backend profile-builder result into a clean display/API structure.

    This function is meant for:
    - terminal examples
    - Streamlit app
    - future API responses
    - future markdown reports

    It does not fetch data.
    It only reshapes the result from build_asteroid_profile(...).
    """

    combined_profile = profile_result.get("combined_profile", {})

    identity = _pick_fields(
        combined_profile,
        [
            "spkid",
            "object_fullname",
            "primary_designation",
            "name",
            "neo",
            "pha",
            "orbit_class",
        ],
    )

    orbit = _pick_fields(
        combined_profile,
        [
            "orbit_id",
            "semi_major_axis_au",
            "eccentricity",
            "inclination_deg",
            "perihelion_au",
            "aphelion_au",
            "earth_moid_au",
            "orbital_period_days",
            "condition_code",
            "data_arc_span_days",
            "observations_used_total",
            "orbit_solution_date",
        ],
    )

    physical = _pick_fields(
        combined_profile,
        [
            "absolute_magnitude_h",
            "estimated_diameter_km",
            "albedo",
            "rotation_period_hours",
            "selected_spectral_type",
            "taxonomy_system",
            "composition_reference",
            "possible_minerals_reference",
            "composition_note",
        ],
    )

    references = _pick_fields(
        combined_profile,
        [
            "delta_v_reference",
            "economic_value_reference",
            "economic_profit_reference",
            "external_asterank_score",
        ],
    )

    selected_close_approach = profile_result.get("selected_best_approach")

    close_approaches = profile_result.get("upcoming_approaches", [])

    missing_data = profile_result.get("missing_data_report", {})

    confidence = profile_result.get("confidence", {})

    sources = profile_result.get("source_status", {})

    warnings = [
        "Economic value and profit fields are optional reference indicators only.",
        "Reference indicators are not confirmed mineable value or validated mission profit.",
        "Delta-v reference is not a complete mission design or trajectory solution.",
        "This profile is an early screening/intelligence output, not a final feasibility study.",
    ]

    return {
        "identity": identity,
        "orbit": orbit,
        "physical": physical,
        "close_approaches": close_approaches,
        "selected_close_approach": selected_close_approach,
        "references": references,
        "missing_data": missing_data,
        "confidence": confidence,
        "sources": sources,
        "warnings": warnings,
    }