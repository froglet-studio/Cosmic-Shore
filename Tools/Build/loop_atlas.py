#!/usr/bin/env python3
"""The Loop Atlas model: YAML files in the repo are the source of truth, the map is built from them.

The model lives in Docs/LoopAtlas/model/ as small YAML files a designer can edit by hand. This tool assembles them
into one model (Docs/LoopAtlas/model.json, committed so other tools can read it without YAML), validates it against
Docs/LoopAtlas/schema.json and the cross-reference checks below, and writes the Loop Atlas page (the claude.ai
artifact) from Docs/LoopAtlas/page/atlas.template.html with the model put where the template says.

  python3 Tools/Build/loop_atlas.py build              # validate, write model.json
  python3 Tools/Build/loop_atlas.py build --html OUT   # ...and write the page to OUT, ready to publish
  python3 Tools/Build/loop_atlas.py --check            # validate, fail if model.json is stale (CI runs this)
  python3 Tools/Build/loop_atlas.py report             # drift report: source docs that do not exist, and the rest
  python3 Tools/Build/loop_atlas.py import PAGE.html   # one-off: split a published page's model into YAML
  python3 Tools/Build/loop_atlas.py self-test          # the checks refuse what they must (negative controls)
  python3 Tools/Build/loop_atlas.py propose-rework Sparrow --changes '{"Mass": {"ability": "Bastion"}}' --by Claude
                                                       # brainstorm a vessel rework (an ability-matrix edit); then
                                                       # plan / develop / start / done / drop rw-<id> like a loop

Needs PyYAML and jsonschema (pip install pyyaml jsonschema). Docs/LoopAtlas/README.md explains the files and fields.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("loop_atlas.py needs PyYAML: pip install pyyaml jsonschema")
try:
    import jsonschema
except ImportError:  # pragma: no cover
    sys.exit("loop_atlas.py needs jsonschema: pip install pyyaml jsonschema")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vessel_rework  # noqa: E402  (vessel reworks: Tools/Build/vessel_rework.py)

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "Docs" / "LoopAtlas"
MODEL_DIR = ROOT / "model"
SCHEMA = ROOT / "schema.json"
MODEL_JSON = ROOT / "model.json"
GENES_MD = ROOT / "GENES.md"
GENOMES = ["Time", "Charge", "Mass", "Space"]
ACTIVATION = "arc.activation"
TEMPLATE = ROOT / "page" / "atlas.template.html"

# Where each top-level key of the model lives. Nodes come from loops/*.yaml (in file-name order), the fleet from
# fleet/*.yaml (in fleetOrder). Everything else is a key of one of these files.
FILES = {
    "meta.yaml": ["schema", "updated", "defaultVessel", "artifact", "fleetOrder"],
    "vocabulary.yaml": ["layers", "tiers", "drivers", "handoffs"],
    "kit.yaml": ["roles", "roleHoles", "kit", "pulse", "verbHole", "archetypes", "elementDrivers"],
    "proposals.yaml": ["proposals"],
    "edges.yaml": ["edges"],
    "items.yaml": ["areas", "items"],
    "genes.yaml": ["genes", "senses", "sights"],
}
# The order of the assembled model's keys (the order the page was first published with).
KEY_ORDER = ["schema", "updated", "layers", "tiers", "drivers", "handoffs", "nodes", "edges", "roles", "roleHoles",
             "kit", "pulse", "verbHole", "archetypes", "elementDrivers", "proposals", "fleet", "fleetOrder",
             "defaultVessel", "artifact", "areas", "items", "genes", "senses", "sights"]
# The loops/ files an import writes: each top-level subtree of the era goes in one file.
LOOP_FILES = [
    ("00-long-game.yaml", ["era"]),
    ("01-sitting.yaml", ["sitting", "breath"]),
    ("02-toybox.yaml", ["toybox"]),
    ("03-arcade.yaml", ["arcade"]),
    ("04-arena.yaml", ["arena"]),
    ("05-voyages.yaml", ["voyages"]),
    ("06-arcs.yaml", ["arc."]),
    ("07-era.yaml", ["era."]),
    ("08-systems.yaml", ["sys."]),
]
MODEL_MARK = "/*@loop-atlas-model*/null"
PAGE_PATTERN = re.compile(r"var M = ")


class AtlasError(Exception):
    pass


# ----------------------------------------------------------------------------------------------- reading and writing

def _load_yaml(path: Path):
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


class _Dumper(yaml.SafeDumper):
    """Short lists of plain values (timescales, drivers, touches) on one line; everything else in block style."""


def _represent_list(dumper, data):
    flow = len(data) <= 8 and all(isinstance(x, (int, float, str)) and len(str(x)) <= 24 for x in data)
    return dumper.represent_sequence("tag:yaml.org,2002:seq", data, flow_style=flow)


_Dumper.add_representer(list, _represent_list)


def _dump_yaml(data, header: str) -> str:
    body = yaml.dump(data, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=118, default_flow_style=False)
    return header + body


def assemble(model_dir: Path = MODEL_DIR) -> dict:
    """Read the YAML files and return the model, keys in KEY_ORDER. Raises AtlasError on a structural problem."""
    parts: dict = {}
    for name, keys in FILES.items():
        path = model_dir / name
        if not path.exists():
            raise AtlasError(f"missing {path.relative_to(REPO) if path.is_relative_to(REPO) else path}")
        data = _load_yaml(path) or {}
        extra = set(data) - set(keys)
        if extra:
            raise AtlasError(f"{name}: keys {sorted(extra)} belong in another file (this one holds {keys})")
        for k in keys:
            if k not in data:
                raise AtlasError(f"{name}: missing key '{k}'")
            parts[k] = data[k]

    nodes = []
    loop_files = sorted((model_dir / "loops").glob("*.yaml"))
    if not loop_files:
        raise AtlasError("no loops/*.yaml files")
    for path in loop_files:
        data = _load_yaml(path) or []
        if not isinstance(data, list):
            raise AtlasError(f"loops/{path.name}: must be a list of loops")
        nodes.extend(data)
    parts["nodes"] = nodes

    fleet = {}
    vessel_files = {p.stem: p for p in (model_dir / "fleet").glob("*.yaml")}
    order = parts["fleetOrder"]
    missing = [v for v in order if v not in vessel_files]
    unlisted = sorted(set(vessel_files) - set(order))
    if missing:
        raise AtlasError(f"fleetOrder names vessels with no fleet/<name>.yaml: {missing}")
    if unlisted:
        raise AtlasError(f"fleet/ has vessels missing from meta.yaml fleetOrder: {unlisted}")
    for v in order:
        fleet[v] = _load_yaml(vessel_files[v])
    parts["fleet"] = fleet

    return {k: parts[k] for k in KEY_ORDER}


def dump_model(model: dict) -> str:
    """The model as the page carries it: compact JSON, no ASCII escaping."""
    return json.dumps(model, ensure_ascii=False, separators=(",", ":"))


def model_json_text(model: dict) -> str:
    return json.dumps(model, ensure_ascii=False, indent=1) + "\n"


# ------------------------------------------------------------------------------------------------------------ checks

def validate(model: dict) -> list[str]:
    """Every problem with the model, as one line each. An empty list means the model is whole."""
    errors: list[str] = []
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    for e in sorted(validator.iter_errors(model), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in e.absolute_path) or "(root)"
        errors.append(f"schema: {where}: {e.message}")
    if errors:  # the cross-reference checks assume the shapes are right
        return errors

    def dupes(items, what):
        seen = set()
        for i in items:
            if i in seen:
                errors.append(f"{what} '{i}' is defined twice")
            seen.add(i)
        return seen

    tiers = {t["id"]: t for t in model["tiers"]}
    dupes([t["id"] for t in model["tiers"]], "tier")
    drivers = dupes([d["id"] for d in model["drivers"]], "driver")
    handoffs = dupes([h["id"] for h in model["handoffs"]], "handoff")
    letters = dupes([l["letter"] for l in model["layers"]], "layer letter")
    node_ids = dupes([n["id"] for n in model["nodes"]], "loop")
    dupes([p["id"] for p in model["proposals"]], "proposal")
    nodes = {n["id"]: n for n in model["nodes"]}

    def check_layers(value, where):
        bad = set(value) - letters
        if bad:
            errors.append(f"{where}: layer letters {sorted(bad)} are not in vocabulary.yaml layers")

    def check_drivers(ds, where):
        for d in ds:
            if d not in drivers:
                errors.append(f"{where}: driver '{d}' is not in vocabulary.yaml drivers")

    def check_holes(holes, where):
        for i, h in enumerate(holes or []):
            check_layers(h["on"], f"{where} hole {i}")

    roots = []
    for n in model["nodes"]:
        where = f"loop '{n['id']}'"
        if n["tier"] not in tiers:
            errors.append(f"{where}: tier {n['tier']} is not in vocabulary.yaml tiers")
        lo, hi = n["t"]
        if lo > hi:
            errors.append(f"{where}: timescale {n['t']} runs backwards")
        check_drivers(n["drivers"], where)
        check_holes(n.get("holes"), where)
        if not n["phases"] and n["kind"] != "fleet":
            errors.append(f"{where}: a {n['kind']} needs at least one phase")
        if "in" in n:
            check_layers(n["in"], where)
        parent = n.get("parent")
        if parent is None:
            roots.append(n["id"])
            continue
        if parent not in nodes:
            errors.append(f"{where}: parent '{parent}' is not a loop")
            continue
        p = nodes[parent]
        if "at" in n and n["at"] >= len(p["phases"]):
            errors.append(f"{where}: at={n['at']} but parent '{parent}' has {len(p['phases'])} phases")
        if n["tier"] > p["tier"]:
            errors.append(f"{where}: tier {n['tier']} sits above its parent '{parent}' (tier {p['tier']})")

    if len(roots) != 1:
        errors.append(f"the model needs exactly one root loop (no parent); found {roots}")
    else:
        # every loop reachable from the root, and no cycles in the parent chain
        for n in model["nodes"]:
            seen, cur = set(), n
            while cur.get("parent") is not None and cur["parent"] in nodes:
                if cur["id"] in seen:
                    errors.append(f"loop '{n['id']}': its parent chain loops back on itself")
                    break
                seen.add(cur["id"])
                cur = nodes[cur["parent"]]
            else:
                if cur["id"] != roots[0] and cur.get("parent") is None:
                    errors.append(f"loop '{n['id']}' is not reachable from the root '{roots[0]}'")

    for i, e in enumerate(model["edges"]):
        where = f"edge {i} ({e['from']} -> {e['to']})"
        for end in ("from", "to"):
            if e[end] not in node_ids:
                errors.append(f"{where}: '{e[end]}' is not a loop")
        if "handoff" in e and e["handoff"] not in handoffs:
            errors.append(f"{where}: handoff '{e['handoff']}' is not in vocabulary.yaml handoffs")
        if "in" in e:
            check_layers(e["in"], where)

    for p in model["proposals"]:
        for t in p["touches"]:
            if t not in node_ids:
                errors.append(f"proposal {p['id']}: touches '{t}', which is not a loop")

    for key, role in list(model["roles"].items()) + [("pulse", model["pulse"])]:
        check_drivers(role["drivers"], f"role '{key}'")
        check_holes(role.get("holes"), f"role '{key}'")
    check_holes(model["roleHoles"], "roleHoles")
    check_holes(model["kit"].get("holes"), "kit")
    check_layers(model["verbHole"]["on"], "verbHole")
    for el, ds in model["elementDrivers"].items():
        check_drivers(ds, f"elementDrivers '{el}'")

    areas = dupes([a["id"] for a in model["areas"]], "area")
    for it in model["items"]:
        where = f"item '{it['id']}'"
        if it["id"] in node_ids:
            errors.append(f"{where}: a loop already has this id")
        if it["area"] not in areas:
            errors.append(f"{where}: area '{it['area']}' is not in items.yaml areas")
        for lp in it.get("loops", []):
            if lp not in node_ids:
                errors.append(f"{where}: serves '{lp}', which is not a loop")
        if "in" in it:
            check_layers(it["in"], where)
        check_holes(it.get("holes"), where)
    dupes([it["id"] for it in model["items"]], "item")

    if model["defaultVessel"] not in model["fleet"]:
        errors.append(f"defaultVessel '{model['defaultVessel']}' is not in the fleet")
    archetypes = set(model["archetypes"])

    senses = dupes([s["id"] for s in model["senses"]], "sense")
    sights = dupes([s["id"] for s in model["sights"]], "sight")

    def check_gene(g, where, vessel):
        where = f"{where} gene"
        for c in g["cue"]:
            if c not in senses:
                errors.append(f"{where}: cue '{c}' is not in genes.yaml senses")
        if "sight" in g and g["sight"] not in sights:
            errors.append(f"{where}: sight '{g['sight']}' is not a callsign in genes.yaml sights")
        if "in" in g:
            check_layers(g["in"], where)
        names = [d[0] for d in g["dials"]]
        for d in g["dials"]:
            if d[2] >= d[3]:
                errors.append(f"{where}: dial '{d[0]}' range [{d[2]}, {d[3]}] is empty or backwards")
        for nm in sorted({x for x in names if names.count(x) > 1}):
            errors.append(f"{where}: dial '{nm}' named twice")
        if g["genome"] not in vessel["verbs"] and vessel["verbs"]:
            errors.append(f"{where}: genome '{g['genome']}' but the vessel has no {g['genome']} verb")

    def check_combo(c, where, vessel=None):
        check_drivers(c["drivers"], where)
        if "in" in c:
            check_layers(c["in"], where)
        if "gene" in c and vessel is not None:
            check_gene(c["gene"], where, vessel)
        for j, s in enumerate(c.get("sub", [])):
            if "at" in s and s["at"] >= len(c["chain"]):
                errors.append(f"{where} sub {j}: at={s['at']} but the combo has {len(c['chain'])} steps")
            check_combo(s, f"{where} sub '{s['name']}'", vessel)

    for name, v in model["fleet"].items():
        for el, verb in v["verbs"].items():
            if verb["arch"] not in archetypes:
                errors.append(f"vessel '{name}' {el}: archetype '{verb['arch']}' is not in kit.yaml archetypes")
            hand = verb.get("hand")
            if hand:
                if hand["at"] >= len(hand["phases"]):
                    errors.append(f"vessel '{name}' {el}: hand loop at={hand['at']} past its {len(hand['phases'])} phases")
                if "in" in hand:
                    check_layers(hand["in"], f"vessel '{name}' {el} hand loop")
        dupes([c["name"] for c in v["combos"]], f"vessel '{name}' combo")
        for c in v["combos"]:
            check_combo(c, f"vessel '{name}' combo '{c['name']}'", v)
    act = next((n for n in model["nodes"] if n["id"] == ACTIVATION), None)
    events = {}
    for n in model["nodes"]:
        m = n.get("measure")
        if not m:
            continue
        if "in" in m:
            check_layers(m["in"], f"loop '{n['id']}' measure")
        if act is None:
            errors.append(f"loop '{n['id']}' measure: there is no '{ACTIVATION}' loop to expect it in")
        elif m["first"] >= len(act["phases"]):
            errors.append(f"loop '{n['id']}' measure: first={m['first']} but {ACTIVATION} has {len(act['phases'])} phases")
        if m["event"] in events:
            errors.append(f"loop '{n['id']}' measure: event '{m['event']}' already measures '{events[m['event']]}'")
        events[m["event"]] = n["id"]
    errors.extend(vessel_rework.check(model))
    return errors


def report(model: dict) -> list[str]:
    """Drift that does not fail the build yet: things a person should look at."""
    lines = []
    doc_re = re.compile(r"^((?:Docs|Assets|Tools)/[^ ]+?\.(?:md|asset|json|py|cs))\b")
    cited = set()
    for n in model["nodes"]:
        for s in n["src"]:
            m = doc_re.match(s)
            if not m:
                continue
            cited.add(m.group(1))
            if not (REPO / m.group(1)).exists():
                lines.append(f"loop '{n['id']}' cites {m.group(1)}, which is not in the repo")
    for name, v in model["fleet"].items():
        for el, verb in v["verbs"].items():
            src = verb["source"]
            if doc_re.match(src) and not (REPO / doc_re.match(src).group(1)).exists():
                lines.append(f"vessel '{name}' {el} cites {src}, which is not in the repo")
    for n in model["nodes"]:
        tier = next(t for t in model["tiers"] if t["id"] == n["tier"])
        lo, hi = tier["span"]
        if n["t"][1] < lo or n["t"][0] > hi:
            lines.append(f"loop '{n['id']}': timescale {n['t']} s lies outside its tier {tier['term']} {tier['span']} s")
    for name, v in model["fleet"].items():
        have = {c["gene"]["genome"] for c in v["combos"] if "gene" in c}
        for E in GENOMES:
            if (E in v["verbs"] and v["verbs"][E]["arch"] != "off" and E not in have and E not in v["excused"]
                    and (v["games"].get(E) or (E in ("Mass", "Space") and v["arenas"]))):
                lines.append(f"vessel '{name}': has a {E} game or arena but no combo carries a {E} gene")
    open_holes = sum(len(n.get("holes", [])) for n in model["nodes"])
    lines.append(f"{len(model['nodes'])} loops, {len(model['edges'])} edges, {len(model['fleet'])} vessels, "
                 f"{open_holes} open holes on loops, {len(model['proposals'])} proposals, {len(cited)} docs cited")
    return lines


# --------------------------------------------------------------------------------------------------------- the page

def render_page(model: dict, template: Path = TEMPLATE) -> str:
    text = template.read_text(encoding="utf-8")
    if text.count(MODEL_MARK) != 1:
        raise AtlasError(f"{template.name} must hold the model mark {MODEL_MARK!r} exactly once")
    return text.replace(MODEL_MARK, dump_model(model))


def extract_page_model(page: str) -> tuple[dict, int, int]:
    m = PAGE_PATTERN.search(page)
    if not m or len(PAGE_PATTERN.findall(page)) != 1:
        raise AtlasError("the page must hold exactly one 'var M = {...}'")
    start = m.end()
    model, length = json.JSONDecoder().raw_decode(page[start:])
    return model, start, start + length


def do_import(page_path: Path, model_dir: Path = MODEL_DIR, template: Path = TEMPLATE) -> None:
    page = page_path.read_text(encoding="utf-8")
    model, start, end = extract_page_model(page)
    if list(model) != KEY_ORDER:
        raise AtlasError(f"the page's model keys {list(model)} differ from KEY_ORDER; update the tool first")
    header = ("# Loop Atlas model: {what}. Docs/LoopAtlas/README.md explains the fields.\n"
              "# Edit here; Tools/Build/loop_atlas.py build rebuilds model.json and the page.\n")
    for name, keys in FILES.items():
        (model_dir / name).parent.mkdir(parents=True, exist_ok=True)
        (model_dir / name).write_text(_dump_yaml({k: model[k] for k in keys}, header.format(what=name[:-5])),
                                      encoding="utf-8")
    loops_dir = model_dir / "loops"
    loops_dir.mkdir(parents=True, exist_ok=True)
    placed = []
    for fname, prefixes in LOOP_FILES:
        chunk = []
        for n in model["nodes"]:
            top = n
            while top.get("parent") not in (None, "era", "sitting"):
                top = next(x for x in model["nodes"] if x["id"] == top["parent"])
            if any(top["id"] == p or (p.endswith(".") and top["id"].startswith(p)) for p in prefixes):
                chunk.append(n)
        placed.extend(chunk)
        (loops_dir / fname).write_text(_dump_yaml(chunk, header.format(what="loops, " + fname[3:-5])),
                                       encoding="utf-8")
    if [n["id"] for n in placed] != [n["id"] for n in model["nodes"]]:
        raise AtlasError("the loops did not split into LOOP_FILES in the page's order; adjust LOOP_FILES")
    fleet_dir = model_dir / "fleet"
    fleet_dir.mkdir(parents=True, exist_ok=True)
    for name, vessel in model["fleet"].items():
        (fleet_dir / f"{name}.yaml").write_text(_dump_yaml(vessel, header.format(what=f"vessel {name}")),
                                                encoding="utf-8")
    template.parent.mkdir(parents=True, exist_ok=True)
    template.write_text(page[:start] + MODEL_MARK + page[end:], encoding="utf-8")
    back = assemble(model_dir)
    if dump_model(back) != dump_model(model):
        raise AtlasError("the YAML files do not read back to the page's model")
    if render_page(back, template) != page:
        raise AtlasError("the template does not rebuild the page byte for byte")


# ------------------------------------------------------------------------------------- the lifecycle: what moves where

# The three layers are three kinds of work (Garrett, 2026-11-19): changing Proposed is brainstorming, changing Planned
# is planning, changing Current (data key `now`) is development. An idea graduates Proposed -> Planned -> Current; reaching Current opens a build
# order, and the build order closes when the game has it. Every move is one line in ledger.jsonl and shows on BOARD.md.
LEDGER = ROOT / "ledger.jsonl"
BOARD = ROOT / "BOARD.md"
BUILD_STATES = ("queued", "building")


def _today() -> str:
    import datetime
    return datetime.date.today().isoformat()


def _header_of(path: Path) -> str:
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    head = []
    for line in lines:
        if not line.startswith("#"):
            break
        head.append(line)
    return "".join(head)


def _rewrite(path: Path, data) -> None:
    path.write_text(_dump_yaml(data, _header_of(path)), encoding="utf-8")


def _find_loop(loop_id: str, model_dir: Path = MODEL_DIR):
    """A loop, or a product item (items.yaml): both move through the layers the same way."""
    for path in sorted((model_dir / "loops").glob("*.yaml")):
        data = _load_yaml(path) or []
        for n in data:
            if n.get("id") == loop_id:
                return path, data, n
    path = model_dir / "items.yaml"
    data = _load_yaml(path)
    for n in data["items"]:
        if n.get("id") == loop_id:
            return path, data, n
    raise AtlasError(f"no loop or item '{loop_id}' in model/loops/*.yaml or model/items.yaml")


def new_item(item_id: str, area: str, name: str, note: str, by: str, src: str | None = None, is_: str | None = None,
             ref: str | None = None, model_dir: Path = MODEL_DIR, ledger: Path = LEDGER, on: str | None = None,
             frm: str | None = None) -> str:
    """Brainstorm a new piece of product work in any area: an item on the Proposed layer only. `on` is the atlas id
    it was sparked from (any card); `frm` the item it branches, so the Ideas view grows it inside that idea."""
    if not (area and name and note):
        raise AtlasError("idea needs --area, --name and --note")
    if not re.fullmatch(r"[a-z][a-z0-9_.-]*", item_id):
        raise AtlasError(f"'{item_id}' is not an id (lower case, digits, . _ -)")
    try:
        _find_loop(item_id, model_dir)
        raise AtlasError(f"'{item_id}' already exists")
    except AtlasError as e:
        if "already" in str(e):
            raise
    path = model_dir / "items.yaml"
    data = _load_yaml(path)
    if area not in {a["id"] for a in data["areas"]}:
        raise AtlasError(f"no area '{area}'; areas: {', '.join(a['id'] for a in data['areas'])}")
    item = {"id": item_id, "name": name, "area": area, "is": is_ or note, "in": "x",
            "prop": {"s": "add", "note": note}, "src": [src or f"{by}, {_today()}"]}
    if on and isinstance(on, str) and len(on) < 300:
        item["on"] = on.strip()
    if frm and isinstance(frm, str) and frm in {i["id"] for i in data["items"]}:
        item["from"] = frm
    data["items"].append(item)
    _rewrite(path, data)
    _log({k: v for k, v in {"verb": "idea", "target": item_id, "by": by, "text": f"{name}: {note}", "ref": ref}.items()
          if v is not None}, ledger)
    return f"idea {item_id} ({area}): {name}"


def _find_proposal(pid: str, model_dir: Path = MODEL_DIR):
    path = model_dir / "proposals.yaml"
    data = _load_yaml(path)
    for p in data["proposals"]:
        if p["id"] == pid:
            return path, data, p
    raise AtlasError(f"no proposal '{pid}' in model/proposals.yaml")


def read_ledger(path: Path = LEDGER) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _log(entry: dict, path: Path = LEDGER) -> None:
    entry = {"at": _today(), **entry}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def _add_layer(n: dict, letter: str) -> None:
    """A loop that exists on only some layers carries `in`; reaching a layer adds its letter."""
    if "in" in n and letter not in n["in"]:
        n["in"] = "".join(c for c in "npx" if c in n["in"] + letter)
        if n["in"] == "npx":
            del n["in"]


def move(verb: str, target: str, by: str, note: str | None = None, hole: int | None = None,
         status: str = "built", branch: str | None = None, why: str | None = None,
         model_dir: Path = MODEL_DIR, ledger: Path = LEDGER, ref: str | None = None) -> str:
    """Apply one lifecycle step to a loop (or a proposal P<n>) and log it. Returns a one-line summary."""
    if not by:
        raise AtlasError("say who decided it: --by <person>")
    if re.fullmatch(r"P\d+", target):
        return _move_proposal(verb, target, by, note, branch, why, model_dir, ledger, ref)
    if target.startswith("rw-"):
        return _move_rework(verb, target, by, note, branch, why, status, model_dir, ledger, ref)
    if target.startswith("fl-"):
        return _move_flow(verb, target, by, note, model_dir, ledger, ref)
    path, data, n = _find_loop(target, model_dir)
    entry = {"verb": verb, "target": target, "by": by, "ref": ref}

    if verb == "propose":  # brainstorming: write or rewrite the Proposed layer
        if not note:
            raise AtlasError("propose needs --note")
        n["prop"] = {"s": n.get("prop", {}).get("s", "change"), "note": note}
        entry["text"] = note
    elif verb == "plan":  # graduate Proposed (or one hole's fill) to Planned
        if hole is not None:
            holes = n.get("holes", [])
            if hole >= len(holes):
                raise AtlasError(f"'{target}' has {len(holes)} holes; no hole {hole}")
            h = holes.pop(hole)
            if not holes:
                n.pop("holes")
            text = note or h.get("fill")
            if not text:
                raise AtlasError(f"hole {hole} on '{target}' has no fill; give --note with the decision")
            entry["hole"] = h["q"]
        else:
            text = note or n.get("prop", {}).get("note")
            if not text:
                raise AtlasError(f"'{target}' has nothing proposed to plan; give --note")
            n.pop("prop", None)
        n["plan"] = {"s": "decided", "note": text}
        _add_layer(n, "p")
        entry["text"] = text
    elif verb == "develop":  # enact: graduate to Current by opening a build order
        if "build" in n:
            raise AtlasError(f"'{target}' already has a build order ({n['build']['s']})")
        text = note or n.get("plan", {}).get("note") or n.get("prop", {}).get("note")
        if not text:
            raise AtlasError(f"'{target}' has no plan or proposal to build; give --note with what to build")
        n["build"] = {"s": "queued", "what": text, "by": by, "at": _today()}
        entry["text"] = text
    elif verb == "start":  # someone is building it
        b = n.get("build")
        if not b:
            raise AtlasError(f"'{target}' has no build order; run develop first")
        b["s"] = "building"
        if branch:
            b["branch"] = branch
        entry["branch"] = branch
    elif verb == "done":  # the game has it: Current is rewritten, the build order closes
        b = n.pop("build", None)
        if not b:
            raise AtlasError(f"'{target}' has no build order to close")
        n["now"] = {"s": status, "note": note or b["what"]}
        if n.get("plan", {}).get("note") == b["what"]:
            n.pop("plan")  # the plan was exactly this build: nothing is left planned
        if n.get("prop", {}).get("note") == b["what"]:
            n.pop("prop")
        _add_layer(n, "n")
        entry.update(text=n["now"]["note"], status=status, branch=b.get("branch"))
    elif verb == "drop":  # brainstorming or planning undone, with the reason kept in the ledger
        layer = "build" if "build" in n else "prop" if "prop" in n else None
        if not layer:
            raise AtlasError(f"'{target}' has no proposal or build order to drop")
        entry.update(layer=layer, text=(lambda o: o.get("note") or o.get("what") or "")(n.pop(layer)), why=why)
        if path.name == "items.yaml" and n.get("in") == "x" and layer == "prop":
            data["items"].remove(n)  # an idea that never left Proposed goes with its proposal
    else:
        raise AtlasError(f"unknown step '{verb}'")
    _rewrite(path, data)
    _log({k: v for k, v in entry.items() if v is not None}, ledger)
    return f"{verb} {target}: {entry.get('text', '')}".strip()


def _move_proposal(verb, pid, by, note, branch, why, model_dir, ledger, ref=None) -> str:
    path, data, p = _find_proposal(pid, model_dir)
    stage = p.get("stage", "proposed")
    order = {"plan": ("proposed", "planned"), "develop": ("planned", "building"), "done": ("building", "current")}
    if verb == "start":
        if stage != "building":
            raise AtlasError(f"{pid} is {stage}; develop it first")
        if branch:
            p["branch"] = branch
    elif verb == "drop":
        p["stage"] = "dropped"
    elif verb in order:
        before, after = order[verb]
        if verb == "develop" and stage == "proposed":
            before = "proposed"  # straight from brainstorm to build, on the owner's word
        if stage != before:
            raise AtlasError(f"{pid} is {stage}; '{verb}' moves a {before} proposal")
        p["stage"] = after
    else:
        raise AtlasError(f"'{verb}' does not apply to a proposal")
    _rewrite(path, data)
    _log({k: v for k, v in {"verb": verb, "target": pid, "by": by, "text": note or p["title"],
                             "branch": branch, "why": why, "ref": ref}.items() if v is not None}, ledger)
    return f"{verb} {pid}: {p['title']} is now {p.get('stage')}"


def _move_rework(verb, rid, by, note, branch, why, status, model_dir, ledger, ref=None) -> str:
    try:
        path, data, text, msg = vessel_rework.move(verb, rid, by, note=note, branch=branch, why=why, status=status,
                                                   model_dir=model_dir)
    except vessel_rework.ReworkError as e:
        raise AtlasError(str(e)) from e
    _rewrite(path, data)
    _log({k: v for k, v in {"verb": verb, "target": rid, "by": by, "text": text, "branch": branch, "why": why,
                             "ref": ref}.items() if v is not None}, ledger)
    return msg


def propose_rework(vessel: str, changes: dict, by: str, title: str = "", why: str = "", ref: str | None = None,
                   model_dir: Path = MODEL_DIR, ledger: Path = LEDGER) -> str:
    """Brainstorm a vessel rework: an edit of its ability matrix, on the Proposed layer (anyone, Claude included)."""
    try:
        path, data, r = vessel_rework.propose(vessel, changes, by, title=title, why=why, ref=ref, model_dir=model_dir)
    except vessel_rework.ReworkError as e:
        raise AtlasError(str(e)) from e
    _rewrite(path, data)
    _log({k: v for k, v in {"verb": "propose", "target": r["id"], "by": by,
                             "text": f"{vessel} rework: {r['title']}", "ref": ref}.items() if v is not None}, ledger)
    return f"propose {r['id']} ({vessel}): {r['title']}"


def _fc():
    """The flow charts module (Tools/Build/froglet_atlas/flows.py), loaded when a flow chart step needs it."""
    from froglet_atlas import flows  # noqa: PLC0415
    return flows


def _flows_root(model_dir: Path) -> Path:
    return model_dir.parent / "flows"


def propose_flow(slug: str, ops: list, by: str, name: str = "", note: str = "", new: str = "", std: dict | None = None,
                 ref: str | None = None, model_dir: Path = MODEL_DIR, ledger: Path = LEDGER) -> str:
    """File an edit of a flow chart (Docs/LoopAtlas/flows/) on the Proposed layer: flows/changes/<id>.json."""
    try:
        path, ch = _fc().propose(slug, ops, by, name=name, note=note, ref=ref, new=new, std=std,
                                       root=_flows_root(model_dir))
    except _fc().FlowError as e:
        raise AtlasError(str(e)) from e
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ch, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    _log({k: v for k, v in {"verb": "propose", "target": ch["id"], "by": by, "text": f"flow chart {slug}: {ch['name']}",
                             "ref": ref}.items() if v is not None}, ledger)
    return f"propose {ch['id']} (flow chart {slug}): {ch['name']}"


def _move_flow(verb, cid, by, note, model_dir, ledger, ref=None) -> str:
    try:
        writes, msg = _fc().move(verb, cid, by, note=note, root=_flows_root(model_dir))
    except _fc().FlowError as e:
        raise AtlasError(str(e)) from e
    for path, text in writes:
        path.write_text(text, encoding="utf-8")
    _log({k: v for k, v in {"verb": verb, "target": cid, "by": by, "text": msg, "ref": ref}.items() if v is not None},
         ledger)
    return msg


DECISION_STEPS = ("idea", "rework", "flow", "propose", "plan", "develop", "drop")
MODEL_OWNER = "Garrett"  # owns the loop model (strategy doc, 2026-11-19); may decide in every area
OWNED_STEPS = ("plan", "develop", "drop")  # graduation in an area with an owner waits for that owner


def area_owner(model: dict, target: str) -> str:
    """The owner of the area an item sits in, or "" (no item, or the area names nobody)."""
    item = next((i for i in model.get("items", []) if i["id"] == target), None)
    area = next((a for a in model.get("areas", []) if item and a["id"] == item.get("area")), None)
    return (area or {}).get("owner", "")


def apply_decisions(decisions: list[dict], model_dir: Path = MODEL_DIR, ledger: Path = LEDGER) -> list[dict]:
    """Apply moves decided on the map (its `decisions` collection, exported by the steward). Each is
    {id, step, target, by, note?, hole?, why?, area?, name?}; `by` is the person who pressed the button, by name.
    A decision already in the ledger (its `ref`) is skipped, so a run can be repeated. Returns one result per decision:
    {id, ok, msg}."""
    done = {e.get("ref") for e in read_ledger(ledger)}
    out = []
    for d in decisions:
        did, step, by = d.get("id"), d.get("step"), (d.get("by") or "").strip()
        if did in done:
            out.append({"id": did, "ok": True, "msg": "already applied", "skipped": True})
            continue
        try:
            if step == "decline":
                out.append({"id": did, "ok": True, "msg": "declined on the map; nothing to change"})
                continue
            if step not in DECISION_STEPS:
                raise AtlasError(f"unknown step '{step}'")
            if not by:
                raise AtlasError("the decision names nobody")
            if step in ("plan", "develop") and by.lower() == "claude":
                raise AtlasError(f"'{step}' is a person's decision")
            if step == "rework":
                msg = propose_rework(d["vessel"], d.get("changes") or {}, by, title=d.get("name", ""),
                                     why=d.get("note", ""), ref=did, model_dir=model_dir, ledger=ledger)
            elif step == "flow":
                msg = propose_flow(d["flow"], d.get("ops") or [], by, name=d.get("name", ""), note=d.get("note", ""),
                                   new=d.get("new", ""), std=d.get("std") or None, ref=did, model_dir=model_dir,
                                   ledger=ledger)
            elif step == "idea":
                msg = new_item(d["target"], d.get("area", ""), d.get("name", ""), d.get("note", ""), by,
                               src=f"map idea, {by}, {_today()}", ref=did, model_dir=model_dir, ledger=ledger,
                               on=d.get("on"), frm=d.get("from"))
            else:
                msg = move(step, d["target"], by, note=d.get("note") or None, hole=d.get("hole"), why=d.get("why"),
                           model_dir=model_dir, ledger=ledger, ref=did)
            out.append({"id": did, "ok": True, "msg": msg})
        except (AtlasError, KeyError) as e:
            out.append({"id": did, "ok": False, "msg": str(e)})
    return out


def _db_docs(folder: Path, collection: str) -> dict:
    """The documents ArtifactData saved under <folder>/<collection>/<id>.json, as {id: fields}."""
    out = {}
    for f in sorted((folder / collection).glob("*.json")) if (folder / collection).is_dir() else []:
        doc = json.loads(f.read_text(encoding="utf-8"))
        out[doc.get("id", f.stem) if isinstance(doc, dict) and "data" in doc else f.stem] = (
            doc["data"] if isinstance(doc, dict) and "data" in doc else doc)
    return out


def _access() -> dict:
    """The atlas's roles and roster (Docs/LoopAtlas/model/access.yaml, ACCESS.md)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from froglet_atlas import access  # noqa: PLC0415
    return access.load()


