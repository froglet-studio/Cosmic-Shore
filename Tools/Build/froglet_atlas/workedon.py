"""Worked on: the games, vessels, abilities, loops and other things each person changed, not just the folders.

A post-build pass over every view (VIEWS.md 4.1). It maps every file the People view's effort lens knows (attended,
agent and review hours spread over the files each commit touched, Tools/Build/history_atlas.py) to the things the
other views say that file belongs to, then sums each person's hours per thing:

- a file a record names (`path`, a `code` or `docs` relation to the file) belongs to that record;
- a file whose path names a game mode (`MinigamePerchRun.unity`, `PerchRunController.cs`) belongs to that `G:` card,
  and one whose path names a vessel (`Squirrel/…`, `SquirrelBoost.cs`) to that `V:` card;
- a file in a vessel's kit (the Assets view's `kit:` lists) belongs to the vessel;
- only when none of those hold, a file under a folder a record names (`code` to a `d:`) belongs to that record.

Each person card gets three relations, best first with the hours in `rn`: `builtGames` (G:), `builtVessels` (V:, A:)
and `builtOther` (loops, systems, lore, skills, tools, experiments). Each thing gets `builtBy`: the people with the
most hours on it. Without the People view's history (a shallow clone) the pass does nothing. Never writes files.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict

import froglet_atlas as fa

TOP_GAMES, TOP_VESSELS, TOP_OTHER, TOP_PEOPLE = 10, 10, 10, 6
OTHER = ("L:", "sys:", "lore:", "skill:", "tool:", "exp:", "job:")
MIN_HOURS = 0.5


def team_people() -> dict:
    """Spellings (name, git names, GitHub logins) of each TEAM.json person -> their name; bots left out."""
    try:
        team = json.loads((fa.REPO / "Docs" / "TEAM.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out = {}
    for p in team.get("people", []):
        if not isinstance(p, dict) or not p.get("name") or p.get("bot"):
            continue
        spell = [p["name"], *(p.get("names") or [])]
        spell += [e.split("@")[0].split("+")[-1] for e in p.get("emails") or [] if "noreply.github" in e]
        for s in spell:
            if isinstance(s, str) and "@" not in s:
                out[s.lower()] = p["name"]
    return out


def _hours(h: float) -> str:
    return f"{h:,.0f} h" if h >= 10 else f"{h:.1f} h"


def _cls(id: str) -> str | None:
    if id.startswith("G:"):
        return "builtGames"
    if id.startswith(("V:", "A:")):
        return "builtVessels"
    if id.startswith(OTHER):
        return "builtOther"
    return None


def apply(views: list[fa.View], team: dict | None = None) -> dict:
    byid = {v.id: v for v in views}
    pv = byid.get("people")
    lens = next((l for l in (pv.lenses if pv else []) if l["id"] == "effort-hours"), None)
    if not lens or not lens.get("by"):
        return {"people": 0}
    by = {k[2:]: v for k, v in lens["by"].items() if k.startswith("f:")}
    exact: dict[str, set] = defaultdict(set)    # file path -> things
    folder: dict[str, set] = defaultdict(set)   # folder path -> things
    names_v, names_g = {}, {}
    for v in views:
        if v.external:
            continue
        for id, r in v.records.items():
            if id.startswith("kit:"):
                vid = next((x for x in r.get("x", []) if x.startswith("V:")), None)
                for a in (r.get("r") or {}).get("uses", []):
                    if vid and a.startswith("asset:"):
                        exact[a[6:]].add(vid)
                continue
            if not _cls(id):
                continue
            if id.startswith("V:"):
                names_v[id[2:]] = id
            elif id.startswith("G:"):
                names_g[id[2:]] = id
                for x in r.get("x", []):
                    if x.startswith("GM:"):
                        names_g.setdefault(x[3:], id)
            paths = [r["path"]] if r.get("path") else []
            rr = r.get("r") or {}
            paths += [t[2:] for name in ("code", "docs") for t in rr.get(name, []) if t.startswith(("f:", "d:"))]
            for p in paths:
                p = p.strip("/")
                if p in by:
                    exact[p].add(id)
                elif p.count("/") >= 2:  # never a whole top folder (Assets/_Scripts)
                    folder[p].add(id)
    # a name inside a path, at word edges (PerchRun in MinigamePerchRun.unity, not in Perch Runner)
    def rx(names):
        alts = sorted((re.escape(n) for n in names if len(n) >= 4), key=len, reverse=True)
        return re.compile(r"(?<![A-Za-z])(?:[A-Z][a-z]+)*?(" + "|".join(alts) + r")(?![a-z])") if alts else None
    rv, rg = rx(names_v), rx(names_g)
    person_thing: dict[str, dict] = defaultdict(lambda: defaultdict(float))
    for path, split in by.items():
        things = set(exact.get(path, ()))
        base = path[:-5] if path.endswith(".meta") else path
        things |= exact.get(base, set())
        for r_, names in ((rv, names_v), (rg, names_g)):
            if r_:
                for m in r_.finditer(base):
                    things.add(names[m.group(1)])
        if not things:
            p = base
            while "/" in p and not things:
                p = p.rsplit("/", 1)[0]
                things = folder.get(p, set())
        if not things:
            continue
        for person, h in split.items():
            share = h / len(things)  # a file shared by several things splits its hours
            for t in things:
                person_thing[person][t] += share
    # "Who worked on it" names people: a git name or GitHub login TEAM.json knows becomes that person, the
    # "unattributed" bucket is dropped, and anyone else is counted as "other contributors (N)" on the card
    team = team_people() if team is None else team
    if team:
        merged: dict[str, dict] = defaultdict(lambda: defaultdict(float))
        for person, things in person_thing.items():
            name = person[2:] if person.startswith("P:") else person
            if name == "unattributed":
                continue
            known = team.get(name.lower())
            key = "P:" + known if known else "?" + name
            for t, h in things.items():
                merged[key][t] += h
        person_thing = merged
    thing_people: dict[str, dict] = defaultdict(dict)
    npeople = 0
    tops = {"builtGames": TOP_GAMES, "builtVessels": TOP_VESSELS, "builtOther": TOP_OTHER}
    for person, things in person_thing.items():
        lists: dict[str, list] = defaultdict(list)
        for t, h in sorted(things.items(), key=lambda x: (-x[1], x[0])):
            if h < MIN_HOURS:
                break
            c = _cls(t)
            thing_people[t][person] = h
            if len(lists[c]) < tops[c]:
                lists[c].append((t, h))
        if not lists or person.startswith("?"):
            continue
        for v in views:
            rec = v.records.get(person)
            if rec is None or v.external:
                continue
            old = rec.get("r") or {}
            new = {c: [t for t, _ in lists[c]] for c in tops if lists.get(c)}
            rec["r"] = {**new, **{k: x for k, x in old.items() if k not in new}}  # what they built, first on the card
            rn = rec.setdefault("rn", {})
            for c in new:
                rn[c] = [_hours(h) for _, h in lists[c]]
        npeople += 1
    nthings = 0
    for v in views:
        if v.external:
            continue
        for id, rec in v.records.items():
            ppl = thing_people.get(id)
            if not ppl:
                continue
            named = {p: h for p, h in ppl.items() if not p.startswith("?")}
            others = {p: h for p, h in ppl.items() if p.startswith("?")}
            top = sorted(named.items(), key=lambda x: (-x[1], x[0]))[:TOP_PEOPLE]
            if top:
                rec.setdefault("r", {})["builtBy"] = [p for p, _ in top]
                rec.setdefault("rn", {})["builtBy"] = [_hours(h) for _, h in top]
            if others:
                rec.setdefault("f", []).append(
                    ["Others who worked on it", f"other contributors ({len(others)}), {_hours(sum(others.values()))}"])
            nthings += 1
    return {"people": npeople, "things": nthings}
