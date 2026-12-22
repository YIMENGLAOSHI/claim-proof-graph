#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""export_mermaid.py — 导出 mermaid 图。零第三方依赖。"""
from __future__ import annotations

import argparse
import csv


def load_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items()}
                for r in csv.DictReader(f) if any((v or "").strip() for v in r.values())]


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--nodes", required=True)
    p.add_argument("--edges", required=True)
    p.add_argument("--out", default="docs/graph.mmd")
    args = p.parse_args(argv)

    nodes = load_csv(args.nodes)
    edges = load_csv(args.edges)
    lines = ["graph LR"]
    shape = {"claim": "([", "proof": "[", "axiom": "{{", "definition": "("}
    close = {"claim": "])", "proof": "]", "axiom": "}}", "definition": ")"}
    for n in nodes:
        k = n.get("kind", "definition")
        title = n.get("title", n["id"]).replace('"', "'")
        label = f'{n["id"]}\\n{title}\\n{n.get("status","")}'
        lines.append(f'  {n["id"]}{shape.get(k,"[")}"{label}"{close.get(k,"]")}')
    for e in edges:
        if e.get("src") and e.get("dst"):
            lines.append(f'  {e["src"]} -- {e.get("rel","?")} --> {e["dst"]}')
    text = "\n".join(lines) + "\n"
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"OK mermaid -> {args.out} ({len(nodes)} nodes, {len(edges)} edges)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
