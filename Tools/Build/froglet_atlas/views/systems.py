"""Systems view: the architecture, from runtime areas down to the key classes, with the docs that explain each.

systems > Key systems (the table in Docs/claude/KEY_SYSTEMS_AND_CONVENTIONS.md: each system, its key classes linked
to their Code Atlas types, its folders, PLATFORM LAWs marked) ; systems > Architecture topics (Docs/claude/*.md and
their sections) ; systems > Runtime areas (Assets/_Scripts/<area>/<sub> with sizes) ; systems > Assemblies (asmdefs
and what each references) ; systems > Principles (Docs/claude/principles.json by area).
"""
import json
import re

import froglet_atlas as fa


def build(ctx):
    v = fa.View("systems", "Systems", "systems", order=25, root_name="How the game is built",
                blurb="The architecture: key systems and their classes, runtime areas, assemblies and principles.",
                kinds={"system": {"label": "System", "color": "#4fc1c6"}, "topic": {"label": "Architecture doc"},
                       "area": {"label": "Runtime area"}, "asm": {"label": "Assembly"},
                       "principle": {"label": "Principle", "color": "#f7c948"}, "group": {"label": "Group"},
                       "sec": {"label": "Section"}},
                status={"law": "#e8452c", "drafted": "#f7c948", "confirmed": "#5bd38a", "retired": "#9aa7b8"},
                rels={"code": "Classes and folders", "docs": "Explained in", "uses": "References", "usedBy":
                      "Referenced by", "feeds": "Feeds", "fedBy": "Fed by", "same": "Same as",
                      "supersededBy": "Superseded by", "supersedes": "Supersedes (history)"},
                src=["Docs/claude/KEY_SYSTEMS_AND_CONVENTIONS.md", "Docs/claude/", "Assets/**/*.asmdef",
                     "Docs/claude/principles.json"], color="#4fc1c6")
    names = {}
    np = ctx.path("Docs/LoopAtlas/code-out/names.json")
    if np.exists():
        for i, n in json.loads(np.read_text()):
            if i.startswith("t:"):
                names.setdefault(n, i)
    # key systems
    ks = ctx.read("Docs/claude/KEY_SYSTEMS_AND_CONVENTIONS.md", "")
    v.add("systems/key", "group", "Key systems", "systems", path="Docs/claude/KEY_SYSTEMS_AND_CONVENTIONS.md",
          d="The systems a session has to know before changing the game, with their key classes.")
    for t in fa.md_tables(fa.md_section(ks, r"Key Systems")):
        for row in t:
            name = fa.plain(row.get("System", ""))
            if not name:
                continue
            classes = re.findall(r"`([A-Z][A-Za-z0-9_]+)`", row.get("Key Classes", ""))
            folders = re.findall(r"`(_Scripts/[^`]+?)/?`", row.get("Location", ""))
            law = "PLATFORM LAW" in row.get("System", "")
            title = re.sub(r"\s*\(.*?\)\s*", " ", name).strip() or name
            sid = f"sys:{fa.slug(title)[:50]}"
            if sid in v.records:
                continue
            v.add(sid, "system", title, "systems/key", d=fa.first_sentences(fa.plain(row.get("Key Classes", "")), 3, 520),
                  body=fa.plain(row.get("Key Classes", "")), st="law" if law else None,
                  f=[["Classes", ", ".join(classes[:12])], ["Location", fa.plain(row.get("Location", ""))]],
                  m={"classes": len(classes)}, tg=classes[:20])
            code = [names[c] for c in dict.fromkeys(classes) if c in names]
            code += [fa.file_id("Assets/" + f) for f in folders if ctx.exists("Assets/" + f)]
            if code:
                v.rel(sid, "code", code, reverse=False)
            v.rel(sid, "docs", "f:Docs/claude/KEY_SYSTEMS_AND_CONVENTIONS.md", reverse=False)
    # links to other games: Tumult shares Cosmic Shore's accounts and sends its pilots into the crew
    if ctx.exists("Docs/Pilots/TUMULT_PILOTS.md"):
        v.add("systems/links", "group", "Links to other games", "systems", path="Docs/Pilots/TUMULT_PILOTS.md",
              d="Systems that join Cosmic Shore to Froglet's other games. Tumult (the web tabletop game) signs in "
                "with Cosmic Shore accounts, and the pilots made there join the player's crew.", form="web")
        links = [
            ("sys:ugs-accounts", "UGS accounts (shared)", "Unity Gaming Services player accounts: Cosmic Shore signs "
             "in with them, and Tumult's Worker checks a Cosmic Shore username and password against the same "
             "Username & Password sign-in, keeping only the UGS player id.", ["UgsRequestPolicy"], []),
            ("sys:tumult-worker", "Tumult's Worker", "Tumult's Cloudflare Worker (froglet-studio/TumultTTG, "
             "server/src/cosmicshore.js) owns the pilots made in Tumult and answers GET /api/cosmicshore/pilots for "
             "a UGS player id, with a shared secret.", [], []),
            ("sys:tumult-pilots", "Tumult pilots in the crew", "The UGS Cloud Code script tumult-pilots asks "
             "Tumult's Worker once a run; TumultPilotsService takes the answer and TumultCrew.Reconcile makes the "
             "crew's Tumult pilots match it (new join, changed rewritten, deleted leave).",
             ["TumultPilotsService", "TumultCrew", "PilotRecord"],
             ["Tools/UGS/CloudCode/tumult-pilots.js", "Assets/_Scripts/System/CloudData/TumultPilotsService.cs",
              "Assets/_Scripts/Data/Inventory/TumultCrew.cs"]),
        ]
        for sid, title, d, classes, paths in links:
            v.add(sid, "system", title, "systems/links", d=d, tg=["Tumult"] + classes,
                  f=[["Classes", ", ".join(classes)]] if classes else None, url="https://github.com/froglet-studio/"
                  "TumultTTG" if sid == "sys:tumult-worker" else None)
            code = [names[c] for c in classes if c in names] + [fa.file_id(p) for p in paths if ctx.exists(p)]
            if code:
                v.rel(sid, "code", code, reverse=False)
            v.rel(sid, "docs", "f:Docs/Pilots/TUMULT_PILOTS.md", reverse=False)
        v.rel("sys:tumult-worker", "uses", "sys:ugs-accounts")
        v.rel("sys:tumult-pilots", "uses", "sys:ugs-accounts")
        v.rel("sys:tumult-worker", "feeds", "sys:tumult-pilots")
        # the same link, step by step, in the Tumult view
        v.rel("sys:tumult-worker", "same", ["tumult:link/worker", "tumult:server/server/src/cosmicshore.js"],
              reverse=False)
        v.rel("sys:tumult-pilots", "same", "tumult:link", reverse=False)
        v.rel("sys:tumult-pilots", "feeds", "lore:crew", reverse=False)
    # architecture topics
    v.add("systems/topics", "group", "Architecture docs", "systems", d="The topic files every session reads "
          "before touching their area (CLAUDE.md index).")
    for p in sorted(ctx.repo.joinpath("Docs/claude").glob("*.md")):
        text = p.read_text(errors="replace")
        title = re.search(r"^# (.+)$", text, re.M)
        tid = f"sys:doc/{p.stem.lower()}"
        intro = re.search(r"^#[^\n]*\n+((?:[^#|\n][^\n]*\n?)+)", text, re.M)
        v.add(tid, "topic", fa.plain(title.group(1)) if title else p.stem, "systems/topics", path=ctx.rel(p),
              d=fa.first_sentences(fa.plain(intro.group(1)), 2, 360) if intro else None,
              x=["f:" + ctx.rel(p)], m={"lines": text.count("\n"), "locked": text.count("LOCKED")})
        for m in re.finditer(r"^(##|###) (.+)$", text, re.M):
            sl = re.sub(r"[^a-z0-9]+", "-", m.group(2).lower()).strip("-")[:60] or "h"
            sid = f"s:{ctx.rel(p)}#{sl}"
            if sid in v.records:
                continue
            body = fa.md_section(text, re.escape(m.group(2)))
            v.add(sid, "sec", fa.plain(m.group(2))[:120], tid,
                  d=fa.first_sentences(fa.plain(re.sub(r"^\|.*$", "", body, flags=re.M)), 2, 300) or None,
                  st="law" if "LOCKED" in m.group(2) else None)
    # runtime areas
    v.add("systems/areas", "group", "Runtime areas", "systems", d="Assets/_Scripts by folder, sized by C# lines.")
    lines = {}
    for top in sorted(x for x in ctx.repo.joinpath("Assets/_Scripts").iterdir() if x.is_dir()):
        aid = "d:" + ctx.rel(top)
        v.add(aid, "area", top.name, "systems/areas", path=ctx.rel(top))
        for sub in sorted(x for x in top.iterdir() if x.is_dir()):
            n = sum(f.read_text(errors="replace").count("\n") for f in sub.rglob("*.cs"))
            if not n:
                continue
            sid = "d:" + ctx.rel(sub)
            v.add(sid, "area", sub.name, aid, path=ctx.rel(sub), m={"lines": n},
                  f=[["C# files", str(sum(1 for _ in sub.rglob('*.cs')))], ["Lines", str(n)]])
            lines[sid] = n
            lines[aid] = lines.get(aid, 0) + n
        v.records[aid]["m"] = {"lines": lines.get(aid, 0)}
    # assemblies
    v.add("systems/asm", "group", "Assemblies", "systems", d="Assembly definitions (most game code still lives in "
          "Assembly-CSharp; Docs/ASSEMBLY_SPLIT.md).")
    asms = {}
    for p in ctx.files("Assets", "*.asmdef"):
        try:
            a = json.loads(p.read_text(errors="replace"))
        except ValueError:
            continue
        asms[a.get("name", p.stem)] = (p, a)
    for name, (p, a) in sorted(asms.items()):
        third = not name.startswith("CosmicShore")
        gid = v.bucket("systems/asm", "third" if third else "ours", "Third-party" if third else "Ours")
        aid = f"asm:{name}"
        v.add(aid, "asm", name, gid, path=ctx.rel(p),
              f=[["Folder", ctx.rel(p.parent)], ["Platforms", ", ".join(a.get("includePlatforms", [])) or "all"]])
    for name, (p, a) in asms.items():
        refs = [f"asm:{r}" for r in a.get("references", []) if r in asms]
        if refs:
            v.rel(f"asm:{name}", "uses", refs)
        v.rel(f"asm:{name}", "code", "d:" + ctx.rel(p.parent), reverse=False)
    # principles
    pr = ctx.json("Docs/claude/principles.json", {})
    if pr.get("entries"):
        v.add("systems/principles", "group", "Principles", "systems", path="Docs/claude/principles.json",
              d=f"The principles ledger (measured {pr.get('measured', '')}): each rule in its owner's words, "
                "with the question that tests it.")
        merged: dict[str, list[dict]] = {}
        for e in pr["entries"]:
            if e.get("superseded_by") and e.get("superseded_how") == "merged":
                merged.setdefault(e["superseded_by"], []).append(e)
        for e in pr["entries"]:
            gid = v.bucket("systems/principles", f"area/{e.get('area', 'other')}", e.get("area", "other").capitalize())
            pid = f"rule:{e['id']}"
            srcs = [e.get("source") or {}] + [m.get("source") or {} for m in merged.get(e["id"], [])]
            fields = [["Owner", e.get("owner", "")], ["Date", e.get("date", "")], ["Test", e.get("test", "")],
                      ["Kind", e.get("kind", "")], ["Source", "; ".join(f"{s.get('file', '')}:{s.get('line', '')}" for s in srcs)]]
            if e.get("retired"):
                fields.append(["Retires", e["retired"]])
            if e.get("superseded_by"):
                fields.append(["Superseded by", f"{e['superseded_by']} ({e.get('superseded_how', '')}): {e.get('superseded_note', '')}"])
            v.add(pid, "principle", fa.first_sentences(e.get("rule", ""), 1, 100), gid, d=e.get("rule"),
                  body=e.get("words"), st="retired" if e.get("superseded_by") else e.get("status"),
                  who=[f"P:{w.strip()}" for w in re.split(r",\s*|\s+and\s+", e.get("owner") or "")
                       if re.fullmatch(r"[A-Z][\w.' -]*", w.strip())] or None, t=[e["date"], e["date"]] if e.get("date") else None,
                  f=fields)
            for s in srcs:
                if s.get("file"):
                    v.rel(pid, "docs", "f:" + s["file"], reverse=False)
            for who in re.split(r",\s*|\s+and\s+", e.get("owner") or ""):
                if re.fullmatch(r"[A-Z][\w.' -]*", who.strip()):  # "Shombith and Yash" is two people; "the designer" none
                    v.rel(pid, "by", f"P:{who.strip()}", reverse=False)
        for e in pr["entries"]:  # after every entry exists, so the live entry gets the reverse (supersedes) link
            if e.get("superseded_by"):
                v.rel(f"rule:{e['id']}", "supersededBy", f"rule:{e['superseded_by']}")
    v.lens_add("cs-lines", "C# lines", lines, unit="lines", rollup="none", scale="sqrt")
    v.lens = "cs-lines"
    return v
