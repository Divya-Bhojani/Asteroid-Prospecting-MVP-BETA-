from __future__ import annotations

from asteroid_prospecting.data_sources.jpl_sbdb import (
    JPLSBDBError,
    fetch_jpl_sbdb_profile,
    summarize_jpl_sbdb_profile,
)

from asteroid_prospecting.normalizer import get_missing_fields, normalize_jpl_sbdb_summary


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
    "spectral_type_smassii",
    "spectral_type_tholen",
    "source",
    "earth_moid_au"
]

NORMALIZED_FIELDS_TO_PRINT = [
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
    "selected_spectral_type",
    "taxonomy_system",
    "composition_reference",
    "possible_minerals_reference",
    "composition_note",
    "delta_v_reference",
    "economic_value_reference",
    "economic_profit_reference",
    "external_asterank_score",
    "source",
    "earth_moid_au"
]

def print_summary(summary: dict[str, object]) -> None:
    """
    Print the useful JPL SBDB fields in a readable way.
    """

    print("\n" + "=" * 70)
    print("Extracted JPL SBDB Fields")
    print("=" * 70)

    for field in SUMMARY_FIELDS_TO_PRINT:
        print(f"- {field}: {summary.get(field)}")


def print_normalized_profile(normalized_profile: dict[str, object]) -> None:
    """
    Print the normalized JPL SBDB profile using internal MVP field names.
    """

    print("\n" + "=" * 70)
    print("Normalized JPL SBDB Profile")
    print("=" * 70)

    for field in NORMALIZED_FIELDS_TO_PRINT:
        print(f"- {field}: {normalized_profile.get(field)}")

    missing_fields = get_missing_fields(
        normalized_profile,
        NORMALIZED_FIELDS_TO_PRINT,
    )

    print("\nMissing normalized fields:")
    if missing_fields:
        for field in missing_fields:
            print(f"- {field}")
    else:
        print("- None")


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
    normalized_profile = normalize_jpl_sbdb_summary(summary)

    print_summary(summary)
    print_normalized_profile(normalized_profile)
    print_raw_top_level_keys(raw_profile)


if __name__ == "__main__":
    main()