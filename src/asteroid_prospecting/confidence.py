from __future__ import annotations

from typing import Any


def _has_value(value: Any) -> bool:
    """
    Return True if a field has usable data.
    """

    return value is not None and value != ""


def _add_field_group_score(
    profile: dict[str, Any],
    fields: list[str],
    points_per_field: float,
    reasons: list[str],
    available_reason: str,
    missing_reason_prefix: str,
) -> float:
    """
    Score a group of fields based on field availability.
    """

    score = 0.0
    missing_fields = []

    for field in fields:
        if _has_value(profile.get(field)):
            score += points_per_field
        else:
            missing_fields.append(field)

    if not missing_fields:
        reasons.append(available_reason)
    else:
        for field in missing_fields:
            reasons.append(f"{missing_reason_prefix}: {field}")

    return score


def compute_profile_confidence(
    profile: dict[str, Any],
    missing_data_report: dict[str, Any] | None = None,
    upcoming_approaches: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """
    Compute a structured profile confidence result.

    This measures how complete and reliable the asteroid profile is.
    It does not measure mission value, mining value, or target priority.

    The returned object is designed to be usable by:
    - terminal examples
    - future Streamlit app
    - markdown reports
    """

    score = 0.0
    reasons: list[str] = []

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

    reference_fields = [
        "delta_v_reference",
        "economic_value_reference",
        "economic_profit_reference",
        "external_asterank_score",
    ]

    # Base field availability score.
    # Maximum before bonuses/penalties = 100.
    score += _add_field_group_score(
        profile=profile,
        fields=identity_fields,
        points_per_field=4.0,
        reasons=reasons,
        available_reason="Core identity data available.",
        missing_reason_prefix="Missing identity field",
    )

    score += _add_field_group_score(
        profile=profile,
        fields=orbit_fields,
        points_per_field=5.0,
        reasons=reasons,
        available_reason="Core orbital data available from JPL SBDB.",
        missing_reason_prefix="Missing orbital field",
    )

    score += _add_field_group_score(
        profile=profile,
        fields=physical_fields,
        points_per_field=4.0,
        reasons=reasons,
        available_reason="Physical characterization fields mostly available.",
        missing_reason_prefix="Missing physical field",
    )

    score += _add_field_group_score(
        profile=profile,
        fields=close_approach_fields,
        points_per_field=5.0,
        reasons=reasons,
        available_reason="Selected close-approach data available from JPL CAD.",
        missing_reason_prefix="Missing selected close-approach field",
    )

    score += _add_field_group_score(
        profile=profile,
        fields=data_quality_fields,
        points_per_field=3.0,
        reasons=reasons,
        available_reason="Orbit/data-quality fields available.",
        missing_reason_prefix="Missing data-quality field",
    )

    score += _add_field_group_score(
        profile=profile,
        fields=reference_fields,
        points_per_field=1.5,
        reasons=reasons,
        available_reason="Optional Asterank reference indicators available.",
        missing_reason_prefix="Missing optional reference field",
    )

    # Upcoming approach availability.
    upcoming_count = len(upcoming_approaches) if upcoming_approaches is not None else 0

    if upcoming_count > 0:
        score += 3
        reasons.append(f"{upcoming_count} upcoming close approach(es) available.")
    else:
        score -= 5
        reasons.append("No upcoming close approaches available in profile output.")

    # Data-quality adjustments.
    condition_code = profile.get("condition_code")
    data_arc_span_days = profile.get("data_arc_span_days")
    observations_used_total = profile.get("observations_used_total")

    try:
        if condition_code is not None:
            condition_code_float = float(condition_code)

            if condition_code_float <= 1:
                score += 4
                reasons.append("Strong orbit solution: low condition code.")
            elif condition_code_float >= 5:
                score -= 8
                reasons.append("Weak orbit solution: high condition code.")
    except (TypeError, ValueError):
        score -= 3
        reasons.append("Condition code is present but not numeric.")

    try:
        if data_arc_span_days is not None:
            data_arc_float = float(data_arc_span_days)

            if data_arc_float >= 3650:
                score += 4
                reasons.append("Strong observation history: data arc longer than 10 years.")
            elif data_arc_float < 365:
                score -= 6
                reasons.append("Weak observation history: data arc shorter than one year.")
    except (TypeError, ValueError):
        score -= 3
        reasons.append("Data arc is present but not numeric.")

    try:
        if observations_used_total is not None:
            observations_int = int(observations_used_total)

            if observations_int >= 100:
                score += 4
                reasons.append("Strong observation count.")
            elif observations_int < 50:
                score -= 6
                reasons.append("Weak observation count: fewer than 50 observations.")
    except (TypeError, ValueError):
        score -= 3
        reasons.append("Observation count is present but not numeric.")

    # Missing-data penalty.
    if missing_data_report is not None:
        total_missing = missing_data_report.get("total_missing", 0)

        try:
            total_missing_int = int(total_missing)
            if total_missing_int > 0:
                score -= min(total_missing_int * 1.25, 20)
                reasons.append(f"{total_missing_int} checked field(s) are missing.")
        except (TypeError, ValueError):
            reasons.append("Missing-data report did not provide a numeric missing count.")

    # Clamp score.
    score = max(0.0, min(100.0, score))
    rounded_score = round(score, 1)

    if rounded_score >= 85:
        level = "High"
    elif rounded_score >= 65:
        level = "Medium"
    elif rounded_score >= 40:
        level = "Low"
    else:
        level = "Very Low"

    return {
        "profile_confidence": {
            "score": rounded_score,
            "level": level,
            "reasons": reasons,
        }
    }


def print_confidence_report(confidence_result: dict[str, Any]) -> None:
    """
    Print a readable confidence report.
    """

    profile_confidence = confidence_result["profile_confidence"]

    print("\n" + "=" * 70)
    print("Profile Confidence Report")
    print("=" * 70)

    print(f"\nConfidence score: {profile_confidence['score']} / 100")
    print(f"Confidence level: {profile_confidence['level']}")

    print("\nConfidence reasons:")
    for reason in profile_confidence["reasons"]:
        print(f"- {reason}")