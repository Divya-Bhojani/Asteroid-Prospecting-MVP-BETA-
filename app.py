from __future__ import annotations

from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from asteroid_prospecting.orbit_plot import create_orbit_plot
from asteroid_prospecting.public_api import (
    ProfileBuilderError,
    build_combined_profile,
)


st.set_page_config(
    page_title="NEO Atlas",
    page_icon="☄️",
    layout="wide",
)


DISPLAY_LABELS = {
    # Identity
    "spkid": "SPK ID",
    "object_fullname": "Object",
    "primary_designation": "Designation",
    "name": "Name",
    "neo": "NEO",
    "pha": "PHA",
    "orbit_class": "Orbit Class",

    # Orbit
    "orbit_id": "Orbit ID",
    "semi_major_axis_au": "a (AU)",
    "eccentricity": "e",
    "inclination_deg": "i (deg)",
    "perihelion_au": "q (AU)",
    "aphelion_au": "Q (AU)",
    "earth_moid_au": "Earth MOID (AU)",
    "orbital_period_days": "Period (days)",
    "condition_code": "Condition Code",
    "data_arc_span_days": "Data Arc (days)",
    "observations_used_total": "Observations Used",
    "orbit_solution_date": "Orbit Solution Date",

    # Physical
    "absolute_magnitude_h": "H Magnitude",
    "estimated_diameter_km": "Diameter (km)",
    "albedo": "Albedo",
    "rotation_period_hours": "Rotation Period (hours)",
    "selected_spectral_type": "Spectral Type",
    "taxonomy_system": "Taxonomy Source",
    "composition_reference": "Composition Reference",
    "possible_minerals_reference": "Possible Minerals / Materials",
    "composition_note": "Composition Note",

    # Reference indicators
    "delta_v_reference": "Δv Reference (km/s)",
    "economic_value_reference": "Estimated Value Reference",
    "economic_profit_reference": "Estimated Profit Reference",
    "external_asterank_score": "Asterank Score Reference",

    # Close approach
    "selected_close_approach_body": "Body",
    "selected_close_approach_date": "Date",
    "selected_close_approach_distance_au": "Distance (AU)",
    "selected_close_approach_relative_velocity_km_s": "Relative Velocity (km/s)",
    "close_approach_source": "Close Approach Source",

    # Sources
    "source": "Primary Source",
    "enrichment_source": "Enrichment Source",
    "query": "Query",
    "sbdb": "SBDB",
    "asterank_enrichment": "Asterank Enrichment",
    "jpl_cad": "JPL CAD",
    "jpl_cad_identifier": "JPL CAD Identifier",
}


