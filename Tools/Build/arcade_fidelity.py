#!/usr/bin/env python3
"""Arcade fidelity: one command for every headless check of the Arcade and Arena cards. No Unity.

    python3 Tools/Build/arcade_fidelity.py                    # every listed card, both layers (about 2 minutes)
    python3 Tools/Build/arcade_fidelity.py --card Slingshot   # one game (a new one, say): part of its name
    python3 Tools/Build/arcade_fidelity.py --setups 150       # more random setups a card (default 12)
    python3 Tools/Build/arcade_fidelity.py --seed 7           # another base seed (a failure prints the seed it ran)
    python3 Tools/Build/arcade_fidelity.py --only contract    # the static layer alone: seconds, Python only
    python3 Tools/Build/arcade_fidelity.py --only matrix      # the launch matrix alone
    python3 Tools/Build/arcade_fidelity.py --card Slingshot --realplay   # ...and PLAY that card (about 5 minutes); it
                                                                         # lists what each setup's panel showed at Start
    python3 Tools/Build/arcade_fidelity.py --realplay         # ...and play the six quick cards (about 10 minutes)
    python3 Tools/Build/arcade_fidelity.py --realplay full    # ...and play every card, four setups each (hours)
    python3 Tools/Build/arcade_fidelity.py --realplay full --match-seconds 90   # the same sweep, fast (see 3 below)
    python3 Tools/Build/arcade_fidelity.py --only realplay --realplay full --match-seconds 90 --share 2/3
                                                              # one of three machines' shares of that sweep
    python3 Tools/Build/arcade_fidelity.py --only realplay --played Logs/ModeFidelity   # judge a run already played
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
                (the scoreboard row); Play Again must seat the same match, and the card, opened again, must show
                what was last launched. It runs on the engine port through `prisma_edit_mode_tests/run.sh`, so it
                needs the .NET 10 SDK; about 0.3 s a card after a build of about 90 s.
                Report: Docs/Reports/ARCADE_LAUNCH_FIDELITY.md.

  3. real play  DOES IT HOLD WHEN THE GAME REALLY RUNS? Only with --realplay. The game is started headless on Amoebius
                (the engine port under Port/), one player a setup, and plays itself from the real menu and launch
                panel to the end screen (`Tools/Launch/realplay_amoebius.py`, Docs/LAUNCH/SMOKE_TEST.md "The fidelity
                run"): the panel's WIDGETS, the launch data, the vessels in the loaded scene and the scoreboard's
                TEXT must agree. One to four minutes a setup; the report tool's own copy of the rules
                (`smoke_report.py`) judges each setup. A setup is one of three things here: a MISMATCH (a stage
                differs from what the panel showed: exit 1), UNFINISHED (a stage was never read, most often
                because the match did not reach its end screen: exit 2, never a pass), or clean. Errors a match
                LOGGED are listed under the card and do not change the verdict: whether a match is healthy is
                the mode smoke test's question (`smoke_report.py check`), not this one's.
                A match gets --match-seconds game seconds (default: the smoke config's 600) to END BY ITSELF. After
                that the run raises the game's own turn-end event - what a turn monitor raises when its end
                condition is met - and reads the end screen the game then draws. Such a match is counted ("the run
                ended") and judged like any other: the four readings do not depend on how the match ended. So a
                small --match-seconds makes a sweep of every card fast without reading less. A race (a gate race,
                Skim Race) is never ended by the run - a turn end nobody finished restarts it - so it keeps the
                config's full budget to finish by itself, whatever --match-seconds says.
                A pass on Amoebius is not a Unity pass: the same run in Unity is in that document.

A card is covered by every layer the day it is added to `ArcadeGames.asset` or `ArenaGames.asset`: no layer holds
per-game code.

Exit code: 0 every layer that ran is clean; 1 a new contract finding, a launch mismatch or a real-play mismatch;
2 a layer could not run (no .NET 10 SDK, a build error, a missing file) or a real-play setup did not finish. A layer
that did not run, and a setup whose end screen was never read, are never reported as a pass.
"""
from __future__ import annotations

