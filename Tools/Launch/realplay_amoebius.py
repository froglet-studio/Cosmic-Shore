#!/usr/bin/env python3
"""realplay_amoebius.py - the real-play fidelity run, played on Amoebius (no Unity needed).

For every chosen card and every setup it starts the Amoebius player headless (offline, silent), waits for nothing
itself, and sends ONE line to the player's control port:

    do console fidelity <Mode> <default|seed> <out.json> [rematch] ...

That is the game's own `fidelity` console command (Assets/_Scripts/System/RealPlayFidelity/RealPlayConsoleCommand.cs).
The game then plays the setup by itself, from the menu's real launch panel to the end screen, with the same
RealPlayRun the Unity mode smoke test ticks (Docs/LAUNCH/SMOKE_TEST.md, "The fidelity run"). This script only starts
players, collects the JSON each one writes and lays the run out as the Unity run does (summary.json + modes/*.json),
so `python3 Tools/Launch/smoke_report.py fidelity <dir>` reads either.

    python3 Tools/Launch/realplay_amoebius.py --set quick --out Logs/ModeFidelityAmoebius
    python3 Tools/Launch/realplay_amoebius.py --set full  --out Logs/ModeFidelityAmoebius --jobs 3
    python3 Tools/Launch/realplay_amoebius.py --modes SkimRace,Joust --randoms 4
    python3 Tools/Launch/realplay_amoebius.py --set full --budget 90     the fast sweep (see below)
    python3 Tools/Launch/realplay_amoebius.py --set full --budget 90 --share 2/3   the second of three machines' shares

A MATCH THAT DOES NOT END BY ITSELF. A match gets --budget game seconds (default: the smoke config's
matchBudgetSeconds) to end by itself. After that the game's own turn-end event is raised - what a turn monitor raises
when its end condition is met - so the game's own end chain runs and the end screen is still read. The entry counts
the raises (turnEndsRaised) and its notes say so. What the panel showed, what was launched, who was seated and what
the end screen reports do not depend on how the match ended, so a small --budget makes a sweep of the whole catalogue
fast; --no-end stops such a setup at the budget instead (its end screen is then not read).

A RACE IS NEVER ENDED BY THE RUN. A race (a gate race, Skim Race) ends only when a racer reaches its objective; its
controller answers a turn end nobody finished with a new round, so a raised turn end would restart the race. A race
therefore gets --race-budget game seconds (default: the smoke config's matchBudgetSeconds, whatever --budget says) to
finish by itself, and a race nobody finishes in that time is a setup that did not finish. The result says which
matches are races (endsOnItsObjective; RealPlayRun.EndsOnlyOnItsObjective names the controllers).

Needs the player built first (.NET 10; Port/CLAUDE.md):
    dotnet build Port/src/CosmicShore.Player

One card's setups run in order in ONE fresh profile (default, the randoms, then "remembered": the card opened once
more and started untouched), so the remembered setup really is what the earlier launches left. Cards run in parallel
(--jobs), each with a profile and a port of its own (one port a card, from --port upwards; a second run on the same
machine needs another --port, and the runner refuses to start on a port something already answers on). It never starts
an online game (COSMIC_SHORE_NET=off).

What Amoebius is and is not: the same Assets/_Scripts compiled against Froglet's own engine. A mismatch it shows is in
the game's code path and is worth a look; a pass is not a Unity pass (the scene and prefab loading, uGUI and Netcode
are the engine's re-implementations). The Unity run stays the one that counts.

`python3 Tools/Launch/realplay_amoebius.py self-test` checks the status each entry is written with (no player needed).

READER: writes only under --out and the throwaway profiles it deletes afterwards. Exit 0 = every setup passed the
fidelity check, 1 = a mismatch, a fault or a setup that never finished, 2 = the run could not start.
"""
import argparse
import concurrent.futures
import datetime
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG = os.path.join(ROOT, "Assets", "_SO_Assets", "Launch", "ModeSmokeConfig.asset")
PLAYER = os.path.join(ROOT, "Port", "src", "CosmicShore.Player", "bin", "Debug", "net10.0", "CosmicShore")
ENUM = os.path.join(ROOT, "Assets", "_Scripts", "Data", "Enums", "GameModes.cs")


