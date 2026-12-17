"""Flow charts: the atlas's own boards (Docs/LoopAtlas/flows/<slug>.yaml), which replace FigJam.

A flow chart is sections (named frames), shapes (a FigJam shape, a sticky or text, with its text, place, size and
colour) and connectors (arrows between shapes). Imported boards keep their FigJam node ids; shapes drawn on the
atlas get `n` + base-36 ids. The file is YAML with one section, shape or connector per line (JSON is YAML), so a
change diffs as the lines it touched. Fields and process: Docs/LoopAtlas/FLOWS.md.

What a flow chart MEANS lives in Docs/LoopAtlas/flows/concepts.yaml (concepts matched to shapes by their text, joined
to loops, drivers and the game's standing today); each chart's `stages` turn that into where the game is on the
roadmap the chart draws.

Edits come from the flow chart page (flows.html) as a list of ops in a `requests` row (step `flow`). The steward
(`loop_atlas.py gather` then `apply`) files it as a change on the Proposed layer (flows/changes/<id>.json); a person
whose role allows `plan` plans it, which writes the ops into the chart; `drop` drops it.

  python3 Tools/Build/froglet_atlas/flows.py check            # every chart and concepts.yaml
  python3 Tools/Build/froglet_atlas/flows.py list
  python3 Tools/Build/froglet_atlas/flows.py show <slug>      # sections, shapes per concept, roadmap standing
  python3 Tools/Build/froglet_atlas/flows.py apply <slug> ops.json --by <person>   # edit by hand, same rules
  python3 Tools/Build/froglet_atlas/flows.py page <folder>    # the page's data: views/flows/*.json
"""
from __future__ import annotations

import argparse
import copy
import datetime as _dt
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
ATLAS = REPO / "Docs" / "LoopAtlas"
FLOWS = ATLAS / "flows"
CHANGES = FLOWS / "changes"

SHAPES = {"SQUARE", "ELLIPSE", "ROUNDED_RECTANGLE", "DIAMOND", "TRIANGLE_UP", "TRIANGLE_DOWN", "TRIANGLE_LEFT",
          "TRIANGLE_RIGHT", "PARALLELOGRAM_RIGHT", "PARALLELOGRAM_LEFT", "ENG_DATABASE", "ENG_QUEUE", "ENG_FILE",
          "ENG_FOLDER", "TRAPEZOID", "PREDEFINED_PROCESS", "SHIELD", "DOCUMENT_SINGLE", "DOCUMENT_MULTIPLE",
          "MANUAL_INPUT", "HEXAGON", "CHEVRON", "PENTAGON", "OCTAGON", "STAR", "PLUS", "ARROW_LEFT", "ARROW_RIGHT",
          "SUMMING_JUNCTION", "OR", "SPEECH_BUBBLE", "INTERNAL_STORAGE", "STICKY", "TEXT"}
PALETTE = ("gray", "light-gray", "lighter-gray", "white", "black", "red", "light-red", "orange", "light-orange",
           "yellow", "light-yellow", "lime", "green", "light-green", "dark-green", "teal", "light-teal", "blue",
           "light-blue", "deep-blue", "violet", "light-violet", "pink", "light-pink", "section-gray", "medium-gray")
CAPS = ("none", "start", "end", "both")
STANDING = ("built", "part", "changed", "absent", "dropped")
ID = re.compile(r"[A-Za-z0-9:;_-]{1,60}")
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,59}")
NODE_KEYS = {"id", "s", "t", "x", "y", "w", "h", "fill", "in", "by", "hidden"}
SEC_KEYS = {"id", "name", "x", "y", "w", "h", "fill", "in", "group"}
EDGE_KEYS = {"id", "a", "b", "cap", "t"}
TOP_KEYS = ("schema", "id", "name", "section", "origin", "status", "legend", "stages", "parts")
MAX_TEXT = 4000
MAX_OPS = 2000


class FlowError(Exception):
    pass


# ---------------------------------------------------------------------------------------------------------------- files
def path_of(slug: str, root: Path = FLOWS) -> Path:
    return root / f"{slug}.yaml"


def slugs(root: Path = FLOWS) -> list[str]:
    return sorted(p.stem for p in root.glob("*.yaml") if p.stem != "concepts")


def load(path: Path) -> dict:
    """Read a chart. The one-row-per-line layout is parsed directly (fast); anything else goes through PyYAML."""
    flow: dict = {"sections": [], "nodes": [], "edges": []}
    key = None
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            if line.startswith("- "):
                if key not in ("sections", "nodes", "edges"):
                    raise ValueError(line)
                flow[key].append(json.loads(line[2:]))
                continue
            k, _, v = line.partition(":")
            if k in ("sections", "nodes", "edges") and not v.strip():
                key = k
                continue
            flow[k] = json.loads(v.strip())
            key = None
    except (ValueError, json.JSONDecodeError):
        import yaml  # noqa: PLC0415  hand-edited: fall back to a real YAML reader
        flow = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for k in ("sections", "nodes", "edges"):
            flow[k] = flow.get(k) or []
    return flow


def dump(flow: dict) -> str:
    """YAML that diffs well: the header as YAML, every section, shape and connector on one line (JSON is YAML)."""
    lines = [f"# Flow chart: {flow['name']}. Edit on the atlas (flows.html#{flow['id']}) or here.",
             "# Fields: Docs/LoopAtlas/FLOWS.md. One section, node or edge per line."]
    for k in TOP_KEYS:
        if k in flow:
            lines.append(f"{k}: {json.dumps(flow[k], ensure_ascii=False)}")
    for k in ("sections", "nodes", "edges"):
        lines.append(f"{k}:")
        for row in flow.get(k, []):
            lines.append("- " + json.dumps(row, ensure_ascii=False, separators=(", ", ": ")))
    return "\n".join(lines) + "\n"


def load_all(root: Path = FLOWS) -> dict[str, dict]:
    return {s: load(path_of(s, root)) for s in slugs(root)}


def load_concepts(root: Path = FLOWS) -> dict:
    p = root / "concepts.yaml"
    if not p.exists():
        return {"concepts": []}
    import yaml  # noqa: PLC0415
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {"concepts": []}


