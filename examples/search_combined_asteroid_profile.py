from __future__ import annotations

from typing import Any

from asteroid_prospecting.data_sources.asterank import (
    AsterankAPIError,
    search_asterank_by_name,
)
from asteroid_prospecting.data_sources.jpl_cad import (
    JPLCADError,
    fetch_jpl_close_approaches,
    select_closest_earth_approach,
    select_upcoming_earth_approaches,
    summarize_close_approach,
    summarize_close_approaches,
)
from asteroid_prospecting.data_sources.jpl_sbdb import (
    JPLSBDBError,
    fetch_jpl_sbdb_profile,
    summarize_jpl_sbdb_profile,
)
from asteroid_prospecting.missing_data import (
    analyze_missing_data,
    print_missing_data_report,
)
from asteroid_prospecting.normalizer import (
    combine_normalized_records,
    get_missing_fields,
    normalize_asterank_record,
    normalize_jpl_cad_summary,
    normalize_jpl_sbdb_summary,
)


UPCOMING_APPROACH_COUNT = 3


PROFILE_FIELDS_TO_PRINT = [
    "spkid",
    "object_fullname",
    "primary_designation",
    "name",
    "neo",
    "pha",
    "orbit_class",
    "orbit_id",
    "semi_major_axis_au",
    "eccentricity",
    "inclination_deg",
    "perihelion_au",
    "aphelion_au",
    "orbital_period_days",
    "earth_moid_au",
    "absolute_magnitude_h",
    "estimated_diameter_km",
    "albedo",
    "rotation_period_hours",
    "selected_spectral_type",
    "taxonomy_system",
    "delta_v_reference",
    "economic_value_reference",
    "economic_profit_reference",
    "external_asterank_score",
    "condition_code",
    "data_arc_span_days",
    "observations_used_total",
    "orbit_solution_date",
    "selected_close_approach_body",
    "selected_close_approach_date",
    "selected_close_approach_distance_au",
    "selected_close_approach_relative_velocity_km_s",
    "source",
    "enrichment_source",
    "close_approach_source",
]


def choose_jpl_cad_identifier(
    normalized_sbdb_profile: dict[str, Any],
    original_query: str,
) -> str:
    """
    Choose the best identifier to send to JPL CAD.

    JPL CAD usually works well with numbered designations like "101955"
    or provisional designations like "1991 VG".
    """

    primary_designation = normalized_sbdb_profile.get("primary_designation")
    if primary_designation:
        return str(primary_designation)

    name = normalized_sbdb_profile.get("name")
    if name:
        return str(name)

    object_fullname = normalized_sbdb_profile.get("object_fullname")
    if object_fullname:
        return str(object_fullname)

    return original_query


def enrich_with_asterank_references(
    profile: dict[str, Any],
    query: str,
) -> dict[str, Any]:
    """
    Optionally enrich the SBDB-based profile with Asterank reference fields.

    Asterank is not the primary profile source anymore. It is used only for
    additional reference indicators such as delta-v, value, profit, score,
    and sometimes spectral type.
    """

    enriched_profile = profile.copy()

    try:
        asterank_results = search_asterank_by_name(query, limit=1)

    except (AsterankAPIError, ValueError) as error:
        print(f"\nAsterank enrichment skipped: {error}")
        enriched_profile["enrichment_source"] = None
        return enriched_profile

    if not asterank_results:
        print("\nAsterank enrichment skipped: no matching Asterank result found.")
        enriched_profile["enrichment_source"] = None
        return enriched_profile

    normalized_asterank = normalize_asterank_record(asterank_results[0])

    enrichment_fields = [
        "delta_v_reference",
        "economic_value_reference",
        "economic_profit_reference",
        "external_asterank_score",
    ]

    for field in enrichment_fields:
        enriched_profile[field] = normalized_asterank.get(field)

    # Use Asterank spectral type only if SBDB profile does not already have one.
    if not enriched_profile.get("selected_spectral_type"):
        enriched_profile["selected_spectral_type"] = normalized_asterank.get(
            "selected_spectral_type"
        )
        enriched_profile["taxonomy_system"] = normalized_asterank.get(
            "taxonomy_system"
        )

    enriched_profile["enrichment_source"] = "Asterank API"

    print("\nAsterank enrichment added:")
    for field in enrichment_fields:
        print(f"- {field}: {enriched_profile.get(field)}")

    print(
        "- Note: Asterank economic fields are reference indicators, "
        "not confirmed mineable value or validated profit."
    )

    return enriched_profile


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
    print("Combined Asteroid Intelligence Profile")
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
        "- JPL SBDB is used as the primary asteroid profile source."
    )
    print(
        "- JPL CAD is used for Earth close-approach opportunities."
    )
    print(
        "- Asterank is used only as optional enrichment for reference indicators "
        "such as delta-v, estimated value, estimated profit, and external score."
    )
    print(
        "- Economic value/profit fields are not confirmed mineable value or "
        "validated mission profit."
    )


