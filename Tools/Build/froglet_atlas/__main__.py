"""Froglet Atlas build: run every view generator, validate, write Docs/LoopAtlas/views-out/.

  python3 Tools/Build/froglet_atlas build [--only a,b] [--html DIR] [--web DIR] [--keep-going]
  python3 Tools/Build/froglet_atlas check            # validate every view, write nothing
  python3 Tools/Build/froglet_atlas list             # views, sizes, lenses
  python3 Tools/Build/froglet_atlas insights [--fresh] [--top N] [--group G]   # the top findings crossed from every view
  python3 Tools/Build/froglet_atlas fetch-history [--no-github]   # the committed history snapshot (People, Time, Worked on)
  python3 Tools/Build/froglet_atlas self-test        # the checks refuse what they must
  python3 Tools/Build/froglet_atlas terms [--write] [--strict]   # the glossary (Docs/LoopAtlas/glossary.yaml)
  python3 Tools/Build/froglet_atlas schemes [--write]  # colour schemes: the game's colour sets on every page
  python3 Tools/Build/froglet_atlas know DIR         # the dictionary's lookup files for a built site (web/KNOW.md)
  python3 Tools/Build/froglet_atlas music DIR        # the game's soundtrack for the website's player, in DIR/music/

Contract: Docs/LoopAtlas/VIEWS.md. Words: Docs/LoopAtlas/GLOSSARY.md. How to add a view, lens, workbench or tool:
Docs/LoopAtlas/CONTRIBUTING.md.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import importlib.util
import json
import re
import shutil
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import froglet_atlas as fa  # noqa: E402

CODE_PREFIXES = ("d:", "f:", "t:", "m:", "n:", "o:", "v:", "s:", "img:", "L:", "code")
# a merged PR or a commit no view holds still resolves: the page opens it on GitHub (the PR cache is local-only)
LINKED_OUT = ("pr:", "commit:")
SHARD_OVER = 12_000_000  # bytes of JSON above which a view is sharded


# ---------------------------------------------------------------------------------------------------------------
# generators
def generators(only: set[str] | None):
    for path in sorted((HERE / "views").glob("*.py")):
        if path.name.startswith("_"):
            continue
        if only and path.stem not in only:
            continue
        spec = importlib.util.spec_from_file_location(f"froglet_atlas.views.{path.stem}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        yield path.stem, mod


def snapshot_views(only: set[str] | None):
    """Ready-made views dropped in Docs/LoopAtlas/views-in/<source>/view.json (+ records.json)."""
    for vj in sorted(fa.VIEWS_IN.glob("*/view.json")):
        man = json.loads(vj.read_text())
        if only and man["id"] not in only:
            continue
        v = fa.View(man["id"], man["name"], man["root"], blurb=man.get("blurb", ""), order=man.get("order", 80),
                    kinds=man.get("kinds"), status=man.get("status"), rels=man.get("rels"), lens=man.get("lens"),
                    src=man.get("src") or [fa.ATLAS.name + "/views-in/" + vj.parent.name])
        recs = json.loads((vj.parent / man.get("records", "records.json")).read_text())
        v.records = recs
        for lf in sorted((vj.parent / "lenses").glob("*.json")) if (vj.parent / "lenses").exists() else []:
            v.lenses.append(json.loads(lf.read_text()))
        yield v


def run(only=None, keep_going=False) -> list[fa.View]:
    ctx = fa.Ctx()
    views: list[fa.View] = []
    for name, mod in generators(only):
        t0 = time.time()
        try:
            out = mod.build(ctx)
        except Exception:
            print(f"  {name}: FAILED", file=sys.stderr)
            traceback.print_exc()
            if not keep_going:
                raise SystemExit(1)
            continue
        out = out if isinstance(out, list) else [out]
        for v in out:
            if v is None:
                continue
            views.append(v)
            print(f"  {v.id:<10} {len(v.records):>7} records  {len(v.lenses)} lenses  ({time.time() - t0:.1f}s)")
    seen = {v.id for v in views}
    for v in snapshot_views(only):
        if v.id in seen:
            print(f"  {v.id}: a generator and a snapshot both make this view; the generator wins", file=sys.stderr)
            continue
        views.append(v)
        print(f"  {v.id:<10} {len(v.records):>7} records  (snapshot)")
    return sorted(views, key=lambda v: (v.order, v.id))


# ---------------------------------------------------------------------------------------------------------------
# validation
def validate(v: fa.View) -> list[str]:
    errs: list[str] = []
    if v.external:
        return errs
    R = v.records
    if v.root not in R:
        return [f"{v.id}: root {v.root} has no record"]
    if "p" in R[v.root]:
        errs.append(f"{v.id}: root {v.root} has a parent")
    for id, r in R.items():
        if not isinstance(id, str) or not fa.ID_RE.match(id):
            errs.append(f"{v.id}: bad id {id!r}")
        bad = set(r) - fa.RECORD_KEYS
        if bad:
            errs.append(f"{v.id}: {id} has unknown keys {sorted(bad)}")
        if not isinstance(r.get("k"), str) or not isinstance(r.get("n"), str):
            errs.append(f"{v.id}: {id} needs string k and n")
        p = r.get("p")
        if p is not None and (p not in R or id not in R[p].get("c", [])):
            errs.append(f"{v.id}: {id} names parent {p} which does not hold it")
        for c in r.get("c", []):
            if c not in R:
                errs.append(f"{v.id}: {id} holds {c} which has no record")
            elif R[c].get("p") != id:
                errs.append(f"{v.id}: {id} holds {c} whose parent is {R[c].get('p')}")
        if len(set(r.get("c", []))) != len(r.get("c", [])):
            errs.append(f"{v.id}: {id} holds a child twice")
        if "ly" in r and r["ly"] not in fa.LAYERS:
            errs.append(f"{v.id}: {id} layer {r['ly']!r} is not one of {sorted(fa.LAYERS)}")
        if "t" in r and not (isinstance(r["t"], list) and len(r["t"]) == 2):
            errs.append(f"{v.id}: {id} t must be [start, end]")
        if "m" in r and not all(isinstance(x, (int, float)) for x in r["m"].values()):
            errs.append(f"{v.id}: {id} m values must be numbers")
        for name, lst in r.get("r", {}).items():
            if not isinstance(lst, list) or not all(isinstance(x, str) for x in lst):
                errs.append(f"{v.id}: {id} relation {name} must be a list of ids")
        if "x" in r and not all(isinstance(x, str) for x in r["x"]):
            errs.append(f"{v.id}: {id} x must be ids")
        for name, notes in r.get("rn", {}).items():
            if len(notes) != len(r.get("r", {}).get(name, [])):
                errs.append(f"{v.id}: {id} rn.{name} needs one note per item of r.{name}")
        if "who" in r and not all(isinstance(x, str) and x.startswith("P:") for x in r["who"]):
            errs.append(f"{v.id}: {id} who must be P: ids")
    # reachability
    seen, stack = set(), [v.root]
    while stack:
        n = stack.pop()
        if n in seen:
            errs.append(f"{v.id}: {n} is reached twice (a cycle in c)")
            continue
        seen.add(n)
        stack.extend(c for c in R[n].get("c", []) if c in R)
    lost = [i for i in R if i not in seen]
    if lost:
        errs.append(f"{v.id}: {len(lost)} records not under the root, e.g. {lost[:3]}")
    for lens in v.lenses:
        if not lens.get("id") or not isinstance(lens.get("values"), dict):
            errs.append(f"{v.id}: lens without id or values")
        elif lens.get("kind", "number") == "number" and not all(
                isinstance(x, (int, float)) for x in lens["values"].values()):
            errs.append(f"{v.id}: lens {lens['id']} has non-numeric values")
        elif lens.get("kind") == "category":
            if not all(isinstance(x, str) for x in lens["values"].values()):
                errs.append(f"{v.id}: category lens {lens['id']} has a value that is not a name")
            from froglet_atlas.schemes import CATEGORY  # noqa: PLC0415
            fams = set(CATEGORY)
            for c in lens.get("categories") or []:
                if not isinstance(c, dict) or not c.get("name"):
                    errs.append(f"{v.id}: category lens {lens['id']} lists a category without a name")
                elif c.get("family") and c["family"] not in fams:
                    errs.append(f"{v.id}: category lens {lens['id']}: family {c['family']!r} is not in the colour set "
                                f"({', '.join(sorted(fams))})")
    return errs


def link_views(views: list[fa.View]) -> tuple[dict, int]:
    """Write cross-view reverse relations; return xref and the count of unresolved relation targets."""
    owner: dict[str, list[str]] = {}
    for v in views:
        if v.external:
            continue
        for id in v.records:
            if not id.startswith("bucket:"):
                owner.setdefault(id, []).append(v.id)
    # an `x` twin (GM:Joust for G:Joust) resolves to the view of the record that names it, unless something holds it
    twin = {}  # (view, x twin) -> the record id that names it
    for v in views:
        if v.external:
            continue
        for id, r in v.records.items():
            for x in r.get("x", []):
                if x not in owner and not x.startswith(CODE_PREFIXES):
                    owner.setdefault("~" + x, []).append(v.id)
                    twin[(v.id, x)] = id
    for k in [k for k in owner if k.startswith("~")]:
        owner.setdefault(k[1:], owner.pop(k))
    byid = {v.id: v for v in views}
    twin = {(v.id, x): id for v in views if not v.external for id, r in v.records.items() for x in r.get("x", [])}
    unresolved = 0
    for v in views:
        if v.external:
            continue
        for id, r in list(v.records.items()):
            for name, lst in list(r.get("r", {}).items()):
                back = fa.REVERSE.get(name)
                if name == "loops" and not id.startswith(CODE_PREFIXES):
                    # code names its loops and a loop lists that code (`code`); anything else that names a loop lands
                    # on the loop under the view it comes from ("@players" reads "In Players"), or not at all when the
                    # view says so (the Loops view sums persona steps up itself)
                    back = getattr(v, "loops_back", "@" + v.id)
                for t in lst:
                    holders = owner.get(t)
                    if id.startswith("bucket:") and holders:
                        continue  # a group is never cross-linked: no reverse onto a real record points at it
                    if not holders:
                        if not t.startswith(CODE_PREFIXES + LINKED_OUT):
                            unresolved += 1
                        continue
                    if not back:
                        continue
                    for hv in holders:
                        if hv == v.id:
                            continue
                        tid = t if t in byid[hv].records else twin.get((hv, t))
                        if tid is None or tid == id:
                            continue
                        tr = byid[hv].records[tid].setdefault("r", {}).setdefault(back, [])
                        if id not in tr:
                            tr.append(id)
    return owner, unresolved


NEAR_K, NEAR_HUB, NEAR_MIN_SHARED = 3, 300, 2


def near_links(views: list[fa.View], xref: dict, scores: dict | None = None) -> int:
    """Write `near` ("Closest across sources") onto every record: the few records in OTHER views it shares the most
    specific neighbours with (Adamic-Adar over every relation and `x` twin, hubs over NEAR_HUB links skipped), so a
    card leads to the most related thing in another medium even when no session linked the two. Returns the count."""
    import math
    adj: dict[str, set] = {}
    home: dict[str, str] = {}
    for v in views:
        if v.external:
            continue
        for id, r in v.records.items():
            if id.startswith("bucket:"):
                continue
            home.setdefault(id, v.id)
            for name, lst in r.get("r", {}).items():
                if name == "near":
                    continue
                for t in lst:
                    if t in xref and t != id and not t.startswith("bucket:"):
                        adj.setdefault(id, set()).add(t)
                        adj.setdefault(t, set()).add(id)
            for t in r.get("x", []):
                if t in xref and t != id:
                    adj.setdefault(id, set()).add(t)
                    adj.setdefault(t, set()).add(id)
    weight = {n: 1 / math.log(len(s) + 1) for n, s in adj.items() if 2 <= len(s) <= NEAR_HUB}
    added = 0
    for v in views:
        if v.external:
            continue
        for id, r in v.records.items():
            mine = adj.get(id)
            if not mine:
                continue
            score: dict[str, float] = {}
            shared: dict[str, int] = {}
            for n in mine:
                w = weight.get(n)
                if not w:
                    continue
                for b in adj[n]:
                    if b == id or b in mine or b not in weight or b in r.get("x", ()) or home.get(b, v.id) == v.id:
                        continue
                    score[b] = score.get(b, 0) + w
                    shared[b] = shared.get(b, 0) + 1
            best = sorted((b for b in score if shared[b] >= NEAR_MIN_SHARED), key=lambda b: (-score[b], b))[:NEAR_K]
            if best:
                r.setdefault("r", {})["near"] = best
                if scores is not None:
                    for b in best:
                        scores[(id, b)] = round(score[b], 3)
                added += 1
    return added


def code_loop_links() -> dict:
    """L: id -> the code ids the Code Atlas links to it (its `code` relation), read once from the shards."""
    idx_p = fa.ATLAS / "code-out" / "index.json"
    if not idx_p.exists():
        return {}
    idx = json.loads(idx_p.read_text())
    out = {}
    for i in range(idx.get("shards", 0)):
        f = fa.ATLAS / "code-out" / "shards" / (idx.get("shardFile", "{n}.gz.txt").replace("{n}", f"{i:03d}"))
        try:
            d = json.loads(gzip.decompress(base64.b64decode(f.read_text())))
        except (OSError, ValueError):
            continue
        for k, r in d.items():
            if k.startswith("L:") and r.get("r", {}).get("code"):
                out[k] = r["r"]["code"]
    return out


def lift_lenses(views: list[fa.View], code_links: dict) -> int:
    """Give every record that names code (a `path`, a `code` relation, an `x` twin, or the Code Atlas's links for a
    loop) the sum of a path-keyed lens over that code, so git- or size-based lenses reach loops, vessels, games and
    docs. A record that already has its own value keeps it. Returns how many values were added."""
    added = 0
    recs = [(v, id, r) for v in views if not v.external for id, r in v.records.items()]
    for v in views:
        for lens in v.lenses:
            vals = lens["values"]
            if lens.get("kind", "number") != "number" or not vals:
                continue
            pathy = sum(1 for k in vals if k[:2] in ("f:", "d:"))
            if pathy < len(vals) * 0.5:
                continue
            by = lens.get("by")
            new, newby = {}, {}
            for _, id, r in recs:
                if id in vals:
                    continue
                cands = []
                if r.get("path"):
                    cands += ["f:" + r["path"].strip("/"), "d:" + r["path"].strip("/")]
                cands += r.get("x", [])
                cands += r.get("r", {}).get("code", [])
                for x in [id] + r.get("x", []):
                    cands += code_links.get(x, [])
                seen, tot, split = set(), 0.0, {}
                for c in cands:
                    if c in seen or c not in vals:
                        continue
                    seen.add(c)
                    tot += vals[c]
                    if by and c in by:
                        for pk, pv in by[c].items():
                            split[pk] = split.get(pk, 0) + pv
                if seen:
                    new[id] = round(tot, 3)
                    if split:
                        newby[id] = {k: round(x, 3) for k, x in split.items()}
            vals.update(new)
            if by is not None and newby:
                by.update(newby)
            lens["lifted"] = len(new)
            added += len(new)
    return added


# ---------------------------------------------------------------------------------------------------------------
# writing
def fnv1a(s: str) -> int:
    h = 0x811C9DC5
    for b in s.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


WB_FIELD_KEYS = {"id", "label", "from", "pick", "long", "choices"}


def workbenches(path: Path | None = None) -> dict:
    """Docs/LoopAtlas/model/workbenches.yaml, checked: what a card can do (the action bar, and the workbenches)."""
    import yaml
    path = path or fa.ATLAS / "model" / "workbenches.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    seen = set()
    for sk in data.get("skills") or []:
        re.compile(sk.get("match", ""))
        if not sk.get("use") or not all(str(u).startswith("/") for u in sk["use"]):
            raise ValueError(f"workbenches.yaml: a skills entry needs use: [/skill, ...]: {sk}")
    for a in data.get("actions") or []:
        if not a.get("id") or not a.get("label"):
            raise ValueError(f"workbenches.yaml: an action needs id and label: {a}")
    for w in data.get("workbenches") or []:
        wid = w.get("id", "")
        if not re.fullmatch(r"[a-z][a-z0-9-]*", wid) or wid in seen:
            raise ValueError(f"workbenches.yaml: bad or repeated id {wid!r}")
        seen.add(wid)
        f = w.get("for") or {}
        if not (f.get("ids") or f.get("kinds")):
            raise ValueError(f"workbenches.yaml: {wid} needs for.ids or for.kinds")
        if f.get("ids"):
            re.compile(f["ids"])
        if f.get("not"):  # ids the workbench never matches, even when its kinds do (the lore workbench and loop places)
            re.compile(f["not"])
        if not w.get("opens") and not w.get("fields"):
            raise ValueError(f"workbenches.yaml: {wid} needs opens or fields")
        if w.get("fields"):
            areas = {x["id"] for x in (yaml.safe_load((fa.ATLAS / "model" / "items.yaml").read_text()) or {}).get("areas", [])}
            if w.get("area") not in areas:
                raise ValueError(f"workbenches.yaml: {wid} writes an idea, so it needs an items.yaml area")
            ids = set()
            for fl in w["fields"]:
                if set(fl) - WB_FIELD_KEYS or not isinstance(fl.get("id"), str):
                    raise ValueError(f"workbenches.yaml: {wid} field {fl}")
                ids.add(fl["id"])
            for key in ("title", "note", "prompt"):
                for name in re.findall(r"\{(\w+)\}", w.get(key, "")):
                    if name not in ids | {"name", "id", "path", "skills"}:
                        raise ValueError(f"workbenches.yaml: {wid} {key} names {{{name}}}, which no field fills")
    data["areas"] = [{k: a[k] for k in ("id", "name", "owner") if a.get(k)}
                     for a in (yaml.safe_load((fa.ATLAS / "model" / "items.yaml").read_text()) or {}).get("areas", [])]
    return data


SHELF_PAGE_OPENS = {"classic", "workbench"}


def shelves(path: Path | None = None) -> dict:
    """Docs/LoopAtlas/model/shelves.yaml, checked: how the view picker groups the views (and the atlas's other pages)."""
    import yaml
    path = path or fa.ATLAS / "model" / "shelves.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    seen, ids = set(), set()
    for sh in data.get("shelves") or []:
        sid = sh.get("id", "")
        if not re.fullmatch(r"[a-z][a-z0-9-]*", sid) or sid in ids or not sh.get("name"):
            raise ValueError(f"shelves.yaml: a shelf needs a new lower-case id and a name: {sid!r}")
        ids.add(sid)
        for vid in sh.get("views") or []:
            if vid in seen:
                raise ValueError(f"shelves.yaml: view {vid!r} is on two shelves")
            seen.add(vid)
        for pg in sh.get("pages") or []:
            op = str(pg.get("open", ""))
            if not pg.get("id") or not pg.get("name") or not (op in SHELF_PAGE_OPENS or re.fullmatch(r"[a-z0-9-]+\.html", op)):
                raise ValueError(f"shelves.yaml: a page needs id, name and open (a .html beside the page, classic or workbench): {pg}")
    return {"shelves": [{k: sh[k] for k in ("id", "name", "is", "views", "pages") if sh.get(k)} for sh in data.get("shelves") or []]}


def shelf_problems(views: list, data: dict | None = None) -> list[str]:
    """Views on no shelf, and a page copy (DEFAULT_SHELVES) that no longer matches shelves.yaml."""
    data = data or shelves()
    on = {v for sh in data["shelves"] for v in sh.get("views") or []}
    out = [f"shelves.yaml: view {v.id!r} is on no shelf, so the view picker shows it under More" for v in views if v.id not in on]
    tpl = (fa.ATLAS / "page" / "froglet.template.html").read_text(encoding="utf-8")
    m = re.search(r"const DEFAULT_SHELVES = (\{.*?\});\s*// end DEFAULT_SHELVES", tpl, re.S)
    if not m:
        out.append("page/froglet.template.html: DEFAULT_SHELVES is missing")
    elif json.loads(m.group(1)) != data:
        out.append("page/froglet.template.html: DEFAULT_SHELVES differs from model/shelves.yaml (copy the build's `shelves` into it)")
    return out


def write(views: list[fa.View], out: Path, xref: dict, guest: bool = False):
    if out.exists():
        shutil.rmtree(out)
    (out / "lenses").mkdir(parents=True)
    index = {"schema": fa.SCHEMA, "built": fa.now_iso(), "views": [], "lenses": [], "xref": {}}
    for v in views:
        d = out / v.id
        d.mkdir(parents=True, exist_ok=True)
        man = v.manifest()
        try:  # the view's keeper: what it was built from (Tools/Build/atlas_keeper.py, VIEWS.md 5.9)
            import atlas_keeper  # noqa: PLC0415
            kept = atlas_keeper.keeper_facts(v.id, v.src)
            if kept:
                man["kept"] = kept
        except ImportError:
            pass
        if v.external:
            man.update(v.external_meta)
            if v.external_meta.get("nodes"):
                man["count"] = v.external_meta["nodes"]
            man["records"] = v.external
        else:
            blob = json.dumps(v.records, separators=(",", ":"), ensure_ascii=False)
            if len(blob) > SHARD_OVER:
                n = max(2, len(blob) // 4_000_000)
                shards: list[dict] = [{} for _ in range(n)]
                for id, r in v.records.items():
                    shards[fnv1a(id) % n][id] = r
                (d / "shards").mkdir()
                for i, s in enumerate(shards):
                    raw = gzip.compress(json.dumps(s, separators=(",", ":"), ensure_ascii=False).encode(), 9)
                    (d / "shards" / f"{i:03d}.json.txt").write_text(base64.b64encode(raw).decode())
                man["records"] = {"shards": n, "file": f"views/{v.id}/shards/{{n}}.json.txt", "hash": "fnv1a32"}
            else:
                (d / "records.json").write_text(blob)
                man["records"] = f"views/{v.id}/records.json"
        (d / "view.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
        index["views"].append({k: man[k] for k in ("id", "name", "blurb", "root", "order", "count", "color")
                               if k in man} | {"file": f"views/{v.id}/view.json"})
        for lens in v.lenses:
            (out / "lenses" / f"{lens['id']}.json").write_text(json.dumps(lens, separators=(",", ":")))
            index["lenses"].append({"id": lens["id"], "name": lens["name"], "unit": lens.get("unit", ""),
                                    "kind": lens.get("kind", "number"), "view": v.id,
                                    "file": f"views/lenses/{lens['id']}.json", "count": len(lens["values"])})
    index["xref"] = {k: v for k, v in xref.items() if len(v) > 1 or True}
    try:  # what each kind of node shows at each zoom depth (model/depictions.yaml, VIEWS.md 5.10)
        from froglet_atlas import depict  # noqa: PLC0415
        index["depict"] = depict.page_rules()
    except (ValueError, OSError, ImportError) as e:
        print(f"depictions not written: {e}", file=sys.stderr)
    index["shelves"] = shelves()["shelves"]  # how the view picker groups the views (model/shelves.yaml)
    from froglet_atlas import guest as guest_build  # noqa: PLC0415  the map outside guests open (guest.py)
    if guest:
        index["shelves"] = guest_build.shelves(index["shelves"])
    from froglet_atlas.subjects import SUBJECTS  # the page groups a crowded circle by studio subject (froglet_atlas/subjects.py)
    index["subjects"] = [[slug, title, words] for slug, title, _, words in SUBJECTS]
    from froglet_atlas import findindex  # noqa: PLC0415  Find's index over every view (findindex.py, VIEWS.md 4.3)
    fx = findindex.build([(v.id, v.order, v.records) for v in views if not v.external and v.records])
    (out / findindex.FILE).write_text(findindex.encode(fx))
    index["find"] = f"views/{findindex.FILE}"
    from froglet_atlas import tour  # noqa: PLC0415  the first-run tour and the ? keys panel (model/tour.yaml)
    index["tour"] = guest_build.tour(tour.page_json(), {v.id for v in views})
    (out / "atlas.json").write_text(json.dumps(index, separators=(",", ":"), ensure_ascii=False))
    (out / "workbenches.json").write_text(json.dumps(workbenches(), separators=(",", ":"), ensure_ascii=False))
    from froglet_atlas import access  # noqa: PLC0415  who may do what (model/access.yaml, ACCESS.md)
    if not guest:  # the roster with Claude user ids stays off the guest map (guest.py)
        (out / "access.json").write_text(json.dumps(access.page_json(access.load()), separators=(",", ":"), ensure_ascii=False))
    # Amoebius test scenes for the cards' Test scenes section (the tests view's generator owns the catalogue)
    tests = sys.modules.get("froglet_atlas.views.tests")
    if tests is None:
        spec = importlib.util.spec_from_file_location("froglet_atlas.views.tests", Path(__file__).parent / "views" / "tests.py")
        tests = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tests)
    (out / "scenes.json").write_text(json.dumps(tests.scenes_json(fa.REPO), separators=(",", ":"), ensure_ascii=False))
    return index


# What a Guest never gets from the full site's views/ (Garrett 2026-12-11, web/PORT.md "Sensitive content"): the Tasks
# snapshot, For you and the roster. _guest/ holds only guest.WEB_GUEST_VIEWS, so none of these is ever copied; the
# names stay for the leak check.
WEB_GUEST_LEFT_OUT = ("tasks-data.json", "foryou", "access.json")


def write_web_guest(views: list, xref: dict, out: Path, html_dir: Path) -> list[str]:
    """The site's copy for Guests, html_dir/_guest/: only the views in guest.WEB_GUEST_VIEWS (Garrett 2026-12-12:
    guests see only Onboarding for now; Tadpoles and up see everything), written as the guest map writes them
    (guest.py), with their cross-references, shelves and tour steps, and know/ (the dictionary) built from it. The
    Worker serves it below Tadpole for every path that is not the page shell (web/server/src/index.js guestSafe).
    Strips `views` in place, so it runs last. Returns what leaked, as problems."""
    import tempfile  # noqa: PLC0415
    from froglet_atlas import guest as guest_build, know  # noqa: PLC0415
    g = html_dir / "_guest"
    if g.exists():
        shutil.rmtree(g)
    guest_build.strip(views, xref)
    guest_build.only(views, xref, guest_build.WEB_GUEST_VIEWS)
    with tempfile.TemporaryDirectory() as td:
        write(views, Path(td) / "views", xref, guest=True)
        aj = Path(td) / "views" / "atlas.json"
        idx = json.loads(aj.read_text(encoding="utf-8"))
        idx["shelves"] = guest_build.only_shelves(idx.get("shelves") or [], guest_build.WEB_GUEST_VIEWS)
        aj.write_text(json.dumps(idx, separators=(",", ":"), ensure_ascii=False))
        for f in ("workbenches.json", "scenes.json"):  # the workbenches and test scenes are for Tadpoles and up
            (Path(td) / "views" / f).unlink(missing_ok=True)
        shutil.copytree(Path(td) / "views", g / "views")
    try:
        know.write(g)
    except Exception as e:  # noqa: BLE001  as for the full site: the lookup API answers 503 without it
        print(f"_guest/know/ not written: {e}")
    bad = guest_build.web_guest_leaks(g)
    bad += [f"_guest/views/{n} is in the guest copy" for n in WEB_GUEST_LEFT_OUT if (g / "views" / n).exists()]
    for f in (g / "know").rglob("*.json") if (g / "know").is_dir() else []:
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if '"fy:' in txt or '"approval:' in txt or '"handoff:' in txt:
            bad.append(f"{f.relative_to(html_dir)} holds an fy:, approval: or handoff: id")
    n = sum(1 for f in g.rglob("*") if f.is_file())
    print(f"guest copy: {n} files in _guest/ ({sum(f.stat().st_size for f in g.rglob('*') if f.is_file()) / 1e6:.1f} MB),"
          f" views: {sorted(v.id for v in views)}")
    return bad


def copy_record_images(out: Path, html_dir: Path, shrink: int = 200) -> int:
    """Each record's pictures and mesh (`img`, `tx`, `mesh`) are copied beside the page."""
    n = 0
    for rj in out.glob("*/records.json"):
        try:
            recs = json.loads(rj.read_text())
        except ValueError:
            continue
        for r in recs.values() if isinstance(recs, dict) else []:
            for key in ("img", "mesh", "tx", "big"):
                n += _copy_pic(r.get(key) if isinstance(r, dict) else None, html_dir)
            if isinstance(r, dict) and r.get("vs"):  # a depiction's pictures, shrunk to what a node can show
                from froglet_atlas import depict  # noqa: PLC0415
                for pic in depict.pictures(r["vs"]):
                    n += _copy_pic(pic, html_dir, shrink=shrink)
    return n


BUNDLED = ("previews/", "meshes/", "portraits/", "scenes/")  # from previews-out, each folder sent as one bundle


def _copy_pic(img, html_dir: Path, shrink: int = 0) -> int:
    """icons/<path under Assets/> comes from the repo; previews/ and meshes/ from Tools/Build/asset_previews.py."""
    if not (isinstance(img, str) and img.startswith(("icons/", "pics/") + BUNDLED)) or ".." in img:
        return 0
    src = fa.REPO / "Assets" / img.split("/", 1)[1] if img.startswith(("icons/", "pics/")) else fa.ATLAS / "previews-out" / img
    dst = html_dir / img
    if not src.exists() or dst.exists():
        return 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    if shrink and img.startswith("pics/") and dst.suffix.lower() in (".png", ".jpg", ".jpeg"):
        try:  # card art and Hangar previews are up to 960 px; a node's crest is at most ~150 px
            from PIL import Image  # noqa: PLC0415
            with Image.open(src) as im:
                im = im.convert("RGBA")
                opaque = im.getchannel("A").getextrema()[0] == 255
                im.thumbnail((shrink, shrink) if opaque else (shrink * 4 // 5, shrink * 4 // 5))
                if opaque:  # card art and scenes: JPEG bytes under the same name (the bundle sniffs the type)
                    im.convert("RGB").save(dst, format="JPEG", quality=74, optimize=True)
                else:
                    im.quantize(colors=128, method=Image.Quantize.FASTOCTREE).save(dst, format="PNG", optimize=True)
                return 1
        except Exception:  # noqa: BLE001  fall back to the original file
            pass
    shutil.copyfile(src, dst)
    return 1


def bundle_previews(html_dir: Path) -> None:
    """previews/*.png -> previews.json (data URLs) and meshes/*.json -> meshes.json, keyed by their served path: the
    map artifact holds at most 512 files, so the ~550 asset previews ship as two files the page fetches when needed."""
    import base64
    import vessel_rework  # write_bundle: picture bundles past 80 split into parts
    pic = lambda f: ("data:image/jpeg;base64," if f.suffix == ".jpg" else "data:image/png;base64,") + \
        base64.b64encode(f.read_bytes()).decode()  # noqa: E731
    for folder, bundle, read in (("previews", "previews.json", pic), ("portraits", "portraits.json", pic),
                                 ("scenes", "scenes.json", pic), ("meshes", "meshes.json", lambda f: json.loads(f.read_text()))):
        root = html_dir / folder
        if not root.exists():
            continue
        out = {f"{folder}/{f.name}": read(f) for f in sorted(root.iterdir()) if f.is_file()}
        if folder == "meshes":  # mesh data, not pictures: one file
            (html_dir / bundle).write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
            files = [bundle]
        else:
            files = vessel_rework.write_bundle(html_dir, bundle, out)
        shutil.rmtree(root)
        print(f"bundled {len(out)} files into {bundle}" + (f" ({len(files)} parts)" if len(files) > 1 else ""))


PICS_PER_BUNDLE = 80


def bundle_pics(html_dir: Path) -> list[str]:
    """pics/ (the depictions' pictures) -> pics-<n>.json bundles of at most 80 data URLs each, listed in the page's
    views/atlas.json as `pics`. Small bundles: a file with hundreds of embedded pictures can't be reviewed, and then
    guests from outside the organisation can't open the map."""
    import base64
    root = html_dir / "pics"
    files = sorted(f for f in root.rglob("*") if f.is_file()) if root.exists() else []
    names = []
    for i in range(0, len(files), PICS_PER_BUNDLE):
        part = {}
        for f in files[i:i + PICS_PER_BUNDLE]:
            raw = f.read_bytes()
            mime = "image/jpeg" if raw[:3] == b"\xff\xd8\xff" else "image/png"
            part["pics/" + str(f.relative_to(root)).replace("\\", "/")] = f"data:{mime};base64," + base64.b64encode(raw).decode()
        name = f"pics-{i // PICS_PER_BUNDLE}.json"
        (html_dir / name).write_text(json.dumps(part, separators=(",", ":")), encoding="utf-8")
        names.append(name)
    shutil.rmtree(root, ignore_errors=True)
    aj = html_dir / "views" / "atlas.json"
    if names and aj.exists():
        idx = json.loads(aj.read_text(encoding="utf-8"))
        idx["pics"] = names
        aj.write_text(json.dumps(idx, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
        print(f"bundled {len(files)} depiction pictures into {len(names)} pics-<n>.json")
    return names


WEB_RUNTIME = '<script src="atlas-runtime.js"></script>'


def bundle_meshes_only(html_dir: Path) -> None:
    """The web build keeps previews/, portraits/ and scenes/ as files; only the thinned meshes stay one bundle, which
    the model viewer reads as one map (meshes.json)."""
    root = html_dir / "meshes"
    if root.exists():
        out = {f"meshes/{f.name}": json.loads(f.read_text()) for f in sorted(root.iterdir()) if f.is_file()}
        (html_dir / "meshes.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
        shutil.rmtree(root)
    pv = fa.ATLAS / "previews-out"
    for folder in ("previews", "portraits", "scenes"):  # pictures a record names that copy_record_images did not reach
        src = pv / folder
        if src.exists():
            shutil.copytree(src, html_dir / folder, dirs_exist_ok=True)


def write_web_extras(html_dir: Path, code: Path, model) -> None:
    """Everything the artifact could not hold: the classic loop map, the History explorer, the Code Atlas as real files, the
    page provider (web/runtime/atlas-runtime.js) loaded before every page's own script, and `web: true` in atlas.json."""
    sys.path.insert(0, str(HERE.parent))
    try:
        import loop_atlas  # noqa: PLC0415
        (html_dir / "loops.html").write_text(loop_atlas.render_page(model or loop_atlas.assemble()), encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        print(f"loops.html not written: {e}")
    if (fa.ATLAS / "history-out" / "history.json").exists():  # the History explorer (its own artifact on claude.ai)
        try:
            import history_atlas  # noqa: PLC0415
            history_atlas.page(html_dir / "history")
        except Exception as e:  # noqa: BLE001
            print(f"history/ not written: {e}")
    if code.exists():
        shutil.rmtree(html_dir / "code", ignore_errors=True)
        shutil.copytree(code, html_dir / "code")
    man = fa.REPO / "Docs/Pilots/art/scenes/scenes.json"  # pilot scenes at their painted size (the artifact took 480 px)
    if man.exists() and (html_dir / "scenes").exists():
        try:
            from PIL import Image  # noqa: PLC0415
            for word, sc in json.loads(man.read_text())["scenes"].items():
                src, dst = fa.REPO / sc["file"], html_dir / "scenes" / f"{word}.jpg"
                if src.exists() and dst.exists():
                    Image.open(src).convert("RGB").save(dst, "JPEG", quality=86)
        except Exception as e:  # noqa: BLE001  the 480 px stills stay
            print(f"full-size scenes not written: {e}")
    shutil.copyfile(fa.ATLAS / "web" / "runtime" / "atlas-runtime.js", html_dir / "atlas-runtime.js")
    for page in html_dir.glob("*.html"):
        t = page.read_text(encoding="utf-8")
        if WEB_RUNTIME not in t:
            i = t.lower().find("<head>")
            t = t[:i + 6] + "\n" + WEB_RUNTIME + t[i + 6:] if i >= 0 else WEB_RUNTIME + "\n" + t
            page.write_text(t, encoding="utf-8")
    aj = html_dir / "views" / "atlas.json"
    if aj.exists():
        idx = json.loads(aj.read_text(encoding="utf-8"))
        idx["web"] = True
        idx.pop("pics", None)
        aj.write_text(json.dumps(idx, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    app = fa.ATLAS / "web" / "app"  # the website front end (web/WEBSITE.md): /app/, reading the same views/ files
    if app.exists():
        shutil.rmtree(html_dir / "app", ignore_errors=True)
        shutil.copytree(app, html_dir / "app")
        idx = html_dir / "app" / "index.html"
        idx.write_text(idx.read_text(encoding="utf-8").replace('<meta name="atlas-base" content="">',
                                                               '<meta name="atlas-base" content="../">', 1), encoding="utf-8")
        try:  # the game's soundtrack for the website's player (froglet_atlas/music.py); the site works without it
            from froglet_atlas import music  # noqa: PLC0415
            music.write(html_dir / "app")
        except Exception as e:  # noqa: BLE001
            print(f"app/music not written: {e}")
    try:  # the dictionary: every record by id, the search index and the glossary for /api/find, /api/node, /mcp
        from froglet_atlas import know  # noqa: PLC0415
        know.write(html_dir)
    except Exception as e:  # noqa: BLE001  the site works without it; the lookup API answers 503
        print(f"know/ not written: {e}")
    files = [f for f in html_dir.rglob("*") if f.is_file()]
    big = [f for f in files if f.stat().st_size > 25 * 1024 * 1024]
    print(f"web site: {len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.0f} MB"
          + (f"; over 25 MiB (put these in R2, web/PORT.md): {[str(f.relative_to(html_dir)) for f in big]}" if big else ""))


def write_html(out: Path, html_dir: Path, web: bool = False):
    """The page and its data. web=True is the build for our own servers (web/PORT.md): no artifact limits, so every
    picture, preview and mesh is its own file at full size and nothing is bundled."""
    html_dir.mkdir(parents=True, exist_ok=True)
    tpl = fa.ATLAS / "page" / "froglet.template.html"
    shutil.copy(tpl, html_dir / "index.html")
    shutil.copy(fa.ATLAS / "page" / "start.js", html_dir / "start.js")  # Start in Claude, shared with vessels.html
    dst = html_dir / "views"
    if dst.exists() or dst.is_symlink():
        if dst.is_symlink():
            dst.unlink()
        else:
            shutil.rmtree(dst)
    shutil.copytree(out, dst)
    # the Tasks page (project management, moved from Notion; Docs/LoopAtlas/TASKS.md) and the snapshot it starts from
    shutil.copy(fa.ATLAS / "page" / "tasks.html", html_dir / "tasks.html")
    snap = fa.ATLAS / "views-in" / "tasks" / "tasks.json"
    if snap.exists():
        shutil.copyfile(snap, dst / "tasks-data.json")
    for old in ("previews", "meshes", "full", "portraits", "scenes", "pics"):  # bundled below; a stale folder must not be published by mistake
        shutil.rmtree(html_dir / old, ignore_errors=True)
    n = copy_record_images(out, html_dir, shrink=0 if web else 200)
    if n:
        print(f"copied {n} record pictures and meshes beside {html_dir / 'index.html'}")
    for stale in html_dir.glob("pics-*.json"):
        stale.unlink()
    if web:
        bundle_meshes_only(html_dir)
    else:
        bundle_previews(html_dir)
        bundle_pics(html_dir)
    pv = fa.ATLAS / "previews-out"  # the model viewer's full-detail bundles and material catalogue, as built
    if (pv / "full").exists():
        shutil.copytree(pv / "full", html_dir / "full")
    if (pv / "modelmats.json").exists():
        shutil.copyfile(pv / "modelmats.json", html_dir / "modelmats.json")
    code = fa.ATLAS / "code-out"
    try:  # the vessel workbench (edit a vessel's ability matrix, send reworks): Tools/Build/vessel_rework.py
        sys.path.insert(0, str(HERE.parent))
        import loop_atlas
        import vessel_rework
        model = loop_atlas.assemble()
        (html_dir / "vessels.html").write_text(vessel_rework.render_page(model), encoding="utf-8")
        vessel_rework.copy_icons(vessel_rework.page_data(model), html_dir)
        if web:  # the pictures stay files; an empty icons.json tells the pages to use each path as it is
            (html_dir / "icons.json").write_text("{}", encoding="utf-8")
        else:
            vessel_rework.bundle_icons(html_dir)
    except Exception as e:  # noqa: BLE001  the switcher still works without it
        print(f"vessels.html not written: {e}")
    try:  # the flow charts of the Planning view (the boards that replace FigJam): Tools/Build/froglet_atlas/flows.py
        from froglet_atlas import flows as flow_charts
        shutil.copy(fa.ATLAS / "page" / "flows.template.html", html_dir / "flows.html")
        try:
            fmodel = model
        except NameError:
            fmodel = None
        n = flow_charts.write_page(dst, model=fmodel)
        print(f"flows.html and {n} chart files under views/flows/")
    except Exception as e:  # noqa: BLE001
        print(f"flows.html not written: {e}")
    try:  # the Labs view's pages (Docs/LoopAtlas/labs/labs.yaml): every lab page kept in the repo, as labs/<id>.html
        from froglet_atlas import labs as lab_pages  # noqa: PLC0415
        lab_pages.publish(html_dir)
    except Exception as e:  # noqa: BLE001
        print(f"labs/ not written: {e}")
    if web:
        write_web_extras(html_dir, code, model if "model" in locals() else None)
    elif code.exists():  # the Code Atlas, copied and packed: the artifact holds at most 512 files (froglet_atlas/packs.py)
        from froglet_atlas import packs
        dc = html_dir / "code"
        if dc.is_symlink():
            dc.unlink()
        elif dc.exists():
            shutil.rmtree(dc)
        dc.mkdir()
        for name in ("index.json", "names.json"):
            if (code / name).exists():
                shutil.copyfile(code / name, dc / name)
        for sub in ("shards", "img", "views"):
            if (code / sub).is_dir():
                shutil.copytree(code / sub, dc / sub)
        packs.pack(html_dir, packs.GROUPS + packs.history_groups(html_dir))
    print(f"page: {html_dir / 'index.html'}  (publish index.html, vessels.html, tasks.html, flows.html, views/**, packs.json + packs/** + code/** if the code changed;"
          f" loops.html is `loop_atlas.py build --html`)")


# ---------------------------------------------------------------------------------------------------------------
def self_test() -> int:
    ok = True

    def expect(errs, word, what):
        nonlocal ok
        hit = any(word in e for e in errs)
        print(("  ok   " if hit else "  FAIL ") + what)
        ok &= hit

    from froglet_atlas import depict  # noqa: PLC0415  the depictions rule (model/depictions.yaml)
    expect(depict.check_rules({"sources": {}, "depict": [{"kind": "x", "layers": [{"show": "nope"}]}]}),
           "not listed under sources", "depictions: refuses a layer whose source is not declared")
    expect(depict.check_rules({"sources": {"own": "."}, "depict": [{"kind": "x", "layers": [{"show": "own", "at": "top"}]}]}),
           "at must be", "depictions: refuses an unknown place in the node")
    dv = fa.View("t", "T", "root")
    for i in range(5):
        dv.add(f"s{i}", "x", f"S{i}", "root", img="icons/same.png")
    dv.add("u", "x", "U", "root", img="icons/own.png")
    depict.apply([dv], {"sources": {"own": "."}, "depict": [{"kind": "x", "layers": [{"show": "own", "distinct": True}]}]})
    got = (dv.records["u"].get("vs") or {}).get("own") == "icons/own.png" and not (dv.records["s0"].get("vs") or {}).get("own")
    print(("  ok   " if got else "  FAIL ") + "depictions: a distinct layer keeps a record's own picture and drops one five records share")
    ok &= got
    dv = fa.View("t", "T", "root")  # distinct: 1 drops a picture two records share, but not from the one it is named after
    dv.add("Urchin", "x", "Urchin", "root", img="icons/Urchin Trail.png")
    dv.add("Grizzly", "x", "Grizzly", "root", img="icons/Urchin Trail.png")
    depict.apply([dv], {"sources": {"own": "."}, "depict": [{"kind": "x", "layers": [{"show": "own", "distinct": 1}]}]})
    got = (dv.records["Urchin"].get("vs") or {}).get("own") and not (dv.records["Grizzly"].get("vs") or {}).get("own")
    print(("  ok   " if got else "  FAIL ") + "depictions: a shared picture stays only on the record it is named after")
    ok &= got
    got = bool(depict._named_keys("lane:astroleague", {"n": "AstroLeague"})) and \
        depict._named_vessel("lane:guide", {"n": "Guide"}) is None and depict._named_vessel("x:y", {"n": "Arcade"}) is None
    print(("  ok   " if got else "  FAIL ") + "depictions: a container takes a vessel's picture only by its exact name")
    ok &= got
    v = fa.View("t", "T", "root")
    v.add("a", "x", "A", "root")
    v.records["a"]["zz"] = 1
    expect(validate(v), "unknown keys", "refuses an unknown key")
    v = fa.View("t", "T", "root")
    v.add("a", "x", "A", "root")
    v.records["root"]["c"].append("ghost")
    expect(validate(v), "has no record", "refuses a child with no record")
    v = fa.View("t", "T", "root")
    v.add("a", "x", "A", "root")
    v.add("b", "x", "B")
    expect(validate(v), "not under the root", "refuses a record off the tree")
    v = fa.View("t", "T", "root")
    v.add("a", "x", "A", "root", ly="maybe")
    expect(validate(v), "layer", "refuses an unknown layer")
    v = fa.View("t", "T", "root")
    v.add("a", "x", "A", "root", who=["Garrett"])
    expect(validate(v), "who must be", "refuses a person without P:")
    v = fa.View("t", "T", "root")
    v.add("a", "x", "A", "root")
    v.lens_add("l", "L", {"a": "big"})
    expect(validate(v), "non-numeric", "refuses a text value in a number lens")
    a, b = fa.View("a", "A", "ra"), fa.View("b", "B", "rb")
    a.add("P:X", "person", "X", "ra")
    b.add("L:y", "loop", "Y", "rb")
    b.rel("L:y", "by", "P:X")
    link_views([a, b])
    rev = "L:y" in a.records["P:X"].get("r", {}).get("did", [])
    print(("  ok   " if rev else "  FAIL ") + "writes the reverse relation into the other view")
    ok &= rev
    import tempfile
    from froglet_atlas import readabout, workedon  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "Docs").mkdir()
        (Path(td) / "Docs/SHARK.md").write_text("# Shark\n\nThe shark hunts.\n\n## Sound: AudioSystem\n\nIt plays.\n")
        dv = fa.View("docs", "Docs", "docs")
        dv.add("f:Docs/SHARK.md", "md", "Shark", "docs", path="Docs/SHARK.md")
        dv.add("s:Docs/SHARK.md#sound-audiosystem", "sec", "Sound: AudioSystem", "f:Docs/SHARK.md")
        gv = fa.View("fleet", "Fleet", "fleet")
        gv.add("V:Shark", "vessel", "Shark", "fleet")
        gv.add("sys:audio", "system", "Audio", "fleet", r={"code": ["f:Assets/Audio/AudioSystem.cs"]})
        readabout.apply([dv, gv], repo=Path(td))
        sr, ar = gv.records["V:Shark"], gv.records["sys:audio"]
        got = (sr.get("r", {}).get("read", [None])[0] == "f:Docs/SHARK.md" and sr["rn"]["read"][0] == "t:Shark"
               and "s:Docs/SHARK.md#sound-audiosystem" in ar.get("r", {}).get("read", [])
               and "V:Shark" in dv.records["f:Docs/SHARK.md"].get("r", {}).get("shapes", []) and not validate(gv))
        print(("  ok   " if got else "  FAIL ") + "read about it: a doc titled with a name comes first, a doc naming its code is found, the doc says what it shapes")
        ok &= got
    with tempfile.TemporaryDirectory() as td:  # a task reads the docs of what it is about; ties go to most mentions
        (Path(td) / "Docs").mkdir()
        (Path(td) / "Docs/SHARK.md").write_text("# Shark\n\nThe shark hunts.\n")
        (Path(td) / "Docs/REEF.md").write_text("# Reef notes\n\nSharkHunt once.\n\n## Later\n\nSharkHunt SharkHunt SharkHunt.\n")
        dv = fa.View("docs", "Docs", "docs")
        dv.add("f:Docs/SHARK.md", "md", "Shark", "docs", path="Docs/SHARK.md")
        dv.add("f:Docs/REEF.md", "md", "Reef notes", "docs", path="Docs/REEF.md")
        dv.add("s:Docs/REEF.md#later", "sec", "Later", "f:Docs/REEF.md")
        gv, tk = fa.View("fleet", "Fleet", "fleet"), fa.View("tasks", "Tasks", "tasks")
        gv.add("V:Shark", "vessel", "Shark", "fleet")
        gv.add("G:SharkHunt", "game", "SharkHunt", "fleet")
        tk.add("pm:1", "task", "Retest the ScriptableObject in Unity", "tasks", r={"worksOn": ["V:Shark"]})
        readabout.apply([dv, gv, tk], repo=Path(td))
        t1 = tk.records["pm:1"].get("r", {}).get("read", [])
        g1 = gv.records["G:SharkHunt"].get("r", {}).get("read", [])
        got = (t1[:1] == ["f:Docs/SHARK.md"] and tk.records["pm:1"]["rn"]["read"][0] == "v:Shark"
               and g1[:1] == ["s:Docs/REEF.md#later"])
        print(("  ok   " if got else "  FAIL ") + "read about it: a task gets the docs of what it is about; a tie goes to the most mentions")
        ok &= got
    from froglet_atlas import cards  # noqa: PLC0415
    cv = fa.View("games", "Games", "games", rels={"vessels": "Vessels"})
    cv.add("G:A", "game", "A", "games", r={"vessels": ["V:S"], "near": ["V:S", "L:x"], "insights": ["insight:i"],
                                           "read": ["f:D.md"], "builtBy": ["P:X"]}, rn={"read": ["t:A"], "builtBy": ["1 h"]})
    cards.apply([cv])
    cr = cv.records["G:A"]
    got = (list(cr["r"]) == ["builtBy", "read", "insights", "vessels", "near"] and cr["r"]["near"] == ["L:x"]
           and list(cr["rn"]) == ["builtBy", "read"] and not validate(cv))
    print(("  ok   " if got else "  FAIL ") + "card order: who worked on it and the docs first, weak links last and never a repeat")
    ok &= got
    tv = fa.View("tests", "Tests", "tests")
    tv.add("scene:A/I1", "scene", "A, I1", "tests", m={"signoffs": 1})
    tv.add("scene:A/I2", "scene", "A, I2", "tests")
    tv.add("qa:a", "qa", "QA a", "tests")
    gv2 = fa.View("games", "Games", "games")
    gv2.add("G:A", "game", "A", "games", r={"testedBy": ["scene:A/I1", "scene:A/I2", "qa:a"]})
    cards.apply([tv, gv2])
    line = dict(gv2.records["G:A"].get("f") or []).get("Tested by")
    got = line == "3 checks: 2 scenes, 1 QA item; 1 of 2 scenes flown"
    print(("  ok   " if got else "  FAIL ") + f"card order: a Tested by box gets a one-line summary ({line})")
    ok &= got
    pv, gm = fa.View("people", "People", "people"), fa.View("games", "Games", "games")
    pv.add("P:X", "person", "X", "people")
    pv.lens_add("effort-hours", "E", {"f:Assets/_Scenes/MinigameSharkHunt.unity": 3.0},
                by={"f:Assets/_Scenes/MinigameSharkHunt.unity": {"P:X": 3.0}})
    gm.add("G:SharkHunt", "game", "Shark Hunt", "games")
    workedon.apply([pv, gm], team={"x": "X", "xhandle": "X"})
    got = (pv.records["P:X"].get("r", {}).get("builtGames") == ["G:SharkHunt"]
           and gm.records["G:SharkHunt"].get("r", {}).get("builtBy") == ["P:X"] and not validate(pv))
    print(("  ok   " if got else "  FAIL ") + "worked on: a person's changed scene leads to the game card, and back")
    ok &= got
    pv, gm = fa.View("people", "People", "people"), fa.View("games", "Games", "games")
    pv.add("P:X", "person", "X", "people")
    f = "f:Assets/_Scenes/MinigameSharkHunt.unity"
    pv.lens_add("effort-hours", "E", {f: 9.0},
                by={f: {"P:X": 2.0, "P:xhandle": 2.0, "P:unattributed": 3.0, "P:someone": 1.0, "P:octo": 1.0}})
    gm.add("G:SharkHunt", "game", "Shark Hunt", "games")
    workedon.apply([pv, gm], team={"x": "X", "xhandle": "X"})
    g = gm.records["G:SharkHunt"]
    got = (g["r"]["builtBy"] == ["P:X"] and g["rn"]["builtBy"] == ["4.0 h"]
           and ["Others who worked on it", "other contributors (2), 2.0 h"] in g.get("f", []))
    print(("  ok   " if got else "  FAIL ") + "worked on: a GitHub login maps to its person, unattributed is dropped, the rest are other contributors")
    ok &= got
    from froglet_atlas import history_snapshot as hsnap  # noqa: PLC0415
    lz = {"effort": {"d:A/B": 2.0, "lane:x": 1.0}, "top": {"d:A": "Yash"}}
    lb = {"effort": {"f:A/B/c.cs": {"P:Yash": 1.5}, "d:A/B": {"P:Yash": 2.0}}}
    l2, b2 = hsnap.uncolumns(json.loads(json.dumps(hsnap.columns(lz, lb))))
    sv, tv = fa.View("people", "People", "people"), fa.View("tools", "Tools", "tools")
    tv.add("skill:ship", "skill", "/ship", "tools", r={"usedIn": ["pr:99999"]})
    got = (l2 == lz and b2 == lb and hsnap.stub_prs([sv, tv]) == 1 and "pr:99999" in sv.records
           and not validate(sv))
    print(("  ok   " if got else "  FAIL ") + "history snapshot: lenses survive the columns, a PR newer than the history gets a card")
    ok &= got
    good = fa.View("g", "G", "root")
    good.add("a", "x", "A", "root", m={"n": 1}, t=["2026-01-01", "2026-01-02"])
    clean = not validate(good)
    print(("  ok   " if clean else "  FAIL ") + "accepts a good view")
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        bad = Path(td) / "w.yaml"
        bad.write_text("workbenches:\n  - {id: x, for: {kinds: [a]}, area: art, fields: [{id: a}], note: '{b}'}\n")
        try:
            workbenches(bad)
            print("  FAIL refuses a workbench note naming a field nobody fills")
            ok = False
        except ValueError:
            print("  ok   refuses a workbench note naming a field nobody fills")
    try:
        workbenches()
        print("  ok   the committed workbenches.yaml passes")
    except ValueError as e:
        print("  FAIL the committed workbenches.yaml: " + str(e))
        ok = False
    ok &= clean
    from froglet_atlas import glossary as gl
    bad = {"groups": [{"id": "g", "name": "G"}], "terms": [
        {"id": "a", "term": "A", "group": "g", "is": "x", "see": ["ghost"]},
        {"id": "b", "term": "a", "group": "nope", "is": "y", "avoid": [["only one"]]}]}
    errs = gl.validate(bad)
    expect(errs, "not a term id", "glossary refuses a see to no term")
    expect(errs, "is the term of both", "glossary refuses one word for two terms")
    expect(errs, "is not in groups", "glossary refuses an unknown group")
    expect(errs, "avoid entries", "glossary refuses a malformed avoid")
    w = "Now" + " layer"  # split so the lint does not flag its own test
    rx = gl.avoid_rules({"terms": [{"avoid": [[w, "Current layer"]]}]})[0][0]
    hit = bool(rx.search(f"on the {w}")) and not rx.search(w.replace(" ", "")) and not rx.search(w + "s-x")
    print(("  ok   " if hit else "  FAIL ") + "glossary lint matches the phrase as whole words only")
    ok &= hit
    real = gl.validate(gl.load())
    print(("  ok   " if not real else "  FAIL ") + "the committed glossary is valid")
    ok &= not real
    # the Onboarding tree (Docs/Onboarding/concepts.yaml): its checks refuse what they must, and every concept's test
    # draws five different, answerable questions
    from froglet_atlas import onboarding as ob
    import random
    for good, what in ob.self_test():
        print(("  ok   " if good else "  FAIL ") + "onboarding " + what)
        ok &= good
    try:
        data = ob.load(fa.REPO / ob.SRC)
        tables = dict(data.get("tables") or {})
        tables.update(ob.built_tables(fa.Ctx(), data["concepts"]))
        bad = ob.check(data, tables)
        rnd = random.Random(7)
        for c in data["concepts"]:
            for _ in range(20 if c.get("test") else 0):
                qs = ob.draw(c, tables, rnd)
                if len(qs) < ob.PASS_N or any(q["answer"] not in q["options"] or len(set(q["options"])) != len(q["options"])
                                              for q in qs):
                    bad.append(f"{c['id']}: a drawn test was short or had a broken question")
                    break
    except (ValueError, OSError) as e:
        bad = [str(e)]
    print(("  ok   " if not bad else "  FAIL ") + "the committed Onboarding tree is sound and every test draws five"
          + ("" if not bad else ": " + "; ".join(bad[:5])))
    ok &= not bad
    from froglet_atlas import canon  # noqa: PLC0415
    bad = []
    try:
        c = canon.load()
        if canon.validate(c):
            bad.append("the committed canon does not validate: " + canon.validate(c)[0])
        import copy  # noqa: PLC0415
        broken = copy.deepcopy(c)
        broken["findings"].append({"id": "finding:x", "title": "x", "kind": "gap", "law": "law:nope", "severity": "low",
                                   "says": "x", "evidence": [{"id": "V:Squirrel"}], "targets": ["V:Squirrel"]})
        errs = canon.validate(broken)
        if not any("law:nope" in e for e in errs) or not any("evidence needs" in e for e in errs):
            bad.append("validate let an unknown law or undated evidence through")
        bare = copy.deepcopy(c)
        bare["findings"] = [f for f in bare["findings"] if f.get("check") != "element-grammar"]
        if not [o for o in canon.run_checks(bare)["element-grammar"] if not o["finding"]]:
            bad.append("with its findings removed, the element-grammar check reported nothing new")
        # ledger-duplicates: a twin that retired something is still live (found); a superseded twin is history (not)
        import tempfile  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "Docs/claude").mkdir(parents=True)
            twin = {"id": "P-x-01", "rule": "every prism leaves only through an active force never decay", "words": "",
                    "retired": "the old culler"}
            led = {"entries": [twin, dict(twin, id="P-x-02", retired="")]}
            (Path(tmp) / "Docs/claude/principles.json").write_text(json.dumps(led))
            if len(canon.check_ledger_duplicates(c, Path(tmp))) != 1:
                bad.append("ledger-duplicates missed two live twins (one with `retired` text)")
            led["entries"][1].update(superseded_by="P-x-01", superseded_how="merged")
            (Path(tmp) / "Docs/claude/principles.json").write_text(json.dumps(led))
            if canon.check_ledger_duplicates(c, Path(tmp)):
                bad.append("ledger-duplicates counted a superseded entry")
        # canon-ownership: a repo with the notice and clean canon is quiet; an open grant on lore is found
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "Docs/Lore").mkdir(parents=True)
            (Path(tmp) / "README.md").write_text("Story is Froglet's: Docs/Canon/OWNERSHIP.md")
            (Path(tmp) / "Docs/Lore/world.yaml").write_text("entries: []\n")
            if canon.check_canon_ownership(c, Path(tmp)):
                bad.append("canon-ownership flagged a clean repository")
            (Path(tmp) / "Docs/Lore/world.yaml").write_text("license: CC-BY-4.0\nentries: []\n")
            (Path(tmp) / "README.md").write_text("Code is MIT.")
            if len(canon.check_canon_ownership(c, Path(tmp))) != 2:
                bad.append("canon-ownership missed an open license on lore or a README without the notice")
    except (OSError, ValueError, KeyError) as e:
        bad.append(str(e))
    print(("  ok   " if not bad else "  FAIL ") + "canon: the committed canon validates, a broken finding is refused, "
          "an uncarried departure shows as new" + ("" if not bad else ": " + "; ".join(bad[:5])))
    ok &= not bad
    from froglet_atlas import insights  # noqa: PLC0415  findings crossed from every view (insights.py)
    gv = fa.View("games", "G", "games")
    gv.add("G:Toy", "game", "Toy", "games", st="listed", r={"vessels": ["V:No Such"]})
    lv = fa.View("loops", "L", "L:era")
    lv.add("L:toy", "loop", "Toy loop", "L:era", st="built")
    tv = [gv, lv]
    xr, _ = link_views(tv)
    iv = insights.apply(tv, xr)
    ids = [i for i, r in iv.records.items() if r["k"] == "insight"]
    got = (any(i.startswith("insight:dangling/") for i in ids) and any(i.startswith("insight:blind/") for i in ids)
           and any(i in (gv.records["G:Toy"].get("r") or {}).get("insights", []) for i in ids)
           and not validate(iv) and (iv.lenses and iv.lenses[0]["values"].get("G:Toy")))
    print(("  ok   " if got else "  FAIL ") + "insights: a seat on an unknown vessel dangles, an unmeasured built loop is "
          "blind, the card gets its Insights relation and the lens counts it")
    ok &= bool(got)
    fake = [insights.finding("blind", f"l{k}", "x", [f"L:{k}"], "y", 2, "blind") for k in range(6)]
    les = insights.det_lessons(fake)
    got = len(les) == 1 and les[0]["group"] == "lessons" and "skill:loop-atlas" in les[0]["nodes"] \
        and not insights.det_lessons(fake[:2])
    print(("  ok   " if got else "  FAIL ") + "insights: six findings of one kind make one lesson naming the skill to "
          "amend; two do not")
    ok &= bool(got)
    doc = ("Use `LiveThing`.\nThe old `GoneThing` (deleted 2026-10-16) did this.\n## 11. Decisions log\n`LoggedThing`\n"
           "## 12. Next\n```\n# not a heading\n```\n`StillLive`\n")
    kept = insights.living(doc)
    got = "LiveThing" in kept and "StillLive" in kept and "GoneThing" not in kept and "LoggedThing" not in kept
    print(("  ok   " if got else "  FAIL ") + "insights: a line that says its subject is gone and a log section are "
          "not dead ends; the rest of the doc still is")
    ok &= bool(got)
    from froglet_atlas import foryou  # noqa: PLC0415  the For you view (foryou.py)
    tm = fa.View("team", "T", "team")
    tm.add("P:Garrett", "person", "Garrett", "team")
    tm.add("lane:toy", "lane", "Toy", "team", x=["G:Toy"])
    tm.rel("lane:toy", "owner", "P:Garrett")
    ivw = fa.View("insights", "I", "insights")
    ivw.add("insight:t/a", "insight", "Toy is untested", "insights", m={"severity": 3}, r={"flags": ["G:Toy"]})
    ivw.add("insight:t/b", "insight", "Someone else's", "insights", m={"severity": 3}, r={"flags": ["G:Other"]})
    tv = [tm, ivw]
    xr, _ = link_views(tv)
    fyv = foryou.apply(tv, xr)
    card = fyv.records.get("fy:person/Garrett") or {}
    got = (not validate(fyv) and (card.get("r") or {}).get("insights") == ["insight:t/a"]
           and (card.get("r") or {}).get("owns") == ["lane:toy"] and "foryou" in xr.get("fy:person/Garrett", [])
           and fyv.order < min(v.order for v in tv if v.id != "foryou"))
    print(("  ok   " if got else "  FAIL ") + "for you: a person's card holds the insights on what they own (and not "
          "the others), what they own, and the view opens first")
    ok &= bool(got)
    from froglet_atlas import guest as guest_build, tour  # noqa: PLC0415  the guest build (guest.py)
    import tempfile  # noqa: PLC0415
    gt = fa.View("team", "T", "team")
    gt.add("P:Garrett", "person", "Garrett", "team", m={"queue": 1})
    gt.add("team/approvals", "group", "Approvals", "team")
    gt.add("approval:a1", "approval", "A change", "team/approvals")
    gt.add("team/handoffs", "group", "Hand-offs", "team")
    gt.add("handoff:h1", "handoff", "Toy: Caleb to Garrett", "team/handoffs")
    gt.rel("P:Garrett", "handoffs", "handoff:h1", reverse=False)
    gt.rel("P:Garrett", "queue", "approval:a1", reverse=False)
    gt.lens_add("approval-queue", "Approval entries", {"P:Garrett": 1})
    gt.lens = "approval-queue"
    gv = [gt]
    gx, _ = link_views(gv)
    foryou.apply(gv, gx)
    had_fy = any(v.id == "foryou" for v in gv)
    guest_build.strip(gv, gx)
    with tempfile.TemporaryDirectory() as td:
        write(gv, Path(td) / "views", gx, guest=True)
        leaked = guest_build.leaks(td)
        (Path(td) / "views" / "access.json").write_text("{}")
        caught = guest_build.leaks(td)
    gtour = guest_build.tour(tour.page_json(), {v.id for v in gv})
    got = (had_fy and not leaked and any("access.json" in e for e in caught)
           and not any(i.startswith(("fy:", "approval:", "handoff:")) for v in gv for i in v.records)
           and not any(i.startswith("fy:") for i in gx) and "queue" not in (gt.records["P:Garrett"].get("m") or {})
           and not gt.records["P:Garrett"].get("r") and not gt.lenses
           and not any(s.get("needs") == "foryou" for s in gtour["steps"]) and any(s.get("unless") for s in gtour["steps"])
           and not any("foryou" in sh["views"] for sh in guest_build.shelves(shelves()["shelves"])))
    print(("  ok   " if got else "  FAIL ") + "guest build: no For you view, fy: id, approval queue, hand-off or "
          "views/access.json, the tour's For you step is swapped for the views step, and the leak check sees access.json"
          + ("" if got else f": {leaked}"))
    ok &= bool(got)
    from froglet_atlas import findindex  # noqa: PLC0415
    bad = findindex.self_test()
    print(("  ok   " if not bad else "  FAIL ") + "find index: twins are one row homed where their kind lives, ids round-trip, no bodies"
          + ("" if not bad else ": " + "; ".join(bad)))
    ok &= not bad
    from froglet_atlas import packs  # noqa: PLC0415
    bad = packs.self_test()
    print(("  ok   " if not bad else "  FAIL ") + "packs: small files ship inside packs that read back byte for byte"
          + ("" if not bad else ": " + "; ".join(bad[:5])))
    ok &= not bad
    from froglet_atlas import tour  # noqa: PLC0415
    bad = tour.self_test()
    print(("  ok   " if not bad else "  FAIL ") + "tour: the first-run tour is 3 to 7 one-sentence steps, each on a control the page has"
          + ("" if not bad else ": " + "; ".join(bad[:5])))
    ok &= not bad
    from froglet_atlas import access  # noqa: PLC0415
    bad = access.self_test()
    print(("  ok   " if not bad else "  FAIL ") + "roles: the roster is sound, four core initiators, each role stops at its steps"
          + ("" if not bad else ": " + "; ".join(bad[:5])))
    ok &= not bad
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="froglet_atlas", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["access", "build", "canon", "check", "fetch-history", "insights", "labs", "list", "schemes", "self-test", "terms", "visuals", "know", "music"])
    ap.add_argument("who", nargs="?", help="access: one person, by name or id; know: the built site's folder")
    ap.add_argument("--write", action="store_true", help="terms: rewrite GLOSSARY.md from glossary.yaml; schemes: regenerate page/schemes.html and sync every page")
    ap.add_argument("--strict", action="store_true", help="terms: fail on any phrase to avoid; canon: fail on a departure no finding carries")
    ap.add_argument("--only", help="comma-separated view generators to run")
    ap.add_argument("--html", help="also write the page and its data into this folder")
    ap.add_argument("--web", help="write the site for our own servers into this folder (web/PORT.md): every file "
                                  "at full size, no bundles, the page provider loaded")
    ap.add_argument("--json", action="store_true", help="visuals: print the report as JSON")
    ap.add_argument("--fresh", action="store_true", help="insights: recompute instead of reading the last build")
    ap.add_argument("--top", type=int, default=25, help="insights: how many findings to print (0 = all)")
    ap.add_argument("--group", help="insights: only one kind of action (e.g. docs, promised, blind)")
    ap.add_argument("--no-github", action="store_true", help="fetch-history: reuse the PR cache, fetch no PRs")
    ap.add_argument("--guest", action="store_true", help="build: the map outside guests open (the claude.ai map): no For "
                    "you view, no views/access.json, no approval queues or hand-offs (froglet_atlas/guest.py). --web is always full")
    ap.add_argument("--keep-going", action="store_true", help="skip a generator that fails")
    ap.add_argument("--out", default=str(fa.OUT))
    a = ap.parse_args(argv)
    if a.guest and a.web:
        ap.error("--guest is for the claude.ai map (--html); the site for our own servers (--web) is always the full build")
    if a.cmd == "self-test":
        return self_test()
    if a.cmd == "labs":  # where every lab page lives (Docs/LoopAtlas/labs/labs.yaml) and which still need a home
        from froglet_atlas import labs as lab_pages  # noqa: PLC0415
        return lab_pages.report()
    if a.cmd == "access":
        from froglet_atlas import access
        return access.run(a.who)
    if a.cmd == "canon":
        from froglet_atlas import canon
        return canon.run(strict=a.strict)
    if a.cmd == "terms":
        from froglet_atlas import glossary
        return glossary.run(write=a.write, strict=a.strict)
    if a.cmd == "know":  # the dictionary's lookup files (know.py, web/KNOW.md) for a site already built
        from froglet_atlas import know  # noqa: PLC0415
        return know.main([a.who] if a.who else [])
    if a.cmd == "music":  # the game's soundtrack for the website's player (music.py, web/WEBSITE.md): DIR/music/
        from froglet_atlas import music  # noqa: PLC0415
        return music.main([a.who] if a.who else [])
    if a.cmd == "fetch-history":  # the committed history snapshot (history_snapshot.py): People, Time, Worked on
        from froglet_atlas import history_snapshot  # noqa: PLC0415
        return history_snapshot.run(github=not a.no_github)
    if a.cmd == "insights":
        from froglet_atlas import insights
        return insights.run(fresh=a.fresh, top=a.top, group=a.group, as_json=a.json, out=Path(a.out))
    if a.cmd == "schemes":
        from froglet_atlas import schemes
        return schemes.main(write=a.write)
    only = set(a.only.split(",")) if a.only else None
    t0 = time.time()
    views = run(only, a.keep_going)
    errs = [e for v in views for e in validate(v)]
    try:
        from froglet_atlas import access  # noqa: PLC0415
        acc = access.load()
        print(f"access.yaml: {len(acc['people'])} people, {len(acc['steps'])} steps")
    except (ValueError, OSError) as e:
        errs.append(str(e))
    try:
        from froglet_atlas import depict  # noqa: PLC0415
        dp = depict.load()
        print(f"depictions.yaml: {len(dp.get('depict') or [])} kinds, {len(dp.get('sources') or {})} sources")
    except (ValueError, OSError) as e:
        errs.append(str(e))
    try:
        wb = workbenches()
        print(f"workbenches.yaml: {len(wb.get('workbenches') or [])} workbenches, {len(wb.get('actions') or [])} card actions")
    except (ValueError, OSError) as e:
        errs.append(str(e))
    try:
        sh = shelves()
        print(f"shelves.yaml: {len(sh['shelves'])} shelves")
        errs += [p for p in shelf_problems(views, sh) if "DEFAULT_SHELVES" in p]
        for p in shelf_problems(views, sh):
            if "DEFAULT_SHELVES" not in p and not only:
                print("  WARN " + p)
    except (ValueError, OSError) as e:
        errs.append(str(e))
    try:
        from froglet_atlas import schemes  # noqa: PLC0415
        errs += schemes.check()
    except (ValueError, OSError) as e:
        errs.append(str(e))
    from froglet_atlas import history_snapshot  # noqa: PLC0415
    nstub = history_snapshot.stub_prs(views)
    if nstub:
        print(f"pull requests newer than the history: {nstub} small cards under People > Newer pull requests")
    errs += history_snapshot.check()
    xref, unresolved = link_views(views)
    for e in errs[:60]:
        print("  ERROR " + e, file=sys.stderr)
    if errs:
        print(f"{len(errs)} errors", file=sys.stderr)
        return 1
    print(f"{len(views)} views, {sum(len(v.records) for v in views)} records, "
          f"{sum(len(v.lenses) for v in views)} lenses, {unresolved} relation targets outside every view "
          f"({time.time() - t0:.1f}s)")
    if a.cmd == "check":
        from froglet_atlas import glossary, insights  # noqa: PLC0415
        iv = insights.apply(views, xref)
        ierr = validate(iv)
        for e in ierr[:20]:
            print("  ERROR " + e, file=sys.stderr)
        print(f"insights: {sum(1 for r in iv.records.values() if r['k'] == 'insight')} findings")
        from froglet_atlas import foryou  # noqa: PLC0415
        ferr = validate(foryou.apply(views, xref))
        ierr += ferr
        from froglet_atlas import tour  # noqa: PLC0415  the first-run tour's steps point at controls the page has
        terr = tour.check(tour.load())
        ierr += terr
        for e in terr:
            print("  ERROR " + e, file=sys.stderr)
        for e in ferr[:20]:
            print("  ERROR " + e, file=sys.stderr)
        # a skill that names a gone file, type or skill sends every session that loads it to a dead end: say so here,
        # where the author of the next skill edit runs the check (a warning; the Insights view keeps the full list)
        for id, r in sorted(iv.records.items()):
            if id.startswith("insight:skills/") and r.get("k") == "insight":
                do = next((f[1] for f in r.get("f", []) if len(f) > 1 and f[0] == "Do this"), "")
                print(f"  WARN skill dead end: {r['n']}" + (f" — {do}" if do else ""))
        return glossary.run() or (1 if ierr else 0)
    if a.cmd == "list":
        for v in views:
            print(f"  {v.order:>3} {v.id:<10} {v.name:<16} {len(v.records):>7}  {', '.join(l['id'] for l in v.lenses)}")
        return 0
    t1 = time.time()
    from froglet_atlas import depict  # noqa: PLC0415
    nd = depict.apply(views)
    print(f"depicted {nd} records: pictures by zoom depth ({time.time() - t1:.1f}s)")
    if a.cmd == "visuals":
        rep = depict.report(views)
        if a.json:
            print(json.dumps(rep, indent=1, ensure_ascii=False))
        else:
            depict.print_report(rep)
        return 0
    t1 = time.time()
    t2 = time.time()
    near_scores: dict = {}
    print(f"closest across sources on {near_links(views, xref, near_scores)} records ({time.time() - t2:.1f}s)")
    t2 = time.time()
    from froglet_atlas import insights  # noqa: PLC0415
    iv = insights.apply(views, xref, near_scores)
    ierr = validate(iv)
    if ierr:
        for e in ierr[:20]:
            print("  ERROR " + e, file=sys.stderr)
        return 1
    print(f"insights: {sum(1 for r in iv.records.values() if r['k'] == 'insight')} findings crossed from every view "
          f"({time.time() - t2:.1f}s)")
    n = lift_lenses(views, code_loop_links())
    print(f"lifted {n} lens values onto records that name code ({time.time() - t1:.1f}s)")
    t2 = time.time()
    from froglet_atlas import readabout, workedon  # noqa: PLC0415  shared passes over every view (VIEWS.md 4.1)
    ra = readabout.apply(views)
    print(f"read about it on {ra.get('records', 0)} records, this doc shapes on {ra.get('docs', 0)} docs "
          f"({time.time() - t2:.1f}s)")
    wo = workedon.apply(views)
    print(f"worked on: {wo.get('people', 0)} people, {wo.get('things', 0)} things with who worked on them")
    if a.guest:  # the map outside guests open: no For you, no approval queues or hand-offs (guest.py)
        from froglet_atlas import guest as guest_build  # noqa: PLC0415
        g = guest_build.strip(views, xref)
        print(f"guest build: left out {g['views']} view, {g['records']} records, {g['links']} links, views/access.json")
    else:
        from froglet_atlas import foryou  # noqa: PLC0415  the For you view, read from every other view (foryou.py)
        fy = foryou.apply(views, xref)
        ferr = validate(fy)
        for e in ferr[:20]:
            print("  ERROR " + e, file=sys.stderr)
        if ferr:
            return 1
        print(f"for you: {sum(1 for i in fy.records if i.startswith('fy:person/'))} people's days, "
              f"{sum(1 for r in fy.records.values() if r['k'] == 'change')} things changed")
    from froglet_atlas import cards  # noqa: PLC0415  last: every card best first (VIEWS.md 4.1)
    co = cards.apply(views)
    print(f"card order: {co['reordered']} cards reordered, {co['sorted']} task lists live first, "
          f"{co['dropped']} repeated weak links dropped, {co['summed']} Tested by boxes summed up")
    out = Path(a.out)
    write(views, out, xref, guest=a.guest)
    print(f"wrote {out}")
    if a.html:
        write_html(out, Path(a.html))
        if a.guest:
            bad = guest_build.leaks(Path(a.html))
            for e in bad[:20]:
                print("  ERROR guest build: " + e, file=sys.stderr)
            if bad:
                return 1
    if getattr(a, "web", None):
        write_html(out, Path(a.web), web=True)
        if not a.guest:  # a Guest's copy of the views and the dictionary (web/PORT.md "Sensitive content")
            bad = write_web_guest(views, xref, out, Path(a.web))
            for e in bad[:20]:
                print("  ERROR guest copy: " + e, file=sys.stderr)
            if bad:
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
