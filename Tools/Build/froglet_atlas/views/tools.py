"""Tools view: what the studio builds the game with.

tools > Skills (.claude/skills/*/SKILL.md: what each is for, the tools and docs it names) ; tools > Build tools
(Tools/Build/*.py by family: author_*, audit_*, check_*, ... with each one's docstring) ; tools > CI workflows
(.github/workflows/: name, triggers, the tools each runs) ; tools > Artifacts (Docs/Artifacts/artifacts.json and every
claude.ai artifact a doc links).
"""
import ast
import re

import froglet_atlas as fa

FAMILIES = [("author_", "Authoring (writes assets)"), ("audit_", "Audits"), ("check_", "Gates and checks"),
            ("render_", "Renderers"), ("fix_", "One-shot fixes"), ("ai_", "AI"), ("loop_", "Loop Atlas"),
            ("code_atlas", "Loop Atlas"), ("froglet_", "Loop Atlas"), ("compute", "Compute"),
            ("vessel_", "Vessels"), ("colour", "Colour"), ("color", "Colour")]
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
    v.add("tools/build", "group", "Build tools", "tools", d="Python under Tools/Build/: generators, gates, readers.")
    for p in sorted(ctx.repo.joinpath("Tools/Build").glob("*.py")):
        fam = next((t for pre, t in FAMILIES if p.stem.startswith(pre)), "Other")
        gid = v.bucket("tools/build", f"fam/{fa.slug(fam)}", fam)
        doc = doc_of(p)
        tid = f"tool:{p.stem}"
        lines = p.read_text(errors="replace").count("\n")
        v.add(tid, "tool", p.stem, gid, d=fa.first_sentences(doc, 2, 360) or None, body=doc[:4000] or None,
              path=ctx.rel(p), m={"lines": lines}, tg=[p.stem])
        tool_ids[p.stem] = tid
    for d in sorted(x for x in ctx.repo.joinpath("Tools/Build").iterdir() if x.is_dir() and not x.name.startswith(("_", "."))):
        gid = v.bucket("tools/build", "fam/packages", "Packages")
        tid = f"tool:{d.name}"
        readme = d / "README.md"
        init = d / "__init__.py"
        doc = readme.read_text(errors="replace") if readme.exists() else (doc_of(init) if init.exists() else "")
        v.add(tid, "tool", d.name + "/", gid, d=fa.first_sentences(re.sub(r"^#.*$", "", doc, flags=re.M), 2, 360) or None,
              path=ctx.rel(d), tg=[d.name])
        tool_ids[d.name] = tid
    tool_rx = re.compile(r"Tools/Build/([A-Za-z0-9_]+)")

    def link_text(rid, text):
        used = sorted({tool_ids[m] for m in tool_rx.findall(text) if m in tool_ids} - {rid})
        if used:
            v.rel(rid, "uses", used)
        docs = sorted({m for m in re.findall(r"\b(Docs/[A-Za-z0-9_./-]+\.md)", text) if ctx.exists(m)})
        if docs:
            v.rel(rid, "docs", ["f:" + d for d in docs][:40], reverse=False)
    v.add("tools/skills", "group", "Skills", "tools", d="Claude skills in .claude/skills/, run as /<name>.")
    for p in sorted(ctx.repo.joinpath(".claude/skills").glob("*/SKILL.md")):
        text = p.read_text(errors="replace")
        m = re.search(r"^description:\s*(.+)$", text, re.M)
        desc = (m.group(1).strip().strip("'\"") if m else "")
        sid = f"skill:{p.parent.name}"
        v.add(sid, "skill", "/" + p.parent.name, "tools/skills", d=fa.first_sentences(desc, 2, 400) or None,
              body=desc if len(desc) > 400 else None, path=ctx.rel(p), m={"lines": text.count("\n")},
              tg=[p.parent.name])
        link_text(sid, text)
    v.add("tools/ci", "group", "CI workflows", "tools", d=".github/workflows/: what runs on every push and night.")
    runs = {w["file"]: w for w in (ctx.json("Docs/LoopAtlas/views-in/ci/runs.json", {}) or {}).get("workflows", [])}
    for p in sorted(ctx.repo.joinpath(".github/workflows").glob("*.y*ml")):
        text = p.read_text(errors="replace")
        name = re.search(r"^name:\s*(.+)$", text, re.M)
        on = re.findall(r"^\s{2}(push|pull_request|schedule|workflow_dispatch|workflow_run|release)\b", text, re.M)
        cron = re.findall(r"cron:\s*['\"]([^'\"]+)", text)
        wid = f"wf:{p.name}"
        v.add(wid, "wf", (name.group(1).strip().strip("'\"") if name else p.stem), "tools/ci", path=ctx.rel(p),
              f=[["Runs on", ", ".join(dict.fromkeys(on)) or "—"], ["Schedule", ", ".join(cron) or "—"]]
              + ci_facts(runs.get(p.name)), m={"lines": text.count("\n")},
              st=(runs.get(p.name) or {}).get("state") if (runs.get(p.name) or {}).get("state") in CI_STATUS else None)
        link_text(wid, text)
    v.add("tools/artifacts", "group", "Artifacts", "tools", d="claude.ai pages the team works in.")
    seen = {}
    for a in (ctx.json("Docs/Artifacts/artifacts.json", {}) or {}).get("artifacts", []):
        m = ART.search(a.get("url", ""))
        if not m:
            continue
        aid = f"artifact:{m.group(1)}"
        gid = v.bucket("tools/artifacts", f"g/{fa.slug(a.get('group', 'Other'))}", a.get("group", "Other"))
        v.add(aid, "artifact", a.get("title", m.group(1)), gid, d=a.get("summary"), url=a["url"],
              path=a.get("dir"))
        seen[m.group(1)] = aid
    # artifacts linked from docs that the library does not list
    other = None
    for p in [ctx.repo / "CLAUDE.md"] + ctx.files("Docs", "*.md") + ctx.files(".claude/skills", "SKILL.md"):
        if "/code-out/" in str(p):
            continue
        text = p.read_text(errors="replace")
        for m in ART.finditer(text):
            key = m.group(1)
            if key in seen:
                v.rel(seen[key], "docs", "f:" + ctx.rel(p), reverse=False)
                continue
            if other is None:
                other = v.bucket("tools/artifacts", "g/linked", "Linked from docs")
            line = text[max(0, m.start() - 160):m.start()]
            title = re.findall(r"\*\*([^*]{3,60})\*\*|\[([^\]]{3,60})\]\($", line)
            nm = next((a or b for a, b in reversed(title)), None) or key
            aid = f"artifact:{key}"
            v.add(aid, "artifact", nm, other, url=m.group(0), d=fa.first_sentences(fa.plain(line), 1, 200) or None)
            v.rel(aid, "docs", "f:" + ctx.rel(p), reverse=False)
            seen[key] = aid
    v.lens_add("tool-lines", "Lines", {k: r["m"]["lines"] for k, r in v.records.items() if r.get("m", {}).get("lines")},
               unit="lines", scale="sqrt")
    v.lens = "tool-lines"
    return v