# ---------------------------------------------------------------------------------------------------------------- check
def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def check(flow: dict, slug: str = "") -> list[str]:
    """Problems with one chart, each a sentence naming the row."""
    bad, where = [], slug or flow.get("id", "?")
    if flow.get("schema") != 1:
        bad.append(f"{where}: schema must be 1")
    if not SLUG.fullmatch(str(flow.get("id", ""))):
        bad.append(f"{where}: id must be a lower-case slug")
    if slug and flow.get("id") != slug:
        bad.append(f"{where}: id {flow.get('id')!r} differs from the file name")
    if not str(flow.get("name", "")).strip():
        bad.append(f"{where}: needs a name")
    if flow.get("section") not in ("planning",):
        bad.append(f"{where}: section must be planning")
    ids: set[str] = set()
    secs = {s.get("id") for s in flow["sections"]}
    for kind, rows, keys in (("section", flow["sections"], SEC_KEYS), ("shape", flow["nodes"], NODE_KEYS)):
        for r in rows:
            rid = str(r.get("id", ""))
            if not ID.fullmatch(rid):
                bad.append(f"{where}: {kind} id {rid!r} is not an id")
            if rid in ids:
                bad.append(f"{where}: id {rid} is used twice")
            ids.add(rid)
            if extra := set(r) - keys:
                bad.append(f"{where}: {kind} {rid} has unknown keys {sorted(extra)}")
            for k in ("x", "y", "w", "h"):
                if not _num(r.get(k)) or (k in "wh" and r[k] <= 0):
                    bad.append(f"{where}: {kind} {rid} needs a number {k}" + (" above 0" if k in "wh" else ""))
            if r.get("fill") is not None and r["fill"] not in PALETTE:
                bad.append(f"{where}: {kind} {rid} fill {r['fill']!r} is not in the palette (FLOWS.md)")
            if r.get("in") is not None and r["in"] not in secs:
                bad.append(f"{where}: {kind} {rid} sits in a section that does not exist: {r['in']}")
            if kind == "shape":
                if r.get("s") not in SHAPES:
                    bad.append(f"{where}: shape {rid} has an unknown shape {r.get('s')!r}")
                if not isinstance(r.get("t", ""), str) or len(r.get("t", "")) > MAX_TEXT:
                    bad.append(f"{where}: shape {rid} text must be a string under {MAX_TEXT} characters")
            elif not isinstance(r.get("name", ""), str):
                bad.append(f"{where}: section {rid} name must be a string")
    nodes = {n["id"] for n in flow["nodes"] if "id" in n} | secs  # a connector may end on a section, as in FigJam
    for e in flow["edges"]:
        eid = str(e.get("id", ""))
        if not ID.fullmatch(eid) or eid in ids:
            bad.append(f"{where}: connector id {eid!r} is not a free id")
        ids.add(eid)
        if extra := set(e) - EDGE_KEYS:
            bad.append(f"{where}: connector {eid} has unknown keys {sorted(extra)}")
        for end in ("a", "b"):
            if e.get(end) not in nodes:
                bad.append(f"{where}: connector {eid} ends at {e.get(end)!r}, which is no shape or section")
        if e.get("cap", "end") not in CAPS:
            bad.append(f"{where}: connector {eid} cap must be one of {', '.join(CAPS)}")
    # a section must not sit inside itself
    parent = {s["id"]: s.get("in") for s in flow["sections"] if "id" in s}
    for sid in parent:
        seen, cur = set(), sid
        while cur and cur not in seen:
            seen.add(cur)
            cur = parent.get(cur)
        if cur:
            bad.append(f"{where}: section {sid} sits inside itself")
    for p in flow.get("parts") or []:
        at = p.get("at") if isinstance(p, dict) else None
        if not (isinstance(at, list) and len(at) == 2 and all(_num(v) for v in at)) or \
                not str(p.get("name", "")).strip() or set(p) - {"at", "name", "note"}:
            bad.append(f"{where}: a part needs at [x, y] and a name (and may have a note): {p!r}")
    for st in flow.get("stages") or []:
        for s in st.get("sections") or []:
            if s not in secs:
                bad.append(f"{where}: stage {st.get('id')} names a section that does not exist: {s}")
    return bad


def check_concepts(con: dict, flows: dict[str, dict], loop_ids: set[str] | None = None,
                   driver_ids: set[str] | None = None) -> list[str]:
    bad, seen = [], set()
    keys = {"id", "name", "match", "flows", "skip", "is", "about", "drivers", "now", "game", "insight", "answers"}
    for c in con.get("concepts") or []:
        cid = c.get("id", "?")
        if extra := {str(k) for k in c} - keys:  # `on:` would read as True in YAML: say `about`
            bad.append(f"concepts: {cid} has unknown keys {sorted(extra)}")
        if not SLUG.fullmatch(str(cid)) or cid in seen:
            bad.append(f"concepts: id {cid!r} must be a free lower-case slug")
        seen.add(cid)
        for k in ("name", "match", "is", "now"):
            if not c.get(k):
                bad.append(f"concepts: {cid} needs {k}")
        if c.get("now") and c["now"] not in STANDING:
            bad.append(f"concepts: {cid} now must be one of {', '.join(STANDING)}")
        try:
            re.compile(str(c.get("match", "")), re.I)
        except re.error as e:
            bad.append(f"concepts: {cid} match is not a regex: {e}")
        for f in (c.get("flows") or []) + (c.get("skip") or []):
            if f not in flows:
                bad.append(f"concepts: {cid} names a chart that does not exist: {f}")
        for ref in (c.get("about") or []) + ([c["answers"]] if c.get("answers") else []):
            if loop_ids is not None and ref.startswith("L:") and ref[2:] not in loop_ids:
                bad.append(f"concepts: {cid} names a loop the model does not have: {ref}")
        for d in c.get("drivers") or []:
            if driver_ids is not None and d not in driver_ids:
                bad.append(f"concepts: {cid} names a driver the model does not have: {d}")
        if not any(match_concept(c, slug, n) for slug, fl in flows.items() for n in fl["nodes"]):
            bad.append(f"concepts: {cid} matches no shape on any chart")
    return bad


