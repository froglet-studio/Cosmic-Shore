#!/usr/bin/env python3
"""Cosmic Shore's canon: the YAML in Docs/Lore, checked against what the game ships.

    python3 Tools/Build/lore.py check             # schema, ids, refs, sources, and drift against the game
    python3 Tools/Build/lore.py find <words...>   # every canon line that mentions all the words (check before writing)
    python3 Tools/Build/lore.py seed [--force]    # write factions.yaml and places.yaml from the shipped pilot data
    python3 Tools/Build/lore.py questions         # canon that disagrees with itself
    python3 Tools/Build/lore.py pictures          # pilot avatars + scenes for the atlas (gitignored previews-out/)
    python3 Tools/Build/lore.py self-test

Garrett, 2026-12-09: lore lives as YAML in Docs/Lore beside the loop model, seeded from Docs/Pilots. The files:
  world.yaml     the ideas everything stands on (written by hand; each entry names its sources)
  factions.yaml  the sixteen faction types, their domain and founding factions (FactionCatalog.cs), and each
                 faction's work in the words its pilots' stories already use
  places.yaml    every pilot's home, with the lines of the stories that show it
The pilots themselves stay in Docs/Pilots/art/scenes/people.json: that file is what the game shows (written into
PaintedCrew.asset), so the lore view reads it directly and never copies it.
Layers: canon (Current on the atlas), planned (Planned), proposed (speculation, drawn dashed, never quoted as canon).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
LORE = REPO / "Docs" / "Lore"
PEOPLE = REPO / "Docs" / "Pilots" / "art" / "scenes" / "people.json"
CATALOG = REPO / "Assets" / "_Scripts" / "Data" / "Inventory" / "FactionCatalog.cs"
LAYERS = ("canon", "planned", "proposed")
KINDS = ("concept", "faction-type", "faction", "place", "era", "event", "thing", "person")
TRADES = ("trades_with", "preys_on")
CITE = re.compile(r"^(figma|notion|drive|rule|L|law|finding):\S+$")
ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
ATLAS_ID = re.compile(r"^([A-Za-z]+:|bucket:)")
DOMAIN_WORD = {"Ruby": "freedom", "Gold": "commerce", "Jade": "order"}


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def people() -> dict:
    return json.loads(PEOPLE.read_text())["people"] if PEOPLE.exists() else {}


def catalog() -> dict:
    """{faction type: {"domain": Ruby|Gold|Jade, "name": shown name, "founding": [names]}} from FactionCatalog.cs."""
    text = CATALOG.read_text()
    founding = {t: re.findall(r'"([^"]+)"', body) for t, body in
                re.findall(r"\[FactionType\.(\w+)\]\s*=\s*new\[\]\s*\{([^}]*)\}", text)}
    dom = {}
    for arm in re.findall(r"((?:FactionType\.\w+\s*(?:or\s*)?)+)=>\s*Domains\.(\w+)", text):
        for t in re.findall(r"FactionType\.(\w+)", arm[0]):
            dom[t] = arm[1]
    names = dict(re.findall(r"FactionType\.(\w+)\s*=>\s*\"([^\"]+)\"", text))
    out = {}
    for t, f in founding.items():
        out[t] = {"domain": dom.get(t, "Jade"), "name": names.get(t, t), "founding": f}
    return out


def load(name: str) -> list[dict]:
    p = LORE / name
    if not p.exists():
        return []
    return (yaml.safe_load(p.read_text()) or {}).get("entries", [])


def all_entries() -> list[dict]:
    return load("world.yaml") + load("factions.yaml") + load("places.yaml")


# ------------------------------------------------------------------------------------------------------------ seed
HEADER = """# {title}
#
# Seeded {when} by `python3 Tools/Build/lore.py seed` from the shipped pilot data (Docs/Pilots/art/scenes/people.json,
# Assets/_Scripts/Data/Inventory/FactionCatalog.cs); edit freely from here on, and `lore.py check` keeps names and
# domains in step with the game. Lines quoted from pilots' stories carry the pilot's word in `from`.
# Fields: see world.yaml. Text is printable ASCII.
"""


def generic(line: str, p: dict) -> str:
    """A faction's work as its pilots' stories tell it, with the one pilot's name taken out."""
    for n in (f"{p.get('given', '')} {p.get('family', '')}".strip(), p.get("given", "")):
        if n:
            line = line.replace(n + "'s", "its pilot's").replace(n, "one of its pilots")
    return line


