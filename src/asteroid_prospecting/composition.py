from __future__ import annotations

from typing import Any


SPECTRAL_COMPOSITION_REFERENCES = {
    # Carbonaceous / primitive classes
    "C": {
        "composition_indicators": [
            "carbonaceous composition indicators",
            "possible hydrated minerals",
            "possible organic-rich material",
        ],
        "possible_minerals": [
            "clay minerals",
            "silicate minerals",
            "organic carbon compounds",
            "possible hydrated minerals",
        ],
    },
    "B": {
        "composition_indicators": [
            "primitive carbonaceous indicators",
            "possible hydrated minerals",
            "possible organic-rich material",
        ],
        "possible_minerals": [
            "clay minerals",
            "silicate minerals",
            "organic carbon compounds",
            "possible hydrated minerals",
        ],
    },
    "Ch": {
        "composition_indicators": [
            "hydrated carbonaceous indicators",
            "possible water-bearing minerals",
        ],
        "possible_minerals": [
            "hydrated clay minerals",
            "phyllosilicates",
            "silicate minerals",
            "organic carbon compounds",
        ],
    },
    "Cgh": {
        "composition_indicators": [
            "hydrated carbonaceous indicators",
            "possible water-bearing minerals",
        ],
        "possible_minerals": [
            "hydrated clay minerals",
            "phyllosilicates",
            "silicate minerals",
            "organic carbon compounds",
        ],
    },

    # Silicate / stony classes
    "S": {
        "composition_indicators": [
            "silicate-rich indicators",
            "ordinary chondrite-like material indicators",
        ],
        "possible_minerals": [
            "olivine",
            "pyroxene",
            "silicate minerals",
            "nickel-iron metal traces",
        ],
    },
    "Sq": {
        "composition_indicators": [
            "silicate-rich indicators",
            "ordinary chondrite-like material indicators",
        ],
        "possible_minerals": [
            "olivine",
            "pyroxene",
            "silicate minerals",
            "nickel-iron metal traces",
        ],
    },
    "Sr": {
        "composition_indicators": [
            "silicate-rich indicators",
            "possible olivine/pyroxene minerals",
        ],
        "possible_minerals": [
            "olivine",
            "pyroxene",
            "silicate minerals",
        ],
    },
    "Sa": {
        "composition_indicators": [
            "olivine-rich silicate indicators",
        ],
        "possible_minerals": [
            "olivine",
            "silicate minerals",
        ],
    },
    "Q": {
        "composition_indicators": [
            "fresh ordinary chondrite-like silicate indicators",
        ],
        "possible_minerals": [
            "olivine",
            "pyroxene",
            "silicate minerals",
            "nickel-iron metal traces",
        ],
    },

    # Metallic / X-complex classes
    "M": {
        "composition_indicators": [
            "metal-rich composition indicators",
            "possible nickel-iron material",
        ],
        "possible_minerals": [
            "nickel-iron metal",
            "iron",
            "nickel",
            "possible metal-silicate mixture",
        ],
    },
    "X": {
        "composition_indicators": [
            "X-complex indicators",
            "composition ambiguous without albedo or radar data",
        ],
        "possible_minerals": [
            "possible metal-rich material",
            "possible silicate minerals",
            "possible enstatite",
        ],
    },
    "Xe": {
        "composition_indicators": [
            "X-complex indicators",
            "possible enstatite or metal-rich material",
        ],
        "possible_minerals": [
            "enstatite",
            "possible nickel-iron metal",
            "silicate minerals",
        ],
    },
    "Xc": {
        "composition_indicators": [
            "X-complex indicators",
            "composition ambiguous without albedo or radar data",
        ],
        "possible_minerals": [
            "possible metal-rich material",
            "possible silicate minerals",
        ],
    },
    "Xk": {
        "composition_indicators": [
            "X-complex indicators",
            "possible mixed silicate/metal indicators",
        ],
        "possible_minerals": [
            "silicate minerals",
            "possible nickel-iron metal",
            "possible metal-silicate mixture",
        ],
    },

    # Basaltic / differentiated classes
    "V": {
        "composition_indicators": [
            "basaltic composition indicators",
            "possible differentiated crustal material",
        ],
        "possible_minerals": [
            "basaltic silicates",
            "pyroxene",
            "plagioclase feldspar",
        ],
    },

    # Dark/red primitive classes
    "D": {
        "composition_indicators": [
            "dark organic-rich indicators",
            "possible primitive outer solar system material",
        ],
        "possible_minerals": [
            "organic-rich compounds",
            "carbonaceous material",
            "silicate minerals",
            "possible hydrated minerals",
        ],
    },
    "P": {
        "composition_indicators": [
            "dark primitive indicators",
            "low-albedo carbonaceous/organic-rich possibility",
        ],
        "possible_minerals": [
            "carbonaceous material",
            "organic-rich compounds",
            "silicate minerals",
        ],
    },
    "T": {
        "composition_indicators": [
            "dark primitive indicators",
            "possible carbonaceous material",
        ],
        "possible_minerals": [
            "carbonaceous material",
            "silicate minerals",
            "organic-rich compounds",
        ],
    },

    # Rare/other
    "A": {
        "composition_indicators": [
            "olivine-rich indicators",
            "possible differentiated mantle-like material",
        ],
        "possible_minerals": [
            "olivine",
            "magnesium-rich silicates",
        ],
    },
    "E": {
        "composition_indicators": [
            "high-albedo enstatite indicators",
        ],
        "possible_minerals": [
            "enstatite",
            "silicate minerals",
        ],
    },
    "K": {
        "composition_indicators": [
            "mixed silicate indicators",
            "possible carbonaceous-chondrite-like material",
        ],
        "possible_minerals": [
            "silicate minerals",
            "olivine",
            "pyroxene",
            "possible carbonaceous material",
        ],
    },
    "L": {
        "composition_indicators": [
            "silicate-rich indicators",
            "composition uncertain",
        ],
        "possible_minerals": [
            "silicate minerals",
            "olivine",
            "pyroxene",
        ],
    },
    "R": {
        "composition_indicators": [
            "olivine/pyroxene-rich indicators",
            "possible differentiated material",
        ],
        "possible_minerals": [
            "olivine",
            "pyroxene",
            "silicate minerals",
        ],
    },
}


