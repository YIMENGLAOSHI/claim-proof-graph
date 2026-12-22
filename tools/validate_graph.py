#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_graph.py — C-003 覆盖率与双向一致性检验（零第三方依赖）。

预注册口径:
  绑定 := 主张存在 rel∈{SUPPORTS,REFUTES,DERIVES_FROM} 且对端 proof 状态∈{PROVED,PARTIAL} 的边
  覆盖率 := 绑定主张数 / 主张总数
  >0.80 -> SUPPORTED ; <0.50 -> REFUTED ; 其余 INCONCLUSIVE
  双向一致性: SUPPORTS/REFUTES 应有配对 DERIVES_FROM（反向）；未配对记 warning
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict

BIND_RELS = {"SUPPORTS", "REFUTES", "DERIVES_FROM"}
PROOF_OK = {"PROVED", "PARTIAL"}


def load_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items()}
                for r in csv.DictReader(f) if any((v or "").strip() for v in r.values())]


def validate(nodes, edges):
    by_id = {n["id"]: n for n in nodes if n.get("id")}
    claims = [n for n in nodes if n.get("kind") == "claim"]
    dangling = [e for e in edges if e.get("src") not in by_id or e.get("dst") not in by_id]

    bound = set()
    unpaired = []
    edge_set = {(e["src"], e["dst"], e["rel"]) for e in edges}

    for e in edges:
        src, dst, rel = e.get("src"), e.get("dst"), e.get("rel")
        if src not in by_id or dst not in by_id:
            continue
        s, d = by_id[src], by_id[dst]
        # claim <- proof (SUPPORTS/REFUTES) or claim -> proof (DERIVES_FROM)
        if s.get("kind") == "proof" and d.get("kind") == "claim" and rel in ("SUPPORTS", "REFUTES"):
            if s.get("status") in PROOF_OK:
                bound.add(dst)
            if (dst, src, "DERIVES_FROM") not in edge_set:
                unpaired.append(f"{src}-{rel}->{dst} 缺 DERIVES_FROM 配对")
        if s.get("kind") == "claim" and d.get("kind") == "proof" and rel == "DERIVES_FROM":
            if d.get("status") in PROOF_OK:
                bound.add(src)
            pair_found = ((dst, src, "SUPPORTS") in edge_set
                          or (dst, src, "REFUTES") in edge_set)
            if not pair_found:
                unpaired.append(f"{src}-DERIVES_FROM->{dst} 缺 SUPPORTS/REFUTES 配对")

    n_claims = len(claims)
    coverage = (len(bound) / n_claims) if n_claims else 0.0
    if coverage > 0.80:
        verdict = "SUPPORTED"
    elif coverage < 0.50:
        verdict = "REFUTED"
    else:
        verdict = "INCONCLUSIVE"

    return {
        "claims": n_claims,
        "bound_claims": sorted(bound),
        "bound_count": len(bound),
        "coverage": round(coverage, 4),
        "verdict": verdict,
        "dangling_edges": len(dangling),
        "unpaired_warnings": unpaired,
        "claim_boundary_locatable": n_claims > 0 and all(c.get("id", "").startswith("CLAIM-") for c in claims),
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--nodes", required=True)
    p.add_argument("--edges", required=True)
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    nodes = load_csv(args.nodes)
    edges = load_csv(args.edges)
    r = validate(nodes, edges)
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"C-003 sample: {r['verdict']} coverage={r['coverage']} "
              f"({r['bound_count']}/{r['claims']}) dangling={r['dangling_edges']} "
              f"unpaired_warnings={len(r['unpaired_warnings'])}")
        for w in r["unpaired_warnings"]:
            print(f"  warn: {w}")
    if r["dangling_edges"] or not r["claim_boundary_locatable"]:
        return 2
    return 0 if r["verdict"] == "SUPPORTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
