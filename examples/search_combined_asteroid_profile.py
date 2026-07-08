from __future__ import annotations

from typing import Any

from asteroid_prospecting.profile_view import build_profile_view
from asteroid_prospecting.confidence import print_confidence_report
from asteroid_prospecting.missing_data import print_missing_data_report
from asteroid_prospecting.normalizer import get_missing_fields
from asteroid_prospecting.profile_builder import (
    ProfileBuilderError,
    build_asteroid_profile,
)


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


def print_source_status(source_status: dict[str, Any]) -> None:
    """
    Print which sources were used to build the profile.
    """

    print("\n" + "=" * 70)
    print("Source Status")
    print("=" * 70)

    for key, value in source_status.items():
        print(f"- {key}: {value}")


def print_upcoming_approaches(approach_summaries: list[dict[str, Any]]) -> None:
    """
    Print upcoming Earth close approaches in a readable format.
    """

    print(f"\nNext {len(approach_summaries)} Earth close approach(es):")

    if not approach_summaries:
        print("- None")
        return

    for index, summary in enumerate(approach_summaries, start=1):
        print(f"\nApproach {index}:")
        print(f"- body: {summary['selected_close_approach_body']}")
        print(f"- date: {summary['selected_close_approach_date']}")
        print(f"- distance AU: {summary['selected_close_approach_distance_au']}")
        print(
            "- relative velocity km/s: "
            f"{summary['selected_close_approach_relative_velocity_km_s']}"
        )


def print_selected_best_approach(selected_best_approach: dict[str, Any] | None) -> None:
    """
    Print the selected/best close approach used for scoring.
    """

    print("\nSelected/best close approach for scoring:")

    if selected_best_approach is None:
        print("- None")
        return

    print(f"- body: {selected_best_approach.get('selected_close_approach_body')}")
    print(f"- date: {selected_best_approach.get('selected_close_approach_date')}")
    print(
        "- distance AU: "
        f"{selected_best_approach.get('selected_close_approach_distance_au')}"
    )
    print(
        "- relative velocity km/s: "
        f"{selected_best_approach.get('selected_close_approach_relative_velocity_km_s')}"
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
    print("- JPL SBDB is used as the primary asteroid profile source.")
    print("- JPL CAD is used for Earth close-approach opportunities.")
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

    print(f"\nBuilding asteroid intelligence profile for: {query}")

    try:
        result = build_asteroid_profile(query)

    except (ProfileBuilderError, ValueError) as error:
        print(f"Profile build failed: {error}")
        return

    print_source_status(result["source_status"])
    print_upcoming_approaches(result["upcoming_approaches"])
    print_selected_best_approach(result["selected_best_approach"])
    print_combined_profile(result["combined_profile"])
    print_missing_data_report(result["missing_data_report"])
    print_confidence_report({"profile_confidence": result["confidence"]})

    profile_view = build_profile_view(result)

    print("\n" + "=" * 70)
    print("Website-Ready Profile View")
    print("=" * 70)

    print("\nTop-level sections:")
    for key in profile_view.keys():
        print(f"- {key}")

    print("\nIdentity section preview:")
    for key, value in profile_view["identity"].items():
        print(f"- {key}: {value}")

    print("\nConfidence section preview:")
    for key, value in profile_view["confidence"].items():
        print(f"- {key}: {value}")


if __name__ == "__main__":
    main()