# ── the rosters, read from the assets (no Unity) ─────────────────────────────
def _asset_of(guid):
    out = subprocess.run(["git", "-C", ROOT, "grep", "-l", "guid: " + guid, "--", "Assets/*.asset.meta"],
                         capture_output=True, text=True).stdout.split()
    return os.path.join(ROOT, out[0][:-5]) if out else None


def _scalar(text, key, default=""):
    m = re.search(r"^\s*" + re.escape(key) + r":[ \t]*(.*)$", text, re.M)
    return m.group(1).strip() if m else default


def read_config():
    with open(CONFIG, encoding="utf-8") as fh:
        text = fh.read()
    with open(ENUM, encoding="utf-8") as fh:
        names = {int(v): k for k, v in re.findall(r"(\w+)\s*=\s*(\d+)", fh.read())}

    def int_list(key):
        m = re.search(r"^  " + key + r":\n((?:  - .*\n)*)", text, re.M)
        return [int(x) for x in re.findall(r"- (\d+)", m.group(1))] if m else []

    rosters = re.findall(r"guid: ([0-9a-f]{32})", text.split("rosters:")[1].split("excluded:")[0])
    cards, seen = [], set()
    for guid in rosters:
        path = _asset_of(guid)
        if not path:
            continue
        with open(path, encoding="utf-8") as fh:
            body = fh.read()
        for card_guid in re.findall(r"guid: ([0-9a-f]{32})", body.split("Games:")[1] if "Games:" in body else ""):
            card_path = _asset_of(card_guid)
            if not card_path:
                continue
            with open(card_path, encoding="utf-8") as fh:
                card = fh.read()
            mode_id = int(_scalar(card, "Mode", "0"))
            if mode_id in seen or mode_id not in names:
                continue
            seen.add(mode_id)
            cards.append({"mode": names[mode_id], "modeId": mode_id, "scene": _scalar(card, "SceneName")})
    excluded = {int(m): r.strip() for m, r in re.findall(r"- Mode: (\d+)\n\s+Reason: (.*)", text)}
    return {
        "cards": cards,
        "excluded": excluded,
        "quick": [names[i] for i in int_list("fidelityQuickModes") if i in names],
        "randoms": int(_scalar(text, "fidelityRandomSetups", "2")),
        "baseSeed": int(_scalar(text, "fidelityBaseSeed", "20261213")),
        "presses": int(_scalar(text, "fidelityPresses", "6")),
        "remembered": _scalar(text, "fidelityRememberedSetup", "1") == "1",
        "rematch": _scalar(text, "fidelityRematch", "1") == "1",
        "timeScale": float(_scalar(text, "timeScale", "4")),
        "budget": float(_scalar(text, "matchBudgetSeconds", "600")),
        # What a race gets: the config's own budget, even when --budget shortens every other match.
        "raceBudget": float(_scalar(text, "matchBudgetSeconds", "600")),
        "endAtBudget": _scalar(text, "fidelityEndsMatchAtBudget", "1") == "1",
    }


def setups_for(cfg, card, which, randoms):
    """The same list, in the same order, as ModeSmokeLauncher.SetupsFor."""
    setups = [("default", "default", 0, cfg["rematch"])]
    count = min(1, randoms) if which == "quick" else randoms
    for i in range(1, count + 1):
        setups.append(("random", "r%d" % i, cfg["baseSeed"] + card["modeId"] * 1000 + i, False))
    if which == "full" and cfg["remembered"]:
        setups.append(("remembered", "remembered", 0, False))
    return setups


# ── one player per setup ─────────────────────────────────────────────────────
def dotnet_root():
    """Where the .NET 10 runtime is, when DOTNET_ROOT does not say: beside `dotnet` on PATH, or the usual installs."""
    on_path = shutil.which("dotnet")
    candidates = [os.path.dirname(os.path.realpath(on_path))] if on_path else []
    candidates += [os.path.expanduser("~/.dotnet10"), "/opt/dotnet", os.path.expanduser("~/.dotnet")]
    for path in candidates:
        if os.path.isdir(os.path.join(path, "shared", "Microsoft.NETCore.App")):
            return path
    return ""


def _control(port, cmd, arg="", timeout=20):
    data = json.dumps({"cmd": cmd, "arg": arg}).encode()
    with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:%d/" % port, data=data), timeout=timeout) as r:
        return json.loads(r.read().decode() or "{}")


