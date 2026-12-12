"""What a shared tool or skill needs to know about the game repo it runs in: `.froglet/game.json`.

Every Froglet game repo carries `.froglet/game.json` (its own file; the sync never writes it). Shared tools read it
through this module, so the same tool works in Cosmic Shore (trunk `bleeding-edge`, Unity) and in Slipstream
(trunk `main`, JavaScript). Every key is optional; a game without the file gets the defaults below.

    {
      "name": "Cosmic Shore",
      "trunk": "bleeding-edge",              # the branch work merges into (default: main)
      "engine": "unity",                     # unity | web | ... (skills use it to pick their engine notes)
      "team": "Docs/TEAM.json",              # the roster: people, git names, owners (default: Docs/TEAM.json)
      "team_map": "Docs/TEAM.md",            # who_works_where.py map --write refreshes it
      "reports": "Docs/Reports/areas.json",  # team_report.py's registry of areas
      "checks": ["python3 Tools/Build/ship_gates.py"],  # what /ship and /trunk-doctor run as the game's gates
      "ship": {"triage": "python3 Tools/Build/ship_triage.py", "gates": "python3 Tools/Build/ship_gates.py"},
      "guard_workflow": "bleeding-edge-guard.yml"         # the CI workflow that guards the trunk
    }

    python3 .froglet/tools/froglet_game.py            # print the settings this repo resolves to
    python3 .froglet/tools/froglet_game.py trunk      # one value (trunk, base, name, engine, team, ...)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

DEFAULTS = {
    "name": "",
    "trunk": "main",
    "engine": "",
    "team": "Docs/TEAM.json",
    "team_map": "Docs/TEAM.md",
    "reports": "Docs/Reports/areas.json",
    "checks": [],
    "ship": {},
    "guard_workflow": "",
}


def root(start: str | None = None) -> str:
    """The game repo's top folder (git), else the current folder."""
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=start or os.getcwd(), capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else os.path.abspath(start or os.getcwd())


def settings(start: str | None = None) -> dict:
    """The defaults overlaid with the repo's .froglet/game.json."""
    out = dict(DEFAULTS)
    p = os.path.join(root(start), ".froglet", "game.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            out.update(json.load(f))
    return out


def get(key: str, start: str | None = None):
    return settings(start).get(key, DEFAULTS.get(key))


def trunk(start: str | None = None) -> str:
    """The branch work merges into: `bleeding-edge` in Cosmic Shore and Tumult, `main` elsewhere."""
    return os.environ.get("FROGLET_TRUNK") or get("trunk", start)


def base(start: str | None = None) -> str:
    """The trunk on the remote, as tools diff against it: origin/<trunk>."""
    return "origin/" + trunk(start)


def _self_test() -> int:
    import tempfile
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["git", "init", "-q", tmp], check=True)
        if trunk(tmp) != "main" or base(tmp) != "origin/main" or get("team", tmp) != "Docs/TEAM.json":
            problems.append("defaults wrong without game.json")
        os.makedirs(os.path.join(tmp, ".froglet"))
        with open(os.path.join(tmp, ".froglet", "game.json"), "w", encoding="utf-8") as f:
            json.dump({"trunk": "bleeding-edge", "engine": "unity"}, f)
        if trunk(tmp) != "bleeding-edge" or get("engine", tmp) != "unity" or get("team_map", tmp) != "Docs/TEAM.md":
            problems.append("game.json not read")
    for p in problems:
        print("FAIL", p)
    print("froglet_game self-test:", "ok" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(_self_test())
    if sys.argv[1:]:
        k = sys.argv[1]
        v = base() if k == "base" else trunk() if k == "trunk" else get(k)
        print(json.dumps(v) if isinstance(v, (dict, list)) else v)
    else:
        print(json.dumps(dict(settings(), trunk=trunk(), base=base()), indent=1))
