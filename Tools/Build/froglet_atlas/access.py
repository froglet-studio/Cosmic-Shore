"""Roles on the Froglet Atlas: who may do what (Docs/LoopAtlas/model/access.yaml, Docs/LoopAtlas/ACCESS.md).

Four cumulative roles, View < Propose < Plan < Initiate; `none` (no access) is what a stranger gets by default. Every step the pages write needs a least role (`steps`); the
roster gives each person a role and their ids on each system (claude.ai, the website, GitHub).

    python3 Tools/Build/froglet_atlas access              # the roster and what each role may do
    python3 Tools/Build/froglet_atlas access Yash        # one person (a name or any of their ids)

Used by the build (views/access.json for the pages), by loop_atlas.py gather (the steward applies only what the
author's role allows) and mirrored by Docs/LoopAtlas/web/atlas-rules.js (the website's Worker).
"""
from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
ACCESS = ROOT / "Docs" / "LoopAtlas" / "model" / "access.yaml"
ROLES = ("view", "propose", "plan", "initiate")
SYSTEMS = ("claude", "froglet", "github")


def load(path: Path = ACCESS) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    problems = check(data)
    if problems:
        raise ValueError(f"{path.name}: " + "; ".join(problems))
    return data


def check(data: dict) -> list[str]:
    """Everything wrong with an access file, or []."""
    bad = []
    ids = [r.get("id") for r in data.get("roles") or []]
    if tuple(ids) != ROLES:
        bad.append(f"roles must be {', '.join(ROLES)} in that order, not {ids}")
    for key in ("default", "guest"):
        if data.get(key) not in ROLES + ("none",):
            bad.append(f"{key} must be a role or none")
    for step, role in (data.get("steps") or {}).items():
        if role not in ROLES:
            bad.append(f"step {step} needs an unknown role {role!r}")
    for must in ("read", "idea", "plan", "develop"):
        if must not in (data.get("steps") or {}):
            bad.append(f"steps must name {must}")
    seen: dict[str, str] = {}
    for p in data.get("people") or []:
        name = p.get("name")
        if not name or p.get("role") not in ROLES:
            bad.append(f"person {p}: needs a name and a role")
            continue
        if p.get("core") and p.get("role") != "initiate":
            bad.append(f"{name} is core, so their role is initiate")
        for system, pid in (p.get("ids") or {}).items():
            if system not in SYSTEMS:
                bad.append(f"{name}: unknown system {system} (one of {', '.join(SYSTEMS)})")
            elif pid:
                key = f"{system}:{str(pid).lower()}"
                if key in seen:
                    bad.append(f"{name} and {seen[key]} share the {system} id {pid}")
                seen[key] = name
        if name.lower() in seen:
            bad.append(f"{name} is listed twice")
        seen[name.lower()] = name
    return bad


def rank(role: str) -> int:
    return ROLES.index(role) if role in ROLES else -1


def person(data: dict, who: str, system: str | None = None) -> dict | None:
    """The roster entry for a name or an id (on one system, or any), or None."""
    w = str(who or "").strip().lower()
    if not w:
        return None
    for p in data.get("people") or []:
        ids = p.get("ids") or {}
        if any(str(v).lower() == w for s, v in ids.items() if v and (system is None or s == system)):
            return p
    if system is None or system == "name":
        return next((p for p in data.get("people") or [] if p["name"].lower() == w), None)
    return None


def role_of(data: dict, who: str | None, system: str | None = None, guest: bool = False) -> str:
    """A person's role: the roster's, else `default` for a signed-in stranger, else `guest`."""
    if not who:
        return data.get("guest", "none")
    p = person(data, who, system)
    if p:
        return p["role"]
    return data.get("guest", "none") if guest else data.get("default", "none")


def needs(data: dict, step: str) -> str:
    """The least role a step needs. An unknown step needs initiate, so a new button is closed until it is listed."""
    return (data.get("steps") or {}).get(step, "initiate")


def can(data: dict, role: str, step: str) -> bool:
    return rank(role) >= rank(needs(data, step))


def page_json(data: dict) -> dict:
    """What the pages read (views/access.json): roles, steps, and each person's claude.ai and website ids."""
    return {
        "schema": data.get("schema", 1),
        "roles": [{"id": r["id"], "name": r["name"], "is": r.get("is", "")} for r in data["roles"]],
        "default": data["default"], "guest": data["guest"], "steps": data["steps"],
        "people": [{"name": p["name"], "role": p["role"], "core": bool(p.get("core")),
                    "ids": {s: v for s, v in (p.get("ids") or {}).items() if v and s in ("claude", "froglet")}}
                   for p in data.get("people") or []],
    }


def run(who: str | None = None) -> int:
    data = load()
    names = {r["id"]: r["name"] for r in data["roles"]} | {"none": "no access"}
    if who:
        p = person(data, who)
        role = p["role"] if p else data["default"]
        print(f"{p['name'] if p else who}: {names[role]}" + ("" if p else " (not on the roster: the default)"))
        if p:
            print("  ids: " + ", ".join(f"{s} {v or '(not set)'}" for s, v in (p.get("ids") or {}).items()))
        print("  may: " + ", ".join(s for s in data["steps"] if can(data, role, s)))
        return 0
    for r in data["roles"]:
        steps = [s for s, need in data["steps"].items() if need == r["id"]]
        people = [p["name"] for p in data["people"] if p["role"] == r["id"]]
        print(f"{r['name']:<9} {', '.join(people) or '(nobody listed)'}")
        print(f"          adds: {', '.join(steps)}")
    print(f"Not on the roster: {names[data['default']]}; guests: {names[data['guest']]}")
    unset = [f"{p['name']} ({s})" for p in data["people"] for s in ("claude", "froglet") if not (p.get("ids") or {}).get(s)]
    if unset:
        print(f"Ids still to fill in ({len(unset)}): " + ", ".join(unset))
    return 0


def self_test() -> list[str]:
    """Problems with the committed roster and the rules, or []."""
    bad = []
    try:
        data = load()
    except (ValueError, OSError) as e:
        return [str(e)]
    core = [p["name"] for p in data["people"] if p.get("core")]
    if len(core) != 4:
        bad.append(f"the core team is four people, not {core}")
    if not all(can(data, "initiate", s) for s in data["steps"]):
        bad.append("initiate may not take every step")
    if can(data, "propose", "plan") or can(data, "plan", "develop") or can(data, "view", "idea") or can(data, "none", "read"):
        bad.append("a role reaches past its steps")
    if role_of(data, "someone-new", "claude") != data["default"] or role_of(data, None) != data["guest"]:
        bad.append("strangers and guests do not get the default and guest roles")
    if needs(data, "a-step-nobody-listed") != "initiate":
        bad.append("an unlisted step is not closed")
    g = person(data, "Garrett")
    if g and role_of(data, (g.get("ids") or {}).get("claude"), "claude") != "initiate":
        bad.append("Garrett's claude.ai id does not resolve to initiate")
    if role_of(data, "Garrett", "froglet") == "initiate":
        bad.append("a name matched as a website id")
    probe = {"roles": data["roles"], "default": "view", "guest": "view", "steps": {"read": "view", "idea": "x"},
             "people": [{"name": "A", "role": "plan", "core": True}]}
    if len(check(probe)) < 2:
        bad.append("check() let a bad step role, missing steps or a non-initiate core member through")
    return bad