def inject_custom_css() -> None:
    """
    Add custom styling for the Streamlit demo.
    """

    st.markdown(
        """
        <style>
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1280px;
        }

        .hero-section {
            text-align: center;
            padding: 2rem 1rem 1.5rem 1rem;
        }

        .hero-title {
            font-size: 2.8rem;
            font-weight: 850;
            letter-spacing: -0.04em;
            margin-bottom: 0.5rem;
        }

        .hero-subtitle {
            max-width: 780px;
            margin: 0 auto;
            color: #94A3B8;
            font-size: 1.05rem;
            line-height: 1.6;
        }

        .status-pill {
            display: inline-block;
            padding: 0.35rem 0.75rem;
            border-radius: 999px;
            background: rgba(34, 197, 94, 0.14);
            color: #4ADE80;
            border: 1px solid rgba(34, 197, 94, 0.35);
            font-size: 0.85rem;
            font-weight: 700;
            margin-bottom: 1rem;
        }


        .metric-card {
            background: #111827;
            border: 1px solid #263244;
            border-radius: 1rem;
            padding: 1rem 1.1rem;
            min-height: 120px;
        }

        .metric-card-blue {
            border-top: 3px solid #3B82F6;
        }

        .metric-card-green {
            border-top: 3px solid #22C55E;
        }

        .metric-card-orange {
            border-top: 3px solid #F59E0B;
        }

        .metric-card-purple {
            border-top: 3px solid #8B5CF6;
        }

        .metric-label {
            color: #94A3B8;
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 0.35rem;
        }

        .metric-value {
            color: #F8FAFC;
            font-size: 1.7rem;
            font-weight: 800;
            overflow-wrap: anywhere;
        }

        .section-card {
            background: #111827;
            border: 1px solid #263244;
            border-radius: 1rem;
            padding: 1.25rem;
            margin-bottom: 1rem;
        }

        .warning-box {
            padding: 1rem;
            border-radius: 0.75rem;
            background-color: #2A1F12;
            border: 1px solid #92400E;
            color: #FDE68A;
            margin-top: 1rem;
            margin-bottom: 1rem;
        }

        .small-muted {
            color: #94A3B8;
            font-size: 0.9rem;
        }

        div[data-testid="stTabs"] button {
            font-size: 1rem;
            font-weight: 700;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def format_label(key: str) -> str:
    """
    Convert backend field names into user-friendly display labels.
    """

    return DISPLAY_LABELS.get(key, key.replace("_", " ").title())


def format_value(value: Any) -> str:
    """
    Format missing values cleanly for display.
    """

    if value is None or value == "":
        return "Not available"

    if isinstance(value, list):
        return ", ".join(str(item) for item in value)

    return str(value)


def format_compact_number(value: Any) -> str:
    """
    Format large numbers using K, M, B, T.
    """

    if value is None or value == "":
        return "Not available"

    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)

    abs_number = abs(number)

    if abs_number >= 1_000_000_000_000:
        return f"{number / 1_000_000_000_000:.2f}T"
    if abs_number >= 1_000_000_000:
        return f"{number / 1_000_000_000:.2f}B"
    if abs_number >= 1_000_000:
        return f"{number / 1_000_000:.2f}M"
    if abs_number >= 1_000:
        return f"{number / 1_000:.2f}K"

    return f"{number:.2f}"


def format_money_reference(value: Any) -> str:
    """
    Format economic reference values with a dollar sign and compact units.
    """

    compact_value = format_compact_number(value)

    if compact_value == "Not available":
        return compact_value

    return f"${compact_value}"


def format_display_value(key: str, value: Any) -> str:
    """
    Format values based on the field being displayed.
    """

    if key in {
        "economic_value_reference",
        "economic_profit_reference",
    }:
        return format_money_reference(value)

    if key == "external_asterank_score":
        return format_compact_number(value)

    return format_value(value)


def is_empty_profile(profile_view: dict[str, Any]) -> bool:
    """
    Return True if the generated profile does not contain enough real asteroid data.
    """

    identity = profile_view.get("identity", {})
    orbit = profile_view.get("orbit", {})

    required_identity_fields = [
        "spkid",
        "object_fullname",
        "primary_designation",
    ]

    required_orbit_fields = [
        "orbit_class",
        "semi_major_axis_au",
        "eccentricity",
        "inclination_deg",
    ]

    has_identity = any(
        identity.get(field) not in [None, ""]
        for field in required_identity_fields
    )

    has_orbit = any(
        orbit.get(field) not in [None, ""]
        for field in required_orbit_fields
    )

    return not has_identity and not has_orbit


def display_key_value_section(title: str, data: dict[str, Any]) -> None:
    """
    Display a dictionary as readable key-value rows.
    """

    st.subheader(title)

    if not data:
        st.write("No data available.")
        return

    for key, value in data.items():
        label = format_label(key)
        display_value = format_display_value(key, value)
        st.write(f"**{label}:** {display_value}")


def display_close_approaches(close_approaches: list[dict[str, Any]]) -> None:
    """
    Display upcoming close approaches as a table.
    """

    st.subheader("Upcoming Earth Close Approaches")

    if not close_approaches:
        st.info("No upcoming close approaches available in the selected date window.")
        return

    df = pd.DataFrame(close_approaches)

    rename_map = {
        "selected_close_approach_body": "Body",
        "selected_close_approach_date": "Date",
        "selected_close_approach_distance_au": "Distance (AU)",
        "selected_close_approach_relative_velocity_km_s": "Relative Velocity (km/s)",
    }

    df = df.rename(columns=rename_map)

    st.dataframe(df, use_container_width=True)


def extract_missing_field_groups(missing_data: dict[str, Any]) -> dict[str, list[str]]:
    """
    Extract grouped missing fields from the missing-data report.
    """

    if not missing_data:
        return {}

    grouped_missing = {}

    section_map = {
        "critical": "Critical",
        "physical_resource": "Physical / Resource",
        "accessibility": "Accessibility",
        "data_quality": "Data Quality",
        "economic_reference": "Reference Indicators",
    }

    for key, display_name in section_map.items():
        section = missing_data.get(key, {})
        missing_fields = section.get("missing", [])

        if missing_fields:
            grouped_missing[display_name] = missing_fields

    return grouped_missing


def display_missing_data(missing_data: dict[str, Any]) -> None:
    """
    Display missing and weak data report.
    """

    st.subheader("Data Completeness & Caution Flags")

    if not missing_data:
        st.write("No missing-data report available.")
        return

    summary = missing_data.get("summary")
    if summary:
        st.write(f"**Summary:** {summary}")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Checked Fields", missing_data.get("total_checked", "N/A"))

    with col2:
        st.metric("Available", missing_data.get("total_available", "N/A"))

    with col3:
        st.metric("Missing", missing_data.get("total_missing", "N/A"))

    weak_fields = missing_data.get("weak_fields", [])

    st.write("**Weak / caution flags:**")

    if weak_fields:
        for item in weak_fields:
            st.write(f"- {item}")
    else:
        st.write("- None")


def display_confidence(
    confidence: dict[str, Any],
    missing_data: dict[str, Any],
) -> None:
    """
    Display profile confidence score, reasons, and a separate missing-fields panel.
    """

    st.subheader("Profile Confidence")

    if not confidence:
        st.write("No confidence score available.")
        return

    score = confidence.get("score", "N/A")
    level = confidence.get("level", "N/A")
    reasons = confidence.get("reasons", [])

    filtered_reasons = [
        reason for reason in reasons
        if not str(reason).startswith("Missing ")
    ]

    missing_groups = extract_missing_field_groups(missing_data)

    metric_col1, metric_col2 = st.columns(2)

    with metric_col1:
        st.metric("Confidence Score", f"{score} / 100")

    with metric_col2:
        st.metric("Confidence Level", level)

    reasons_col, missing_col = st.columns([1.3, 1])

    with reasons_col:
        st.write("**Reasons:**")

        if filtered_reasons:
            for reason in filtered_reasons:
                st.write(f"- {reason}")
        else:
            st.write("- No confidence reasons available.")

    with missing_col:
        st.write("**Missing Fields:**")

        if missing_groups:
            for group_name, fields in missing_groups.items():
                st.write(f"**{group_name}**")
                for field in fields:
                    st.write(f"- {field}")
        else:
            st.write("- No missing fields.")


def display_reference_warning() -> None:
    """
    Display scientific/economic caution note.
    """

    st.markdown(
        """
        <div class="warning-box">
            <strong>Reference indicator warning:</strong><br>
            Economic value, profit, score, and delta-v fields are reference indicators only.
            They are not confirmed mineable value, validated profit, or a complete mission design.
        </div>
        """,
        unsafe_allow_html=True,
    )


def display_orbit_plot(profile_view: dict[str, Any]) -> None:
    """
    Display a simplified orbit visualization for the searched asteroid.
    """

    st.subheader("Orbit Visualization")

    fig = create_orbit_plot(profile_view)

    if fig is None:
        st.info(
            "Orbit plot unavailable because semi-major axis or eccentricity is missing."
        )
        return

    st.pyplot(fig, use_container_width=True, clear_figure=True)
    plt.close(fig)

    st.caption(
        "Blue dashed circle: Earth orbit (1 AU). Orange ellipse: asteroid orbit. "
        "Blue dot: Sun. Orange dot: perihelion. Green dot: aphelion. "
        "Simplified 2D visualization, not a full ephemeris or mission trajectory."
    )


def display_sidebar() -> None:
    """
    Display the app sidebar.
    """

    with st.sidebar:
        st.markdown("## ☄️ Asteroid Intel")
        st.markdown("---")
        st.markdown("**Navigation**")
        st.markdown("- Search")
        st.markdown("- Overview")
        st.markdown("- Orbit")
        st.markdown("- Close Approaches")
        st.markdown("- Confidence")
        st.markdown("- Sources")
        st.markdown("---")
        st.caption("Early-stage asteroid prospecting demo.")


def display_hero() -> None:
    """
    Display the top hero section.
    """

    st.markdown(
        """
        <div class="hero-section">
            <div class="status-pill">● Live public data</div>
            <div class="hero-title">☄️ NEO Atlas</div>
            <div class="hero-subtitle">
                Search near-Earth asteroids and generate a source-aware intelligence profile
                using JPL SBDB, JPL CAD, and optional Asterank reference indicators.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def display_metric_cards(profile_view: dict[str, Any]) -> None:
    """
    Display top metric cards.
    """

    identity = profile_view["identity"]
    confidence = profile_view["confidence"]

    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)

    with metric_col1:
        st.markdown(
            f"""
            <div class="metric-card metric-card-blue">
                <div class="metric-label">Object</div>
                <div class="metric-value">
                    {format_value(identity.get("name") or identity.get("primary_designation"))}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with metric_col2:
        st.markdown(
            f"""
            <div class="metric-card metric-card-green">
                <div class="metric-label">Orbit Class</div>
                <div class="metric-value">{format_value(identity.get("orbit_class"))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with metric_col3:
        st.markdown(
            f"""
            <div class="metric-card metric-card-orange">
                <div class="metric-label">PHA</div>
                <div class="metric-value">{format_value(identity.get("pha"))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with metric_col4:
        st.markdown(
            f"""
            <div class="metric-card metric-card-purple">
                <div class="metric-label">Confidence</div>
                <div class="metric-value">{format_value(confidence.get("score"))}/100</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def display_profile_tabs(profile_view: dict[str, Any]) -> None:
    """
    Display the main profile sections in tabs.
    """

    overview_tab, orbit_tab, approach_tab, confidence_tab, sources_tab = st.tabs(
        [
            "🌍 Overview",
            "🛰️ Orbit & Physical",
            "☄️ Close Approaches",
            "📊 Confidence",
            "🧾 Sources & Warnings",
        ]
    )

    with overview_tab:
        left_col, right_col = st.columns(2)

        with left_col:
            display_key_value_section("Identity", profile_view["identity"])

        with right_col:
            display_key_value_section("Reference Indicators", profile_view["references"])

    with orbit_tab:
        left_col, right_col = st.columns(2)

        with left_col:
            display_key_value_section("Orbital Profile", profile_view["orbit"])

        with right_col:
            display_key_value_section("Physical Profile", profile_view["physical"])

    with approach_tab:
        display_close_approaches(profile_view["close_approaches"])

        st.divider()

        selected_col, orbit_plot_col = st.columns([1, 1])

        with selected_col:
            selected = profile_view["selected_close_approach"]

            if selected:
                display_key_value_section("Selected / Best Close Approach", selected)
            else:
                st.info("No selected close approach available.")

        with orbit_plot_col:
            display_orbit_plot(profile_view)

    with confidence_tab:
        display_confidence(
            profile_view["confidence"],
            profile_view["missing_data"],
        )

        st.divider()

        display_missing_data(profile_view["missing_data"])

    with sources_tab:
        display_key_value_section("Source Notes", profile_view["sources"])

        st.divider()

        st.subheader("Warnings")
        for warning in profile_view["warnings"]:
            st.write(f"- {warning}")


def main() -> None:
    inject_custom_css()
    display_sidebar()
    display_hero()

    with st.form("asteroid_search_form"):
        query = st.text_input(
            "Enter asteroid name or designation",
            placeholder="Examples: Bennu, Apophis, Ryugu, 1991 VG, 2024 YR4",
        )

        generate_button = st.form_submit_button("Generate asteroid profile")

    if not generate_button:
        st.info("Enter an asteroid name or designation, then press Enter or click Generate.")
        return

    cleaned_query = query.strip()

    if not cleaned_query:
        st.error("Please enter an asteroid name or designation.")
        return

    with st.spinner(f"Building asteroid intelligence profile for {cleaned_query}..."):
        try:
            profile_view = build_combined_profile(cleaned_query)

        except (ProfileBuilderError, ValueError) as error:
            st.error(f"Profile build failed: {error}")
            return

    if is_empty_profile(profile_view):
        st.error(
            "No valid asteroid profile was found. "
            "Please check the spelling or try an official asteroid designation."
        )
        st.info(
            "Examples: Bennu, Apophis, Ryugu, 1991 VG, 2024 YR4, 101955, 99942"
        )
        return

    st.success("Profile generated successfully.")

    display_reference_warning()

    st.divider()

    identity = profile_view["identity"]
    title = identity.get("object_fullname") or cleaned_query

    st.header(format_value(title))

    display_metric_cards(profile_view)

    st.divider()

    display_profile_tabs(profile_view)


if __name__ == "__main__":
    main()