def seed_factions(cat: dict, ppl: dict) -> list[dict]:
    by_faction = {}
    for word, p in ppl.items():
        by_faction.setdefault(tuple(p["faction"]), []).append((word, p))
    out = []
    for t, c in cat.items():
        tid = "faction-type-" + slug(t)
        out.append({"id": tid, "name": c["name"], "kind": "faction-type", "layer": "canon", "domain": c["domain"],
                    "summary": f"A {c['domain']} faction type ({DOMAIN_WORD[c['domain']]}), with "
                               f"{len(c['founding'])} founding factions.",
                    "sources": ["Assets/_Scripts/Data/Inventory/FactionCatalog.cs"], "refs": ["domains"]})
        for fname in c["founding"]:
            members = by_faction.get((t, fname), [])
            work, seen = [], set()
            for word, p in members:
                if len(p.get("story", [])) > 1:
                    line = generic(p["story"][1], p)
                    if line not in seen:
                        seen.add(line)
                        work.append({"line": line, "from": word})
                if len(work) >= 3:
                    break
            e = {"id": "faction-" + slug(fname), "name": fname, "kind": "faction", "layer": "canon",
                 "type": t, "domain": c["domain"],
                 "summary": (work[0]["line"] if work else f"A founding {c['name'].lower()} faction."),
                 "sources": ["Assets/_Scripts/Data/Inventory/FactionCatalog.cs"] +
                            (["Docs/Pilots/art/scenes/people.json"] if work else []),
                 "refs": [tid]}
            if len(work) > 1:
                e["also"] = work[1:]
            if work:
                e["summary_from"] = work[0]["from"]
            out.append(e)
    return out


def seed_places(ppl: dict) -> list[dict]:
    homes = {}
    for word, p in ppl.items():
        h = p.get("home")
        if h:
            homes.setdefault(h, []).append((word, p))
    out = []
    for h, members in sorted(homes.items()):
        lines = []
        for word, p in members:
            for line in p.get("story", [])[:1]:
                if h.replace("the ", "") in line and line not in [x["line"] for x in lines]:
                    lines.append({"line": line, "from": word})
            if len(lines) >= 3:
                break
        out.append({"id": "place-" + slug(h), "name": h, "kind": "place", "layer": "canon",
                    "summary": lines[0]["line"] if lines else f"Home of {len(members)} pilots.",
                    "seen": lines, "sources": ["Docs/Pilots/art/scenes/people.json"], "refs": ["cell"]})
    return out


def write_yaml(name: str, title: str, entries: list[dict], force: bool) -> bool:
    p = LORE / name
    if p.exists() and not force:
        print(f"  keep {p.relative_to(REPO)} (exists; --force rewrites it)")
        return False
    import datetime
    text = HEADER.format(title=title, when=datetime.date.today().isoformat())
    text += yaml.safe_dump({"entries": entries}, sort_keys=False, allow_unicode=False, width=118)
    p.write_text(text)
    print(f"  wrote {p.relative_to(REPO)} ({len(entries)} entries)")
    return True


def seed(force: bool = False) -> int:
    LORE.mkdir(parents=True, exist_ok=True)
    cat, ppl = catalog(), people()
    write_yaml("factions.yaml", "Factions: the sixteen types, their domains, and the founding factions with their work",
               seed_factions(cat, ppl), force)
    write_yaml("places.yaml", "Places: every pilot's home, shown by the lines of the stories set there",
               seed_places(ppl), force)
    return 0


