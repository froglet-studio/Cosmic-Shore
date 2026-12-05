"""Shared loader for the People and Time views: the History Atlas build (Tools/Build/history_atlas.py).

The history is read from Docs/LoopAtlas/history-out/ when it exists. Without it, a full clone builds it in memory
(about a minute, no line counts); a shallow clone, which holds no history, gets None and the views say how to fill
them. Never writes files (VIEWS.md section 8).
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
    if "h" in _CACHE:
        return _CACHE["h"]
    out_dir = ctx.repo / "Docs/LoopAtlas/history-out"
    res = None
    if (out_dir / "history.json").exists():
        res = {"history": json.loads((out_dir / "history.json").read_text())}
        lp = out_dir / "lenses.json"
        res["lenses"] = json.loads(lp.read_text()) if lp.exists() else {"lenses": {}, "lensBy": {}}
        fp = out_dir / "facts.json"
        res["facts"] = json.loads(fp.read_text()) if fp.exists() else None
    elif ctx.git("rev-parse", "--is-shallow-repository").strip() == "false":
        ha = _tool(ctx.repo)
        built = ha.build(str(ctx.repo / ".git"), "HEAD", do_churn=False,
                         code_out=ctx.repo / "Docs/LoopAtlas/code-out",
                         say=lambda m: print("   history:", m, file=sys.stderr))
        h = built["history"]
        res = {"history": {k: v for k, v in h.items() if k not in ("lenses", "lensBy")},
               "lenses": {"lenses": h["lenses"], "lensBy": h["lensBy"]}, "facts": built["facts"]}
    _CACHE["h"] = res
    return res


EXPLORER = "https://claude.ai/artifact/1CvE4jSHj3fmPBu3MaJXgK"  # the History Atlas explorer page

MISSING = ("No history yet. On a full clone run `python3 Tools/Build/history_atlas_github.py fetch` (PRs and reviews, "
           "needs gh or GITHUB_TOKEN) and `python3 Tools/Build/history_atlas.py build`, then build the atlas again. "
           "A shallow clone holds no history.")


def hours_str(h: float) -> str:
    if h >= 100:
        return f"{h:,.0f} h"
    if h >= 10:
        return f"{h:.0f} h"
    return f"{h:.1f} h"


def person_id(name: str) -> str:
    return "P:" + name
