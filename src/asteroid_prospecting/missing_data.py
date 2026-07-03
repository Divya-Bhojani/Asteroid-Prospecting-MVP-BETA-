from __future__ import annotations

from typing import Any


CRITICAL_FIELDS = {
    "object_fullname": "object/full name",
    "primary_designation": "primary designation",
    "neo": "NEO status",
    "pha": "PHA status",
    "orbit_class": "orbit class",
    "semi_major_axis_au": "semi-major axis",
    "eccentricity": "eccentricity",
    "inclination_deg": "inclination",
    "earth_moid_au": "Earth MOID",
    "absolute_magnitude_h": "absolute magnitude H",
    "selected_close_approach_date": "selected/best close-approach date",
    "selected_close_approach_distance_au": "selected/best close-approach distance",
    "selected_close_approach_relative_velocity_km_s": "selected/best close-approach relative velocity",
}


PHYSICAL_RESOURCE_FIELDS = {
    "estimated_diameter_km": "estimated diameter",
    "albedo": "albedo",
    "selected_spectral_type": "spectral type",
}


ACCESSIBILITY_FIELDS = {
    "delta_v_reference": "delta-v reference",
    "earth_moid_au": "Earth MOID",
    "inclination_deg": "inclination",
    "eccentricity": "eccentricity",
    "semi_major_axis_au": "semi-major axis",
}


DATA_QUALITY_FIELDS = {
    "condition_code": "condition code",
    "data_arc_span_days": "data arc span",
    "observations_used_total": "number of observations",
}


ECONOMIC_REFERENCE_FIELDS = {
    "economic_value_reference": "economic value reference",
    "economic_profit_reference": "economic profit reference",
    "external_asterank_score": "external Asterank score reference",
}


def _is_missing(value: Any) -> bool:
    """
    Return True if a profile value should be treated as missing.
    """

    return value is None or value == ""


def _field_status(
    profile: dict[str, Any],
    field_map: dict[str, str],
) -> dict[str, list[str]]:
    """
    Check which fields in a group are available or missing.
    """

    available = []
    missing = []

    for field, label in field_map.items():
        value = profile.get(field)

        if _is_missing(value):
            missing.append(label)
        else:
            available.append(label)

    return {
        "available": available,
        "missing": missing,
    }


def _detect_weak_fields(profile: dict[str, Any]) -> list[str]:
    """
    Detect fields that exist but may still be weak or uncertain.

    These are not necessarily missing. They are caution flags.
    """

    weak_fields = []

    condition_code = profile.get("condition_code")
    data_arc_span_days = profile.get("data_arc_span_days")
    observations_used_total = profile.get("observations_used_total")
    spectral_type = profile.get("selected_spectral_type")
    albedo = profile.get("albedo")
    diameter = profile.get("estimated_diameter_km")

    try:
        if condition_code is not None and float(condition_code) >= 5:
            weak_fields.append("orbit condition code is high")
    except (TypeError, ValueError):
        weak_fields.append("orbit condition code is not numeric")

    try:
        if data_arc_span_days is not None and float(data_arc_span_days) < 365:
            weak_fields.append("data arc is shorter than one year")
    except (TypeError, ValueError):
        weak_fields.append("data arc is not numeric")

    try:
        if observations_used_total is not None and int(observations_used_total) < 50:
            weak_fields.append("low number of observations")
    except (TypeError, ValueError):
        weak_fields.append("observation count is not numeric")

    if _is_missing(spectral_type):
        weak_fields.append("composition confidence is weak because spectral type is missing")

    if _is_missing(albedo):
        weak_fields.append("physical characterization is weaker because albedo is missing")

    if _is_missing(diameter):
        weak_fields.append("size/resource confidence is weaker because diameter is missing")

    return weak_fields


def analyze_missing_data(
    profile: dict[str, Any],
    upcoming_approaches: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """
    Analyze available, missing, and weak data in a normalized asteroid profile.

    This function works on the combined normalized profile structure, not raw
    Asterank or raw JPL CAD field names.
    """

    critical_status = _field_status(profile, CRITICAL_FIELDS)
    physical_resource_status = _field_status(profile, PHYSICAL_RESOURCE_FIELDS)
    accessibility_status = _field_status(profile, ACCESSIBILITY_FIELDS)
    data_quality_status = _field_status(profile, DATA_QUALITY_FIELDS)
    economic_reference_status = _field_status(profile, ECONOMIC_REFERENCE_FIELDS)

    weak_fields = _detect_weak_fields(profile)

    upcoming_count = len(upcoming_approaches) if upcoming_approaches is not None else 0

    if upcoming_count == 0:
        weak_fields.append("no upcoming close approaches available in profile output")

    total_checked = (
        len(CRITICAL_FIELDS)
        + len(PHYSICAL_RESOURCE_FIELDS)
        + len(ACCESSIBILITY_FIELDS)
        + len(DATA_QUALITY_FIELDS)
        + len(ECONOMIC_REFERENCE_FIELDS)
    )

    total_missing = (
        len(critical_status["missing"])
        + len(physical_resource_status["missing"])
        + len(accessibility_status["missing"])
        + len(data_quality_status["missing"])
        + len(economic_reference_status["missing"])
    )

    total_available = total_checked - total_missing

    if total_missing == 0 and not weak_fields:
        summary = "Most key fields are available, with no major missing-data flags."
    elif total_missing <= 3:
        summary = "Most key fields are available, but a few fields need caution."
    elif total_missing <= 8:
        summary = "Profile is usable, but several important fields are missing."
    else:
        summary = "Profile has significant missing data and should be treated cautiously."

    return {
        "summary": summary,
        "total_checked": total_checked,
        "total_available": total_available,
        "total_missing": total_missing,
        "upcoming_approach_count": upcoming_count,
        "critical": critical_status,
        "physical_resource": physical_resource_status,
        "accessibility": accessibility_status,
        "data_quality": data_quality_status,
        "economic_reference": economic_reference_status,
        "weak_fields": weak_fields,
    }


def print_missing_data_report(missing_data_report: dict[str, Any]) -> None:
    """
    Print a readable missing-data report.
    """

    print("\n" + "=" * 70)
    print("Missing / Weak Data Report")
    print("=" * 70)

    print(f"\nSummary: {missing_data_report['summary']}")

    print("\nField coverage:")
    print(f"- total checked: {missing_data_report['total_checked']}")
    print(f"- available: {missing_data_report['total_available']}")
    print(f"- missing: {missing_data_report['total_missing']}")
    print(f"- upcoming approaches shown: {missing_data_report['upcoming_approach_count']}")

    print("\nMissing critical fields:")
    critical_missing = missing_data_report["critical"]["missing"]
    if critical_missing:
        for field in critical_missing:
            print(f"- {field}")
    else:
        print("- None")

    print("\nMissing physical/resource fields:")
    physical_missing = missing_data_report["physical_resource"]["missing"]
    if physical_missing:
        for field in physical_missing:
            print(f"- {field}")
    else:
        print("- None")

    print("\nMissing data-quality fields:")
    data_quality_missing = missing_data_report["data_quality"]["missing"]
    if data_quality_missing:
        for field in data_quality_missing:
            print(f"- {field}")
    else:
        print("- None")

    print("\nMissing economic-reference fields:")
    economic_missing = missing_data_report["economic_reference"]["missing"]
    if economic_missing:
        for field in economic_missing:
            print(f"- {field}")
    else:
        print("- None")

    print("\nWeak / caution flags:")
    weak_fields = missing_data_report["weak_fields"]
    if weak_fields:
        for field in weak_fields:
            print(f"- {field}")
    else:
        print("- None")