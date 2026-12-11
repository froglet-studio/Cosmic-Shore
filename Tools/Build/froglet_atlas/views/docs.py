"""Docs view: every design and process document by topic, down to its sections and their opening lines.

docs > topics (a Docs/ folder, or a theme the loose Docs/*.md files share) > a doc (`f:<path>`, the Code Atlas id) >
its sections (`s:<path>#<slug>`, the Code Atlas section ids) with their first sentences. Cards carry the owner from
Docs/TEAM.json, how many LOCKED rules and dated decisions the doc holds, and the latest date written in it.
The loops view's source docs become each doc's "About" box.
"""
import re

import froglet_atlas as fa

THEMES = [  # loose Docs/*.md file name -> theme (first match wins)
    ("Ecology", r"ECOSYSTEM|ECOLOGY|FLORA|FAUNA|NCA|DENSITY"),
    ("Prisms", r"PRISM|BLACK_HOLE|CRYSTAL"),
    ("UI and menus", r"MENU|UI_|GAMECANVAS|HUD|TOPBAR|PANEL|PALETTE|ABILITY_LOCKUP|HOMEHUB|CODEX|LIT"),
    ("Build, branches, release", r"BUILD|BRANCH|ANDROID|IOS|LAUNCH|CONDITIONAL|RELEASE|TRUNK|PLATFORM"),
    ("Multiplayer", r"MULTIPLAYER|PARTY|PRESENCE|NETWORK|OFFLINE|CONNECTING"),
    ("Performance", r"PERFORMANCE|MEMORY|PERF|BENCHMARK|LOD"),
    ("AI", r"\bAI|_AI|SKIM_RACE"),
    ("Economy", r"ECONOMY|PRICING|IAP|PROGRESSION"),
    ("Activation", r"ACTIVATION|FTUE|ONBOARD"),
    ("Camera and feel", r"CAMERA|HAPTIC|FEEL|LOOK"),
    ("Team and tools", r"TEAM|TOOLING|SKILL|HANDOFF|CODEX|BUG|QA|UNITY_VERIFICATION|PROCESS"),
]
DATE = re.compile(r"\b(20\d\d-[01]\d-[0-3]\d)\b")


def theme_of(name):
    for t, rx in THEMES:
        if re.search(rx, name):
            return t
    return "Other"


def sections(text, path, limit=3):
    """(level, title, slug, first sentences) like code_atlas.py docs_pass (same slugs)."""
    out, slugs, fence = [], set(), False
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("```"):
            fence = not fence
        if fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if not m:
            continue
        lvl, title = len(m.group(1)), m.group(2)
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60] or "h"
        s0, k = slug, 2
        while slug in slugs:
            slug = f"{s0}-{k}"
            k += 1
        slugs.add(slug)
        if lvl > limit:
            continue
        para = []
        for nxt in lines[i + 1:i + 30]:
            if nxt.startswith("#"):
                break
            if nxt.strip() == "" and para:
                break
            if nxt.strip() and not nxt.startswith(("|", "```", "<!--")):
                para.append(nxt.strip())
        out.append((lvl, title[:120], slug, fa.first_sentences(" ".join(para), 2, 280), i + 1))
    return out


def owners(ctx):
    team = ctx.json("Docs/TEAM.json", {})
    rows = []
    for o in team.get("owners", []):
        who = re.match(r"([A-Z][a-z]+)", o.get("owner", ""))
        for p in o.get("paths", []):
            rows.append((p, who.group(1) if who else None, o.get("area")))
    return sorted(rows, key=lambda r: -len(r[0]))


