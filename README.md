# Station 9

**Where should Tempe build its ninth fire station?**

A Helping Hand · Carlos Aude & Samalya Thenuwara · Data4Good 2026

[**WATCH THE FILM**](deliverables/Station-9.mp4) &nbsp; | &nbsp; [**VIEW THE POSTER**](deliverables/A%20Helping%20Hand%20-%20Poster.pdf) &nbsp; | &nbsp; [**RESULTS**](docs/model-results-and-limitations.md) &nbsp; | &nbsp; [**DATA**](data/README.md) &nbsp; | &nbsp; [**METHODS**](docs/upstream-method.md)

[![Animated film preview: testing routes and selecting Southern and McClintock. Click to open the full 5:29 video.](figures/station-9-film-preview.gif)](deliverables/Station-9.mp4)

[Open the full film (MP4, 91 MiB)](deliverables/Station-9.mp4) · [Download the full poster (PDF)](deliverables/A%20Helping%20Hand%20-%20Poster.pdf)

[![Station 9 competition poster. Southern and McClintock is the modeled recommendation; a planned ninth station could reach 714 calls at least one minute sooner and bring 148 additional matched ALS calls within seven minutes. The poster explains the seven steps of the analytics framework, alternative sites, validation, limitations and proposed deployment.](figures/station-9-poster.png)](deliverables/A%20Helping%20Hand%20-%20Poster.pdf)

---

## The finding

We evaluated **45,317** eligible street exits across Tempe using **15,177** mapped emergencies from January–October 2025. Southern Avenue & McClintock Drive saves the most total driving time in the model. For the roughly 714 calls reached at least a minute sooner, the average modeled drive falls from 5:03 to 3:19. In a separate 7,195-call matched ALS evaluation, 148 additional calls meet the seven-minute target (14% fewer modeled late arrivals).

This is a scenario, not an observed outcome. It assumes Station 8 opens and Station 3 relocates. A five-second departure delay at McClintock changes the preferred tested location to Apache & Price; George Drive performs better for certain alternative objectives.

## Data

| Dataset | Contents |
| :--- | :--- |
| [Candidate scores](data/processed/06_all_candidate_scores.csv) | All 45,317 eligible street exits and one explicitly ineligible comparison |
| [Candidate comparison](data/processed/04_candidate_comparison.csv) | Proposed site and alternatives |
| [ALS outcomes](data/processed/08_als_scenario_results.csv) | Modeled seven-minute performance |
| [Historical results](data/processed/07_monthly_candidate_results.csv) | Monthly results for selected sites, 2022–25 |
| [Sensitivity tests](data/processed/09_busy_crew_sensitivity.csv) | Busy-crew operational scenarios |

[All 15 datasets and their dictionary](data/README.md) · [Calculation report](analysis/Calculations.html)

## Figures

[Modeled impact](figures/impact.png) · [Candidate trade-offs](figures/frontier-print.png) · [Station 7 historical comparison](figures/station7.png)

## Methods and code

Run the model-output analysis using Python 3 (standard library only):

```bash
python3 analysis/reproduce_site_selection.py
python3 analysis/verify_aggregates.py
```

To check the live public source data separately (internet required):

```bash
python3 analysis/check_upstream_sources.py
```

[Upstream data and methodology](docs/upstream-method.md) · [Reproduced results](analysis/site_selection_results.txt) · [Independent source audit](docs/upstream_source_check.json) · [Model assumptions and limitations](docs/model-results-and-limitations.md)

The independent scripts reproduce candidate selection from the original model outputs and check the upstream records. The exact incident-level routing, traffic calibration, and crew replay cannot yet be rerun from this repository. No incident addresses or raw competition records are included.

## Sources

City of Tempe (CC BY 4.0), U.S. Fire Administration / NFIRS, © OpenStreetMap contributors (ODbL), U.S. Census Bureau, and U.S. Geological Survey. See the [complete source inventory](docs/sources.md).