def port_in_use(port):
    """True when something already answers on a control port. Two runs on one machine that share a port share a
    player: it takes both runs' commands, and both runs fail with "the player exited before the setup finished"."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def play_setup(card, setup, label, seed, rematch, cfg, out_dir, port, profile, timeout):
    """Returns (file dict or None, fault, wall seconds)."""
    out = os.path.join(out_dir, "raw", "%s.%s.json" % (card["mode"], label))
    log = os.path.join(out_dir, "logs", "%s.%s.log" % (card["mode"], label))
    for path in (out, log):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    env = dict(os.environ, COSMIC_SHORE_NET="off", COSMIC_SHORE_AUDIO="off", COSMIC_SHORE_PROFILE=profile)
    if "DOTNET_ROOT" not in env and dotnet_root():
        env["DOTNET_ROOT"] = dotnet_root()   # the apphost exits 131 ("You must install .NET") without it
    started = time.time()
    with open(log, "w") as log_file:
        player = subprocess.Popen([PLAYER, "--headless", "--control-port", str(port)], env=env,
                                  stdout=log_file, stderr=subprocess.STDOUT, cwd=ROOT)
    fault = None
    try:
        line = "console fidelity %s %s %s steps=%d scale=%g budget=%g racebudget=%g end=%d%s" % (
            card["mode"], "default" if setup != "random" else str(seed), out, cfg["presses"], cfg["timeScale"],
            cfg["budget"], race_budget(cfg), 1 if cfg.get("endAtBudget", True) else 0, " rematch" if rematch else "")
        sent = False
        while time.time() - started < 60 and not sent:
            if player.poll() is not None:
                fault = "the player exited before the control port answered (exit %s)" % player.returncode
                break
            try:
                answer = _control(port, "do", line).get("output", "")
                sent = True
                if "running" not in answer:
                    fault = "the fidelity command was refused: " + answer.strip()[:200]
            except OSError:
                time.sleep(0.5)
        if not sent and fault is None:
            fault = "the control port did not answer within 60 s"
        while fault is None and not os.path.exists(out):
            if player.poll() is not None:
                fault = "the player exited before the setup finished (exit %s)" % player.returncode
            elif time.time() - started > timeout:
                phase = ""
                try:
                    phase = _control(port, "do", "console fidelity").get("output", "").strip()[-160:]
                except OSError:
                    pass
                fault = "the setup did not finish within %d s (%s)" % (timeout, phase)
                # Ask the game to end the run: it writes the stages it had already read.
                try:
                    _control(port, "do", "console fidelity stop")
                    for _ in range(40):
                        if os.path.exists(out):
                            break
                        time.sleep(0.5)
                except OSError:
                    pass
            else:
                time.sleep(1.0)
    finally:
        try:
            _control(port, "quit", timeout=5)
        except OSError:
            pass
        try:
            player.wait(timeout=15)
        except subprocess.TimeoutExpired:
            player.kill()
    data = None
    if os.path.exists(out):
        time.sleep(0.2)
        with open(out, encoding="utf-8") as fh:
            data = json.load(fh)
    return data, fault, time.time() - started


def entry_for(card, setup, label, seed, rematch, cfg, data, fault, wall):
    """A summary entry with ModeSmokeResult's keys, so smoke_report.py judges it like a Unity entry."""
    result = (data or {}).get("result") or {}
    result["setup"] = setup
    entry = {
        "mode": card["mode"], "modeId": card["modeId"], "scene": card["scene"], "vessel": "",
        "intensity": 0, "players": 0, "status": "failed", "skipReason": "", "failure": "",
        "inBuild": True,
        "reachedMenu": bool(result.get("reachedMenu")), "sceneLoaded": bool(result.get("sceneLoaded")),
        "turnStarted": bool(result.get("turnStarted")), "seats": int(result.get("seats", 0)),
        "aiSeats": int(result.get("aiSeats", 0)), "movingSeats": int(result.get("movingSeats", 0)),
        "gameEnded": bool(result.get("gameEnded")),
        "turnEndsRaised": int(result.get("turnEndsRaised", 0)),
        "errors": int((data or {}).get("errors", 0)), "exceptions": int((data or {}).get("exceptions", 0)),
        "harnessFault": fault or (result.get("fault", "") if not result.get("turnStarted") else ""),
        "gameSeconds": float(result.get("gameSeconds", 0)), "wallSeconds": round(wall, 1),
        # A race is given the race budget (the run cannot end it); every other match the match budget.
        "endsOnItsObjective": bool(result.get("endsOnItsObjective")),
        "matchBudgetSeconds": race_budget(cfg) if result.get("endsOnItsObjective") else cfg["budget"],
        "phaseReached": result.get("phaseReached", ""),
        "notes": "; ".join(result.get("notes", []) + ([result["fault"]] if result.get("fault") and result.get("turnStarted") else [])),
        "firstErrors": (data or {}).get("firstErrors", []),
        "setup": setup, "setupLabel": label, "seed": seed, "rematch": rematch,
        "fidelity": result if data else {"ran": False},
    }
    entry["status"], entry["failure"] = entry_verdict(entry)
    return entry


