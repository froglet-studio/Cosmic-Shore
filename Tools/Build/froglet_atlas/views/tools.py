"""Tools view: what the studio builds the game with.

tools > Skills (.claude/skills/*/SKILL.md: what each is for, the tools and docs it names) ; tools > Build tools
(Tools/Build/*.py by family: author_*, audit_*, check_*, ... with each one's docstring) ; tools > CI workflows
(.github/workflows/: name, triggers, the tools each runs) ; tools > Artifacts (Docs/Artifacts/artifacts.json and every
claude.ai artifact a doc links).
"""
import ast
import re

import froglet_atlas as fa
from froglet_atlas.subjects import ABOUT, SUBJECTS, TITLES, subject_of

# what a build tool does, from its name: a fact on its card, and the page's second grouping inside a crowded subject
DOES = [("author_", "Writes assets"), ("audit_", "Audits"), ("check_", "Gates a change"), ("render_", "Renders"),
        ("fix_", "One-shot fix"), ("measure_", "Measures"), ("bake_", "Bakes"), ("fetch_", "Fetches a snapshot"),
        ("learn", "Learns"), ("build_", "Builds"), ("make_", "Makes"), ("gen_", "Generates")]
ART = re.compile(r"https://claude\.ai/artifact/([A-Za-z0-9]+)")


def doc_of(path):
    try:
        mod = ast.parse(path.read_text(errors="replace"))
        d = ast.get_docstring(mod) or ""
    except (SyntaxError, ValueError):
        d = ""
    return d.strip()


CI_STATUS = {"pass": "#5bd38a", "fail": "#e8452c", "running": "#f7c948", "skipped": "#9aa7b8", "cancelled": "#9aa7b8"}
CI_WORD = {"pass": "passed", "fail": "failed", "running": "running", "skipped": "skipped", "cancelled": "cancelled",
           "none": "no run on the branch"}


def ci_facts(run: dict | None) -> list:
    """The last run on bleeding-edge, from the committed snapshot (Tools/Build/fetch_ci.py)."""
    if not run:
        return []
    out = [["Last run on bleeding-edge", CI_WORD.get(run.get("state"), run.get("state", ""))
            + (f", {run['at'][:16].replace('T', ' ')} UTC" if run.get("at") else "")
            + (f" at {run['sha']}" if run.get("sha") else "")]]
    if run.get("url"):
        out.append(["Run", run["url"]])
    return out


