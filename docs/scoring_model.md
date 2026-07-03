# Scoring Model

This document describes the planned scoring model for the Asteroid Prospecting MVP.

The scoring model is designed to turn public asteroid data into useful, explainable asteroid intelligence.

The purpose of the scoring model is not to prove that an asteroid is mineable or commercially valuable. Instead, it helps estimate how interesting, accessible, well-characterized, and ready an asteroid may be for further research or mission-planning study.

---

## Scoring Philosophy

The model should be:

- simple enough to understand
- transparent enough to audit
- flexible enough to improve
- honest about uncertainty
- based on available public data
- source-aware
- cautious with resource and economic claims

Every score should answer two questions:

1. **Why did the asteroid receive this score?**
2. **How confident should we be in that score?**

The project should avoid false precision. A score is an early decision-support indicator, not a final scientific or commercial conclusion.

---

## Planned Score Categories

The MVP scoring model will eventually include:

1. Accessibility Score
2. Close Approach Opportunity Score
3. Resource Interest Score
4. Scientific Value Score
5. Confidence Score
6. Target Readiness Level
7. Total Target Score

---

## 1. Accessibility Score

The accessibility score estimates how reachable or mission-relevant an asteroid may be from an orbital perspective.

Possible input fields:

- delta-v reference, if available
- Earth MOID
- inclination
- eccentricity
- semi-major axis
- orbit class
- selected closest upcoming approach

Example indicators:

| Indicator | Effect |
|---|---|
| lower delta-v reference | improves accessibility |
| lower Earth MOID | improves accessibility |
| lower inclination | improves accessibility |
| Earth-like semi-major axis | improves accessibility |
| repeated future close approaches | improves accessibility interest |

This score should not be treated as a full mission-design result. It is an early accessibility indicator.

---

## 2. Close Approach Opportunity Score

The close approach opportunity score estimates whether an asteroid has useful upcoming Earth approaches.

Possible input fields:

- next 5 JPL CAD close approaches
- next 3 displayed upcoming approaches
- selected closest upcoming approach
- approach distance
- approach date
- approach velocity, if available

Important distinction:

- upcoming approaches are displayed by date
- selected/best approach is chosen by closest distance

Example indicators:

| Indicator | Effect |
|---|---|
| close approach within near future | improves opportunity score |
| very close future approach | improves opportunity score |
| repeated useful approaches | improves opportunity score |
| no upcoming approach data | lowers opportunity score |
| only very distant approaches | lowers opportunity score |

The score should separate near-term usefulness from long-term scientific interest.

---

## 3. Resource Interest Score

The resource interest score estimates whether an asteroid has indicators that may make it interesting for future resource-related study.

Possible input fields:

- spectral type, if available
- composition indicators, if available
- diameter
- albedo
- orbit class
- optional economic value reference
- optional economic profit reference
- optional external score reference

Important rule:

Economic reference fields must be treated as reference indicators only.

They should not be presented as:

- confirmed mineable value
- validated profit
- proof of extractable resources
- commercial feasibility

Example language:

    This asteroid has possible resource interest based on available physical or composition indicators. However, this should not be treated as confirmed mineable material without stronger physical, spectral, and mission data.

Example indicators:

| Indicator | Effect |
|---|---|
| known spectral/composition indicator | improves resource-interest score |
| known diameter | improves physical context |
| known albedo | improves physical context |
| optional value/profit reference available | may improve interest, but not confidence |
| missing spectral/composition data | lowers confidence |
| missing diameter/albedo | lowers confidence |

---

## 4. Scientific Value Score

The scientific value score estimates whether an asteroid may be useful for research, planetary science, or future target studies.

Possible input fields:

- orbit class
- NEO/PHA status
- absolute magnitude H
- diameter
- spectral type
- physical parameters
- unusual orbital properties
- close approach behavior
- mission history, if added later

Example indicators:

| Indicator | Effect |
|---|---|
| well-characterized object | improves scientific value |
| rare or interesting class | improves scientific value |
| planetary-defense relevance | improves scientific value |
| known physical properties | improves scientific value |
| missing most physical data | lowers scientific confidence |
| repeated close approaches | may improve observational value |

Scientific value should remain separate from commercial or resource interest.

---

## 5. Confidence Score

The confidence score is one of the core features of the project.

It estimates how reliable or complete the asteroid profile is.

Possible input fields:

- designation resolved clearly
- SPK ID available
- orbit class available
- orbital elements available
- Earth MOID available
- absolute magnitude H available
- diameter available
- albedo available
- spectral type/composition available
- close approach data available
- condition code available
- data arc available
- number of observations available
- source agreement between APIs
- missing-data count

Example indicators:

| Indicator | Effect |
|---|---|
| clear JPL SBDB match | improves confidence |
| SPK ID available | improves confidence |
| complete orbital elements | improves confidence |
| close approach data available from JPL CAD | improves confidence |
| diameter available | improves confidence |
| albedo available | improves confidence |
| spectral type available | improves confidence |
| long data arc | improves confidence |
| many observations | improves confidence |
| high orbit uncertainty | lowers confidence |
| many missing fields | lowers confidence |
| source disagreement | lowers confidence |

Confidence should be shown separately from target interest.

An asteroid can be interesting but low-confidence.

