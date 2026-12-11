"""Docs view: every design and process document by topic, down to its sections and their opening lines.

docs > studio subjects (Vessels, Ecology, Games and modes, UI ...: froglet_atlas/subjects.py, the Tools view's table) >
the Docs/ folders and loose docs of that subject (a folder holding one doc is just that doc) > a doc (`f:<path>`, the Code Atlas id) >
its sections (`s:<path>#<slug>`, the Code Atlas section ids) with their first sentences. Cards carry the owner from
Docs/TEAM.json, how many LOCKED rules and dated decisions the doc holds, and the latest date written in it.
The loops view's source docs become each doc's "About" box.
"""
import datetime
import re

import froglet_atlas as fa
from froglet_atlas.subjects import SUBJECTS, subject_of

THEMES = [  # (unused since docs sort by studio subject; kept for theme_of callers) loose Docs/*.md -> theme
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
    # each doc and each Docs/ folder hangs under the studio subject it serves: the folder's own name decides when it
    # names one, else most of its docs' names and openings do
    for slug, title, about, _ in SUBJECTS:
        v.add(f"docs/s/{slug}", "topic", title, "docs", d=about)
    v.add("docs/s/other", "topic", "Everything else", "docs", d="Docs whose name and opening name no subject.")

    def doc_subject(rel):
        return subject_of(rel.rsplit("/", 1)[-1][:-3], ctx.read(rel, "")[:600])
    folder_docs = {}
    for p in files:
        parts = ctx.rel(p).split("/")
        key = "/".join(parts[:2]) if parts[0] == "Docs" and len(parts) > 2 else None
        if key:
            folder_docs.setdefault(key, []).append(ctx.rel(p))
    folder_subject = {}
    for key, rels in folder_docs.items():
        sj = subject_of(key.split("/")[1])
        if not sj:
            votes = {}
            for r in rels:
                d = doc_subject(r)
                if d:
                    votes[d] = votes.get(d, 0) + 1
            sj = max(votes, key=votes.get) if votes else None
        folder_subject[key] = sj or "other"
    for p in files:
        rel = ctx.rel(p)
        parts = rel.split("/")
        if parts[0] == "Docs" and len(parts) > 2:
            key = "/".join(parts[:2])
            home = f"docs/s/{folder_subject[key]}"
            if len(folder_docs[key]) == 1:
                tid = home
            else:
                tid = v.bucket(home, f"dir/{parts[1]}", parts[1] + "/", k="topic", path=key)
                if len(parts) > 3 and sum(1 for r in folder_docs[key] if r.startswith("/".join(parts[:3]) + "/")) > 1:
                    tid = v.bucket(tid, f"dir/{parts[1]}/{parts[2]}", parts[2] + "/", k="topic", path="/".join(parts[:3]))
        else:
            tid = f"docs/s/{doc_subject(rel) or 'other'}"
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
        if parts[0] != "Docs":
            facts.append(["Lives", "beside the code it describes"])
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
    for slug in [x[0] for x in SUBJECTS] + ["other"]:
        if not v.records[f"docs/s/{slug}"].get("c"):
            v.records.pop(f"docs/s/{slug}")
            v.records["docs"]["c"].remove(f"docs/s/{slug}")
    # each subject and folder says at far zoom how many docs it holds, how many were written to in the last month
    # (the newest date a doc carries) and how many hold LOCKED rules: what is alive, and what to read first
    R = v.records
    newest = max((x for x in fresh.values() if x), default="")
    if newest:
        cut = (datetime.date.fromisoformat(newest[:10]) - datetime.timedelta(days=30)).isoformat()

        def docs_under(i):
            for c in R.get(i, {}).get("c", []):
                if c.startswith("f:"):
                    yield c
                elif c.startswith(("docs/s/", "bucket:")):
                    yield from docs_under(c)
        for i, rec in R.items():
            if not (i.startswith("docs/s/") or i.startswith("bucket:docs/dir/")):
                continue
            ds = list(docs_under(i))
            if len(ds) < 2:
                continue
            new = sum(1 for d in ds if (fresh.get(d) or "") >= cut)
            lk = sum(1 for d in ds if locked.get(d))
            rec["hl"] = f"{len(ds)} docs" + (f", {new} this month" if new else "") + (f", {lk} LOCKED" if lk else "")
    v.lens_add("doc-fresh", "Latest date written", {k: x for k, x in fresh.items() if x}, kind="date", rollup="max")
    v.lens_add("doc-locked", "LOCKED rules", locked, unit="mentions")
    v.lens_add("doc-lines", "Doc length", size, unit="lines", scale="sqrt")
    v.lens = "doc-fresh"
    return v
