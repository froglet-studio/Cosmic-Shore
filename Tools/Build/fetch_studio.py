#!/usr/bin/env python3
"""Snapshot what is in flight for the Froglet Atlas's Studio view: open pull requests (files, CI state, author), the
last merged ones (does the body name an atlas id?), and who has changed the atlas itself.

    python3 Tools/Build/fetch_studio.py [--out Docs/LoopAtlas/views-in/studio/studio.json]
    python3 Tools/Build/fetch_studio.py self-test

Reads GitHub through `gh api` (REST). Writes titles, numbers, branch names, logins, file paths, states and dates; no
bodies, no diffs, no tokens. The daily steward refreshes it before a republish; the view reads the committed snapshot.
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SLUG = "froglet-studio/Cosmic-Shore"
OUT = REPO / "Docs/LoopAtlas/views-in/studio/studio.json"
ATLAS_ID = re.compile(r"(?<![\w/])(?:V|L|G|GM|A|E|I|P|asset|kit|lore|qa|test|job|exp|pilot|wf|tool|skill|sys|risk|persona)"
                      r":[A-Za-z0-9_.\-/]{2,}|Froglet Atlas|froglet_atlas|claude\.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw")


def gh(path: str):
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=90)
    if out.returncode:
        raise RuntimeError(f"{path}: {out.stderr.strip()[:200]}")
    return json.loads(out.stdout)


def ci_state(runs: list) -> str:
    """One word for a commit's check runs: fail if any failed, running if any is not done, pass, or none."""
    if not runs:
        return "none"
    if any(r.get("conclusion") in ("failure", "timed_out", "startup_failure") for r in runs):
        return "fail"
    if any(r.get("status") != "completed" for r in runs):
        return "running"
    return "pass"


def names_atlas(body: str | None) -> bool:
    return bool(ATLAS_ID.search(body or ""))


def fetch() -> dict:
    open_prs = []
    for page in (1, 2):
        batch = gh(f"repos/{SLUG}/pulls?state=open&per_page=100&page={page}")
        for p in batch:
            n = p["number"]
            files = [f["filename"] for f in gh(f"repos/{SLUG}/pulls/{n}/files?per_page=100")]
            runs = gh(f"repos/{SLUG}/commits/{p['head']['sha']}/check-runs?per_page=100").get("check_runs", [])
            open_prs.append({"n": n, "title": p["title"], "by": p["user"]["login"], "branch": p["head"]["ref"],
                             "draft": p.get("draft", False), "created": p["created_at"], "updated": p["updated_at"],
                             "ci": ci_state(runs), "files": files, "names_atlas": names_atlas(p.get("body")),
                             "url": p["html_url"]})
        if len(batch) < 100:
            break
    merged = []
    for p in gh(f"repos/{SLUG}/pulls?state=closed&sort=updated&direction=desc&per_page=100"):
        if p.get("merged_at"):
            merged.append({"n": p["number"], "title": p["title"], "by": p["user"]["login"], "merged": p["merged_at"],
                           "names_atlas": names_atlas(p.get("body"))})
    atlas_commits = []
    for path in ("Tools/Build/froglet_atlas", "Docs/LoopAtlas/model/workbenches.yaml"):
        for c in gh(f"repos/{SLUG}/commits?sha=bleeding-edge&path={path}&per_page=100"):
            atlas_commits.append({"sha": c["sha"][:9], "at": c["commit"]["author"]["date"],
                                  "author": c["commit"]["author"]["name"], "login": (c.get("author") or {}).get("login"),
                                  "path": path})
    return {"fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "open": open_prs,
            "merged": merged, "atlas_commits": atlas_commits}


def self_test() -> int:
    ok = 0
    checks = [
        ("a failed run makes the commit fail", ci_state([{"status": "completed", "conclusion": "success"},
                                                         {"status": "completed", "conclusion": "failure"}]) == "fail"),
        ("an unfinished run is running", ci_state([{"status": "in_progress"}]) == "running"),
        ("a body naming V:Squirrel names the atlas", names_atlas("Affects V:Squirrel's kit")),
        ("a URL path is not an atlas id", not names_atlas("see https://example.com/a:b")),
    ]
    for name, good in checks:
        print(("  ok   " if good else "  FAIL ") + name)
        ok += good
    return 0 if ok == len(checks) else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="fetch", choices=["fetch", "self-test"])
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    if a.cmd == "self-test":
        return self_test()
    data = fetch()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(data, indent=1) + "\n")
    print(f"{len(data['open'])} open PRs, {len(data['merged'])} merged, {len(data['atlas_commits'])} atlas commits -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
