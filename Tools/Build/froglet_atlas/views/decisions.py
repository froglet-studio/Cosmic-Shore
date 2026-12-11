"""Decisions view: what the studio has decided, who said it, when, and where it is written.

decisions > LOCKED rules (every line that says LOCKED, by the doc it is in) ; decisions > By person > month > each dated
statement ("Garrett, 2026-11-19: ...") found in CLAUDE.md and Docs/ ; decisions > Loop Atlas moves
(Docs/LoopAtlas/ledger.jsonl: propose, plan, develop, start, done, drop). A statement is the line or paragraph that
carries the attribution, so the words are the team's own.
"""
import json
import re

import froglet_atlas as fa

PEOPLE = ("Garrett", "Shombith", "Caleb", "Yash", "Iggy", "Andrew")
ATTR = re.compile(r"\b(" + "|".join(PEOPLE) + r")(?:'s)?[^.\n]{0,40}?\b(20\d\d-[01]\d-[0-3]\d)\b")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def paragraphs(text):
    """(line number, paragraph text) for every paragraph or list item, skipping code fences and tables."""
    out, buf, start, fence = [], [], 0, False
    for i, line in enumerate(text.split("\n"), 1):
        if line.startswith("```"):
            fence = not fence
            continue
        if fence or line.startswith("|"):
            continue
        s = line.strip()
        item = re.match(r"^(\s*[-*]|\s*\d+\.)\s", line)
        if not s or item or line.startswith("#"):
            if buf:
                out.append((start, " ".join(buf)))
            buf = []
            if s:
                buf, start = [re.sub(r"^#+\s*", "", s)], i
                if line.startswith("#"):
                    out.append((start, buf[0]))
                    buf = []
            continue
        if not buf:
            start = i
        buf.append(s)
    if buf:
        out.append((start, " ".join(buf)))
    return out


def clean(s):
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"^\s*([-*]|\d+\.)\s+", "", s)
    return s.strip()


def build(ctx):
    v = fa.View("decisions", "Decisions", "decisions", order=80, root_name="What we decided",
                blurb="LOCKED rules and every dated decision, by person and month, with the doc it lives in.",
                kinds={"rule": {"label": "LOCKED rule", "color": "#e8452c"},
                       "decision": {"label": "Decision", "color": "#f7c948"},
                       "move": {"label": "Atlas move", "color": "#4fc1c6"}, "group": {"label": "Group"}},
                status={"locked": "#e8452c", "propose": "#a978f2", "plan": "#58b4f0", "develop": "#f7c948",
                        "done": "#5bd38a", "drop": "#9aa7b8"},
                rels={"docs": "Written in", "by": "Who said it", "loops": "Loop", "decides": "Decides"},
                src=["CLAUDE.md", "Docs/**/*.md", "Docs/LoopAtlas/ledger.jsonl"], color="#e8452c")
    v.add("decisions/locked", "group", "LOCKED rules", "decisions",
          d="Rules nobody re-decides without the person who locked them.")
    v.add("decisions/people", "group", "By person", "decisions", d="Every statement with a name and a date.")
    seen = set()
    count, locked_by_doc, by_person = {}, {}, {}
    files = [ctx.repo / "CLAUDE.md"] + [p for p in ctx.files("Docs", "*.md")
                                        if "/code-out/" not in str(p) and "/views-out/" not in str(p)]
    for p in files:
        rel = ctx.rel(p)
        text = p.read_text(errors="replace")
        for line, para in paragraphs(text):
            is_locked = "LOCKED" in para
            m = ATTR.search(para)
            if not (m or is_locked):
                continue
            para = clean(para)
            words = fa.first_sentences(para, 4, 600)
            key = (m.group(1) if m else "", m.group(2) if m else "", re.sub(r"\W+", "", para.lower())[:90])
            if key in seen:
                continue
            seen.add(key)
            who, date = (m.group(1), m.group(2)) if m else (None, None)
            did = f"dec:{rel}#{line}"
            title = fa.first_sentences(re.sub(r"[*`_]", "", para), 1, 96)
            if is_locked:
                parent = v.bucket("decisions/locked", f"doc/{rel}", rel.split("/")[-1].replace(".md", ""),
                                  path=rel)
                locked_by_doc[f"f:{rel}"] = locked_by_doc.get(f"f:{rel}", 0) + 1
            elif who:
                pb = v.bucket("decisions/people", f"p/{who}", who, x=None)
                ym = date[:7]
                parent = v.bucket(pb, f"p/{who}/{ym}", f"{MONTHS[int(ym[5:]) - 1]} {ym[:4]}", t=[ym + "-01", ym + "-28"])
            else:
                continue
            v.add(did, "rule" if is_locked else "decision", title, parent, d=words, path=rel,
                  st="locked" if is_locked else None, who=[f"P:{who}"] if who else None,
                  t=[date, date] if date else None,
                  f=[["Who", who or "—"], ["When", date or "—"], ["Where", f"{rel}:{line}"]])
            v.rel(did, "docs", f"f:{rel}", reverse=False)
            if who:
                v.rel(did, "by", f"P:{who}", reverse=False)
                by_person[f"P:{who}"] = by_person.get(f"P:{who}", 0) + 1
            count[f"f:{rel}"] = count.get(f"f:{rel}", 0) + 1
    # Loop Atlas ledger
    v.add("decisions/ledger", "group", "Loop Atlas moves", "decisions",
          d="Every lifecycle step on the loop model (Docs/LoopAtlas/ledger.jsonl).")
    for i, line in enumerate(ctx.read("Docs/LoopAtlas/ledger.jsonl", "").splitlines()):
        if not line.strip():
            continue
        e = json.loads(line)
        parent = v.bucket("decisions/ledger", f"verb/{e.get('verb')}", e.get("verb", "?").capitalize())
        mid = f"dec:ledger/{i}"
        v.add(mid, "move", f"{e.get('verb')} {e.get('target')}", parent, d=e.get("text"), st=e.get("verb"),
              t=[e.get("at"), e.get("at")] if e.get("at") else None,
              who=[f"P:{e['by']}"] if e.get("by") and e["by"] != "Claude" else None,
              f=[["By", e.get("by", "")], ["At", e.get("at", "")], ["Target", e.get("target", "")]])
        tgt = e.get("target", "")
        if tgt and not tgt.startswith("P"):
            v.rel(mid, "loops", f"L:{tgt}", reverse=False)
        if e.get("by") and e["by"] != "Claude":
            v.rel(mid, "by", f"P:{e['by']}", reverse=False)
    v.lens_add("decisions-per-doc", "Decisions written", count, unit="decisions")
    v.lens_add("locked-per-doc", "LOCKED rules", locked_by_doc, unit="rules")
    v.lens_add("decisions-by-person", "Decisions said", by_person, unit="decisions")
    v.lens = "decisions-per-doc"
    v.loops_back = "decidedBy"  # a loop lists the decisions about it under Decided by
    return v