# ---------------------------------------------------------------------------------------------------------------- meaning
def _clean(t: str) -> str:
    return re.sub(r"\s+", " ", t or "").strip()


def match_concept(c: dict, slug: str, node: dict) -> bool:
    if (c.get("flows") and slug not in c["flows"]) or slug in (c.get("skip") or []):
        return False
    rx = c.get("_rx") or re.compile(str(c["match"]), re.I)
    c["_rx"] = rx
    return bool(rx.search(_clean(node.get("t", ""))))


def concepts_of(con: dict, slug: str, node: dict) -> list[str]:
    return [c["id"] for c in con.get("concepts") or [] if match_concept(c, slug, node)]


def stage_of(flow: dict, node: dict, parents: dict[str, str | None]) -> str | None:
    """The roadmap stage a shape belongs to: the first stage naming one of its sections, else the first box holding
    its centre."""
    chain, cur = [], node.get("in")
    while cur:
        chain.append(cur)
        cur = parents.get(cur)
    cx, cy = node["x"] + node["w"] / 2, node["y"] + node["h"] / 2
    for st in flow.get("stages") or []:
        if set(st.get("sections") or []) & set(chain):
            return st["id"]
    for st in flow.get("stages") or []:
        for x0, y0, x1, y1 in st.get("boxes") or []:
            if x0 <= cx <= x1 and y0 <= cy <= y1:
                return st["id"]
    return None


WEIGHT = {"built": 1.0, "part": 0.5, "changed": 0.5, "absent": 0.0, "dropped": 0.0}


def standing(flow: dict, con: dict) -> dict:
    """Per stage: shapes, shapes that carry a concept, and the count per standing (a shape with several concepts
    counts its best). `score` is built 1, part or changed 0.5, absent or dropped 0, over the shapes with a concept."""
    by = {c["id"]: c for c in con.get("concepts") or []}
    parents = {s["id"]: s.get("in") for s in flow["sections"]}
    order = {s: i for i, s in enumerate(STANDING)}
    out = {st["id"]: {"shapes": 0, "meant": 0, "n": {s: 0 for s in STANDING}, "concepts": {}}
           for st in flow.get("stages") or []}
    for n in flow["nodes"]:
        sid = stage_of(flow, n, parents)
        if sid is None:
            continue
        row = out[sid]
        row["shapes"] += 1
        cs = [by[c] for c in concepts_of(con, flow["id"], n)]
        if not cs:
            continue
        row["meant"] += 1
        best = min((c["now"] for c in cs), key=lambda s: order[s])
        row["n"][best] += 1
        for c in cs:
            row["concepts"][c["id"]] = row["concepts"].get(c["id"], 0) + 1
    for row in out.values():
        row["score"] = round(sum(WEIGHT[s] * k for s, k in row["n"].items()) / row["meant"], 2) if row["meant"] else None
    return out


# ------------------------------------------------------------------------------------------------------- summaries
# A board drawn without sections still has parts: a clump of shapes joined by arrows or packed together is one idea on
# the board. Left as is, a newcomer sees unlabeled clusters at overview zoom. A **region** is such a clump, found at
# build time (never stored), named from its own heading or its most-connected shape, and summarised by the concepts
# its shapes carry, so the chart reads as labelled parts and the left panel can list them.
def _top_section(n: dict, secs: dict[str, dict]) -> str | None:
    """The outermost drawn (non-group) section a shape sits in, or None when it is loose on the canvas."""
    cur, top, seen = n.get("in"), None, set()
    while cur and cur in secs and cur not in seen:
        seen.add(cur)
        if not secs[cur].get("group"):
            top = cur
        cur = secs[cur].get("in")
    return top