import argparse
import importlib.util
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
    "Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityRoutesTests.cs",   # the same class: the routes into a match
    "Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityHolesTests.cs",    # the same class: what the mutation audit asked for
    "Assets/_Scripts/Tests/Editor/ScoringRuleFieldedDomainTests.cs",     # its FakeStats, for the scoring-rule check
    "Assets/_Scripts/Tests/Editor/ArcadeLaunchRig.cs",
    "Assets/_Scripts/Tests/Editor/HomeHubPreferenceTests.cs",            # what a re-opened card restores
    "Assets/_Scripts/Tests/Editor/ConfigureShownDefaultsTests.cs",
    "Assets/_Scripts/Tests/Editor/LaunchDomainLockTests.cs",
    "Assets/_Scripts/Tests/Editor/PlacedAIDomainTests.cs",
    "Assets/_Scripts/Tests/Editor/RealPlayCompareTests.cs",              # the real-play layer's verdict, with its controls
]

REALPLAY = "Tools/Launch/realplay_amoebius.py"
REALPLAY_REPORT = "Tools/Launch/smoke_report.py"
PLAYER_PROJECT = "Port/src/CosmicShore.Player"
PLAYER_GB = 4.5          # one headless player's memory, with headroom (it uses 3.3 to 4 GB)

# Rows of the contract that speak for every card at once, not for one.
SHARED_ROWS = ("(platform)", "(menu)")

