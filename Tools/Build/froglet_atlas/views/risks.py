"""Risks view: what could bite us, where it is written, and what it touches.

risks > Not verified in Unity (every section of Docs/UNITY_VERIFICATION_CHECKLIST.md by colour and month, with its
open checkboxes) ; risks > Trunk incidents (Docs/Reports/TRUNK_HEALTH.md) ; risks > Dev tasks (Docs/QA/DEV_TASKS.md) ;
risks > Code health (files over the agent-first size limit, reflection lookups, from the ratchet's baseline) ;
risks > Design holes (every open hole on the loop map) ; risks > Launch (the very-high blockers).
"""
import re

import froglet_atlas as fa

COLOR = {"🔴": "red", "🟡": "yellow", "🟢": "green", "🔵": "blue", "⚪": "white"}
LABEL = {"red": "Not verified", "yellow": "Partly verified", "green": "Verified", "blue": "Open", "white": "Other"}
# the Status colouring's legend: the words say what a colour means across every group in the view
STATUS_LABEL = {"red": "Not verified or broken", "yellow": "Partly verified or debt", "green": "Verified or fixed",
                "blue": "Open", "white": "Other"}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DATE = re.compile(r"(20\d\d-[01]\d-[0-3]\d)")
PEOPLE = re.compile(r"\b(Garrett|Shombith|Caleb|Yash|Iggy|Andrew)\b")


