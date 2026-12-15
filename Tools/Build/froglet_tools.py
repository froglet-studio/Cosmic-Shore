"""Find froglet-tools, Froglet's shared repo, which holds the Froglet Atlas engine this game's atlas tools use.

The atlas moved out of this repo on 2026-12-12 (froglet-studio/froglet-tools, MOVE.md). This game keeps its own
atlas data (Docs/LoopAtlas/model, the loop model, fleet, labs) and the tools that turn it into atlas data
(loop_atlas.py, vessel_rework.py, ...); those import the engine (`froglet_atlas`) from froglet-tools.

Where it is looked for: $FROGLET_TOOLS_DIR, then _froglet-tools/ in this repo (where CI checks it out), then a
folder beside this repo named froglet-tools (how people clone). If none is there:

    git clone https://github.com/froglet-studio/froglet-tools ../froglet-tools
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

GAME = Path(__file__).resolve().parents[2]
CLONE = "git clone https://github.com/froglet-studio/froglet-tools " + str(GAME.parent / "froglet-tools")


def root(required: bool = True) -> Path | None:
    env = os.environ.get("FROGLET_TOOLS_DIR")
    for p in ([Path(env)] if env else []) + [GAME / "_froglet-tools", GAME.parent / "froglet-tools"]:
        if (p / "atlas" / "froglet_atlas" / "__init__.py").exists():
            return p.resolve()
    if required:
        raise SystemExit(f"froglet-tools (the Froglet Atlas engine) is not checked out beside this repo. Run:\n  {CLONE}")
    return None


def use(required: bool = True) -> Path | None:
    """Put froglet-tools' atlas engine and atlas tools on sys.path, reading this checkout as Cosmic Shore."""
    r = root(required)
    if r is None:
        return None
    os.environ.setdefault("FROGLET_COSMIC_SHORE_DIR", str(GAME))
    for p in (r / "atlas" / "tools", r / "atlas"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    return r


if __name__ == "__main__":
    print(root(required=False) or f"not found; {CLONE}")