def _has_build(model: dict, target: str) -> bool:
    """Whether a loop, item or rework has an open build order (dropping one needs initiate, not plan)."""
    for n in model.get("nodes", []) + model.get("items", []):
        if n.get("id") == target:
            return "build" in n
    for v in (model.get("fleet") or {}).values():
        for r in v.get("reworks", []):
            if r.get("id") == target:
                return r.get("stage") == "building"
    return any(p.get("id") == target and p.get("stage") == "building" for p in model.get("proposals", []))


def gather(folder: Path, names: dict, model: dict, ledger: list[dict],
           access: dict | None = None) -> tuple[list[dict], list[str]]:
    """Turn the map's database (exported by the steward with ArtifactData into `folder`) into the list `apply` takes.
    Brainstorming needs nobody's yes, so ideas and accepted suggestions go in as they are; plan, develop and drop come
    only from `decisions` (which only an editor can write) and `moves/<author id>` (which only that author can write).
    Every entry must also be within its author's role (model/access.yaml): what is not goes to the hand list, and so
    does graduation in an area with an owner who did not decide it. `names` maps person ids to names. Returns
    (decisions, notes for the steward: things it has to do by hand)."""
    reqs, decs = _db_docs(folder, "requests"), _db_docs(folder, "decisions")
    applied, notes, verdicts = _db_docs(folder, "applied"), _db_docs(folder, "notes"), _db_docs(folder, "verdicts")
    moves = _db_docs(folder, "moves")
    done = set(applied) | {e.get("ref") for e in ledger}
    node_ids = {n["id"] for n in model["nodes"]}
    out, hand = [], []
    acc = access if access is not None else _access()
    order = [r["id"] for r in acc["roles"]]

    def name(pid):
        return names.get(pid or "", "") or ""

    def role(pid):
        """The roster's role for a map id (its claude id, else the name the steward resolved for it)."""
        for p in acc.get("people") or []:
            if pid and (p.get("ids") or {}).get("claude") == pid:
                return p["role"]
        nm = name(pid).lower()  # a name can be chosen and an id cannot: a name alone counts as Propose at most
        for p in acc.get("people") or []:
            if nm and p["name"].lower() == nm and not (p.get("ids") or {}).get("claude"):
                return p["role"] if order.index(p["role"]) <= 1 else "propose"
        return acc.get("default", "none") if pid else acc.get("guest", "none")

    def allowed(pid, step, target=""):
        """"" when the author's role allows the step, else why not (for the hand list)."""
        if step == "drop" and _has_build(model, target):
            step = "drop-build"
        need = (acc.get("steps") or {}).get(step, "initiate")
        have = role(pid)
        if have in order and order.index(have) >= order.index(need):
            return ""
        return f"{name(pid) or pid or 'someone'} has {have}, and {step} needs {need} (model/access.yaml)"
    # vessel reworks proposed on the workbench go in first, so a decision on one in the same run finds it
    for rid, r in sorted(reqs.items(), key=lambda kv: kv[1].get("at", "")):
        if rid in done or r.get("step") != "rework":
            continue
        if why := allowed(r.get("by"), "rework"):
            hand.append(f"rework {rid} not applied: {why}")
            continue
        out.append({"id": rid, "step": "rework", "target": vessel_rework.new_id(r.get("vessel", ""), rid),
                    "vessel": r.get("vessel", ""), "changes": r.get("changes") or {}, "name": r.get("name", ""),
                    "note": r.get("note", ""), "by": name(r.get("by")) or "a teammate"})
    # flow chart edits from flows.html: filed as changes on the Proposed layer before any decision on them
    for rid, r in sorted(reqs.items(), key=lambda kv: kv[1].get("at", "")):
        if rid in done or r.get("step") != "flow":
            continue
        if why := allowed(r.get("by"), "flow"):
            hand.append(f"flow chart edit {rid} not applied: {why}")
            continue
        out.append({"id": rid, "step": "flow", "target": _fc().new_id(str(r.get("flow", "")), rid),
                    "flow": r.get("flow", ""), "ops": r.get("ops") or [], "std": r.get("std") or {},
                    "new": r.get("new", ""), "name": r.get("name", ""), "note": r.get("note", ""),
                    "by": name(r.get("by")) or "a teammate"})
    # ideas go in before decisions too, so pressing Start on an idea just proposed (an enact in the same run) finds it
    for rid, r in sorted(reqs.items(), key=lambda kv: kv[1].get("at", "")):
        if rid in done or r.get("step") != "idea":
            continue
        if why := allowed(r.get("by"), "idea"):
            hand.append(f"idea {rid} not applied: {why}")
            continue
        out.append({"id": rid, "step": "idea", "target": r["target"], "area": r.get("area", ""), "name": r.get("name", ""),
                    "note": r.get("note", ""), "by": name(r.get("by")) or "a teammate",
                    **{k: r[k] for k in ("on", "from") if r.get(k)}})
    # signed moves: moves/<author id> {list: [{id, step, target, note, at}]}; the database lets only the author write
    # their own document, so the author is the document's id, not a `by` the page wrote
    signed = {}
    for uid, doc in moves.items():
        for m in (doc or {}).get("list") or []:
            if isinstance(m, dict) and re.fullmatch(r"[A-Za-z0-9_-]{1,40}", str(m.get("id", ""))):
                # a move that answers a request is filed under the request's id, as an editor's decision is
                key = m["req"] if re.fullmatch(r"[A-Za-z0-9_-]{1,60}", str(m.get("req", ""))) else f"mv-{uid}-{m['id']}"
                if key not in decs:
                    signed[key] = {**m, "by": uid}
    for did, d in sorted([*decs.items(), *signed.items()], key=lambda kv: kv[1].get("at", "")):
        if did in done or d.get("step") == "decline":
            continue
        if not name(d.get("by")):
            hand.append(f"decision {did}: no name for {d.get('by')}; resolve it with ArtifactData profiles")
            continue
        if why := allowed(d.get("by"), d.get("step", ""), d.get("target", "")):
            hand.append(f"decision {did} ({d.get('step')} {d.get('target')}) not applied: {why}")
            continue
        owner = area_owner(model, d.get("target", "")) if d.get("step") in OWNED_STEPS else ""
        if owner and name(d["by"]).lower() not in (owner.lower(), MODEL_OWNER.lower()):
            hand.append(f"decision {did}: {name(d['by'])} chose {d['step']} on {d['target']}, but its area is "
                        f"{owner}'s; ask {owner} (or {MODEL_OWNER}) to decide it on the map")
            continue
        out.append({"id": did, "step": d["step"], "target": d["target"], "by": name(d["by"]),
                    "note": d.get("note") or None, "why": d.get("note") or None})
    for nid, n in sorted(notes.items(), key=lambda kv: kv[1].get("at", "")):
        if (verdicts.get(nid) or {}).get("s") != "accepted" or nid in done:
            continue
        vby = (verdicts.get(nid) or {}).get("by")  # verdicts are editors' only; an old one may name nobody
        if why := allowed(n.get("by"), "note") or (allowed(vby, "verdict") if vby else ""):
            hand.append(f"note {nid} not applied: {why}")
            continue
        if n.get("loop") in node_ids:
            out.append({"id": nid, "step": "propose", "target": n["loop"], "note": n.get("text", ""),
                        "by": name(n.get("by")) or "a teammate"})
        else:
            hand.append(f"note {nid} on {n.get('loop')} ({n.get('name')}): accepted; edit the kit by hand, then mark it done")
    return out, hand


