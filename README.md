# Asteroid Prospecting MVP

A scientifically honest Python MVP for ranking near-Earth asteroid targets by accessibility, close-approach opportunity, possible resource interest, scientific value, and data confidence.

This project is an early-stage software prototype for asteroid prospecting and space-resource intelligence. It does **not** claim that asteroid mining is currently practical for any specific target. Instead, it provides a transparent framework for identifying which near-Earth asteroids may be worth further study.

## Project Purpose

The goal of this project is to answer early prospecting questions such as:

- Which near-Earth asteroids are easiest to study or access?
- Which targets have useful close-approach opportunities?
- Which asteroids may have elevated resource interest based on public physical or spectral indicators?
- Which targets have scientific value?
- Which rankings are based on strong data, and which are uncertain?
- Which asteroids may deserve future mission-feasibility analysis?

The project is designed as a first step toward a larger space-resource intelligence platform.

## What This Project Is

This is:

- A Python-based asteroid ranking tool
- A public-data asteroid prospecting MVP
- A scoring and reporting system for near-Earth asteroid targets
- A portfolio-grade scientific software project
- A foundation for future mission feasibility and space-resource intelligence work

## What This Project Is Not

This is **not**:

- A high-fidelity mission design tool
- A spacecraft trajectory optimizer
- A mining feasibility model
- A claim that any asteroid contains economically recoverable resources
- A tool for estimating asteroid commodity value
- A replacement for NASA/JPL mission analysis tools

The current version uses simplified scoring assumptions. All results should be treated as preliminary screening outputs, not final mission recommendations.

## Scientific Positioning

Asteroid resource claims are highly uncertain. Remote observations, orbital data, absolute magnitude, albedo, estimated diameter, and spectral type can suggest possible interest, but they do not prove mineable resources.

This project uses careful language:

> This asteroid has elevated resource interest based on available physical or spectral indicators, but confidence remains limited without direct compositional measurements.

The software separates:

- Accessibility from resource potential
- Scientific value from commercial value
- Data confidence from target attractiveness
- Early prospecting from mission design

## Planned MVP Features

The first version will:

1. Load asteroid data from a small public-style CSV dataset
2. Clean and validate asteroid fields
3. Compute transparent category scores
4. Rank asteroid targets
5. Export ranked tables
6. Generate simple asteroid profile reports
7. Document assumptions and limitations
8. Include unit tests
9. Remain simple enough to improve step by step

## Initial Scoring Categories

The MVP will use explainable scoring categories:

- Accessibility Score
- Close Approach Opportunity Score
- Resource Potential Score
- Scientific Value Score
- Mission Difficulty Score
- Confidence Score
- Total Score

The scoring model is intentionally simple at first. It is meant to be documented, tested, criticized, and improved.

## Data Fields

Initial asteroid data may include:

- Asteroid name
- Designation
- Semi-major axis
- Eccentricity
- Inclination
- Earth MOID
- Absolute magnitude H
- Estimated diameter
- Albedo
- Spectral type, if available
- Close approach distance
- Close approach date
- Data source
- Data completeness notes

The first version will use a manually created sample CSV. Future versions may integrate public sources such as NASA/JPL SBDB, NASA NeoWs, JPL Close Approach Data, and Minor Planet Center data.

## Boundary From Internship Work

This project is independent from any internship or company-owned astrodynamics work.

The Asteroid Prospecting MVP may use general public knowledge of orbital mechanics, asteroid science, scientific programming, and mission feasibility thinking. It should not copy private code, confidential architecture, proprietary requirements, or company-controlled project material from any internship project.

## Current Status

Early repo setup.

Next development steps:

1. Define the company/product thesis
2. Document the scoring model
3. Create a sample asteroid CSV
4. Build the data loader
5. Implement the first scoring functions
6. Rank sample targets
7. Export results and generate profile reports

## License

License to be decided.