def entry_verdict(entry):
    """(status, first failed check): the checks ModeSmokeResult.Evaluate makes in the Unity run - the seven smoke
    checks, then the fidelity check - on the engine's own facts. smoke_report.py judges the same facts again."""
    f = entry.get("fidelity") or {}
    checks = [
        (not entry["harnessFault"], "the run stopped: " + str(entry["harnessFault"])),
        (entry["reachedMenu"], "the boot never reached the menu with a local pilot"),
        (entry["sceneLoaded"], "the scene never loaded"),
        (entry["seats"] > 0, "no seat had a vessel"),
        (entry["turnStarted"], "the first turn never started (Ready was pressed)"),
        (entry["aiSeats"] >= entry["seats"], "%d of %d seats were not flown by the AI" % (entry["seats"] - entry["aiSeats"], entry["seats"])),
        (entry["movingSeats"] >= 1, "no AI vessel moved"),
        (entry["gameEnded"], "the game-over event never fired within %g game seconds" % entry["matchBudgetSeconds"]),
        (bool(f.get("ran")), "the fidelity run did not record this setup"),
    ]
    checks += [(bool((f.get(k) or {}).get("read")), "the %s stage was not read" % k)
               for k in ("shown", "launched", "seated", "reported")]
    checks += [
        (not f.get("mismatches"), "%d fidelity mismatch(es)" % len(f.get("mismatches") or [])),
        (entry["exceptions"] == 0, "%d exception(s) logged" % entry["exceptions"]),
        (entry["errors"] == 0, "%d error(s) logged" % entry["errors"]),
    ]
    for ok, why in checks:
        if not ok:
            return "failed", why
    return "passed", ""


