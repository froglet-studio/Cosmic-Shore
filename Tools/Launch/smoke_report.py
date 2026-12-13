#!/usr/bin/env python3
"""Smoke report: turn the Unity per-mode smoke test's summary into launch-status records `smoke-<mode>`.

The smoke test (`CosmicShore.Editor.ModeSmokeLauncher`, Docs/LAUNCH/SMOKE_TEST.md) writes `summary.json`: one
entry per planned mode with the FACTS it saw (scene loaded, seats, AI seats, seats that moved, the game-over event,
errors, exceptions). This tool judges each mode again from those facts, independently of the status the editor
wrote, so a summary that says "passed" next to an exception still publishes a failure. Then it builds one record
per mode for `Tools/Launch/launch_status.py` (platform `quality`, kind `gate`), validated against the contract.

Error text from the game log is never put in a record: a record carries counts and the first failed check only.

Subcommands:
    records SUMMARY            print the records as JSON (validated; exit 1 if any record is invalid)
    check SUMMARY              print a table; exit 1 if any mode failed or never ran (the CI gate)
    publish SUMMARY [--dry-run] publish every record to the launch-status branch (dry run: print, no push)
    fidelity SUMMARY [--markdown] [--setups]
                               the fidelity run (a summary whose entries are SETUPS of a card, each launched
                               from the real launch panel): per card, the setups run and the mismatches by field,
                               then every mismatch with its card, setup, seed, stage, field and both values; exit 1
                               if any setup is unfaithful, stopped early or left a stage unread. --setups adds one
                               row per setup: what its panel showed at Start, in words ("I4, 3 seats: Jade (you);
                               Gold (AI Hard); Ruby (AI Easy)"), and whether each later stage agrees with it
    self-test                  prove the verdict, including the negative control (an exception -> a failure)

The fidelity run (Docs/LAUNCH/SMOKE_TEST.md): each setup records four stages with the same fields - `shown` (the
launch panel's widgets at Start), `launched` (GameDataSO after the panel's launch sync), `seated` (the game scene)
and `reported` (the end screen's scoreboard). This tool compares the stages AGAIN from those facts (the same rules
as CosmicShore.RealPlay.RealPlayCompare, written a second time here), so a result that lists no mismatch while its
stages differ is still a failure. It reads a Unity run (ModeSmokeLauncher -smokeFidelity) and an Amoebius run
(Tools/Launch/realplay_amoebius.py) alike. For a fidelity summary, `records` / `check` / `publish` give one record
per card, id `fidelity-<mode>`.

Stdlib only. Exit 2 = the summary is missing or unreadable.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import launch_status  # noqa: E402  (the contract's validator and publisher, same folder)

SOURCE = "Mode smoke"
PASSED, FAILED, SKIPPED, NOT_RUN = "passed", "failed", "skipped", "not_run"


def component_id(mode: str) -> str:
    """'SkimRace' -> 'smoke-skim-race'; the same rule as ModeSmokeResult.ComponentId in the editor."""
    out = []
    for i, c in enumerate(mode):
        if c.isupper() and i > 0 and (mode[i - 1].islower() or mode[i - 1].isdigit()):
            out.append("-")
        out.append(c.lower() if c.isalnum() else "-")
    return "smoke-" + "".join(out)


def _int(m: dict, key: str) -> int:
    v = m.get(key, 0)
    return v if isinstance(v, int) and not isinstance(v, bool) else 0


def _bool(m: dict, key: str, default: bool = False) -> bool:
    v = m.get(key, default)
    return v if isinstance(v, bool) else default


def verdict(m: dict) -> tuple[str, str]:
    """(passed | failed | skipped, the first failed check in words). Recomputed from the facts; the editor's
    `status` is only trusted for `skipped` (with a reason) and `not_run`."""
    status = m.get("status")
    if status == SKIPPED:
        reason = str(m.get("skipReason") or "").strip()
        return (SKIPPED, "") if reason else (FAILED, "skipped without a reason")
    if status == NOT_RUN:
        return FAILED, "never ran (the run stopped before this mode)"
    if status not in (PASSED, FAILED):
        return FAILED, f"unknown status {status!r}"
    required = ("reachedMenu", "sceneLoaded", "turnStarted", "seats", "aiSeats", "movingSeats", "gameEnded",
                "errors", "exceptions")
    missing = [k for k in required if k not in m]
    if missing:
        return FAILED, "the result is incomplete (missing " + ", ".join(missing) + ")"
    seats, ai, moving = _int(m, "seats"), _int(m, "aiSeats"), _int(m, "movingSeats")
    errors, exceptions = _int(m, "errors"), _int(m, "exceptions")
    if not _bool(m, "inBuild", True):
        return FAILED, f"scene {m.get('scene', '?')} is not an enabled build scene"
    if str(m.get("harnessFault") or ""):
        return FAILED, "the run stopped early (see the mode's notes)"
    if not _bool(m, "reachedMenu"):
        return FAILED, "the boot never reached the menu"
    if not _bool(m, "sceneLoaded"):
        return FAILED, "the scene never loaded"
    if seats <= 0:
        return FAILED, "no seat had a vessel"
    if not _bool(m, "turnStarted"):
        return FAILED, "the first turn never started"
    if ai < seats:
        return FAILED, f"{seats - ai} of {seats} seats not flown by the AI"
    if moving < 1:
        return FAILED, "no AI vessel moved"
    if not _bool(m, "gameEnded"):
        return FAILED, "the game-over event never fired within the budget"
    if str(m.get("setup") or ""):
        unfaithful = fidelity_failure(m)
        if unfaithful:
            return FAILED, unfaithful
    if exceptions > 0:
        return FAILED, f"{exceptions} exception(s) logged"
    if errors > 0:
        return FAILED, f"{errors} error(s) logged"
    return PASSED, ""


# ── the fidelity run ─────────────────────────────────────────────────────────
STAGES = ("shown", "launched", "seated", "reported")


def _stage(f: dict, name: str) -> dict:
    s = f.get(name)
    return s if isinstance(s, dict) else {}


def _seats(stage: dict, key: str) -> list[dict]:
    v = stage.get(key)
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def _text(x: dict, key: str) -> str:
    v = x.get(key)
    return v if isinstance(v, str) else ""


def stage_diff(shown: dict, actual: dict, stage: str, ai_by_ordinal: bool) -> list[dict]:
    """Every way `actual` differs from `shown`. A value either side does not state (0, "") is not compared.
    The rules of RealPlayCompare.Diff, written again so the editor's own list is checked, not trusted."""
    out: list[dict] = []
    if not (_bool(shown, "read") and _bool(actual, "read")):
        return out

    def add(field, a, b):
        out.append({"stage": stage, "field": field, "shown": str(a), "actual": str(b)})

    for key in ("intensity", "seatCount", "domainCount", "domainCountControl"):
        a, b = _int(shown, key), _int(actual, key)
        if a > 0 and b > 0 and a != b:
            add(key, a, b)

    sh, ah = _seats(shown, "humans"), _seats(actual, "humans")
    if len(sh) != len(ah):
        add("humans.count", len(sh), len(ah))
    for h in sh:
        cid = h.get("clientId", -1) if isinstance(h.get("clientId"), int) else -1
        other = next((x for x in ah if cid >= 0 and x.get("clientId") == cid), None)
        if other is None and _text(h, "name"):
            other = next((x for x in ah if x.get("clientId", -1) < 0 and _text(x, "name") == _text(h, "name")), None)
        who = f"humans[{cid if cid >= 0 else _text(h, 'name')}]"
        if other is None:
            add(who, " ".join(t for t in (_text(h, "name"), _text(h, "domain"), _text(h, "hull")) if t), "(no such pilot)")
            continue
        for key in ("domain", "hull"):
            a, b = _text(h, key), _text(other, key)
            if a and b and a != b:
                add(f"{who}.{key}", a, b)

    sa, aa = _seats(shown, "ai"), _seats(actual, "ai")
    if len(sa) != len(aa):
        add("ai.count", len(sa), len(aa))
    if ai_by_ordinal:
        for a in sa:
            other = next((x for x in aa if x.get("ordinal") == a.get("ordinal")), None)
            if other is None:
                continue
            for key in ("domain", "level", "hull"):
                x, y = _text(a, key), _text(other, key)
                if x and y and x != y:
                    add(f"ai[{a.get('ordinal')}].{key}", x, y)
        return out

    stated = [k for k in ("domain", "level", "hull")
              if all(_text(x, k) for x in sa) and all(_text(x, k) for x in aa)]
    if stated:
        left = sorted("/".join(_text(x, k) for k in stated) for x in sa)
        right = sorted("/".join(_text(x, k) for k in stated) for x in aa)
        if left != right:
            add("ai{" + ",".join(stated) + "}", " + ".join(left), " + ".join(right))
    return out


