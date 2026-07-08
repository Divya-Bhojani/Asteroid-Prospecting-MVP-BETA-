from __future__ import annotations

from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure


def _to_float(value: Any) -> float | None:
    """
    Safely convert a value to float.
    """

    if value is None or value == "":
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def create_orbit_plot(profile_view: dict[str, Any]) -> Figure | None:
    """
    Create a simplified 2D orbit plot from the website-ready profile view.

    This plot is based only on basic orbital elements:
    - semi-major axis a
    - eccentricity e

    It is not a full ephemeris, mission trajectory, or 3D orbit simulation.
    """

    orbit = profile_view.get("orbit", {})
    identity = profile_view.get("identity", {})

    semi_major_axis = _to_float(orbit.get("semi_major_axis_au"))
    eccentricity = _to_float(orbit.get("eccentricity"))

    if semi_major_axis is None or eccentricity is None:
        return None

    if semi_major_axis <= 0:
        return None

    if eccentricity < 0 or eccentricity >= 1:
        return None

    object_name = (
        identity.get("object_fullname")
        or identity.get("name")
        or identity.get("primary_designation")
        or "Asteroid"
    )

    theta = np.linspace(0, 2 * np.pi, 1000)

    # Ellipse geometry with Sun at one focus.
    a = semi_major_axis
    e = eccentricity
    b = a * np.sqrt(1 - e**2)
    c = a * e

    # Ellipse centered at origin first.
    x_asteroid = a * np.cos(theta) - c
    y_asteroid = b * np.sin(theta)

    # Earth orbit as a simple 1 AU circle.
    x_earth = np.cos(theta)
    y_earth = np.sin(theta)

    fig, ax = plt.subplots(figsize=(4.2, 4.2), dpi=120)

    fig.patch.set_facecolor("#0B1020")
    ax.set_facecolor("#0B1020")

    ax.plot(x_earth, y_earth, linestyle="--", linewidth=1.5, label="Earth orbit (1 AU)")
    ax.plot(x_asteroid, y_asteroid, linewidth=2.0, label=f"{object_name} orbit")

    ax.scatter([0], [0], s=120, marker="o", label="Sun")

    # Mark perihelion and aphelion.
    perihelion_x = a * (1 - e)
    aphelion_x = -a * (1 + e)

    ax.scatter([perihelion_x], [0], s=45, marker="o", label="Perihelion")
    ax.scatter([aphelion_x], [0], s=45, marker="o", label="Aphelion")

    max_extent = max(1.2, a * (1 + e) * 1.15)

    ax.set_xlim(-max_extent, max_extent)
    ax.set_ylim(-max_extent, max_extent)
    ax.set_aspect("equal", adjustable="box")

    ax.set_title(
        f"Simplified Orbit View: {object_name}",
        color="white",
        fontsize=14,
        pad=16,
    )

    ax.set_xlabel("x (AU)", color="white")
    ax.set_ylabel("y (AU)", color="white")

    ax.tick_params(colors="white")

    for spine in ax.spines.values():
        spine.set_color("#475569")

    ax.grid(True, alpha=0.2)

    legend = ax.legend(
        loc="upper right",
        frameon=True,
        facecolor="#151B2E",
        edgecolor="#475569",
        fontsize=7,
        markerscale=0.7,
        borderpad=0.4,
        labelspacing=0.3,
        handlelength=1.2,
        handletextpad=0.4,
    )

    for text in legend.get_texts():
        text.set_color("white")

    fig.tight_layout()

    return fig