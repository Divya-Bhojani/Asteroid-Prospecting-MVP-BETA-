from __future__ import annotations

import re
from typing import Any

from asteroid_prospecting.data_sources.asterank import (
    AsterankAPIError,
    search_asterank_by_name,
)
from asteroid_prospecting.data_sources.jpl_cad import (
    JPLCADError,
    fetch_jpl_close_approaches,
    select_upcoming_earth_approaches,
    summarize_close_approaches,
)
from asteroid_prospecting.normalizer import (
    combine_normalized_records,
    get_missing_fields,
    normalize_asterank_record,
    normalize_jpl_cad_summary,
)
from asteroid_prospecting.missing_data import (
    analyze_missing_data,
    print_missing_data_report,
)


UPCOMING_APPROACH_COUNT = 3


PROFILE_FIELDS_TO_PRINT = [
    "object_fullname",
    "primary_designation",
    "name",
    "neo",
    "pha",
    "orbit_class",
    "semi_major_axis_au",
    "eccentricity",
    "inclination_deg",
    "earth_moid_au",
    "absolute_magnitude_h",
    "estimated_diameter_km",
    "albedo",
    "selected_spectral_type",
    "taxonomy_system",
    "delta_v_reference",
    "economic_value_reference",
    "economic_profit_reference",
    "external_asterank_score",
    "condition_code",
    "data_arc_span_days",
    "observations_used_total",
    "selected_close_approach_body",
    "selected_close_approach_date",
    "selected_close_approach_distance_au",
    "selected_close_approach_relative_velocity_km_s",
]


def extract_numbered_designation(full_name: str | None) -> str | None:
    """
    Extract the numbered asteroid designation from a full name.

    Example:
        "101955 Bennu (1999 RQ36)" -> "101955"
        "99942 Apophis (2004 MN4)" -> "99942"

    JPL CAD often works better with the asteroid number than with the name.
    """

    if not full_name:
        return None

    match = re.match(r"^\s*(\d+)", full_name)

    if match:
        return match.group(1)

    return None


def choose_best_jpl_identifier(normalized_asterank: dict[str, Any]) -> str | None:
    """
    Choose the best identifier to send to JPL CAD.

    Priority:
    1. Number at the start of object_fullname
    2. primary_designation
    3. name
    """

    numbered_designation = extract_numbered_designation(
        normalized_asterank.get("object_fullname")
    )

    if numbered_designation:
        return numbered_designation

    primary_designation = normalized_asterank.get("primary_designation")
    if primary_designation:
        return str(primary_designation)

    name = normalized_asterank.get("name")
    if name:
        return str(name)

    return None


def print_upcoming_approaches(approach_summaries: list[dict[str, Any]]) -> None:
    """
    Print upcoming Earth close approaches in a readable format.
    """

    print(f"\nNext {len(approach_summaries)} Earth close approach(es):")

    for index, summary in enumerate(approach_summaries, start=1):
        print(f"\nApproach {index}:")
        print(f"- body: {summary['selected_close_approach_body']}")
        print(f"- date: {summary['selected_close_approach_date']}")
        print(f"- distance AU: {summary['selected_close_approach_distance_au']}")
        print(
            "- relative velocity km/s: "
            f"{summary['selected_close_approach_relative_velocity_km_s']}"
        )


def print_combined_profile(profile: dict[str, Any]) -> None:
    """
    Print the combined normalized asteroid profile.
    """

    print("\n" + "=" * 70)
    print("Combined Normalized Asteroid Profile")
    print("=" * 70)

    for field in PROFILE_FIELDS_TO_PRINT:
        print(f"- {field}: {profile.get(field)}")

    missing_fields = get_missing_fields(profile, PROFILE_FIELDS_TO_PRINT)

    print("\nMissing normalized fields:")
    if missing_fields:
        for field in missing_fields:
            print(f"- {field}")
    else:
        print("- None")

    print("\nInterpretation note:")
    print(
        "- Economic value/profit fields are retained as future resource-intelligence "
        "reference indicators. They are not confirmed mineable value."
    )
    print(
        "- Delta-v and close-approach fields are reference indicators, not a full "
        "mission design or trajectory solution."
    )


def main() -> None:
    query = input("Enter asteroid name/designation to search: ").strip()

    if not query:
        print("No asteroid name/designation entered.")
        return

    print(f"\nSearching Asterank for: {query}")

    try:
        asterank_results = search_asterank_by_name(query, limit=1)

    except (AsterankAPIError, ValueError) as error:
        print(f"Asterank search failed: {error}")
        return

    if not asterank_results:
        print("No Asterank result found.")
        return

    raw_asterank_record = asterank_results[0]
    normalized_asterank = normalize_asterank_record(raw_asterank_record)

    print("\nAsterank result selected:")
    print(f"- object_fullname: {normalized_asterank.get('object_fullname')}")
    print(f"- name: {normalized_asterank.get('name')}")
    print(f"- primary_designation: {normalized_asterank.get('primary_designation')}")

    jpl_identifier = choose_best_jpl_identifier(normalized_asterank)

    if not jpl_identifier:
        print("\nCould not determine a JPL CAD identifier from the Asterank result.")
        combined_profile = combine_normalized_records(normalized_asterank)
        print_combined_profile(combined_profile)
        return

    print(f"\nUsing JPL CAD identifier: {jpl_identifier}")
    print("Searching JPL CAD for upcoming Earth close approaches...")

    try:
        cad_records = fetch_jpl_close_approaches(jpl_identifier)

    except (JPLCADError, ValueError) as error:
        print(f"JPL CAD search failed with identifier '{jpl_identifier}': {error}")
        cad_records = []

    # Some provisional/un-numbered asteroids work better in JPL CAD with the
    # original user query than with the identifier extracted from Asterank.
    if not cad_records and query != jpl_identifier:
        print(
            f"No JPL CAD records found with '{jpl_identifier}'. "
            f"Retrying with original query '{query}'..."
        )

        try:
            cad_records = fetch_jpl_close_approaches(query)

        except (JPLCADError, ValueError) as error:
            print(f"JPL CAD search also failed with original query '{query}': {error}")
            cad_records = []

    if not cad_records:
        print("No JPL CAD Earth close approaches found in the selected date window.")
        combined_profile = combine_normalized_records(normalized_asterank)
        print_combined_profile(combined_profile)
        return

    upcoming_approaches = select_upcoming_earth_approaches(
        cad_records,
        count=UPCOMING_APPROACH_COUNT,
    )
    approach_summaries = summarize_close_approaches(upcoming_approaches)

    print(f"\nFound {len(cad_records)} JPL CAD close-approach event(s).")
    print_upcoming_approaches(approach_summaries)

    # For the combined normalized profile, use the first upcoming approach
    # as the selected close-approach opportunity.
    selected_approach_summary = approach_summaries[0] if approach_summaries else None
    normalized_cad = normalize_jpl_cad_summary(selected_approach_summary)

    combined_profile = combine_normalized_records(
        asteroid_record=normalized_asterank,
        close_approach_record=normalized_cad,
    )

    print_combined_profile(combined_profile)

    missing_data_report = analyze_missing_data(
        profile=combined_profile,
        upcoming_approaches=approach_summaries,
    )
    print_missing_data_report(missing_data_report)

if __name__ == "__main__":
    main()