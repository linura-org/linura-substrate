"""Validate the P00 repository foundation; never produce runtime evidence."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import tomllib


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(root, name):
    with (root / name).open("rb") as stream:
        return tomllib.load(stream)


def index(items, key):
    out = {}
    for item in items:
        value = item[key]
        require(value not in out, f"duplicate {key}: {value}")
        out[value] = item
    return out


def validate_graph(phases):
    nodes = index(phases, "id")
    require(set(nodes) == {f"P{i:02}" for i in range(19)}, "phase inventory changed")
    require(nodes["P00"]["depends_on"] == [], "P00 must be a root")
    visiting, done = set(), set()

    def visit(key):
        require(key in nodes, f"unknown phase {key}")
        require(key not in visiting, f"dependency cycle at {key}")
        if key in done:
            return
        visiting.add(key)
        item = nodes[key]
        deps = item["depends_on"]
        require(len(deps) == len(set(deps)), f"duplicate dependency {key}")
        require(key == "P00" or deps, f"disconnected phase {key}")
        require(bool(item["required_evidence"]), f"missing evidence scope {key}")
        require(item["status"] == ("in-progress" if key == "P00" else "planned"),
                f"unreviewed phase promotion {key}")
        require(item["qualification"] in {"foundation", "A", "B", "C", "A/B", "A/C", "A/B/C"},
                f"invalid qualification {key}")
        for dep in deps:
            visit(dep)
        visiting.remove(key)
        done.add(key)

    for key in nodes:
        visit(key)
    return nodes


def validate_ownership(ownership):
    expected = {"owns_system_policy", "owns_system_authorization",
                "owns_global_planning", "owns_managed_transactions",
                "owns_qualification_promotion", "owns_canonical_observation",
                "owns_independent_system_verification"}
    require(set(ownership["authority"]) == expected, "authority inventory changed")
    require(all(v is False for v in ownership["authority"].values()),
            "parallel authority forbidden")
    owners = index(ownership["canonical_owner"], "responsibility")
    expected_owners = {
        "system policy, planning, authority and global orchestration":
            "linura-control / linura-planner / linura-policy",
        "durable managed lifecycle and settlement":
            "linura-control / linura-transaction / linura-persistence-sqlite",
        "canonical observations and freshness":
            "linura-observation / linura-observation-control",
        "provider integration and effect correlation": "linura-provider-sdk",
        "platform and hardware evidence": "linura-hardware",
        "shared semantic identities": "linura-core",
        "public protocol and clients": "linura-protocol / linura-sdk",
        "graph and provenance": "linura-graph / linura-provenance",
        "agent, desktop, library, package and environment orchestration": "Linura main repository",
        "native Linux management, containers and ordinary VM lifecycle": "Linura main repository",
        "independent system effect verification and support promotion": "Linura main repository",
    }
    require({key: value["owner"] for key, value in owners.items()} == expected_owners,
            "canonical ownership inventory changed")
    require(set(ownership["mechanisms"]) == {
        "wasm", "wasi", "component_model", "compiler", "binary_translation",
        "linux_compatibility", "portable_execution", "substrate_isolation",
        "virtual_devices", "substrate_hardware", "checkpoint_primitives"
    } and all(v is True for v in ownership["mechanisms"].values()),
        "mechanism ownership inventory changed")


def validate_qualification(contract):
    require(contract["levels"] == ["A", "B", "C"], "qualification levels changed")
    require(set(contract["backends"]) == {"browser", "hosted", "vm", "bare-metal"},
            "backend inventory changed")
    require(contract["supported_backends"] == [] and contract["accepted_evidence"] == [],
            "foundation cannot claim runtime support or accepted evidence")
    for key in ("foundation_is_runtime_evidence", "virtual_evidence_satisfies_physical",
                "physical_hardware_available"):
        require(contract[key] is False, f"unproven qualification claim: {key}")
    require(set(contract["required_identity"]) == {
        "source_commit", "source_tree", "toolchain", "lockfile", "artifact_digest",
        "backend", "profile", "fixture", "test_inputs", "result", "verifier"
    }, "evidence identity incomplete")


def validate_components(items, nodes, tracked):
    entries = index(items, "id")
    require(set(entries) == {
        "xtask", "linura-substrate", "linura-substrate-core", "linura-substrate-wasm",
        "linura-substrate-memory", "linura-substrate-wasi", "linura-substrate-runtime",
        "linura-substrate-hosted", "linura-substrate-ir", "linura-substrate-compiler",
        "linura-substrate-translation", "linura-substrate-linux", "linura-substrate-device",
        "linura-substrate-vm", "linura-substrate-state", "linura-substrate-browser",
        "linura-substrate-hal", "linura-substrate-metal", "linura-substrate-drivers"
    }, "component inventory changed")
    paths = index(items, "path")
    for name, item in entries.items():
        path = item["path"]
        require(item["phase"] in nodes and item["scope"].strip(), f"invalid component {name}")
        if name == "xtask":
            require(path == "tools/xtask" and item["phase"] == "P00"
                    and item["maturity"] == "foundation", "xtask ownership changed")
            require(f"{path}/Cargo.toml" in tracked and f"{path}/src/main.rs" in tracked,
                    "xtask implementation absent")
        else:
            require(name.startswith("linura-substrate-") or name == "linura-substrate",
                    "non-substrate component")
            require(path == f"crates/{name}" and item["maturity"] == "planned"
                    and item["phase"] != "P00", f"premature component activation {name}")
            require(not any(p.startswith(path + "/") for p in tracked),
                    f"planned component has tracked scaffold: {name}")
    return paths


def validate_topology(items, nodes, tracked):
    roots = index(items, "path")
    actual = {p.split("/")[0] for p in tracked if "/" in p}
    active = {name for name, item in roots.items() if item["status"] == "active"}
    require(actual == active, f"tracked roots differ from active roots: {actual ^ active}")
    require(active == {".cargo", ".github", "contracts", "docs", "tests", "tools"},
            "foundation root inventory changed")
    require(set(roots) == active | {"crates", "apps", "interfaces", "qualification",
                                      "packaging", "upstream", "hardware", "schemas", "scripts"},
            "future root inventory changed")
    for name, item in roots.items():
        require(item["phase"] in nodes and item["purpose"].strip(), f"invalid root {name}")
        require(item["status"] in {"active", "planned"}, f"invalid root state {name}")
        if name in active:
            require(any(p.startswith(name + "/") and not p.endswith(("/README.md", "/.gitkeep"))
                        for p in tracked), f"empty root {name}")


BASELINE = "contracts/foundation-baseline.json"
LICENSE_BLOB = "0ad25db4bd1d86c452db3f9602ccdbe172438f52"
WORKFLOW_BLOB = "7ffab8a6822e1923cafc91cd0f6ea538be1d9b1c"


def blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data,
                        usedforsecurity=False).hexdigest()


def validate_baseline(root, tracked):
    snapshot = json.loads((root / BASELINE).read_text(encoding="utf-8"))
    require(set(snapshot) == {"schema_version", "tracked_files", "protected_blobs"}
            and snapshot["schema_version"] == 1, "invalid foundation baseline")
    files = snapshot["tracked_files"]
    require(isinstance(files, list) and len(files) == len(set(files))
            and set(files) == tracked, "reviewed tracked file inventory changed")
    protected = tracked - {BASELINE}
    require(set(snapshot["protected_blobs"]) == protected, "protected file inventory changed")
    for name in sorted(tracked):
        path = root / name
        require(path.is_file() and not path.is_symlink()
                and not any(parent.is_symlink() for parent in path.parents if parent != root.parent),
                f"non-regular or symlink source: {name}")
    for name, expected in snapshot["protected_blobs"].items():
        require(isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{40}", expected),
                f"invalid reviewed blob identity: {name}")
        require(blob_id((root / name).read_bytes()) == expected, f"reviewed content drift: {name}")
    require(snapshot["protected_blobs"]["LICENSE"] == LICENSE_BLOB, "original license changed")
    validate_workflow((root / ".github/workflows/ci.yml").read_bytes())


# P00 workflow grammar is a reviewed exact template, not a text search.
# Changing its execution shape requires an explicit reviewed gate migration.
def validate_workflow(data):
    require(blob_id(data) == WORKFLOW_BLOB, "reviewed CI execution structure changed")


def validate_untracked(root):
    # Cargo can discover an untracked build.rs or binary before xtask runs.
    # The direct checker is the preflight; CI runs it before Cargo.
    hidden = [".cargo/config", "tools/xtask/build.rs", "tools/xtask/src/bin",
              "tools/xtask/src/lib.rs", "tools/xtask/.cargo"]
    require(not any((root / p).exists() or (root / p).is_symlink() for p in hidden),
            "unexpected implicit Cargo entrypoint")
    raw = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard", "-z"],
                                  cwd=root)
    require(not raw, "untracked source files; stage or remove before canonical check")


def validate_capabilities(items, nodes, backends):
    inventory = index(items, "id")
    require(set(inventory) == {
        "wasm-core", "wasm-feature-extensions", "portable-memory-and-concurrency",
        "wasi-component-model", "portable-host-interfaces", "native-hosted",
        "linura-integration", "compiler", "binary-translation", "linux-architecture-port",
        "virtual-devices-and-io", "checkpoint-recovery", "browser-backend",
        "interactive-devices", "interactive-integration", "hardware-mediation",
        "bare-metal", "physical-devices", "portability-and-migration",
        "performance-and-release"
    }, "technical capability inventory changed")
    require({item["phase"] for item in items} == set(nodes) - {"P00"},
            "capability phase coverage incomplete")
    for item in items:
        require(set(item) == {"id", "phase", "backends", "status", "specification_revision", "scope"}
                and item["status"] == "planned" and item["specification_revision"] == "unselected"
                and item["scope"].strip() and item["backends"]
                and len(item["backends"]) == len(set(item["backends"]))
                and set(item["backends"]) <= backends, "invalid prospective capability")
    return inventory


def validate(root, tracked):
    validate_baseline(root, tracked)
    names = ("architecture", "ownership", "integration", "components", "roadmap",
             "repository-topology", "layering", "dependencies", "qualification", "stability", "capabilities")
    c = {name: read(root, f"contracts/{name}.toml") for name in names}
    require(all(v["schema_version"] == 1 for v in c.values()), "unknown contract schema")
    arch = c["architecture"]
    require(arch["umbrella"] == "linura" and arch["repository"] == "linura-org/linura-substrate"
            and arch["role"] == "execution-substrate-extension", "identity drift")
    require(set(index(arch["invariant"], "id")) == {f"I{i:02}" for i in range(1, 21)},
            "invariant inventory changed")
    validate_ownership(c["ownership"])
    integration = c["integration"]
    require(integration["canonical_repository"] == "linura-org/linura"
            and integration["reviewed_revision"] == "1a2a34b2750e1dad00c52c4cb98b1f86884567b7"
            and integration["mandatory_for_linura"] is False
            and integration["runtime_dependency"] is False
            and integration["compatibility_claim"] == "none"
            and integration["canonical_authority"] == "linura-control"
            and integration["canonical_observation"] == "linura-observation"
            and integration["canonical_provider_contract"] == "linura-provider-sdk"
            and integration["canonical_lifecycle"] ==
            "request/intent → observe → plan → validate → authorize → prepare → execute → verify → commit → audit → reconcile",
            "cross-repository boundary changed")
    roadmap = c["roadmap"]
    require(roadmap["current_phase"] == "P00" and roadmap["published_release"] is False
            and roadmap["main_linura_scope_changed"] is False, "premature release or scope change")
    nodes = validate_graph(roadmap["phase"])
    validate_components(c["components"]["component"], nodes, tracked)
    validate_topology(c["repository-topology"]["root"], nodes, tracked)
    validate_qualification(c["qualification"])
    require(c["capabilities"]["claim"] == "planned-only", "capability claim changed")
    validate_capabilities(c["capabilities"]["capability"], nodes, set(c["qualification"]["backends"]))
    for key in ("stable_interfaces", "public_runtime_interfaces", "public_identifiers"):
        require(c["stability"][key] == [], f"premature public surface: {key}")
    deps = c["dependencies"]
    require(deps["mandatory_runtime"] == [] and deps["approved_external"] == []
            and deps["upstream_import_approved"] is False and deps["floating_git_allowed"] is False,
            "unapproved dependency or upstream import")
    layer = c["layering"]
    require(all(layer["policy"][key] is True for key in
                ("no_parallel_authority", "no_guest_privilege", "no_generic_privileged_shell"))
            and layer["policy"]["unsafe_default"] == "forbid"
            and set(layer["policy"]["forbidden_runtime_dependencies"]) == {
                "linura-control", "linura-policy", "linura-planner", "linura-transaction",
                "linura-agent-runtime", "linura-persistence-sqlite"}, "layering weakened")
    cargo = read(root, "Cargo.toml")["workspace"]
    require(cargo["members"] == layer["foundation"]["workspace_members"] == ["tools/xtask"]
            and cargo.get("dependencies", {}) == {}
            and cargo["lints"]["rust"]["unsafe_code"] == "forbid", "workspace scope changed")
    task = read(root, "tools/xtask/Cargo.toml")
    require(task["lints"] == {"workspace": True} and task["package"]["publish"] is False
            and task["package"]["license"] == {"workspace": True}
            and cargo["package"]["license"] == "AGPL-3.0-only"
            and cargo["package"]["rust-version"] == "1.98"
            and cargo["package"]["edition"] == "2024", "workspace license or lint drift")
    require(read(root, "rust-toolchain.toml")["toolchain"]["channel"] == "1.98.0",
            "toolchain identity changed")
    for key in ("dependencies", "dev-dependencies", "build-dependencies", "target"):
        require(not task.get(key), f"unapproved xtask dependency: {key}")
    require(layer["foundation"]["external_dependencies"] == [], "unexpected dependency")
    lock = read(root, "Cargo.lock")
    require(lock["package"] == [{"name": "xtask", "version": "0.0.0"}], "lockfile drift")
    require("GNU AFFERO GENERAL PUBLIC LICENSE" in (root / "LICENSE").read_text(),
            "existing license absent")
    roadmap_doc = (root / "docs/roadmap.md").read_text()
    for item in nodes.values():
        row = f'| {item["id"]} | {item["title"]} | {", ".join(item["depends_on"]) or "—"} | {item["qualification"]} |'
        require(row in roadmap_doc, f"roadmap documentation drift: {item['id']}")
    capability_doc = (root / "docs/capability-inventory.md").read_text()
    for item in c["capabilities"]["capability"]:
        row = f'| {item["id"]} | {item["phase"]} | {", ".join(item["backends"])} |'
        require(row in capability_doc, f"capability documentation drift: {item['id']}")


def main():
    root = Path(__file__).resolve().parents[1]
    try:
        validate_untracked(root)
        raw = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=root)
        tracked = set()
        for entry in raw.decode("utf-8").split("\0"):
            if not entry:
                continue
            metadata, name = entry.split("\t", 1)
            mode, _, stage = metadata.split()
            require(mode in {"100644", "100755"} and stage == "0" and name not in tracked,
                    f"unsupported Git index entry: {name}")
            tracked.add(name)
        validate(root, tracked)
    except (ValueError, KeyError, OSError, TypeError, subprocess.SubprocessError) as error:
        print(f"foundation check failed: {error}", file=sys.stderr)
        return 1
    print("Foundation contracts validated; no runtime qualification claimed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
