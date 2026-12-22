#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_graph.py — 节点/边台账 -> 图 JSON 与统计。零第三方依赖。"""
from __future__ import annotations

import argparse
import csv
import json
import sys


def load_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items()}
                for r in csv.DictReader(f) if any((v or "").strip() for v in r.values())]


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--nodes", required=True)
    p.add_argument("--edges", required=True)
    p.add_argument("--out", default="data/graph.json")
    args = p.parse_args(argv)

    nodes = load_csv(args.nodes)
    edges = load_csv(args.edges)
    ids = {n["id"] for n in nodes if n.get("id")}
    dangling = [e for e in edges
                if e.get("src") not in ids or e.get("dst") not in ids]

    graph = {
        "schema": "claim-proof-graph/0.1",
        "nodes": nodes,
        "edges": edges,
        "stats": {
            "nodes": len(nodes),
            "edges": len(edges),
            "claims": sum(1 for n in nodes if n.get("kind") == "claim"),
            "proofs": sum(1 for n in nodes if n.get("kind") == "proof"),
            "dangling_edges": len(dangling),
        },
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(graph, f, ensure_ascii=False, indent=2)
    print(f"OK nodes={len(nodes)} edges={len(edges)} dangling={len(dangling)} -> {args.out}")
    return 1 if dangling else 0


if __name__ == "__main__":
    raise SystemExit(main())