def board_text(model: dict, ledger: list[dict]) -> str:
    """BOARD.md: the atlas as a work board. Generated; --check keeps it in step with the model."""
    nodes = model["nodes"]
    out = ["# Loop Atlas board", "",
           "Generated by `python3 Tools/Build/loop_atlas.py build` from the model and `ledger.jsonl`; do not edit.",
           "How work moves: `Docs/LoopAtlas/PROCESS.md`.", ""]

    def table(title, rows, cols):
        out.append(f"## {title} ({len(rows)})")
        out.append("")
        if not rows:
            out.extend(["None.", ""])
            return
        out.append("| " + " | ".join(cols) + " |")
        out.append("| " + " | ".join("---" for _ in cols) + " |")
        for r in rows:
            out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
        out.append("")

    term = {t["id"]: t["term"] for t in model["tiers"]}
    building = [(n["id"], term[n["tier"]], n["build"]["s"], n["build"]["at"], n["build"].get("branch", ""),
                 n["build"]["what"]) for n in nodes if "build" in n]
    building += [(p["id"], "proposal", "building", "", p.get("branch", ""), p["title"])
                 for p in model["proposals"] if p.get("stage") == "building"]
    area = {a["id"]: a["name"] for a in model["areas"]}
    items = model["items"]
    building += [(i["id"], area[i["area"]], i["build"]["s"], i["build"]["at"], i["build"].get("branch", ""),
                  i["build"]["what"]) for i in items if "build" in i]
    reworks = [(name, r) for name in model["fleetOrder"] for r in model["fleet"][name].get("reworks", [])]
    building += [(r["id"], f"{name} rework", r["build"]["s"], r["build"]["at"], r["build"].get("branch", ""),
                  f"{r['title']} (work order reworks/{r['id']}.md)") for name, r in reworks if r["stage"] == "building"]
    table("Development: build orders", building, ["Loop or item", "Tier or area", "State", "Since", "Branch", "What to build"])
    planned = [(n["id"], term[n["tier"]], n["plan"]["note"]) for n in nodes
               if n.get("plan", {}).get("s") == "decided" and "build" not in n]
    planned += [(p["id"], "proposal", p["title"]) for p in model["proposals"] if p.get("stage") == "planned"]
    planned += [(i["id"], area[i["area"]], i["plan"]["note"]) for i in items
                if i.get("plan", {}).get("s") == "decided" and "build" not in i]
    planned += [(r["id"], f"{name} rework", f"{r['title']}: {r.get('why', '')}") for name, r in reworks
                if r["stage"] == "planned"]
    table("Planning: decided, not yet building", planned, ["Loop or item", "Tier or area", "The plan"])
    proposed = [(n["id"], term[n["tier"]], n["prop"]["note"]) for n in nodes if "prop" in n]
    proposed += [(p["id"], "proposal", f"{p['title']}: {p['what']}") for p in model["proposals"]
                 if p.get("stage", "proposed") == "proposed"]
    proposed += [(i["id"], area[i["area"]], f"{i['name']}: {i['prop']['note']}") for i in items if "prop" in i]
    proposed += [(r["id"], f"{name} rework", f"{r['title']}: {r.get('why', '')}") for name, r in reworks
                 if r["stage"] == "proposed"]
    table("Brainstorm: proposed", proposed, ["Loop or item", "Tier or area", "The proposal"])
    holes = [(n["id"], i, h["q"], h.get("fill", "")) for n in nodes + items for i, h in enumerate(n.get("holes", []))]
    table("Holes: undecided", holes, ["Loop or item", "Hole", "Question", "Proposed fill"])
    recent = [(e["at"], e["verb"], e["target"], e["by"], e.get("text", e.get("why", "")))
              for e in reversed(ledger[-25:])]
    table("Recent moves", recent, ["Date", "Step", "Loop or item", "By", "What"])
    return "\n".join(out).rstrip() + "\n"


