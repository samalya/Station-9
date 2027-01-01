"""Reproduce the decision from original output tables, without fitting to poster numbers.
Run: python3 analysis/reproduce_site_selection.py
This script does not replay the original 15,177 incidents.
"""
from pathlib import Path
import csv, math
from collections import defaultdict
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
def read(name):
    with (DATA/name).open(newline="") as f: return list(csv.DictReader(f))
def best(rows, metric): return max(rows,key=lambda r:float(r[metric]))
def main():
    candidates = [r for r in read("06_all_candidate_scores.csv") if r["eligible"]=="True"]
    assert len(candidates)==len(set(r["id"] for r in candidates))==45317
    names = {r["id"]:r["site_name"] for r in candidates}
    metrics={"minutes":"Total minutes saved", "one":"Calls gaining >=1 minute",
             "two":"Calls gaining >=2 minutes","slow":"Minutes saved on waits >=8 minutes",
             "prior_minutes":"Total minutes saved in 2022–24",
             "no_move":"Minutes saved if Station 3 stays"}
    summary=[]
    for metric,label in metrics.items():
        row=best(candidates,metric)
        summary.append((label,row["site_name"],float(row[metric])))
    assert best(candidates,"minutes")["id"] == best(candidates,"prior_minutes")["id"] == "n41638553"
    assert best(candidates,"no_move")["id"]=="n2974049890"
    selected=best(candidates,"minutes")
    print("Eligible street exits:",len(candidates))
    for label,name,v in summary: print(f"{label}: {name} ({v:,.2f})")
    print(f"Selected site: {float(selected['minutes'])/60:.2f} hours, "
          f"{round(float(selected['one']))} calls >=1 min, {round(float(selected['two']))} calls >=2 min.")
    assert round(float(selected["minutes"])/60,1)==27.3
    assert round(float(selected["one"]))==714 and round(float(selected["two"]))==254
    print("\nSensitivity: busy-crew scenario, ranked among the tested sites")
    busy=read("09_busy_crew_sensitivity.csv")
    for scenario,winner in [("reference","n41638553"),("east3","n41638553"),("east5","n330675445"),("delayed_move","n2974049890")]:
        win=best([r for r in busy if r["scenario"]==scenario],"minutes")
        assert win["site"]==winner,(scenario,win)
        print(scenario,":",names.get(win["site"],win["site"]),f"({float(win['minutes']):,.2f} minutes)")
    print("\nHistorical comparison of McClintock and George (two-way exit)")
    years=defaultdict(float)
    for row in read("07_monthly_candidate_results.csv"):
        years[(row["mm"][:4],row["id"])]+=float(row["minutes"])
    for yr in ("2022","2023","2024"):
        a,b=years[yr,"n41638553"],years[yr,"two_way"]
        assert a>b
        print(f"{yr}: {a:,.2f} vs {b:,.2f} minutes")
    als=next(r for r in read("08_als_scenario_results.csv") if r["base"]=="Tempe" and r["id"]=="n41638553")
    n,base_pct,gain=float(als["n"]),float(als["base_pct"]),float(als["calls"])
    late=n*(1-base_pct/100)
    print(f"\nALS: {round(late):,} late before, {round(late-gain):,} late after, "
          f"{round(gain)} additional on time ({gain/late:.1%} fewer late).")
    assert round(n)==7195 and round(late)==1057 and round(late-gain)==909 and round(gain)==148
    print("PASS — candidate rankings, historical comparison, sensitivity and ALS results reproduced from model output tables.")
if __name__=="__main__": main()