TRX_NS = {"t": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"}
CARD_LINE = re.compile(r"^(\w+): (\d+) setups, (\d+) launches checked, (\d+) Starts held")
CARD_CASE = re.compile(r'^(?:Arcade|Arena)Card_\w+\((-?\d+),"([^"]+)"\)$')

OK, FAILED, NOT_RUN, INCOMPLETE = "OK", "FAILED", "NOT RUN", "INCOMPLETE"

# How a real-play mismatch reads: the two readings its stage compares.
PLAY_STAGES = {"launched": "SHOWN -> LAUNCHED", "seated": "SHOWN -> SEATED", "reported": "SHOWN -> REPORTED",
               "rematch": "SEATED -> PLAY AGAIN", "remembered": "LAST LAUNCH -> RE-OPENED"}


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
        cards[name] = {"display": row.get("display"), "scene": row.get("scene"), "mode": row.get("mode"),
                       "shared": shared, **mine}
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
    # A re-opened card is held to what it was last launched with by default (the suite's own default); --no-reopen
    # turns that check off, for a run that looks at the launch alone.
    if args.no_reopen:
        env["ARCADE_FIDELITY_REOPEN"] = "0"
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
            # A test of the rig itself (a negative control, the shown-defaults suite): anything but a pass is a
            # failure, a test that did not run included.
            if outcome != "Passed":
                others.append({"test": name, "message": message or f"outcome {outcome}"})
            continue
        if outcome == "NotExecuted":                 # left out by --card (the case ignores itself and says so)
            continue
        if outcome != "Passed":
            outcome = "Failed"                       # a timeout or an aborted case is a failed card, never a skip
        line = next((CARD_LINE.match(l) for l in stdout.splitlines() if CARD_LINE.match(l)), None)
        lines, count = mismatches_of(message) if outcome == "Failed" else ([], 0)
        cards[case.group(2)] = {"outcome": outcome, "setups": int(line.group(2)) if line else 0,
                                "launches": int(line.group(3)) if line else 0,
                                "held": int(line.group(4)) if line else 0, "mismatches": lines, "mismatch_count": count}

    # The verdict is read from the results, never from the runner's exit code: prisma_edit_mode_tests/summarize.py
    # counts the cases --card leaves out as failing, so a clean single-card run exits 1 there.
    failed = [c for c, r in cards.items() if r["outcome"] == "Failed"]
    status = FAILED if failed or others else OK
    if not cards:
        return {"status": NOT_RUN, "cards": {}, "seconds": seconds, "log": str(log),
                "why": f"the matrix ran no card case (exit {proc.returncode}); see {log}"}
    never_ran = [c for c in roster if c not in cards]
    if status == OK and never_ran:
        status = FAILED
        others.append({"test": "(coverage)", "message": "listed but not run by the matrix: " + ", ".join(never_ran)})
    return {"status": status, "seconds": seconds, "test_seconds": round(test_seconds, 1), "cards": cards,
            "other_failures": others, "log": str(log), "exit": proc.returncode,
            "coverage": summary.read_text().rstrip() if summary.exists() else "",
            "setups": sum(r["setups"] for r in cards.values()), "launches": sum(r["launches"] for r in cards.values())}


# ---- layer 3: real play on Amoebius ---------------------------------------------------------------------------

def run_realplay(args, contract: dict) -> dict:
    by_mode = {c["mode"]: name for name, c in contract["cards"].items() if not c["shared"] and c.get("mode")}
    started = time.time()
    if args.played:
        # A run that was already played (this tool's own, another machine's, or the Unity batchmode run's
        # -smokeOut): nothing is built or played, the same rules judge its summary.json.
        if not (REPO / REALPLAY_REPORT).exists():
            return {"status": NOT_RUN, "why": "missing: " + REALPLAY_REPORT, "cards": {}}
        out = Path(args.played).expanduser().resolve()
        summary = out / "summary.json" if out.is_dir() else out
        if not summary.exists():
            return {"status": NOT_RUN, "cards": {}, "why": f"no summary.json at {args.played}"}
        return judge_realplay(args, summary, by_mode, started, str(summary.parent), "")

    missing = [f for f in (REALPLAY, REALPLAY_REPORT, PLAYER_PROJECT) if not (REPO / f).exists()]
    if missing:
        return {"status": NOT_RUN, "why": "missing: " + ", ".join(missing), "cards": {}}
    root = dotnet10()
    if not root:
        return {"status": NOT_RUN, "cards": {}, "why": "no .NET 10 SDK (the matrix layer's message says how to install it)"}
    env = dict(os.environ, DOTNET_ROOT=root, PATH=root + os.pathsep + os.environ.get("PATH", ""),
               DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1")

    work = Path(os.environ.get("TMPDIR") or "/tmp") / "arcade_fidelity_realplay"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    log = work / "run.log"
    with open(log, "w") as fh:
        build = subprocess.run(["dotnet", "build", PLAYER_PROJECT, "-v", "q", "-nologo"], cwd=REPO, env=env,
                               stdout=fh, stderr=subprocess.STDOUT)
    if build.returncode != 0:
        tail = "\n".join(log.read_text(errors="replace").splitlines()[-15:])
        return {"status": NOT_RUN, "cards": {}, "log": str(log),
                "why": f"the Amoebius player did not build (exit {build.returncode}); the end of {log}:\n{tail}"}

    command = [sys.executable, REALPLAY, "--set", args.realplay, "--out", str(work / "out"), "--jobs", str(jobs_for(args))]
    if args.card:
        command += ["--modes", ",".join(by_mode)]
    if args.match_seconds:
        command += ["--budget", str(args.match_seconds)]
    if args.share:
        command += ["--share", args.share]
    with open(log, "a") as fh:
        played = subprocess.run(command, cwd=REPO, env=env, stdout=fh, stderr=subprocess.STDOUT)
    summary = work / "out" / "summary.json"
    if played.returncode == 2 or not summary.exists():
        tail = "\n".join(log.read_text(errors="replace").splitlines()[-15:])
        return {"status": NOT_RUN, "cards": {}, "log": str(log),
                "why": f"the real-play run could not start (exit {played.returncode}); the end of {log}:\n{tail}"}
    return judge_realplay(args, summary, by_mode, started, str(work / "out"), str(log))


def judge_realplay(args, summary: Path, by_mode: dict, started: float, out: str, log: str) -> dict:
    """Every setup of a played run, sorted into mismatch, unfinished and clean (and what it logged)."""
    data = json.loads(summary.read_text())
    wanted = set(by_mode) if args.card else None
    judge = load_judge()
    judge.link_remembered(data)        # a "remembered" setup is held to the launch before it

    cards, setups, skipped = {}, 0, []
    for entry in data["modes"]:
        if wanted is not None and entry["mode"] not in wanted:
            continue                           # --card with --played: the other cards of that run are not asked about
        name = by_mode.get(entry["mode"], entry["mode"])
        if entry.get("status") == "skipped":
            if name not in skipped:
                skipped.append(name)
            continue
        setups += 1
        row = cards.setdefault(name, {"setups": 0, "seconds": 0.0, "mismatches": [], "unfinished": [], "logged": [],
                                      "ended": [], "shown": [], "redealt": []})
        row["setups"] += 1
        row["seconds"] = round(row["seconds"] + float(entry.get("wallSeconds") or 0), 1)
        fidelity = entry.get("fidelity") or {}
        label = f"{entry.get('setupLabel')}" + (f", seed {entry['seed']}" if entry.get("seed") else "")
        # What the panel showed when Start was pressed, in words: the readable record of what was played.
        row["shown"].append(f"[{label}] {judge.roster_words(fidelity.get('shown') or {})}")

        # 1. Mismatches: the report tool's own comparison of the stages; the engine's list when it saw one more.
        found = judge.fidelity_mismatches(fidelity) or judge.engine_only_mismatches(fidelity)
        for m in found:
            stage = str(m.get("stage", ""))
            row["mismatches"].append(f"[{label}] {PLAY_STAGES.get(stage, 'SHOWN -> ' + stage.upper())} {m.get('field')}: "
                                     f"{m.get('shown')} -> {m.get('actual')}")

        # 2. Unfinished: a reading that was never taken. Not a mismatch, and never a pass.
        why = ""
        if entry.get("status") == "not_run":
            why = "not played"
        elif entry.get("harnessFault"):
            why = f"did not finish: {entry['harnessFault']}"
        elif not fidelity.get("ran"):
            why = "no result was recorded"
        else:
            unread = [k for k in ("shown", "launched", "seated", "reported") if not (fidelity.get(k) or {}).get("read")]
            if unread:
                why = "the " + ", ".join(unread) + " stage was not read"
                if not entry.get("gameEnded"):
                    why += (f" (the match did not end within {float(entry.get('matchBudgetSeconds') or 0):g} game "
                            f"seconds, so there was no end screen)")
            elif fidelity.get("rematchAsked") and not (fidelity.get("rematch") or {}).get("read"):
                why = "Play Again was pressed and the second match was not read"
            elif fidelity.get("_lastUnknown"):
                why = judge.REMEMBERED_NOT_JUDGED

        # 3. Logged: what the match wrote to the error log while every stage was read. Listed, not counted.
        errors, exceptions = int(entry.get("errors") or 0), int(entry.get("exceptions") or 0)
        if errors or exceptions:
            first = str((entry.get("firstErrors") or [""])[0])
            row["logged"].append(f"[{label}] {exceptions} exception(s), {errors} error(s) logged; first: {first[:150]}")
        elif not found and not why:
            # The report tool also makes the smoke test's own checks (a seat with no vessel, no AI moving, ...).
            # A setup it fails for a reason not named above is not a pass here either.
            result, reason = judge.verdict(entry)
            if result == judge.FAILED:
                why = reason
        if why:
            row["unfinished"].append(f"[{label}] {why}")

        # 4. Ended by the run: the match had not ended by itself within its budget, so the run raised the game's own
        #    turn-end event and read the end screen that followed. The stages are judged as usual; this is only said.
        if judge.ended_by_the_run(entry):
            row["ended"].append(f"[{label}] the match had not ended by itself after "
                                f"{float(entry.get('matchBudgetSeconds') or 0):g} game seconds")

        # 5. Dealt again: Play Again gave an AI nobody picked a hull for another hull. The panel showed no hull for
        #    that seat, so nothing it showed is contradicted; the seat's team and level are held. Said, not failed.
        for line in judge.dealt_again(fidelity):
            row["redealt"].append(f"[{label}] {line}")

    for row in cards.values():
        row["problems"] = row["mismatches"] + row["unfinished"]
    count = {k: sum(len(r[k]) for r in cards.values()) for k in ("mismatches", "unfinished", "logged", "ended", "redealt")}
    return {"status": FAILED if count["mismatches"] else INCOMPLETE if count["unfinished"] else OK,
            "seconds": round(time.time() - started, 1), "cards": cards, "setups": setups, "skipped": skipped,
            "mismatches": count["mismatches"], "unfinished": count["unfinished"], "logged": count["logged"],
            "ended": count["ended"], "redealt": count["redealt"], "match_seconds": data.get("matchBudgetSeconds"),
            "problems": count["mismatches"] + count["unfinished"], "set": data.get("fidelity") or args.realplay,
            "engine": data.get("engine") or "unity", "commit": data.get("commit") or "", "share": data.get("share") or "",
            "uncommitted": bool(data.get("uncommittedChanges")),
            "played_before": bool(args.played), "out": out, "log": log}


def load_judge():
    """The report tool, as a module: its rules judge each real-play setup (Tools/Launch/smoke_report.py)."""
    spec = importlib.util.spec_from_file_location("arcade_fidelity_smoke_report", REPO / REALPLAY_REPORT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def jobs_for(args) -> int:
    """Players at once: what the free memory holds, three at most (four ran a 16 GB machine out of memory)."""
    if args.jobs:
        return max(1, args.jobs)
    free_gb = 8.0
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                free_gb = int(line.split()[1]) / 1048576
    except OSError:
        pass
    return max(1, min(3, int(free_gb // PLAYER_GB), os.cpu_count() or 1))


# ---- the report -----------------------------------------------------------------------------------------------

def report(args, contract: dict | None, matrix: dict | None, realplay: dict | None) -> int:
    names = list((contract or {}).get("roster") or (matrix or {}).get("cards") or (realplay or {}).get("cards") or [])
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
    if realplay:
        if realplay["status"] == NOT_RUN:
            print(f"  3 real play NOT RUN  {realplay['why']}")
        else:
            where = "Amoebius" if realplay["engine"] == "amoebius" else "Unity"
            took = (f"a run played earlier, commit {realplay['commit'][:10] or 'not recorded'}"
                    + (" plus uncommitted changes" if realplay.get("uncommitted") else "")
                    if realplay["played_before"] else f"{realplay['seconds']} s")
            share = f" (share {realplay['share']} of the cards)" if realplay.get("share") else ""
            print(f"  3 real play {realplay['status']:10}  {len(realplay['cards'])} card(s) played on {where}{share}, "
                  f"{realplay['setups']} setups: {realplay['mismatches']} mismatch(es), {realplay['unfinished']} "
                  f"unfinished, {realplay['logged']} that logged errors, {realplay['ended']} match(es) the run ended   "
                  f"[{took}; results in {realplay['out']}]")
            if not realplay["cards"]:
                print("      no setup of the asked card(s) is in that run")
            if realplay["skipped"]:
                print(f"      not played (excluded by the smoke config): {', '.join(realplay['skipped'])}")
    else:
        print("  - real play: not asked for (--realplay plays the cards on Amoebius; in Unity: Docs/LAUNCH/SMOKE_TEST.md)")

    rows = []
    for name in names:
        c = ((contract or {}).get("cards") or {}).get(name)
        m = ((matrix or {}).get("cards") or {}).get(name)
        p = ((realplay or {}).get("cards") or {}).get(name)
        marks = []
        if c and c["new"]:
            marks.append(f"{len(c['new'])} NEW contract finding(s)")
        if c and c["open"]:
            marks.append(f"{len(c['open'])} known open")
        if m and m["mismatch_count"]:
            marks.append(f"{m['mismatch_count']} LAUNCH MISMATCH(ES)")
        if p and p["mismatches"]:
            marks.append(f"{len(p['mismatches'])} REAL-PLAY MISMATCH(ES)")
        if p and p["unfinished"]:
            marks.append(f"{len(p['unfinished'])} setup(s) unfinished")
        if p and p["logged"]:
            marks.append(f"{len(p['logged'])} setup(s) logged errors")
        if p and p.get("redealt"):
            marks.append("Play Again dealt an unpicked AI another hull (a decision, not a mismatch)")
        if marks or args.table or args.card:       # a card that was asked for by name gets its row, clean or not
            ran = f"{m['setups']} setups, {m['launches']} launches" if m else ""
            if p:
                ran = (ran + "; " if ran else "") + f"played {p['setups']}"
            rows.append((name, (c or {}).get("display") or "", ran, "; ".join(marks) or "clean", c, m, p))
    shared = [(n, c) for n, c in ((contract or {}).get("cards") or {}).items() if c["shared"] and (c["new"] or c["open"])]

    if rows or shared:
        print()
        width = max([len(r[0]) for r in rows] + [len(n) for n, _ in shared])
        for name, display, ran, verdict, c, m, p in rows:
            print(f"  {name.ljust(width)}  {display[:22].ljust(22)}  {ran.ljust(26)}  {verdict}")
            for line in (p or {}).get("mismatches", []):
                print(f"      PLAY  {line}")
            for line in (p or {}).get("unfinished", []):
                print(f"      unfinished  {line}")
            for line in (p or {}).get("logged", []):
                print(f"      logged  {line}")
            if args.table or args.card:
                for line in (p or {}).get("shown", []):
                    print(f"      played  {line}")
                for line in (p or {}).get("ended", []):
                    print(f"      ended by the run  {line}")
            for line in (p or {}).get("redealt", []):
                print(f"      Play Again dealt another hull  {line}")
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

    if realplay and realplay["status"] in (FAILED, INCOMPLETE):
        print(f"\n  A PLAY line reads: [setup, seed] SHOWN -> STAGE field: what the panel showed -> what that stage had.\n"
              f"  An unfinished setup is not a mismatch and not a pass: a reading was never taken (the match did not\n"
              f"  reach its end screen, or the player stopped). Each setup's presses and four stages:\n"
              f"  {realplay['out']}/modes/<Mode>.<setup>.json")

    if realplay and realplay.get("ended"):
        print(f"\n  {realplay['ended']} match(es) the run ended: the match had not ended by itself within its budget, so the\n"
              f"  game's own turn-end event was raised and the end screen that followed was read and judged like any\n"
              f"  other. Not a failure (--table names them; --match-seconds sets the budget).")

    if realplay and realplay.get("redealt"):
        print(f"\n  Play Again dealt another hull in {realplay['redealt']} setup(s): an arena AI nobody picked a hull for is\n"
              f"  dealt one at random by the match, and the rematch deals again. The panel showed no hull for that seat\n"
              f"  and its team and level were kept, so it is not a mismatch; whether a rematch should keep the first\n"
              f"  deal is a design decision (Docs/Reports/ARCADE_REALPLAY_FIDELITY.md, 3.2).")

    ran = [layer for layer in (contract, matrix, realplay) if layer]
    code = (2 if any(l["status"] in (NOT_RUN, INCOMPLETE) for l in ran)
            else 1 if any(l["status"] == FAILED for l in ran) else 0)
    print(f"\narcade fidelity: {('OK', 'FAILED', 'INCOMPLETE - a layer did not run, or a played setup did not finish')[code]}")

    if args.json:
        Path(args.json).write_text(json.dumps({
            "card_filter": args.card, "setups": args.setups, "seed": args.seed, "reopen": not args.no_reopen,
            "exit": code, "contract": contract, "matrix": matrix, "realplay": realplay}, indent=1) + "\n")
    return code


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--card", help="part of a card's asset name or of the name a player reads (Slingshot, 'Skim Race')")
    ap.add_argument("--setups", type=int, help="random setups a card in the matrix (default 12)")
    ap.add_argument("--seed", type=int, help="the base seed of the matrix's random setups (default 20261213)")
    ap.add_argument("--no-reopen", action="store_true",
                    help="do not hold a re-opened card to what it was last launched with (ARCADE_FIDELITY_REOPEN=0); "
                         "that check is on by default")
    ap.add_argument("--reopen", action="store_true",
                    help="accepted and ignored: the re-open check is on by default since 2026-12-13")
    ap.add_argument("--only", choices=("contract", "matrix", "realplay"), help="run one layer")
    ap.add_argument("--realplay", nargs="?", const="quick", choices=("quick", "full"),
                    help="also PLAY the cards on Amoebius: quick = default + one random setup (without --card: the "
                         "smoke config's six quick cards); full = default + two random + remembered, every card")
    ap.add_argument("--played", metavar="DIR",
                    help="judge a real-play run that was ALREADY played instead of playing one: the folder holding "
                         "its summary.json (this tool's own results folder, realplay_amoebius.py's --out, or the "
                         "Unity run's -smokeOut)")
    ap.add_argument("--match-seconds", type=float, metavar="N",
                    help="game seconds a played match may take to end by itself before the run ends it through the "
                         "game's own turn-end event (default: the smoke config's 600). What is shown, launched, "
                         "seated and reported does not depend on how the match ended, so a small number (90) makes "
                         "a sweep of every card fast. A race is never ended by the run and keeps the full budget")
    ap.add_argument("--share", metavar="K/N", default="",
                    help="--realplay on several machines: play the K-th of N equal shares of the cards; machines "
                         "given 1/N .. N/N play every card once between them")
    ap.add_argument("--jobs", type=int, help="players at once in --realplay (default: what the free memory holds, 3 at most)")
    ap.add_argument("--table", action="store_true", help="print a row for every card")
    ap.add_argument("--json", metavar="PATH", help="write the per-card result as JSON")
    args = ap.parse_args()

    contract = run_contract(args.card or "")          # always read: it is also the roster the matrix is held to
    if contract["status"] != NOT_RUN and args.card and not contract["roster"]:
        print(f"arcade fidelity: no listed card matches {args.card!r}", file=sys.stderr)
        return 2
    if (args.only == "realplay" or args.played) and not args.realplay:
        args.realplay = "quick"
    matrix = realplay = None
    if args.only in (None, "matrix"):
        print("arcade fidelity: building and running the launch matrix (about 2 minutes)...", file=sys.stderr, flush=True)
        matrix = run_matrix(args, contract.get("roster") or [])
    if args.realplay and args.only in (None, "realplay"):
        if contract["status"] == NOT_RUN:
            realplay = {"status": NOT_RUN, "cards": {}, "why": "the roster could not be read: " + contract["why"]}
        else:
            if not args.played:
                print("arcade fidelity: building the Amoebius player and playing the cards (minutes a card)...",
                      file=sys.stderr, flush=True)
            realplay = run_realplay(args, contract)
    return report(args, contract if args.only in (None, "contract") else None, matrix, realplay)


if __name__ == "__main__":
    sys.exit(main())
