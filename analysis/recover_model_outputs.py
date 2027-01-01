"""Export only aggregated model outputs from the teammate's offline dashboard.
No address directory, incident-level records, route geometry or personal data are exported.
This is a deterministic export of model outputs, not a rerun of the incident simulation.
"""
import csv, hashlib, json, argparse
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / "Station 9 - local files" / "Station 9.html"
OUT = ROOT / "data" / "processed"
NAMES = {
    "n41638553":"Southern & McClintock", "n330675445":"Apache & Price",
    "two_way":"George, two-way exit", "NW":"Priest & University",
    "farther":"George, restricted westbound exit", "n2974049890":"Baseline & Rural",
    "n2819230452":"Apache & McClintock", "n10239235360":"Southern, just west of George",
    "n7540955063":"Southern east of George", "n7280628405":"Southern & Price, east crossing",
    "n8527872986":"McClintock near Palmcroft",
}
def write_csv(name, rows):
    assert rows, name
    with (OUT / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE, help="Path to original offline teammate dashboard")
    source_path = parser.parse_args().source
    source = source_path.read_text()
    start = source.index("const D=") + len("const D=")
    data, _ = json.JSONDecoder().raw_decode(source[start:])
    # Map street index to a street label. Candidate coordinates are road exits, not calls.
    fields = data["fields"]
    assert len(data["scores"]) == 45318 and "addresses" in data
    candidates = []
    for raw in data["scores"]:
        r = dict(zip(fields, raw))
        r["street"] = data["streets"][r["street"]]
        r["site_name"] = NAMES.get(r["id"], r["street"])
        r["eligible"] = r["id"] != "farther"
        candidates.append(r)
    eligible = [r for r in candidates if r["eligible"]]
    assert len(eligible) == len({r["id"] for r in eligible}) == 45317
    # Retain the restricted case, explicitly marked ineligible, for comparison only.
    write_csv("06_all_candidate_scores.csv", candidates)
    for key, file in [
        ("months","07_monthly_candidate_results.csv"),
        ("als","08_als_scenario_results.csv"),
        ("summary","09_busy_crew_sensitivity.csv"),
        ("penalty","10_uniform_departure_penalties.csv"),
        ("robust_overall","11_model_validation_metrics.csv"),
        ("exits","12_departure_access_sensitivity.csv"),
        ("segments","13_call_type_and_time_band_results.csv"),
        ("growth","14_demand_growth_scenarios.csv"),
    ]:
        write_csv(file, data[key])
    manifest = {"source":"Carlos Aude's original teammate dashboard, Station 9.html",
                "source_sha256":hashlib.sha256(source_path.read_bytes()).hexdigest(),
                "eligible_candidates":45317,"excluded_from_ranking":"farther (restricted exit)",
                "table_counts":{k:len(data[k]) for k in ["scores","months","als","summary","penalty","robust_overall","exits","segments","growth"]},
                "excluded_fields":["addresses","cells","roads","aid","outline","stations","blocks","contact"],
                "note":"Model outputs exported from original dashboard; embedded numeric precision preserved. No raw incidence records are included."}
    (OUT/"dashboard_export_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
if __name__ == "__main__": main()
