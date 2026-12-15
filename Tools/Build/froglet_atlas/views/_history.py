"""Shared loader for the People and Time views: the History Atlas build (Tools/Build/history_atlas.py).

Which history (first that holds; froglet_atlas/history_snapshot.py says more):
  1. Docs/LoopAtlas/history-out/ (an explicit `history_atlas.py build`): the full output;
  2. a full clone that also holds the PR cache (history-cache/prs.jsonl): built in memory (about a minute, no line
     counts);
  3. the committed snapshot, Docs/LoopAtlas/views-in/history/ (`froglet_atlas fetch-history`, refreshed by the daily
     steward): what a shallow clone, CI, a `git archive` and the froglet.games port build from;
  4. a full clone without the PR cache: built in memory, without pull requests or reviews.
Otherwise None, and the views say how to fill them. Never writes files (VIEWS.md section 8).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

_CACHE: dict = {}


def _tool(repo: Path):
    spec = importlib.util.spec_from_file_location("history_atlas", repo / "Tools/Build/history_atlas.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load(ctx) -> dict | None:
    """{"history": ..., "lenses": ..., "facts": ...} or None."""
    cache = getattr(ctx, "_cache", _CACHE)  # shared by the People and Time views (each loads this file on its own)
    if "history" in cache:
        return cache["history"]
    out_dir = ctx.repo / "Docs/LoopAtlas/history-out"
    res = None
    if (out_dir / "history.json").exists():
        res = {"history": json.loads((out_dir / "history.json").read_text())}
        lp = out_dir / "lenses.json"
        res["lenses"] = json.loads(lp.read_text()) if lp.exists() else {"lenses": {}, "lensBy": {}}
        fp = out_dir / "facts.json"
        res["facts"] = json.loads(fp.read_text()) if fp.exists() else None
    else:
        full = ctx.git("rev-parse", "--is-shallow-repository").strip() == "false"
        has_prs = (ctx.repo / "Docs/LoopAtlas/history-cache/prs.jsonl").exists()
        if not (full and has_prs):
            from froglet_atlas import history_snapshot  # noqa: PLC0415
            res = history_snapshot.load(ctx.repo)
            if res:
                print(f"   history: the committed snapshot of {(res['snapshot'].get('of') or '?')[:16]} "
                      f"({history_snapshot.SNAP})", file=sys.stderr)
        if res is None and full:
            res = _live(ctx)
    cache["history"] = res
    return res


def _live(ctx) -> dict:
    ha = _tool(ctx.repo)
    built = ha.build(str(ctx.repo / ".git"), "HEAD", do_churn=False, code_out=ctx.repo / "Docs/LoopAtlas/code-out",
                     say=lambda m: print("   history:", m, file=sys.stderr))
    h = built["history"]
    return {"history": {k: v for k, v in h.items() if k not in ("lenses", "lensBy")},
            "lenses": {"lenses": h["lenses"], "lensBy": h["lensBy"]}, "facts": built["facts"]}


def snapshot_fact(data: dict) -> list | None:
    """A card fact naming the snapshot a view was built from, or None for a live build."""
    snap = data.get("snapshot")
    if not snap:
        return None
    return ["Built from", f"the history snapshot of {(snap.get('of') or '?')[:10]} (Docs/LoopAtlas/views-in/history/; "
                          f"commit cards for its last {snap.get('recentCommitDays', '?')} days)"]


EXPLORER = "https://claude.ai/artifact/1CvE4jSHj3fmPBu3MaJXgK"  # the History Atlas explorer page

MISSING = ("No history yet. On a full clone run `python3 Tools/Build/froglet_atlas fetch-history` (PRs and reviews, "
           "needs gh or GITHUB_TOKEN; writes the committed snapshot Docs/LoopAtlas/views-in/history/), then build the "
           "atlas again. A shallow clone holds no history of its own.")


def hours_str(h: float) -> str:
    if h >= 100:
        return f"{h:,.0f} h"
    if h >= 10:
        return f"{h:.0f} h"
    return f"{h:.1f} h"


def person_id(name: str) -> str:
    return "P:" + name
