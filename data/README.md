![Station 9 — Data](../figures/section-banners/data.svg)

[Poster](../README.md) · **Data** · [Method](../docs/upstream-method.md) · [Results](../docs/model-results-and-limitations.md) · [Sources](../docs/sources.md)

# Data dictionary

All model results are estimates, not observed Station 9 outcomes. All final-model comparisons assume Station 8 opens and Station 3 relocates; the main all-call comparison includes regional aid. The ALS target comparison is separate and counts Tempe crews only.

| File | Level and meaning |
|---|---|
| 01_time_gains.csv | Rounded expected number of Jan–Oct 2025 emergencies gaining time at Southern & McClintock, per 304 calendar days. The categories overlap: at least 1 minute includes 2+ minutes. |
| 02_drive_times.csv | Weighted mean estimated drive times, seconds, only for the calls expected to gain at least 60 seconds at Southern & McClintock; percent shorter is relative to without Station 9. |
| 03_als_target.csv | Rounded modeled numbers of late (>7 minute) arrivals for the matched ALS cohort, before and after Station 9, for the three locations in the calculation report. |
| 04_candidate_comparison.csv | Selected street exits, total modeled minutes saved across 15,177 mapped emergencies, expected calls gaining at least 1 or 2 minutes (rounded), and additional matched ALS calls within 7 minutes. Blank = not tested, not zero. The two George-area exits are distinct. |
| 05_study_context.csv | Denominators, number of candidates, observed citywide ALS performance, and City's target. Do not add 15,177 and 7,195: the studies overlap. |

The citywide observed 82.2% is not the modeled no-Station-9 baseline. For the matched sample 1,057 of 7,195 are estimated late under the planned network; 909 with Station 9. 148/1,057 = 14.0% fewer late arrivals. No claim of citywide performance uplift or lives saved is warranted.

## Full model-output exports

The following tables are extracted directly from the original teammate dashboard, not from the rounded numbers in the poster. The export script is `analysis/recover_model_outputs.py`. Its manifest records the input file's SHA-256 and row counts. Addresses and incident-location blocks are not exported.

| File | Grain and meaning |
|---|---|
| 06_all_candidate_scores.csv | 45,317 eligible street exits plus one restricted comparison. ID, public street exit coordinates (longitude/latitude), street, departure access, total expected minutes saved, calls gaining ≥1 or ≥2 minutes, and other modeled scoring criteria. `eligible=False` is a restricted exit, not ranked. `prior_minutes` totals 2022–24; `no_move` assumes Station 3 stays. |
| 07_monthly_candidate_results.csv | 46 monthly records per selected candidate, Jan 2022–Oct 2025; sample count and estimated minutes/calls saved. |
| 08_als_scenario_results.csv | Candidate by response baseline; matched sample size, baseline percentage on time, percentage point improvement, expected additional calls on time. Use `base=Tempe` for main poster. |
| 09_busy_crew_sensitivity.csv | Tested scenario by candidate, with estimated minutes and operational outcomes. This is the distinct busier-crew replay; do not compare its absolute minutes directly with the main aggregate model. |
| 10_uniform_departure_penalties.csv | Departure-delay scenarios applied to candidate exits under Station 3 moves/stays; minutes and calls saved. |
| 11_model_validation_metrics.csv | Original report's prediction-error/calibration summaries. Error metrics come from teammate calculations, not a new fit. |
| 12_departure_access_sensitivity.csv | Alternate departures/arms and delay assumptions, scored as candidate road exits. |
| 13_call_type_and_time_band_results.csv | Selected sites by call type, time band and long-wait grouping; counts and estimated minutes saved. |
| 14_demand_growth_scenarios.csv | Selected candidates by growth zone, baseline and modeled demand increases. |
| 15_station7_observed.csv | Original Station 7 comparison graphic aggregates (2019 and 2020 alarm-to-arrival means, observed difference and 95% interval). Values transcribed from the supplied original graphic; no new causal effect estimate. |
| dashboard_export_manifest.json | Source-file hash, output row counts and fields not exported. |

Only candidate road-exit locations are included; the dashboard's address lookup and detailed incident grid were excluded. Data remain local until team publication and attribution review.
