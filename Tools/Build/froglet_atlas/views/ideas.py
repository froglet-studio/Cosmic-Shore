"""Ideas view: where every idea started, how it branched, and the experiments that test the game.

ideas > Sparks (form tree) > one box per origin (the loop, card or area the idea grew from) > each idea > its branches
      > Experiments > one box per thing tested (a vessel, or the fleet) > each sim, search, lab rig and gene search

Ideas: the loop model's proposals (model/proposals.yaml), proposed changes and Proposed-only loops (model.json), and
product items (model/items.yaml). An item the steward applied from a map Spark keeps `on` (the atlas id it was sparked
from) and `from` (the idea it branches), so the branch grows from that node. Ids: `I:<item id>`, `I:P<n>` for a
proposal, `I:loop/<loop id>` for a loop's proposed change or a new loop.

Experiments: Froglet Compute jobs (Docs/Compute/jobs, status from board.json: `job:<id>`), the sims, sweeps, harnesses
and lab rigs in Tools/Build (`exp:<name>`), each linked to the vessels and games it names and to the docs that write
up its results. The Labs view (labs.py, Docs/LoopAtlas/labs/labs.yaml) holds the labs themselves and relates each to its rigs here.
"""
import json
import re

import froglet_atlas as fa

LAYER = {"x": "prop", "plan": "plan", "now": "now"}
JOB_ST = {"ready": "ready", "running": "running", "converged": "converged", "done": "converged", "blocked": "blocked",
          "proposed": "proposed", "retired": "retired"}
JOB_WORD = {"ready": "Ready to run", "running": "Running", "converged": "Converged", "blocked": "Blocked",
            "proposed": "Proposed", "retired": "Retired"}
EXP_FILE = re.compile(r"(_sim|_sweep|_search|_catalogue|_harness|_lab|_lab_assets|_parity)(\.py|\.cjs)?$")


def _doc(text: str) -> str:
    """A module's docstring, or its first comment block, as plain text."""
    m = re.search(r'^\s*(?:#![^\n]*\n)?\s*(?:"""|\'\'\')(.*?)(?:"""|\'\'\')', text, re.S)
    if m:
        return fa.plain(re.sub(r"\s+", " ", m.group(1))).strip()
    lines = []
    for ln in text.splitlines()[:30]:
        s = ln.strip()
        if s.startswith(("#", "//")) and not s.startswith("#!"):
            lines.append(s.lstrip("#/ "))
        elif lines:
            break
    return " ".join(lines).strip()


