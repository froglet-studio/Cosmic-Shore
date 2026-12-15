"""Case studies view: one topic traced across Drive, Notion, Figma, the repo and its history.

Reads Docs/LoopAtlas/case-studies/*.yaml (written by hand or by a session, one study a file). A study holds a
question, a summary, dated events (each points at the atlas node it happened in: `drive:`, `notion:`, `commit:`,
`f:`, `V:`, ...), findings and gaps. The view shows each study as a container of its events in date order; every event
relates (`same`) to its node, so a click lands on the Drive file, the Notion page or the code it is about.
"""
import froglet_atlas as fa

SOURCES = {"drive": ("Google Drive", "#4fc1c6"), "notion": ("Notion", "#9aa7b8"), "figma": ("Figma", "#a978f2"),
           "repo": ("Repo", "#6c8cff"), "pr": ("Pull request", "#5bd38a"), "chat": ("Chat", "#f7c948")}


def link(node: str) -> str | None:
    """An outside link for nodes the page may not hold (a commit outside the history snapshot, a Drive file)."""
    if node.startswith("commit:"):
        return f"https://github.com/froglet-studio/cosmic-shore/commit/{node[7:]}"
    if node.startswith("notion:"):
        return f"https://www.notion.so/{node[7:]}"
    return None


def _node(ctx, node: str) -> str:
    """A commit named by a short sha joins the time view's `commit:<sha10>` record."""
    if node.startswith("commit:") and len(node) - 7 != 10:
        full = ctx.git("rev-parse", "--verify", "--quiet", node[7:] + "^{commit}").strip()
        if full:
            return "commit:" + full[:10]
    return node


def build(ctx):
    v = fa.View("cases", "Case studies", "cases", order=82, root_name="Cross-platform case studies",
                root_kind="workspace",
                blurb="One topic followed across every place Froglet keeps work (Drive, Notion, Figma, the repo and "
                      "its history): what happened where, in date order, and what that shows.",
                kinds={"workspace": {"label": "Case studies"}, "study": {"label": "Case study", "color": "#f39a4f"},
                       **{k: {"label": n, "color": c} for k, (n, c) in SOURCES.items()}},
                rels={"same": "Happened in"}, src=["Docs/LoopAtlas/case-studies/"], color="#f39a4f")
    studies = []
    for path in sorted(ctx.files("Docs/LoopAtlas/case-studies", "*.yaml")):
        s = ctx.yaml(ctx.rel(path)) or {}
        if not s.get("id"):
            continue
        studies.append(s)
        sid = f"case:{s['id']}"
        events = sorted(s.get("events") or [], key=lambda e: str(e.get("date", "")))
        dates = [str(e["date"]) for e in events if e.get("date")]
        srcs = sorted({e.get("source", "repo") for e in events})
        body = [f"**Question.** {s.get('question', '')}", "", s.get("summary", "").strip(), "", "**Findings**"]
        body += [f"- {x}" for x in s.get("findings") or []]
        if s.get("gaps"):
            body += ["", "**Not in yet**"] + [f"- {x}" for x in s["gaps"]]
        v.add(sid, "study", s.get("title", s["id"]), "cases", d=s.get("question"), body="\n".join(body),
              f=[["Sources", ", ".join(SOURCES.get(x, (x,))[0] for x in srcs)], ["Events", len(events)],
                 ["Spans", f"{dates[0]} to {dates[-1]}" if dates else "?"]] +
                [[f"Finding {i}", x] for i, x in enumerate(s.get("findings") or [], 1)],
              t=[dates[0], dates[-1]] if dates else None, m={"events": len(events)}, tg=["case-study"] + srcs,
              path=ctx.rel(path))
        for i, e in enumerate(events, 1):
            eid = f"{sid}/{i:02d}"
            src = e.get("source", "repo")
            v.add(eid, src if src in SOURCES else "repo", f"{e.get('date', '?')} · {e.get('title', '')}", sid,
                  d=e.get("what"), t=[str(e["date"]), str(e["date"])] if e.get("date") else None,
                  f=[["Where", SOURCES.get(src, (src,))[0]], ["Node", e.get("id", "")]], tg=[src],
                  url=link(e.get("id", "")))
            if e.get("id"):
                v.rel(eid, "same", _node(ctx, e["id"]), reverse=False)
    v.records["cases"]["f"] = [["Studies", len(studies)]]
    return v
