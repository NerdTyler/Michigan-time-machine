#!/usr/bin/env python3
"""Tests for wiki-regions machinery: new_region scaffold + proposals.

Run: python3 pipeline/test_wiki_regions.py   (no network)
"""
import copy, json, os, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import new_region
import proposals

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures", "proposals")


class TestPlan(unittest.TestCase):
    def test_bbox_from_center(self):
        bbox = new_region.bbox_from_center(42.646, -85.292, 3.0)
        w, s, e, n = bbox
        self.assertLess(w, -85.292); self.assertGreater(e, -85.292)
        self.assertLess(s, 42.646); self.assertGreater(n, 42.646)

    def test_parse_bbox_rejects_unordered(self):
        with self.assertRaises(ValueError):
            new_region.parse_bbox("-85.2,42.6,-85.3,42.5")

    def test_plan_estimates(self):
        p = new_region.plan("Hastings", (-85.331, 42.619, -85.253, 42.673))
        est = p["estimates"]
        self.assertGreater(est["area_km2"], 20)
        self.assertGreaterEqual(est["aerial_chunks_2km_1024px"], 9)
        self.assertTrue(est["microsoft_quadkeys_z9"])
        self.assertEqual(p["origin"]["lat"], 42.646)
        self.assertEqual(p["warnings"], [])

    def test_plan_warns_outside_michigan(self):
        p = new_region.plan("Nowhere", (-100.0, 40.0, -99.9, 40.1))
        self.assertTrue(p["warnings"])


class TestScaffold(unittest.TestCase):
    def test_scaffold_and_validate(self):
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "hastings")
            bbox = new_region.bbox_from_center(42.646, -85.292, 3.0)
            new_region.scaffold("Hastings", bbox, out, ["Hastings"])
            for rel in ("region.json", "site/data/manifest.json",
                        "REFERENCES.md", "CHECKPOINT.md",
                        "CONTRIBUTOR-CHECKLIST.md", "validate_region.py",
                        "proposals/README.md"):
                self.assertTrue(os.path.exists(os.path.join(out, rel)), rel)
            man = json.load(open(os.path.join(out, "site/data/manifest.json")))
            self.assertEqual(man["counts"]["buildings"], 0)
            self.assertEqual(man["regions"]["hastings"]["status"],
                             "scaffolded, not baked")
            self.assertEqual(new_region.validate_scaffold(out), 0)

    def test_scaffold_refuses_nonempty(self):
        with tempfile.TemporaryDirectory() as td:
            with open(os.path.join(td, "x.txt"), "w") as f:
                f.write("x")
            with self.assertRaises(SystemExit):
                new_region.scaffold("Hastings",
                                    new_region.bbox_from_center(42.646, -85.292, 3),
                                    td)


class TestProposals(unittest.TestCase):
    def setUp(self):
        self.sample = json.load(open(os.path.join(
            FIXTURES, "sample-ransom-library-year.json")))

    def test_fixtures_valid(self):
        for name in sorted(os.listdir(FIXTURES)):
            p = json.load(open(os.path.join(FIXTURES, name)))
            self.assertEqual(proposals.validate_proposal(p), [], name)
            self.assertTrue(p["sample"], name)

    def test_documented_requires_citation(self):
        p = copy.deepcopy(self.sample)
        p["confidence_tier"] = "documented"
        errs = proposals.validate_proposal(p)
        self.assertTrue(any("documented" in e for e in errs), errs)

    def test_anonymous_rejected(self):
        p = copy.deepcopy(self.sample)
        p["contributor"] = {"name": ""}
        self.assertTrue(proposals.validate_proposal(p))

    def test_basis_required(self):
        p = copy.deepcopy(self.sample)
        p["basis"] = "trust me"
        self.assertTrue(proposals.validate_proposal(p))

    def test_personal_data_tripwire(self):
        p = copy.deepcopy(self.sample)
        p["basis"] += " Call the owner at 555-123-4567 for details."
        errs = proposals.validate_proposal(p)
        self.assertTrue(any("tripwire" in e for e in errs), errs)

    def test_nsec_tripwire(self):
        p = copy.deepcopy(self.sample)
        p["basis"] += " key nsec1qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq"
        self.assertTrue(proposals.validate_proposal(p))

    def test_revert_requires_link(self):
        p = copy.deepcopy(self.sample)
        p["kind"] = "revert"
        self.assertTrue(proposals.validate_proposal(p))

    def test_list_hides_samples_by_default(self):
        rows = proposals.load_proposals(FIXTURES)
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(p["sample"] for _, p, _ in rows))


if __name__ == "__main__":
    unittest.main(verbosity=2)