DEALT = "(dealt)"


def rematch_diff(shown: dict, seated: dict, rematch: dict) -> tuple[list[dict], list[str]]:
    """(the mismatches of the rematch against the first match, the hulls that were DEALT AGAIN).

    After Play Again the seats must be the first match's. One value is not held: the hull of an AI seat the panel
    showed NO hull for (an arena seat nobody picked a hull for). The match deals that seat a hull at random
    (ServerPlayerVesselInitializerWithAI.PickAIVesselType) and the rematch's scene reload deals again, so another
    hull there contradicts nothing the panel showed. Its team and level are still held, and so is every hull the
    panel did show. A hull that was dealt again is listed (the second value), never failed: whether a rematch
    should keep the first deal is a design decision (Docs/Reports/ARCADE_REALPLAY_FIDELITY.md, 3.2).
    The rules of RealPlayCompare.DiffRematch, written again."""
    strict = stage_diff(seated, rematch, "rematch", False)
    if not strict or not _bool(shown, "read"):
        return strict, []
    picked = [a for a in _seats(shown, "ai") if _text(a, "hull")]
    if len(picked) == len(_seats(shown, "ai")):
        return strict, []                       # the panel showed every hull: the rematch is held to all of them

    def dealt_seats(stage: dict) -> list[dict] | None:
        """The stage's AI seats the panel showed no hull for: what is left when each shown hull's seat is taken
        out. None when a shown hull is not seated there (the strict comparison then stands)."""
        rest = list(_seats(stage, "ai"))
        for a in picked:
            hit = next((x for x in rest if _text(x, "domain") == _text(a, "domain") and _text(x, "hull") == _text(a, "hull")
                        and (not _text(a, "level") or not _text(x, "level") or _text(x, "level") == _text(a, "level"))), None)
            if hit is None:
                return None
            rest.remove(hit)
        return rest

    first, second = dealt_seats(seated), dealt_seats(rematch)
    if first is None or second is None:
        return strict, []

    def held(stage: dict, dealt: list[dict]) -> dict:
        ids = {id(x) for x in dealt}
        return dict(stage, ai=[dict(x, hull=DEALT) if id(x) in ids else x for x in _seats(stage, "ai")])

    out = stage_diff(held(seated, first), held(rematch, second), "rematch", False)
    again: list[str] = []
    if not out:
        groups: dict[tuple[str, str], tuple[list[str], list[str]]] = {}
        for x in first:
            groups.setdefault((_text(x, "domain"), _text(x, "level")), ([], []))[0].append(_text(x, "hull") or "?")
        for x in second:
            groups.setdefault((_text(x, "domain"), _text(x, "level")), ([], []))[1].append(_text(x, "hull") or "?")
        for (domain, level), (a, b) in groups.items():
            if sorted(a) != sorted(b):
                again.append(f"{domain} AI {level}: {', '.join(sorted(a))} then {', '.join(sorted(b))}")
    return out, again


def dealt_again(f: dict) -> list[str]:
    """The AI hulls Play Again dealt again in this setup ('Ruby AI Medium: Thresher then Serpent'); see rematch_diff."""
    if not (_bool(f, "rematchAsked") and _bool(_stage(f, "rematch"), "read")):
        return []
    return rematch_diff(_stage(f, "shown"), _stage(f, "seated"), _stage(f, "rematch"))[1]


def fidelity_mismatches(f: dict) -> list[dict]:
    """The mismatches of one setup, recomputed from its stages."""
    shown = _stage(f, "shown")
    out = stage_diff(shown, _stage(f, "launched"), "launched", True)
    out += stage_diff(shown, _stage(f, "seated"), "seated", False)
    out += stage_diff(shown, _stage(f, "reported"), "reported", False)
    if _bool(f, "rematchAsked") and _bool(_stage(f, "rematch"), "read"):
        out += rematch_diff(shown, _stage(f, "seated"), _stage(f, "rematch"))[0]
    if isinstance(f.get("_lastShown"), dict):
        out += remembered_diff(f["_lastShown"], shown)
    return out


