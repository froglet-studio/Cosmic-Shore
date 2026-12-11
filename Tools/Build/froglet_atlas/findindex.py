"""Find's index: every record of every view, small enough to search on the first keystroke (VIEWS.md 5, Find).

The page's Find box searches all views at once. Without an index it had to download every view (~28 MB) before the
first result; this index holds only what Find matches and shows: names, other names (tags, `x` ids that are not
records), ids, kind, the views a thing lives in, one small picture for the things that have one, and the one-line
text of laws, terms, insights and findings (so a phrase of the canon finds its law). Never bodies.

One thing in many views is one row: records with the same id in several views, records whose `x` twin has the same
name, and same-named things of a thing kind (vessel, game, person, pilot, skill, tool...) in different views are
merged, and the row names the view that owns the kind (a vessel's home is the Fleet) first.

Written as views/find.json.txt (gzip, base64: the page's inflateText reads it, the same as a view's shards):

    {"v": 1, "views": [view ids], "kinds": [[kind, tier]],
     "rows": [[name, kind, pre, suf, view, tags, twins, pic, line], ...]}

Rows are sorted by id and each id is written as `pre` characters shared with the previous row's id plus `suf`.
`view` is the home view's index; `twins` lists [id, view] of the same thing elsewhere; empty trailing fields are cut.
`tier` ranks kinds: 0 the game's own things (vessel, game, loop, person, law...), 1 work items and files, 2 the long tail
(doc sections, commits, steps), 3 containers.
"""
from __future__ import annotations

import base64
import gzip
import json
import re
from collections import defaultdict

FILE = "find.json.txt"

TIER0 = {"vessel", "game", "loop", "person", "pilot", "element", "ability", "skill", "tool", "law", "term", "system",
         "lab", "faction", "faction-type", "concept", "place", "domain", "persona", "kit", "verb", "hub", "metric",
         "insight", "principle", "combo", "mode", "risk", "idea", "proposal", "journey", "lore", "wf",
         "foe", "bloodline", "mission", "fleet", "platform", "blocker", "gate", "rig", "sim", "search", "study"}
TIER2 = {"sec", "step", "commit", "day", "week", "month", "year", "shape", "link", "card", "move", "approval",
         "handoff", "call", "reviewee", "dir", "named", "event", "check", "fact", "cell", "change", "fate", "page",
         "history", "phase", "role", "flight", "table", "thing", "module", "doc"}
# a "summary" card (the Tools view's Most used, Skills by how often they are used) is a headline people look for, so it
# ranks with work items and its one-line text is searched ("most used skills" finds Most used)
TIER3 = {"group", "section", "root", "workspace", "topic", "aspect", "kind", "origin", "canon", "area", "sec-group",
         "list", "theme", "stage", "queue", "suite", "drive", "linked"}
# views whose records are pages of an outside source: a "lore" or "design" page there is a page, not the thing
SOURCE_VIEWS = {"notion", "drive", "figma", "docs", "cases"}
# the view that owns a kind: a merged row names it first
HOME = {"vessel": "fleet", "element": "fleet", "ability": "fleet", "pilot": "fleet", "game": "games",
        "person": "team", "skill": "tools", "tool": "tools", "law": "canon", "term": "terms", "loop": "loops",
        "md": "docs", "insight": "insights", "lab": "labs", "risk": "risks"}
# kinds whose one-line text is searched (a canon law's sentence, a term's meaning, an insight's claim)
LINE_KINDS = {"law", "term", "insight", "finding", "principle", "summary"}
THING = {"vessel", "game", "person", "pilot", "skill", "tool", "element", "faction", "lab", "term"}
# kinds that are one thing under different names of kind: a game, the loop of its round and a vessel's combo loop in it
# share a name ("Brood Rush" the game and "Brood Rush" the loop) and are one row; the first kind listed names the row
SAME_THING = ("game", "loop", "combo")
PIC_KEYS = ("vessel_icon", "game_icon", "artifact_icon", "element_shape", "game_card", "petal", "silhouette",
            "named_vessel", "named_game", "callsign_scene")


def _norm(s) -> str:
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def tier(vid: str, kind: str) -> int:
    if kind in TIER3 or kind.endswith("-fact"):
        return 3 if kind in TIER3 else 2
    if kind in TIER2:
        return 2
    if kind in TIER0 and vid not in SOURCE_VIEWS:
        return 0
    return 1


