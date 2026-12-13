#!/usr/bin/env python3
"""Arcade fidelity: one command for every headless check of the Arcade and Arena cards. No Unity.

    python3 Tools/Build/arcade_fidelity.py                    # every listed card, both layers (about 2 minutes)
    python3 Tools/Build/arcade_fidelity.py --card Slingshot   # one game (a new one, say): part of its name
    python3 Tools/Build/arcade_fidelity.py --setups 150       # more random setups a card (default 12)
    python3 Tools/Build/arcade_fidelity.py --seed 7           # another base seed (a failure prints the seed it ran)
    python3 Tools/Build/arcade_fidelity.py --only contract    # the static layer alone: seconds, Python only
    python3 Tools/Build/arcade_fidelity.py --only matrix      # the launch matrix alone
    python3 Tools/Build/arcade_fidelity.py --table            # a row for every card, not only the ones with a finding
    python3 Tools/Build/arcade_fidelity.py --json out.json    # the per-card result, for a report or another tool

WHAT IT ANSWERS (Yash, 2026-12-13: "Whatever is there in the config panel should come in the game"), per card:

  1. contract   IS THE GAME BUILT THE STANDARD WAY? `check_arcade_contract.py` reads the card, its scene, the shared
                prefabs and the menu: configure panel, spawner, shared canvas, HUD, scoreboard, results, pause, turn
                monitors, scoring, intensity ladder, domains, seats, AI, hulls. Static; about 8 seconds for every card.
                Report: Docs/Reports/ARCADE_CONTRACT.md.
  2. matrix     DOES THE MATCH FLY WHAT THE PANEL SHOWED? `ArcadeLaunchFidelityMatrixTests` opens every card on the
                real configure modal and panel, presses what a player presses (or nothing at all), presses Start, and
                holds four readings equal: SHOWN (the panel) = LAUNCHED (GameDataSO) = SEATED (the spawn) = REPORTED
                (the scoreboard row). It runs on the engine port through `prisma_edit_mode_tests/run.sh`, so it needs the
                .NET 10 SDK; about 0.3 s a card after a build of about 90 s. Report: Docs/Reports/ARCADE_LAUNCH_FIDELITY.md.

A card is covered by both layers the day it is added to `ArcadeGames.asset` or `ArenaGames.asset`: neither layer
holds per-game code.

WHAT NEITHER LAYER SEES: the scene actually loading and a vessel actually flying. That is the real-play run, which
needs Unity or Amoebius; this command prints how to start it.

Exit code: 0 every layer that ran is clean; 1 a new contract finding or a launch mismatch; 2 a layer could not run
(no .NET 10 SDK, a build error, a missing file). A layer that did not run is never reported as a pass.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CONTRACT = "Tools/Build/check_arcade_contract.py"
RUNNER = "Tools/Build/prisma_edit_mode_tests/run.sh"

# The launch matrix and the suites that pin the rules it leans on. The matrix's rig compiles with it.
MATRIX_SUITES = [
    "Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityMatrixTests.cs",
    "Assets/_Scripts/Tests/Editor/ArcadeLaunchRig.cs",
    "Assets/_Scripts/Tests/Editor/ConfigureShownDefaultsTests.cs",
    "Assets/_Scripts/Tests/Editor/LaunchDomainLockTests.cs",
    "Assets/_Scripts/Tests/Editor/PlacedAIDomainTests.cs",
]

# Rows of the contract that speak for every card at once, not for one.
SHARED_ROWS = ("(platform)", "(menu)")

TRX_NS = {"t": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"}
CARD_LINE = re.compile(r"^(\w+): (\d+) setups, (\d+) launches checked, (\d+) Starts held")
CARD_CASE = re.compile(r'^(?:Arcade|Arena)Card_\w+\((-?\d+),"([^"]+)"\)$')

OK, FAILED, NOT_RUN = "OK", "FAILED", "NOT RUN"


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def matches(card: dict, wanted: str) -> bool:
    """A card is picked by part of its asset name or of the name a player reads, spaces and case ignored."""
    return not wanted or norm(wanted) in norm(card["card"]) or norm(wanted) in norm(card.get("display") or "")


# ---- layer 1: the contract ------------------------------------------------------------------------------------

def run_contract(wanted: str) -> dict:
    started = time.time()
    proc = subprocess.run([sys.executable, CONTRACT, "--json"], cwd=REPO, capture_output=True, text=True)
    if proc.returncode not in (0, 1):
        return {"status": NOT_RUN, "why": (proc.stderr or proc.stdout).strip()[-600:], "cards": {}, "roster": []}
    out = json.loads(proc.stdout)
    roster = [c for c in out["cards"] if c["card"] not in SHARED_ROWS]
    picked = [c for c in roster if matches(c, wanted)]
    cards, new, known, accepted = {}, 0, 0, 0
    for row in out["cards"]:
        shared = row["card"] in SHARED_ROWS
        if not shared and row not in picked:
            continue
        mine = {"new": [], "open": [], "accepted": []}
        for f in row["findings"]:
            state = "open" if f["known_open"] else "accepted" if f["baselined"] else "new"
            mine[state].append(f"{f['rule']}: {f['message']}")
        new += len(mine["new"]); known += len(mine["open"]); accepted += len(mine["accepted"])
        name = f"{row['card']} {row.get('display') or ''}".strip() if shared else row["card"]
        cards[name] = {"display": row.get("display"), "scene": row.get("scene"), "shared": shared, **mine}
    stale = [f"{card} {rule}" for card, rule in out["stale_baseline"]]
    return {"status": FAILED if new or stale else OK, "seconds": round(time.time() - started, 1),
            "cards": cards, "roster": [c["card"] for c in picked], "new": new, "open": known,
            "accepted": accepted, "stale_baseline": stale}


# ---- layer 2: the launch matrix -------------------------------------------------------------------------------

def dotnet10() -> str | None:
    """The folder of a .NET 10 SDK, as run.sh looks for it; None when there is none."""
    root = os.environ.get("DOTNET10_ROOT") or str(Path.home() / ".dotnet10")
    for exe in (Path(root) / "dotnet", shutil.which("dotnet")):
        if not exe or not Path(exe).exists():
            continue
        sdks = subprocess.run([str(exe), "--list-sdks"], capture_output=True, text=True).stdout
        if re.search(r"^10\.", sdks, re.M):
            return str(Path(exe).parent)
    return None


def mismatches_of(message: str) -> tuple[list[str], int]:
    """A failed card case's message as (lines to print, how many mismatches).

    The suite writes `N mismatch(es):`, then one entry a mismatch: a line at column 0 (`card [setup, seed N] STAGE ->
    STAGE field: expected -> actual`) with both stages indented under it. NUnit then appends its own `Expected: <empty>
    But was: <...>` dump of the same list, which is dropped here. Anything else (an exception) is one mismatch, whole.
    """
    body = []
    for line in message.splitlines()[1:]:
        if re.match(r"\s*Expected: ", line):
            break
        if line.strip():
            body.append(line)
    count = sum(1 for line in body if not line[0].isspace())
    if not re.match(r"\d+ mismatch", message) or not count:
        return [line for line in message.splitlines() if line.strip()] or ["failed with no message"], 1
    return body, count


def run_matrix(args, roster: list[str]) -> dict:
    missing = [f for f in MATRIX_SUITES + [RUNNER] if not (REPO / f).exists()]
    if missing:
        return {"status": NOT_RUN, "why": "missing: " + ", ".join(missing), "cards": {}}
    if not dotnet10():
        return {"status": NOT_RUN, "cards": {}, "why":
                "no .NET 10 SDK. Install it once (no root needed):\n"
                "      curl -sSL -o /tmp/dotnet-install.sh https://dot.net/v1/dotnet-install.sh\n"
                "      bash /tmp/dotnet-install.sh --channel 10.0 --install-dir \"$HOME/.dotnet10\" --no-path"}

    work = Path(os.environ.get("PRISMA_TESTS_WORK") or Path(os.environ.get("TMPDIR") or "/tmp") / "prisma_edit_mode_tests")
    work.mkdir(parents=True, exist_ok=True)
    summary, trx, log = work / "arcade_fidelity_coverage.txt", work / "results.trx", work / "arcade_fidelity_run.log"
    for stale in (summary, trx):
        stale.unlink(missing_ok=True)

    env = dict(os.environ, ARCADE_FIDELITY_SUMMARY=str(summary), PRISMA_TESTS_WORK=str(work))
    for name, value in (("ARCADE_FIDELITY_SETUPS", args.setups), ("ARCADE_FIDELITY_SEED", args.seed)):
        if value is not None:
            env[name] = str(value)
    if args.reopen:
        env["ARCADE_FIDELITY_REOPEN"] = "1"
    # The suite's own filter reads part of the card ASSET's name. A name a player reads ("Skim Race") is turned into
    # the one card it picks; a name that picks several cards must already be part of each asset's name.
    if args.card:
        by_asset = [c for c in roster if norm(args.card) in norm(c)]
        if len(by_asset) == len(roster):
            env["ARCADE_FIDELITY_CARD"] = re.sub(r"\s+", "", args.card)
        elif len(roster) == 1:
            env["ARCADE_FIDELITY_CARD"] = roster[0]
        else:
            return {"status": NOT_RUN, "cards": {}, "why":
                    f"--card {args.card!r} picks {len(roster)} cards by the name a player reads but is not part of each "
                    "card asset's name; name one card, or part of the asset names: " + ", ".join(roster)}

    started = time.time()
    with open(log, "w") as fh:
        proc = subprocess.run(["bash", RUNNER, *MATRIX_SUITES], cwd=REPO, env=env, stdout=fh, stderr=subprocess.STDOUT)
    seconds = round(time.time() - started, 1)
    if not trx.exists():
        tail = "\n".join(log.read_text(errors="replace").splitlines()[-25:])
        return {"status": NOT_RUN, "cards": {}, "seconds": seconds, "log": str(log),
                "why": f"the runner produced no results (exit {proc.returncode}); the end of {log}:\n{tail}"}

    cards, others, test_seconds = {}, [], 0.0
    for result in ET.parse(trx).getroot().iter("{%s}UnitTestResult" % TRX_NS["t"]):
        name, outcome = result.get("testName"), result.get("outcome")
        h, m, s = (result.get("duration") or "0:0:0").split(":")
        test_seconds += int(h) * 3600 + int(m) * 60 + float(s)
        stdout = (result.findtext(".//t:StdOut", default="", namespaces=TRX_NS) or "").strip()
        message = (result.findtext(".//t:Message", default="", namespaces=TRX_NS) or "").strip()
        case = CARD_CASE.match(name)
        if not case:
            if outcome == "Failed":
                others.append({"test": name, "message": message})
            continue
        if outcome not in ("Passed", "Failed"):      # left out by --card
            continue
        line = next((CARD_LINE.match(l) for l in stdout.splitlines() if CARD_LINE.match(l)), None)
        lines, count = mismatches_of(message) if outcome == "Failed" else ([], 0)
        cards[case.group(2)] = {"outcome": outcome, "setups": int(line.group(2)) if line else 0,
                                "launches": int(line.group(3)) if line else 0,
                                "held": int(line.group(4)) if line else 0, "mismatches": lines, "mismatch_count": count}

    failed = [c for c, r in cards.items() if r["outcome"] == "Failed"]
    status = FAILED if failed or others or proc.returncode != 0 else OK
    never_ran = [c for c in roster if c not in cards]
    if status == OK and never_ran:
        status = FAILED
        others.append({"test": "(coverage)", "message": "listed but not run by the matrix: " + ", ".join(never_ran)})
    return {"status": status, "seconds": seconds, "test_seconds": round(test_seconds, 1), "cards": cards,
            "other_failures": others, "log": str(log), "exit": proc.returncode,
            "coverage": summary.read_text().rstrip() if summary.exists() else "",
            "setups": sum(r["setups"] for r in cards.values()), "launches": sum(r["launches"] for r in cards.values())}


# ---- the report -----------------------------------------------------------------------------------------------

def report(args, contract: dict | None, matrix: dict | None) -> int:
    names = list((contract or {}).get("roster") or (matrix or {}).get("cards") or [])
    print(f"arcade fidelity: {len(names)} card(s)" + (f" matching {args.card!r}" if args.card else ""))

    if contract:
        if contract["status"] == NOT_RUN:
            print(f"  1 contract  NOT RUN  {contract['why']}")
        else:
            print(f"  1 contract  {contract['status']:7}  {contract['new']} new finding(s), {contract['open']} known open "
                  f"defect(s), {contract['accepted']} accepted exception(s)   [{contract['seconds']} s]")
            for line in contract["stale_baseline"]:
                print(f"      STALE BASELINE: '{line}' matches no finding - delete the line")
    if matrix:
        if matrix["status"] == NOT_RUN:
            print(f"  2 matrix    NOT RUN  {matrix['why']}")
        else:
            wrong = sum(r["mismatch_count"] for r in matrix["cards"].values())
            print(f"  2 matrix    {matrix['status']:7}  {len(matrix['cards'])} card(s), {matrix['setups']:,} setups, "
                  f"{matrix['launches']:,} launches checked, {wrong} mismatch(es)   "
                  f"[{matrix['seconds']} s, {matrix['test_seconds']} s of it tests]")
            for other in matrix["other_failures"]:
                print(f"      FAILED {other['test']}: {other['message']}")
    print("  - real play: not part of this command (the scene loads, the vessels fly; Unity or Amoebius): "
          "Docs/LAUNCH/SMOKE_TEST.md")

    rows = []
    for name in names:
        c = ((contract or {}).get("cards") or {}).get(name)
        m = ((matrix or {}).get("cards") or {}).get(name)
        marks = []
        if c and c["new"]:
            marks.append(f"{len(c['new'])} NEW contract finding(s)")
        if c and c["open"]:
            marks.append(f"{len(c['open'])} known open")
        if m and m["mismatch_count"]:
            marks.append(f"{m['mismatch_count']} LAUNCH MISMATCH(ES)")
        if marks or args.table:
            ran = f"{m['setups']} setups, {m['launches']} launches" if m else ""
            rows.append((name, (c or {}).get("display") or "", ran, "; ".join(marks) or "clean", c, m))
    shared = [(n, c) for n, c in ((contract or {}).get("cards") or {}).items() if c["shared"] and (c["new"] or c["open"])]

    if rows or shared:
        print()
        width = max([len(r[0]) for r in rows] + [len(n) for n, _ in shared])
        for name, display, ran, verdict, c, m in rows:
            print(f"  {name.ljust(width)}  {display[:22].ljust(22)}  {ran.ljust(26)}  {verdict}")
            for finding in (c or {}).get("new", []):
                print(f"      NEW   {finding}")
            if args.table or args.card:
                for finding in (c or {}).get("open", []):
                    print(f"      open  {finding}")
            for line in (m or {}).get("mismatches", []):
                print(f"      {line}")
        for name, c in shared:
            print(f"  {name.ljust(width)}  {len(c['new'])} new, {len(c['open'])} known open (every card)")
            for finding in c["new"]:
                print(f"      NEW   {finding}")

    if matrix and matrix.get("coverage") and (args.table or args.card):
        print("\n  what the matrix pressed in this run:")
        for line in matrix["coverage"].splitlines():
            print("    " + line)
    if matrix and matrix["status"] == FAILED:
        print(f"\n  A mismatch reads: card [setup, seed N] STAGE -> STAGE field: expected -> actual. The same --card,\n"
              f"  --setups and --seed reproduce it exactly. Full log: {matrix['log']}")

    ran = [layer for layer in (contract, matrix) if layer]
    code = 2 if any(l["status"] == NOT_RUN for l in ran) else 1 if any(l["status"] == FAILED for l in ran) else 0
    print(f"\narcade fidelity: {('OK', 'FAILED', 'INCOMPLETE - a layer did not run')[code]}")

    if args.json:
        Path(args.json).write_text(json.dumps({
            "card_filter": args.card, "setups": args.setups, "seed": args.seed, "reopen": args.reopen,
            "exit": code, "contract": contract, "matrix": matrix}, indent=1) + "\n")
    return code


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--card", help="part of a card's asset name or of the name a player reads (Slingshot, 'Skim Race')")
    ap.add_argument("--setups", type=int, help="random setups a card in the matrix (default 12)")
    ap.add_argument("--seed", type=int, help="the base seed of the matrix's random setups (default 20261213)")
    ap.add_argument("--reopen", action="store_true",
                    help="also hold a re-opened card to what it was last launched with (ARCADE_FIDELITY_REOPEN)")
    ap.add_argument("--only", choices=("contract", "matrix"), help="run one layer")
    ap.add_argument("--table", action="store_true", help="print a row for every card")
    ap.add_argument("--json", metavar="PATH", help="write the per-card result as JSON")
    args = ap.parse_args()

    contract = run_contract(args.card or "")          # always read: it is also the roster the matrix is held to
    if contract["status"] != NOT_RUN and args.card and not contract["roster"]:
        print(f"arcade fidelity: no listed card matches {args.card!r}", file=sys.stderr)
        return 2
    matrix = None
    if args.only != "contract":
        print("arcade fidelity: building and running the launch matrix (about 2 minutes)...", file=sys.stderr, flush=True)
        matrix = run_matrix(args, contract.get("roster") or [])
    return report(args, None if args.only == "matrix" else contract, matrix)


if __name__ == "__main__":
    sys.exit(main())
