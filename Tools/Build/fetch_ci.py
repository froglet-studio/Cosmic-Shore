#!/usr/bin/env python3
"""Snapshot the latest CI run of every workflow on a branch for the Froglet Atlas (its Tests view draws them as halos).

    python3 Tools/Build/fetch_ci.py [--branch bleeding-edge] [--out Docs/LoopAtlas/views-in/ci/runs.json]
    python3 Tools/Build/fetch_ci.py self-test

Reads GitHub Actions through `gh api` (REST): one call for the workflow list, one per workflow for its latest run.
Writes only names, states, times, short shas and run URLs; no logs and no tokens. The daily steward can refresh it;
the view reads the committed snapshot, so CI never needs network access to build the atlas.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SLUG = "froglet-studio/Cosmic-Shore"
OUT = REPO / "Docs/LoopAtlas/views-in/ci/runs.json"


def gh(path: str):
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60)
    if out.returncode:
        raise RuntimeError(out.stderr.strip()[:300])
    return json.loads(out.stdout)


def state(run: dict | None) -> str:
    """One word for a run: pass, fail, running, skipped, cancelled, none."""
    if not run:
        return "none"
    if run.get("status") != "completed":
        return "running"
    return {"success": "pass", "failure": "fail", "timed_out": "fail", "startup_failure": "fail",
            "skipped": "skipped", "cancelled": "cancelled", "neutral": "pass"}.get(run.get("conclusion") or "", "none")


def fetch(branch: str) -> dict:
    wfs = gh(f"repos/{SLUG}/actions/workflows?per_page=100").get("workflows", [])
    rows = []
    for w in wfs:
        if not str(w.get("path", "")).startswith(".github/workflows/"):
            continue
        runs = gh(f"repos/{SLUG}/actions/workflows/{w['id']}/runs?branch={branch}&per_page=1").get("workflow_runs", [])
        r = runs[0] if runs else None
        rows.append({"file": w["path"].split("/")[-1], "name": w.get("name", ""), "active": w.get("state") == "active",
                     "state": state(r), "at": (r or {}).get("created_at"), "sha": ((r or {}).get("head_sha") or "")[:9],
                     "url": (r or {}).get("html_url"), "event": (r or {}).get("event")})
    return {"fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "branch": branch,
            "workflows": sorted(rows, key=lambda x: x["file"])}


def self_test() -> int:
    ok = (state(None) == "none" and state({"status": "in_progress"}) == "running"
          and state({"status": "completed", "conclusion": "failure"}) == "fail"
          and state({"status": "completed", "conclusion": "success"}) == "pass")
    print("  ok   run states" if ok else "  FAIL run states")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="fetch", choices=["fetch", "self-test"])
    ap.add_argument("--branch", default="bleeding-edge")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    if a.cmd == "self-test":
        return self_test()
    data = fetch(a.branch)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(data, indent=1) + "\n")
    n = {}
    for w in data["workflows"]:
        n[w["state"]] = n.get(w["state"], 0) + 1
    print(f"{len(data['workflows'])} workflows on {a.branch}: {n} -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
