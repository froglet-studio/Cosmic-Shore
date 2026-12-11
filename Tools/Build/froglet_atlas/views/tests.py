"""Tests view: what is tested, what is queued for testing, and what the last runs said.

tests > Test queue (form track: the QA backlog in its order, plus tests asked for from a card's Test button)
      > Playtests (one box per build a tester ran, each session's verdicts linked to the queue items they settle)
      > Edit-mode tests (one box per game system, each suite linked to the code it covers; suites that failed in the
        last QA run are red, fixed-awaiting-retest yellow)
      > CI on bleeding-edge (every workflow's last run, from the committed snapshot of Tools/Build/fetch_ci.py)
      > Amoebius test scenes (every arcade and arena card at each intensity, flown from an amoebius:// link for a feel
        check and signed off per build; Port/tools/amoebius_scenes.py, sign-offs in Docs/QA/scene_signoffs.jsonl)

Sources: Docs/QA/QA_BACKLOG.md, Docs/QA/RESULTS/*.md, Docs/QA/DEV_TASKS.md, every `*Tests.cs` under an Editor folder,
model/items.yaml (area `qa`), Docs/LoopAtlas/views-in/ci/runs.json. Ids: `qa:<QA item id>`, `playtest:<results file>`,
`build:<sha>`, `test:<Suite>`, `ci:<workflow file>`, `scene:<Mode>/I<n>`. The lens `test-coverage` is keyed by `f:` so it colours every
loop, vessel and folder by how many test suites cover its code: what is untested shows by colour.
"""
import importlib.util
import json
import re

import froglet_atlas as fa

STATUS = {"pass": "#5bd38a", "fail": "#e8452c", "partial": "#f7c948", "retest": "#f7c948", "blocked": "#a978f2",
          "untested": "#9aa7b8", "running": "#f7c948", "queued": "#58b4f0", "skipped": "#5a6378"}
QA_MARK = {"⬜": "untested", "🟡": "partial", "🔴": "fail", "⛔": "blocked", "✅": "pass"}
RESULT = {"PASS": "pass", "FAIL": "fail", "PARTIAL": "partial", "BLOCKED": "blocked", "SKIP": "skipped"}
CI = {"pass": "pass", "fail": "fail", "running": "running", "skipped": "skipped", "cancelled": "skipped"}
TYPE_DECL = re.compile(r"\b(?:class|struct|interface|enum|record)\s+([A-Z][A-Za-z0-9_]{3,})")
IDENT = re.compile(r"\b[A-Z][A-Za-z0-9_]{4,}\b")
PATH = re.compile(r"`((?:Assets|Docs|Tools)/[^`\s]+)`")


SIGNOFF = {"right": "pass", "off": "partial", "broken": "fail"}
SCENES_WORKFLOW = "https://github.com/froglet-studio/Cosmic-Shore/actions/workflows/amoebius-scenes.yml"


