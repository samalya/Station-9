![Station 9 — Methodology](../figures/section-banners/method.svg)

[Poster](../README.md) · [Data](../data/README.md) · [Method](../docs/upstream-method.md) · [Results](../docs/model-results-and-limitations.md) · [Sources](../docs/sources.md)

# Analysis

`Calculations.html` is the teammate's rendered calculation report with Station 9 styling applied (original report preserved separately; tables and calculation code unchanged). `calculation-excerpts.R` preserves its seven code chunks for inspection. These are not a complete runnable pipeline: the report references analysis/linkage.R, analysis/routing.R, analysis/models.R, analysis/scenarios.R, all_calls/prepare.R, operations/evidence.R, operations/tables/period_fit.csv, general/sites.csv, community/als.csv, the original routing graph and assets/impact.R. Obtain exact versions from Carlos, preserve provenance, then test the pipeline end to end.

The cleaned aggregate CSVs were transcribed from the rendered original report and its accompanying pitch. `verify_aggregates.py` independently checks the arithmetic in these exports; it cannot recreate the routing simulation from raw data.

## Reproduce the actual site choice

`python3 analysis/reproduce_site_selection.py` independently ranks the 45,317 eligible candidate score rows, verifies the 2022–24 aggregate winner, compares yearly McClintock and George totals, and recomputes ALS and busy-crew sensitivity outcomes. It reads recovered original model outputs, not hard-coded poster results. The saved console output is in `site_selection_results.txt`.

`python3 analysis/recover_model_outputs.py` regenerates the extended tables from the original dashboard stored in the separate local working-files folder. For other installations, supply it with `--source /path/to/Station\ 9.html`. The raw dashboard is deliberately not tracked. The ranking script works from the exported tables alone. None of these scripts reruns the raw dispatch linkage, graph-building, traffic calibration, or incident replay. Those remain pending the original inputs and upstream simulation source files.

## Recreate the result graphics

Run `python3 analysis/make_figures.py` with Matplotlib and NumPy installed. It regenerates the three PNGs in the poster palette from the documented model-output CSVs and the original Station 7 historical comparison aggregates. The original teammate exports are preserved outside the Git folder.
