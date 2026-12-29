"""Vessel reworks: an edit of a vessel's ability matrix, moved through the Loop Atlas layers, and the prompts it sends.

A rework lives in the vessel's own file (`Docs/LoopAtlas/model/fleet/<Vessel>.yaml`, key `reworks`). It moves like a
loop: proposed (brainstorm, anyone), planned (the model's owner decided it), building (enacted: a build order is
open), done (the game has it; the vessel's Current kit is rewritten from the change), or dropped. The map's vessel
workbench (`vessels.html`) is where people edit the matrix; the steward run brings its rows into the YAML through
`loop_atlas.py gather/apply`. Each open rework gets a work order, `Docs/LoopAtlas/reworks/<id>.md`, holding the
prompts that start the build (the text comes from `model/rework.yaml`, the same text the page shows).
A rework can also change the vessel's own game cards: a change key `game:<Asset>` with the `game_fields` of
`model/rework.yaml` (pitch, rules, players, teams, scoring, intensity); the workbench's game pages write them, and the
`game` work order (/arcadegame) changes the card and the mode. Current card values: Tools/Build/game_cards.py.
And it can change who the vessel is to players: the change key `vessel` with the `vessel_fields` (superlative, vibe,
identity, player pitch, supported controls), kept in the vessel's `identity` (Tools/Build/vessel_identity.py).

  python3 Tools/Build/vessel_rework.py prompt <rework id>          # print the prompts of one rework
  python3 Tools/Build/vessel_rework.py page --html DIR [--repo R]  # write vessels.html (the workbench) into DIR

Lifecycle steps go through loop_atlas.py (`propose-rework`, `plan|develop|start|done|drop rw-...`).
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
ATLAS = REPO / "Docs" / "LoopAtlas"
MODEL_DIR = ATLAS / "model"
REWORK_YAML = MODEL_DIR / "rework.yaml"
ORDERS_DIR = ATLAS / "reworks"
PAGE_TEMPLATE = ATLAS / "page" / "vessels.template.html"
STAGES = ("proposed", "planned", "building", "done", "dropped")
VERB_FIELDS = ("ability", "does", "trigger", "scales", "arch")  # the ones the Current kit (verbs) carries
DATA_MARK = "/*@vessel-workbench-data*/null"


class ReworkError(Exception):
    pass


def spec() -> dict:
    return yaml.safe_load(REWORK_YAML.read_text(encoding="utf-8"))


def _today() -> str:
    return datetime.date.today().isoformat()


GAME = "game:"  # a change key for one of the vessel's own game cards: game:<Asset>
VESSEL = "vessel"  # the change key for the vessel's identity (vessel_fields): superlative, vibe, controls, ...


def vessel_field_ids(sp: dict | None = None) -> list[str]:
    return [f[0] for f in (sp or spec()).get("vessel_fields", [])]


def control_ids(sp: dict | None = None) -> list[str]:
    return [c[0] for c in (sp or spec()).get("controls", [])]


def _clean_vessel(ch: dict, sp: dict) -> dict:
    """A `vessel` change, checked: known fields only, controls as known ids joined by ', ' (empty = support none is
    not allowed: a vessel always flies somehow)."""
    import vessel_identity  # noqa: PLC0415  (Tools/Build, beside this file)
    out = {f: str(v).strip() for f, v in (ch or {}).items() if str(v).strip()}
    bad = set(out) - set(vessel_field_ids(sp))
    if bad:
        raise ReworkError(f"vessel: {sorted(bad)} are not vessel fields ({', '.join(vessel_field_ids(sp))})")
    if "controls" in out:
        ids = vessel_identity.as_list(out["controls"])
        unknown = [c for c in ids if c not in control_ids(sp)]
        if unknown:
            raise ReworkError(f"vessel: controls {unknown} are not in rework.yaml controls")
        out["controls"] = ", ".join(c for c in control_ids(sp) if c in ids)
    return out


def game_field_ids(sp: dict | None = None) -> list[str]:
    return [f[0] for f in (sp or spec()).get("game_fields", [])]


def _card_now(asset: str) -> dict:
    """A game card's Current values, in the rework's game fields (empty if the card cannot be read)."""
    try:
        import game_cards  # noqa: WPS433  (Tools/Build, beside this file)
        c = game_cards.cards(REPO).get(game_cards.key(asset))
    except Exception:  # noqa: BLE001
        return {}
    if not c:
        return {}
    rng = lambda a: "" if not a or a[0] is None else (str(a[0]) if a[0] == a[1] or a[1] is None else f"{a[0]}-{a[1]}")  # noqa: E731
    return {"pitch": c["short"], "rules": c["desc"], "players": rng(c["players"]), "teams": rng(c["teams"]),
            "scoring": "lowest" if c["golf"] else "highest", "intensity": rng(c["intensity"]), "name": c["name"]}


def field_ids(sp: dict | None = None) -> list[str]:
    return [f[0] for f in (sp or spec())["fields"]]


# ------------------------------------------------------------------------------------------------------------ checks

def check(model: dict, sp: dict | None = None) -> list[str]:
    """Problems with the reworks in the model, one line each."""
    sp = sp or spec()
    fields, els, gfields = set(field_ids(sp)), set(sp["elements"]), set(game_field_ids(sp))
    vfields, cids = set(vessel_field_ids(sp)), set(control_ids(sp))
    arch = set(model["archetypes"])
    errors, seen = [], set()
    for name, v in model["fleet"].items():
        for c in (v.get("identity") or {}).get("controls") or []:
            if c not in cids:
                errors.append(f"vessel '{name}' identity: control '{c}' is not in rework.yaml controls")
        for i, r in enumerate(v.get("reworks", [])):
            where = f"vessel '{name}' rework {r.get('id', i)}"
            if r["id"] in seen:
                errors.append(f"{where}: id used twice")
            seen.add(r["id"])
            if not r["id"].startswith("rw-"):
                errors.append(f"{where}: a rework id starts with rw-")
            if r["stage"] not in STAGES:
                errors.append(f"{where}: stage '{r['stage']}' is not one of {', '.join(STAGES)}")
            if not r["changes"]:
                errors.append(f"{where}: changes nothing")
            for el, ch in r["changes"].items():
                if el.startswith(GAME):
                    bad = set(ch) - gfields
                    if bad or not el[len(GAME):]:
                        errors.append(f"{where}: {el} {sorted(bad)} are not game fields ({', '.join(sorted(gfields))})")
                    continue
                if el == VESSEL:
                    bad = set(ch) - vfields
                    if bad:
                        errors.append(f"{where}: vessel {sorted(bad)} are not vessel fields ({', '.join(sorted(vfields))})")
                    for c in [x.strip() for x in str(ch.get("controls", "")).split(",") if x.strip()]:
                        if c not in cids:
                            errors.append(f"{where}: control '{c}' is not in rework.yaml controls")
                    continue
                if el not in els:
                    errors.append(f"{where}: '{el}' is not an element")
                for f, val in ch.items():
                    if f not in fields:
                        errors.append(f"{where}: {el}.{f} is not a matrix field ({', '.join(sorted(fields))})")
                    if f == "arch" and val not in arch:
                        errors.append(f"{where}: {el} archetype '{val}' is not in kit.yaml archetypes")
            if r["stage"] == "building" and "build" not in r:
                errors.append(f"{where}: building with no build order")
    return errors


# ------------------------------------------------------------------------------------------------------------ prompts

def affected_combos(vessel: dict, elements) -> list[str]:
    els = set(elements)
    out = []
    for c in vessel.get("combos", []):
        g = (c.get("gene") or {}).get("genome")
        if g in els or any(step[0] in els for step in c.get("chain", [])):
            out.append(c["name"] + (f" ({g} gene)" if g else ""))
    return out


def changes_text(vessel: dict, rework: dict, sp: dict, now_extra: dict | None = None) -> str:
    """'- Mass / Ability: "Turret Stance" -> "Bastion"' lines. now_extra holds Current values the YAML lacks
    (the level-5 upgrade, read from the ability map by the page)."""
    label = {f[0]: f[1] for f in sp["fields"]}
    lines = []
    for el in sp["elements"]:
        for f, val in (rework["changes"].get(el) or {}).items():
            was = ((vessel.get("verbs") or {}).get(el) or {}).get(f)
            if was is None:
                was = ((now_extra or {}).get(el) or {}).get(f)
            was = f'"{was}"' if was else ("(as in the ability map)" if f.startswith("upgrade") or f == "blurb" else "(nothing)")
            lines.append(f'- {el} / {label.get(f, f)}: {was} -> "{val}"')
    glabel = {f[0]: f[1] for f in sp.get("game_fields", [])}
    for key in sorted(k for k in rework["changes"] if k.startswith(GAME)):
        now = _card_now(key[len(GAME):])
        for f, val in rework["changes"][key].items():
            was = now.get(f)
            was = f'"{was}"' if was else "(nothing)"
            lines.append(f'- Game {now.get("name") or key[len(GAME):]} / {glabel.get(f, f)}: {was} -> "{val}"')
    lines += identity_lines(vessel, rework, sp)
    return "\n".join(lines)


def _identity_now(vessel: dict, f: str) -> str:
    val = (vessel.get("identity") or {}).get(f)
    return ", ".join(val) if isinstance(val, list) else (val or "")


def identity_lines(vessel: dict, rework: dict, sp: dict) -> list[str]:
    """'- Vessel / Vibe: "(nothing)" -> "heavy and unstoppable"' lines for the rework's `vessel` change."""
    vlabel = {f[0]: f[1] for f in sp.get("vessel_fields", [])}
    out = []
    for f, val in (rework["changes"].get(VESSEL) or {}).items():
        was = _identity_now(vessel, f)
        out.append(f'- Vessel / {vlabel.get(f, f)}: {chr(34) + was + chr(34) if was else "(nothing)"} -> "{val}"')
    return out


