"""Arithmetic checks of published rounded aggregates, NOT full model validation."""
from pathlib import Path
import csv, math
root = Path(__file__).resolve().parents[1] / "data" / "processed"
def read(name):
    with (root / name).open(newline="") as f:
        return list(csv.DictReader(f))
g = read("01_time_gains.csv")
assert sum(int(r["expected_emergencies_rounded"]) for r in g[1:]) == int(g[0]["expected_emergencies_rounded"]) == 714
d = read("02_drive_times.csv")[0]
before, after = float(d["without_station9_seconds"]), float(d["with_station9_seconds"])
assert math.isclose(before - after, 104.46, abs_tol=.01)
assert math.isclose(100*(1-after/before), float(d["drive_reduction_percent"]), abs_tol=.02)
for r in read("03_als_target.csv"):
    before, after, gain = [int(r[k]) for k in ["late_without_station9","late_with_station9","additional_calls_on_time"]]
    assert before-after==gain
    assert math.isclose(100*gain/before,float(r["reduction_percent"]),abs_tol=.06)
sites = read("04_candidate_comparison.csv")
assert max(sites, key=lambda r:int(r["minutes_saved"]))["location"]=="Southern & McClintock"
assert int(sites[0]["minutes_saved"]) / 60 == 27.3
assert int(sites[0]["additional_als_calls_on_time"]) == 148
print("PASS — all aggregate arithmetic checks.")