def _layer_word(s: str) -> str:
    return {"x": "Proposed", "px": "Planned", "npx": "Current"}.get(s, s)


def genes_text(model: dict) -> str:
    """GENES.md: every combo as an AI gene, the coverage per vessel and genome, and what activation expects of each
    measured loop. Generated; --check keeps it in step with the model."""
    out = ["# AI genes and activation expectations", "",
           "Generated by `python3 Tools/Build/loop_atlas.py build` from `model/fleet/*.yaml`, `model/genes.yaml` and the",
           "loops' `measure` blocks; do not edit. The rules: `Docs/LoopAtlas/README.md` (Genes), `Docs/AI_SYSTEM/AI_PLAN.md`.", "",
           model["genes"]["is"], "", "**Activation:** " + model["genes"]["activation"], ""]
    srch = model["genes"]["search"]
    out += ["## How a search scores a genome", "", srch["is"], "",
            "- **Keep small:** " + srch["cut"], "- **Weight toward:** " + srch["keep"],
            "- **The ladder:** " + srch["ladder"], "- **Measured by:** " + srch["measure"], ""]

    def esc(s):
        return str(s).replace("|", "/").replace("\n", " ")

    out += ["## Coverage", "",
            "Genes per vessel and genome. A dash is a genome the vessel has a verb for and no combo carries yet, off is "
            "a verb switched off, blank is no verb.", "",
            "| Vessel | " + " | ".join(GENOMES) + " |", "|---|" + "---|" * len(GENOMES)]
    for name in model["fleetOrder"]:
        v = model["fleet"][name]
        cells = []
        for E in GENOMES:
            n = sum(1 for c in v["combos"] if c.get("gene", {}).get("genome") == E)
            off = E in v["verbs"] and v["verbs"][E]["arch"] == "off"
            cells.append(str(n) if n else ("off" if off else "-" if E in v["verbs"] else ""))
        out.append(f"| {v['label']} | " + " | ".join(cells) + " |")
    out.append("")
    out += ["## Genes, vessel by vessel", ""]
    for name in model["fleetOrder"]:
        v = model["fleet"][name]
        genes = [c for c in v["combos"] if "gene" in c]
        if not genes:
            continue
        out += [f"### {v['label']}", "", "| Combo | Genome | Starts when | Dials a search learns | Done when | Sight | Layer |",
                "|---|---|---|---|---|---|---|"]
        for c in genes:
            g = c["gene"]
            dials = "; ".join(f"`{d[0]}` {d[1]} ({d[2]:g} to {d[3]:g}{(' ' + d[4]) if d[4] else ''})" for d in g["dials"])
            out.append(f"| {esc(c['name'])} | {g['genome']} | {', '.join(g['cue'])} | {esc(dials)} | {esc(g['done'])} | "
                       f"{g.get('sight', '')} | {_layer_word(g.get('in', c.get('in', 'x')))} |")
        out.append("")
    act = next((n for n in model["nodes"] if n["id"] == ACTIVATION), None)
    rows = sorted((n for n in model["nodes"] if "measure" in n), key=lambda n: (n["measure"]["first"], n["id"]))
    out += ["## Activation expectations, by the step a new player meets each loop", "",
            "| Activation step | Loop | Event | Target | Expected by then | Layer |", "|---|---|---|---|---|---|"]
    for n in rows:
        m = n["measure"]
        step = act["phases"][m["first"]]["n"] if act and m["first"] < len(act["phases"]) else str(m["first"])
        ev = m["event"] + (f" ({', '.join(m['params'])})" if m.get("params") else "")
        out.append(f"| {m['first']} {esc(step)} | {n['id']} {esc(n['name'])} | `{esc(ev)}` | {esc(m['target'])} | "
                   f"{esc(m['expect'])} | {_layer_word(m.get('in', 'x'))} |")
    return "\n".join(out).rstrip() + "\n"


