"""Launch view: where the launch stands, platform by platform, and what must be true on launch day.

launch > Stages (Beta Phase 1 ... Game 2, with the gate that closes each and the current stage) > ; launch >
Platforms (Windows/Steam, macOS, iOS, Android, Web) with their readiness sections ; launch > Blockers (the ranked
list in Docs/LAUNCH/READINESS.md section 10: risk, effort, who, phase) ; launch > Needs a human.
Reads Docs/LAUNCH/READINESS.md and .claude/skills/launch-flow/references/STAGES.md.
"""
import collections
import re

import froglet_atlas as fa

RISK = {"very high": 4, "high": 3, "medium": 2, "low": 1}


def build(ctx):
    ready = ctx.read("Docs/LAUNCH/READINESS.md", "")
    stages = ctx.read(".claude/skills/launch-flow/references/STAGES.md", "")
    v = fa.View("launch", "Launch", "launch", order=90, root_name="The launch",
                blurb="Stages and gates, each platform's readiness, and the ranked launch-day blockers.",
                kinds={"stage": {"label": "Stage", "color": "#5bd38a"}, "gate": {"label": "Gate"},
                       "platform": {"label": "Platform", "color": "#58b4f0"},
                       "blocker": {"label": "Blocker", "color": "#e8452c"}, "step": {"label": "Human step"},
                       "group": {"label": "Group"}},
                status={"current": "#5bd38a", "Very high": "#e8452c", "High": "#f39a4f", "Medium": "#f7c948",
                        "Low": "#9aa7b8"},
                rels={"owner": "Who decides", "docs": "Docs", "risks": "Risks"},
                src=["Docs/LAUNCH/READINESS.md", ".claude/skills/launch-flow/references/STAGES.md"], color="#5bd38a")
    cur = re.search(r"\*\*(.+?)\*\* \((\w+), (20\d\d-\d\d-\d\d)", fa.md_section(stages, r"^Current stage"))
    v.add("launch/stages", "group", "Stages and gates", "launch",
          d=f"Current stage: {cur.group(1)} ({cur.group(2)}, {cur.group(3)})." if cur else None)
    tabs = fa.md_tables(fa.md_section(stages, r"^The stages"))
    gates = {fa.plain(g.get("Closes", "")): g for t in fa.md_tables(fa.md_section(stages, r"^The gates")) for g in t}
    for t in tabs[:1]:
        for i, row in enumerate(t):
            name = fa.plain(row.get("Stage", ""))
            sid = f"stage:{fa.slug(name)}"
            is_cur = bool(cur and cur.group(1) == name)
            v.add(sid, "stage", name, "launch/stages", st="current" if is_cur else None,
                  f=[[k, fa.plain(x)] for k, x in row.items() if k != "Stage" and fa.plain(x)],
                  m={"order": i}, path=".claude/skills/launch-flow/references/STAGES.md")
            g = gates.get(name)
            if g:
                v.add(f"gate:{fa.slug(fa.plain(g.get('Gate', '')))}", "gate", fa.plain(g.get("Gate", "")), sid,
                      d=f"Passes when: {fa.plain(g.get('Passes when', ''))}.",
                      f=[["Opens", fa.plain(g.get("Opens", ""))], ["Read from", fa.plain(g.get("Read from", ""))]])
    v.add("launch/platforms", "group", "Platforms", "launch")
    for m in re.finditer(r"^## (\d+)\. ([^\n]+)$", ready, re.M):
        n = int(m.group(1))
        if not 1 <= n <= 9:
            continue
        title = fa.plain(m.group(2))
        body = fa.md_section(ready, re.escape(m.group(2)))
        kind = "platform" if n <= 5 else "group"
        parent = "launch/platforms" if n <= 5 else v.bucket("launch", "cross", "Cross-cutting")
        pid = f"launch:{fa.slug(title)}"
        para = re.sub(r"\s+", " ", re.sub(r"^\|.*$|^#.*$", "", body, flags=re.M)).strip()
        verdict = re.search(r"\*\*(go|no-go|out|in|not ready|ready)[^*]*\*\*", body, re.I)
        v.add(pid, kind, title, parent, d=fa.first_sentences(fa.plain(para), 3, 420), body=fa.plain(body)[:6000],
              path="Docs/LAUNCH/READINESS.md", st=fa.plain(verdict.group(0)) if verdict else None)
        for sub in re.finditer(r"^### ([^\n]+)$", body, re.M):
            sb = fa.md_section(body, re.escape(sub.group(1)))
            v.add(f"{pid}/{fa.slug(sub.group(1))}", "group", fa.plain(sub.group(1)), pid,
                  d=fa.first_sentences(fa.plain(re.sub(r"\s+", " ", re.sub(r"^\|.*$", "", sb, flags=re.M))), 3, 420),
                  body=fa.plain(sb)[:4000])
    v.add("launch/blockers", "group", "Launch-day blockers", "launch",
          d="Ordered by risk times effort: the biggest risk for the least work first (READINESS.md section 10).")
    risk = {}
    for t in fa.md_tables(fa.md_section(ready, r"Ranked blocker list")):
        for row in t:
            num = fa.plain(row.get("#", ""))
            must = fa.plain(row.get("Must be true on launch day", ""))
            if not must:
                continue
            bid = f"blocker:{num}"
            title = must.split(":")[0] if ":" in must[:90] else fa.first_sentences(must, 1, 90)
            rk = fa.plain(row.get("Risk", ""))
            who = re.findall(r"\b(Garrett|Shombith|Caleb|Yash|Iggy|Andrew)\b", row.get("Who", ""))
            v.add(bid, "blocker", f"{num}. {title}", "launch/blockers", d=must, st=rk.split(" (")[0],
                  f=[["Risk", rk], ["Effort", fa.plain(row.get("Effort", ""))], ["Who", fa.plain(row.get("Who", ""))],
                     ["Phase", fa.plain(row.get("Phase", ""))]], who=[f"P:{w}" for w in who] or None,
                  m={"risk": RISK.get(rk.split(" (")[0].lower(), 0), "rank": int(num) if num.isdigit() else 99})
            if who:
                v.rel(bid, "owner", [f"P:{w}" for w in who], reverse=False)
            risk[bid] = RISK.get(rk.split(" (")[0].lower(), 0)
    steps = fa.md_section(ready, r"Needs a human, in order")
    if steps:
        v.add("launch/human", "group", "Needs a human, in order", "launch")
        for m in re.finditer(r"^(\d+)\. (.+(?:\n   .+)*)", steps, re.M):
            txt = fa.plain(re.sub(r"\s+", " ", m.group(2)))
            v.add(f"launch:human/{m.group(1)}", "step", f"{m.group(1)}. " + txt.split(":")[0][:80], "launch/human",
                  d=txt)
    # ordered lists stay in their order (form rows), and each says at far zoom what it holds
    R = v.records
    for gid in ("launch/stages", "launch/blockers", "launch/human"):
        if gid in R:
            R[gid]["form"] = "rows"
    if cur and "launch/stages" in R:
        R["launch/stages"]["hl"] = f"Now: {cur.group(1)}"
    bl = [R[c] for c in R.get("launch/blockers", {}).get("c", [])]
    if bl:
        by = collections.Counter(b.get("st") or "unrated" for b in bl)
        R["launch/blockers"]["hl"] = f"{len(bl)} blockers: " + ", ".join(
            f"{n} {k.lower()}" for k, n in sorted(by.items(), key=lambda kv: -RISK.get(kv[0].lower(), 0))[:2])
    if "launch/human" in R:
        R["launch/human"]["hl"] = f"{len(R['launch/human'].get('c', []))} steps for a person"
    v.lens_add("launch-risk", "Blocker risk", risk, unit="risk (1-4)", rollup="max")
    v.lens = "launch-risk"
    return v
