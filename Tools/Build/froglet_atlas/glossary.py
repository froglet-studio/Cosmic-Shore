"""The Froglet Atlas glossary: read Docs/LoopAtlas/glossary.yaml, write GLOSSARY.md, lint for phrases to avoid.

  python3 Tools/Build/froglet_atlas terms            # lint the atlas's docs, pages, tools and skills; check GLOSSARY.md
  python3 Tools/Build/froglet_atlas terms --write    # rewrite GLOSSARY.md from glossary.yaml
  python3 Tools/Build/froglet_atlas terms --strict   # exit 1 on any phrase to avoid, not only on a stale GLOSSARY.md

`froglet_atlas check` runs the same lint and prints its hits as warnings.
"""
from __future__ import annotations

import re
from pathlib import Path

import froglet_atlas as fa

SRC = fa.ATLAS / "glossary.yaml"
MD = fa.ATLAS / "GLOSSARY.md"
TERM_KEYS = {"id", "term", "group", "is", "code", "aka", "avoid", "see"}

# Where the atlas's words are written. Generated files that quote old notes (BOARD.md) and the glossary itself are left
# out: a note someone left on the map keeps their words.
LINT_GLOBS = [
    "Docs/LoopAtlas/*.md",
    "Docs/LoopAtlas/page/*.html",
    "Docs/LoopAtlas/model/rework.yaml",
    "Docs/LoopAtlas/model/tour.yaml",
    "Tools/Build/froglet_atlas/*.py",
    "Tools/Build/froglet_atlas/views/*.py",
    "Tools/Build/loop_atlas.py",
    "Tools/Build/vessel_rework.py",
    "Docs/Onboarding/*.md",
    ".claude/skills/loop-atlas/SKILL.md",
    ".claude/skills/froglet-atlas/SKILL.md",
]
LINT_SKIP = {"Docs/LoopAtlas/BOARD.md", "Docs/LoopAtlas/GLOSSARY.md", "Docs/LoopAtlas/GENES.md",
             "Tools/Build/froglet_atlas/glossary.py"}


def load(path: Path = SRC) -> dict:
    import yaml
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def validate(g: dict) -> list[str]:
    errs = []
    groups = {x["id"] for x in g.get("groups", [])}
    ids, words = set(), {}
    for t in g.get("terms", []):
        tid = t.get("id", "?")
        extra = set(t) - TERM_KEYS
        if extra:
            errs.append(f"glossary: {tid}: unknown keys {sorted(extra)}")
        for k in ("id", "term", "group", "is"):
            if not t.get(k):
                errs.append(f"glossary: {tid}: missing {k}")
        if tid in ids:
            errs.append(f"glossary: {tid}: id used twice")
        ids.add(tid)
        w = str(t.get("term", "")).lower()
        if w in words:
            errs.append(f"glossary: '{t.get('term')}' is the term of both {words[w]} and {tid}")
        words[w] = tid
        if t.get("group") not in groups:
            errs.append(f"glossary: {tid}: group '{t.get('group')}' is not in groups")
        for a in t.get("avoid") or []:
            if not (isinstance(a, list) and len(a) == 2 and all(isinstance(s, str) and s for s in a)):
                errs.append(f"glossary: {tid}: avoid entries are [phrase, say instead]")
    for t in g.get("terms", []):
        for s in t.get("see") or []:
            if s not in ids:
                errs.append(f"glossary: {t['id']}: see '{s}' is not a term id")
    return errs


def avoid_rules(g: dict) -> list[tuple[re.Pattern, str, str]]:
    out = []
    for t in g.get("terms", []):
        for phrase, instead in t.get("avoid") or []:
            out.append((re.compile(r"(?<![\w-])" + re.escape(phrase) + r"(?![\w-])"), phrase, instead))
    return out


def lint(g: dict, repo: Path = fa.REPO) -> list[str]:
    rules = avoid_rules(g)
    hits = []
    seen = set()
    for pat in LINT_GLOBS:
        for p in sorted(repo.glob(pat)):
            rel = str(p.relative_to(repo)).replace("\\", "/")
            if rel in LINT_SKIP or rel in seen or not p.is_file():
                continue
            seen.add(rel)
            for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                for rx, phrase, instead in rules:
                    if rx.search(line):
                        hits.append(f"{rel}:{n}: '{phrase}' -> say '{instead}'")
    return hits


def render(g: dict) -> str:
    by_group: dict[str, list] = {}
    for t in g["terms"]:
        by_group.setdefault(t["group"], []).append(t)
    names = {t["id"]: t["term"] for t in g["terms"]}
    L = [
        "# Froglet Atlas glossary",
        "",
        "<!-- Generated from glossary.yaml by `python3 Tools/Build/froglet_atlas terms --write`. Edit the YAML, not this"
        " file. -->",
        "",
        "Garrett, 2026-12-09: \"we need the terminology so others can work on this and add their features and tools"
        " too.\" These are the words the atlas's pages, docs, tools and skills use. Use them in UI labels, docs, commit"
        " messages and prompts; reuse one before minting a new one, and add a new one to `glossary.yaml` in the PR that"
        " needs it. **Also known as** lists older or informal words that mean the same thing: fine in old text, not in"
        " new UI. **Avoid** phrases are flagged by `froglet_atlas terms`. The same terms are a view of the atlas"
        " (Terms), beside the loop ladder from `model/vocabulary.yaml`. How to add a view, a lens, a workbench or a"
        " tool: `CONTRIBUTING.md`.",
        "",
    ]
    for grp in g["groups"]:
        ts = by_group.get(grp["id"], [])
        if not ts:
            continue
        L += [f"## {grp['name']}", "", grp.get("is", ""), "", "| Term | What it is | Where it lives | Also known as |",
              "| --- | --- | --- | --- |"]
        for t in ts:
            is_ = " ".join(str(t["is"]).split())
            if t.get("see"):
                is_ += " See: " + ", ".join(names.get(s, s) for s in t["see"]) + "."
            aka = ", ".join(t.get("aka") or [])
            av = "; ".join(f"not \"{a}\"" for a, _ in (t.get("avoid") or []))
            if av:
                aka = (aka + ". " if aka else "") + "Avoid: " + av
            code = " ".join(str(t.get("code", "")).split())
            L.append(f"| **{t['term']}** | {is_.replace('|', '/')} | {code.replace('|', '/')} | {aka.replace('|', '/')} |")
        L.append("")
    return "\n".join(L).rstrip() + "\n"


def run(write: bool = False, strict: bool = False) -> int:
    g = load()
    errs = validate(g)
    for e in errs:
        print("  ERROR " + e)
    if errs:
        return 1
    text = render(g)
    if write:
        MD.write_text(text, encoding="utf-8")
        print(f"wrote {MD.relative_to(fa.REPO)} ({len(g['terms'])} terms)")
    elif not MD.exists() or MD.read_text(encoding="utf-8") != text:
        print("  ERROR GLOSSARY.md is out of date: python3 Tools/Build/froglet_atlas terms --write")
        return 1
    hits = lint(g)
    for h in hits:
        print(("  ERROR " if strict else "  warn  ") + h)
    print(f"glossary: {len(g['terms'])} terms, {len(hits)} phrase(s) to replace")
    return 1 if strict and hits else 0