# --------------------------------------------------------------------------------------------------------- self-test

def _first_gene(m: dict, pick=None) -> dict:
    """The first gene in the fleet (for a negative control), optionally on a vessel `pick` accepts."""
    for v in m["fleet"].values():
        if pick and not pick(v):
            continue
        for c in v["combos"]:
            if "gene" in c:
                return c["gene"]
    raise AtlasError("self-test: no gene in the model to mutate")


def _first_measure(m: dict) -> dict:
    for n in m["nodes"]:
        if "measure" in n:
            return n["measure"]
    raise AtlasError("self-test: no measure in the model to mutate")


def self_test() -> int:
    model = assemble()
    base = validate(model)
    if base:
        print("self-test: the shipped model must be valid first:\n  " + "\n  ".join(base))
        return 1
    if render_page(model) == TEMPLATE.read_text(encoding="utf-8"):
        print("self-test: render_page did not put the model in the page")
        return 1

    def mutated(fn):
        m = copy.deepcopy(model)
        fn(m)
        return validate(m)

    cases = {
        "unknown parent": lambda m: m["nodes"][1].__setitem__("parent", "no.such.loop"),
        "duplicate loop id": lambda m: m["nodes"].append(copy.deepcopy(m["nodes"][1])),
        "unknown driver": lambda m: m["nodes"][0]["drivers"].append("boredom"),
        "edge to nowhere": lambda m: m["edges"][0].__setitem__("to", "nowhere"),
        "unknown handoff": lambda m: m["edges"][3].__setitem__("handoff", "teleport"),
        "proposal touches nothing": lambda m: m["proposals"][4]["touches"].append("gone"),
        "phase index past the parent": lambda m: m["nodes"][2].__setitem__("at", 99),
        "child above its parent": lambda m: m["nodes"][2].__setitem__("tier", 7),
        "timescale backwards": lambda m: m["nodes"][0].__setitem__("t", [10, 1]),
        "unknown field (schema)": lambda m: m["nodes"][0].__setitem__("colour", "red"),
        "missing phases (schema)": lambda m: m["nodes"][0].pop("phases"),
        "loop with no phases": lambda m: m["nodes"][1].__setitem__("phases", []),
        "bad layer letter": lambda m: m["nodes"][0]["holes"][0].__setitem__("on", "nq"),
        "second root": lambda m: m["nodes"][5].pop("parent"),
        "unknown default vessel": lambda m: m.__setitem__("defaultVessel", "Narwhal"),
        "unknown archetype": lambda m: next(iter(next(iter(m["fleet"].values()))["verbs"].values()))
                                       .__setitem__("arch", "telepathy"),
        "gene cue not a sense": lambda m: _first_gene(m)["cue"].append("telepathy"),
        "gene sight not a callsign": lambda m: _first_gene(m).__setitem__("sight", "HAWKEYE"),
        "gene dial range backwards": lambda m: _first_gene(m)["dials"][0].__setitem__(2, 1e9),
        "gene genome with no verb": lambda m: m["fleet"]["Sparrow"]["verbs"].pop(_first_gene(m, lambda v: v is m["fleet"]
                                                                                    ["Sparrow"])["genome"]),
        "gene genome not an element (schema)": lambda m: _first_gene(m).__setitem__("genome", "Omni"),
        "gene search without the style term (schema)": lambda m: m["genes"]["search"].pop("keep"),
        "measure past activation's phases": lambda m: _first_measure(m).__setitem__("first", 99),
        "rework of an unknown element": lambda m: m["fleet"]["Sparrow"].__setitem__("reworks", [
            {"id": "rw-x", "title": "x", "stage": "proposed", "by": "x", "at": "x", "changes": {"Gravity": {"ability": "x"}}}]),
        "rework with an unknown archetype": lambda m: m["fleet"]["Sparrow"].__setitem__("reworks", [
            {"id": "rw-x", "title": "x", "stage": "proposed", "by": "x", "at": "x", "changes": {"Mass": {"arch": "telepathy"}}}]),
        "rework stage unknown (schema)": lambda m: m["fleet"]["Sparrow"].__setitem__("reworks", [
            {"id": "rw-x", "title": "x", "stage": "maybe", "by": "x", "at": "x", "changes": {"Mass": {"ability": "x"}}}]),
        "measure event twice": lambda m: [n for n in m["nodes"] if "measure" in n][1]["measure"].__setitem__(
            "event", _first_measure(m)["event"]),
    }
    failed = 0
    for name, fn in cases.items():
        errs = mutated(fn)
        ok = bool(errs)
        failed += not ok
        print(f"  {'refused' if ok else 'MISSED '}  {name}" + (f": {errs[0]}" if ok else ""))
    if failed:
        print(f"self-test: {failed} negative control(s) were not refused")
        return 1
    print(f"self-test: all {len(cases)} negative controls refused")
    return _lifecycle_test()


