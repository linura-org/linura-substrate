"""Derive P00 completion from live GitHub records, never candidate self-reports."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib
from urllib.request import Request, urlopen

REPO = "linura-org/linura-substrate"
API = "https://api.github.com/repos/" + REPO
MAINTAINER = "Ehsan-Azari"
FOUNDATION_BASE = "69fba425b3640487ebd44883529572c5175c3949"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value),
            "invalid Git identity")
    return value


def fetch(path):
    request = Request(API + "/" + path, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "linura-substrate-phase-readiness",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    with urlopen(request, timeout=15) as response:
        require(response.geturl() == request.full_url, "unexpected API redirect")
        raw = response.read(2_000_001)
        require(len(raw) <= 2_000_000, "oversized GitHub response")
        return json.loads(raw)


def ready(phases, completed):
    graph = {item["id"]: set(item["depends_on"]) for item in phases}
    require(len(graph) == len(phases) and completed <= graph.keys(), "unknown phase evidence")
    for item, deps in graph.items():
        require(deps <= graph.keys(), "unknown phase dependency")
        if item in completed:
            require(deps <= completed, "completion is not dependency closed")
    return sorted(item for item, deps in graph.items()
                  if item not in completed and deps <= completed)


def verify_pr(pr, head_commit, merge_commit):
    require(pr["number"] == 1 and pr["merged"] is True and pr["state"] == "closed"
            and pr["base"]["repo"]["full_name"] == REPO and pr["base"]["ref"] == "main"
            and pr["head"]["repo"]["full_name"] == REPO
            and pr["merged_by"]["login"] == MAINTAINER, "P00 has no maintainer-accepted merge")
    head = sha(pr["head"]["sha"])
    merged = sha(pr["merge_commit_sha"])
    require(sha(head_commit["sha"]) == head and sha(merge_commit["sha"]) == merged,
            "stale commit evidence")
    require([sha(p["sha"]) for p in head_commit["parents"]] == [FOUNDATION_BASE],
            "P00 must be one commit on original foundation base")
    require(sha(head_commit["commit"]["tree"]["sha"]) ==
            sha(merge_commit["commit"]["tree"]["sha"]), "merged tree differs from reviewed head")
    return head, merged


def verify_run(run, jobs, expected_sha, event):
    require(run["head_sha"] == expected_sha and run["event"] == event
            and run["path"] == ".github/workflows/ci.yml"
            and run["status"] == "completed" and run["conclusion"] == "success",
            "missing successful exact-source CI")
    require(run["repository"]["full_name"] == REPO, "wrong workflow repository")
    if event == "push":
        require(run["head_branch"] == "main", "main publication CI not found")
    require(isinstance(run["id"], int) and run["id"] > 0, "invalid run identity")
    attempt = run["run_attempt"]
    require(isinstance(attempt, int) and attempt >= 1, "invalid run attempt")
    required = {
        "canonical-check": {"Verify exact revision", "Independent source preflight",
                            "Canonical foundation checks"},
    }
    if event == "pull_request":
        required["merge-candidate-check"] = {
            "Verify merge candidate revision", "Merge candidate source preflight",
            "Merge candidate foundation checks"}
    by_name = {item["name"]: item for item in jobs}
    require(len(by_name) == len(jobs), "ambiguous workflow jobs")
    for name, expected_steps in required.items():
        job = by_name.get(name, {})
        require(job.get("conclusion") == "success" and job.get("status") == "completed"
                and job.get("run_id") == run["id"], f"required job failed or absent: {name}")
        steps = job.get("steps", [])
        successful = {s["name"] for s in steps if s["conclusion"] == "success"}
        require(expected_steps <= successful, f"required step failed or absent: {name}")
    return run["id"]


def exact_run(revision, event):
    listing = fetch(f"actions/runs?head_sha={revision}&event={event}&per_page=100")
    require(listing["total_count"] <= 100, "ambiguous workflow history")
    runs = [r for r in listing["workflow_runs"]
            if r["path"] == ".github/workflows/ci.yml"
            and r["head_sha"] == revision and r["event"] == event]
    require(bool(runs), "required exact-source workflow not found")
    # Never fall back to an earlier green attempt if the latest is red or pending.
    run = max(runs, key=lambda r: r["id"])
    require(type(run["id"]) is int and run["id"] > 0 and
            type(run["run_attempt"]) is int and run["run_attempt"] >= 1,
            "invalid GitHub run identity")
    jobs = fetch(f'actions/runs/{run["id"]}/attempts/{run["run_attempt"]}/jobs?per_page=100')
    require(jobs["total_count"] <= 100, "ambiguous job history")
    return verify_run(run, jobs["jobs"], revision, event)


def main():
    root = Path(__file__).resolve().parents[1]
    try:
        pr = fetch("pulls/1")
        head, merged = sha(pr["head"]["sha"]), sha(pr["merge_commit_sha"])
        head, merged = verify_pr(pr, fetch("commits/" + head), fetch("commits/" + merged))
        ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", merged, "HEAD"],
                                  cwd=root, check=False, capture_output=True, timeout=15)
        require(ancestor.returncode == 0, "merged foundation not in local history")
        pr_run = exact_run(head, "pull_request")
        main_run = exact_run(merged, "push")
        raw = subprocess.check_output(["git", "show", f"{merged}:contracts/roadmap.toml"],
                                      cwd=root, timeout=15)
        phases = tomllib.loads(raw.decode("utf-8"))["phase"]
        result = {"completed": ["P00"], "ready": ready(phases, {"P00"}),
                  "head": head, "merged": merged, "pr_run": pr_run, "main_run": main_run,
                  "runtime_qualification": False}
        print(json.dumps(result, sort_keys=True))
        return 0
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        print(f"P00 completion blocked: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
