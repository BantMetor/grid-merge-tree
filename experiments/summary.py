"""Verify trace alignment and print the paper's per-layout trial medians."""
import csv
from itertools import product
from pathlib import Path
from statistics import median

with Path(__file__).with_name("results.csv").open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
layouts = ("gmt","dyadic","kd")
families = ("diagonal","needle","double","layers","noise","tiles","shuffle")
sizes = [4**j for j in range(5,10)]
by_trace = {}
for r in rows:
    key = r["family"],int(r["n"]),int(r["trial"])
    assert r["layout"] not in by_trace.setdefault(key,{})
    by_trace[key][r["layout"]] = r
    assert float(r["mean_visits"]) <= 4*int(r["prefix_max"])-3
    assert 1 <= int(r["term_lower"]) <= int(r["prefix_max"])
    assert int(r["nodes"]) <= 2*int(r["n"])-1
assert set(by_trace) == set(product(families,sizes,range(3)))
for group in by_trace.values():
    assert set(group) == set(layouts)
    assert len({r["checksum"] for r in group.values()}) == 1

def values(f,n,field):
    return [median(float(by_trace[f,n,i][name][field]) for i in range(3)) for name in layouts]

if __name__ == "__main__":
    print(f"{len(rows)} rows, {len(by_trace)} matching traces. Layouts: GMT, dyadic, kd.")
    for n in sizes:
        print("n =", n)
        for f in families:
            stats = [" ".join(f"{x:.2f}" for x in values(f,n,key))
                     for key in ("prefix_max","term_lower","mean_visits","build_ms","us_per_op")]
            print(f.ljust(10)," | ".join(stats))
