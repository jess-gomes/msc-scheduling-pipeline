"""Derived whole-hour classification of resource-hour rows (Table 19).

Reads results/resource_hourly.csv.gz and assigns each row to exactly one
category, by precedence: conflict, indeterminate, production, changeover,
no_recorded_activity, mixed. Run from the project root.
"""

import gzip, csv
from collections import Counter

path = "results/resource_hourly.csv.gz"
tol = 1e-6
c = Counter()
with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        w = float(r["window_minutes"])
        s = float(r["setup_minutes"])
        p = float(r["production_window_minutes"])
        i = float(r["indeterminate_minutes"])
        k = float(r["conflict_minutes"])
        n = float(r["no_registered_activity_minutes"])
        if w <= tol:
            cat = "zero_window"
        elif k > tol:
            cat = "conflict"
        elif i > tol:
            cat = "indeterminate"
        elif abs(p - w) < tol:
            cat = "production"
        elif abs(s - w) < tol:
            cat = "changeover"
        elif abs(n - w) < tol:
            cat = "no_recorded_activity"
        else:
            cat = "mixed"
        c[cat] += 1
total = sum(c.values())
print("Total:", total)
for cat in ("conflict", "indeterminate", "production", "mixed", "changeover", "no_recorded_activity", "zero_window"):
    print(f"{cat:22s} {c[cat]:6d} {100*c[cat]/total:6.2f}%")