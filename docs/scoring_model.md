# Scoring Model

## Purpose

The scoring model ranks near-Earth asteroid targets using simple, explainable public-data indicators.

The goal is not to prove that an asteroid is mineable. The goal is to identify which targets may deserve further study based on accessibility, close-approach opportunity, possible resource interest, scientific value, and data confidence.

This first scoring model is intentionally simple. It is designed to be transparent, testable, and easy to improve.

## Important Warning

The scores produced by this project are preliminary screening scores.

They are **not**:

* Mission feasibility results
* Mining feasibility results
* Resource reserve estimates
* Economic valuations
* Spacecraft trajectory solutions
* Proof that a target contains recoverable materials

A high score means:

> This asteroid may be worth further study based on the available public indicators used in this model.

A high score does **not** mean:

> This asteroid is mineable or commercially valuable.

## Scoring Categories

The MVP uses the following score categories:

1. Accessibility Score
2. Close Approach Opportunity Score
3. Resource Potential Score
4. Scientific Value Score
5. Mission Difficulty Score
6. Confidence Score
7. Total Score

Each category is scored from 0 to 100.

A score of 100 means strongest interest within this simplified model.

A score of 0 means weakest interest within this simplified model.

## Total Score Formula

The first version uses this weighted model:

```text
Total Score =
0.30 * Accessibility Score
+ 0.20 * Close Approach Opportunity Score
+ 0.20 * Resource Potential Score
+ 0.15 * Scientific Value Score
+ 0.15 * Confidence Score
```

Mission Difficulty Score is calculated separately at first and may later be folded into the total score. This is intentional because “difficulty” can overlap with accessibility.

For the MVP, the Total Score is a prospecting priority score, not a mission approval score.

## Why These Weights?

The MVP gives the highest weight to accessibility because early asteroid prospecting is strongly limited by whether a target is practical to observe, approach, or study.

Close approach opportunity is also important because nearby passages can create useful observation windows.

Resource potential is included, but it is not allowed to dominate the ranking because public resource indicators are uncertain.

Scientific value is included because scientifically valuable targets may be important even if their commercial resource interest is unclear.

Confidence is included so that incomplete data does not receive the same trust as better-characterized data.

## 1. Accessibility Score

### Purpose

Accessibility Score estimates how favorable a target looks based on simple orbital indicators.

This is **not** a true delta-v calculation.

### Possible Input Fields

* Earth MOID
* Semi-major axis
* Eccentricity
* Inclination

### First MVP Logic

A target receives a higher accessibility score if:

* Earth MOID is smaller
* Inclination is lower
* Eccentricity is moderate or low
* Semi-major axis is closer to 1 AU

### Scientific Interpretation

Low Earth MOID and Earth-like orbital elements may suggest that a target is more accessible or easier to observe.

However, true mission accessibility requires detailed trajectory analysis, launch window analysis, spacecraft constraints, and delta-v calculations.

### Limitation

Accessibility Score must not be described as mission delta-v.

Correct wording:

> This target has favorable simplified accessibility indicators.

Incorrect wording:

> This target is easy to reach.

## 2. Close Approach Opportunity Score

### Purpose

Close Approach Opportunity Score estimates whether a target has a useful upcoming or recent close approach.

### Possible Input Fields

* Close approach distance
* Close approach date

### First MVP Logic

A target receives a higher score if:

* Close approach distance is smaller
* Close approach date is available
* The approach occurs within a useful planning or observation window

### Scientific Interpretation

Close approaches may make radar observation, spectroscopy, photometry, public interest, or mission concept studies more attractive.

### Limitation

A close approach does not automatically mean the asteroid is easy to reach by spacecraft.

Correct wording:

> This asteroid has a useful close-approach opportunity for observation or further study.

Incorrect wording:

> This asteroid is automatically a good mission target.

## 3. Resource Potential Score

### Purpose

Resource Potential Score estimates possible resource interest using public physical or spectral indicators.

This is the most sensitive score and must be handled carefully.

### Possible Input Fields

* Spectral type
* Albedo
* Estimated diameter
* Absolute magnitude H
* Data source notes

### First MVP Logic

A target may receive elevated resource interest if:

* Spectral type is known and associated with broad compositional interest
* Estimated size is large enough to be physically meaningful
* Albedo and spectral information are available
* The asteroid is not ranked purely because of size

### Scientific Interpretation

Spectral type can suggest broad asteroid composition classes, such as carbonaceous, silicate-rich, or metallic candidates.

