"""Independent implementation of the expected first-available-crew scoring kernel.

The final teammate calculation report describes conditional independent availability.
Inputs MUST be precomputed directed-road travel times, traffic factors, and availability
estimates. This does not generate routing matrices or infer availability from raw calls.
It is not the original Carlos Aude routing code or the event-based busy-crew replay.
"""
from dataclasses import dataclass
from math import isfinite, prod, isclose

@dataclass(frozen=True)
class Score:
    expected_minutes_saved: float
    expected_calls_1min: float
    expected_calls_2min: float

def first_available(old_travel_seconds, availability):
    """Probabilities of each existing unit being the first available, conditional
    on at least one being available. Independent busy probabilities are assumed."""
    if not old_travel_seconds or len(old_travel_seconds)!=len(availability):
        raise ValueError("Provide equally sized, nonempty travel and availability lists.")
    if any(not isfinite(t) or t<0 for t in old_travel_seconds):
        raise ValueError("Travel times must be finite and nonnegative.")
    if any(not 0<=p<=1 for p in availability): raise ValueError("Invalid availability probability.")
    normalizer = 1-prod(1-p for p in availability)
    if normalizer<=0: raise ValueError("No existing responder is ever available.")
    wait=1.0
    results=[]
    for i in sorted(range(len(old_travel_seconds)),key=old_travel_seconds.__getitem__):
        p=wait*availability[i]/normalizer
        results.append((old_travel_seconds[i],p))
        wait*=1-availability[i]
    assert isclose(sum(p for _,p in results),1.0,abs_tol=1e-9)
    return results

def score_call(old_travel_seconds,availability,new_travel_seconds,traffic_factor=1.0,call_weight=1.0,new_departure_seconds=0.0):
    """Score one destination/call using seconds, then aggregate scores across calls."""
    if not all(isfinite(x) for x in [new_travel_seconds,traffic_factor,call_weight,new_departure_seconds]) or min(new_travel_seconds,call_weight,new_departure_seconds)<0 or traffic_factor<=0:
        raise ValueError("Invalid travel time, traffic, delay, or call weight.")
    m=one=two=0.0
    for before,p in first_available(old_travel_seconds,availability):
        gain=max(0.0,(before-new_travel_seconds)*traffic_factor-new_departure_seconds)
        w=p*call_weight
        m+=gain*w/60
        one+=(gain>=60)*w
        two+=(gain>=120)*w
    return Score(m,one,two)

def sum_scores(scores):
    m=one=two=0.0
    for s in scores:
        m+=s.expected_minutes_saved;one+=s.expected_calls_1min;two+=s.expected_calls_2min
    return Score(m,one,two)
