from __future__ import annotations

from asteroid_prospecting.data_sources.jpl_cad import (
    DEFAULT_DATE_MAX,
    DEFAULT_DATE_MIN,
    JPLCADError,
    fetch_jpl_close_approaches,
    select_upcoming_earth_approaches,
    summarize_close_approaches,
)


def main() -> None:
    query = input("Enter asteroid name/designation for JPL CAD search: ").strip()

    if not query:
        print("No asteroid name/designation entered.")
        return

    print(
        f"\nSearching JPL CAD for Earth close approaches to {query} "
        f"from {DEFAULT_DATE_MIN} to {DEFAULT_DATE_MAX}..."
    )

    try:
        records = fetch_jpl_close_approaches(query)

    except (JPLCADError, ValueError) as error:
        print(f"JPL CAD search failed: {error}")
        return

    if not records:
        print("No Earth close approaches found in this date window.")
        return

    upcoming_approaches = select_upcoming_earth_approaches(records, count=5)
    approach_summaries = summarize_close_approaches(upcoming_approaches)

    print(f"\nFound {len(records)} Earth close-approach event(s).")

    print("\nNext Earth close approaches:")
    for index, summary in enumerate(approach_summaries, start=1):
        print(f"\nApproach {index}:")
        print(f"- body: {summary['selected_close_approach_body']}")
        print(f"- date: {summary['selected_close_approach_date']}")
        print(f"- distance AU: {summary['selected_close_approach_distance_au']}")
        print(
            "- relative velocity km/s: "
            f"{summary['selected_close_approach_relative_velocity_km_s']}"
        )

    print("\nRaw selected JPL CAD records:")
    for record in upcoming_approaches:
        print(record)


if __name__ == "__main__":
    main()