def _pic(r: dict) -> str:
    vs = r.get("vs") or {}
    for k in PIC_KEYS:
        v = vs.get(k)
        if isinstance(v, str) and v:
            return v
    img = r.get("img")
    return img if isinstance(img, str) else ""


def build(views: list) -> dict:
    """views: (id, order, records) for every view that has records. Returns the index dict."""
    views = sorted(views, key=lambda v: v[1])
    vids = [v[0] for v in views]
    vorder = {v: i for i, v in enumerate(vids)}
    recs = {v[0]: v[2] for v in views}
    par: dict = {}

    def find(x):
        while par.setdefault(x, x) != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def union(a, b):
        par[find(a)] = find(b)

    byid = defaultdict(list)
    for vid, R in recs.items():
        for id in R:
            if id.startswith("bucket:"):
                continue
            byid[id].append((vid, id))
            find((vid, id))
    for ns in byid.values():
        for n in ns[1:]:
            union(ns[0], n)
    things = defaultdict(list)
    for vid, R in recs.items():
        for id, r in R.items():
            if id.startswith("bucket:"):
                continue
            for x in r.get("x") or []:  # an x twin with the same name is the same thing
                for n in byid.get(x, []):
                    if _norm(recs[n[0]][n[1]].get("n", "")) == _norm(r.get("n", "")):
                        union((vid, id), n)
            if r.get("k") in THING and vid not in SOURCE_VIEWS:
                things[(r["k"], _norm(r.get("n", "")))].append((vid, id))
            if r.get("k") in SAME_THING and vid not in SOURCE_VIEWS:
                things[("same", _norm(r.get("n", "")))].append((vid, id))
    for key, ns in things.items():
        if key[0] == "same" and len({recs[v][i].get("k") for v, i in ns}) < 2:
            continue  # same-named things of one kind merge by the rule above, not this one
        if len({v for v, _ in ns}) > 1 and len(ns) <= 6:
            for n in ns[1:]:
                union(ns[0], n)
    comps = defaultdict(list)
    for n in par:
        comps[find(n)].append(n)

    kinds: list = []
    kidx: dict = {}
    rows = []
    for c in comps.values():
        def rank(n):
            vid, id = n
            k = recs[vid][id].get("k", "")
            same = SAME_THING.index(k) if k in SAME_THING else len(SAME_THING)
            return (tier(vid, k), same, 0 if HOME.get(k) == vid else 1, vorder[vid], id)
        c.sort(key=rank)
        vid, id = c[0]
        r = recs[vid][id]
        k = str(r.get("k", ""))
        t = tier(vid, k)
        if (k, t) not in kidx:
            kidx[(k, t)] = len(kinds)
            kinds.append([k, t])
        name = str(r.get("n", "") or id)
        seen = {_norm(name)}
        tags = []
        for m in c:  # other names: tags, twins' names, x ids that are not records (files, code)
            rr = recs[m[0]][m[1]]
            for s in [rr.get("n", "")] + list(rr.get("tg") or []) + [x for x in rr.get("x") or [] if x not in byid]:
                s = str(s).strip()
                if s and _norm(s) not in seen and len(s) < 120:
                    seen.add(_norm(s))
                    tags.append(s)
            if m[0] == "foryou" and rr.get("k") == "person" and "foryou" not in seen:  # "for you garrett" finds the card
                seen.add("foryou")
                tags.insert(1, "For you")
        pic = next((p for p in (_pic(recs[m[0]][m[1]]) for m in c) if p), "") if t == 0 else ""
        line = ""
        if k in LINE_KINDS:
            line = re.sub(r"\s+", " ", str(r.get("d", "") or "")).strip()[:220]
        twins = [[m[1], vorder[m[0]]] for m in c[1:]]
        rows.append([id, name, kidx[(k, t)], vorder[vid], " | ".join(tags[:6]), twins, pic, line])
    rows.sort(key=lambda x: x[0])
    out = []
    prev = ""
    for id, name, ki, vi, tags, twins, pic, line in rows:
        pre = 0
        lim = min(len(prev), len(id), 255)
        while pre < lim and prev[pre] == id[pre]:
            pre += 1
        row = [name, ki, pre, id[pre:], vi, tags, twins, pic, line]
        while row[-1] in ("", [], None):
            row.pop()
        out.append(row)
        prev = id
    return {"v": 1, "views": vids, "kinds": kinds, "rows": out}


