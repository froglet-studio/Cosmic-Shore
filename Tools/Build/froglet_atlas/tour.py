"""The first-run tour and the "?" keys panel: load Docs/LoopAtlas/model/tour.yaml, check it, hand it to the page.

The build writes `page_json()` into views/atlas.json as `tour`; the page (Docs/LoopAtlas/page/froglet.template.html,
the TOUR block) spotlights each step's element and reads the words from there, so anyone edits the words in the YAML.
The check refuses a step whose selectors name an id the page does not have, so a renamed control cannot leave a step
pointing at nothing. Writes no files.
"""
from __future__ import annotations

import re
from pathlib import Path

import froglet_atlas as fa

SRC = fa.ATLAS / "model" / "tour.yaml"
PAGE = fa.ATLAS / "page" / "froglet.template.html"
TOP_KEYS = {"title", "foot", "deep_hint", "next", "back", "done", "skip", "steps", "help", "keys"}
STEP_KEYS = {"id", "at", "title", "say", "needs", "unless"}
MIN_STEPS, MAX_STEPS = 3, 7
SAY_MAX = 170  # one plain sentence


def load(path: Path = SRC) -> dict:
    import yaml
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def check(doc: dict, page: str | None = None) -> list[str]:
    """Every problem with a tour document; empty when it is sound."""
    out: list[str] = []
    if not isinstance(doc, dict):
        return ["tour: the document must be a mapping"]
    for k in sorted(set(doc) - TOP_KEYS):
        out.append(f"tour: unknown key {k!r}")
    for k in ("title", "foot", "next", "back", "done", "skip"):
        if not str(doc.get(k) or "").strip():
            out.append(f"tour: {k} is missing")
    steps = doc.get("steps") or []
    if not MIN_STEPS <= len(steps) <= MAX_STEPS:
        out.append(f"tour: {len(steps)} steps; a first-run tour has {MIN_STEPS} to {MAX_STEPS}")
    ids = set()
    page = page if page is not None else (PAGE.read_text(encoding="utf-8") if PAGE.exists() else "")
    for i, s in enumerate(steps):
        where = f"tour step {i + 1} ({(s or {}).get('id', '?')})"
        if not isinstance(s, dict):
            out.append(f"{where}: must be a mapping")
            continue
        for k in sorted(set(s) - STEP_KEYS):
            out.append(f"{where}: unknown key {k!r}")
        for k in ("id", "title", "say"):
            if not str(s.get(k) or "").strip():
                out.append(f"{where}: {k} is missing")
        if s.get("id") in ids:
            out.append(f"{where}: id repeats")
        ids.add(s.get("id"))
        say = str(s.get("say") or "")
        if len(say) > SAY_MAX:
            out.append(f"{where}: say is {len(say)} characters; one plain sentence is at most {SAY_MAX}")
        at = s.get("at")
        if not isinstance(at, list) or not at or not all(isinstance(x, str) and x.strip() for x in at):
            out.append(f"{where}: at must be a list of CSS selectors")
            continue
        for sel in at:
            for el_id in re.findall(r"#([A-Za-z][\w-]*)", sel):
                if page and f'id="{el_id}"' not in page:
                    out.append(f"{where}: {sel!r} names #{el_id}, which the page does not have")
    for i, k in enumerate(doc.get("keys") or []):
        if not isinstance(k, dict) or not k.get("keys") or not str(k.get("does") or "").strip():
            out.append(f"tour keys entry {i + 1}: needs keys (a list) and does")
    return out


def page_json(doc: dict | None = None) -> dict:
    doc = load() if doc is None else doc
    errs = check(doc)
    if errs:
        raise ValueError("; ".join(errs))
    return doc


def self_test() -> list[str]:
    """What the check must refuse; returns the failures."""
    bad = []
    good = load()
    if check(good):
        bad.append("the committed tour.yaml fails its own check: " + "; ".join(check(good)))
    one = dict(good, steps=good["steps"][:1])
    if not any("steps" in e for e in check(one)):
        bad.append("a one-step tour was not refused")
    gone = dict(good, steps=[dict(good["steps"][0], at=["#no-such-control"])] + good["steps"][1:])
    if not any("does not have" in e for e in check(gone)):
        bad.append("a step pointing at an id the page lacks was not refused")
    long = dict(good, steps=[dict(good["steps"][0], say="word " * 60)] + good["steps"][1:])
    if not any("one plain sentence" in e for e in check(long)):
        bad.append("a step longer than a sentence was not refused")
    return bad