def _lifecycle_test() -> int:
    """Walk one proposed loop through plan, develop, start and done in a scratch copy, and the refusals between."""
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        md, ledger = Path(tmp) / "model", Path(tmp) / "ledger.jsonl"
        shutil.copytree(MODEL_DIR, md)
        prop = next(n for n in assemble(md)["nodes"] if n.get("in") == "x" and "prop" in n)
        lid, problems = prop["id"], []

        def expect_refusal(label, **kw):
            try:
                move(model_dir=md, ledger=ledger, **kw)
                problems.append(f"MISSED  {label}")
            except AtlasError as e:
                print(f"  refused  {label}: {e}")

        expect_refusal("done before any build order", verb="done", target=lid, by="Garrett")
        expect_refusal("a move with no decider", verb="plan", target=lid, by="")
        move("plan", lid, "Garrett", model_dir=md, ledger=ledger)
        n = _find_loop(lid, md)[2]
        if n.get("in") != "px" or "prop" in n or n["plan"]["note"] != prop["prop"]["note"]:
            problems.append(f"plan did not move the proposal to Planned: {n}")
        move("develop", lid, "Garrett", model_dir=md, ledger=ledger)
        expect_refusal("a second build order", verb="develop", target=lid, by="Garrett")
        move("start", lid, "Garrett", branch="claude/test", model_dir=md, ledger=ledger)
        move("done", lid, "Garrett", model_dir=md, ledger=ledger)
        n = _find_loop(lid, md)[2]
        if "in" in n or "build" in n or "plan" in n or n["now"]["s"] != "built":
            problems.append(f"done did not land the loop on Current: {n}")
        errs = validate(assemble(md))
        if errs:
            problems.append(f"the model is invalid after the walk: {errs[0]}")
        steps = [e["verb"] for e in read_ledger(ledger)]
        if steps != ["plan", "develop", "start", "done"]:
            problems.append(f"the ledger recorded {steps}")
        move("plan", "P7", "Garrett", model_dir=md, ledger=ledger)
        expect_refusal("planning a proposal twice", verb="plan", target="P7", by="Garrett")
        if _find_proposal("P7", md)[2].get("stage") != "planned":
            problems.append("P7 did not reach planned")

        # map decisions: an idea in any area, planned and built, and a repeat run that changes nothing
        decided = [{"id": "d1", "step": "idea", "target": "test.idea", "area": "tooling", "name": "A test idea",
                    "note": "Try it.", "by": "Someone", "on": "V:Squirrel"},
                   {"id": "d2", "step": "plan", "target": "test.idea", "by": "Garrett"},
                   {"id": "d3", "step": "develop", "target": "test.idea", "by": "Garrett"},
                   {"id": "d4", "step": "plan", "target": "test.idea", "by": "Claude"},
                   {"id": "d5", "step": "idea", "target": "test.drop", "area": "nowhere", "name": "x", "note": "y",
                    "by": "Someone"}]
        res = {r["id"]: r for r in apply_decisions(decided, md, ledger)}
        if not (res["d1"]["ok"] and res["d2"]["ok"] and res["d3"]["ok"]):
            problems.append(f"map decisions failed: {res}")
        for bad in ("d4", "d5"):
            if res[bad]["ok"]:
                problems.append(f"MISSED  map decision {bad} should be refused")
            else:
                print(f"  refused  map decision {bad}: {res[bad]['msg']}")
        if not all(r.get("skipped") for r in apply_decisions(decided[:3], md, ledger)):
            problems.append("a repeated map decision was applied twice")
        item = _find_loop("test.idea", md)[2]
        if item.get("on") != "V:Squirrel":
            problems.append(f"a sparked idea lost the card it was sparked from: {item}")
        if item.get("in") != "px" or item.get("build", {}).get("s") != "queued":
            problems.append(f"the idea did not reach a build order: {item}")
        move("propose", "test.idea", "Claude", note="A second thought.", model_dir=md, ledger=ledger)
        apply_decisions([{"id": "d6", "step": "idea", "target": "test.gone", "area": "app", "name": "Gone",
                          "note": "Soon dropped.", "by": "Someone"},
                         {"id": "d7", "step": "drop", "target": "test.gone", "why": "not wanted", "by": "Garrett"}],
                        md, ledger)
        if any(i["id"] == "test.gone" for i in assemble(md)["items"]):
            problems.append("a dropped idea that never left Proposed is still in items.yaml")
        board = board_text(assemble(md), read_ledger(ledger))
        if "test.idea" not in board:
            problems.append("the board does not show items")
        errs = validate(assemble(md))
        if errs:
            problems.append(f"the model is invalid after the map decisions: {errs[0]}")

        # gather: the steward's export of the map's database becomes an apply list; only editors' decisions move
        db = Path(tmp) / "db"
        for coll, did, data in (("decisions", "g1", {"step": "drop", "target": "test.idea", "note": "no", "by": "u_g"}),
                                ("requests", "g2", {"step": "plan", "target": "test.idea", "by": "u_s"}),
                                ("requests", "g3", {"step": "idea", "target": "test.g", "area": "ai", "name": "G",
                                                    "note": "n", "by": "u_s"}),
                                ("applied", "g4", {"ok": True}), ("decisions", "g4", {"step": "plan", "target": "x", "by": "u_g"})):
            (db / coll).mkdir(parents=True, exist_ok=True)
            (db / coll / f"{did}.json").write_text(json.dumps({"id": did, "data": data}), encoding="utf-8")
        acc = {"roles": [{"id": r} for r in ("view", "propose", "plan", "initiate")], "default": "view",
               "guest": "view", "steps": {"idea": "propose", "note": "propose", "rework": "propose", "flow": "propose", "plan": "plan",
                                          "verdict": "plan", "drop": "plan", "develop": "initiate"},
               "people": [{"name": n, "role": "initiate", "ids": {"claude": i}}
                          for n, i in (("Garrett", "u_g"), ("Sam", "u_s"), ("Yash", "u_y"))]}
        todo, _ = gather(db, {"u_g": "Garrett", "u_s": "Sam"}, assemble(md), read_ledger(ledger), acc)
        if sorted((d["id"], d["step"], d["by"]) for d in todo) != [("g1", "drop", "Garrett"), ("g3", "idea", "Sam")]:
            problems.append(f"gather took the wrong moves (a request is not a decision; applied ones skip): {todo}")
        if [d["id"] for d in todo].index("g3") > [d["id"] for d in todo].index("g1"):
            problems.append("gather put a decision before an idea: an enact on an idea just proposed would find nothing")

        # owners approve graduation in their area: an editor who is not the owner goes to the hand list
        for coll, did, data in (("decisions", "o1", {"step": "plan", "target": "test.g", "by": "u_s"}),
                                ("decisions", "o2", {"step": "plan", "target": "test.g", "by": "u_y"})):
            (db / coll).mkdir(parents=True, exist_ok=True)
            (db / coll / f"{did}.json").write_text(json.dumps({"id": did, "data": data}), encoding="utf-8")
        owned = assemble(md)
        owned["items"].append({"id": "test.g", "area": "ai"})
        todo, hand = gather(db, {"u_g": "Garrett", "u_s": "Sam", "u_y": "Yash"}, owned, read_ledger(ledger), acc)
        took = {d["id"] for d in todo}
        if "o2" not in took or "o1" in took or not any("o1" in h and "Yash" in h for h in hand):
            problems.append(f"area owners: only the AI area's owner may plan its item: {sorted(took)} {hand}")
        for did in ("o1", "o2"):
            (db / "decisions" / f"{did}.json").unlink()

        # roles (model/access.yaml): each step needs a least role; signed moves/<id> carry their author in the path
        racc = {**acc, "people": acc["people"] + [{"name": "Vic", "role": "view", "ids": {"claude": "u_v"}},
                                                  {"name": "Pat", "role": "plan", "ids": {"claude": "u_p"}}]}
        rnames = {"u_g": "Garrett", "u_v": "Vic", "u_p": "Pat", "u_x": "Xan"}
        for coll, did, data in (("requests", "r1", {"step": "idea", "target": "test.v", "area": "game", "name": "V",
                                                    "note": "n", "by": "u_v"}),
                                ("requests", "r2", {"step": "idea", "target": "test.x", "area": "game", "name": "X",
                                                    "note": "n", "by": "u_x"}),
                                ("moves", "u_p", {"list": [{"id": "m1", "step": "plan", "target": "test.free"},
                                                           {"id": "m2", "step": "develop", "target": "test.free"}]}),
                                ("moves", "u_g", {"list": [{"id": "m3", "step": "develop", "target": "test.free"}]})):
            (db / coll).mkdir(parents=True, exist_ok=True)
            (db / coll / f"{did}.json").write_text(json.dumps({"id": did, "data": data}), encoding="utf-8")
        todo, hand = gather(db, rnames, assemble(md), read_ledger(ledger), racc)
        took = {d["id"]: d for d in todo}
        if ("r1" in took or "r2" in took or "mv-u_p-m2" in took or "mv-u_p-m1" not in took
                or took.get("mv-u_g-m3", {}).get("by") != "Garrett"
                or not any("r1" in h and "Vic has view" in h for h in hand)
                or not any("r2" in h and "Xan has view" in h for h in hand)
                or not any("mv-u_p-m2" in h and "develop needs initiate" in h for h in hand)):
            problems.append(f"roles: View may not propose, Plan may not enact, a stranger reads as View: "
                            f"{sorted(took)} {hand}")
        for coll, did in (("requests", "r1"), ("requests", "r2"), ("moves", "u_p"), ("moves", "u_g")):
            (db / coll / f"{did}.json").unlink()

        # vessel reworks: proposed on the workbench, planned and enacted by an editor, built, landed on Current
        for coll, did, data in (("requests", "RqW1", {"step": "rework", "vessel": "Sparrow", "name": "Bastion",
                                                      "note": "walls", "by": "u_s", "at": "2026-12-08T00:00:01",
                                                      "changes": {"Mass": {"ability": "Bastion", "arch": "hold"}}}),
                                ("decisions", "RqW2", {"step": "develop", "target": "rw-sparrow-rqw1", "by": "u_g",
                                                       "at": "2026-12-08T00:00:02"})):
            (db / coll).mkdir(parents=True, exist_ok=True)
            (db / coll / f"{did}.json").write_text(json.dumps({"id": did, "data": data}), encoding="utf-8")
        todo, _ = gather(db, {"u_g": "Garrett", "u_s": "Sam"}, assemble(md), read_ledger(ledger), acc)
        todo = [t for t in todo if t["id"].startswith("RqW")]
        if [t["id"] for t in todo] != ["RqW1", "RqW2"]:
            problems.append(f"gather did not put the rework before the decision on it: {todo}")
        res = apply_decisions(todo, md, ledger)
        if not all(r["ok"] for r in res):
            problems.append(f"the workbench rework did not apply: {res}")
        m = assemble(md)
        rw = next((r for r in m["fleet"]["Sparrow"].get("reworks", []) if r["id"] == "rw-sparrow-rqw1"), None)
        if not rw or rw["stage"] != "building" or rw["build"]["s"] != "queued":
            problems.append(f"enacting the rework did not open a build order: {rw}")
        elif "Bastion" not in vessel_rework.orders_files(m).get("rw-sparrow-rqw1.md", ""):
            problems.append("the enacted rework has no work order")
        try:
            move("done", "rw-sparrow-rqw1", "Garrett", model_dir=md, ledger=ledger)
        except AtlasError as e:
            problems.append(f"done refused the queued rework: {e}")
        mass = assemble(md)["fleet"]["Sparrow"]["verbs"]["Mass"]
        if mass["ability"] != "Bastion" or mass["arch"] != "hold":
            problems.append(f"done did not rewrite the Current kit: {mass}")
        try:
            move("plan", "rw-sparrow-rqw1", "Garrett", model_dir=md, ledger=ledger)
            problems.append("MISSED  planning a rework that is done")
        except AtlasError as e:
            print(f"  refused  planning a rework that is done: {e}")
        try:
            propose_rework("Sparrow", {"Mass": {"colour": "red"}}, "Claude", model_dir=md, ledger=ledger)
            problems.append("MISSED  a rework of a field the matrix does not have")
        except AtlasError as e:
            print(f"  refused  a rework of a field the matrix does not have: {e}")
        # flow charts: an edit sent from flows.html is filed as a change, a planner's decision writes it in
        shutil.copytree(_flows_root(MODEL_DIR), _flows_root(md), ignore=shutil.ignore_patterns("changes"))
        slug = _fc().slugs(_flows_root(md))[0]
        first = _fc().load(_fc().path_of(slug, _flows_root(md)))["nodes"][0]["id"]
        for coll, did, data in (("requests", "RqF1", {"step": "flow", "flow": slug, "name": "Rename", "by": "u_s",
                                                      "at": "2026-12-11T00:00:01",
                                                      "ops": [{"op": "set", "id": first, "t": "Renamed here"}]}),
                                ("decisions", "RqF2", {"step": "plan", "target": f"fl-{slug}-rqf1", "by": "u_g",
                                                       "at": "2026-12-11T00:00:02"})):
            (db / coll).mkdir(parents=True, exist_ok=True)
            (db / coll / f"{did}.json").write_text(json.dumps({"id": did, "data": data}), encoding="utf-8")
        todo, hand = gather(db, {"u_g": "Garrett", "u_s": "Sam"}, assemble(md), read_ledger(ledger), acc)
        todo = [t for t in todo if t["id"].startswith("RqF")]
        res = apply_decisions(todo, md, ledger)
        shown = _fc().load(_fc().path_of(slug, _flows_root(md)))["nodes"][0]
        if [t["id"] for t in todo] != ["RqF1", "RqF2"] or not all(r["ok"] for r in res) or shown["t"] != "Renamed here":
            problems.append(f"a flow chart edit did not go from proposed to planned into the chart: {todo} {res} {hand}")
        # a rework of the vessel's own game card (game:<Asset>), from the workbench's game page
        try:
            propose_rework("Sparrow", {"game:Breakwater": {"players": "2-6", "scoring": "lowest"}}, "Claude",
                           title="Smaller Breakwater", model_dir=md, ledger=ledger)
            gw = next((r for r in assemble(md)["fleet"]["Sparrow"].get("reworks", [])
                       if "game:Breakwater" in r["changes"]), None)
            if not gw or "Breakwater" not in vessel_rework.prompts("Sparrow", assemble(md)["fleet"]["Sparrow"], gw)["all"]:
                problems.append("a game-card rework did not reach its prompts")
        except AtlasError as e:
            problems.append(f"a game-card rework was refused: {e}")
        try:
            propose_rework("Sparrow", {"game:Breakwater": {"colour": "red"}}, "Claude", model_dir=md, ledger=ledger)
            problems.append("MISSED  a game-card rework of a field the card does not have")
        except AtlasError as e:
            print(f"  refused  a game-card rework of a field the card does not have: {e}")
        # a rework of who the vessel is to players (change key `vessel`): its identity and supported controls
        try:
            propose_rework("Sparrow", {"vessel": {"vibe": "Loud and proud", "controls": "gyro, one-stick"}}, "Claude",
                           title="Sparrow identity", model_dir=md, ledger=ledger)
            iw = next((r for r in assemble(md)["fleet"]["Sparrow"].get("reworks", []) if "vessel" in r["changes"]), None)
            pr = vessel_rework.prompts("Sparrow", assemble(md)["fleet"]["Sparrow"], iw) if iw else {"orders": []}
            if not iw or iw["changes"]["vessel"].get("controls") != "one-stick, gyro" or \
                    {"identity", "controls"} - {o["id"] for o in pr["orders"]}:
                problems.append(f"an identity rework did not reach its prompts: {iw}")
            else:
                for verb in ("develop", "done"):
                    _move_rework(verb, iw["id"], "Garrett", None, "claude/test", None, "built", md, ledger)
                ident = assemble(md)["fleet"]["Sparrow"].get("identity") or {}
                if ident.get("vibe") != "Loud and proud" or ident.get("controls") != ["one-stick", "gyro"]:
                    problems.append(f"done did not write the identity: {ident}")
        except AtlasError as e:
            problems.append(f"an identity rework was refused: {e}")
        try:
            propose_rework("Sparrow", {"vessel": {"controls": "telepathy"}}, "Claude", model_dir=md, ledger=ledger)
            problems.append("MISSED  an identity rework with a control scheme rework.yaml does not list")
        except AtlasError as e:
            print(f"  refused  an identity rework with a control scheme rework.yaml does not list: {e}")
        errs = validate(assemble(md))
        if errs:
            problems.append(f"the model is invalid after the rework walk: {errs[0]}")
    for p in problems:
        print(f"  {p}")
    if problems:
        print("self-test: the lifecycle walk failed")
        return 1
    print(f"self-test: lifecycle walk ok ({lid}: proposed -> planned -> building -> now)")
    return 0