def encode(index: dict) -> str:
    raw = json.dumps(index, separators=(",", ":"), ensure_ascii=False).encode()
    return base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode("ascii")


def decode_ids(index: dict) -> list:
    """The full ids of the rows, as the page rebuilds them (for tests)."""
    ids, prev = [], ""
    for row in index["rows"]:
        prev = prev[:row[2]] + row[3]
        ids.append(prev)
    return ids


def self_test() -> list[str]:
    errs = []
    views = [
        ("loops", 10, {"L:vessel/Angler": {"k": "vessel", "n": "Angler", "x": ["V:Angler"]},
                       "L:round.broodrush": {"k": "loop", "n": "Brood Rush"},
                       "bucket:x": {"k": "group", "n": "Bucket"}}),
        ("fleet", 30, {"V:Angler": {"k": "vessel", "n": "Angler", "x": ["L:vessel/Angler"],
                                    "vs": {"vessel_icon": "pics/a.png"}},
                       "E:Time": {"k": "element", "n": "Time"}}),
        ("team", 70, {"P:Garrett": {"k": "person", "n": "Garrett", "tg": ["Garrett Milliron"]}}),
        ("people", 60, {"P:Garrett": {"k": "person", "n": "Garrett"}}),
        ("foryou", 1, {"fy:person/Garrett": {"k": "person", "n": "Garrett"}}),
        ("tools", 50, {"tools/most-used": {"k": "summary", "n": "Most used", "d": "The skills the team uses most."}}),
        ("canon", 13, {"law:x": {"k": "law", "n": "Nothing free", "d": "Every gain has a cost."}}),
        ("games", 40, {"G:BroodRush": {"k": "game", "n": "Brood Rush"}}),
        ("docs", 60, {"s:Docs/A.md#one": {"k": "sec", "n": "One"}, "s:Docs/A.md#two": {"k": "sec", "n": "Two"}}),
    ]
    ix = build(views)
    ids = decode_ids(ix)
    rows = dict(zip(ids, ix["rows"]))
    if "bucket:x" in rows:
        errs.append("find index: a bucket got a row")
    a = rows.get("V:Angler")
    if not a or ix["views"][a[4]] != "fleet" or [ix["views"][t[1]] for t in a[6]] != ["loops"] or a[7] != "pics/a.png":
        errs.append(f"find index: the Angler twins are not one row homed in the Fleet with its picture: {a}")
    g = rows.get("P:Garrett")
    if not g or ix["views"][g[4]] != "team" or "Garrett Milliron" not in g[5]:
        errs.append(f"find index: Garrett is not one row homed in the Team with his other name: {g}")
    br = rows.get("G:BroodRush")
    if "L:round.broodrush" in rows or not br or [t[0] for t in br[6]] != ["L:round.broodrush"]:
        errs.append(f"find index: the Brood Rush game and loop are not one row homed in the Games: {br}")
    law = rows.get("law:x")
    if not law or law[-1] != "Every gain has a cost.":
        errs.append("find index: a law's sentence is not searchable")
    if not g or "For you" not in g[5] or "fy:person/Garrett" not in [t[0] for t in g[6]]:
        errs.append(f"find index: Garrett's For you card is not found by 'for you': {g}")
    mu = rows.get("tools/most-used")
    if not mu or mu[-1] != "The skills the team uses most." or ix["kinds"][mu[1]][1] != 1:
        errs.append(f"find index: the Most used summary card is not a tier-1 row with its line searchable: {mu}")
    if sorted(ids) != sorted(["V:Angler", "E:Time", "P:Garrett", "law:x", "tools/most-used", "G:BroodRush", "s:Docs/A.md#one", "s:Docs/A.md#two"]):
        errs.append(f"find index: ids do not round-trip: {ids}")
    back = json.loads(gzip.decompress(base64.b64decode(encode(ix))))
    if back != json.loads(json.dumps(ix)):
        errs.append("find index: encode does not round-trip")
    return errs
