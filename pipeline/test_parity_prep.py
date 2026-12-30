#!/usr/bin/env python3
"""Validate parity phase-1 data prep outputs. No site/ access."""
import json, os
D = os.path.join(os.path.dirname(__file__), "..", "parity-data")
BBOX = (-85.78, 42.05, -85.12, 42.58)

w = json.load(open(f"{D}/weather-stations.json"))
assert w["counts"]["stations_near"] == len(w["stations"]) == 188
assert w["counts"]["inside_bbox"] == 37
assert any(s["id"] == "USW00094815" for s in w["stations"])

p = json.load(open(f"{D}/photo-candidates.json"))
assert p["counts"]["candidates"] == len(p["items"]) == 137
assert all(i["rights_status"] == "check" for i in p["items"])  # none cleared

s = json.load(open(f"{D}/signage.json"))
assert s["counts"]["nodes"] == len(s["nodes"]) == 12146
assert s["counts"]["by_kind"]["highway=traffic_signals"] == 564
for n in s["nodes"]:
    assert BBOX[0] - 0.01 <= n["lon"] <= BBOX[2] + 0.01
    assert BBOX[1] - 0.01 <= n["lat"] <= BBOX[3] + 0.01
print("parity prep ALL OK: weather 188/37, photos 137 check, signage 12146")
