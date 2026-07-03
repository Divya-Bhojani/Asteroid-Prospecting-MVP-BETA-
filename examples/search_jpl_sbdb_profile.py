from __future__ import annotations

from asteroid_prospecting.data_sources.jpl_sbdb import (
    JPLSBDBError,
    fetch_jpl_sbdb_profile,
    summarize_jpl_sbdb_profile,
)


SUMMARY_FIELDS_TO_PRINT = [
    "spkid",
    "object_fullname",
    "primary_designation",
    "name",
    "neo",
    "pha",
    "orbit_class",
    "orbit_id",
    "condition_code",
    "data_arc_span_days",
    "observations_used_total",
    "orbit_solution_date",
    "semi_major_axis_au",
    "eccentricity",
    "inclination_deg",
    "perihelion_au",
    "aphelion_au",
    "orbital_period_days",
    "absolute_magnitude_h",
    "estimated_diameter_km",
    "albedo",
    "rotation_period_hours",
    "source",
]


def print_summary(summary: dict[str, object]) -> None:
    """
    Print the useful JPL SBDB fields in a readable way.
    """

    print("\n" + "=" * 70)
    print("JPL SBDB Profile Summary")
    print("=" * 70)

    for field in SUMMARY_FIELDS_TO_PRINT:
        print(f"- {field}: {summary.get(field)}")


def print_raw_top_level_keys(raw_profile: dict[str, object]) -> None:
    """
    Print the top-level keys returned by JPL SBDB.

    This helps us understand the structure of the API response.
    """

    print("\nTop-level SBDB response keys:")
    for key in sorted(raw_profile.keys()):
        print(f"- {key}")


def main() -> None:
    query = input("Enter asteroid name/designation for JPL SBDB search: ").strip()

    if not query:
        print("No asteroid name/designation entered.")
        return

    print(f"\nSearching JPL SBDB for: {query}")

    try:
        raw_profile = fetch_jpl_sbdb_profile(query)

    except (JPLSBDBError, ValueError) as error:
        print(f"JPL SBDB search failed: {error}")
        return

    summary = summarize_jpl_sbdb_profile(raw_profile)

    print_summary(summary)
    print_raw_top_level_keys(raw_profile)


if __name__ == "__main__":
    main()