def controls_words(ids, sp: dict) -> str:
    names = {c[0]: c[1] for c in sp.get("controls", [])}
    lst = [x.strip() for x in (ids.split(",") if isinstance(ids, str) else ids or []) if x.strip()]
    return ", ".join(f"{names.get(c, c)} ({c})" for c in lst) or "none"


def prompts(vessel_name: str, vessel: dict, rework: dict, sp: dict | None = None, now_extra: dict | None = None) -> dict:
    """{intro, orders: [{id, title, skill, text}], all}: the prompts that start the rework."""
    sp = sp or spec()
    els = [e for e in sp["elements"] if rework["changes"].get(e)]
    games = sorted(k[len(GAME):] for k in rework["changes"] if k.startswith(GAME))
    ident = rework["changes"].get(VESSEL) or {}
    touched = {f for ch in rework["changes"].values() for f in ch}
    combos = affected_combos(vessel, els)
    sources = sorted({((vessel.get("verbs") or {}).get(e) or {}).get("source", "") for e in els} - {""})
    vals = {"label": vessel.get("label", vessel_name), "vessel": vessel_name, "id": rework["id"],
            "title": rework.get("title", ""), "why": rework.get("why", "") or "(not given)",
            "by": rework.get("by", ""), "changes": changes_text(vessel, rework, sp, now_extra),
            "elements": ", ".join(els) or "no element", "games": ", ".join(games) or "none",
            "combos": "; ".join(combos) or "none",
            "branch": (rework.get("build") or {}).get("branch") or "claude/re" + rework["id"].replace("rw-", "work-", 1),
            "state": {"proposed": "proposed, not yet decided", "planned": "planned", "building": "enacted",
                      "done": "built", "dropped": "dropped"}.get(rework.get("stage"), rework.get("stage", "")),
            "sources": ", ".join(sources) or "the vessel's ability docs",
            "identity": "\n".join(identity_lines(vessel, rework, sp)) or "(no change)",
            "controls": controls_words(ident.get("controls") or (vessel.get("identity") or {}).get("controls") or [], sp)}

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda m: str(vals.get(m.group(1), m.group(0))), t).strip()
    orders = []
    for o in sp["orders"]:
        if not touched & set(o["when"]):
            continue
        if o.get("combos") and not combos:
            continue
        orders.append({"id": o["id"], "title": o["title"], "skill": o["skill"], "text": fill(o["text"])})
    intro = fill(sp["intro"])
    whole = intro + "\n\n" + "\n\n".join(f"## {i + 1}. {o['title']} ({o['skill']})\n\n{o['text']}"
                                         for i, o in enumerate(orders))
    return {"intro": intro, "orders": orders, "all": whole}