# ----------------------------------------------------------------------------------------------------------- check
def check(quiet: bool = False) -> list[str]:
    errs = []
    entries = all_entries()
    ids = {}
    for e in entries:
        i = e.get("id", "")
        if not ID.match(str(i)):
            errs.append(f"bad id {i!r}")
        if i in ids:
            errs.append(f"duplicate id {i}")
        ids[i] = e
        for k in ("name", "kind", "layer", "summary"):
            if not e.get(k):
                errs.append(f"{i}: no {k}")
        if e.get("kind") not in KINDS:
            errs.append(f"{i}: kind {e.get('kind')!r} is not one of {', '.join(KINDS)}")
        if e.get("layer") not in LAYERS:
            errs.append(f"{i}: layer {e.get('layer')!r} is not one of {', '.join(LAYERS)}")
        for s in e.get("sources", []) or []:
            if s.startswith("froglet-tools:"):  # a file in the shared repo (froglet_tools.py); checked when it is here
                import froglet_tools  # noqa: PLC0415
                tools = froglet_tools.root(required=False)
                if tools and not (tools / s.split(":", 1)[1]).exists():
                    errs.append(f"{i}: source {s} does not exist in froglet-tools")
            elif not (REPO / s).exists():
                errs.append(f"{i}: source {s} does not exist")
        if e.get("layer") == "canon" and not e.get("sources"):
            errs.append(f"{i}: canon names no source")
        for t in e.get("shown_in", []) or []:
            if not ATLAS_ID.match(t) and not (REPO / t).exists():
                errs.append(f"{i}: shown_in {t} is neither an atlas id nor a repo path")
        text = json.dumps(e)
        if any(ord(ch) > 126 for ch in text.encode().decode("unicode_escape", "ignore") if ch not in "\n"):
            errs.append(f"{i}: text is not printable ASCII")
    for e in entries:
        for key in ("refs", "feeds"):
            for r in e.get(key, []) or []:
                if r not in ids:
                    errs.append(f"{e['id']}: {key} unknown lore id {r}")
        # trades between faction types (finding:faction-trades): each names a known type, says what it does, cites a source
        for key in TRADES:
            for t in e.get(key, []) or []:
                for k in ("to", "against"):
                    if k in t and (t[k] not in ids or ids[t[k]].get("kind") != "faction-type"):
                        errs.append(f"{e['id']}: {key} {k} {t[k]!r} is not a faction-type lore id")
                if not t.get("does"):
                    errs.append(f"{e['id']}: {key} to {t.get('to')} says nothing in `does`")
                if t.get("layer", e.get("layer")) not in LAYERS:
                    errs.append(f"{e['id']}: {key} to {t.get('to')} has layer {t.get('layer')!r}")
                src = str(t.get("source", ""))
                if not (CITE.match(src) or (REPO / src).exists()):
                    errs.append(f"{e['id']}: {key} to {t.get('to')} cites no source")
        # `cites`: sources outside the repo (a board, a Notion page, a ledger rule), as atlas ids
        for c in e.get("cites", []) or []:
            if not CITE.match(str(c.get("id", "") if isinstance(c, dict) else c)):
                errs.append(f"{e['id']}: cites {c!r} is not an atlas id (figma:, notion:, rule:, ...)")
        # `questions`: what lore was asked and what it answers; an open one has no `answer`
        for q in e.get("questions", []) or []:
            if not q.get("q"):
                errs.append(f"{e['id']}: a question with no `q`")
    # drift against the game
    cat, ppl = catalog(), people()
    if ids:
        for t, c in cat.items():
            ft = ids.get("faction-type-" + slug(t))
            if not ft:
                errs.append(f"faction type {t} (FactionCatalog.cs) has no entry in factions.yaml")
            elif ft.get("domain") != c["domain"]:
                errs.append(f"faction type {t}: lore says {ft.get('domain')}, the game says {c['domain']}")
            for f in c["founding"]:
                if "faction-" + slug(f) not in ids:
                    errs.append(f"faction {f} (FactionCatalog.cs) has no entry in factions.yaml")
        for word, p in ppl.items():
            h = p.get("home")
            if h and "place-" + slug(h) not in ids:
                errs.append(f"pilot {word}'s home {h} has no entry in places.yaml")
            ft, fname = p.get("faction", [None, None])
            if fname and "faction-" + slug(fname) not in ids:
                errs.append(f"pilot {word}'s faction {fname} has no entry in factions.yaml")
    if not quiet:
        print(f"lore: {len(entries)} entries, {len(ppl)} pilots; " + (f"{len(errs)} problems" if errs else "ok"))
        for e in errs:
            print("  " + e)
    return errs


def pictures(out: Path | None = None) -> int:
    """Each painted pilot's avatar (the scene's close-up, 160 px) and scene (480 px wide) as JPEGs under
    Docs/LoopAtlas/previews-out/{portraits,scenes}/, named in its index.json as `pilot:<word>` (img, big). The atlas
    shows the avatar on the map and the scene on the card: detail rises as you zoom in."""
    from PIL import Image
    out = out or REPO / "Docs" / "LoopAtlas" / "previews-out"
    man = json.loads((REPO / "Docs/Pilots/art/scenes/scenes.json").read_text())["scenes"]
    (out / "portraits").mkdir(parents=True, exist_ok=True)
    (out / "scenes").mkdir(parents=True, exist_ok=True)
    ip = out / "index.json"
    idx = json.loads(ip.read_text()) if ip.exists() else {}
    n = 0
    for word, sc in man.items():
        src = REPO / sc["file"]
        if not src.exists() or word not in people():
            continue
        im = Image.open(src).convert("RGB")
        box = sc.get("close")
        av = im.crop(tuple(box)) if box else im
        av.thumbnail((160, 160))
        av.save(out / "portraits" / f"{word}.jpg", "JPEG", quality=82)
        big = im.copy()
        big.thumbnail((480, 480))
        big.save(out / "scenes" / f"{word}.jpg", "JPEG", quality=80)
        idx[f"pilot:{word}"] = {"img": f"portraits/{word}.jpg", "big": f"scenes/{word}.jpg"}
        n += 1
    ip.write_text(json.dumps(idx, indent=0, sort_keys=True))
    return n


