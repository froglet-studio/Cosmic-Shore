#!/usr/bin/env python3
"""GitHub side of the History Atlas: every pull request, its reviews and its review comments, cached as JSON lines.

    python3 Tools/Build/history_atlas_github.py fetch                 # incremental: only PRs updated since the cache
    python3 Tools/Build/history_atlas_github.py fetch --full          # refetch everything
    python3 Tools/Build/history_atlas_github.py fetch --workers 8

Reads the GitHub REST API through `gh api` (or GITHUB_TOKEN with urllib when gh is missing, as in CI). Writes
Docs/LoopAtlas/history-cache/prs.jsonl (ignored): one record per PR with what Tools/Build/history_atlas.py needs:
number, title, author, state, created/merged/closed times, merged_by, head/base branch, additions, deletions,
changed files, commits, and every review (who, state, when) and review/issue comment count per person.
The body is kept only as its first 600 characters plus the Claude session links it names, because the
History Atlas only reads who asked for the work and which session did it.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "Docs" / "LoopAtlas" / "history-cache"
OWNER, NAME = "froglet-studio", "cosmic-shore"
SESSION_RE = re.compile(r"claude\.ai/code/(session_[A-Za-z0-9]+)")
REQUESTED_RE = re.compile(r"_Requested by \*\*([^*]+)\*\*")


def api(path: str):
    """GET one REST path; returns parsed JSON or None on 404."""
    for attempt in range(5):
        if shutil.which("gh"):
            r = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github+json", path],
                               capture_output=True, text=True)
            if r.returncode == 0:
                return json.loads(r.stdout or "null")
            err = r.stderr
            if "404" in err or "Not Found" in err:
                return None
        else:
            tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
            req = urllib.request.Request("https://api.github.com/" + path.lstrip("/"),
                                         headers={"Accept": "application/vnd.github+json",
                                                  **({"Authorization": "Bearer " + tok} if tok else {})})
            try:
                with urllib.request.urlopen(req, timeout=60) as f:
                    return json.loads(f.read() or b"null")
            except urllib.error.HTTPError as e:  # type: ignore[attr-defined]
                if e.code == 404:
                    return None
                err = str(e)
            except Exception as e:  # noqa: BLE001
                err = str(e)
        if "rate limit" in err.lower():
            raise RateLimited(f"GET {path}: {err[:200]}")
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"GET {path} failed: {err[:300]}")


class RateLimited(RuntimeError):
    """The token's API budget is spent; retrying now only burns time."""


def pages(path: str, cap: int = 200):
    sep = "&" if "?" in path else "?"
    for page in range(1, cap + 1):
        batch = api(f"{path}{sep}per_page=100&page={page}") or []
        yield from batch
        if len(batch) < 100:
            return


def login(u):
    return (u or {}).get("login")


def one_pr(n: int) -> dict:
    base = f"repos/{OWNER}/{NAME}"
    pr = api(f"{base}/pulls/{n}")
    if not pr:
        return {"number": n, "missing": True}
    reviews = [{"by": login(r.get("user")), "state": r.get("state"), "at": r.get("submitted_at")}
               for r in pages(f"{base}/pulls/{n}/reviews")]
    rc = {}
    for c in pages(f"{base}/pulls/{n}/comments"):
        k = login(c.get("user"))
        rc[k] = rc.get(k, 0) + 1
    ic = {}
    if pr.get("comments"):
        for c in pages(f"{base}/issues/{n}/comments"):
            k = login(c.get("user"))
            ic[k] = ic.get(k, 0) + 1
    body = pr.get("body") or ""
    req = REQUESTED_RE.search(body)
    return {
        "number": n, "title": pr.get("title"), "author": login(pr.get("user")), "state": pr.get("state"),
        "draft": pr.get("draft"), "created": pr.get("created_at"), "updated": pr.get("updated_at"),
        "closed": pr.get("closed_at"), "merged": pr.get("merged_at"), "merged_by": login(pr.get("merged_by")),
        "head": (pr.get("head") or {}).get("ref"), "base": (pr.get("base") or {}).get("ref"),
        "merge_sha": pr.get("merge_commit_sha"), "additions": pr.get("additions"), "deletions": pr.get("deletions"),
        "files": pr.get("changed_files"), "commits": pr.get("commits"),
        "labels": [lb.get("name") for lb in pr.get("labels") or []],
        "assignees": [login(a) for a in pr.get("assignees") or []],
        "requested": req.group(1).strip() if req else None,
        "sessions": sorted(set(SESSION_RE.findall(body))),
        "body": body[:600], "reviews": reviews, "review_comments": rc, "issue_comments": ic,
    }


def fetch(full: bool, workers: int, strict: bool = False) -> int:
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / "prs.jsonl"
    have = {}
    if out.exists() and not full:
        for line in out.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                have[r["number"]] = r
    try:
        listing = list(pages(f"repos/{OWNER}/{NAME}/pulls?state=all&sort=updated&direction=desc"))
    except RateLimited as e:
        print(f"rate limited before listing ({e}); keeping the cache as it is", file=sys.stderr)
        return 1 if strict else 0
    todo = [p["number"] for p in listing
            if full or p["number"] not in have or have[p["number"]].get("updated") != p.get("updated_at")]
    print(f"{len(listing)} PRs listed, {len(todo)} to fetch, {workers} workers", file=sys.stderr)
    # Newest-updated first, so a run cut short by the API budget still refreshes what changed most recently;
    # the next run picks up the rest (the cache is incremental by updated_at).
    done, limited = 0, None
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(one_pr, n) for n in todo]
        for fut in futs:
            try:
                rec = fut.result()
            except RateLimited as e:
                limited = e
                for other in futs:
                    other.cancel()
                break
            have[rec["number"]] = rec
            done += 1
            if done % 100 == 0:
                print(f"  {done}/{len(todo)}", file=sys.stderr)
    tmp = out.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for n in sorted(have):
            f.write(json.dumps(have[n], separators=(",", ":")) + "\n")
    tmp.replace(out)
    print(f"wrote {out.relative_to(REPO)} ({len(have)} PRs)", file=sys.stderr)
    if limited:
        print(f"PARTIAL: API rate limit after {done}/{len(todo)} PRs ({limited}); "
              "the rest are fetched on the next run", file=sys.stderr)
        return 1 if strict else 0
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--full", action="store_true")
    f.add_argument("--workers", type=int, default=6)
    f.add_argument("--strict", action="store_true", help="exit 1 when the API rate limit cuts the fetch short")
    a = ap.parse_args(argv)
    if a.cmd == "fetch":
        return fetch(a.full, a.workers, a.strict)
    return 1


if __name__ == "__main__":
    sys.exit(main())