def build(ctx):
    v = fa.View("ideas", "Ideas", "ideas", order=27, root_name="Ideas and experiments",
                blurb="Every idea on the Proposed layer, grown as a tree from the thing that sparked it, and the sims, "
                      "searches and lab rigs that test the game, attached to what they test. Spark on any card adds "
                      "a branch.",
                kinds={"idea": {"label": "Idea", "color": "#5bd38a", "shape": "spark", "form": "tree"},
                       "proposal": {"label": "Proposal", "color": "#99ff80", "shape": "spark", "form": "tree"},
                       "search": {"label": "Compute search", "color": "#0ec0b6", "shape": "tool"},
                       "sim": {"label": "Sim or sweep", "color": "#58b4f0", "shape": "tool"},
                       "rig": {"label": "Lab rig", "color": "#f39a4f", "shape": "tool"},
                       "origin": {"label": "Sparked from", "color": "#9aa7b8", "form": "tree"},
                       "group": {"label": "Group"}},
                status={"ready": "#58b4f0", "running": "#f7c948", "converged": "#5bd38a", "blocked": "#e8452c",
                        "proposed": "#9aa7b8", "retired": "#5a6378"},
                rels={"sparkedFrom": "Sparked from", "branches": "Branches", "branchOf": "Branch of",
                      "tests": "Tests", "code": "Code", "results": "Written up in", "touches": "Touches"},
                src=["Docs/LoopAtlas/model/proposals.yaml", "Docs/LoopAtlas/model/items.yaml",
                     "Docs/LoopAtlas/model.json", "Docs/Compute/jobs", "Tools/Build"], color="#5bd38a")
    M = ctx.model
    loops = {n["id"]: n for n in M.get("nodes", [])}
    vessels = sorted(p.stem for p in ctx.files("Docs/LoopAtlas/model/fleet", "*.yaml"))
    games = {p.stem.replace("ArcadeGame", ""): p for p in ctx.files("Assets/_SO_Assets/Games", "ArcadeGame*.asset")}

    # ------------------------------------------------------------------ sparks
    sparks = v.bucket("ideas", "sparks", "Sparks", d="Every idea, grouped by the thing it grew from. Zoom into an idea "
                      "to see its branches; Spark on any card adds one.", form="tree")
    origins = {}

    def origin(oid: str, name: str) -> str:
        if oid not in origins:
            key = "from/" + fa.slug(oid)[:60]
            x = [oid] if not oid.startswith("area:") else None
            origins[oid] = v.bucket(sparks, key, name, k="origin", x=x, d=f"Ideas sparked from {name}.")
        return origins[oid]

    def loop_origin(lid: str) -> str:
        n = loops.get(lid)
        return origin(f"L:{lid}", n["name"] if n else lid)

    for p in M.get("proposals", []):
        touches = [t for t in p.get("touches") or [] if t in loops]
        parent = loop_origin(touches[0]) if touches else origin("area:design", "The loop model as a whole")
        st = (p.get("stage") or "").lower()
        iid = f"I:{p['id']}"
        v.add(iid, "proposal", p.get("title", p["id"]), parent, d=p.get("what"),
              ly={"current": "now", "planned": "plan"}.get(st, "prop"), path="Docs/LoopAtlas/model/proposals.yaml",
              f=[["Proposal", p["id"]]] + ([["Stage", st]] if st else []) + ([["Branch", p["branch"]]] if p.get("branch") else []),
              tg=[p["id"]])
        if touches:
            v.rel(iid, "touches", [f"L:{t}" for t in touches], reverse=False)
            v.rel(iid, "sparkedFrom", f"L:{touches[0]}", reverse=False)
    for lid, n in loops.items():
        prop = n.get("prop") or {}
        new = not n.get("now") and not n.get("plan")
        if not (prop.get("note") or new):
            continue
        iid = f"I:loop/{lid}"
        parent_loop = next((e for e in (n.get("in"), n.get("parent")) if e in loops), None)
        parent = loop_origin(parent_loop or lid) if not new or parent_loop else origin("area:new-loops", "New loops")
        what = prop.get("note") or n.get("is") or ""
        v.add(iid, "idea", ("New loop: " if new else "Change: ") + n["name"], parent, d=what, ly="prop",
              path="Docs/LoopAtlas/model/loops", x=[f"L:{lid}"],
              f=[["Loop", lid], ["Kind of change", prop.get("s", "add" if new else "change")]])
        v.rel(iid, "sparkedFrom", f"L:{lid}", reverse=False)
    items = (ctx.yaml("Docs/LoopAtlas/model/items.yaml", {}) or {})
    area_name = {a["id"]: a["name"] for a in items.get("areas", [])}
    area_owner = {a["id"]: a["owner"] for a in items.get("areas", []) if a.get("owner")}
    by_id = {}
    for it in items.get("items", []) or []:
        on = it.get("on")
        if on and str(on).startswith("I:"):
            on = None
        parent = origin(on, on.split(":", 1)[-1].split("/")[-1]) if on else origin(
            f"area:{it.get('area', 'game')}", area_name.get(it.get("area"), it.get("area", "Other")))
        iid = f"I:{it['id']}"
        by_id[it["id"]] = iid
        v.add(iid, "idea", it.get("name", it["id"]), parent, d=(it.get("prop") or {}).get("note") or it.get("is"),
              ly=LAYER.get(it.get("in"), "prop"), path="Docs/LoopAtlas/model/items.yaml",
              f=[["Area", area_name.get(it.get("area"), it.get("area", ""))], ["Source", "; ".join(it.get("src") or [])],
                 ["Approves plan and build", area_owner.get(it.get("area"), "Garrett (the model's owner)")]],
              tg=[it["id"]])
        if on:
            v.rel(iid, "sparkedFrom", on, reverse=False)
    # branches: an item sparked from another idea grows inside it
    for it in items.get("items", []) or []:
        frm = it.get("from") or (str(it.get("on") or "")[2:] if str(it.get("on") or "").startswith("I:") else None)
        if not frm:
            continue
        a, b = by_id.get(it["id"]), (by_id.get(frm) or (f"I:{frm}" if v.has(f"I:{frm}") else None))
        if a and b and a != b:
            v.place(a, b)
            v.rel(a, "branchOf", b)
    # names for origins that point at things in other views stay their ids' last part; give loops their names
    for oid, bid in origins.items():
        if oid.startswith("L:") and oid[2:] in loops:
            v.records[bid]["n"] = loops[oid[2:]]["name"]
    # an origin that sparked one idea is no group: the idea sits in Sparks itself and still says where it came from
    for oid, bid in list(origins.items()):
        kids = v.records[bid].get("c", [])
        if len(kids) != 1:
            continue
        kid, name = kids[0], v.records[bid]["n"]
        v.place(kid, sparks)
        if not v.records[kid].get("r", {}).get("sparkedFrom"):
            v.records[kid].setdefault("f", []).insert(0, ["Sparked from", name])
        v.records[sparks]["c"].remove(bid)
        del v.records[bid], origins[oid]
    # the places that sparked most come first, each with a headline; single ideas follow
    size = {bid: len(v.records[bid].get("c", [])) for bid in origins.values()}
    for bid, n in size.items():
        v.records[bid]["hl"] = f"{n} ideas"
    sr = v.records[sparks]
    sr["c"].sort(key=lambda c: (-size.get(c, 0), v.records[c].get("n", "")))
    total = sum(size.values()) + sum(1 for c in sr["c"] if c not in size)
    top = max(size, key=size.get) if size else None
    sr["form"] = "rows"
    sr["hl"] = f"{total} ideas" + (f", most from {v.records[top]['n']} ({size[top]})" if top else "")

    # ------------------------------------------------------------------ experiments
    exps = v.bucket("ideas", "experiments", "Experiments", d="Sims, compute searches, gene searches and lab rigs, "
                    "each under the vessel it tests. The results they wrote up are on each card.")
    groups = {}

    def group_for(vs: list[str], gs: list[str] = ()) -> str:
        """Under the vessel it tests; else under the game; else fleet-wide."""
        if vs:
            key, name, x, d = "v/" + vs[0], vs[0], [f"V:{vs[0]}"], f"Experiments that test the {vs[0]}."
        elif gs:
            key, name, x, d = "g/" + gs[0], gs[0], [f"G:{gs[0]}"], f"Experiments on the game {gs[0]}."
        else:
            key, name, x, d = "fleet", "Fleet-wide and other", None, "Experiments that test no one vessel or game."
        if key not in groups:
            groups[key] = v.bucket(exps, "on/" + fa.slug(key), name, x=x, d=d)
        return groups[key]

    def named(text: str) -> tuple[list[str], list[str]]:
        low = text.lower()
        vs = [x for x in vessels if re.search(r"(?<![a-z])" + x.lower() + r"(?![a-z])", low.replace("_", " "))]
        gs = [g for g in games if len(g) > 3 and re.search(r"(?<![a-z])" + g.lower() + r"(?![a-z])", low.replace("_", " "))]
        return vs, gs

    # where results are written up: docs naming the experiment's file or job id
    names_to_ids: dict[str, str] = {}
    board = {j["id"]: j for j in (ctx.json("Docs/Compute/board.json", {}) or {}).get("jobs", [])}
    for p in ctx.files("Docs/Compute/jobs", "*.json"):
        try:
            j = json.loads(p.read_text())
        except ValueError:
            continue
        ev = j.get("evaluator") or {}
        args = ev.get("args") or {}
        b = board.get(j["id"], {})
        status = j.get("status") if j.get("status") in ("retired", "blocked") else (b.get("status") or j.get("status") or "proposed")
        if b.get("converged"):
            status = "converged"
        st = JOB_ST.get(status, "proposed")
        hull = args.get("hull")
        vs, gs = named(" ".join([j["id"], j.get("title", ""), str(hull or ""), str(args.get("mode") or "")]))
        if hull and hull in vessels:
            vs = [hull] + [x for x in vs if x != hull]
        jid = f"job:{j['id']}"
        facts = [["Status", JOB_WORD[st]], ["Goal", fa.plain(j.get("goal", ""))[:400]], ["Kind", j.get("kind", "")],
                 ["Asked by", j.get("asked_by", "")], ["Owner", j.get("area_owner", "")], ["Plan", j.get("plan", "")]]
        if (j.get("algorithm") or {}).get("name"):
            facts.append(["Search", j["algorithm"]["name"]])
        if ev.get("module"):
            facts.append(["Evaluator", ev["module"]])
        if b.get("evals"):
            facts.append(["Evaluations", str(b["evals"])])
        for k in ("blocked_reason", "retired_reason"):
            if j.get(k):
                facts.append(["Why " + k.split("_")[0], fa.plain(j[k])[:300]])
        v.add(jid, "search", j.get("title", j["id"]), group_for(vs, gs), st=st, d=fa.plain(j.get("goal", "")),
              path=ctx.rel(p), f=[f for f in facts if f[1]], m={"evals": b.get("evals") or 0}, tg=[j["id"]])
        tests = [f"V:{x}" for x in vs] + [f"G:{g}" for g in gs]
        if tests:
            v.rel(jid, "tests", tests, reverse=False)
        if ev.get("module") and ctx.exists(f"Tools/Compute/evaluators/{ev['module']}.py"):
            v.rel(jid, "code", fa.file_id(f"Tools/Compute/evaluators/{ev['module']}.py"), reverse=False)
        names_to_ids[j["id"]] = jid
    base = ctx.path("Tools/Build")
    cands = sorted(p for p in base.iterdir() if EXP_FILE.search(p.name) or p.name in ("gene_search.py",))
    for p in cands:
        rel = ctx.rel(p)
        stem = p.name.split(".")[0]
        if p.is_dir():
            files = sorted(p.glob("README.md")) + sorted(p.glob("*.py")) + sorted(p.glob("*.cjs")) + sorted(p.glob("*.mjs"))
            about = ""
            for q in files:
                t = q.read_text(errors="replace")
                about = (fa.plain(re.sub(r"\s+", " ", re.sub(r"^#.*$", "", t, flags=re.M)))[:600] if q.suffix == ".md"
                         else _doc(t))
                if about:
                    break
        else:
            about = _doc(p.read_text(errors="replace"))
        kind = "rig" if "lab" in stem else "sim"
        vs, gs = named(stem + " " + about[:300])
        eid = f"exp:{stem}"
        nice = stem.replace("_", " ").strip().capitalize()
        v.add(eid, kind, nice, group_for(vs, gs), d=fa.first_sentences(about, 3, 420) if about else None, path=rel,
              f=[["File", rel]] + ([["Hypothesis or purpose", fa.first_sentences(about, 1, 300)]] if about else []),
              tg=[stem])
        tests = [f"V:{x}" for x in vs] + [f"G:{g}" for g in gs]
        if tests:
            v.rel(eid, "tests", tests, reverse=False)
        v.rel(eid, "code", fa.file_id(rel) if p.is_file() else "d:" + rel, reverse=False)
        names_to_ids[p.name] = eid
        names_to_ids[stem] = eid
    # results: docs naming an experiment (one pass over the docs)
    if names_to_ids:
        pat = re.compile(r"(?<![A-Za-z0-9_-])(" + "|".join(sorted(map(re.escape, names_to_ids), key=len, reverse=True))
                         + r")(?![A-Za-z0-9_])")
        found: dict[str, set] = {}
        for d in ctx.files("Docs", "*.md"):
            rd = ctx.rel(d)
            if rd.startswith(("Docs/LoopAtlas/", "Docs/Compute/BOARD", "Docs/claude/")):
                continue
            try:
                t = d.read_text(errors="replace")
            except OSError:
                continue
            for m in set(pat.findall(t)):
                found.setdefault(names_to_ids[m], set()).add(rd)
        for eid, docs in found.items():
            ds = sorted(docs)[:12]
            v.rel(eid, "results", [fa.file_id(x) for x in ds], reverse=False)
            v.records[eid].setdefault("m", {})["writeups"] = len(docs)
    for bid in groups.values():
        v.records[bid].setdefault("m", {})["experiments"] = len(v.records[bid].get("c", []))
    v.lens_add("experiments", "Experiments per vessel",
               {b: v.records[b]["m"]["experiments"] for b in groups.values()}, unit="experiments",
               src="Docs/Compute/jobs, Tools/Build")
    v.lens_add("branches", "Ideas per origin", {b: len(v.records[b].get("c", [])) for b in origins.values()},
               unit="ideas", src="Docs/LoopAtlas/model")
    return v