def self_test():
    """A clean Amoebius entry is written as passed; each spoiled fact as failed."""
    card = {"mode": "SkimRace", "modeId": 33, "scene": "MinigameSkimRace"}
    cfg = {"budget": 600.0, "timeScale": 4.0}
    stage = {"read": True}
    data = {"errors": 0, "exceptions": 0, "firstErrors": [], "result": {
        "ran": True, "reachedMenu": True, "sceneLoaded": True, "turnStarted": True, "gameEnded": True, "seats": 2,
        "aiSeats": 2, "movingSeats": 2, "gameSeconds": 60.0, "fault": "", "notes": [], "mismatches": [],
        "shown": stage, "launched": stage, "seated": stage, "reported": stage}}
    problems = []
    clean = entry_for(card, "default", "default", 0, False, cfg, json.loads(json.dumps(data)), None, 50.0)
    if clean["status"] != "passed" or clean["failure"]:
        problems.append("a clean entry was written as %s (%s)" % (clean["status"], clean["failure"]))
    spoilers = {
        "a mismatch": lambda d: d["result"].update(mismatches=[{"stage": "seated", "field": "intensity"}]),
        "an error": lambda d: d.update(errors=1),
        "no game over": lambda d: d["result"].update(gameEnded=False),
        "an unread end screen": lambda d: d["result"].update(reported={"read": False}),
    }
    for name, spoil in spoilers.items():
        d = json.loads(json.dumps(data))
        spoil(d)
        if entry_for(card, "default", "default", 0, False, cfg, d, None, 50.0)["status"] != "failed":
            problems.append(name + ": written as passed")
    if entry_for(card, "default", "default", 0, False, cfg, None, "the player exited", 1.0)["status"] != "failed":
        problems.append("a setup with no result: written as passed")
    # A match the run had to end is judged on its stages like any other, and the entry keeps the count.
    d = json.loads(json.dumps(data))
    d["result"].update(turnEndsRaised=1, notes=["the match had not ended by itself after 600 game seconds: ..."])
    ended = entry_for(card, "default", "default", 0, False, cfg, d, None, 50.0)
    if ended["status"] != "passed" or ended["turnEndsRaised"] != 1:
        problems.append("a match the run ended: written as %s with turnEndsRaised %s" % (ended["status"], ended["turnEndsRaised"]))
    if setup_timeout(cfg) <= cfg["budget"] / cfg["timeScale"]:
        problems.append("the default time limit of a setup is shorter than its match budget")
    # A race is never ended by the run: it keeps the race budget under a short --budget, the time limit of a setup
    # covers it, and a race nobody finished is reported against the race budget.
    fast = {"budget": 90.0, "raceBudget": 600.0, "timeScale": 4.0}
    if race_budget(fast) != 600.0 or race_budget({"budget": 900.0, "raceBudget": 600.0}) != 900.0 or race_budget(cfg) != 600.0:
        problems.append("the race budget is not the longer of the race budget and the match budget")
    if setup_timeout(fast) != setup_timeout({"budget": 600.0, "timeScale": 4.0}):
        problems.append("under a short --budget the time limit of a setup does not cover a race's own budget")
    d = json.loads(json.dumps(data))
    d["result"].update(gameEnded=False, endsOnItsObjective=True, reported={"read": False})
    race = entry_for(card, "default", "default", 0, False, fast, d, None, 50.0)
    if race["status"] != "failed" or "600 game seconds" not in race["failure"] or not race["endsOnItsObjective"]:
        problems.append("a race nobody finished: written as %s (%s)" % (race["status"], race["failure"]))
    d = json.loads(json.dumps(data))
    d["result"].update(gameEnded=False, reported={"read": False})
    other = entry_for(card, "default", "default", 0, False, fast, d, None, 50.0)
    if "90 game seconds" not in other["failure"]:
        problems.append("a match that is not a race: reported against %s" % other["failure"])
    # A control port another run's player holds is seen before anything is started.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        taken = listener.getsockname()[1]
        if not port_in_use(taken):
            problems.append("a control port something listens on was read as free")
    if port_in_use(taken):
        problems.append("a control port nothing listens on was read as in use")
    # --share: N machines given 1/N .. N/N play every card exactly once between them.
    names = ["card%d" % i for i in range(91)]
    for n in (1, 2, 3, 7):
        played = [name for k in range(1, n + 1) for name in share_of(names, "%d/%d" % (k, n))]
        if sorted(played) != sorted(names):
            problems.append("--share: %d shares do not cover every card exactly once" % n)
    for bad in ("0/3", "4/3", "2", "a/b", "1/0", ""):
        try:
            share_of(names, bad)
            problems.append("--share %r was accepted" % bad)
        except ValueError:
            pass
    if problems:
        print("SELF-TEST FAILED:\n  " + "\n  ".join(problems))
        return 1
    print("self-test OK: a clean Amoebius entry -> passed, %d spoiled entries and a setup with no result -> failed" % len(spoilers))
    return 0


def share_of(names, spec):
    """--share K/N: the K-th of N equal shares of the cards (every N-th card, starting at the K-th), so N machines
    given 1/N .. N/N play every card exactly once between them. Raises ValueError on anything else."""
    parts = spec.split("/")
    if len(parts) != 2 or not all(p.strip().isdigit() for p in parts):
        raise ValueError("--share is K/N, for example 2/3")
    k, n = int(parts[0]), int(parts[1])
    if not 1 <= k <= n:
        raise ValueError("--share is K/N with K from 1 to N, for example 2/3")
    return names[k - 1::n]


def race_budget(cfg):
    """Game seconds a race gets: never less than the match budget (RealPlayRun.TickMatch takes the longer)."""
    return max(cfg["budget"], cfg.get("raceBudget", 0.0))


def setup_timeout(cfg):
    """Real seconds one setup may take when --timeout is not given: the boot and the scene, the match up to the
    run's own real-time cap (RealPlayRun.TickMatch), the end the run raises, the end screen and the rematch. The
    match is given the race budget, the longest any card gets: the runner does not know which cards are races."""
    match_cap = race_budget(cfg) / max(1.0, cfg["timeScale"]) * 1.5 + 60
    return int(120 + match_cap + 90 + 60 + 90)