def _heading(rows: list[dict], degree: dict[str, int]) -> tuple[str, str | None]:
    """A region's name and the shape it comes from: a big text line if one stands out, else its hub shape."""
    def first_line(t: str) -> str:
        line = next((ln.strip() for ln in str(t).splitlines() if ln.strip()), "")
        line = re.sub(r"\s+", " ", line)
        return line if len(line) <= 48 else line[:46].rstrip(" ,.;:-") + "..."
    texts = [n for n in rows if n.get("s") == "TEXT" and _clean(n.get("t", ""))]
    if texts:
        size = lambda n: n["h"] / max(1, len(str(n.get("t", "")).splitlines()))
        big = max(texts, key=size)
        others = [size(n) for n in rows if n is not big and n.get("t")] or [0]
        if size(big) >= 1.4 * (sorted(others)[len(others) // 2]) and len(_clean(big["t"])) <= 80:
            return first_line(big["t"]), big["id"]
    named = [n for n in rows if _clean(n.get("t", "")) and n.get("s") != "STICKY"] or \
        [n for n in rows if _clean(n.get("t", ""))]
    if not named:
        return "", None
    hub = max(named, key=lambda n: (degree.get(n["id"], 0), n["w"] * n["h"], -n["y"], -n["x"]))
    return first_line(hub["t"]), hub["id"]


WORD = {"ELLIPSE": "circles", "SQUARE": "boxes", "ROUNDED_RECTANGLE": "boxes", "CHEVRON": "chevrons",
        "DIAMOND": "diamonds", "STICKY": "stickies", "TRIANGLE_UP": "triangles", "TRIANGLE_DOWN": "triangles",
        "STAR": "stars", "HEXAGON": "hexagons"}


def _drawn(rows: list[dict]) -> str:
    """A textless part described by what is drawn, short enough to label it: "Sketch: violet circles, chevrons"
    (the strongest colour of the commonest kind, pale fills only when nothing stronger is drawn)."""
    from collections import Counter
    kinds = [w for w, _ in Counter(WORD.get(n.get("s"), "shapes") for n in rows).most_common(2)]
    fills = Counter(n.get("fill") or "white" for n in rows if WORD.get(n.get("s"), "shapes") == kinds[0])
    strong = [f for f, _ in fills.most_common() if not f.startswith(("light", "white", "section"))]
    colour = strong[0] if strong else fills.most_common(1)[0][0]
    return f"Sketch: {colour} {kinds[0]}" + (f", {kinds[1]}" if len(kinds) > 1 else "")


def regions(flow: dict, con: dict, min_shapes: int = 4) -> list[dict]:
    """The unlabeled clumps of a chart: loose shapes (outside every drawn section) joined when an arrow links them or
    their boxes come within a gap of each other. Each region: id, name, the shape it is named from, its box, shape
    count, and per standing the shapes whose best concept stands there, plus its top concepts."""
    secs = {s["id"]: s for s in flow["sections"]}
    loose = [n for n in flow["nodes"] if not n.get("hidden") and _top_section(n, secs) is None]
    if len(loose) < min_shapes:
        return []
    idx = {n["id"]: i for i, n in enumerate(loose)}
    par = list(range(len(loose)))

    def find(i: int) -> int:
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    def join(i: int, j: int) -> None:
        a, b = find(i), find(j)
        if a != b:
            par[b] = a
    degree: dict[str, int] = {}
    for e in flow["edges"]:
        degree[e["a"]] = degree.get(e["a"], 0) + 1
        degree[e["b"]] = degree.get(e["b"], 0) + 1
        if e["a"] in idx and e["b"] in idx:
            join(idx[e["a"]], idx[e["b"]])
    sizes = sorted(min(n["w"], n["h"]) for n in loose)
    gap = max(24.0, 0.75 * sizes[len(sizes) // 2])
    order = sorted(range(len(loose)), key=lambda i: loose[i]["x"])
    for a_pos, i in enumerate(order):  # sweep by x: only shapes whose x ranges come within the gap can touch
        a = loose[i]
        for j in order[a_pos + 1:]:
            b = loose[j]
            if b["x"] > a["x"] + a["w"] + gap:
                break
            if b["y"] <= a["y"] + a["h"] + gap and a["y"] <= b["y"] + b["h"] + gap:
                join(i, j)
    groups: dict[int, list[dict]] = {}
    for i, n in enumerate(loose):
        groups.setdefault(find(i), []).append(n)
    by = {c["id"]: c for c in con.get("concepts") or []}
    rank = {s: k for k, s in enumerate(STANDING)}
    out = []
    for rows in groups.values():
        if len(rows) < min_shapes:
            continue
        name, src = _heading(rows, degree)
        counts = {s: 0 for s in STANDING}
        cons: dict[str, int] = {}
        for n in rows:
            cs = [by[c] for c in concepts_of(con, flow["id"], n)]
            if cs:
                counts[min((c["now"] for c in cs), key=lambda s: rank[s])] += 1
            for c in cs:
                cons[c["id"]] = cons.get(c["id"], 0) + 1
        top = sorted(cons, key=lambda c: -cons[c])[:4]
        if not name and top:
            name = by[top[0]]["name"]
        x0 = min(n["x"] for n in rows)
        y0 = min(n["y"] for n in rows)
        x1 = max(n["x"] + n["w"] for n in rows)
        y1 = max(n["y"] + n["h"] for n in rows)
        out.append({"_drawn": _drawn(rows), "name": name or f"{len(rows)} unnamed shapes", "from": src, "shapes": len(rows),
                    "box": [round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)],
                    "n": {s: k for s, k in counts.items() if k}, "concepts": top})
    if len(out) < 2 and len(loose) < 30:
        return []  # one small drawing: the chart itself is the region
    out.sort(key=lambda r: (round(r["box"][1] / 400), r["box"][0]))
    for p in flow.get("parts") or []:  # a person's name for a part wins: it names the smallest part holding its point
        px, py = p["at"]
        holds = [r for r in out if r["box"][0] <= px <= r["box"][0] + r["box"][2]
                 and r["box"][1] <= py <= r["box"][1] + r["box"][3] and not r.get("named")]
        if holds:
            r = min(holds, key=lambda r: r["box"][2] * r["box"][3])
            r["name"], r["from"], r["named"] = p["name"], None, True
            if p.get("note"):
                r["note"] = p["note"]
    for k, r in enumerate(out):
        r["id"] = f"r{k + 1}"
        if r["name"].endswith("unnamed shapes"):
            r["name"] = r.pop("_drawn")
        r.pop("_drawn", None)
    seen: dict[str, int] = {}
    for r in out:  # the same heading twice (a copied block): number the copies so the list tells them apart
        seen[r["name"]] = seen.get(r["name"], 0) + 1
        if seen[r["name"]] > 1:
            r["name"] = f"{r['name']} ({seen[r['name']]})"
    return out


def board_summary(flow: dict, con: dict) -> dict:
    """What a board plans and where the game stands on it, for a newcomer: its concepts by how many shapes carry them
    (with each concept's standing), and the whole chart's count per standing (a shape counts its best concept)."""
    by = {c["id"]: c for c in con.get("concepts") or []}
    rank = {s: k for k, s in enumerate(STANDING)}
    counts = {s: 0 for s in STANDING}
    cons: dict[str, int] = {}
    meant = 0
    for n in flow["nodes"]:
        cs = [by[c] for c in concepts_of(con, flow["id"], n)]
        if not cs:
            continue
        meant += 1
        counts[min((c["now"] for c in cs), key=lambda s: rank[s])] += 1
        for c in cs:
            cons[c["id"]] = cons.get(c["id"], 0) + 1
    score = round(sum(WEIGHT[s] * k for s, k in counts.items()) / meant, 2) if meant else None
    return {"meant": meant, "n": {s: k for s, k in counts.items() if k}, "score": score,
            "plans": [[c, cons[c]] for c in sorted(cons, key=lambda c: (-cons[c], c))]}


# ---------------------------------------------------------------------------------------------------------------- edits
def new_id(slug: str, ref: str | None = None) -> str:
    tail = re.sub(r"[^a-z0-9]", "", (ref or _dt.datetime.now().strftime("%m%d%H%M%S")).lower())[-6:]
    return f"fl-{slug}-{tail}"


def _str(v, n=MAX_TEXT) -> str:
    if not isinstance(v, str):
        raise FlowError("text must be a string")
    return v[:n]


def _clean_row(row: dict, keys: set[str], kind: str) -> dict:
    """Keep only known keys with values of the right type: rows come from a shared database and are untrusted."""
    if not isinstance(row, dict):
        raise FlowError(f"a {kind} must be an object")
    out = {}
    for k, v in row.items():
        if k not in keys:
            continue
        if k in ("x", "y", "w", "h"):
            if not _num(v):
                raise FlowError(f"{kind} {k} must be a number")
            out[k] = round(float(v), 1)
        elif k in ("id", "in", "a", "b"):
            if v is None and k == "in":
                out[k] = None
                continue
            if not isinstance(v, str) or not ID.fullmatch(v):
                raise FlowError(f"{kind} {k} {v!r} is not an id")
            out[k] = v
        elif k == "fill":
            if v is not None and v not in PALETTE:
                raise FlowError(f"{kind} fill {v!r} is not in the palette")
            out[k] = v
        elif k == "s":
            if v not in SHAPES:
                raise FlowError(f"unknown shape {v!r}")
            out[k] = v
        elif k == "cap":
            if v not in CAPS:
                raise FlowError(f"cap must be one of {CAPS}")
            out[k] = v
        elif k in ("hidden", "group"):
            out[k] = bool(v)
        else:
            out[k] = _str(v, 200 if k in ("name", "by") else MAX_TEXT)
    return out


def apply_ops(flow: dict, ops: list) -> dict:
    """Return a copy of the chart with the ops applied. Raises FlowError on the first op that does not fit.

    ops: {op: add, node: {...}} | {op: set, id, ...fields} | {op: del, id} | {op: edge, edge: {...}} |
         {op: unedge, id} | {op: section, section: {...}} | {op: setsec, id, ...} | {op: delsec, id} |
         {op: meta, name}"""
    if not isinstance(ops, list) or len(ops) > MAX_OPS:
        raise FlowError(f"ops must be a list of at most {MAX_OPS}")
    f = copy.deepcopy(flow)
    for i, op in enumerate(ops):
        if not isinstance(op, dict):
            raise FlowError(f"op {i} is not an object")
        kind = op.get("op")
        nodes = {n["id"]: n for n in f["nodes"]}
        secs = {s["id"]: s for s in f["sections"]}
        edges = {e["id"]: e for e in f["edges"]}
        taken = set(nodes) | set(secs) | set(edges)
        try:
            if kind == "add":
                n = _clean_row(op.get("node"), NODE_KEYS, "shape")
                if n.get("id") in taken:
                    raise FlowError(f"id {n.get('id')} is taken")
                n.setdefault("s", "SQUARE")
                n.setdefault("t", "")
                f["nodes"].append(n)
            elif kind == "set":
                tgt = nodes.get(op.get("id"))
                if not tgt:
                    raise FlowError(f"no shape {op.get('id')}")
                tgt.update(_clean_row({k: v for k, v in op.items() if k not in ("op", "id")}, NODE_KEYS - {"id"},
                                      "shape"))
                for k in [k for k, v in tgt.items() if v is None]:
                    del tgt[k]
            elif kind == "del":
                if op.get("id") not in nodes:
                    raise FlowError(f"no shape {op.get('id')}")
                f["nodes"] = [n for n in f["nodes"] if n["id"] != op["id"]]
                f["edges"] = [e for e in f["edges"] if op["id"] not in (e["a"], e["b"])]
            elif kind == "edge":
                e = _clean_row(op.get("edge"), EDGE_KEYS, "connector")
                ends = set(nodes) | set(secs)
                if e.get("id") in taken or e.get("a") not in ends or e.get("b") not in ends:
                    raise FlowError(f"connector {e.get('id')} needs a free id and two shapes")
                f["edges"].append(e)
            elif kind == "unedge":
                if op.get("id") not in edges:
                    raise FlowError(f"no connector {op.get('id')}")
                f["edges"] = [e for e in f["edges"] if e["id"] != op["id"]]
            elif kind == "section":
                s = _clean_row(op.get("section"), SEC_KEYS, "section")
                if s.get("id") in taken:
                    raise FlowError(f"id {s.get('id')} is taken")
                s.setdefault("name", "Section")
                f["sections"].append(s)
            elif kind == "setsec":
                tgt = secs.get(op.get("id"))
                if not tgt:
                    raise FlowError(f"no section {op.get('id')}")
                tgt.update(_clean_row({k: v for k, v in op.items() if k not in ("op", "id")}, SEC_KEYS - {"id"},
                                      "section"))
                for k in [k for k, v in tgt.items() if v is None]:
                    del tgt[k]
            elif kind == "delsec":
                s = secs.get(op.get("id"))
                if not s:
                    raise FlowError(f"no section {op.get('id')}")
                f["sections"] = [x for x in f["sections"] if x["id"] != s["id"]]
                f["edges"] = [e for e in f["edges"] if s["id"] not in (e["a"], e["b"])]
                for row in f["nodes"] + f["sections"]:  # what it held moves to its parent
                    if row.get("in") == s["id"]:
                        if s.get("in"):
                            row["in"] = s["in"]
                        else:
                            row.pop("in", None)
            elif kind == "meta":
                f["name"] = _str(op.get("name", f["name"]), 200).strip() or f["name"]
            else:
                raise FlowError(f"unknown op {kind!r}")
        except FlowError as e:
            raise FlowError(f"op {i} ({kind}): {e}") from None
    return f


def blank(slug: str, name: str, by: str) -> dict:
    return {"schema": 1, "id": slug, "name": name, "section": "planning",
            "origin": {"tool": "atlas", "by": by, "made": _dt.date.today().isoformat()},
            "sections": [], "nodes": [], "edges": []}


def propose(slug: str, ops: list, by: str, name: str = "", note: str = "", ref: str | None = None,
            new: str = "", std: dict | None = None, root: Path = FLOWS) -> tuple[Path, dict]:
    """File a change to a chart on the Proposed layer (anyone whose role allows `flow`). `new` names a chart that does
    not exist yet (a new flow chart). The ops are checked against the chart now, so a change that cannot apply is
    refused here, not when it is planned."""
    if not SLUG.fullmatch(slug or ""):
        raise FlowError(f"{slug!r} is not a chart slug")
    exists = path_of(slug, root).exists()
    if not exists and not new:
        raise FlowError(f"no chart {slug}; a new chart needs a name")
    base = load(path_of(slug, root)) if exists else blank(slug, new, by)
    after = apply_ops(base, ops)
    if errs := check(after, slug):
        raise FlowError("the change would break the chart: " + "; ".join(errs[:3]))
    std = clean_std(std or {}, load_concepts(root))
    cid = new_id(slug, ref)
    ch = {"id": cid, "flow": slug, "stage": "proposed", "by": by, "at": _dt.datetime.now(_dt.timezone.utc)
          .isoformat(timespec="seconds"), "name": (name or f"{len(ops)} edits to {base['name']}")[:120],
          "note": note[:2000], "ops": ops, **({"std": std} if std else {}), **({"new": new[:200]} if not exists else {}), **({"ref": ref} if ref else {})}
    p = root / "changes" / f"{cid}.json"
    return p, ch


def find_change(cid: str, root: Path = FLOWS) -> tuple[Path, dict]:
    p = root / "changes" / f"{cid}.json"
    if not p.exists():
        raise FlowError(f"no flow chart change {cid}")
    return p, json.loads(p.read_text(encoding="utf-8"))


def move(verb: str, cid: str, by: str, note: str | None = None, root: Path = FLOWS) -> tuple[list[tuple[Path, str]], str]:
    """plan (or develop: a chart is planning, so enacting it is planning it) writes the change into the chart;
    drop drops it. Returns the files to write and a one-line summary."""
    p, ch = find_change(cid, root)
    if ch.get("stage") != "proposed":
        raise FlowError(f"{cid} is already {ch.get('stage')}")
    when = _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")
    if verb == "drop":
        ch.update(stage="dropped", dropped={"by": by, "at": when, **({"note": note} if note else {})})
        return [(p, json.dumps(ch, ensure_ascii=False, indent=1) + "\n")], f"dropped {cid}"
    if verb not in ("plan", "develop"):
        raise FlowError(f"a flow chart change can be planned or dropped, not {verb}")
    if by.lower() == "claude":
        raise FlowError("planning a flow chart change is a person's decision")
    slug = ch["flow"]
    fp = path_of(slug, root)
    base = load(fp) if fp.exists() else blank(slug, ch.get("new") or slug, ch.get("by", by))
    after = apply_ops(base, ch["ops"])
    if errs := check(after, slug):
        raise FlowError("the change no longer fits the chart: " + "; ".join(errs[:3]))
    ch.update(stage="planned", planned={"by": by, "at": when, **({"note": note} if note else {})})
    writes = [(fp, dump(after))] if ch["ops"] or not fp.exists() else []
    if ch.get("std"):
        cp = root / "concepts.yaml"
        writes.append((cp, set_standing(cp.read_text(encoding="utf-8"), ch["std"], by)))
    writes.append((p, json.dumps(ch, ensure_ascii=False, indent=1) + "\n"))
    return writes, f"planned {cid}: {len(ch['ops'])} edits written into flows/{slug}.yaml" + (
        f", {len(ch['std'])} standings into concepts.yaml" if ch.get("std") else "")


def clean_std(std: dict, con: dict) -> dict:
    """Standing edits {concept id: {now, game?}} from the page: only concepts that exist and known standings."""
    ids = {c["id"] for c in con.get("concepts") or []}
    out = {}
    for k, v in (std or {}).items() if isinstance(std, dict) else []:
        if k not in ids or not isinstance(v, dict) or v.get("now") not in STANDING:
            raise FlowError(f"standing edit {k!r} names no concept or no known standing")
        out[k] = {"now": v["now"], **({"game": str(v["game"])[:1000]} if v.get("game") else {})}
    return out


def set_standing(text: str, std: dict, by: str) -> str:
    """Rewrite `now:` and `game:` of the named concepts in concepts.yaml, keeping every comment and line around them,
    and move `checked:` to today."""
    lines = text.split("\n")
    for cid, v in std.items():
        try:
            start = lines.index(f"- id: {cid}")
        except ValueError:
            raise FlowError(f"concepts.yaml has no concept {cid}") from None
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(("- ", "#")) or
                    (lines[i] and not lines[i].startswith(" "))), len(lines))
        block = lines[start:end]
        game = v.get("game")
        for i, ln in enumerate(block):
            if ln.startswith("  now: "):
                block[i] = f"  now: {v['now']}"
            elif ln.startswith("  game: ") and game:
                block[i] = "  game: " + json.dumps(f"{game} ({by}, {_dt.date.today().isoformat()})", ensure_ascii=False)
                game = None
        if game:
            block.insert(next(i for i, ln in enumerate(block) if ln.startswith("  now: ")) + 1,
                         "  game: " + json.dumps(f"{game} ({by}, {_dt.date.today().isoformat()})", ensure_ascii=False))
        lines[start:end] = block
    out = "\n".join(lines)
    return re.sub(r'(?m)^checked: .*$', f'checked: "{_dt.date.today().isoformat()}"', out, count=1)


def changes(root: Path = FLOWS) -> list[dict]:
    d = root / "changes"
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(d.glob("*.json"))] if d.is_dir() else []


