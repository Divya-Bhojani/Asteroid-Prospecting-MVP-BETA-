from __future__ import annotations

from typing import Any

from asteroid_prospecting.data_sources.asterank import (
    AsterankAPIError,
    search_asterank_by_name,
)

from asteroid_prospecting.normalizer import get_missing_fields, normalize_asterank_record

KEY_FIELDS = {
    "full_name": "full name",
    "a": "semi-major axis AU",
    "e": "eccentricity",
    "i": "inclination deg",
    "moid": "MOID AU",
    "H": "absolute magnitude H",
    "diameter": "diameter km",
    "albedo": "albedo",
    "spec": "spectral type",
    "dv": "delta-v reference",
    "class": "orbit class",
    "neo": "NEO status",
    "pha": "PHA status",
    "condition_code": "condition code",
    "data_arc": "data arc days",
    "n_obs_used": "number of observations",
    "price": "estimated resource value reference",
    "profit": "estimated profit reference",
    "score": "Asterank score reference",
}

NORMALIZED_FIELDS_TO_CHECK = [
    "object_fullname",
    "semi_major_axis_au",
    "eccentricity",
    "inclination_deg",
    "earth_moid_au",
    "absolute_magnitude_h",
    "estimated_diameter_km",
    "albedo",
    "selected_spectral_type",
    "delta_v_reference",
    "economic_value_reference",
    "economic_profit_reference",
    "external_asterank_score",
    "orbit_class",
    "neo",
    "pha",
    "condition_code",
    "data_arc_span_days",
    "observations_used_total",
]


def is_missing(value: Any) -> bool:
    """
    Return True if a field is missing or empty.
    """

    return value is None or value == ""


def print_result(result: dict[str, Any], index: int) -> None:
    """
    Print one Asterank result in a readable way.
    """

    title = result.get("full_name") or result.get("name") or "Unnamed asteroid"

    print("\n" + "=" * 70)
    print(f"Result {index}: {title}")
    print("=" * 70)

    available_fields = []
    missing_fields = []

    for raw_field, label in KEY_FIELDS.items():
        value = result.get(raw_field)

        if is_missing(value):
            missing_fields.append(label)
        else:
            available_fields.append((label, value))

    print("\nAvailable fields:")
    if available_fields:
        for label, value in available_fields:
            print(f"- {label}: {value}")
    else:
        print("- None")

    print("\nMissing/empty fields:")
    if missing_fields:
        for label in missing_fields:
            print(f"- {label}")
    else:
        print("- None")

    print("\nInterpretation note:")
    print(
        "- Estimated resource value/profit fields are retained as economic "
        "reference indicators, but they are not confirmed mineable value."
    )

    normalized = normalize_asterank_record(result)
    missing_normalized_fields = get_missing_fields(
        normalized,
        NORMALIZED_FIELDS_TO_CHECK,
    )

    print("\nNormalized MVP fields:")
    for field in NORMALIZED_FIELDS_TO_CHECK:
        print(f"- {field}: {normalized.get(field)}")

    print("\nMissing normalized MVP fields:")
    if missing_normalized_fields:
        for field in missing_normalized_fields:
            print(f"- {field}")
    else:
        print("- None")


def main() -> None:
    query = input("Enter asteroid name/designation to search: ").strip()

    if not query:
        print("No search query entered. Please enter an asteroid name or designation.")
        return

    limit_text = input("Maximum number of results to return [default 5]: ").strip()

    if limit_text:
        try:
            limit = int(limit_text)
        except ValueError:
            print("Invalid limit. Using default limit = 5.")
            limit = 5
    else:
        limit = 5

    print(f"\nSearching Asterank for: {query}")

    try:
        results = search_asterank_by_name(query, limit=limit)

    except (AsterankAPIError, ValueError) as error:
        print(f"Search failed: {error}")
        return

    if not results:
        print("No Asterank results found.")
        return

    result_word = "result" if len(results) == 1 else "results"
    print(f"\nFound {len(results)} {result_word}.")

    for index, result in enumerate(results, start=1):
        print_result(result, index)


if __name__ == "__main__":
    main()