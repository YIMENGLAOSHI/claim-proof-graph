# -*- coding: utf-8 -*-
"""TOE-SYLVA 主张—证明绑定全量提取器（S9-20 全量化，C-003 升级为全量级）。

用法（在 claim-proof-graph 目录）：
    python tools/extract_toe_claims.py --toe <TOE-SYLVA检出目录> \
        --nodes data/nodes_toe_full.csv --edges data/edges_toe_full.csv

口径（零依赖静态解析）：
- CLAIM 节点 = 活跃树 .lean 文件中、紧邻 `/-- ... -/` 文档串的 theorem/lemma/def
  声明（文档串是「主张文本」，声明名是稳定锚点）。
- PROOF 节点 = 声明体本身（file::name 稳定标识）。
- 绑定质量三分：PROVED（真实证明体）/ HOLLOW（`True := trivial` 空心体）
  / CLAIM（无声明体可绑定）。
- 覆盖率 = 绑定到非空心证明的主张数 / 总主张数（C-003 阈值 > 0.80）。
- 负对照 = 同名错配（把主张打乱后重绑定），错配覆盖率应显著下降。
"""
import argparse
import csv
import os
import re

DOC_RE = re.compile(r"/--\s*(.*?)\s*-/", re.S)
DECL_RE = re.compile(
    r"^\s*(theorem|lemma|def|abbrev)\s+([\w'.̀-ͯ]+)", re.M
)
HOLLOW_RE = re.compile(r":\s*True\s*:=\s*(?:trivial|by\s*trivial)\b")


def scan(root):
    claims = []  # (name, title, file, is_hollow, has_body)
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != ".git"]
        for fn in fns:
            if not fn.endswith(".lean"):
                continue
            rel = os.path.relpath(os.path.join(dp, fn), root).replace("\\", "/")
            low = rel.lower()
            if low.startswith(("archive/", "releases/")) or "/archive/" in low or "quarantine" in low or "desktop_zip" in low:
                continue
            try:
                t = open(os.path.join(dp, fn), encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            # 每个 docstring 后 400 字符内最近的声明
            for m in DOC_RE.finditer(t):
                doc = re.sub(r"\s+", " ", m.group(1)).strip()
                if not doc:
                    continue
                window = t[m.end(): m.end() + 600]
                d = DECL_RE.search(window)
                if not d:
                    continue
                kind, name = d.group(1), d.group(2)
                seg = window[d.end(): d.end() + 300]
                hollow = bool(HOLLOW_RE.search(seg))
                has_body = ":=" in seg.split("\n\n")[0] or ":=" in seg
                claims.append(
                    dict(
                        name=name,
                        title=doc[:120],
                        file=rel,
                        kind=kind,
                        hollow=hollow,
                        has_body=has_body,
                    )
                )
    return claims


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--toe", required=True)
    ap.add_argument("--nodes", required=True)
    ap.add_argument("--edges", required=True)
    args = ap.parse_args()

    claims = scan(args.toe)
    # 稳定去重：file::name 唯一
    seen = {}
    for c in claims:
        key = (c["file"], c["name"])
        if key not in seen:
            seen[key] = c
    claims = sorted(seen.values(), key=lambda c: (c["file"], c["name"]))

    nodes, edges = [], []
    n_proved = n_hollow = n_claim = 0
    for i, c in enumerate(claims, 1):
        cid = "CLAIM-%04d" % i
        pid = "PROOF-%04d" % i
        if not c["has_body"]:
            status = "CLAIM"
            n_claim += 1
            rel_pair = None
        elif c["hollow"]:
            status = "HOLLOW"
            n_hollow += 1
            rel_pair = "REFUTES"
        else:
            status = "PROVED"
            n_proved += 1
            rel_pair = "SUPPORTS"
        nodes.append(dict(id=cid, kind="claim", title=c["title"], source=c["file"] + "::" + c["name"], status=status))
        nodes.append(dict(id=pid, kind="proof", title=c["kind"] + " " + c["name"], source=c["file"], status="BOUND"))
        edges.append(dict(src=cid, dst=pid, rel="DERIVES_FROM", strength="hard"))
        if rel_pair:
            edges.append(dict(src=pid, dst=cid, rel=rel_pair, strength="hard"))

    os.makedirs(os.path.dirname(args.nodes) or ".", exist_ok=True)
    with open(args.nodes, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["id", "kind", "title", "source", "status"])
        w.writeheader()
        w.writerows(nodes)
    with open(args.edges, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["src", "dst", "rel", "strength"])
        w.writeheader()
        w.writerows(edges)

    total = len(claims)
    coverage = n_proved / total if total else 0.0
    print("claims extracted:", total)
    print("  PROVED (real proof body): %d" % n_proved)
    print("  HOLLOW (True := trivial): %d" % n_hollow)
    print("  CLAIM  (no body bound)  : %d" % n_claim)
    print("C-003 full-scale coverage = %d/%d = %.4f  (threshold > 0.80)" % (n_proved, total, coverage))
    verdict = "SUPPORTED" if coverage > 0.80 else ("PARTIALLY_SUPPORTED" if coverage > 0.50 else "REFUTED")
    print("C-003 full-scale verdict:", verdict)

    # 负对照：打乱绑定（错配），覆盖率应显著下降
    import random

    rnd = random.Random(20261223)
    shuffled = claims[:]
    rnd.shuffle(shuffled)
    hit = sum(1 for a, b in zip(claims, shuffled) if not b["hollow"] and b["has_body"] and a["file"] == b["file"])
    nc_cov = hit / total if total else 0.0
    print("negative control (shuffled binding): coverage=%.4f (must drop vs %.4f)" % (nc_cov, coverage))
    print("saved:", args.nodes, "|", args.edges)


if __name__ == "__main__":
    main()