def order_text(vessel_name: str, vessel: dict, rework: dict, sp: dict | None = None) -> str:
    p = prompts(vessel_name, vessel, rework, sp)
    build = rework.get("build") or {}
    state = rework["stage"] + (f", build order {build.get('s')}" if build else "")
    return (f"# Rework {rework['id']}: {vessel.get('label', vessel_name)} - {rework.get('title', '')}\n\n"
            f"Generated by `python3 Tools/Build/loop_atlas.py build` from `model/fleet/{vessel_name}.yaml`; do not edit.\n"
            f"State: **{state}**. How work moves: `Docs/LoopAtlas/PROCESS.md` (Vessel reworks).\n\n"
            "Paste everything below the line into a Claude Code session on froglet-studio/Cosmic-Shore to start the "
            "build (the steward does this itself for an enacted rework).\n\n---\n\n" + p["all"] + "\n")


def orders_files(model: dict, sp: dict | None = None) -> dict[str, str]:
    """{file name: text} for every rework that is planned or building (proposed ones live on the map only)."""
    sp = sp or spec()
    out = {}
    for name, v in model["fleet"].items():
        for r in v.get("reworks", []):
            if r["stage"] in ("planned", "building"):
                out[f"{r['id']}.md"] = order_text(name, v, r, sp)
    return out


