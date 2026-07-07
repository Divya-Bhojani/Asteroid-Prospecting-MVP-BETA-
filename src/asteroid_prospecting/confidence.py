from __future__ import annotations

from typing import Any


def _is_available(value: Any) -> bool:
    """
    Return True if a field has usable data.
    """

    return value is not None and value != ""


def _score_field_presence(
    profile: dict[str, Any],
    fields: list[str],
    weight_per_field: float,
) -> float:
    """
    Add score for each available field in a field group.
    """

    score = 0.0

    for field in fields:
        if _is_available(profile.get(field)):
            score += weight_per_field

    return score


def compute_profile_confidence_score(
    profile: dict[str, Any],
    missing_data_report: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Compute a confidence score for a normalized asteroid profile.

    This score measures how complete and trustworthy the available profile data is.

    It does not measure asteroid value, accessibility, or mission priority.
    """

    score = 0.0
    notes = []

    identity_fields = [
        "object_fullname",
        "primary_designation",
        "spkid",
    ]

    orbit_fields = [
        "orbit_class",
        "semi_major_axis_au",
        "eccentricity",
        "inclination_deg",
        "earth_moid_au",
        "perihelion_au",
        "aphelion_au",
    ]

    physical_fields = [
        "absolute_magnitude_h",
        "estimated_diameter_km",
        "albedo",
        "rotation_period_hours",
        "selected_spectral_type",
    ]

    close_approach_fields = [
        "selected_close_approach_date",
        "selected_close_approach_distance_au",
        "selected_close_approach_relative_velocity_km_s",
    ]

    data_quality_fields = [
        "condition_code",
        "data_arc_span_days",
        "observations_used_total",
        "orbit_solution_date",
    ]

    enrichment_fields = [
        "delta_v_reference",
        "economic_value_reference",
        "economic_profit_reference",
        "external_asterank_score",
    ]

    # Maximum base score = 100
    score += _score_field_presence(profile, identity_fields, 4.0)          # max 12
    score += _score_field_presence(profile, orbit_fields, 5.0)            # max 35
    score += _score_field_presence(profile, physical_fields, 4.0)         # max 20
    score += _score_field_presence(profile, close_approach_fields, 5.0)   # max 15
    score += _score_field_presence(profile, data_quality_fields, 3.0)     # max 12
    score += _score_field_presence(profile, enrichment_fields, 1.5)       # max 6

    # Data-quality bonuses/penalties
    condition_code = profile.get("condition_code")
    data_arc_span_days = profile.get("data_arc_span_days")
    observations_used_total = profile.get("observations_used_total")

    try:
        if condition_code is not None:
            condition_code_float = float(condition_code)

            if condition_code_float <= 1:
                score += 3
                notes.append("Strong orbit solution: low condition code.")
            elif condition_code_float >= 5:
                score -= 8
                notes.append("Caution: high orbit condition code.")
    except (TypeError, ValueError):
        score -= 3
        notes.append("Caution: condition code is not numeric.")

    try:
        if data_arc_span_days is not None:
            data_arc_float = float(data_arc_span_days)

            if data_arc_float >= 3650:
                score += 3
                notes.append("Strong observation history: data arc longer than 10 years.")
            elif data_arc_float < 365:
                score -= 5
                notes.append("Caution: data arc shorter than one year.")
    except (TypeError, ValueError):
        score -= 3
        notes.append("Caution: data arc is not numeric.")

    try:
        if observations_used_total is not None:
            observations_int = int(observations_used_total)

            if observations_int >= 100:
                score += 3
                notes.append("Strong observation count.")
            elif observations_int < 50:
                score -= 5
                notes.append("Caution: low observation count.")
    except (TypeError, ValueError):
        score -= 3
        notes.append("Caution: observation count is not numeric.")

    # Missing-data report penalty
    if missing_data_report is not None:
        total_missing = missing_data_report.get("total_missing", 0)

        try:
            total_missing_int = int(total_missing)
            score -= min(total_missing_int * 1.5, 20)
        except (TypeError, ValueError):
            notes.append("Missing-data report did not provide a numeric missing count.")

    # Clamp score to 0–100
    score = max(0.0, min(100.0, score))

    if score >= 85:
        confidence_level = "High"
    elif score >= 65:
        confidence_level = "Moderate"
    elif score >= 40:
        confidence_level = "Low"
    else:
        confidence_level = "Very Low"

    if not notes:
        notes.append("No major confidence warnings detected.")

    return {
        "confidence_score": round(score, 2),
        "confidence_level": confidence_level,
        "notes": notes,
    }


def print_confidence_report(confidence_report: dict[str, Any]) -> None:
    """
    Print a readable confidence report.
    """

    print("\n" + "=" * 70)
    print("Profile Confidence Report")
    print("=" * 70)

    print(f"\nConfidence score: {confidence_report['confidence_score']} / 100")
    print(f"Confidence level: {confidence_report['confidence_level']}")

    print("\nConfidence notes:")
    for note in confidence_report["notes"]:
        print(f"- {note}")