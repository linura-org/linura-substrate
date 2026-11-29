"""Adversarial tests of the actual foundation checker."""
import copy
import importlib.util
from pathlib import Path
import subprocess
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("check_repository", ROOT / "tools/check_repository.py")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


class Contracts(unittest.TestCase):
    def setUp(self):
        self.phases = CHECK.read(ROOT, "contracts/roadmap.toml")["phase"]
        self.nodes = CHECK.validate_graph(self.phases)
        self.tracked = set(subprocess.check_output(
            ["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")) - {""}

    def test_real_foundation(self):
        CHECK.validate(ROOT, self.tracked)

    def test_cycle(self):
        phases = copy.deepcopy(self.phases)
        phases[1]["depends_on"] = ["P02"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            CHECK.validate_graph(phases)

    def test_unknown_dependency(self):
        phases = copy.deepcopy(self.phases)
        phases[1]["depends_on"] = ["P99"]
        with self.assertRaisesRegex(ValueError, "unknown phase"):
            CHECK.validate_graph(phases)

    def test_missing_future_phase(self):
        with self.assertRaisesRegex(ValueError, "inventory"):
            CHECK.validate_graph(self.phases[:-1])

    def test_false_completion(self):
        phases = copy.deepcopy(self.phases)
        phases[1]["status"] = "complete"
        with self.assertRaisesRegex(ValueError, "promotion"):
            CHECK.validate_graph(phases)

    def test_parallel_authority(self):
        c = CHECK.read(ROOT, "contracts/ownership.toml")
        c["authority"]["owns_system_policy"] = True
        with self.assertRaisesRegex(ValueError, "parallel authority"):
            CHECK.validate_ownership(c)

    def test_false_hardware_claim(self):
        c = CHECK.read(ROOT, "contracts/qualification.toml")
        c["virtual_evidence_satisfies_physical"] = True
        with self.assertRaisesRegex(ValueError, "qualification claim"):
            CHECK.validate_qualification(c)

    def test_false_runtime_claim(self):
        c = CHECK.read(ROOT, "contracts/qualification.toml")
        c["supported_backends"] = ["browser"]
        with self.assertRaisesRegex(ValueError, "runtime support"):
            CHECK.validate_qualification(c)

    def test_future_scaffold(self):
        c = CHECK.read(ROOT, "contracts/components.toml")["component"]
        with self.assertRaisesRegex(ValueError, "tracked scaffold"):
            CHECK.validate_components(c, self.nodes,
                                      self.tracked | {"crates/linura-substrate-wasm/README.md"})

    def test_unknown_root(self):
        c = CHECK.read(ROOT, "contracts/repository-topology.toml")["root"]
        with self.assertRaisesRegex(ValueError, "tracked roots"):
            CHECK.validate_topology(c, self.nodes, self.tracked | {"duplicate-control/main.rs"})

    def test_same_count_component_replacement(self):
        items = CHECK.read(ROOT, "contracts/components.toml")["component"]
        items[2]["id"] = "linura-substrate-unrelated"
        items[2]["path"] = "crates/linura-substrate-unrelated"
        with self.assertRaisesRegex(ValueError, "component inventory"):
            CHECK.validate_components(items, self.nodes, self.tracked)

    def test_same_count_root_replacement(self):
        items = CHECK.read(ROOT, "contracts/repository-topology.toml")["root"]
        next(x for x in items if x["path"] == "hardware")["path"] = "unrelated"
        with self.assertRaisesRegex(ValueError, "future root inventory"):
            CHECK.validate_topology(items, self.nodes, self.tracked)

    def test_canonical_owner_replacement(self):
        c = CHECK.read(ROOT, "contracts/ownership.toml")
        c["canonical_owner"][0]["owner"] = "linura-substrate"
        with self.assertRaisesRegex(ValueError, "canonical ownership"):
            CHECK.validate_ownership(c)

    def mutate_file(self, name, old, new):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            for file in self.tracked:
                dest = target / file
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / file, dest)
            path = target / name
            content = path.read_text()
            self.assertIn(old, content)
            path.write_text(content.replace(old, new, 1))
            with self.assertRaisesRegex(ValueError, "reviewed content drift"):
                CHECK.validate(target, self.tracked)

    def test_workflow_commented_check(self):
        self.mutate_file(".github/workflows/ci.yml", "run: cargo xtask check",
                         "# run: cargo xtask check")

    def test_workflow_skipped_job(self):
        self.mutate_file(".github/workflows/ci.yml", "  canonical-check:",
                         "  canonical-check:\n    if: false")

    def test_workflow_continue_on_error(self):
        self.mutate_file(".github/workflows/ci.yml", "      - name: Canonical foundation checks",
                         "      - name: Canonical foundation checks\n        continue-on-error: true")

    def test_lint_downgrade(self):
        self.mutate_file("tools/xtask/Cargo.toml", "workspace = true", "workspace = false")

    def test_toolchain_downgrade(self):
        self.mutate_file("rust-toolchain.toml", "1.98.0", "stable")

    def test_license_metadata_drift(self):
        self.mutate_file("Cargo.toml", "AGPL-3.0-only", "MIT")

    def test_license_body_drift(self):
        self.mutate_file("LICENSE", "Preamble", "Changed preamble")

    def test_integration_revision_drift(self):
        self.mutate_file("contracts/integration.toml",
                         "1a2a34b2750e1dad00c52c4cb98b1f86884567b7", "a" * 40)

    def test_invariant_text_drift(self):
        self.mutate_file("contracts/architecture.toml", "Deny host capabilities by default",
                         "Allow host capabilities by default")

    def test_workflow_structure_independent_of_snapshot(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_bytes()
        CHECK.validate_workflow(workflow)
        with self.assertRaisesRegex(ValueError, "CI execution structure"):
            CHECK.validate_workflow(workflow.replace(
                b"run: cargo xtask check", b"run: echo skipped", 1))

    def test_missing_protected_source(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            for file in self.tracked:
                dest = target / file
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / file, dest)
            path = target / CHECK.BASELINE
            snapshot = json.loads(path.read_text())
            snapshot["protected_blobs"].pop("tools/xtask/src/main.rs")
            path.write_text(json.dumps(snapshot))
            with self.assertRaisesRegex(ValueError, "protected file inventory"):
                CHECK.validate_baseline(target, self.tracked)

    def test_hidden_build_entrypoint(self):
        with self.assertRaisesRegex(ValueError, "tracked file inventory"):
            CHECK.validate_baseline(ROOT, self.tracked | {"tools/xtask/build.rs"})

    def test_roadmap_edge_drift(self):
        self.mutate_file("contracts/roadmap.toml", 'depends_on = ["P03"]',
                         'depends_on = ["P09"]')

    def test_feature_inventory_drift(self):
        self.mutate_file("contracts/capabilities.toml", 'id = "wasm-core"',
                         'id = "unrelated"')


if __name__ == "__main__":
    unittest.main()