def build(ctx):
    v = fa.View("docs", "Docs", "docs", order=60, root_name="Every document",
                blurb="Every design and process doc by topic, down to its sections, with owners and freshness.",
                kinds={"topic": {"label": "Topic"}, "md": {"label": "Doc", "color": "#f7c948"},
                       "sec": {"label": "Section"}},
                status={"locked": "#e8452c"},
                rels={"about": "What it documents", "loops": "Commits, risks and checks that touch it", "owner": "Owner", "decides": "Decisions"},
                src=["Docs/", "Assets/**/*.md", "Docs/TEAM.json"], color="#f7c948")
    own = owners(ctx)
    fresh, locked, size = {}, {}, {}
    files = [p for p in ctx.files("Docs", "*.md") if "/code-out/" not in str(p) and "/views-out/" not in str(p)]
    files += [p for p in ctx.files("Assets", "*.md") if "/Plugins/" not in str(p) and "/ThirdParty" not in str(p)
              and "/TextMesh Pro/" not in str(p)]
    for p in files:
        rel = ctx.rel(p)
        parts = rel.split("/")
        if parts[0] == "Docs":
            if len(parts) == 2:
                topic = theme_of(parts[1].upper())
                tid = v.bucket("docs", f"theme/{fa.slug(topic)}", topic, k="topic")
            else:
                tid = v.bucket("docs", f"dir/{parts[1]}", parts[1], k="topic", path="/".join(parts[:2]))
                if len(parts) > 3:  # one more level for big folders
                    tid = v.bucket(tid, f"dir/{parts[1]}/{parts[2]}", parts[2], k="topic", path="/".join(parts[:3]))
        else:
            code = v.bucket("docs", "code", "Docs in the code", k="topic",
                            d="Design notes that live beside the scripts and assets they describe.")
            tid = v.bucket(code, f"code/{parts[1]}/{parts[2] if len(parts) > 3 else ''}",
                           (parts[2] if len(parts) > 3 else parts[1]).replace("_", " "), k="topic")
        text = ctx.read(rel, "")
        secs = sections(text, rel)
        title = next((s[1] for s in secs if s[0] == 1), p.stem.replace("_", " "))
        intro = ""
        m = re.search(r"^#[^\n]*\n+((?:[^#|\n][^\n]*\n?)+)", text, re.M)
        if m:
            intro = fa.first_sentences(m.group(1), 3, 420)
        dates = DATE.findall(text)
        nlock = len(re.findall(r"\bLOCKED\b", text))
        nlines = text.count("\n") + 1
        o = next(((who, area) for pre, who, area in own if rel.startswith(pre)), (None, None))
        did = "f:" + rel
        facts = [["Path", rel], ["Lines", str(nlines)]]
        if dates:
            facts.append(["Latest date written", max(dates)])
        if nlock:
            facts.append(["LOCKED mentions", str(nlock)])
        if o[1]:
            facts.append(["Owned area", f"{o[1]} ({o[0]})"])
        v.add(did, "md", title, tid, d=intro, f=facts, path=rel, who=[f"P:{o[0]}"] if o[0] else None,
              st="locked" if nlock else None, tg=[p.stem], m={"lines": nlines, "sections": len(secs), "locked": nlock},
              t=[max(dates), max(dates)] if dates else None)
        if o[0]:
            v.rel(did, "owner", f"P:{o[0]}", reverse=False)
        fresh[did] = max(dates) if dates else None
        if nlock:
            locked[did] = nlock
        size[did] = nlines
        stack = [(0, did)]
        for lvl, stitle, sl, first, line in secs:
            if lvl == 1 and stitle == title:
                continue
            while stack and stack[-1][0] >= lvl:
                stack.pop()
            parent = stack[-1][1] if stack else did
            sid = f"s:{rel}#{sl}"
            if sid in v.records:
                continue
            v.add(sid, "sec", stitle, parent, d=first or None, f=[["Line", str(line)]])
            stack.append((lvl, sid))
    v.lens_add("doc-fresh", "Latest date written", {k: x for k, x in fresh.items() if x}, kind="date", rollup="max")
    v.lens_add("doc-locked", "LOCKED rules", locked, unit="mentions")
    v.lens_add("doc-lines", "Doc length", size, unit="lines", scale="sqrt")
    v.lens = "doc-fresh"
    return v
