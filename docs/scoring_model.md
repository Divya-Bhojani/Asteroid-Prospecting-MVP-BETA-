# Scoring Model

## Purpose

The scoring model converts asteroid data into explainable prospecting scores.

Each asteroid receives category scores that describe different reasons it may be interesting:

* Accessibility
* Close-approach opportunity
* Possible resource interest
* Scientific value
* Mission difficulty
* Data confidence

The model then combines selected category scores into a total prospecting score.

The purpose is to create a clear first-pass ranking system for near-Earth asteroid targets.

## Scoring Scale

Each score is measured from 0 to 100.

```text
0   = weak indicator
50  = moderate indicator
100 = strong indicator
```

The score does not represent certainty. It represents how strongly the available data supports that category within this simplified model.

## Total Score

The first MVP uses this weighted total score:

```text
Total Score =
0.30 * Accessibility Score
+ 0.20 * Close Approach Opportunity Score
+ 0.20 * Resource Potential Score
+ 0.15 * Scientific Value Score
+ 0.15 * Confidence Score
```

The weights are intentionally simple and can be changed later.

## Why These Weights?

Accessibility receives the highest weight because early target selection depends strongly on whether a target appears practical to observe, approach, or study.

Close-approach opportunity receives a strong weight because useful close approaches can create observation windows and increase target relevance.

Resource potential is important, but it is not allowed to dominate the score because public resource indicators are uncertain.

Scientific value is included because a target may be important even without strong resource interest.

Confidence is included because rankings based on complete data should be trusted more than rankings based on missing or weak data.

## Category 1: Accessibility Score

### What It Measures

Accessibility Score estimates how favorable an asteroid’s orbit looks using simplified orbital indicators.

It uses fields such as:

* Earth MOID
* Semi-major axis
* Eccentricity
* Inclination

### Why It Matters

An asteroid with an orbit more similar to Earth’s orbit may be more attractive for observation or future mission study.

Useful first indicators include:

* Small Earth MOID
* Low inclination
* Semi-major axis near 1 AU
* Lower or moderate eccentricity

### MVP Scoring Idea

A target should score higher if:

* `earth_moid_au` is small
* `inclination_deg` is low
* `semi_major_axis_au` is close to 1
* `eccentricity` is not extremely high

This is a screening score, not a full trajectory analysis.

## Category 2: Close Approach Opportunity Score

### What It Measures

Close Approach Opportunity Score estimates whether an asteroid has a useful close approach to Earth.

It uses fields such as:

* Close approach distance
* Close approach date

### Why It Matters

Close approaches can make an asteroid more useful for:

* Telescope observation
* Radar observation
* Photometry
* Spectroscopy
* Public interest
* Mission concept studies

### MVP Scoring Idea

A target should score higher if:

* `close_approach_distance_au` is small
* `close_approach_date` is available
* the close approach is within a useful planning window

This score is about opportunity, not guaranteed mission ease.

## Category 3: Resource Potential Score

### What It Measures

Resource Potential Score estimates possible resource interest using physical and spectral indicators.

It uses fields such as:

* Spectral type
* Albedo
* Estimated diameter
* Absolute magnitude H

### Why It Matters

Some asteroid types may be more interesting for future resource study.

Examples:

* C-type asteroids may be interesting for carbon-rich and volatile-related science.
* S-type asteroids may be interesting as silicate-rich bodies.
* M-type asteroids may be interesting as possible metal-rich candidates.
* B-type asteroids may be interesting as primitive carbonaceous objects.

### MVP Scoring Idea

A target may score higher if:

* spectral type is known
* spectral type is associated with broad resource interest
* estimated diameter is available
* albedo supports the physical interpretation
* the data is not too incomplete

The score should represent possible resource interest, not confirmed resource value.

## Category 4: Scientific Value Score

### What It Measures

Scientific Value Score estimates how valuable a target may be for research.

It uses fields such as:

* Spectral type
* Size
* Close approach opportunity
* Unusual orbital properties
* Known mission or observation relevance
* Data completeness

### Why It Matters

Asteroids are scientifically valuable for many reasons:

* Solar system formation
* Primitive material studies
* Planetary defense
* Small-body dynamics
* Surface evolution
* Sample-return relevance
* Binary asteroid studies

### MVP Scoring Idea

A target should score higher if:

* it has known spectral classification
* it has useful observation opportunities
* it belongs to an important asteroid class
* it has unusual or mission-relevant properties
* it has enough data for meaningful interpretation

## Category 5: Mission Difficulty Score

### What It Measures

Mission Difficulty Score gives a simplified estimate of relative mission challenge.

It uses fields such as:

* Inclination
* Eccentricity
* Earth MOID
* Semi-major axis

### Why It Matters

Two asteroids may both be interesting, but one may be much harder to study with a spacecraft.

A simplified difficulty score helps separate target interest from practical challenge.

### MVP Scoring Idea

A target should receive a higher difficulty score if:

* inclination is high
* eccentricity is high
* Earth MOID is large
* semi-major axis is far from 1 AU

Mission Difficulty Score is calculated separately in the first MVP so that it does not double-count accessibility inside the total score.

## Category 6: Confidence Score

### What It Measures

Confidence Score estimates how complete and trustworthy the data is for each asteroid.

It uses fields such as:

* Diameter availability
* Albedo availability
* Spectral type availability
* Close approach data availability
* Orbital data availability
* Data source clarity

### Why It Matters

A target with strong data should be interpreted differently from a target with many missing fields.

Confidence helps users understand whether a ranking is well-supported or uncertain.

### MVP Scoring Idea

A target should score higher if:

* important fields are present
* spectral type is known
* diameter is available
* albedo is available
* close approach data is available
* orbital fields are complete
* data source is clear

A target should score lower if:

* spectral type is missing
* albedo is missing
* diameter is missing
* close approach data is missing
* important values are estimated or unclear

## Output Columns

The ranked output table should eventually include:

* Name
* Designation
* Accessibility Score
* Close Approach Opportunity Score
* Resource Potential Score
* Scientific Value Score
* Mission Difficulty Score
* Confidence Score
* Total Score
* Main ranking reason
* Main uncertainty note

## Example Output Interpretation

Example profile language:

```text
Bennu ranks highly because it has strong scientific value, useful physical characterization, low Earth MOID, and possible carbonaceous resource interest. Its ranking is supported by relatively strong public data compared with less-characterized targets.
```

Another example:

```text
Mithra has possible resource interest because of its M-type classification, but confidence is reduced because supporting physical data is incomplete.
```

Another example:

```text
High Inclination Demo has some scientific interest, but its accessibility score is reduced because its inclination is high compared with other sample targets.
```

## First MVP Assumptions

The first model assumes:

* Lower Earth MOID is better for accessibility screening
* Lower inclination is generally better for simplified accessibility
* Semi-major axis closer to 1 AU is generally more Earth-like
* Very high eccentricity increases difficulty
* Known spectral type increases interpretability
* Available albedo and diameter improve confidence
* Close approaches improve observation opportunity
* Missing data should reduce confidence

These assumptions are simple but useful for building the first working model.

## Future Improvements

Future versions may add:

* More accurate orbital accessibility metrics
* Public delta-v estimates where available
* Taxonomy-specific resource scoring
* More detailed uncertainty handling
* Observation window filters
* Radar observability indicators
* Automated data ingestion
* Per-score explanation generation
* Dashboard visualizations
* API endpoints

## Summary

The scoring model is a transparent first-pass ranking framework.

It turns asteroid data into explainable scores, ranks near-Earth asteroid targets, and keeps confidence visible so users can understand both the ranking and the uncertainty behind it.