def orders_stale(model: dict) -> list[str]:
    want = orders_files(model)
    have = {p.name: p.read_text(encoding="utf-8") for p in ORDERS_DIR.glob("rw-*.md")} if ORDERS_DIR.exists() else {}
    return sorted(k for k in set(want) | set(have) if want.get(k) != have.get(k))


def write_orders(model: dict) -> int:
    want = orders_files(model)
    if want:
        ORDERS_DIR.mkdir(parents=True, exist_ok=True)
    for p in ORDERS_DIR.glob("rw-*.md") if ORDERS_DIR.exists() else []:
        if p.name not in want:
            p.unlink()
    for k, t in want.items():
        (ORDERS_DIR / k).write_text(t, encoding="utf-8")
    return len(want)


# ------------------------------------------------------------------------------------------------------------ moves

def find(rid: str, model_dir: Path = MODEL_DIR):
    for path in sorted((model_dir / "fleet").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        for r in data.get("reworks", []):
            if r["id"] == rid:
                return path, data, r
    raise ReworkError(f"no rework '{rid}' in model/fleet/*.yaml")


def new_id(vessel: str, ref: str | None = None) -> str:
    tail = re.sub(r"[^a-z0-9]", "", (ref or datetime.datetime.now().strftime("%m%d%H%M%S")).lower())[-6:]
    return f"rw-{vessel.lower()}-{tail}"


def propose(vessel: str, changes: dict, by: str, title: str = "", why: str = "", rid: str | None = None,
            ref: str | None = None, model_dir: Path = MODEL_DIR) -> tuple[Path, dict, dict]:
    """Brainstorm: add a proposed rework to a vessel. Returns (path, data, rework) for the caller to write."""
    path = model_dir / "fleet" / f"{vessel}.yaml"
    if not path.exists():
        raise ReworkError(f"no vessel '{vessel}' (model/fleet/{vessel}.yaml)")
    sp = spec()
    clean = {}
    for el, ch in (changes or {}).items():
        if el == VESSEL:
            ch = _clean_vessel(ch, sp)
            if ch:
                clean[el] = ch
            continue
        if el.startswith(GAME):
            ch = {f: str(v).strip() for f, v in (ch or {}).items() if str(v).strip()}
            bad = set(ch) - set(game_field_ids(sp))
            if bad or not re.fullmatch(r"[A-Za-z0-9]+", el[len(GAME):]):
                raise ReworkError(f"{el}: {sorted(bad)} are not game fields" if bad else f"'{el}' is not a game card")
            if ch:
                clean[el] = ch
            continue
        if el not in sp["elements"]:
            raise ReworkError(f"'{el}' is not an element")
        ch = {f: str(v).strip() for f, v in (ch or {}).items() if str(v).strip()}
        bad = set(ch) - set(field_ids(sp))
        if bad:
            raise ReworkError(f"{el}: {sorted(bad)} are not matrix fields")
        if ch:
            clean[el] = ch
    if not clean:
        raise ReworkError("the rework changes nothing")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    taken = {r["id"] for r in data.get("reworks", [])}
    if not rid and not ref:  # two proposals in one second (the clock is the id's tail): step to a free one
        rid = new_id(vessel)
        n = 0
        while rid in taken:
            n += 1
            rid = new_id(vessel, f"{datetime.datetime.now():%m%d%H%M%S}{n}")
    rid = rid or new_id(vessel, ref)
    if rid in taken:
        raise ReworkError(f"rework '{rid}' already exists")
    r = {"id": rid, "title": (title or f"{', '.join(k.replace(GAME, '') for k in clean)} rework")[:80], "stage": "proposed", "why": why or "",
         "by": by, "at": _today(), "changes": clean}
    if ref:
        r["ref"] = ref
    data.setdefault("reworks", []).append(r)
    return path, data, r


def move(verb: str, rid: str, by: str, note: str | None = None, branch: str | None = None, why: str | None = None,
         status: str = "built", model_dir: Path = MODEL_DIR) -> tuple[Path, dict, dict, str]:
    """One lifecycle step on a rework. Returns (path, data, ledger entry text, summary); the caller writes and logs."""
    path, data, r = find(rid, model_dir)
    st = r["stage"]
    if st in ("done", "dropped"):
        raise ReworkError(f"{rid} is {st}")
    if verb == "propose":
        if note:
            r["why"] = note
    elif verb == "plan":
        if st != "proposed":
            raise ReworkError(f"{rid} is {st}; plan moves a proposed rework")
        r["stage"] = "planned"
        r["plan"] = {"by": by, "at": _today()}
    elif verb == "develop":
        if st == "building":
            raise ReworkError(f"{rid} already has a build order")
        r["stage"] = "building"
        r["build"] = {"s": "queued", "by": by, "at": _today()}
    elif verb == "start":
        if st != "building":
            raise ReworkError(f"{rid} is {st}; develop (enact) it first")
        r["build"]["s"] = "building"
        if branch:
            r["build"]["branch"] = branch
    elif verb == "done":
        if st != "building":
            raise ReworkError(f"{rid} has no build order to close")
        name = path.stem
        verbs = data.setdefault("verbs", {})
        for el, ch in r["changes"].items():
            if el == VESSEL:  # the identity the rework gave it becomes the vessel's Current identity
                ident = data.setdefault("identity", {})
                for f, v in ch.items():
                    ident[f] = [x.strip() for x in v.split(",") if x.strip()] if f == "controls" else v
                continue
            kit = {f: v for f, v in ch.items() if f in VERB_FIELDS}
            if kit and el in verbs:
                verbs[el].update(kit)
            elif kit:
                raise ReworkError(f"{name} has no {el} verb to rewrite; add it by hand, then run done")
        b = r.pop("build")
        r["stage"] = "done"
        r["now"] = {"s": status, "note": note or r.get("title", ""), "branch": b.get("branch", branch or "")}
    elif verb == "drop":
        r["stage"] = "dropped"
        r["dropWhy"] = why or ""
    else:
        raise ReworkError(f"'{verb}' does not apply to a rework")
    text = note or r.get("title", "")
    return path, data, text, f"{verb} {rid}: {r.get('title', '')} is now {r['stage']}"


# ------------------------------------------------------------------------------------------------------------ page

def _ability_maps(repo: Path) -> dict:
    """{vessel: {element: {upgrade, upgradeDoes, label, desc, unlock, input}}} read from the shipped ability maps."""
    sys.path.insert(0, str(repo / "Tools" / "Build"))
    out = {}
    try:
        from froglet_atlas.views.fleet import ability_map  # noqa: WPS433
    except Exception:  # the page still works without the level-5 column
        return out
    for p in sorted((repo / "Assets" / "Resources" / "ElementalAbilityMaps").glob("*.asset")):
        try:
            out[p.stem] = ability_map(p.read_text(errors="replace"))
        except Exception:
            continue
    return out


def drift(vessel: str, el: str, row: dict, icon: dict | None) -> list[str]:
    """Where the workbench, the Hangar (the ability map and the HUD prefab) and the Fleet Codex disagree on one cell."""
    out = []
    mine, hangar, codex = row.get("ability", ""), row.get("hangar", ""), row.get("codexName", "")
    if el != "Omni":
        if hangar and mine and mine.strip().lower() != hangar.strip().lower():
            out.append(f"The workbench calls it {mine}; the Hangar and the Codex show {hangar}.")
        if hangar and not codex:
            out.append("The Fleet Codex has no 'what it does' entry for it (Docs/FleetCodex/abilities.json).")
        elif hangar and codex and codex != hangar:
            out.append(f"The Codex entry says {codex}, which is not the Hangar's {hangar}, so the Codex drops it.")
    if icon is None:
        if el != "Omni" and (hangar or mine):
            out.append("No icon: the HUD and the Hangar show this slot as LOCKED.")
        return out
    paths = ([icon["sprite"]] if icon.get("sprite") else []) + list(icon.get("parts") or [])
    if not paths:
        out.append("No icon: the HUD and the Hangar show this slot as LOCKED.")
    for pth in paths:
        if "PLACEHOLDER" in pth:
            out.append(f"Placeholder art: {pth.rsplit('/', 1)[-1]}.")
        if "/AbilityIcons/" not in pth:
            out.append(f"The icon is not ability-row art: {pth}.")
        elif f"/AbilityIcons/{vessel}/" not in pth:
            other = pth.split("/AbilityIcons/", 1)[1].split("/", 1)[0]
            out.append(f"The icon is another vessel's ({other}): {pth.rsplit('/', 1)[-1]}.")
    return sorted(set(out), key=out.index)


def icon_files(data: dict) -> set[str]:
    """Every icon file the page shows, as repo paths (copied beside the page as icons/<path under Assets/>)."""
    out = set()
    for v in data["fleet"].values():
        for row in v["now"].values():
            ic = row.get("icon") or {}
            out.update(x for x in [ic.get("sprite"), ic.get("upgraded")] + list(ic.get("parts") or []) if x)
    return out


def copy_icons(data: dict, html_dir: Path, repo: Path = REPO) -> int:
    import shutil
    n = 0
    for rel in icon_files(data):
        src = repo / rel
        if src.exists() and rel.startswith("Assets/"):
            dst = html_dir / "icons" / rel[len("Assets/"):]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            n += 1
    return n


def bundle_icons(html_dir: Path) -> int:
    """icons.json beside the page: {"icons/<path>": data URL} for every picture under icons/, so the pictures publish
    as one file (an artifact publish takes at most 256 files a call)."""
    import base64
    root, out = html_dir / "icons", {}
    for f in sorted(x for x in root.rglob("*") if x.suffix.lower() in (".png", ".jpg", ".jpeg")) if root.exists() else []:
        mime = "image/jpeg" if f.read_bytes()[:3] == b"\xff\xd8\xff" else "image/png"
        out["icons/" + str(f.relative_to(root)).replace("\\", "/")] = f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
    write_bundle(html_dir, "icons.json", out)
    return len(out)


PICTURES_PER_FILE = 80


def write_bundle(html_dir: Path, name: str, entries: dict, per: int = PICTURES_PER_FILE) -> list[str]:
    """Write a bundle of embedded pictures beside the page. Up to `per` entries it is one file; past that `name` holds
    only {"__parts": [...]} and the entries ride in <stem>-<n>.json files of at most `per` each (the pages' bundle
    loader follows the parts). A file with hundreds of embedded pictures can't be reviewed, and then guests from outside
    the organisation can't open the map."""
    stem = name[:-5] if name.endswith(".json") else name
    for old in html_dir.glob(f"{stem}-*.json"):
        if old.stem[len(stem) + 1:].isdigit():
            old.unlink()
    items = list(entries.items())
    if len(items) <= per:
        (html_dir / name).write_text(json.dumps(entries, separators=(",", ":")), encoding="utf-8")
        return [name]
    parts = []
    for i in range(0, len(items), per):
        part = f"{stem}-{i // per}.json"
        (html_dir / part).write_text(json.dumps(dict(items[i:i + per]), separators=(",", ":")), encoding="utf-8")
        parts.append(part)
    (html_dir / name).write_text(json.dumps({"__parts": parts}, separators=(",", ":")), encoding="utf-8")
    return parts


def page_data(model: dict, repo: Path = REPO) -> dict:
    sp = spec()
    maps = _ability_maps(repo)
    codex = {}
    cp = repo / "Docs" / "FleetCodex" / "abilities.json"
    if cp.exists():
        codex = json.loads(cp.read_text(encoding="utf-8"))
    fleet = {}
    for name in model["fleetOrder"]:
        v = model["fleet"][name]
        now = {}
        for el in sp["elements"]:
            vb = (v.get("verbs") or {}).get(el) or {}
            am = (maps.get(name) or {}).get(el) or {}
            if not (vb or am):
                continue
            now[el] = {"ability": vb.get("ability") or am.get("label", ""), "does": vb.get("does", ""),
                       "trigger": vb.get("trigger", ""), "scales": vb.get("scales", ""), "arch": vb.get("arch", ""),
                       "upgrade": am.get("upgrade", ""), "upgradeDoes": am.get("upgradeDesc", ""),
                       "blurb": am.get("desc", ""),
                       "source": vb.get("source", ""), "input": am.get("input", ""),
                       "games": (v.get("games") or {}).get(el, []),
                       "codex": bool((codex.get(name) or {}).get(el)),
                       "hangar": am.get("label", ""), "hangarDoes": am.get("desc", ""),
                       "codexName": ((codex.get(name) or {}).get(el) or {}).get("ability", "")}
        fleet[name] = {"label": v.get("label", name), "lean": v.get("lean"), "now": now,
                       "combos": [{"name": c["name"], "genome": (c.get("gene") or {}).get("genome"),
                                   "els": sorted({s[0] for s in c.get("chain", []) if s[0]}),
                                   "in": c.get("in", "npx")} for c in v.get("combos", [])],
                       "reworks": v.get("reworks", []),
                       "identity": {f: (", ".join(x) if isinstance(x, list) else x)
                                    for f, x in (v.get("identity") or {}).items()}}
    try:  # what the game ships for each vessel's player pitch and controls, and where the model's identity differs
        import vessel_identity
        shipped = vessel_identity.game(repo, list(fleet))
        names = {c[0]: c[1] for c in sp.get("controls", [])}
        for name, v in fleet.items():
            g = shipped.get(name) or {}
            v["identityGame"] = {"playerPitch": g.get("playerPitch", ""), "controls": ", ".join(g.get("controls", []))}
            v["identityDrift"] = vessel_identity.drift((model["fleet"][name].get("identity") or {}), g, names)
    except Exception as e:  # noqa: BLE001
        print(f"vessels.html: no shipped identity ({e})", file=sys.stderr)
    try:  # the icons the HUD and the Hangar show (Tools/Build/hud_icons.py), and where the three sources disagree
        import hud_icons
        hud = hud_icons.icons()
    except Exception as e:  # noqa: BLE001
        print(f"vessels.html: no HUD icons ({e})", file=sys.stderr)
        hud = {}
    for name, v in fleet.items():
        icons = hud.get(hud_icons.hud_of_vessel(name) or name) or {} if hud else {}
        v["assets"] = {k: x for k, x in {
            "Vessel prefab": f"Assets/_Prefabs/Spacevessels/{name}.prefab",
            "HUD prefab": next((x.get("prefab") for x in icons.values()), None),
            "Ability map": f"Assets/Resources/ElementalAbilityMaps/{name}.asset"}.items() if x and (repo / x).exists()}
        for el in sp["elements"] + ["Omni"]:
            ic = icons.get(el)
            row = v["now"].get(el)
            if row is None and not ic:
                continue
            if row is None:
                row = v["now"][el] = {"ability": "", "hangar": "", "codexName": "", "games": []}
            row["icon"] = ic or None
            row["drift"] = drift(name, el, row, ic)
    games, game_of = {}, {}
    try:  # the game cards each element's games open (Tools/Build/game_cards.py); the matrix works without them
        import game_cards
        cs = game_cards.cards(repo)
        for c in game_cards.unique(cs):
            games[c["asset"]] = c
        for name, v in fleet.items():
            for el, row in v["now"].items():
                for g in row["games"]:
                    c = cs.get(game_cards.key(g))
                    if c:
                        game_of[g] = c["asset"]
    except Exception as e:  # noqa: BLE001
        print(f"vessels.html: no game cards ({e})", file=sys.stderr)
    return {"spec": sp, "fleet": fleet, "order": model["fleetOrder"], "archetypes": sorted(model["archetypes"]),
            "games": games, "gameOf": game_of, "built": _today()}


def render_page(model: dict, repo: Path = REPO) -> str:
    tpl = PAGE_TEMPLATE.read_text(encoding="utf-8")
    if DATA_MARK not in tpl:
        raise ReworkError(f"{PAGE_TEMPLATE} lost its data mark {DATA_MARK}")
    blob = json.dumps(page_data(model, repo), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return tpl.replace(DATA_MARK, blob)


def main(argv=None) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import loop_atlas  # noqa: WPS433
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prompt", help="print the prompts of one rework")
    p.add_argument("id")
    g = sub.add_parser("page", help="write vessels.html, the map's vessel workbench")
    g.add_argument("--html", type=Path, required=True, help="folder to write vessels.html into")
    a = ap.parse_args(argv)
    model = loop_atlas.assemble()
    if a.cmd == "prompt":
        path, data, r = find(a.id)
        print(prompts(path.stem, model["fleet"][path.stem], r)["all"])
        return 0
    a.html.mkdir(parents=True, exist_ok=True)
    (a.html / "vessels.html").write_text(render_page(model), encoding="utf-8")
    (a.html / "start.js").write_bytes((ATLAS / "page" / "start.js").read_bytes())  # Start in Claude
    print(f"copied {copy_icons(page_data(model), a.html)} icons into {a.html / 'icons'}; icons.json holds {bundle_icons(a.html)}")
    print(f"wrote {a.html / 'vessels.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