# ---------------------------------------------------------------------------------------------------------------- page
def page_data(root: Path = FLOWS, model: dict | None = None) -> dict[str, dict]:
    """What flows.html reads: views/flows/index.json (charts, concepts, standing) and views/flows/<slug>.json."""
    flows, con = load_all(root), load_concepts(root)
    loops = {n["id"]: n.get("name", n["id"]) for n in (model or {}).get("nodes", [])}
    drivers = {d["id"]: d.get("name", d["id"]) for d in (model or {}).get("drivers", [])}
    concepts = []
    for c in con.get("concepts") or []:
        concepts.append({k: c[k] for k in ("id", "name", "match", "is", "about", "drivers", "now", "game", "insight",
                                           "answers", "flows", "skip") if c.get(k)})
    out = {"index": {"checked": con.get("checked", ""), "concepts": concepts, "loops": loops, "drivers": drivers,
                     "standing": list(STANDING), "palette": list(PALETTE),
                     "changes": [{k: ch.get(k) for k in ("id", "flow", "stage", "by", "at", "name", "note", "ops", "std",
                                                         "new")} for ch in changes(root) if ch.get("stage") == "proposed"],
                     "done": [ch["id"] for ch in changes(root) if ch.get("stage") != "proposed"],
                     "flows": []}}
    for slug, fl in flows.items():
        meaning = {}
        for n in fl["nodes"]:
            cs = concepts_of(con, slug, n)
            if cs:
                meaning[n["id"]] = cs
        st = standing(fl, con)
        parts = regions(fl, con)
        out["index"]["flows"].append({"summary": board_summary(fl, con), "parts": len(parts), "id": slug, "name": fl["name"], "origin": fl.get("origin", {}),
                                      "status": fl.get("status", {}), "shapes": len(fl["nodes"]),
                                      "arrows": len(fl["edges"]), "sections": len(fl["sections"]),
                                      "stages": [{**{k: s.get(k) for k in ("id", "name", "when", "order", "note")},
                                                  **st.get(s["id"], {})} for s in fl.get("stages") or []]})
        out[slug] = {**{k: fl[k] for k in TOP_KEYS if k in fl}, "sections": fl["sections"], "nodes": fl["nodes"],
                     "edges": fl["edges"], "meaning": meaning, "regions": parts}
    return out