def scene_catalogue(repo) -> list:
    """Amoebius test scenes (Port/tools/amoebius_scenes.py, the Amoebius PR): [] where that tool is not in the tree."""
    path = repo / "Port/tools/amoebius_scenes.py"
    if not path.exists():
        return []
    spec = importlib.util.spec_from_file_location("amoebius_scenes", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.catalogue()


def scene_signoffs(repo) -> dict:
    """scene id -> its sign-offs, newest last (Docs/QA/scene_signoffs.jsonl, written by Tools/Build/scene_signoffs.py)."""
    out: dict[str, list] = {}
    p = repo / "Docs/QA/scene_signoffs.jsonl"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                out.setdefault(row.get("scene", ""), []).append(row)
    for rows in out.values():
        rows.sort(key=lambda r: r.get("at", ""))
    return out


def scenes_json(repo) -> dict:
    """views/scenes.json for the page: every scene, compact (checks deduplicated), its last sign-off and render."""
    cat, signed = scene_catalogue(repo), scene_signoffs(repo)
    run = {}
    rp = repo / "Docs/LoopAtlas/views-in/scenes/run.json"
    if rp.exists():
        run = {r["id"]: r for r in (json.loads(rp.read_text()) or {}).get("scenes", [])}
    checks: list[str] = []
    rows = []
    for s in cat:
        ix = []
        for c in s["checks"]:
            if c not in checks:
                checks.append(c)
            ix.append(checks.index(c))
        last = (signed.get(s["id"]) or [None])[-1]
        r = run.get(s["id"])
        rows.append({k: v for k, v in {"id": s["id"], "n": s["name"], "mode": s["mode"], "i": s["intensity"],
                                         "p": s["players"], "g": s["game"], "el": s["element"], "link": s["link"],
                                         "c": ix, "so": last and {k: last.get(k) for k in ("verdict", "build", "by", "at", "note")},
                                         "run": r and {k: r.get(k) for k in ("verdict", "build", "at")}}.items() if v not in (None, "", [])})
    return {"workflow": SCENES_WORKFLOW, "checks": checks, "scenes": rows}


def type_index(ctx) -> dict:
    """Type name -> the file that declares it, over every C# file that is not a test (names declared in more than
    two files are dropped: too ambiguous to say what a test covers)."""
    seen: dict[str, list] = {}
    for p in ctx.files("Assets/_Scripts", "*.cs"):
        rel = ctx.rel(p)
        if "/Tests/" in rel or rel.endswith("Tests.cs"):
            continue
        for name in set(TYPE_DECL.findall(p.read_text(errors="replace"))):
            seen.setdefault(name, []).append(rel)
    return {k: v[0] for k, v in seen.items() if len(v) <= 2}


def system_of(path: str) -> str:
    parts = path.split("/")[:-1]
    if len(parts) >= 3 and parts[1] == "_Scripts":
        return "/".join(parts[2:4])
    return parts[1] if len(parts) > 1 else "Other"


def build(ctx):
    v = fa.View("tests", "Tests", "tests", order=28, root_name="Tests and QA",
                blurb="The test queue (the QA backlog, plus tests asked for from any card), playtests by build, the "
                      "edit-mode suites and the code they cover, and CI's last run on bleeding-edge. Red failed, "
                      "yellow partial or awaiting a retest, grey never run.",
                kinds={"qa": {"label": "QA item", "color": "#f2a65a", "shape": "test"},
                       "request": {"label": "Asked from a card", "color": "#58b4f0", "shape": "test"},
                       "suite": {"label": "Test suite", "color": "#5bd38a", "shape": "test"},
                       "playtest": {"label": "Playtest session", "color": "#c45cff", "shape": "page"},
                       "build": {"label": "Build tested", "color": "#9aa7b8"},
                       "check": {"label": "CI workflow", "color": "#58b4f0", "shape": "tool"},
                       "queue": {"label": "Queue", "color": "#e8452c", "form": "track"},
                       "scene": {"label": "Amoebius test scene", "color": "#3fd0c9", "shape": "test"},
                       "group": {"label": "Group"}},
                status=STATUS,
                rels={"covers": "Covers", "coveredBy": "Covered by", "tests": "Tests", "verdicts": "Verdicts",
                      "verdictOf": "Settled by", "code": "Code", "docs": "Written in", "same": "Same as"},
                src=["Docs/QA", "Assets/_Scripts/Tests/Editor", "Docs/LoopAtlas/model/items.yaml",
                     "Docs/LoopAtlas/views-in/ci/runs.json", "Port/tools/amoebius_scenes.py", "Docs/QA/scene_signoffs.jsonl"],
                color="#e8452c")
    vessels = sorted(p.stem for p in ctx.files("Docs/LoopAtlas/model/fleet", "*.yaml"))

    def named_vessels(text: str) -> list[str]:
        return [x for x in vessels if re.search(r"(?<![A-Za-z])" + x + r"(?![a-z])", text)]

    # ------------------------------------------------------------------ the queue
    queue = v.add("tests/queue", "queue", "Test queue", "tests", path="Docs/QA/QA_BACKLOG.md",
                  d="What waits to be tested, in order: tests asked for from a card first, then the QA backlog "
                    "(Docs/QA, kept by /qa-backlog). A tester's results settle an item.")
    items = (ctx.yaml("Docs/LoopAtlas/model/items.yaml", {}) or {}).get("items", []) or []
    for it in items:
        if it.get("area") != "qa":
            continue
        iid = f"I:{it['id']}"
        v.add(iid, "request", it.get("name", it["id"]), "tests/queue", d=(it.get("prop") or {}).get("note") or it.get("is"),
              st="queued", ly={"x": "prop", "plan": "plan", "now": "now"}.get(it.get("in"), "prop"),
              path="Docs/LoopAtlas/model/items.yaml", f=[["Source", "; ".join(it.get("src") or [])]])
        if it.get("on"):
            v.rel(iid, "tests", it["on"], reverse=False)
    backlog = ctx.read("Docs/QA/QA_BACKLOG.md", "")
    blocks = [(m.start(), m.group(1).strip()) for m in re.finditer(r"^## (.+)$", backlog, re.M)]

    def block_of(pos: int) -> str:
        name = next((b for at, b in reversed(blocks) if at < pos), "Unsorted")
        short = re.sub(r"^Priority \d [—-]+ ", "", name) if "Block" in name else re.sub(r"\s+[—-]+\s+", ": ", name)
        short = re.split(r"\s+[—-]+\s+|\.\s", short)[0]
        key = "block/" + fa.slug(short)[:50]
        bid = f"bucket:tests/{key}"
        if not v.has(bid):
            v.bucket("tests/queue", key, short[:90], k="queue", path="Docs/QA/QA_BACKLOG.md", d=name)
        return bid
    heads = list(re.finditer(r"^### (QA-[A-Z0-9-]+)\s*(\S*)\s*[—-]+\s*(.+)$", backlog, re.M))
    for i, m in enumerate(heads):
        qid, mark, title = m.group(1), m.group(2), m.group(3).strip()
        body = backlog[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(backlog)]
        body = body.split("\n## ", 1)[0]
        st = QA_MARK.get(mark[:1], "untested")
        rid = f"qa:{qid}"
        v.add(rid, "qa", title[:110], block_of(m.start()), st=st, d=fa.first_sentences(fa.plain(re.sub(r"\s+", " ", body)), 2, 360),
              body=fa.plain(body)[:3000], path="Docs/QA/QA_BACKLOG.md", tg=[qid],
              f=[["Item", qid], ["Status", {"untested": "Never tested", "partial": "Partly passed", "fail": "Failed",
                                            "blocked": "Blocked", "pass": "Passed"}[st]]], m={"order": i + 1})
        paths = sorted({p for p in PATH.findall(body) if ctx.exists(p.rstrip(".,;:)"))})[:16]
        if paths:
            v.rel(rid, "code", [fa.file_id(p) for p in paths], reverse=False)
        vs = named_vessels(title + " " + body[:1500])
        if vs:
            v.rel(rid, "tests", [f"V:{x}" for x in vs[:4]], reverse=False)

    # ------------------------------------------------------------------ playtests, by the build they ran on
    pt = v.bucket("tests", "playtests", "Playtests", d="Every submitted test session (Docs/QA/RESULTS), on the build "
                  "it ran. Each verdict links to the queue item it settled.")
    latest: dict[str, tuple] = {}
    for p in ctx.files("Docs/QA/RESULTS", "20*.md"):
        text = p.read_text(errors="replace")
        meta = dict((a.strip(), b.strip()) for a, b in re.findall(r"^\|\s*([A-Za-z() ]+?)\s*\|\s*(.+?)\s*\|\s*$", text, re.M)
                    if a.strip() in ("Tester", "Date", "Branch", "Commit", "Unity version", "Platform(s)"))
        sha = re.sub(r"[`\s]", "", meta.get("Commit", ""))[:9] or "unknown"
        bid = f"build:{sha}"
        if not v.has(bid):
            v.add(bid, "build", f"{meta.get('Branch', 'build')} @ {sha}", pt,
                  d=f"Unity {meta.get('Unity version', '?')}, {meta.get('Platform(s)', '?')}.",
                  f=[["Branch", meta.get("Branch", "")], ["Commit", sha], ["Unity", meta.get("Unity version", "")]])
        rows = re.findall(r"^\|\s*(QA-[A-Z0-9-]+)\s*\|\s*([A-Z]+)\s*\|\s*(.*?)\s*\|\s*$", text, re.M)
        sid = f"playtest:{p.stem}"
        counts = {}
        for _, res, _ in rows:
            counts[res] = counts.get(res, 0) + 1
        worst = "fail" if counts.get("FAIL") else "partial" if counts.get("PARTIAL") else "pass" if rows else None
        tester = fa.plain(meta.get("Tester", "?")).replace("*", "").split(" — ")[0].strip()
        v.add(sid, "playtest", f"{meta.get('Date', p.stem[:10])}, {tester}", bid, st=worst,
              d=", ".join(f"{n} {k.lower()}" for k, n in sorted(counts.items())) or "No verdicts.",
              body=fa.plain(text)[:3000], path=ctx.rel(p), t=[meta.get("Date", p.stem[:10])] * 2,
              f=[["Tester", meta.get("Tester", "")], ["Date", meta.get("Date", "")], ["Platform", meta.get("Platform(s)", "")]])
        targets = []
        for qid, res, note in rows:
            rid = f"qa:{qid}"
            date = meta.get("Date", p.stem[:10])
            if qid not in latest or latest[qid][0] <= date:
                latest[qid] = (date, RESULT.get(res, "untested"), fa.plain(note)[:300], sid)
            if v.has(rid):
                targets.append(rid)
        if targets:
            v.rel(sid, "verdicts", targets)
    for qid, (date, res, note, sid) in latest.items():
        rec = v.records.get(f"qa:{qid}")
        if rec:
            rec.setdefault("f", []).append(["Last result", f"{res} ({date}): {note}"])

    # ------------------------------------------------------------------ edit-mode suites and what they cover
    failing: dict[str, str] = {}
    dev = ctx.read("Docs/QA/DEV_TASKS.md", "")
    for m in re.finditer(r"\*\*([A-Z][A-Za-z0-9]+Tests)\b[^*]*\*\*:?(.*)$", dev, re.M):
        line = m.group(2)
        failing[m.group(1)] = "pass" if "✅" in line else "retest" if ("🟢" in line or "fixed" in line.lower()) else (
            failing.get(m.group(1)) or "fail")
    types = type_index(ctx)
    em = v.bucket("tests", "editmode", "Edit-mode tests", d="Every NUnit suite under an Editor folder, by the game "
                  "system it covers. No Unity runner is attached to CI: these run in the editor (QA-EDITMODE-TESTS).")
    cover_n: dict[str, int] = {}
    for p in ctx.files("Assets", "*Tests.cs"):
        rel = ctx.rel(p)
        if "/Editor/" not in rel:
            continue
        text = p.read_text(errors="replace")
        suite = p.stem
        subject = suite[:-5]
        n_tests = len(re.findall(r"\[(?:Test|TestCase|UnityTest)\b", text))
        found = []
        if subject in types:
            found.append(types[subject])
        for name in IDENT.findall(text):
            f = types.get(name)
            if f and f not in found:
                found.append(f)
            if len(found) >= 12:
                break
        group = system_of(found[0]) if found else "Not linked to code"
        gid = v.bucket(em, "sys/" + fa.slug(group), group, d=f"Suites covering {group}.")
        st = failing.get(suite)
        tid = f"test:{suite}"
        if v.has(tid):
            tid = f"test:{rel}"
        v.add(tid, "suite", suite, gid, st=st, path=rel, x=[fa.file_id(rel)], m={"tests": n_tests},
              f=[["Tests", str(n_tests)], ["File", rel]] + ([["Last QA run", {"fail": "failed", "retest": "failed, fixed, awaiting a retest",
                                                                                  "pass": "passes"}[st]]] if st else []))
        if found:
            v.rel(tid, "covers", [fa.file_id(f) for f in found], reverse=False)
            for f in found:
                cover_n[fa.file_id(f)] = cover_n.get(fa.file_id(f), 0) + 1
    for gid in [k for k, r in v.records.items() if r.get("p") == em]:
        kids = v.records[gid].get("c", [])
        v.records[gid].setdefault("m", {})["suites"] = len(kids)

    # ------------------------------------------------------------------ CI's last runs
    snap = ctx.json("Docs/LoopAtlas/views-in/ci/runs.json", {}) or {}
    if snap.get("workflows"):
        ci = v.bucket("tests", "ci", f"CI on {snap.get('branch', 'bleeding-edge')}",
                      d=f"Every workflow's last run on {snap.get('branch', 'bleeding-edge')} "
                        f"(snapshot {snap.get('fetched', '?')[:16].replace('T', ' ')} UTC, Tools/Build/fetch_ci.py).")
        for w in snap["workflows"]:
            cid = f"ci:{w['file']}"
            v.add(cid, "check", w.get("name") or w["file"], ci, st=CI.get(w.get("state")),
                  path=f".github/workflows/{w['file']}", x=[f"wf:{w['file']}"], url=w.get("url"),
                  t=[w["at"][:10]] * 2 if w.get("at") else None,
                  f=[["Last run", w.get("state", "none") + (f", {w['at'][:16].replace('T', ' ')} UTC" if w.get("at") else "")],
                     ["Commit", w.get("sha", "")], ["Trigger", w.get("event") or ""]])
            v.rel(cid, "same", f"wf:{w['file']}", reverse=False)
    # ------------------------------------------------------------------ Amoebius test scenes, signed off per build
    cat = scene_catalogue(ctx.repo)
    if cat:
        signed = scene_signoffs(ctx.repo)
        sc = v.bucket("tests", "scenes", "Amoebius test scenes",
                      d="Every arcade and arena card at each intensity it offers, ready to fly in Amoebius from its "
                        "amoebius:// link (no Unity): feel-check it, look at the stills, and sign the build off. The "
                        "Unity batch tests still run; a signed-off scene is risk they no longer carry alone.",
                      path="Port/tools/amoebius_scenes.py")
        signed_n: dict[str, int] = {}
        for s in cat:
            el = s.get("element") or "Other"
            eb = v.bucket(sc, "el/" + fa.slug(el), el, k="group", d=f"{el} test scenes.")
            gb = v.bucket(eb, "g/" + fa.slug(s["mode"] or s["id"]), s["name"].rsplit(",", 1)[0], k="group",
                          d=f"{s['mode'] or s['id']} at each intensity.")
            rows = signed.get(s["id"]) or []
            last = rows[-1] if rows else None
            facts = [["Fly it", s["link"] or "(boots to the menu)"], ["Mode", s["mode"] or "-"],
                     ["Intensity", f"I{s['intensity']}" if s["intensity"] else "-"], ["Seats", str(s["players"] or "-")],
                     ["Checks", " · ".join(s["checks"])]]
            if last:
                facts.append(["Last sign-off", f"{last.get('verdict')} on {last.get('build', '?')} by {last.get('by', '?')} "
                                               f"({str(last.get('at', ''))[:10]}): {last.get('note', '')}"[:400]])
            sid = f"scene:{s['id']}"
            v.add(sid, "scene", s["name"], gb, st=SIGNOFF.get((last or {}).get("verdict")), path="Port/tools/amoebius_scenes.yaml",
                  d=f"Fly {s['name']} in Amoebius and check: " + " ".join(s["checks"][:3]), f=facts,
                  tg=[s["mode"], s.get("element") or ""], m={"signoffs": len(rows)})
            if s.get("game"):
                v.rel(sid, "tests", s["game"], reverse=False)
                if rows:
                    signed_n[s["game"]] = signed_n.get(s["game"], 0) + 1
        v.lens_add("scene-signoffs", "Test scenes signed off", signed_n, unit="scenes",
                   src="Docs/QA/scene_signoffs.jsonl (sign-offs from the atlas)")
    v.lens_add("test-coverage", "Test suites covering", cover_n, unit="suites",
               src="every *Tests.cs under an Editor folder")
    return v