def remembered_diff(last_shown: dict, reopened_shown: dict) -> list[dict]:
    """The 'remembered' setup against the launch before it: the panel re-opens on the intensity, the seat count and
    the pilot's own team it last launched with (RealPlayCompare.DiffRemembered). Each AI's own level, a picked ally
    hull and where a default AI seat stands are not remembered by design, so they are not compared."""
    out: list[dict] = []
    if not (_bool(last_shown, "read") and _bool(reopened_shown, "read")):
        return out
    for key in ("intensity", "seatCount"):
        a, b = _int(last_shown, key), _int(reopened_shown, key)
        if a > 0 and b > 0 and a != b:
            out.append({"stage": "remembered", "field": key, "shown": str(a), "actual": str(b)})
    for h in _seats(last_shown, "humans"):
        other = next((x for x in _seats(reopened_shown, "humans") if x.get("clientId") == h.get("clientId")), None)
        if other and _text(h, "domain") and _text(other, "domain") and _text(h, "domain") != _text(other, "domain"):
            out.append({"stage": "remembered", "field": f"humans[{h.get('clientId')}].domain",
                        "shown": _text(h, "domain"), "actual": _text(other, "domain")})
    return out


def link_remembered(summary: dict) -> None:
    """Give every 'remembered' entry the shown stage of its card's launch before it (`_lastShown`), once.

    In the Unity run every setup of a card plays in one process, so a setup whose launch was never read never
    pressed Start, and the launch before it still stands (ModeSmokeLauncher.CompareWithLastLaunch walks back the same
    way). On Amoebius each setup is its own process: one that is killed after it pressed Start has saved its setup
    and recorded nothing. There, when the setup played JUST before left no launch record, what the card last
    launched with is not known: the entry is marked `_lastUnknown` and reported as not judged, never held to an
    older launch (seen 2026-12-13: Undertow, a killed random setup on Intensity 3, and the re-opened card
    "mismatched" the default setup's Intensity 1 before it)."""
    last: dict[str, dict] = {}
    unknown: set[str] = set()
    per_process = summary.get("engine") == "amoebius"
    for m in summary.get("modes") or []:
        if not isinstance(m, dict) or not str(m.get("setup") or ""):
            continue
        f = m.get("fidelity") if isinstance(m.get("fidelity"), dict) else {}
        mode = str(m.get("mode"))
        if m.get("setup") == "remembered":
            if mode in unknown:
                f["_lastUnknown"] = True
            elif mode in last:
                f["_lastShown"] = last[mode]
        if _bool(_stage(f, "launched"), "read"):
            last[mode] = _stage(f, "shown")
            unknown.discard(mode)
        elif per_process and m.get("status") not in (SKIPPED, NOT_RUN):
            last.pop(mode, None)
            unknown.add(mode)


REMEMBERED_NOT_JUDGED = ("the setup played before it left no launch record, so the re-opened card could not be held "
                         "to its last launch (play the card again)")


def fidelity_failure(m: dict) -> str:
    """The first reason a setup entry is not faithful, in words ('' when it is)."""
    f = m.get("fidelity")
    if not isinstance(f, dict) or not _bool(f, "ran"):
        return "the fidelity run did not record this setup"
    for name in STAGES:
        if not _bool(_stage(f, name), "read"):
            return f"the {name} stage was not read"
    found = fidelity_mismatches(f)
    if not found:
        found = engine_only_mismatches(f)                    # the engine saw one this tool's rules do not: still a failure
    if not found:
        return (REMEMBERED_NOT_JUDGED if f.get("_lastUnknown") else "")
    x = found[0]
    return (f"{len(found)} fidelity mismatch(es); first: {x.get('stage')} {x.get('field')} is '{x.get('actual')}', "
            f"shown '{x.get('shown')}' (setup {m.get('setupLabel', '?')}, seed {_int(m, 'seed')})")


def engine_only_mismatches(f: dict) -> list[dict]:
    """The mismatches the ENGINE listed for a setup this tool's own rules find nothing in: still a failure, because
    the engine may compare a field these rules do not know. One entry is not carried over: the rematch's AI hulls
    when this tool finds they were only dealt again (rematch_diff) - a player built before that rule lists it."""
    listed = [x for x in f.get("mismatches") if isinstance(x, dict)] if isinstance(f.get("mismatches"), list) else []
    if dealt_again(f):
        listed = [x for x in listed if not (x.get("stage") == "rematch" and str(x.get("field", "")).startswith("ai{"))]
    return listed


def ended_by_the_run(m: dict) -> bool:
    """True when the fidelity run raised the game's turn-end event because the match had not ended by itself within
    its budget (RealPlayResult.turnEndsRaised). The end screen read after it is still the game's own."""
    f = m.get("fidelity") if isinstance(m.get("fidelity"), dict) else {}
    return _int(m, "turnEndsRaised") > 0 or _int(f, "turnEndsRaised") > 0