def write_page(folder: Path, root: Path = FLOWS, model: dict | None = None) -> int:
    d = folder / "flows"
    d.mkdir(parents=True, exist_ok=True)
    data = page_data(root, model)
    for k, v in data.items():
        (d / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return len(data)


# ---------------------------------------------------------------------------------------------------------------- cli
def _model():
    sys.path.insert(0, str(HERE.parent))
    try:
        import loop_atlas  # noqa: PLC0415
        return loop_atlas.assemble()
    except Exception:  # noqa: BLE001
        return None


def check_all(root: Path = FLOWS, model: dict | None = None) -> list[str]:
    flows = load_all(root)
    bad = [e for s, f in flows.items() for e in check(f, s)]
    m = model if model is not None else _model()
    loop_ids = {n["id"] for n in m["nodes"]} if m else None
    driver_ids = {d["id"] for d in m["drivers"]} if m else None
    bad += check_concepts(load_concepts(root), flows, loop_ids, driver_ids)
    for ch in changes(root):
        if ch.get("stage") not in ("proposed", "planned", "dropped"):
            bad.append(f"changes/{ch.get('id')}: unknown stage {ch.get('stage')}")
    return bad


def self_test() -> int:
    ok = True

    def expect(cond, what):
        nonlocal ok
        print(("  ok   " if cond else "  FAIL ") + what)
        ok &= bool(cond)

    f = blank("t", "T", "me")
    f = apply_ops(f, [{"op": "section", "section": {"id": "s1", "name": "S", "x": 0, "y": 0, "w": 100, "h": 100}},
                      {"op": "add", "node": {"id": "n1", "s": "ELLIPSE", "t": "Daily challenge", "x": 1, "y": 1,
                                             "w": 10, "h": 10, "in": "s1", "fill": "light-green"}},
                      {"op": "add", "node": {"id": "n2", "t": "XP track", "x": 50, "y": 1, "w": 10, "h": 10}},
                      {"op": "edge", "edge": {"id": "e1", "a": "n1", "b": "n2"}}])
    expect(not check(f, "t"), "ops build a valid chart")
    expect(load_round_trip(f) == {k: f[k] for k in ("sections", "nodes", "edges")}, "dump and load round-trip")
    g = apply_ops(f, [{"op": "del", "id": "n2"}])
    expect(not g["edges"], "deleting a shape deletes its connectors")
    g = apply_ops(f, [{"op": "delsec", "id": "s1"}])
    expect("in" not in g["nodes"][0], "deleting a section frees what it held")
    for bad_op, what in (({"op": "add", "node": {"id": "n1", "x": 0, "y": 0, "w": 1, "h": 1}}, "a taken id"),
                         ({"op": "set", "id": "n1", "fill": "neon"}, "a colour outside the palette"),
                         ({"op": "edge", "edge": {"id": "e2", "a": "n1", "b": "ghost"}}, "a connector to nothing"),
                         ({"op": "add", "node": {"id": "<script>", "x": 0, "y": 0, "w": 1, "h": 1}}, "a bad id"),
                         ({"op": "set", "id": "n1", "x": float("nan")}, "a number that is not finite"),
                         ({"op": "rm -rf"}, "an unknown op")):
        try:
            apply_ops(f, [bad_op])
            expect(False, f"refuses {what}")
        except FlowError:
            expect(True, f"refuses {what}")
    con = {"concepts": [{"id": "daily", "name": "D", "match": "daily", "is": "x", "now": "part"},
                        {"id": "xp", "name": "X", "match": r"\bxp\b", "is": "x", "now": "dropped"}]}
    f["stages"] = [{"id": "a", "name": "A", "sections": ["s1"]}, {"id": "b", "name": "B", "boxes": [[40, 0, 70, 20]]}]
    st = standing(f, con)
    expect(st["a"]["n"]["part"] == 1 and st["b"]["n"]["dropped"] == 1, "stages count each shape's standing")
    expect(st["a"]["score"] == 0.5 and st["b"]["score"] == 0.0, "stage score weighs the standings")
    import tempfile  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "changes").mkdir()
        path_of("t", root).write_text(dump(f), encoding="utf-8")
        p, ch = propose("t", [{"op": "set", "id": "n1", "t": "Weekly challenge"}], "Dana", ref="Rq12345", root=root)
        p.write_text(json.dumps(ch), encoding="utf-8")
        expect(ch["id"] == "fl-t-q12345", "a change id is fl-<chart>-<last 6 of the request id>")
        try:
            move("plan", ch["id"], "Claude", root=root)
            expect(False, "refuses Claude planning a change")
        except FlowError:
            expect(True, "refuses Claude planning a change")
        writes, msg = move("plan", ch["id"], "Garrett", root=root)
        for wp, text in writes:
            wp.write_text(text, encoding="utf-8")
        expect(load(path_of("t", root))["nodes"][0]["t"] == "Weekly challenge", "planning writes the change into the chart")
        try:
            move("drop", ch["id"], "Garrett", root=root)
            expect(False, "refuses moving a planned change again")
        except FlowError:
            expect(True, "refuses moving a planned change again")
        (root / "concepts.yaml").write_text('checked: "2020-01-01"\nconcepts:\n- id: daily\n  name: D\n  match: daily\n'
                                            '  is: x\n  now: part\n  game: "old"\n# end\n', encoding="utf-8")
        p3, ch3 = propose("t", [], "Dana", std={"daily": {"now": "built", "game": "Daily challenge ships"}}, ref="Rq3",
                          root=root)
        p3.write_text(json.dumps(ch3), encoding="utf-8")
        writes, _ = move("plan", ch3["id"], "Garrett", root=root)
        for wp, text in writes:
            wp.write_text(text, encoding="utf-8")
        c3 = (root / "concepts.yaml").read_text(encoding="utf-8")
        expect("  now: built" in c3 and "Daily challenge ships (Garrett" in c3 and "# end" in c3 and "2020" not in c3,
               "planning a standing edit rewrites that concept in concepts.yaml and keeps the comments")
        try:
            propose("t", [], "Dana", std={"ghost": {"now": "built"}}, root=root)
            expect(False, "refuses a standing edit on a concept that does not exist")
        except FlowError:
            expect(True, "refuses a standing edit on a concept that does not exist")
        p2, ch2 = propose("brand-new", [{"op": "add", "node": {"id": "n1", "t": "Start", "x": 0, "y": 0, "w": 9,
                                                                "h": 9}}], "Dana", new="A new chart", ref="Rq9", root=root)
        p2.write_text(json.dumps(ch2), encoding="utf-8")
        writes, _ = move("plan", ch2["id"], "Garrett", root=root)
        for wp, text in writes:
            wp.write_text(text, encoding="utf-8")
        expect(load(path_of("brand-new", root))["name"] == "A new chart", "a planned new chart becomes a file")
    sq = lambda i, x, y, t="", **k: {"id": i, "s": "ELLIPSE", "t": t, "x": x, "y": y, "w": 50, "h": 50, **k}
    rf = {"id": "rg", "sections": [], "edges": [{"id": "e1", "a": "a1", "b": "a2"}],
          "nodes": [sq("a1", 0, 0, "Hub daily"), sq("a2", 400, 0, "leaf"), sq("a3", 60, 0), sq("a4", 0, 60),
                    sq("b1", 5000, 0, fill="violet"), sq("b2", 5060, 0, fill="violet"), sq("b3", 5000, 60),
                    sq("b4", 5060, 60, fill="violet")] + [sq(f"c{i}", 9000 + 60 * i, 0) for i in range(30)],
          "parts": [{"at": [9100, 10], "name": "Named by hand"}]}
    rs = regions(rf, {"concepts": [{"id": "daily", "name": "D", "match": "daily", "is": "x", "now": "part"}]})
    expect([r["shapes"] for r in rs] == [4, 4, 30], "regions join shapes by arrows and by nearness, apart from far ones")
    expect(rs[0]["name"] == "Hub daily" and rs[0]["n"] == {"part": 1}, "a region is named by its hub and counts standings")
    expect(rs[1]["name"] == "Sketch: violet circles", "a textless region is described by what is drawn")
    expect(rs[2]["name"] == "Named by hand" and rs[2].get("named"), "a part in the chart file names its region")
    expect(not check({**rf, "schema": 1, "id": "rg", "name": "R", "section": "planning", "parts": [{"at": [1]}]}, "rg")
           == [], "a part without a point and a name is refused")
    return 0 if ok else 1


