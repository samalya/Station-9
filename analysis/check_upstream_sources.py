"""Independent source-data audit. Fetches minimum fields, never exports incident IDs or addresses.
Network required; live ArcGIS snapshots may differ from the original study's files.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
import json
from bisect import bisect_left, bisect_right
ROOT=Path(__file__).resolve().parents[1]
ALS="https://services.arcgis.com/lQySeXwbBg53XWDi/arcgis/rest/services/1_01_ALS_Response_Time_(2025)/FeatureServer/0/query"
NFIRS="https://services.arcgis.com/XG15cJAlne2vxtgt/arcgis/rest/services/NFIRS_PDR_Light_Service_2025/FeatureServer/0/query"
NFIRS_WHERE="STATE = 'AZ' AND FDID = '08293' AND INC_DATE < DATE '2025-11-01'"
def get(base, **kw):
    with urlopen(base+"?"+urlencode({"f":"json", **kw}), timeout=60) as r:
        d=json.load(r)
    if d.get("error"):
        raise RuntimeError(d["error"])
    return d
def fetch(base, where, fields, oid):
    n=get(base,where=where,returnCountOnly="true")["count"]
    def page(offset):
        data=get(base,where=where,outFields=fields,returnGeometry="false",
                 orderByFields=oid+" ASC",resultOffset=offset,resultRecordCount=1000)
        return [r["attributes"] for r in data["features"]]
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows=[r for p in pool.map(page,range(0,n,1000)) for r in p]
    assert len(rows)==n, (base,n,len(rows))
    assert len({r[oid] for r in rows})==n
    return rows
def normal(s):
    try:return str(int(s))
    except (ValueError, TypeError):return None
def main():
    a=fetch(ALS,"1=1","ObjectId,FDID,Incident_Number,Dispatch_DateTime,Notification_DateTime,Arrival_DateTime","ObjectId")
    b=fetch(NFIRS,NFIRS_WHERE,"OBJECTID,FDID,INC_NO,INC_DATE,EXP_NO,ALARM,ARRIVAL","OBJECTID")
    # Count records and check candidate join keys. THIS DOES NOT reproduce Carlos's
    # original core/geocoding filters or exact incident matching.
    a10=[r for r in a if r["Dispatch_DateTime"] and datetime.fromtimestamp(r["Dispatch_DateTime"]/1000,timezone.utc).month<=10]
    bi={normal(r["INC_NO"]) for r in b}-{None}
    ai={normal(r["Incident_Number"]) for r in a10}-{None}
    # Explore observed rates using both plausible time origins. Do not substitute
    # these row-level rates for City metric 1.01 without its aggregation rules.
    def response_rate(origin):
        vals=[(r["Arrival_DateTime"]-r[origin])/1000 for r in a if r.get("Arrival_DateTime") is not None and r.get(origin) is not None and r["Arrival_DateTime"]>=r[origin]]
        return {"valid_rows":len(vals),"within_7min_rows":sum(t<=420 for t in vals),"within_7min_pct":round(100*sum(t<=420 for t in vals)/len(vals),3)}
    # Independent timestamp-linkage sensitivity. On a Jan 1 pilot, a seven-hour
    # shift from city UTC dispatch to NFIRS local-alarm times aligned the feeds.
    # Preset ±60s for both fields; also report ±30s and ±120s. No matching threshold
    # is chosen to reach the original 7,195 result. Greedy one-to-one, not the original linkage.
    ar=[r for r in a10 if r.get("Dispatch_DateTime") is not None and r.get("Arrival_DateTime") is not None]
    br=sorted((r["ALARM"]/1000,r["ARRIVAL"]/1000) for r in b if r.get("ALARM") is not None and r.get("ARRIVAL") is not None)
    starts=[x[0] for x in br]
    def timestamp_link(tolerance):
        edges=[]; possible=0; ambiguous=0
        for i,r in enumerate(ar):
            alarm=r["Dispatch_DateTime"]/1000-7*3600
            arrival=r["Arrival_DateTime"]/1000-7*3600
            candidates=[]
            for j in range(bisect_left(starts,alarm-tolerance),bisect_right(starts,alarm+tolerance)):
                aerr=abs(br[j][0]-alarm); berr=abs(br[j][1]-arrival)
                if berr<=tolerance:candidates.append((aerr+berr,i,j))
            possible+=bool(candidates); ambiguous+=len(candidates)>1;edges.extend(candidates)
        seen_i=set();seen_j=set()
        for _,i,j in sorted(edges):
            if i not in seen_i and j not in seen_j:seen_i.add(i);seen_j.add(j)
        return {"tolerance_seconds_each_timestamp":tolerance,"city_calls_with_candidate":possible,"ambiguous_city_calls":ambiguous,"greedy_one_to_one_matches":len(seen_i)}
    linkage=[timestamp_link(t) for t in (30,60,120)]
    report={"checked_at_utc":datetime.now(timezone.utc).isoformat(),
            "als_2025_rows":len(a),"als_jan_oct_rows_by_dispatch_utc":len(a10),
            "nfirs_tempe_jan_oct_rows_before_exposure_geocode_filters":len(b),
            "als_jan_oct_distinct_incident_numbers":len(ai),"nfirs_distinct_incident_numbers":len(bi),
            "intersection_distinct_normalized_numbers":len(ai&bi),
            "independent_timestamp_linkage":linkage,
            "dispatch_to_arrival_row_rate":response_rate("Dispatch_DateTime"),
            "notification_to_arrival_row_rate":response_rate("Notification_DateTime"),
            "caution":"Live source audit, not original sample reproduction. Time origin, incident-number/date alignment, core geography, deduplication, exposure, geocoding and crew-specific decisions may differ from the original study."}
    print(json.dumps(report,indent=2))
    (ROOT/"docs"/"upstream_source_check.json").write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__": main()
