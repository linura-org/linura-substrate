"""Adversarial tests of the P00 evidence interpretation, using synthetic records."""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("phase_readiness", ROOT / "tools/phase_readiness.py")
PHASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PHASE)


class PhaseEvidence(unittest.TestCase):
    def setUp(self):
        self.head, self.merged, tree = "a" * 40, "b" * 40, "c" * 40
        self.pr = {"number": 1, "merged": True, "state": "closed",
                   "base": {"repo": {"full_name": PHASE.REPO}, "ref": "main"},
                   "head": {"repo": {"full_name": PHASE.REPO}, "sha": self.head},
                   "merged_by": {"login": PHASE.MAINTAINER}, "merge_commit_sha": self.merged}
        self.head_commit = {"sha": self.head, "commit": {"tree": {"sha": tree}},
                            "parents": [{"sha": PHASE.FOUNDATION_BASE}]}
        self.merge_commit = {"sha": self.merged, "commit": {"tree": {"sha": tree}}}
        self.run = {"head_sha": self.head, "event": "pull_request",
                    "path": ".github/workflows/ci.yml", "status": "completed",
                    "conclusion": "success", "repository": {"full_name": PHASE.REPO},
                    "run_attempt": 1, "id": 123}
        self.jobs = [
            {"name": name, "status": "completed", "conclusion": "success", "run_id": 123,
             "steps": [{"name": s, "conclusion": "success"} for s in steps]}
            for name, steps in [
                ("canonical-check", ["Verify exact revision", "Independent source preflight",
                                     "Canonical foundation checks"]),
                ("merge-candidate-check", ["Verify merge candidate revision", "Merge candidate source preflight",
                                           "Merge candidate foundation checks"])]
        ]
        self.graph = [{"id": "P00", "depends_on": []},
                      {"id": "P01", "depends_on": ["P00"]},
                      {"id": "P02", "depends_on": ["P01"]}]

    def test_complete(self):
        self.assertEqual(PHASE.verify_pr(self.pr, self.head_commit, self.merge_commit),
                         (self.head, self.merged))
        self.assertEqual(PHASE.verify_run(self.run, self.jobs, self.head, "pull_request"), 123)
        self.assertEqual(PHASE.ready(self.graph, {"P00"}), ["P01"])

    def test_missing_merge(self):
        self.pr["merged"] = False
        with self.assertRaisesRegex(ValueError, "maintainer-accepted"):
            PHASE.verify_pr(self.pr, self.head_commit, self.merge_commit)

    def test_stale_commit(self):
        self.head_commit["sha"] = "d" * 40
        with self.assertRaisesRegex(ValueError, "stale commit"):
            PHASE.verify_pr(self.pr, self.head_commit, self.merge_commit)

    def test_different_merge_tree(self):
        self.merge_commit["commit"]["tree"]["sha"] = "d" * 40
        with self.assertRaisesRegex(ValueError, "merged tree"):
            PHASE.verify_pr(self.pr, self.head_commit, self.merge_commit)

    def test_unapproved_merge_actor(self):
        self.pr["merged_by"]["login"] = "someone-else"
        with self.assertRaisesRegex(ValueError, "maintainer-accepted"):
            PHASE.verify_pr(self.pr, self.head_commit, self.merge_commit)

    def test_missing_job(self):
        with self.assertRaisesRegex(ValueError, "required job"):
            PHASE.verify_run(self.run, self.jobs[:1], self.head, "pull_request")

    def test_stale_ci(self):
        self.run["head_sha"] = "d" * 40
        with self.assertRaisesRegex(ValueError, "exact-source"):
            PHASE.verify_run(self.run, self.jobs, self.head, "pull_request")

    def test_skipped_step(self):
        self.jobs[0]["steps"][1]["conclusion"] = "skipped"
        with self.assertRaisesRegex(ValueError, "required step"):
            PHASE.verify_run(self.run, self.jobs, self.head, "pull_request")

    def test_incomplete_predecessor(self):
        with self.assertRaisesRegex(ValueError, "dependency closed"):
            PHASE.ready(self.graph, {"P01"})

    def test_main_ci_requires_main_branch(self):
        self.run["event"] = "push"
        self.run["head_branch"] = "not-main"
        with self.assertRaisesRegex(ValueError, "main publication"):
            PHASE.verify_run(self.run, self.jobs[:1], self.head, "push")
        self.run["head_branch"] = "main"
        self.assertEqual(PHASE.verify_run(self.run, self.jobs[:1], self.head, "push"), 123)

    def test_no_completion(self):
        self.assertEqual(PHASE.ready(self.graph, set()), ["P00"])


if __name__ == "__main__":
    unittest.main()