def questions() -> list[tuple[str, str]]:
    """Canon that disagrees with itself: a pilot's story that gives their faction's work to another faction of the
    same type (by that faction's own last word, such as "the Consortium" in a Brass Lantern Company story)."""
    cat, out = catalog(), []
    for word, p in people().items():
        t, own = (p.get("faction") or [None, None])[:2]
        if not t or t not in cat:
            continue
        text = " ".join(p.get("story", [])[1:2])
        for other in cat[t]["founding"]:
            if other == own:
                continue
            last = other.split()[-1]
            if last.lower() in own.lower() or len(last) < 5:
                continue
            if re.search(r"\bthe " + re.escape(last) + r"\b", text):
                out.append((f"pilot/{word}", f"{p['given']} {p['family']} flies for {own}, but their story says "
                            f"\"the {last}\" ({other} is another {cat[t]['name'].lower()} faction): {text}"))
    return out


def find(words: list[str]) -> int:
    ws = [w.lower() for w in words]
    hits = 0
    for e in all_entries():
        blob = json.dumps(e).lower()
        if all(w in blob for w in ws):
            print(f"{e['id']} ({e.get('layer')}): {e.get('summary', '')[:140]}")
            hits += 1
    for word, p in people().items():
        blob = json.dumps(p).lower()
        if all(w in blob for w in ws):
            print(f"pilot {word} ({p['given']} {p['family']}): {' '.join(p.get('story', []))[:140]}")
            hits += 1
    print(f"{hits} canon lines mention {' + '.join(words)}")
    return 0


def self_test() -> int:
    ok = True
    cat = catalog()
    good = len(cat) == 16 and cat["Pirate"]["domain"] == "Ruby" and cat["Merchant"]["domain"] == "Gold" and \
        cat["Priest"]["domain"] == "Jade" and cat["BountyHunter"]["name"] == "Bounty hunter"
    print(("  ok   " if good else "  FAIL ") + "reads the sixteen faction types and their domains from FactionCatalog.cs")
    ok &= good
    good = slug("the Glass Shoals") == "the-glass-shoals" and ID.match("place-the-glass-shoals")
    print(("  ok   " if good else "  FAIL ") + "slugs make valid lore ids")
    ok &= bool(good)
    fake = [{"id": "x", "name": "X", "kind": "concept", "layer": "canon", "summary": "s", "refs": ["nope"]}]
    global all_entries
    real = all_entries
    all_entries = lambda: fake  # noqa: E731
    try:
        errs = check(quiet=True)
    finally:
        all_entries = real
    good = any("unknown lore id nope" in e for e in errs) and any("canon names no source" in e for e in errs)
    print(("  ok   " if good else "  FAIL ") + "refuses a dangling ref and canon without a source")
    ok &= good
    fake = [{"id": "faction-type-a", "name": "A", "kind": "faction-type", "layer": "proposed", "summary": "s",
             "trades_with": [{"to": "faction-type-nope", "does": "sells", "source": "figma:X#1:2"}],
             "preys_on": [{"to": "faction-type-a", "does": "", "source": "nowhere"}]}]
    all_entries = lambda: fake  # noqa: E731
    try:
        errs = check(quiet=True)
    finally:
        all_entries = real
    good = any("not a faction-type lore id" in e for e in errs) and any("says nothing" in e for e in errs) and \
        any("cites no source" in e for e in errs)
    print(("  ok   " if good else "  FAIL ") + "refuses a trade with an unknown type, no words or no source")
    ok &= good
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "find", "seed", "questions", "pictures", "self-test"])
    ap.add_argument("words", nargs="*")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "seed":
        return seed(a.force)
    if a.cmd == "find":
        return find(a.words)
    if a.cmd == "self-test":
        return self_test()
    if a.cmd == "pictures":
        print(f"{pictures()} pilot avatars and scenes")
        return 0
    if a.cmd == "questions":
        qs = questions()
        for about, text in qs:
            print(f"{about}: {text[:220]}")
        print(f"{len(qs)} open questions")
        return 0
    return 1 if check() else 0


if __name__ == "__main__":
    sys.exit(main())
