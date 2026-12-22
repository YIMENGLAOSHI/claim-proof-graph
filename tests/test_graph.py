# -*- coding: utf-8 -*-
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES = os.path.join(ROOT, "data", "nodes_sample.csv")
EDGES = os.path.join(ROOT, "data", "edges_sample.csv")
TOOLS = os.path.join(ROOT, "tools")


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=ROOT)


class TestClaimProofGraph(unittest.TestCase):
    def test_build_graph_ok(self):
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "g.json")
            r = run([os.path.join(TOOLS, "build_graph.py"),
                     "--nodes", NODES, "--edges", EDGES, "--out", out])
            self.assertEqual(r.returncode, 0, r.stderr)
            g = json.load(open(out, encoding="utf-8"))
            self.assertGreaterEqual(g["stats"]["claims"], 10)
            self.assertEqual(g["stats"]["dangling_edges"], 0)

    def test_c003_supported_on_sample(self):
        r = run([os.path.join(TOOLS, "validate_graph.py"),
                 "--nodes", NODES, "--edges", EDGES, "--json"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["verdict"], "SUPPORTED")
        self.assertGreater(d["coverage"], 0.80)
        self.assertTrue(d["claim_boundary_locatable"])

    def test_dangling_edge_detected(self):
        with tempfile.TemporaryDirectory() as td:
            n = os.path.join(td, "n.csv")
            e = os.path.join(td, "e.csv")
            open(n, "w", encoding="utf-8").write(
                "id,kind,title,source,status\nCLAIM-1,claim,t,s,CLAIM\nPROOF-1,proof,t,s,PROVED\n")
            open(e, "w", encoding="utf-8").write(
                "src,dst,rel,strength\nPROOF-1,CLAIM-1,SUPPORTS,hard\n"
                "CLAIM-1,PROOF-1,DERIVES_FROM,hard\n"
                "PROOF-1,CLAIM-NOPE,SUPPORTS,hard\n")
            r = run([os.path.join(TOOLS, "validate_graph.py"),
                     "--nodes", n, "--edges", e, "--json"])
            self.assertEqual(r.returncode, 2)
            d = json.loads(r.stdout)
            self.assertEqual(d["dangling_edges"], 1)

    def test_unpaired_warning(self):
        with tempfile.TemporaryDirectory() as td:
            n = os.path.join(td, "n.csv")
            e = os.path.join(td, "e.csv")
            open(n, "w", encoding="utf-8").write(
                "id,kind,title,source,status\nCLAIM-1,claim,t,s,CLAIM\nPROOF-1,proof,t,s,PROVED\n")
            open(e, "w", encoding="utf-8").write(
                "src,dst,rel,strength\nPROOF-1,CLAIM-1,SUPPORTS,hard\n")
            r = run([os.path.join(TOOLS, "validate_graph.py"),
                     "--nodes", n, "--edges", e, "--json"])
            d = json.loads(r.stdout)
            self.assertEqual(len(d["unpaired_warnings"]), 1)

    def test_low_coverage_refuted(self):
        with tempfile.TemporaryDirectory() as td:
            n = os.path.join(td, "n.csv")
            e = os.path.join(td, "e.csv")
            rows = ["id,kind,title,source,status"]
            for i in range(6):
                rows.append(f"CLAIM-{i},claim,t,s,CLAIM")
            rows.append("PROOF-1,proof,t,s,PROVED")
            open(n, "w", encoding="utf-8").write("\n".join(rows) + "\n")
            open(e, "w", encoding="utf-8").write(
                "src,dst,rel,strength\nPROOF-1,CLAIM-0,SUPPORTS,hard\n"
                "CLAIM-0,PROOF-1,DERIVES_FROM,hard\n")
            r = run([os.path.join(TOOLS, "validate_graph.py"),
                     "--nodes", n, "--edges", e, "--json"])
            d = json.loads(r.stdout)
            self.assertEqual(d["verdict"], "REFUTED")
            self.assertLess(d["coverage"], 0.50)

    def test_mermaid_export(self):
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "g.mmd")
            r = run([os.path.join(TOOLS, "export_mermaid.py"),
                     "--nodes", NODES, "--edges", EDGES, "--out", out])
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("graph LR", open(out, encoding="utf-8").read())


if __name__ == "__main__":
    unittest.main()
