"""Tools view: what the studio builds the game with.

tools > Most used (the top 10 skills and build tools by pull requests naming them, from
Docs/LoopAtlas/views-in/skills/usage.json) ; tools > Skills by how often they are used (one relation box per rhythm:
Used every day / every week / this month / ...) ; then one group per subject. Skills (.claude/skills/*/SKILL.md: what
each is for, its usage facts, the tools, docs and skills it names) ; tools > Build tools
(Tools/Build/*.py by family: author_*, audit_*, check_*, ... with each one's docstring) ; tools > CI workflows
(.github/workflows/: name, triggers, the tools each runs) ; tools > Artifacts (Docs/Artifacts/artifacts.json and every
claude.ai artifact a doc links).
"""
import ast
import collections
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


USAGE = "Docs/LoopAtlas/views-in/skills/usage.json"
U30, U90 = "PRs in 30 days", "PRs in 90 days"  # measure names the card shows
# Usage tiers, by pull requests that named the skill in the last 30 days (about 35 PRs open a day in 2026-12).
TIERS = [("daily", 30, "Used every day", "Named in at least 30 pull requests in the last 30 days: the skills the team "
          "runs all the time. Start here."),
         ("weekly", 4, "Used every week", "Named in 4 to 29 pull requests in the last 30 days."),
         ("monthly", 1, "Used this month", "Named in 1 to 3 pull requests in the last 30 days."),
         ("quarter", 0, "Used in the last 3 months", "Not named in the last 30 days, but named in a pull request or "
          "commit in the last 90."),
         ("none", -1, "No use recorded in 3 months", "No pull request or commit named it in 90 days. Some are run "
          "without leaving a trace (a look-up, a hand-off); some are waiting for their first use.")]


def use_score(u: dict) -> float:
    return u.get("prs30", 0) * 3 + u.get("prs90", 0) + u.get("commits90", 0) * 0.25


def usage_tier(u: dict):
    n30 = u.get("prs30", 0)
    for key, floor, name, d in TIERS:
        if floor > 0 and n30 >= floor:
            return key, name, d
        if floor == 0 and (u.get("prs90") or u.get("commits90") or u.get("commits30")):
            return key, name, d
    return TIERS[-1][0], TIERS[-1][2], TIERS[-1][3]


def _people(who: dict) -> str:
    return ", ".join(f"{k} {n}" for k, n in list(who.items())[:5])


def usage_facts(u: dict, usage: dict, named_by: list, tool: bool = False) -> list:
    """The card's usage rows, each saying exactly what it counts."""
    if not usage:
        return []
    out = []
    if u.get("prs90"):
        out.append(["Used", f"named in {u.get('prs30', 0)} pull requests in the last 30 days, {u['prs90']} in "
                            f"{usage.get('window_days', 90)}"])
    elif not tool:
        out.append(["Used", f"no pull request named it in {usage.get('window_days', 90)} days"])
    if u.get("commits90"):
        out.append(["Commits naming it", f"{u.get('commits30', 0)} in 30 days, {u['commits90']} in 90"])
    if u.get("last"):
        out.append(["Last used", u["last"] + (f" (#{u['last_pr']})" if u.get("last_pr") else "")])
    if u.get("who"):
        out.append(["Used by", _people(u["who"]) + " (pull requests each asked for)"])
    if u.get("edits90"):
        out.append(["Changed", f"{u['edits90']} commits in 90 days" + (f", last {u['edited']}" if u.get("edited") else "")])
    if u.get("created"):
        out.append(["Created", u["created"] + (f" by {u['by']}" if u.get("by") else "")
                    + (f", landed in #{u['landed']}" if u.get("landed") else "")])
    if named_by:
        out.append(["Named by", f"{len(named_by)} other skills and CLAUDE.md files"])
    if out and not tool:
        out.append(["Measured", f"{usage.get('fetched', '')[:10]} snapshot (fetch_skill_usage.py); nothing logs a "
                                "skill being run, so a use is a PR or commit that names it"])
    return out