Example:

    Resource Interest: High
    Confidence: Low

    Reason: The asteroid has possible resource indicators, but key physical data is missing or not verified.

---

## 6. Missing-Data Detection

Missing-data detection should identify which important fields are unavailable, weak, or incomplete.

Possible missing fields:

- name or full name
- designation
- SPK ID
- orbit class
- semi-major axis
- eccentricity
- inclination
- Earth MOID
- absolute magnitude H
- diameter
- albedo
- rotation period
- spectral type
- composition indicators
- condition code
- data arc
- number of observations
- close approach data
- delta-v reference
- economic reference fields

Example output:

    Missing or weak data:
    - spectral type missing
    - albedo missing
    - rotation period unavailable
    - no optional delta-v reference available
    - economic reference fields unavailable

For a strong profile:

    Missing or weak data:
    - most core orbital fields available
    - physical data partially available
    - composition confidence still requires source verification

Missing-data detection should directly support confidence scoring and report generation.

---

## 7. Target Readiness Level

Target Readiness Level is a simple scale that estimates how mature an asteroid is as a research, prospecting, or mission-planning target.

This is not a formal space-agency metric. It is an internal project framework for organizing asteroid target maturity.

### Proposed Scale

| Level | Meaning |
|---:|---|
| 1 | Barely known object |
| 2 | Orbit known, little physical data |
| 3 | Basic orbital and size data available |
| 4 | Useful physical or close approach data available |
| 5 | Strong candidate for deeper mission/prospecting study |
| 6 | Benchmark or mission-validated target |

### Level 1 — Barely Known Object

The asteroid has very limited usable data.

Typical signs:

- weak identity resolution
- limited orbital information
- no physical properties
- no close approach information
- low confidence

### Level 2 — Orbit Known, Little Physical Data

The asteroid has enough orbital information to identify and track, but little physical context.

Typical signs:

- basic orbital elements available
- no diameter or albedo
- no spectral/composition information
- limited close approach usefulness

### Level 3 — Basic Orbital and Size Data Available

The asteroid has usable orbital data and at least some physical estimate.

Typical signs:

- orbital elements available
- Earth MOID available
- H magnitude available
- diameter estimate available or inferable
- some close approach data available

### Level 4 — Useful Physical or Close Approach Data Available

The asteroid has enough data to support a more meaningful target profile.

Typical signs:

- orbital elements available
- physical properties partially available
- close approach data available
- selected/best approach identified
- some resource or science indicators available

### Level 5 — Strong Candidate for Deeper Study

The asteroid appears promising enough for more serious follow-up.

Typical signs:

- good orbital data
- useful future approach
- physical properties available
- possible science/resource interest
- moderate or high confidence
- clear next research step

### Level 6 — Benchmark or Mission-Validated Target

The asteroid is highly useful as a benchmark or well-studied target.

Typical signs:

- strong observational history
- high-quality physical data
- known mission history or extensive study
- useful for validating the scoring/report system
- high confidence

---

## 8. Total Target Score

The total target score combines the main scoring categories into a single rough ranking indicator.

A possible early formula:

    Total Target Score =
    0.25 Accessibility Score
    + 0.20 Close Approach Opportunity Score
    + 0.20 Resource Interest Score
    + 0.15 Scientific Value Score
    + 0.20 Confidence Score

This formula is not final.

The weights should be adjusted after testing real asteroid profiles.

Different ranking modes may eventually use different weights.

Example ranking modes:

- accessibility-focused ranking
- resource-interest ranking
- science-value ranking
- close-approach opportunity ranking
- high-confidence target ranking
- follow-up-needed target ranking

---

## 9. Source-Aware Scoring

The scoring model should track which source provided each field.

Example:

    diameter_km:
      value: 0.49
      source: JPL SBDB

    close_approaches:
      value: next 5 upcoming approaches
      source: JPL CAD

    delta_v_reference:
      value: 5.4 km/s
      source: optional external reference

This allows reports to explain where important values came from.

Source-aware scoring helps avoid silently mixing data from different APIs without context.

---

## 10. Recommended Next Step

Each asteroid profile should include a recommended next step.

Examples:

    Use as a benchmark target for validating the scoring model.

    Cross-check physical parameters and verify spectral/composition indicators.

    Good candidate for close-approach opportunity screening.

    Needs additional physical characterization before resource-interest ranking.

    Run future mission-feasibility analysis for the selected closest approach.

The recommended next step turns a data profile into an intelligence output.

---

## 11. Limitations

The scoring model has important limitations.

It does not currently perform:

- high-fidelity trajectory optimization
- Lambert solving
- n-body propagation
- spacecraft mass modeling
- launch vehicle matching
- confirmed resource estimation
- validated economic valuation
- mining feasibility analysis

The scores should be interpreted as early-stage decision-support indicators.

They are intended to help prioritize further research, not replace expert mission analysis.

---

## 12. Current Development Priority

The near-term scoring roadmap is:

1. normalize asteroid profile fields
2. detect missing data
3. compute confidence score
4. assign target readiness level
5. interpret close approach opportunities
6. generate markdown reports
7. add total target score
8. test the model on known asteroids
9. refine weights and explanations

The first complete scoring version should be simple, transparent, and easy to improve.