def _clean_spectral_type(spectral_type: str | None) -> str | None:
    """
    Clean spectral type strings before lookup.
    """

    if spectral_type is None:
        return None

    clean_type = str(spectral_type).strip()

    if not clean_type:
        return None

    return clean_type


def infer_composition_profile(
    spectral_type: str | None,
) -> dict[str, Any]:
    """
    Infer cautious composition and mineral/material references from spectral type.

    This is not confirmed composition.
    It is a readable reference interpretation based on spectral classification.
    """

    clean_type = _clean_spectral_type(spectral_type)

    if clean_type is None:
        return {
            "composition_reference": None,
            "possible_minerals_reference": None,
            "composition_note": "No spectral type available for composition inference.",
        }

    # Exact match first.
    if clean_type in SPECTRAL_COMPOSITION_REFERENCES:
        match = SPECTRAL_COMPOSITION_REFERENCES[clean_type]
    else:
        # Fallback to first letter, e.g. unusual subclasses.
        first_letter = clean_type[0].upper()
        match = SPECTRAL_COMPOSITION_REFERENCES.get(first_letter)

    if match is None:
        return {
            "composition_reference": [
                "composition reference unavailable for this spectral type",
                "requires source verification",
            ],
            "possible_minerals_reference": None,
            "composition_note": (
                f"No mineral/material mapping available for spectral type {clean_type}."
            ),
        }

    return {
        "composition_reference": match["composition_indicators"],
        "possible_minerals_reference": match["possible_minerals"],
        "composition_note": (
            f"Inferred from spectral type {clean_type}. "
            "This is a reference interpretation, not confirmed composition."
        ),
    }


def infer_composition_reference(
    spectral_type: str | None,
) -> list[str] | None:
    """
    Backward-compatible helper that returns only composition indicators.
    """

    return infer_composition_profile(spectral_type)["composition_reference"]


def infer_possible_minerals_reference(
    spectral_type: str | None,
) -> list[str] | None:
    """
    Return possible mineral/material references inferred from spectral type.
    """

    return infer_composition_profile(spectral_type)["possible_minerals_reference"]