def fidelity_report(summary: dict, markdown: bool = False) -> tuple[str, int]:
    """(the report, how many setups are not clean). Per card: setups, how many passed, mismatches by field."""
    link_remembered(summary)
    cards: dict[str, list[dict]] = {}
    for m in summary.get("modes") or []:
        if isinstance(m, dict) and str(m.get("setup") or ""):
            cards.setdefault(str(m.get("mode") or "unknown"), []).append(m)
    if not cards:
        raise ValueError("the summary holds no fidelity setups (was it a plain smoke run?)")
    rows, details, bad_setups, total, never = [], [], 0, 0, 0
    ended_by_run: list[str] = []
    redealt: list[str] = []
    for mode, setups in cards.items():
        played = [m for m in setups if m.get("status") not in (SKIPPED, NOT_RUN)]
        waiting = sum(1 for m in setups if m.get("status") == NOT_RUN)
        never += waiting
        if not played:
            rows.append((mode, 0, 0, "never ran (the run stopped before this card)" if waiting
                         else "skipped: " + _safe(setups[0].get("skipReason", ""), 80)))
            continue
        by_field: dict[str, int] = {}
        clean = 0
        for m in played:
            total += 1
            result, why = verdict(m)
            if ended_by_the_run(m):
                ended_by_run.append(f"{mode} {m.get('setupLabel', '?')}")
            f = m.get("fidelity") if isinstance(m.get("fidelity"), dict) else {}
            found = fidelity_mismatches(f)
            again = dealt_again(f)
            if again:
                redealt.append(f"{mode} {m.get('setupLabel', '?')} ({'; '.join(again)})")
            for x in found:
                field = re.sub(r"\[[^\]]*\]", "[]", f"{x['stage']}.{x['field']}")
                by_field[field] = by_field.get(field, 0) + 1
                details.append((mode, m.get("setupLabel", "?"), _int(m, "seed"), x["stage"], x["field"], x["shown"], x["actual"]))
            if result == PASSED:
                clean += 1
            else:
                bad_setups += 1
                if not found:
                    details.append((mode, m.get("setupLabel", "?"), _int(m, "seed"), "-", "(not a mismatch)", "", _safe(why, 160)))
        fields = ", ".join(f"{k} x{v}" for k, v in sorted(by_field.items())) or "-"
        rows.append((mode, len(played), clean, fields))

    lines = []
    if markdown:
        lines += ["| Card | Setups | Clean | Mismatches by field |", "|---|---|---|---|"]
        lines += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |" for r in rows]
        if details:
            lines += ["", "| Card | Setup | Seed | Stage | Field | Shown | Actual |", "|---|---|---|---|---|---|---|"]
            lines += [f"| {d[0]} | {d[1]} | {d[2]} | {d[3]} | {d[4]} | {_safe(d[5], 120)} | {_safe(d[6], 160)} |" for d in details]
    else:
        lines += [f"{r[0]:24} setups {r[1]:2}  clean {r[2]:2}  {r[3]}" for r in rows]
        if details:
            lines.append("")
            lines += [f"{d[0]} {d[1]} seed {d[2]}: {d[3]} {d[4]}: shown '{_safe(d[5], 120)}', actual '{_safe(d[6], 160)}'" for d in details]
    lines.append("")
    played_cards = sum(1 for r in rows if r[1] > 0)
    lines.append(f"{total - bad_setups} of {total} setups clean across {played_cards} card(s) played "
                 f"({summary.get('engine') or 'unity'}, {summary.get('fidelity') or '?'} set)"
                 + (f"; {never} setup(s) of {len(cards) - played_cards} card(s) NEVER RAN" if never else ""))
    if ended_by_run:
        # Not a failure: the stages were read and judged. It is said so a person knows which end screens came from a
        # match the run ended (the game's own turn-end event, raised at the match budget).
        lines.append(f"{len(ended_by_run)} match(es) had not ended by themselves within the budget and were ended by "
                     "the run (the game's own turn-end event): " + ", ".join(ended_by_run))
    if redealt:
        # Not a failure either: the panel showed no hull for that seat, so nothing it showed is contradicted.
        lines.append(f"{len(redealt)} setup(s) where Play Again dealt an AI nobody picked a hull for another hull "
                     "(its team and level were kept; a design decision, not a mismatch): " + ", ".join(redealt))
    # A setup that never ran is not a pass: the exit code says so, the table says which.
    return "\n".join(lines), bad_setups + never


def roster_words(stage: dict) -> str:
    """One stage's roster in words: 'I2, 4 seats: Jade (you, AI Medium); Ruby (AI Medium); Gold (AI Medium)'.

    Teams stand in the order the stage lists their first seat (the pilot's first). A hull is named only when the
    seats do not all fly the same one (an arena card); a seat the stage states no hull for says so."""
    if not _bool(stage, "read"):
        return "not read"
    humans, ai = _seats(stage, "humans"), _seats(stage, "ai")
    hulls = {_text(x, "hull") for x in humans + ai}
    name_hulls = len(hulls) > 1

    def hull(x: dict) -> str:
        return (" " + (_text(x, "hull") or "(no hull shown)")) if name_hulls else ""

    teams: dict[str, list[str]] = {}
    for i, h in enumerate(humans):
        teams.setdefault(_text(h, "domain") or "?", []).append(("you" if i == 0 else "human") + hull(h))
    for a in ai:
        teams.setdefault(_text(a, "domain") or "?", []).append(("AI " + (_text(a, "level") or "?")) + hull(a))
    seats = _int(stage, "seatCount")
    return (f"I{_int(stage, 'intensity')}, {seats} seat{'s' if seats != 1 else ''}: "
            + "; ".join(f"{team} ({', '.join(who)})" for team, who in teams.items()))


def setups_table(summary: dict, markdown: bool = False) -> str:
    """Every setup played, one row each: what its panel showed when Start was pressed, and whether the launch data,
    the seats in the game scene, the end screen and the re-seated pilots after Play Again agree with it. The readable
    record of a run: what a person would have seen on the panel, and what became of it. A 'remembered' setup says
    instead whether the re-opened card kept the last launch's intensity, seat count and own team."""
    link_remembered(summary)
    rows = []
    for m in summary.get("modes") or []:
        if not isinstance(m, dict) or not str(m.get("setup") or "") or m.get("status") in (SKIPPED, NOT_RUN):
            continue
        f = m.get("fidelity") if isinstance(m.get("fidelity"), dict) else {}
        found = fidelity_mismatches(f) if _bool(f, "ran") else []

        def stage_word(name: str) -> str:
            if not _bool(_stage(f, name), "read"):
                return "not read"
            fields = [str(x["field"]) for x in found if x["stage"] == name]
            return ("DIFFERS: " + ", ".join(fields)) if fields else "agrees"

        again = stage_word("rematch") if _bool(f, "rematchAsked") else "-"
        if again == "agrees" and dealt_again(f):
            again = "agrees; dealt again: " + "; ".join(dealt_again(f))
        reopened = [str(x["field"]) for x in found if x["stage"] == "remembered"]
        if m.get("setup") == "remembered":
            # What a re-opened card is held to (remembered_diff): intensity, seat count, the pilot's own team.
            again = ("re-opened DIFFERS: " + ", ".join(reopened)) if reopened else (
                "re-opened: not judged" if f.get("_lastUnknown") or not isinstance(f.get("_lastShown"), dict)
                else "re-opened: kept")
        ended = ("by the run" if ended_by_the_run(m) else "by itself") if _bool(m, "gameEnded") else "no"
        # The presses on the panel BEFORE Start: what a person changed (none on the default and remembered setups).
        actions = [str(a) for a in f.get("actions")] if isinstance(f.get("actions"), list) else []
        start = next((i for i, a in enumerate(actions) if a.startswith("Start (")), len(actions))
        rows.append((str(m.get("mode")), str(m.get("setupLabel", "?")), str(_int(m, "seed") or "-"), str(start),
                     _safe(roster_words(_stage(f, "shown")), 200), stage_word("launched"), stage_word("seated"),
                     stage_word("reported"), again, ended))
    head = ("Card", "Setup", "Seed", "Presses", "The panel showed at Start", "Launched", "Seated", "End screen",
            "Play Again / re-opened", "Match ended")
    head = head[:3] + ("Presses before Start",) + head[4:]
    if markdown:
        return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
                         + ["| " + " | ".join(r) + " |" for r in rows])
    return "\n".join(f"{r[0]} {r[1]} (seed {r[2]}, {r[3]} presses before Start): {r[4]} -> launched {r[5]}, "
                     f"seated {r[6]}, end screen {r[7]}, again {r[8]}, match ended {r[9]}" for r in rows)