def build(ctx):
    v = fa.View("risks", "Risks", "risks", order=95, root_name="Open risks",
                blurb="Unverified changes, trunk incidents, dev tasks, code-health debt, design holes, launch risks.",
                kinds={"risk": {"label": "Risk", "color": "#e8452c"}, "group": {"label": "Group"}},
                status={k: {"label": STATUS_LABEL[k], "color": c} for k, c in
                        {"red": "#e8452c", "yellow": "#f7c948", "green": "#5bd38a", "blue": "#58b4f0",
                         "white": "#9aa7b8"}.items()},
                rels={"code": "Touches", "docs": "Written in", "riskTo": "Risk to", "holes": "Holes", "by": "By"},
                src=["Docs/UNITY_VERIFICATION_CHECKLIST.md", "Docs/Reports/TRUNK_HEALTH.md", "Docs/QA/DEV_TASKS.md",
                     "Tools/Build/agent_first_baseline.json", "Docs/LoopAtlas/model.json"], color="#e8452c")
    weight = {}
    # verification checklist
    chk = ctx.read("Docs/UNITY_VERIFICATION_CHECKLIST.md", "")
    v.add("risks/verify", "group", "Waiting for a Unity check", "risks", path="Docs/UNITY_VERIFICATION_CHECKLIST.md",
          d="Changes that landed without being opened in the Unity editor, newest first.")
    parts = re.split(r"^## ", chk, flags=re.M)
    line = chk[: len(parts[0])].count("\n") + 1
    for part in parts[1:]:
        head, _, body = part.partition("\n")
        start = line
        line += part.count("\n")
        emo = next((e for e in COLOR if head.startswith(e)), None)
        if not emo:
            continue
        col = COLOR[emo]
        date = DATE.search(head)
        ym = date.group(1)[:7] if date else "undated"
        g1 = v.bucket("risks/verify", col, LABEL[col])
        g2 = v.bucket(g1, f"{col}/{ym}", f"{MONTHS[int(ym[5:7]) - 1]} {ym[:4]}" if date else "Undated")
        open_n = len(re.findall(r"^\s*- \[ \]", body, re.M))
        done_n = len(re.findall(r"^\s*- \[x\]", body, re.M, ))
        title = fa.plain(re.sub(r"\s*\(.*$", "", head[len(emo):]).strip(" —-")) or head
        rid = f"risk:verify/{start}"
        who = PEOPLE.findall(head)
        paths = sorted({p for p in re.findall(r"`((?:Assets|Docs|Tools)/[^`\s]+)`", body) if ctx.exists(p)})[:20]
        v.add(rid, "risk", title[:110], g2, st=col, d=fa.first_sentences(fa.plain(re.sub(r"\s+", " ", body)), 2, 360),
              body=fa.plain(body)[:3000], who=[f"P:{w}" for w in dict.fromkeys(who)] or None,
              t=[date.group(1)] * 2 if date else None, path="Docs/UNITY_VERIFICATION_CHECKLIST.md",
              f=[["Status", LABEL[col]], ["Open checks", str(open_n)], ["Done checks", str(done_n)],
                 ["Line", str(start)], ["Header", fa.plain(head)[:300]]],
              m={"open": open_n, "done": done_n})
        if paths:
            v.rel(rid, "code", [fa.file_id(p) for p in paths], reverse=False)
        if col in ("red", "yellow"):
            for p in paths:
                weight[fa.file_id(p)] = weight.get(fa.file_id(p), 0) + (2 if col == "red" else 1)
    # trunk incidents
    th = ctx.read("Docs/Reports/TRUNK_HEALTH.md", "")
    inc = fa.md_section(th, r"^Incidents")
    if inc:
        v.add("risks/trunk", "group", "Trunk incidents", "risks", path="Docs/Reports/TRUNK_HEALTH.md",
              d="Every time bleeding-edge went red, why, and how it was repaired (/trunk-doctor).")
        for m in re.finditer(r"^### (.+)$", inc, re.M):
            body = fa.md_section(inc, re.escape(m.group(1)))
            date = DATE.search(m.group(1))
            v.add(f"risk:trunk/{fa.slug(m.group(1))[:60]}", "risk", fa.plain(m.group(1))[:110], "risks/trunk",
                  st="green" if re.search(r"fixed|repaired|green", body, re.I) else "red",
                  d=fa.first_sentences(fa.plain(re.sub(r"\s+", " ", body)), 2, 360), body=fa.plain(body)[:3000],
                  t=[date.group(1)] * 2 if date else None)
    # dev tasks
    dt = ctx.read("Docs/QA/DEV_TASKS.md", "")
    tasks = [m for m in re.finditer(r"^## (DT-\d+) — (.+)$", dt, re.M)]
    if tasks:
        v.add("risks/dev", "group", "Dev tasks from QA", "risks", path="Docs/QA/DEV_TASKS.md")
        for m in tasks:
            body = fa.md_section(dt, re.escape(m.group(1)))
            emo = next((e for e in COLOR if e in m.group(2)), "🔵")
            v.add(f"risk:{m.group(1)}", "risk", f"{m.group(1)}: {fa.plain(m.group(2)).strip(' ' + emo)[:90]}",
                  "risks/dev", st=COLOR[emo], d=fa.first_sentences(fa.plain(re.sub(r"\s+", " ", body)), 2, 360),
                  body=fa.plain(body)[:3000])
    # code health
    base = ctx.json("Tools/Build/agent_first_baseline.json", {})
    if base:
        v.add("risks/health", "group", "Code health", "risks", path="Tools/Build/agent_first_baseline.json",
              d=f"What already breaks the agent-first rules (Docs/claude/AGENT_FIRST_ARCHITECTURE.md); "
                f"the baseline only shrinks. File limit {base.get('limit')} lines.")
        size = base.get("size", {})
        if size:
            g = v.bucket("risks/health", "size", "Files over the size limit")
            for p, n in sorted(size.items(), key=lambda x: -x[1] if isinstance(x[1], (int, float)) else 0):
                rid = f"risk:size/{p}"
                v.add(rid, "risk", p.split("/")[-1], g, st="yellow", path=p,
                      f=[["Lines", str(n)], ["Limit", str(base.get("limit"))]],
                      m={"lines": n if isinstance(n, (int, float)) else 0})
                v.rel(rid, "code", "f:" + p, reverse=False)
                weight["f:" + p] = weight.get("f:" + p, 0) + 1
        refl = base.get("reflection", {})
        if refl:
            g = v.bucket("risks/health", "reflection", "String-named lookups")
            for p, n in refl.items():
                rid = f"risk:reflection/{p}"
                v.add(rid, "risk", p.split("/")[-1], g, st="yellow", path=p, f=[["Lookups", str(n)]], m={"n": n})
                v.rel(rid, "code", "f:" + p, reverse=False)
    # design holes
    holes = []
    for n in ctx.model["nodes"]:
        for i, h in enumerate(n.get("holes", [])):
            holes.append(f"L:{n['id']}#hole{i}")
    if holes:
        v.add("risks/holes", "group", "Design holes", "risks", d=f"{len(holes)} open questions on the loop map "
              "nobody has decided. Zoom in to reach each on its loop.", m={"holes": len(holes)})
        v.rel("risks/holes", "holes", holes, reverse=False)
    v.add("risks/launch", "group", "Launch blockers", "risks",
          d="The ranked launch-day list lives in the Launch view; the very-high ones are here too.")
    v.rel("risks/launch", "riskTo", ["launch/blockers"], reverse=False)
    v.lens_add("risk-weight", "Open risks touching", weight, unit="risk points",
               src="unverified sections (red 2, yellow 1) and size debt, per file")
    v.lens = "risk-weight"
    return v