def tool_measures(lines, u):
    m = {"lines": lines} if lines else {}
    if u:
        m.update({k: u[v] for k, v in ((U30, "prs30"), (U90, "prs90")) if u.get(v)})
    return m


def skill_refs(ctx, skill_text: dict) -> dict:
    """skill -> the other skills (and CLAUDE.md files) whose text names it as /<skill>: how central it is."""
    texts = {k: t for k, (_, t) in skill_text.items()}
    for p in [ctx.repo / "CLAUDE.md"] + ctx.files("Docs/claude", "*.md"):
        if p.exists():
            texts["@" + ctx.rel(p)] = p.read_text(errors="replace")
    out = {}
    for name in skill_text:
        rx = re.compile(rf"(?<![\w/.\-])/{re.escape(name)}(?![\w\-])")
        out[name] = sorted(k for k, t in texts.items() if k != name and rx.search(t))
    return {k: v for k, v in out.items() if v}


def most_used(v, usage: dict, s_use: dict, t_use: dict):
    """A card at the top of the Tools view: the ten skills and the ten build tools named in the most PRs."""
    def top(table, pre, n=10):
        rows = sorted(((u.get("prs30", 0), u.get("prs90", 0), k) for k, u in table.items()
                       if u.get("prs90") and v.has(pre + k)), reverse=True)[:n]
        return [(pre + k, a, b) for a, b, k in rows]
    sk, tl = top(s_use, "skill:"), top(t_use, "tool:")
    if not sk:
        return
    line = lambda rows, pre: "\n".join(f"{i}. **{v.get(r)['n']}**: {a} PRs in 30 days, {b} in 90"
                                       for i, (r, a, b) in enumerate(rows, 1))
    body = ("**Skills**\n" + line(sk, "skill:") + ("\n\n**Build tools**\n" + line(tl, "tool:") if tl else ""))
    v.add("tools/most-used", "summary", "Most used", "tools",
          d=f"The skills and build tools the team uses most: {', '.join(v.get(r)['n'] for r, _, _ in sk[:3])} lead. "
            f"Counted from the {usage.get('prs_opened_in_window', 0)} pull requests opened in the last "
            f"{usage.get('window_days', 90)} days (a use is a PR that names it).",
          body=body, f=[[v.get(r)["n"], f"{a} PRs in 30 days, {b} in 90"] for r, a, b in sk[:5]],
          src="snapshot:" + USAGE, w=14)
    v.rel("tools/most-used", "top", [r for r, _, _ in sk] + [r for r, _, _ in tl], reverse=False)


def by_use(v, usage: dict, s_use: dict, skills: list):
    """A card beside Most used: every skill in the box of how often it is used (it stays in its subject's circle)."""
    boxes = collections.defaultdict(list)
    for n in sorted(skills, key=lambda n: (-use_score(s_use.get(n, {})), n)):
        boxes[usage_tier(s_use.get(n, {}))[0]].append(f"skill:{n}")
    v.add("tools/by-use", "summary", "Skills by how often they are used", "tools",
          d="Every skill in one box per rhythm: " + "; ".join(f"{name.lower()} ({len(boxes[k])})"
                                                           for k, _, name, _ in TIERS if boxes[k])
            + ". A use is a pull request that names the skill (see Most used).",
          body="\n\n".join(f"**{name}**: {d}" for _, _, name, d in TIERS), src="snapshot:" + USAGE, w=14)
    for k, _, _, _ in TIERS:
        if boxes[k]:
            v.rel("tools/by-use", "use_" + k, boxes[k], reverse=False)


