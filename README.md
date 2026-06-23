# Asteroid Prospecting MVP

A Python-based asteroid prospecting tool for ranking near-Earth asteroid targets using public orbital, physical, and observational data.

The project is designed as an early software MVP for space-resource intelligence. It helps identify which near-Earth asteroids may be worth further study based on accessibility, close-approach opportunity, possible resource interest, scientific value, and data confidence.

## Core Idea

Asteroid prospecting begins with target intelligence.

Before any mission design, spacecraft development, or resource utilization work can happen, we need a structured way to compare asteroid targets.

This project builds a transparent ranking system that answers:

* Which near-Earth asteroids are interesting targets?
* Which ones appear more accessible based on simplified orbital indicators?
* Which have useful close-approach opportunities?
* Which have possible resource interest based on physical or spectral data?
* Which have scientific value?
* Which rankings are supported by stronger or weaker data?
* Which targets should be considered for deeper mission-feasibility analysis later?

## MVP Goal

The first version of this project will:

1. Load asteroid target data from a CSV file
2. Validate and clean important asteroid fields
3. Compute category scores for each asteroid
4. Rank asteroid targets by total prospecting score
5. Export a ranked asteroid table
6. Generate simple markdown profile reports
7. Document scoring assumptions and limitations
8. Include basic tests for scoring and ranking logic

The first MVP focuses on building the ranking engine. More advanced features such as API integration, dashboards, and astrodynamics modules can be added after the core pipeline works.

## What the Software Ranks

Each asteroid is scored across several categories:

* **Accessibility Score**
  Uses simplified orbital indicators such as Earth MOID, inclination, eccentricity, and semi-major axis.

* **Close Approach Opportunity Score**
  Uses close-approach distance and date to identify useful observation or study windows.

* **Resource Potential Score**
  Uses cautious indicators such as spectral type, albedo, and estimated diameter to estimate possible resource interest.

* **Scientific Value Score**
  Scores targets that may be valuable for asteroid science, planetary defense, solar system history, or future observation.

* **Mission Difficulty Score**
  Provides a simplified estimate of relative mission challenge based on orbital properties.

* **Confidence Score**
  Measures how complete and trustworthy the available data is for each target.

* **Total Score**
  Combines selected category scores into one overall prospecting priority score.

## Scientific Approach

This project uses cautious, explainable scoring.

The software does not treat asteroid ranking as a single “best asteroid” problem. Instead, it separates different reasons a target may be interesting:

```text
accessibility ≠ resource potential ≠ scientific value ≠ confidence
```

This separation is important because an asteroid can be easy to access but have weak resource interest, or scientifically valuable but difficult to reach, or promising but poorly characterized.

The scoring model is intentionally simple in the first version. Every formula should be readable, documented, and improvable.

## Data Fields

The first dataset will be a manually created CSV file with fields such as:

* Asteroid name
* Designation
* Semi-major axis
* Eccentricity
* Inclination
* Earth MOID
* Absolute magnitude H
* Estimated diameter
* Albedo
* Spectral type
* Close approach distance
* Close approach date
* Data source
* Notes

The initial CSV is used to build and test the software pipeline. Later versions may connect to public data sources such as NASA/JPL SBDB, JPL Close Approach Data, NASA NeoWs, and the Minor Planet Center.

## Project Structure

```text
asteroid-prospecting-mvp/
├── README.md
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── LICENSE
├── data/
│   ├── raw/
│   └── processed/
├── docs/
│   ├── company_thesis.md
│   ├── scoring_model.md
│   ├── data_sources.md
│   ├── assumptions.md
│   └── limitations.md
├── examples/
│   └── rank_sample_targets.py
├── reports/
│   └── sample_profiles/
├── src/
│   └── asteroid_prospecting/
│       ├── __init__.py
│       ├── data_loader.py
│       ├── models.py
│       ├── scoring.py
│       ├── ranking.py
│       ├── confidence.py
│       ├── profiles.py
│       └── utils.py
└── tests/
    ├── test_scoring.py
    ├── test_confidence.py
    └── test_ranking.py
```


## Long-Term Direction

Future versions may include:

* Public asteroid database ingestion
* More detailed orbital accessibility metrics
* Close-approach filtering
* Taxonomy-aware resource indicators
* Radar and observation opportunity flags
* Uncertainty-weighted scoring
* Mission window screening
* Dashboard or API layer
* Automated target profile reports

## Project Status

Early-stage MVP under active development.