def load_round_trip(f: dict) -> dict:
    import tempfile  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "x.yaml"
        p.write_text(dump(f), encoding="utf-8")
        g = load(p)
    return {k: g[k] for k in ("sections", "nodes", "edges")}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("list")
    sub.add_parser("self-test")
    s = sub.add_parser("show")
    s.add_argument("slug")
    a = sub.add_parser("apply", help="apply ops from a JSON file straight into a chart (a person's edit by hand)")
    a.add_argument("slug")
    a.add_argument("ops", type=Path)
    a.add_argument("--by", required=True)
    pg = sub.add_parser("page")
    pg.add_argument("folder", type=Path)
    args = ap.parse_args(argv)
    if args.cmd == "self-test":
        return self_test()
    if args.cmd == "check":
        bad = check_all()
        for b in bad:
            print("  " + b)
        print(f"flows: {len(slugs())} charts, {'OK' if not bad else f'{len(bad)} problems'}")
        return 1 if bad else 0
    if args.cmd == "list":
        for slug, f in load_all().items():
            o = f.get("origin", {})
            print(f"{slug:28} {len(f['nodes']):5} shapes {len(f['edges']):4} arrows  {f['name']}"
                  f"  ({o.get('tool', '')} {'..'.join(o.get('authored') or [])})")
        return 0
    if args.cmd == "show":
        f, con = load(path_of(args.slug)), load_concepts()
        print(f"{f['name']}: {len(f['sections'])} sections, {len(f['nodes'])} shapes, {len(f['edges'])} arrows")
        for sid, row in standing(f, con).items():
            print(f"  {sid:16} {row['shapes']:4} shapes, {row['meant']:4} with a concept, score {row['score']}, {row['n']}")
        counts: dict[str, int] = {}
        for n in f["nodes"]:
            for c in concepts_of(con, args.slug, n):
                counts[c] = counts.get(c, 0) + 1
        print("  concepts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])))
        return 0
    if args.cmd == "apply":
        p = path_of(args.slug)
        after = apply_ops(load(p), json.loads(args.ops.read_text(encoding="utf-8")))
        if errs := check(after, args.slug):
            print("\n".join(errs))
            return 1
        p.write_text(dump(after), encoding="utf-8")
        print(f"wrote {p}")
        return 0
    if args.cmd == "page":
        print(f"wrote {write_page(args.folder, model=_model())} files into {args.folder / 'flows'}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