def main() -> None:
    query = input("Enter asteroid name/designation to search: ").strip()

    if not query:
        print("No asteroid name/designation entered.")
        return

    print(f"\nSearching JPL SBDB for: {query}")

    try:
        raw_sbdb_profile = fetch_jpl_sbdb_profile(query)

    except (JPLSBDBError, ValueError) as error:
        print(f"JPL SBDB search failed: {error}")
        return

    sbdb_summary = summarize_jpl_sbdb_profile(raw_sbdb_profile)
    normalized_sbdb = normalize_jpl_sbdb_summary(sbdb_summary)

    print("\nJPL SBDB result selected:")
    print(f"- spkid: {normalized_sbdb.get('spkid')}")
    print(f"- object_fullname: {normalized_sbdb.get('object_fullname')}")
    print(f"- primary_designation: {normalized_sbdb.get('primary_designation')}")
    print(f"- name: {normalized_sbdb.get('name')}")

    enriched_profile = enrich_with_asterank_references(
        profile=normalized_sbdb,
        query=query,
    )

    jpl_cad_identifier = choose_jpl_cad_identifier(
        normalized_sbdb_profile=normalized_sbdb,
        original_query=query,
    )

    print(f"\nUsing JPL CAD identifier: {jpl_cad_identifier}")
    print("Searching JPL CAD for upcoming Earth close approaches...")

    try:
        cad_records = fetch_jpl_close_approaches(jpl_cad_identifier)

    except (JPLCADError, ValueError) as error:
        print(f"JPL CAD search failed with identifier '{jpl_cad_identifier}': {error}")
        cad_records = []

    if not cad_records and query != jpl_cad_identifier:
        print(
            f"No JPL CAD records found with '{jpl_cad_identifier}'. "
            f"Retrying with original query '{query}'..."
        )

        try:
            cad_records = fetch_jpl_close_approaches(query)

        except (JPLCADError, ValueError) as error:
            print(f"JPL CAD search also failed with original query '{query}': {error}")
            cad_records = []

    if not cad_records:
        print("No JPL CAD Earth close approaches found in the selected date window.")

        combined_profile = combine_normalized_records(enriched_profile)
        print_combined_profile(combined_profile)

        missing_data_report = analyze_missing_data(
            profile=combined_profile,
            upcoming_approaches=[],
        )
        print_missing_data_report(missing_data_report)

        return

    upcoming_approaches = select_upcoming_earth_approaches(
        cad_records,
        count=UPCOMING_APPROACH_COUNT,
    )
    approach_summaries = summarize_close_approaches(upcoming_approaches)

    selected_best_approach = select_closest_earth_approach(cad_records)
    selected_best_summary = summarize_close_approach(selected_best_approach)
    normalized_cad = normalize_jpl_cad_summary(selected_best_summary)

    combined_profile = combine_normalized_records(
        asteroid_record=enriched_profile,
        close_approach_record=normalized_cad,
    )

    print(f"\nFound {len(cad_records)} JPL CAD close-approach event(s).")
    print_upcoming_approaches(approach_summaries)

    print("\nSelected/best close approach for scoring:")
    print(f"- body: {normalized_cad.get('selected_close_approach_body')}")
    print(f"- date: {normalized_cad.get('selected_close_approach_date')}")
    print(f"- distance AU: {normalized_cad.get('selected_close_approach_distance_au')}")
    print(
        "- relative velocity km/s: "
        f"{normalized_cad.get('selected_close_approach_relative_velocity_km_s')}"
    )

    print_combined_profile(combined_profile)

    missing_data_report = analyze_missing_data(
        profile=combined_profile,
        upcoming_approaches=approach_summaries,
    )
    print_missing_data_report(missing_data_report)


if __name__ == "__main__":
    main()