# -------------------------------------------------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="validate and fail if model.json is stale")
    sub = ap.add_subparsers(dest="cmd")
    b = sub.add_parser("build", help="validate and write model.json")
    b.add_argument("--html", type=Path, help="also write the page here")
    sub.add_parser("report", help="drift report")
    i = sub.add_parser("import", help="split a published page's model into YAML (one-off)")
    i.add_argument("page", type=Path)
    sub.add_parser("self-test", help="negative controls")
    ide = sub.add_parser("idea", help="brainstorm: a new item of product work in any area (Proposed only)")
    ide.add_argument("target", help="the new item's id")
    ide.add_argument("--area", required=True)
    ide.add_argument("--name", required=True)
    ide.add_argument("--note", required=True, help="the proposal: what to make and why")
    ide.add_argument("--is", dest="is_", help="one line on what it is; defaults to the note")
    ide.add_argument("--src", help="where it came from (a doc path, a note, a date)")
    ide.add_argument("--by", required=True)
    ap_ = sub.add_parser("apply", help="apply the moves decided on the map (a JSON list exported from `decisions`)")
    ap_.add_argument("file", type=Path)
    pr = sub.add_parser("propose-rework", help="brainstorm: a vessel rework (an edit of its ability matrix)")
    pr.add_argument("vessel")
    pr.add_argument("--changes", required=True, help='JSON {element, game:<Asset> or vessel: {field: new value}}; fields, game_fields and vessel_fields in model/rework.yaml')
    pr.add_argument("--title", default="")
    pr.add_argument("--why", default="")
    pr.add_argument("--by", required=True)
    ga = sub.add_parser("gather", help="the steward's input: turn the map's exported database into an apply list")
    ga.add_argument("folder", type=Path, help="where ArtifactData saved requests/, decisions/, applied/, notes/, verdicts/")
    ga.add_argument("--names", type=Path, help="JSON {person id: name} from ArtifactData profiles")
    ga.add_argument("--out", type=Path, required=True)
    ga.add_argument("--only", action="append", default=[], help="keep only entries for this item (its id or target; "
                    "repeatable): a live run started from the atlas applies its one item at once (LIVE_RUNS.md)")
    for verb, what in (("propose", "brainstorm: write a loop's Proposed layer"),
                       ("plan", "planning: graduate the proposal (or --hole N's fill) to Planned"),
                       ("develop", "development (enact): graduate to Current by opening a build order"),
                       ("enact", "the same step as develop: graduate to Current by opening a build order"),
                       ("start", "a build order is being built (--branch)"),
                       ("done", "the game has it: rewrite Current, close the build order"),
                       ("drop", "drop a proposal or build order (--why)")):
        m = sub.add_parser(verb, help=what)
        m.add_argument("target", help="a loop or item id, a proposal P<n>, or a vessel rework rw-<id>")
        m.add_argument("--by", required=True, help="who decided it (a person, or Claude for propose)")
        m.add_argument("--note", help="the text; defaults to the layer below's")
        m.add_argument("--hole", type=int, help="plan: graduate this hole's fill (0-based)")
        m.add_argument("--status", default="built", choices=["built", "part", "signed"], help="done: Current's status")
        m.add_argument("--branch", help="start/done: the branch")
        m.add_argument("--why", help="drop: the reason")
    args = ap.parse_args(argv)
    if args.cmd == "enact":  # the glossary's word for develop (Docs/LoopAtlas/GLOSSARY.md)
        args.cmd = "develop"

    try:
        if args.cmd == "import":
            do_import(args.page)
            print(f"imported {args.page} into {MODEL_DIR.relative_to(REPO)} and {TEMPLATE.relative_to(REPO)}")
            args.cmd = "build"
            args.html = None
        if args.cmd == "self-test":
            return self_test()
        if args.cmd == "idea":
            print(new_item(args.target, args.area, args.name, args.note, args.by, src=args.src, is_=args.is_))
            args.cmd, args.html = "build", None
        if args.cmd == "propose-rework":
            print(propose_rework(args.vessel, json.loads(args.changes), args.by, title=args.title, why=args.why))
            args.cmd, args.html = "build", None
        if args.cmd == "gather":
            names = json.loads(args.names.read_text(encoding="utf-8")) if args.names else {}
            todo, hand = gather(args.folder, names, assemble(), read_ledger())
            if args.only:
                keep = set(args.only)
                todo = [t for t in todo if t["id"] in keep or t.get("target") in keep]
                hand = [h for h in hand if any(k in h for k in keep)]
            args.out.write_text(json.dumps(todo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"{len(todo)} to apply -> {args.out}")
            for h in hand:
                print(f"  by hand: {h}")
            return 0
        if args.cmd == "apply":
            results = apply_decisions(json.loads(args.file.read_text(encoding="utf-8")))
            print(json.dumps(results, ensure_ascii=False, indent=1))
            if not any(r["ok"] and not r.get("skipped") for r in results):
                return 0 if all(r["ok"] for r in results) else 1
            args.cmd, args.html = "build", None
        if args.cmd in ("propose", "plan", "develop", "start", "done", "drop"):
            if args.cmd in ("plan", "develop", "done") and args.by.lower() == "claude":
                raise AtlasError(f"'{args.cmd}' is a person's decision; Claude only proposes (PROCESS.md)")
            print(move(args.cmd, args.target, args.by, note=args.note, hole=args.hole, status=args.status,
                       branch=args.branch, why=args.why))
            args.cmd, args.html = "build", None
        model = assemble()
        errors = validate(model)
        if errors:
            print(f"loop_atlas: {len(errors)} problem(s) in the model:")
            for e in errors:
                print(f"  {e}")
            return 1
        if args.cmd == "report":
            for line in report(model):
                print(line)
            return 0
        text = model_json_text(model)
        board = board_text(model, read_ledger())
        genes_md = genes_text(model)
        if args.check or args.cmd is None:
            current = MODEL_JSON.read_text(encoding="utf-8") if MODEL_JSON.exists() else ""
            if current != text:
                print(f"loop_atlas: {MODEL_JSON.relative_to(REPO)} is stale; run python3 Tools/Build/loop_atlas.py build")
                return 1
            if (BOARD.read_text(encoding="utf-8") if BOARD.exists() else "") != board:
                print(f"loop_atlas: {BOARD.relative_to(REPO)} is stale; run python3 Tools/Build/loop_atlas.py build")
                return 1
            if (GENES_MD.read_text(encoding="utf-8") if GENES_MD.exists() else "") != genes_md:
                print(f"loop_atlas: {GENES_MD.relative_to(REPO)} is stale; run python3 Tools/Build/loop_atlas.py build")
                return 1
            stale = vessel_rework.orders_stale(model)
            if stale:
                print(f"loop_atlas: rework work orders are stale ({', '.join(stale)}); run python3 Tools/Build/loop_atlas.py build")
                return 1
            render_page(model)  # the template still takes the model
            print(f"loop_atlas: model valid ({len(model['nodes'])} loops, {len(model['edges'])} edges, "
                  f"{len(model['fleet'])} vessels) and model.json up to date")
            return 0
        MODEL_JSON.write_text(text, encoding="utf-8")
        BOARD.write_text(board, encoding="utf-8")
        GENES_MD.write_text(genes_md, encoding="utf-8")
        vessel_rework.write_orders(model)
        print(f"wrote {MODEL_JSON.relative_to(REPO)}, {BOARD.relative_to(REPO)} and {GENES_MD.relative_to(REPO)}")
        if args.html:
            args.html.write_text(render_page(model), encoding="utf-8")
            print(f"wrote {args.html}")
        return 0
    except AtlasError as e:
        print(f"loop_atlas: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