def _card_record(mode: str, setups: list[dict], summary: dict) -> dict:
    """One launch-status record for a card's fidelity setups: failure if any setup failed."""
    worst, why, clean = PASSED, "", 0
    for m in setups:
        result, reason = verdict(m)
        if result == PASSED:
            clean += 1
        elif result == FAILED and worst != FAILED:
            worst, why = FAILED, f"{m.get('setupLabel', '?')}: {reason}"
        elif result == SKIPPED and worst == PASSED and clean == 0:
            worst, why = SKIPPED, str(m.get("skipReason") or "")
    name = _safe(mode, 40) or "unknown"
    if worst == PASSED:
        line = f"{name}: {clean} setup(s) from the real launch panel, shown = launched = seated = reported"
    elif worst == SKIPPED:
        line = f"{name}: not played - {_safe(why, 200)}"
    else:
        line = f"{name}: {_safe(why, 220)}"
    record = record_for(dict(setups[0], status=setups[0].get("status", FAILED)), summary)
    record["id"] = "fidelity-" + component_id(name)[len("smoke-"):]
    record["result"] = {PASSED: "success", FAILED: "failure", SKIPPED: "skipped"}[worst]
    record["summary"] = line[:launch_status.MAX_TEXT]
    record["source"] = os.environ.get("GITHUB_WORKFLOW") or "Mode fidelity"
    record["details"] = {"setups": len(setups), "clean_setups": clean,
                         "ended_by_the_run": sum(1 for m in setups if ended_by_the_run(m)),
                         "engine": _safe(summary.get("engine") or "unity", 20)}
    return record


_SAFE = re.compile(r"[^A-Za-z0-9 ._()/:;,'+-]")


def _safe(text: str, limit: int) -> str:
    """One short line of known-safe characters (mode, scene and vessel names, a check in words)."""
    return _SAFE.sub("", str(text)).strip()[:limit]


def record_for(m: dict, summary: dict) -> dict:
    result, why = verdict(m)
    mode = _safe(m.get("mode") or "unknown", 40) or "unknown"
    gs = m.get("gameSeconds")
    game_s = f"{gs:.0f}" if isinstance(gs, (int, float)) else "?"
    if result == PASSED:
        line = (f"{mode}: game over after {game_s} game s, {_int(m, 'aiSeats')}/{_int(m, 'seats')} seats AI, "
                f"{_int(m, 'movingSeats')} moving, 0 errors")
    elif result == SKIPPED:
        line = f"{mode}: not smoked - {_safe(m.get('skipReason', ''), 200)}"
    else:
        line = f"{mode}: {_safe(why, 200)}"
    record = {
        "schema": launch_status.SCHEMA,
        "id": component_id(mode),
        "platform": "quality",
        "kind": "gate",
        "result": {PASSED: "success", FAILED: "failure", SKIPPED: "skipped"}[result],
        "updated_at": launch_status.now_iso(),
        "source": os.environ.get("GITHUB_WORKFLOW") or SOURCE,
        "summary": line[:launch_status.MAX_TEXT],
    }
    commit = str(summary.get("commit") or os.environ.get("GITHUB_SHA") or "")
    if launch_status.SHA_RE.fullmatch(commit):
        record["commit"] = commit
    if os.environ.get("GITHUB_RUN_ID") and os.environ.get("GITHUB_REPOSITORY"):
        server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
        record["run_url"] = f"{server}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    details = {
        "scene": _safe(m.get("scene", ""), 60),
        "vessel": _safe(m.get("vessel", ""), 40),
        "intensity": _int(m, "intensity"),
        "seats": _int(m, "seats"),
        "ai_seats": _int(m, "aiSeats"),
        "moving_seats": _int(m, "movingSeats"),
        "game_ended": _bool(m, "gameEnded"),
        "errors": _int(m, "errors"),
        "exceptions": _int(m, "exceptions"),
        "unity": _safe(summary.get("unityVersion", ""), 30),
        "time_scale": summary.get("timeScale", 0) if isinstance(summary.get("timeScale"), (int, float)) else 0,
        "end_conditions_match_build": _bool(summary, "endConditionsMatchBuild", True),
    }
    for key in ("gameSeconds", "wallSeconds"):
        v = m.get(key)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            details["game_seconds" if key == "gameSeconds" else "wall_seconds"] = round(float(v), 1)
    record["details"] = {k: v for k, v in details.items() if v != ""}
    return record


def records(summary: dict) -> list[dict]:
    modes = summary.get("modes")
    if not isinstance(modes, list) or not modes:
        raise ValueError("the summary lists no modes")
    out, seen = [], set()
    if any(isinstance(m, dict) and str(m.get("setup") or "") for m in modes):
        link_remembered(summary)
        cards: dict[str, list[dict]] = {}
        for m in modes:
            if not isinstance(m, dict):
                raise ValueError("a mode entry is not an object")
            cards.setdefault(str(m.get("mode") or "unknown"), []).append(m)
        return [_card_record(mode, setups, summary) for mode, setups in cards.items()]
    for m in modes:
        if not isinstance(m, dict):
            raise ValueError("a mode entry is not an object")
        r = record_for(m, summary)
        if r["id"] in seen:
            raise ValueError(f"two entries for {r['id']}")
        seen.add(r["id"])
        out.append(r)
    return out


def _unreadable(message: str) -> SystemExit:
    print(message, file=sys.stderr)
    return SystemExit(2)


def load(path: str) -> dict:
    p = Path(path)
    if p.is_dir():
        p = p / "summary.json"
    try:
        data = json.loads(p.read_text())
    except FileNotFoundError:
        raise _unreadable(f"no smoke summary at {p} (did the Unity run start?)") from None
    except json.JSONDecodeError as e:
        raise _unreadable(f"{p} is not JSON: {e}") from None
    if not isinstance(data, dict):
        raise _unreadable(f"{p} is not a summary object")
    return data