However, spectral classifications are not direct measurements of economically recoverable resources.

### Critical Rule

The software must not calculate dollar values for asteroid materials.

Do not write:

> This asteroid contains trillions of dollars of platinum.

Write:

> This asteroid has elevated resource interest based on available physical or spectral indicators, but confidence remains limited without direct compositional measurements.

### Limitation

Resource Potential Score is an interest indicator, not a resource estimate.

## 4. Scientific Value Score

### Purpose

Scientific Value Score estimates how useful or interesting a target may be for research.

### Possible Input Fields

* Spectral type
* Size estimate
* Unusual orbital properties
* Data completeness
* Close approach opportunity
* Known classification

### First MVP Logic

A target receives a higher scientific value score if:

* Spectral type is known
* The target has unusual or useful properties
* It has an observation opportunity
* It helps represent an important asteroid class
* It has enough data to support interpretation

### Scientific Interpretation

Scientific value is not the same as commercial value.

A scientifically valuable asteroid may be useful for understanding solar system history, asteroid composition, planetary defense, or small-body dynamics.

## 5. Mission Difficulty Score

### Purpose

Mission Difficulty Score estimates simplified mission challenge.

This is separate from Total Score in the first MVP.

### Possible Input Fields

* Inclination
* Eccentricity
* Earth MOID
* Semi-major axis

### First MVP Logic

A target receives a higher difficulty score if:

* Inclination is high
* Eccentricity is high
* Earth MOID is large
* Semi-major axis is far from 1 AU

### Scientific Interpretation

This score helps explain why some targets may be less attractive even if they have resource or scientific interest.

### Limitation

Mission Difficulty Score is not a trajectory simulation and should not be treated as a replacement for mission design software.

## 6. Confidence Score

### Purpose

Confidence Score estimates how much trust should be placed in the ranking.

This is essential because many asteroid properties are uncertain, missing, estimated, or model-dependent.

### Possible Input Fields

* Presence of diameter estimate
* Presence of albedo
* Presence of spectral type
* Presence of close approach data
* Presence of orbital elements
* Data source
* Notes about uncertainty

### First MVP Logic

A target receives a higher confidence score if:

* More important fields are available
* Spectral type is known
* Diameter and albedo are available
* Close approach information is present
* Orbital data is complete
* Data source is clear

A target receives a lower confidence score if:

* Important fields are missing
* Resource interest is inferred from weak indicators
* Spectral type is unknown
* Diameter is estimated only from H magnitude
* Data source is unclear

### Scientific Interpretation

Confidence Score should affect how results are interpreted.

A high total score with low confidence should be treated cautiously.

Example:

> This asteroid ranks highly, but the confidence score is low because spectral type and albedo are missing.

## Output Interpretation

Each ranked asteroid should eventually include:

* Total score
* Category scores
* Confidence score
* Main reasons for ranking
* Main uncertainty flags
* Short scientific interpretation
* Warning against overclaiming resource value

## Example Interpretation Language

Good language:

> This target ranks highly because it has favorable simplified accessibility indicators, a useful close-approach opportunity, and moderate data confidence.

Good language:

> This asteroid has possible resource interest based on available spectral or physical indicators, but the ranking should be treated cautiously because direct compositional measurements are not available.

Bad language:

> This asteroid is worth billions.

Bad language:

> This asteroid is easy to mine.

Bad language:

> This asteroid is guaranteed to contain valuable metals.

## Known Limitations of the First Model

The first scoring model does not include:

* True delta-v calculations
* Launch window optimization
* Spacecraft propulsion constraints
* Detailed thermal modeling
* Rotation state
* Radar shape models
* Mass estimates with uncertainty propagation
* Regolith properties
* Sample return feasibility
* Legal or economic feasibility
* Extraction technology readiness
* Market demand
* Mission cost

These limitations are acceptable for the first MVP because the goal is screening and ranking, not mission approval.

## Future Improvements

Future versions may add:

* More rigorous orbital accessibility metrics
* Public delta-v estimates where available
* Automated ingestion from NASA/JPL databases
* Taxonomy-aware resource indicators
* Uncertainty propagation
* Observation-window filters
* Radar observability indicators
* Per-score explanation text
* Dashboard visualizations
* API endpoints
* Research citations for each scoring assumption

## Summary

The scoring model is a transparent first-pass asteroid ranking framework.

It helps identify targets that may be worth further study, while keeping uncertainty visible and avoiding unsupported claims about asteroid mining or resource value.
