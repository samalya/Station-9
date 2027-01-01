# Station 9

**Where to Build Fire Station 9**

A Helping Hand · Carlos Aude & Samalya Thenuwara · Data4Good 2026

<a href="deliverables/Station-9.mp4"><img src="figures/station-9-film-preview.gif" alt="Animated preview of our location search and recommendation. Open the full 5-minute film." width="100%"></a>

**[▶ Full film](deliverables/Station-9.mp4)** &nbsp; · &nbsp; **[Poster PDF](deliverables/A%20Helping%20Hand%20-%20Poster.pdf)** &nbsp; · &nbsp; **[Results](docs/model-results-and-limitations.md)** &nbsp; · &nbsp; **[Data](data/README.md)** &nbsp; · &nbsp; **[Methods](docs/upstream-method.md)**

## Help could arrive sooner

Tempe's goal is to respond to advanced life support (ALS) calls within seven minutes at least 90% of the time. In 2025, it met that goal about 82% of the time. Where could a ninth fire station make the greatest difference?

**Southern Avenue & McClintock Drive** saves the most driving time across the emergencies we modeled.

| **714** | **1:44** | **148** |
| :---: | :---: | :---: |
| calls reached at least one minute sooner | average drive time saved among those calls | more matched ALS calls within seven minutes |

![Modeled impact: 5:03 to 3:19 average drive time for 714 calls; 1,057 to 909 late ALS arrivals in the matched sample.](figures/impact.png)

## The competition poster

[Download the full poster PDF](deliverables/A%20Helping%20Hand%20-%20Poster.pdf) · [Download the portfolio film (MP4, 91 MiB)](deliverables/Station-9.mp4)

<details>
<summary><strong>Expand the full competition poster</strong></summary>

[![Full Station 9 poster showing the proposed location, analysis, validation, implementation and team.](figures/station-9-poster.png)](deliverables/A%20Helping%20Hand%20-%20Poster.pdf)

</details>

## How we found it

We evaluated **45,317** eligible street exits using **15,177** mapped emergencies from January–October 2025, real roads, typical traffic and estimated crew availability. For the seven-minute target we used a separate matched sample of **7,195** ALS calls. The recommended site produced 27.3 modeled hours of driving time saved.

The site is not an unconditional recommendation. A five-second departure delay at McClintock changes the preferred tested location to Apache & Price; George Drive performs better for some alternative objectives. The simulation assumes Station 8 opens and Station 3 relocates as proposed.

[Explore the candidate trade-offs](figures/frontier-print.png) · [Station 7 historical comparison](figures/station7.png) · [Assumptions and limitations](docs/model-results-and-limitations.md)

## Reproduce the analysis

| Dataset | Contents |
| :--- | :--- |
| [Candidate scores](data/processed/06_all_candidate_scores.csv) | 45,317 eligible exits and one ineligible comparison |
| [Candidate comparison](data/processed/04_candidate_comparison.csv) | Proposed site and alternatives |
| [ALS outcomes](data/processed/08_als_scenario_results.csv) | Modeled seven-minute performance |
| [Historical results](data/processed/07_monthly_candidate_results.csv) | Monthly results for selected sites, 2022–25 |
| [Sensitivity tests](data/processed/09_busy_crew_sensitivity.csv) | Busy-crew operational scenarios |

[All 15 datasets and data dictionary](data/README.md) · [Calculation report](analysis/Calculations.html)

Run with Python 3 (standard library only):

```bash
python3 analysis/reproduce_site_selection.py
python3 analysis/verify_aggregates.py
```

[Upstream methodology](docs/upstream-method.md) · [Reproduced results](analysis/site_selection_results.txt) · [Independent source audit](docs/upstream_source_check.json)

These scripts reproduce candidate selection from the original model outputs and audit the underlying public sources. They do not recreate the original incident-level routing, traffic calibration or crew replay. No patient addresses or raw incident records are included. All estimated improvements are scenario results, not observed outcomes.

## Sources

City of Tempe (CC BY 4.0), U.S. Fire Administration / NFIRS, © OpenStreetMap contributors (ODbL), U.S. Census Bureau, and U.S. Geological Survey. [Complete source inventory](docs/sources.md).
