# -*- coding: utf-8 -*-
"""聚合全量图为紧凑摘要（每文件一行），供入库与报告引用。"""
import csv
import collections
import sys

nodes = sys.argv[1] if len(sys.argv) > 1 else "data/nodes_toe_full.csv"
out = sys.argv[2] if len(sys.argv) > 2 else "data/nodes_toe_full_summary.csv"

agg = collections.defaultdict(lambda: collections.Counter())
with open(nodes, encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["kind"] != "claim":
            continue
        src = r["source"].split("::")[0]
        agg[src][r["status"]] += 1

rows = []
for src in sorted(agg):
    c = agg[src]
    total = sum(c.values())
    rows.append(
        dict(
            file=src,
            claims=total,
            proved=c["PROVED"],
            hollow=c["HOLLOW"],
            unbound=c["CLAIM"],
            coverage=round(c["PROVED"] / total, 4) if total else 0,
        )
    )
rows.sort(key=lambda r: -r["claims"])
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["file", "claims", "proved", "hollow", "unbound", "coverage"])
    w.writeheader()
    w.writerows(rows)
tot = sum(r["claims"] for r in rows)
pr = sum(r["proved"] for r in rows)
print("files:", len(rows), "| claims:", tot, "| proved:", pr, "| overall coverage:", round(pr / max(tot, 1), 4))
print("saved:", out)
