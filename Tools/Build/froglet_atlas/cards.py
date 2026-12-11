"""Card order: the last pass over every view, so a card reads best first (VIEWS.md 4.1).

A record's relations reach the page in the order of its `r` keys, and the card draws one box per relation in that
order (so does the map, as zoomable boxes). Each generator writes its own relations first and the shared passes
(near, insights, Read about it, Worked on) append theirs, so before this pass every card ended in the same long tail
and the most useful boxes (who worked on it, the docs to read) came last. This pass:

- orders `r`: what a person built first; then what the thing is about (an insight's or a Notion page's subject, a
  lab's decisions, a doc's "This doc shapes"); then who worked on it, Read about it, its tests, labs and insights;
  then the view's own relations in the generator's order; last the weak or huge ones (Same as, Closest across
  sources, every PR or commit a person touched);
- sorts task lists (a vessel's Tasks, a person's Owns) open first, newest first, so the first chips are live work;
- drops from `same` and `near` what another box of the same card already shows (by id or by name), and repeats of
  one name;
- sums up a long Tested by box in one line, its first: what kinds of checks it holds and whether anyone flew its
  Amoebius scenes ("30 checks: 15 compute searches, 14 sims, 1 scene; no scene flown yet"). It is written as the
  fact `Tested by`, which the page shows as the box's first line, not in the facts.

Never adds a relation and never writes files.
"""
from __future__ import annotations

import froglet_atlas as fa

# what a person built leads their card; then what the thing is about, and whose it is
LEAD = ("builtGames", "builtVessels", "builtOther", "flags", "labFor", "shapes", "worksOn", "owner")
# the cross-view boxes a newcomer wants next (Garrett, 2026-12-11: picture, what it is, who worked on it, read about
# it, tests, insights)
NEXT = ("builtBy", "read", "testedBy", "checkedBy", "labs", "insights", "work", "owns")
# weak, or so long they are a box to zoom into rather than read
TAIL = ("same", "near", "sparked", "when", "did", "worked", "prs", "usedIn", "reviewed", "reviewedBy")
# a view whose `same` is what the page is about (its label says so), not a weak match
SAME_IS_ABOUT = ("About", "Judges", "Happened in")

# the Tested by summary's words per kind of check (others use the kind's own name)
CHECK_WORD = {"scene": ("scene", "scenes"), "suite": ("suite", "suites"), "qa": ("QA item", "QA items"),
              "sim": ("sim", "sims"), "search": ("compute search", "compute searches"),
              "check": ("CI workflow", "CI workflows"), "playtest": ("playtest", "playtests"),
              "build": ("build tested", "builds tested"), "request": ("request", "requests")}
TESTED = "Tested by"

ACTIVE = {"critical": 0, "in frogress": 1, "test": 2, "open": 3, "known": 4, "paused": 5}
TASK_LISTS = ("work", "owns")


def _rank(name: str, lead_same: bool) -> tuple:
    if name == "same" and lead_same:
        return (0, 0)
    if name in LEAD:
        return (0, 1 + LEAD.index(name))
    if name in NEXT:
        return (1, NEXT.index(name))
    if name in TAIL:
        return (3, TAIL.index(name))
    return (2, 0)  # the view's own relations, in the generator's order (sorted() is stable)


def _task_key(tasks: dict, id: str, i: int) -> tuple:
    t = tasks.get(id) or {}
    st = str(t.get("st") or "").lower()
    when = (t.get("t") or ["", ""])[-1] or ""
    return (ACTIVE.get(st, 9), "".join(chr(0x10FFFF - ord(c)) for c in when), i)


def tested_line(ids: list, kinds: dict, flown: dict) -> str:
    """One line over a Tested by box: how many checks of each kind, and how many of its scenes were flown."""
    by: dict = {}
    for i in ids:
        k = kinds.get(i) or i.split(":", 1)[0]
        by[k] = by.get(k, 0) + 1
    parts = []
    for k, n in sorted(by.items(), key=lambda kv: (-kv[1], kv[0])):
        one, many = CHECK_WORD.get(k, (k.replace("-", " "), k.replace("-", " ") + "s"))
        parts.append(f"{n} {one if n == 1 else many}")
    line = f"{len(ids)} checks: " + ", ".join(parts)
    scenes = [i for i in ids if kinds.get(i) == "scene"]
    if scenes:
        done = sum(1 for i in scenes if flown.get(i))
        line += "; no scene flown yet" if not done else "; every scene flown" if done == len(scenes) else \
            f"; {done} of {len(scenes)} scenes flown"
    return line


def apply(views: list[fa.View]) -> dict:
    tasks: dict = {}
    names: dict = {}
    kinds: dict = {}
    flown: dict = {}
    for v in views:
        if v.external:
            continue
        for id, r in v.records.items():
            names.setdefault(id, (r.get("n") or "").strip().lower())
            kinds.setdefault(id, r.get("k"))
            if (r.get("m") or {}).get("signoffs"):
                flown[id] = True
            if r.get("k") == "task":
                tasks.setdefault(id, r)
    moved = sorted_lists = dropped = summed = 0
    for v in views:
        if v.external:
            continue
        lead_same = v.rels.get("same") in SAME_IS_ABOUT
        for r in v.records.values():
            rel = r.get("r")
            if not rel:
                continue
            notes = r.get("rn") or {}
            # task lists: live work first
            for name in TASK_LISTS:
                items = rel.get(name)
                if items and len(items) > 1 and name not in notes and any(i in tasks for i in items):
                    new = [x for _, x in sorted((_task_key(tasks, x, i), x) for i, x in enumerate(items))]
                    if new != items:
                        rel[name] = new
                        sorted_lists += 1
            # weak boxes: nothing another box already shows, one chip per name
            for name in ("same", "near"):
                if name == "same" and lead_same or not rel.get(name) or name in notes:
                    continue
                shown = {x for k, xs in rel.items() if k not in ("same", "near") for x in xs}
                seen, keep = {names.get(x) for x in shown} - {"", None}, []  # a Notion twin of a task shown above
                for x in rel[name]:
                    nm = names.get(x) or x
                    if x in shown or nm in seen:
                        continue
                    seen.add(nm)
                    keep.append(x)
                if len(keep) != len(rel[name]):
                    dropped += len(rel[name]) - len(keep)
                    rel[name] = keep
            tb = rel.get("testedBy") or []
            if len(tb) >= 2 and not any(f and f[0] == TESTED for f in r.get("f") or []):
                r.setdefault("f", []).append([TESTED, tested_line(tb, kinds, flown)])
                summed += 1
            keys = list(rel)
            order = sorted(keys, key=lambda k: _rank(k, lead_same))
            if order != keys:
                r["r"] = {k: rel[k] for k in order}
                if notes:
                    r["rn"] = {k: notes[k] for k in order if k in notes} | {k: x for k, x in notes.items() if k not in rel}
                moved += 1
    return {"reordered": moved, "sorted": sorted_lists, "dropped": dropped, "summed": summed}
