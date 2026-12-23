# Asteroid Prospecting MVP (BETA)

Asteroid Prospecting MVP is an early-stage Python software project for building source-aware asteroid intelligence profiles.

The goal is to make near-Earth asteroid data easier to search, combine, interpret, and use for asteroid prospecting, research, and future mission-planning studies.

This project does **not** claim that an asteroid is mineable or commercially valuable today. Instead, it focuses on organizing public asteroid data into useful, transparent, and uncertainty-aware profiles.

---

## What This Project Does

The software allows a user to search for an asteroid by name or designation and generate a structured asteroid profile using public data sources.

The profile can include:

- asteroid identity and designation
- JPL SPK ID
- orbit class
- orbital elements
- absolute magnitude
- Earth MOID
- physical parameters when available
- upcoming Earth close approaches
- selected closest upcoming approach
- optional delta-v and economic reference indicators
- missing-data summary
- future confidence and readiness scoring
- human-readable interpretation and reports

The long-term goal is to help users understand:

- whether an asteroid is scientifically interesting
- whether it may be useful for future prospecting studies
- how accessible it may be from an orbital perspective
- what important data is missing
- how reliable the available information appears to be
- what the next research or mission-planning step should be

---

## Why This Project Is Needed

Asteroid data is publicly available, but it is scattered across different databases, APIs, formats, and scientific sources.

A user interested in an asteroid may need to check multiple places for:

- identity and designation
- orbital parameters
- close approach information
- physical properties
- observational quality
- possible composition indicators
- mission-relevant notes

This project aims to bring that information into one structured workflow and turn raw data into usable asteroid intelligence.

The value of the project is not only displaying asteroid data, but helping interpret what the data means.

---

## Source Hierarchy

The project uses a source-aware data structure.

### 1. JPL SBDB API — Primary Profile Source

JPL Small-Body Database is used as the primary source for asteroid profile data.

It is used for:

- asteroid identity
- name and designation
- SPK ID
- orbit class
- orbital elements
- absolute magnitude H
- physical parameters when available
- orbit/data-quality fields when available

### 2. JPL CAD API — Close Approach Source

JPL Close Approach Data is used for Earth close approach information.

Current behavior:

- fetches the next 5 upcoming Earth close approaches
- displays the next 3 in the combined profile
- selects the best/featured close approach based on closest distance, not earliest date

### 3. Optional External Reference Data

Optional enrichment fields may be included when available:

- delta-v reference
- economic value reference
- economic profit reference
- external asteroid score reference

These are displayed only as reference indicators. They are not treated as confirmed mineable value, validated profit, or proof of commercial feasibility.

---

## Current Features

Current or planned MVP features include:

- asteroid profile search by name/designation
- JPL SBDB profile fetching
- JPL CAD close approach fetching
- combined asteroid profile example
- upcoming close approach display
- selected closest upcoming approach
- optional enrichment/reference indicators
- local caching support
- missing-field inspection
- normalized profile structure
- future scoring and report-generation workflow

---

## Product Edge

The product is designed around source-aware asteroid intelligence.

The main focus areas are:

1. **Confidence Scoring**  
   Estimate how reliable the available asteroid profile is based on data completeness, orbit quality, and physical-parameter availability.

2. **Missing-Data Detection**  
   Clearly show which useful fields are missing, incomplete, or weak.

3. **Target Readiness Level**  
   Classify how mature an asteroid is as a research, prospecting, or mission-planning target.

4. **Report Generation**  
   Convert asteroid data into readable profiles and future intelligence reports.

5. **Clear Interpretation**  
   Explain what the data means instead of only displaying raw values.

---

## Intended Users

This project is intended for:

- physics and astronomy students
- asteroid researchers
- space-resource researchers
- astrodynamics learners
- student satellite or CubeSat teams
- space-tech builders
- early mission-concept teams
- investors or analysts studying space-resource claims
- anyone interested in near-Earth asteroid target intelligence

---

## What This Project Is Not

This project is not:

- an asteroid mining claim
- a high-fidelity mission design tool
- a trajectory optimization engine
- a replacement for professional astrodynamics software
- proof that any asteroid is commercially mineable
- a validated resource valuation system

The project is an early asteroid intelligence and prospecting research tool.

---

## Example Workflow

A user searches for an asteroid:

    python examples/search_jpl_sbdb_profile.py "Bennu"

Or uses the combined profile workflow:

    python examples/combined_asteroid_profile.py "Bennu"

The software then:

1. fetches primary asteroid profile data from JPL SBDB
2. fetches upcoming close approaches from JPL CAD
3. optionally adds enrichment/reference indicators
4. normalizes the available fields
5. identifies missing or weak data
6. displays a combined asteroid profile
7. prepares the data for future scoring and report generation

---

## Example Output Goals

A future profile should answer:

    Asteroid: 101955 Bennu

    Primary source: JPL SBDB
    Orbit class: Apollo
    Earth MOID: ...
    Semi-major axis: ...
    Eccentricity: ...
    Inclination: ...
    Absolute magnitude H: ...

    Upcoming close approaches:
    1. ...
    2. ...
    3. ...

    Selected closest upcoming approach:
    ...

    Missing or weak data:
    ...

    Confidence:
    ...

    Target readiness:
    ...

    Recommended next step:
    ...

---

## Planned Roadmap

### Stage 1 — API-Based Profiles

- JPL SBDB profile integration
- JPL CAD close approach integration
- optional enrichment/reference fields
- combined profile output

### Stage 2 — Normalization and Missing Data

- normalized asteroid profile model
- missing-data detection
- source-status tracking
- field-level availability labels

### Stage 3 — Scoring

- accessibility score
- resource-interest score
- scientific-value score
- close-approach opportunity score
- confidence score
- target readiness level

### Stage 4 — Reports

- Markdown asteroid profile reports
- score breakdowns
- missing-data summaries
- source notes
- recommended next steps

### Stage 5 — User-Facing Tooling

- command-line interface
- comparison mode
- ranked target lists
- dashboard or web interface
- API layer

---

## Installation

    git clone <repo-url>
    cd asteroid-prospecting-mvp
    pip install -r requirements.txt

---

## Usage

Example:

    python examples/search_jpl_sbdb_profile.py "Apophis"

Or:

    python examples/combined_asteroid_profile.py "2024 YR4"

---

## Development Notes

The project is intentionally built in stages.

Early development focuses on:

- correctness
- source clarity
- clean data structures
- transparent assumptions
- simple, explainable scoring
- readable outputs

The goal is not to make exaggerated asteroid-resource claims, but to build a reliable foundation for future asteroid prospecting intelligence.

---

## License

This project is currently under active development. License details should be defined before public release.