def table(recs: list[dict]) -> str:
    return "\n".join(f"{r['result']:8} {r['id']:34} {r.get('summary', '')}" for r in recs)


def self_test() -> int:
    good_mode = {
        "mode": "SkimRace", "modeId": 33, "scene": "MinigameSkimRace", "vessel": "Squirrel", "intensity": 1,
        "players": 3, "status": PASSED, "inBuild": True, "reachedMenu": True, "sceneLoaded": True, "turnStarted": True,
        "seats": 3, "aiSeats": 3, "movingSeats": 3, "gameEnded": True, "errors": 0, "exceptions": 0,
        "harnessFault": "", "gameSeconds": 84.2, "wallSeconds": 61.0,
        "firstErrors": [],
    }
    skipped = {"mode": "Maelstrom", "modeId": 36, "status": SKIPPED, "skipReason": "chains the other modes"}
    summary = {"schema": 1, "commit": "1ac6f87ae0", "unityVersion": "6000.3.17f1", "timeScale": 4,
               "endConditionsMatchBuild": True, "modes": [good_mode, skipped]}

    problems: list[str] = []
    recs = records(summary)
    for r in recs:
        errs = launch_status.validate(r)
        if errs:
            problems.append(f"{r['id']} invalid: {errs}")
    by_id = {r["id"]: r for r in recs}
    if by_id.get("smoke-skim-race", {}).get("result") != "success":
        problems.append("a clean mode did not publish success")
    if by_id.get("smoke-maelstrom", {}).get("result") != "skipped":
        problems.append("an excluded mode did not publish skipped")

    # The negative controls: each spoils one fact of the clean mode; every one must publish a failure, even when
    # the editor's own status still says "passed".
    spoilers = {
        "an exception (the required negative control)": {"exceptions": 1},
        "an error": {"errors": 3},
        "the game never ended": {"gameEnded": False},
        "no AI vessel moved": {"movingSeats": 0},
        "a seat a human flew": {"aiSeats": 2},
        "the scene never loaded": {"sceneLoaded": False},
        "a harness fault": {"harnessFault": "Play mode did not start"},
        "not in the build": {"inBuild": False},
        "a mode that never ran": {"status": NOT_RUN},
        "a skip with no reason": {"status": SKIPPED, "skipReason": ""},
        "an incomplete result": {"__drop__": "gameEnded"},
        "an unknown status": {"status": "green"},
    }
    for name, change in spoilers.items():
        m = copy.deepcopy(good_mode)
        if "__drop__" in change:
            m.pop(change["__drop__"])
        else:
            m.update(change)
        rec = record_for(m, summary)
        if rec["result"] != "failure":
            problems.append(f"{name}: published {rec['result']}, must be failure")
        if launch_status.validate(rec):
            problems.append(f"{name}: the failure record is itself invalid: {launch_status.validate(rec)}")

    # Error text never reaches a record, even when it carries a token.
    leaky = copy.deepcopy(good_mode)
    leaky.update(exceptions=1, firstErrors=["[match] token ghp_" + "a" * 36], harnessFault="")
    rec = record_for(leaky, summary)
    if "ghp_" in json.dumps(rec):
        problems.append("error text leaked into a record")

    # A summary with no modes, or two entries for one mode, is refused rather than published as nothing.
    for name, bad in {"no modes": {"modes": []}, "duplicate": {"modes": [good_mode, good_mode]}}.items():
        try:
            records(bad)
            problems.append(f"{name}: accepted")
        except ValueError:
            pass

    if component_id("WildlifeLiberation") != "smoke-wildlife-liberation":
        problems.append("component ids are not kebab-case")

    problems += _self_test_fidelity(good_mode, summary)

    if problems:
        print("SELF-TEST FAILED:\n  " + "\n  ".join(problems))
        return 1
    print(f"self-test OK: a clean mode -> success, an excluded mode -> skipped, {len(spoilers)} spoiled results -> "
          "failure (incl. the exception negative control), no error text in a record; fidelity: a faithful setup "
          f"-> success, {FIDELITY_SPOILERS} unfaithful setups -> failure naming the field")
    return 0


FIDELITY_SPOILERS = 10


