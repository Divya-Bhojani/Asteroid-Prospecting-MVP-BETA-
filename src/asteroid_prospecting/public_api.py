from __future__ import annotations

from typing import Any

from asteroid_prospecting.profile_builder import (
    ProfileBuilderError,
    build_asteroid_profile,
)
from asteroid_prospecting.profile_view import build_profile_view


def build_combined_profile(query: str) -> dict[str, Any]:
    """
    Build a website-ready combined asteroid profile.

    This is the public backend function for:
    - Streamlit app
    - future API layer
    - future markdown reports
    - future frontend integrations

    Input:
        Asteroid name or designation.

    Output:
        Clean dictionary with sections such as:
        - identity
        - orbit
        - physical
        - close_approaches
        - selected_close_approach
        - references
        - missing_data
        - confidence
        - sources
        - warnings
    """

    profile_result = build_asteroid_profile(query)
    profile_view = build_profile_view(profile_result)

    return profile_view


__all__ = [
    "ProfileBuilderError",
    "build_combined_profile",
]