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

from asteroid_prospecting.confidence import compute_profile_confidence

from asteroid_prospecting.missing_data import analyze_missing_data
from asteroid_prospecting.normalizer import (
    combine_normalized_records,
    normalize_asterank_record,
    normalize_jpl_cad_summary,
    normalize_jpl_sbdb_summary,
)


DEFAULT_UPCOMING_APPROACH_COUNT = 3


class ProfileBuilderError(RuntimeError):
    """
    Raised when an asteroid profile cannot be built.
    """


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
    Optionally enrich an SBDB-based profile with Asterank reference fields.

    Asterank is not the primary profile source anymore. It is used only for
    additional reference indicators such as delta-v, estimated value,
    estimated profit, external score, and sometimes spectral type.
    """

    enriched_profile = profile.copy()

    try:
        asterank_results = search_asterank_by_name(query, limit=1)


    except (AsterankAPIError, ValueError):
        enriched_profile["enrichment_source"] = None
        enriched_profile["enrichment_status"] = "Asterank enrichment skipped."
        return enriched_profile

    if not asterank_results:
        enriched_profile["enrichment_source"] = None
        enriched_profile["enrichment_status"] = (
            "Asterank enrichment skipped: No matching Asterank result found."
        )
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
    enriched_profile["enrichment_status"] = "Asterank enrichment added."

    return enriched_profile


def build_asteroid_profile(
    query: str,
    upcoming_approach_count: int = DEFAULT_UPCOMING_APPROACH_COUNT,
) -> dict[str, Any]:
    """
    Build a combined asteroid intelligence profile.

    Source hierarchy:
    1. JPL SBDB for primary asteroid profile
    2. Asterank for optional enrichment/reference fields
    3. JPL CAD for Earth close-approach opportunities

    Returns a structured result containing:
    - combined_profile
    - upcoming_approaches
    - selected_best_approach
    - missing_data_report
    - source_status
    """

    cleaned_query = query.strip()

    if not cleaned_query:
        raise ValueError("query cannot be empty")

    if upcoming_approach_count <= 0:
        raise ValueError("upcoming_approach_count must be greater than 0")

    source_status: dict[str, Any] = {
        "query": cleaned_query,
        "sbdb": None,
        "asterank_enrichment": None,
        "jpl_cad": None,
        "jpl_cad_identifier": None,
    }

    try:
        raw_sbdb_profile = fetch_jpl_sbdb_profile(cleaned_query)

    except (JPLSBDBError, ValueError) as error:
        raise ProfileBuilderError(
            f"Could not build profile because JPL SBDB search failed: {error}"
        ) from error

    sbdb_summary = summarize_jpl_sbdb_profile(raw_sbdb_profile)
    normalized_sbdb = normalize_jpl_sbdb_summary(sbdb_summary)

    if not any(
            normalized_sbdb.get(field)
            for field in ["spkid", "object_fullname", "primary_designation"]
    ):
        raise ProfileBuilderError(
            f"No valid asteroid profile found for query: {cleaned_query}"
        )

    source_status["sbdb"] = "JPL SBDB profile loaded."

    enriched_profile = enrich_with_asterank_references(
        profile=normalized_sbdb,
        query=cleaned_query,
    )

    source_status["asterank_enrichment"] = enriched_profile.get(
        "enrichment_status"
    )

    jpl_cad_identifier = choose_jpl_cad_identifier(
        normalized_sbdb_profile=normalized_sbdb,
        original_query=cleaned_query,
    )

    source_status["jpl_cad_identifier"] = jpl_cad_identifier

    try:
        cad_records = fetch_jpl_close_approaches(jpl_cad_identifier)

    except (JPLCADError, ValueError) as error:
        source_status["jpl_cad"] = (
            f"JPL CAD search failed with identifier "
            f"'{jpl_cad_identifier}': {error}"
        )
        cad_records = []

    if not cad_records and cleaned_query != jpl_cad_identifier:
        try:
            cad_records = fetch_jpl_close_approaches(cleaned_query)

        except (JPLCADError, ValueError) as error:
            source_status["jpl_cad"] = (
                f"JPL CAD search also failed with original query "
                f"'{cleaned_query}': {error}"
            )
            cad_records = []

    if not cad_records:
        combined_profile = combine_normalized_records(enriched_profile)

        missing_data_report = analyze_missing_data(
            profile=combined_profile,
            upcoming_approaches=[],
        )

        confidence_result = compute_profile_confidence(
            profile=combined_profile,
            missing_data_report=missing_data_report,
            upcoming_approaches=[],
        )

        return {
            "combined_profile": combined_profile,
            "upcoming_approaches": [],
            "selected_best_approach": None,
            "missing_data_report": missing_data_report,
            "confidence": confidence_result["profile_confidence"],
            "source_status": source_status,
        }

    upcoming_records = select_upcoming_earth_approaches(
        cad_records,
        count=upcoming_approach_count,
    )
    upcoming_approaches = summarize_close_approaches(upcoming_records)

    selected_best_record = select_closest_earth_approach(cad_records)
    selected_best_summary = summarize_close_approach(selected_best_record)
    normalized_cad = normalize_jpl_cad_summary(selected_best_summary)

    combined_profile = combine_normalized_records(
        asteroid_record=enriched_profile,
        close_approach_record=normalized_cad,
    )

    missing_data_report = analyze_missing_data(
        profile=combined_profile,
        upcoming_approaches=upcoming_approaches,
    )

    confidence_result = compute_profile_confidence(
        profile=combined_profile,
        missing_data_report=missing_data_report,
        upcoming_approaches=upcoming_approaches,
    )

    source_status["jpl_cad"] = (
        f"JPL CAD loaded {len(cad_records)} close-approach event(s)."
    )

    return {
        "combined_profile": combined_profile,
        "upcoming_approaches": upcoming_approaches,
        "selected_best_approach": normalized_cad,
        "missing_data_report": missing_data_report,
        "confidence": confidence_result["profile_confidence"],
        "source_status": source_status,
    }