def build(ctx):
    v = fa.View("tools", "Tools", "tools", order=100, root_name="How we build",
                blurb="Every Claude skill, build tool, CI workflow and artifact, and what each one touches.",
                kinds={"skill": {"label": "Skill", "color": "#a978f2"}, "tool": {"label": "Build tool"},
                       "wf": {"label": "CI workflow", "color": "#58b4f0"}, "artifact": {"label": "Artifact",
                                                                                         "color": "#f39a4f"},
                       "group": {"label": "Group"}, "summary": {"label": "Summary", "color": "#f7c948"}},
                rels={"top": "Most used", "uses": "Uses", "usedBy": "Used by", "users": "Used by people",
                      "usedIn": "Recent pull requests naming it", "docs": "Docs", "code": "Files",
                      **{"use_" + k: name for k, _, name, _ in TIERS}},
                status=CI_STATUS,
                src=[".claude/skills/", "Tools/Build/", ".github/workflows/", "Docs/Artifacts/artifacts.json",
                     "Docs/LoopAtlas/views-in/ci/runs.json", USAGE],
                color="#a978f2")
    usage = ctx.json(USAGE, {}) or {}
    s_use, t_use = usage.get("skills", {}), usage.get("tools", {})
    tool_ids = {}
    # the root holds one group per subject (Docs: froglet_atlas/subjects.py), each with that subject's skills, build
    # tools, workflows and artifacts together, so "what do we have for vessels?" is one circle
    for slug, title, about, _ in SUBJECTS:
        v.add(f"tools/s/{slug}", "group", title, "tools", d=about)
    v.add("tools/s/other", "group", "Everything else", "tools", d="Tools whose name and description name no subject.")

    def home(name, text):
        return f"tools/s/{subject_of(name, text) or 'other'}"
    # a tool that authors one game's assets (author_<game>_assets) is named by that game: say which game and the
    # element it teaches (the game's own ModeGenre.cs, as the Games view reads it), so 100 of them group by element
    try:
        import sys
        sys.path.insert(0, str(ctx.repo / "Tools/Analytics/server"))
        import mode_elements
        modes = mode_elements.build().get("modes", {})
    except Exception:  # optional: without the reader the tools stay grouped by what they do
        modes = {}
    mode_by_slug = {m.lower(): m for m in modes}

    def game_of(stem):
        m = re.match(r"(?:author|build|bake|wire|make)_(.+?)(?:_assets|_scene|_game)?$", stem)
        if not m:
            return None, None
        key = mode_by_slug.get(m.group(1).replace("_", ""))
        return (key, (modes.get(key) or [None])[0]) if key else (None, None)
    for p in sorted(ctx.repo.joinpath("Tools/Build").glob("*.py")):
        doc = doc_of(p)
        tid = f"tool:{p.stem}"
        lines = p.read_text(errors="replace").count("\n")
        does = next((t for pre, t in DOES if p.stem.startswith(pre)), "Reads and reports")
        v.add(tid, "tool", p.stem, home(p.stem, doc), d=fa.first_sentences(doc, 2, 360) or None, body=doc[:4000] or None,
              path=ctx.rel(p), m=tool_measures(lines, t_use.get(p.stem)), tg=[p.stem],
              f=[["Does", does]] + usage_facts(t_use.get(p.stem, {}), usage, [], tool=True))
        game, el = game_of(p.stem)
        if game:
            v.records[tid].setdefault("f", []).insert(1, ["Game", f"{el} games" if el else "Party games"])
            v.rel(tid, "game", f"G:{game}", reverse=False)
        tool_ids[p.stem] = tid
    for d in sorted(x for x in ctx.repo.joinpath("Tools/Build").iterdir() if x.is_dir() and not x.name.startswith(("_", "."))):
        tid = f"tool:{d.name}"
        readme = d / "README.md"
        init = d / "__init__.py"
        doc = readme.read_text(errors="replace") if readme.exists() else (doc_of(init) if init.exists() else "")
        doc = re.sub(r"^#.*$", "", doc, flags=re.M)
        v.add(tid, "tool", d.name + "/", home(d.name, doc), d=fa.first_sentences(doc, 2, 360) or None,
              path=ctx.rel(d), tg=[d.name], m=tool_measures(None, t_use.get(d.name)) or None,
              f=[["Does", "A package (a folder of tools)"]] + usage_facts(t_use.get(d.name, {}), usage, [], tool=True))
        tool_ids[d.name] = tid
    tool_rx = re.compile(r"Tools/Build/([A-Za-z0-9_]+)")

    def link_text(rid, text):
        used = sorted({tool_ids[m] for m in tool_rx.findall(text) if m in tool_ids} - {rid})
        if used:
            v.rel(rid, "uses", used)
        docs = sorted({m for m in re.findall(r"\b(Docs/[A-Za-z0-9_./-]+\.md)", text) if ctx.exists(m)})
        if docs:
            v.rel(rid, "docs", ["f:" + d for d in docs][:40], reverse=False)
    skill_text = {p.parent.name: (p, p.read_text(errors="replace"))
                  for p in sorted(ctx.repo.joinpath(".claude/skills").glob("*/SKILL.md"))}
    named_by = skill_refs(ctx, skill_text)
    # most used first, so each subject's circle lists its busiest skills first
    for name, (p, text) in sorted(skill_text.items(), key=lambda kv: (-use_score(s_use.get(kv[0], {})), kv[0])):
        m = re.search(r"^description:\s*(.+)$", text, re.M)
        desc = (m.group(1).strip().strip("'\"") if m else "")
        sid = f"skill:{name}"
        u = s_use.get(name, {})
        meas = {"lines": text.count("\n")}
        if usage:
            meas.update({U30: u.get("prs30", 0), U90: u.get("prs90", 0)})
        v.add(sid, "skill", "/" + name, home(name, desc), d=fa.first_sentences(desc, 2, 400) or None,
              body=desc if len(desc) > 400 else None, path=ctx.rel(p), m=meas,
              f=usage_facts(u, usage, named_by.get(name, [])) or None,
              t=[u["created"], u.get("last") or u["created"]] if u.get("created") else None,
              tg=[name] + ([usage_tier(u)[2]] if usage else []), src="snapshot:" + USAGE if u else None)
        link_text(sid, text)
        if u.get("who"):
            v.rel(sid, "users", ["P:" + w for w in u["who"]], reverse=False)
        if u.get("prs"):
            v.rel(sid, "usedIn", [f"pr:{n}" for n in u["prs"]], reverse=False)
    for name, refs in named_by.items():
        for r in refs:
            if r in skill_text and r != name:
                v.rel(f"skill:{r}", "uses", f"skill:{name}")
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
    if usage:
        src = f"snapshot:{USAGE} ({usage.get('fetched', '')[:10]})"
        v.lens_add("tool-uses", f"Uses (PRs naming it, {usage.get('window_days', 90)} days)",
                   {k: r["m"][U90] for k, r in v.records.items() if r.get("m", {}).get(U90)}, unit="PRs",
                   scale="sqrt", src=src)
        v.lens_add("tool-uses-30", "Uses (PRs naming it, 30 days)",
                   {k: r["m"][U30] for k, r in v.records.items() if r.get("m", {}).get(U30)}, unit="PRs",
                   scale="sqrt", src=src)
        last = {}
        for pre, table in (("skill:", s_use), ("tool:", t_use)):
            for n, u in table.items():
                if u.get("last") and v.has(pre + n):
                    last[pre + n] = u["last"]
        v.lens_add("tool-last-used", "Last used", last, kind="date", rollup="latest", src=src)
        v.lens = "tool-uses"
        most_used(v, usage, s_use, t_use)
        by_use(v, usage, s_use, list(skill_text))
        # the most used things first on the root, then the subjects
        first = [x for x in ("tools/most-used", "tools/by-use") if v.has(x)]
        kids = v.get("tools")["c"]
        v.get("tools")["c"] = first + [k for k in kids if k not in first]
    return v