def run_card(card, which, randoms, cfg, out_dir, port, timeout, stamp):
    profile = "fidelity-%s-%s" % (card["mode"], stamp)
    entries = []
    try:
        for setup, label, seed, rematch in setups_for(cfg, card, which, randoms):
            data, fault, wall = play_setup(card, setup, label, seed, rematch, cfg, out_dir, port, profile, timeout)
            entries.append(entry_for(card, setup, label, seed, rematch, cfg, data, fault, wall))
    finally:
        for base in (os.path.expanduser("~/.local/share"), os.path.expanduser("~/.config")):
            shutil.rmtree(os.path.join(base, "CosmicShore-" + profile), ignore_errors=True)
    return entries


def main():
    if sys.argv[1:] == ["self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--set", choices=["quick", "full"], default="quick")
    ap.add_argument("--modes", default="", help="mode names, comma separated (default: the set's cards)")
    ap.add_argument("--share", default="",
                    help="K/N: play the K-th of N equal shares of the chosen cards, so N machines given 1/N .. N/N "
                         "play every card once between them (a sweep of the whole roster in a third of the time)")
    ap.add_argument("--randoms", type=int, default=-1, help="random setups per card (default: the config's)")
    ap.add_argument("--out", default=os.path.join("Logs", "ModeFidelityAmoebius"))
    ap.add_argument("--jobs", type=int, default=2, help="cards played at once")
    ap.add_argument("--port", type=int, default=47810, help="first control port")
    ap.add_argument("--budget", type=float, default=0,
                    help="game seconds a match may take to end by itself before the run ends it "
                         "(default: the smoke config's matchBudgetSeconds); a small number makes a sweep fast")
    ap.add_argument("--race-budget", type=float, default=0,
                    help="game seconds a race gets to finish by itself; the run never ends a race, because a turn "
                         "end nobody finished restarts it (default: the smoke config's matchBudgetSeconds)")
    ap.add_argument("--no-end", action="store_true",
                    help="do not end a match at the budget: the setup stops there and its end screen is not read")
    ap.add_argument("--timeout", type=int, default=0,
                    help="real seconds one setup may take (default: worked out from the budget)")
    ap.add_argument("--collect", action="store_true",
                    help="play nothing: rebuild summary.json from the raw results already under --out (a run that "
                         "was stopped); a setup with no result is listed as not_run")
    args = ap.parse_args()

    if not args.collect and not os.path.exists(PLAYER):
        print("no Amoebius player at %s - build it: dotnet build Port/src/CosmicShore.Player" % PLAYER, file=sys.stderr)
        return 2
    cfg = read_config()
    if args.budget > 0:
        cfg["budget"] = args.budget
    if args.race_budget > 0:
        cfg["raceBudget"] = args.race_budget
    if args.no_end:
        cfg["endAtBudget"] = False
    timeout = args.timeout if args.timeout > 0 else setup_timeout(cfg)
    by_name = {c["mode"].lower(): c for c in cfg["cards"]}
    if args.modes:
        names = [n.strip() for n in args.modes.split(",") if n.strip()]
    elif args.set == "quick":
        names = cfg["quick"]
    else:
        names = [c["mode"] for c in cfg["cards"]]
    unknown = [n for n in names if n.lower() not in by_name]
    if unknown or not names:
        print("not on the config's rosters: %s" % ", ".join(unknown or ["(no cards)"]), file=sys.stderr)
        return 2
    if args.share:
        try:
            names = share_of(names, args.share)
        except ValueError as error:
            print(error, file=sys.stderr)
            return 2
        if not names:
            print("--share %s holds none of the chosen cards" % args.share, file=sys.stderr)
            return 2
    randoms = cfg["randoms"] if args.randoms < 0 else args.randoms
    out_dir = os.path.abspath(args.out)
    os.makedirs(os.path.join(out_dir, "modes"), exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%H%M%S")
    commit = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    # The player is whatever was last built: a tree with uncommitted game or engine code is not that commit's game.
    dirty = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--untracked-files=no", "--", "Assets", "Port"],
                           capture_output=True, text=True).stdout.strip() != ""
    summary = {
        "schema": 1, "startedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "finishedAt": "",
        "commit": commit, "uncommittedChanges": dirty, "unityVersion": "", "engine": "amoebius", "fidelity": args.set,
        "share": args.share,
        "timeScale": cfg["timeScale"], "matchBudgetSeconds": cfg["budget"], "raceBudgetSeconds": race_budget(cfg),
        "endsMatchAtBudget": cfg["endAtBudget"],
        "aiDifficulty": "", "batchMode": True, "endConditionsMatchBuild": True,
        "modes": [], "uncoveredBuildScenes": [],
    }

    playable, skipped = [], []
    for name in names:
        card = by_name[name.lower()]
        (skipped if card["modeId"] in cfg["excluded"] else playable).append(card)
    for card in skipped:
        for setup, label, seed, rematch in setups_for(cfg, card, args.set, randoms):
            summary["modes"].append({"mode": card["mode"], "modeId": card["modeId"], "scene": card["scene"],
                                     "status": "skipped", "skipReason": cfg["excluded"][card["modeId"]],
                                     "setup": setup, "setupLabel": label, "seed": seed, "fidelity": {"ran": False}})

    if not args.collect:
        busy = [args.port + i for i in range(len(playable)) if port_in_use(args.port + i)]
        if busy:
            print("control port%s %s%s already in use: is another run playing on this machine? This run needs ports "
                  "%d to %d (one a card, from --port upwards); give it its own with --port."
                  % ("s" if len(busy) > 1 else "", ", ".join(str(b) for b in busy[:6]), " ..." if len(busy) > 6 else "",
                     args.port, args.port + len(playable) - 1), file=sys.stderr)
            return 2

    def write_summary(done):
        """The run so far, rewritten after every card (a stopped run leaves what finished)."""
        played = [e for card in playable for e in done.get(card["mode"], [])]
        pending = [{"mode": card["mode"], "modeId": card["modeId"], "scene": card["scene"], "status": "not_run",
                    "setup": setup, "setupLabel": label, "seed": seed, "fidelity": {"ran": False}}
                   for card in playable if card["mode"] not in done
                   for setup, label, seed, _ in setups_for(cfg, card, args.set, randoms)]
        out = dict(summary, modes=summary["modes"] + played + pending,
                   finishedAt=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   wallSeconds=round(time.time() - started, 1))
        for e in played:
            with open(os.path.join(out_dir, "modes", "%s.%s.json" % (e["mode"], e["setupLabel"])), "w", encoding="utf-8") as fh:
                json.dump(e, fh, indent=2)
        with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2)
        return out

    started = time.time()
    done = {}
    if args.collect:
        for card in playable:
            entries = []
            for setup, label, seed, rematch in setups_for(cfg, card, args.set, randoms):
                raw = os.path.join(out_dir, "raw", "%s.%s.json" % (card["mode"], label))
                if not os.path.exists(raw):
                    continue
                with open(raw, encoding="utf-8") as fh:
                    data = json.load(fh)
                wall = float((data.get("result") or {}).get("wallSeconds", 0))
                entries.append(entry_for(card, setup, label, seed, rematch, cfg, data, None, wall))
            if len(entries) == len(setups_for(cfg, card, args.set, randoms)):
                done[card["mode"]] = entries
        out = write_summary(done)
        print("[realplay] collected %d setup(s) of %d card(s); %d card(s) not finished -> %s" % (
            sum(len(v) for v in done.values()), len(done), len(playable) - len(done), out_dir))
        return 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {pool.submit(run_card, card, args.set, randoms, cfg, out_dir, args.port + i, timeout, stamp): card
                   for i, card in enumerate(playable)}
        for future in concurrent.futures.as_completed(futures):
            card = futures[future]
            entries = future.result()
            done[card["mode"]] = entries
            write_summary(done)
            for e in entries:
                f = e["fidelity"]
                print("[realplay] %-22s %-10s %5.0fs  %s%s" % (
                    e["mode"], e["setupLabel"], e["wallSeconds"],
                    e["harnessFault"] or ("%d mismatch(es)" % len(f.get("mismatches", [])) if f.get("ran") else "not recorded"),
                    "  (the run ended the match)" if e.get("turnEndsRaised") else ""),
                    flush=True)
    summary = write_summary(done)

    bad = [e for e in summary["modes"] if e.get("status") != "skipped" and
           (e["harnessFault"] or not e["fidelity"].get("ran") or e["fidelity"].get("mismatches"))]
    print("[realplay] %d setup(s) of %d card(s) in %.0f s; %d with a mismatch or a fault -> %s" % (
        sum(1 for e in summary["modes"] if e.get("status") != "skipped"), len(playable), time.time() - started,
        len(bad), out_dir))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