def _self_test_fidelity(good_mode: dict, summary: dict) -> list[str]:
    """A faithful setup passes; every spoiled stage fails and names its field (the negative controls)."""
    problems: list[str] = []

    def stage(intensity=4, ai=(("Gold", "Hard", "Squirrel"), ("Ruby", "Easy", "Squirrel")), human=("Jade", "Squirrel"),
              ordinals=True, levels=True):
        return {"read": True, "intensity": intensity, "seatCount": 1 + len(ai),
                "domainCount": len({human[0]} | {a[0] for a in ai}), "domainCountControl": 0,
                "humans": [{"clientId": 0, "name": "Pilot", "domain": human[0], "hull": human[1]}],
                "ai": [{"ordinal": i if ordinals else -1, "name": "", "domain": a[0], "level": a[1] if levels else "",
                        "hull": a[2]} for i, a in enumerate(ai)],
                "sources": [], "unread": []}

    def setup(**stages):
        f = {"ran": True, "card": "SkimRace", "setup": "random", "seed": 33001, "actions": [], "mismatches": [],
             "rematchAsked": False, "rematch": {"read": False},
             "shown": stage(), "launched": stage(), "seated": stage(),
             # the end screen ranks by score and prints no level: another order, no ordinals
             "reported": stage(ai=(("Ruby", "Easy", "Squirrel"), ("Gold", "Hard", "Squirrel")), ordinals=False, levels=False)}
        f.update(stages)
        m = copy.deepcopy(good_mode)
        m.update(setup="random", setupLabel="r1", seed=33001, fidelity=f)
        return m

    clean = setup()
    if verdict(clean)[0] != PASSED:
        problems.append("fidelity: a faithful setup failed: " + verdict(clean)[1])

    spoilers = {
        # Yash, 2026-12-13: "it defaulted to 4, I saw it in the UI, but when I'm playing it's intensity 1"
        "the panel showed intensity 4, the match ran 1": (dict(seated=stage(intensity=1)), "seated", "intensity"),
        "the launch data carried another intensity": (dict(launched=stage(intensity=2)), "launched", "intensity"),
        # "I chose one gold ... and here it shows I had a teammate of gold and one ruby"
        "the end screen put an AI on another team": (
            dict(reported=stage(ai=(("Jade", "", "Squirrel"), ("Gold", "", "Squirrel")), ordinals=False, levels=False)),
            "reported", "ai{domain,hull}"),
        "an AI shown Hard was seated Easy": (
            dict(seated=stage(ai=(("Gold", "Easy", "Squirrel"), ("Ruby", "Easy", "Squirrel")))), "seated", "ai{domain,level,hull}"),
        "AI seat 0 launched on another domain": (
            dict(launched=stage(ai=(("Ruby", "Hard", "Squirrel"), ("Gold", "Easy", "Squirrel")))), "launched", "ai[0].domain"),
        "the human flew another team": (dict(seated=stage(human=("Ruby", "Squirrel"))), "seated", "humans[0].domain"),
        "the human flew another hull": (dict(seated=stage(human=("Jade", "Manta"))), "seated", "humans[0].hull"),
        "a seat went missing": (dict(seated=stage(ai=(("Gold", "Hard", "Squirrel"),))), "seated", "seatCount"),
        "the rematch seated another team": (
            dict(rematchAsked=True, rematch=stage(ai=(("Jade", "Hard", "Squirrel"), ("Ruby", "Easy", "Squirrel")))),
            "rematch", "ai{domain,level,hull}"),
    }
    assert len(spoilers) + 1 == FIDELITY_SPOILERS   # + the remembered setup that lost a seat, below
    for name, (change, want_stage, want_field) in spoilers.items():
        m = setup(**change)
        result, why = verdict(m)
        found = fidelity_mismatches(m["fidelity"])
        if result != FAILED:
            problems.append(f"fidelity: {name}: judged {result}, must be failed")
        if not any(x["stage"] == want_stage and x["field"] == want_field for x in found):
            problems.append(f"fidelity: {name}: no mismatch at {want_stage} {want_field} (found {found})")

    # A stage that was never read is a failure, not a pass by silence; so is a setup that was never recorded.
    for name, change in {"reported unread": dict(reported={"read": False}), "shown unread": dict(shown={"read": False})}.items():
        if verdict(setup(**change))[0] != FAILED:
            problems.append(f"fidelity: {name}: passed")
    unrecorded = setup()
    unrecorded["fidelity"] = {"ran": False}
    if verdict(unrecorded)[0] != FAILED:
        problems.append("fidelity: a setup the run did not record passed")
    # The engine's own list is not trusted alone: a mismatch it lists fails even where this tool's rules find none.
    listed = setup(mismatches=[{"stage": "seated", "field": "something new", "shown": "a", "actual": "b"}])
    if verdict(listed)[0] != FAILED:
        problems.append("fidelity: a mismatch the engine listed was dropped")
    # A value a stage does not state is not a mismatch (the end screen prints no AI level).
    if fidelity_mismatches(setup()["fidelity"]):
        problems.append("fidelity: an unstated value counted as a mismatch")

    # One record per card; a card with one unfaithful setup publishes a failure.
    fsum = dict(summary, fidelity="quick", modes=[setup(), setup(seated=stage(intensity=1))])
    fsum["modes"][1]["setupLabel"] = "r2"
    recs = records(fsum)
    if len(recs) != 1 or recs[0]["id"] != "fidelity-skim-race" or recs[0]["result"] != "failure":
        problems.append(f"fidelity: a card with an unfaithful setup published {[(r['id'], r['result']) for r in recs]}")
    if launch_status.validate(recs[0]):
        problems.append(f"fidelity: the card record is invalid: {launch_status.validate(recs[0])}")
    ok = records(dict(summary, fidelity="quick", modes=[setup()]))
    if ok[0]["result"] != "success" or launch_status.validate(ok[0]):
        problems.append("fidelity: a faithful card did not publish a valid success")
    # The remembered setup: re-opened, the panel must show the last launch's intensity and seats.
    kept, lost = setup(), setup(shown=stage(ai=(("Gold", "Hard", "Squirrel"),)), launched=stage(ai=(("Gold", "Hard", "Squirrel"),)),
                            seated=stage(ai=(("Gold", "Hard", "Squirrel"),)),
                            reported=stage(ai=(("Gold", "", "Squirrel"),), ordinals=False, levels=False))
    lost.update(setup="remembered", setupLabel="remembered")
    rsum = dict(summary, fidelity="full", modes=[kept, lost])
    rtext, rbad = fidelity_report(rsum)
    if rbad != 1 or "remembered seatCount" not in rtext:
        problems.append("fidelity: a re-opened card that lost a seat was not named (remembered seatCount)")
    # ...but only its last launch: when the setup played just before it left no record (a killed player), the
    # re-opened card is not held to an older launch, and the setup is reported as not judged.
    first, killed, reopened = setup(), setup(), setup(shown=stage(intensity=3), launched=stage(intensity=3),
                                                      seated=stage(intensity=3), reported=stage(intensity=3))
    killed.update(setupLabel="r1", harnessFault="the player exited before the setup finished (exit -9)", fidelity={"ran": False})
    reopened.update(setup="remembered", setupLabel="remembered")
    utext, ubad = fidelity_report(dict(summary, engine="amoebius", fidelity="full", modes=[first, killed, reopened]))
    if "remembered intensity" in utext or ubad != 2 or "left no launch record" not in utext:
        problems.append("fidelity: a re-opened card was held to an older launch after a setup that left no record")
    text, bad = fidelity_report(fsum)
    if bad != 1 or "seated intensity" not in text or "seed 33001" not in text:
        problems.append("fidelity: the report does not name the card, seed, stage and field")
    # A match the run had to end (it had not ended by itself within the budget) is judged on its stages like any
    # other - clean when they agree, failed when they do not - and the report names it.
    forced, forced_bad = setup(), setup(reported=stage(ai=(("Jade", "", "Squirrel"), ("Gold", "", "Squirrel")),
                                                       ordinals=False, levels=False))
    forced["fidelity"]["turnEndsRaised"] = 1
    forced_bad["fidelity"]["turnEndsRaised"] = 1
    forced_bad["setupLabel"] = "r2"
    if verdict(forced)[0] != PASSED:
        problems.append("fidelity: a faithful setup whose match the run ended failed: " + verdict(forced)[1])
    if verdict(forced_bad)[0] != FAILED:
        problems.append("fidelity: an unfaithful end screen passed because the run ended the match")
    etext, ebad = fidelity_report(dict(summary, fidelity="full", modes=[setup(), forced, forced_bad]))
    if ebad != 1 or "2 match(es) had not ended by themselves" not in etext or "SkimRace r2" not in etext:
        problems.append("fidelity: the report does not name the matches the run ended")
    if "had not ended by themselves" in fidelity_report(dict(summary, fidelity="full", modes=[setup()]))[0]:
        problems.append("fidelity: a match that ended by itself was listed as ended by the run")
    # Play Again and a hull the panel never showed (an arena AI nobody picked a hull for): the match deals it at
    # random, and the rematch deals again. Its team and level are held; its hull is listed, not failed. A hull the
    # panel DID show is held, and so is a re-deal's team.
    def arena(shown_hulls, first_hulls, second_hulls, second_teams=("Gold", "Ruby")):
        mk = lambda hulls, teams=("Gold", "Ruby"): stage(ai=tuple(zip(teams, ("Hard", "Easy"), hulls)), human=("Jade", "Dolphin"))
        m = setup(shown=mk(shown_hulls), launched=mk(shown_hulls), seated=mk(first_hulls),
                  reported=stage(ai=tuple(zip(("Gold", "Ruby"), ("", ""), first_hulls)), human=("Jade", "Dolphin"),
                                 ordinals=False, levels=False),
                  rematchAsked=True, rematch=mk(second_hulls, second_teams))
        m["setupLabel"] = "default"
        return m

    redeal = arena(("Orca", ""), ("Orca", "Thresher"), ("Orca", "Serpent"))
    if verdict(redeal)[0] != PASSED:
        problems.append("fidelity: a hull the panel never showed, dealt again by Play Again, failed: " + verdict(redeal)[1])
    if dealt_again(redeal["fidelity"]) != ["Ruby AI Easy: Thresher then Serpent"]:
        problems.append(f"fidelity: the hull dealt again reads {dealt_again(redeal['fidelity'])}")
    dtext, dbad = fidelity_report(dict(summary, fidelity="full", modes=[redeal]))
    if dbad or "dealt an AI nobody picked a hull for another hull" not in dtext or "Thresher then Serpent" not in dtext:
        problems.append("fidelity: the report does not list the hull Play Again dealt again")
    old_player = arena(("Orca", ""), ("Orca", "Thresher"), ("Orca", "Serpent"))
    old_player["fidelity"]["mismatches"] = [{"stage": "rematch", "field": "ai{domain,level,hull}", "shown": "a", "actual": "b"}]
    if verdict(old_player)[0] != PASSED:
        problems.append("fidelity: the engine's own entry brought a dealt-again hull back as a failure")
    for name, spoiled in {
        "a hull the panel showed changed after Play Again": arena(("Orca", ""), ("Orca", "Thresher"), ("Dolphin", "Thresher")),
        "the dealt seat changed team after Play Again": arena(("Orca", ""), ("Orca", "Thresher"), ("Orca", "Serpent"), ("Gold", "Jade")),
        "every hull was shown and one changed after Play Again": arena(("Orca", "Thresher"), ("Orca", "Thresher"), ("Orca", "Serpent")),
    }.items():
        result, why = verdict(spoiled)
        if result != FAILED or "rematch" not in why:
            problems.append(f"fidelity: {name}: {result} ({why})")
    # The setups table says what the panel showed, in words, and which stage differs.
    said = roster_words(stage())
    if said != "I4, 3 seats: Jade (you); Gold (AI Hard); Ruby (AI Easy)":
        problems.append(f"fidelity: the roster in words reads '{said}'")
    arena = roster_words(stage(ai=(("Jade", "Medium", "Orca"), ("Ruby", "Hard", "")), human=("Jade", "Dolphin")))
    if arena != "I4, 3 seats: Jade (you Dolphin, AI Medium Orca); Ruby (AI Hard (no hull shown))":
        problems.append(f"fidelity: an arena roster in words reads '{arena}'")
    listed = setups_table(dict(summary, fidelity="full", modes=[setup(), forced, setup(seated=stage(intensity=1))]))
    lines = listed.splitlines()
    if (len(lines) != 3 or "seated agrees, end screen agrees" not in lines[0] or "match ended by the run" not in lines[1]
            or "seated DIFFERS: intensity" not in lines[2]):
        problems.append("fidelity: the setups table does not say what each stage did: " + listed)
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("records", "check"):
        p = sub.add_parser(name)
        p.add_argument("summary", help="summary.json, or the directory holding it")
    p = sub.add_parser("publish")
    p.add_argument("summary")
    p.add_argument("--dry-run", action="store_true", help="validate and print every record; push nothing")
    p.add_argument("--remote", default="origin")
    p.add_argument("--repo", default=".")
    p = sub.add_parser("fidelity")
    p.add_argument("summary", help="a fidelity run's summary.json, or the directory holding it")
    p.add_argument("--markdown", action="store_true", help="print the two tables as Markdown")
    p.add_argument("--setups", action="store_true",
                   help="also list every setup played: what its panel showed at Start and whether each later stage agrees")
    sub.add_parser("self-test")
    args = ap.parse_args(argv)

    if args.cmd == "self-test":
        return self_test()

    summary = load(args.summary)
    if args.cmd == "fidelity":
        try:
            text, bad = fidelity_report(summary, args.markdown)
        except ValueError as e:
            print(f"refusing the summary: {e}", file=sys.stderr)
            return 1
        print(text)
        if args.setups:
            print()
            print(setups_table(summary, args.markdown))
        return 1 if bad else 0
    try:
        recs = records(summary)
    except ValueError as e:
        print(f"refusing the summary: {e}", file=sys.stderr)
        return 1
    invalid = {r["id"]: launch_status.validate(r) for r in recs}
    invalid = {k: v for k, v in invalid.items() if v}
    if invalid:
        for k, v in invalid.items():
            print(f"{k}: " + "; ".join(v), file=sys.stderr)
        return 1

    if args.cmd == "records":
        print(json.dumps(recs, indent=2, sort_keys=True))
        return 0
    if args.cmd == "check":
        print(table(recs))
        bad = [r for r in recs if r["result"] == "failure"]
        print(f"\n{len(recs) - len(bad)} of {len(recs)} modes did not fail ({sum(r['result'] == 'skipped' for r in recs)} skipped)")
        return 1 if bad else 0
    # publish
    if args.dry_run:
        print(json.dumps(recs, indent=2, sort_keys=True))
        print(f"dry run: {len(recs)} record(s) valid, nothing pushed")
        return 0
    for r in recs:
        launch_status.publish(r, Path(args.repo), args.remote)
    return 0


if __name__ == "__main__":
    sys.exit(main())