def build(ctx):
    v = fa.View("tools", "Tools", "tools", order=100, root_name="How we build",
                blurb="Every Claude skill, build tool, CI workflow and artifact, and what each one touches.",
                kinds={"skill": {"label": "Skill", "color": "#a978f2"}, "tool": {"label": "Build tool"},
                       "wf": {"label": "CI workflow", "color": "#58b4f0"}, "artifact": {"label": "Artifact",
                                                                                         "color": "#f39a4f"},
                       "group": {"label": "Group"}},
                rels={"uses": "Uses", "usedBy": "Used by", "docs": "Docs", "code": "Files"},
                status=CI_STATUS,
                src=[".claude/skills/", "Tools/Build/", ".github/workflows/", "Docs/Artifacts/artifacts.json",
                     "Docs/LoopAtlas/views-in/ci/runs.json"],
                color="#a978f2")
    tool_ids = {}
    # the root holds one group per subject (Docs: froglet_atlas/subjects.py), each with that subject's skills, build
    # tools, workflows and artifacts together, so "what do we have for vessels?" is one circle
    for slug, title, about, _ in SUBJECTS:
        v.add(f"tools/s/{slug}", "group", title, "tools", d=about)
    v.add("tools/s/other", "group", "Everything else", "tools", d="Tools whose name and description name no subject.")

    def home(name, text):
        return f"tools/s/{subject_of(name, text) or 'other'}"
    for p in sorted(ctx.repo.joinpath("Tools/Build").glob("*.py")):
        doc = doc_of(p)
        tid = f"tool:{p.stem}"
        lines = p.read_text(errors="replace").count("\n")
        does = next((t for pre, t in DOES if p.stem.startswith(pre)), "Reads and reports")
        v.add(tid, "tool", p.stem, home(p.stem, doc), d=fa.first_sentences(doc, 2, 360) or None, body=doc[:4000] or None,
              path=ctx.rel(p), m={"lines": lines}, tg=[p.stem], f=[["Does", does]])
        tool_ids[p.stem] = tid
    for d in sorted(x for x in ctx.repo.joinpath("Tools/Build").iterdir() if x.is_dir() and not x.name.startswith(("_", "."))):
        tid = f"tool:{d.name}"
        readme = d / "README.md"
        init = d / "__init__.py"
        doc = readme.read_text(errors="replace") if readme.exists() else (doc_of(init) if init.exists() else "")
        doc = re.sub(r"^#.*$", "", doc, flags=re.M)
        v.add(tid, "tool", d.name + "/", home(d.name, doc), d=fa.first_sentences(doc, 2, 360) or None,
              path=ctx.rel(d), tg=[d.name], f=[["Does", "A package (a folder of tools)"]])
        tool_ids[d.name] = tid
    tool_rx = re.compile(r"Tools/Build/([A-Za-z0-9_]+)")

    def link_text(rid, text):
        used = sorted({tool_ids[m] for m in tool_rx.findall(text) if m in tool_ids} - {rid})
        if used:
            v.rel(rid, "uses", used)
        docs = sorted({m for m in re.findall(r"\b(Docs/[A-Za-z0-9_./-]+\.md)", text) if ctx.exists(m)})
        if docs:
            v.rel(rid, "docs", ["f:" + d for d in docs][:40], reverse=False)
    for p in sorted(ctx.repo.joinpath(".claude/skills").glob("*/SKILL.md")):
        text = p.read_text(errors="replace")
        m = re.search(r"^description:\s*(.+)$", text, re.M)
        desc = (m.group(1).strip().strip("'\"") if m else "")
        sid = f"skill:{p.parent.name}"
        v.add(sid, "skill", "/" + p.parent.name, home(p.parent.name, desc), d=fa.first_sentences(desc, 2, 400) or None,
              body=desc if len(desc) > 400 else None, path=ctx.rel(p), m={"lines": text.count("\n")},
              tg=[p.parent.name])
        link_text(sid, text)
    runs = {w["file"]: w for w in (ctx.json("Docs/LoopAtlas/views-in/ci/runs.json", {}) or {}).get("workflows", [])}
    for p in sorted(ctx.repo.joinpath(".github/workflows").glob("*.y*ml")):
        text = p.read_text(errors="replace")
        name = re.search(r"^name:\s*(.+)$", text, re.M)
        on = re.findall(r"^\s{2}(push|pull_request|schedule|workflow_dispatch|workflow_run|release)\b", text, re.M)
        cron = re.findall(r"cron:\s*['\"]([^'\"]+)", text)
        wid = f"wf:{p.name}"
        wname = name.group(1).strip().strip("'\"") if name else p.stem
        v.add(wid, "wf", wname, home(p.stem + " " + wname, text[:300]), path=ctx.rel(p),
              f=[["Runs on", ", ".join(dict.fromkeys(on)) or "—"], ["Schedule", ", ".join(cron) or "—"]]
              + ci_facts(runs.get(p.name)), m={"lines": text.count("\n")},
              st=(runs.get(p.name) or {}).get("state") if (runs.get(p.name) or {}).get("state") in CI_STATUS else None)
        link_text(wid, text)
    seen = {}
    for a in (ctx.json("Docs/Artifacts/artifacts.json", {}) or {}).get("artifacts", []):
        m = ART.search(a.get("url", ""))
        if not m:
            continue
        aid = f"artifact:{m.group(1)}"
        title = a.get("title", m.group(1))
        v.add(aid, "artifact", title, home(title, (a.get("summary") or "") + " " + a.get("group", "")),
              d=a.get("summary"), url=a["url"], path=a.get("dir"), f=[["Library shelf", a.get("group", "Other")]])
        seen[m.group(1)] = aid
    # artifacts linked from docs that the library does not list
    for p in [ctx.repo / "CLAUDE.md"] + ctx.files("Docs", "*.md") + ctx.files(".claude/skills", "SKILL.md"):
        if "/code-out/" in str(p):
            continue
        text = p.read_text(errors="replace")
        for m in ART.finditer(text):
            key = m.group(1)
            if key in seen:
                v.rel(seen[key], "docs", "f:" + ctx.rel(p), reverse=False)
                continue
            line = text[max(0, m.start() - 160):m.start()]
            title = re.findall(r"\*\*([^*]{3,60})\*\*|\[([^\]]{3,60})\]\($", line)
            nm = next((a or b for a, b in reversed(title)), None)
            aid = f"artifact:{key}"
            # an untitled link is named by the doc that links it, never by its bare key
            nm = nm or f"Page linked from {p.stem if p.name != 'SKILL.md' else '/' + p.parent.name}"
            v.add(aid, "artifact", nm, home(nm + " " + ctx.rel(p), fa.plain(line)), url=m.group(0),
                  d=fa.first_sentences(fa.plain(line), 1, 200) or None, f=[["Library shelf", "Not in the library: linked from a doc"]])
            v.rel(aid, "docs", "f:" + ctx.rel(p), reverse=False)
            seen[key] = aid
    for slug in [s[0] for s in SUBJECTS] + ["other"]:  # a subject with nothing in it is not drawn
        gid = f"tools/s/{slug}"
        if not v.records[gid].get("c"):
            v.records.pop(gid)
            v.records["tools"]["c"].remove(gid)
    v.lens_add("tool-lines", "Lines", {k: r["m"]["lines"] for k, r in v.records.items() if r.get("m", {}).get("lines")},
               unit="lines", scale="sqrt")
    v.lens = "tool-lines"
    return v
