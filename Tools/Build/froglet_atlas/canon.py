"""The canon of Cosmic Shore (Docs/Canon/): its laws, findings, element grammar and faction work, and the machine
checks that find departures from it again.

`python3 Tools/Build/froglet_atlas canon` validates the four files and runs every check. Each check returns
observations (a target id and what is wrong). An observation that a finding already carries (the finding names the
check and lists the target, or the pair) is KNOWN; one that no finding carries is NEW: a departure nobody has written
up yet. `--strict` fails on NEW observations; without it the command fails only when the canon files themselves are
broken. The Canon view (views/canon.py) shows the same results on the atlas.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import froglet_atlas as fa

CANON = fa.REPO / "Docs" / "Canon"
ELEMENTS = {1: "Charge", 2: "Mass", 3: "Space", 4: "Time"}
VERDICTS = {"ok", "off", "mixed", "crossed", "none", "special", "stale"}
KINDS = {"inconsistency", "gap", "drift", "stale", "question", "duplicate"}
LAYERS = {"canon", "planned", "proposed"}
AUTHORITY = {"locked", "decided", "stated", "derived"}
SEVERITY = {"high", "medium", "low"}
CHECKS = {"element-grammar": "Every element slot reads as its element, and the Codex matches the ability maps",
          "faction-work": "Every founding faction does its type's work; every type has its designed work",
          "ledger-duplicates": "No rule is said twice in the principles ledger",
          "canon-ownership": "The README says canon is Froglet's; no lore, canon or pilot file grants an open license"}
DUP_JACCARD = 0.4


def _yaml(path: Path):
    import yaml
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def load(root: Path = CANON) -> dict:
    return {"laws": _yaml(root / "laws.yaml").get("laws") or [],
            "findings": _yaml(root / "findings.yaml").get("findings") or [],
            "grammar": _yaml(root / "grammar.yaml"),
            "factions": _yaml(root / "faction-work.yaml")}


def validate(c: dict) -> list[str]:
    """Structural errors in the canon files (missing fields, unknown laws, checks or words, duplicate ids)."""
    errs, seen = [], set()
    laws = {}
    for law in c["laws"]:
        lid = law.get("id", "")
        if not lid.startswith("law:") or lid in seen:
            errs.append(f"laws.yaml: bad or repeated id {lid!r}")
        seen.add(lid)
        laws[lid] = law
        for k in ("name", "law", "why", "theme", "layer", "authority"):
            if not law.get(k):
                errs.append(f"{lid}: no {k}")
        if law.get("layer") not in LAYERS:
            errs.append(f"{lid}: layer {law.get('layer')!r} is not one of {sorted(LAYERS)}")
        if law.get("authority") not in AUTHORITY:
            errs.append(f"{lid}: authority {law.get('authority')!r} is not one of {sorted(AUTHORITY)}")
        if law.get("check") and law["check"] not in CHECKS:
            errs.append(f"{lid}: unknown check {law['check']!r}")
        if not law.get("sources"):
            errs.append(f"{lid}: a law needs at least one dated source")
        for s in law.get("sources") or []:
            if not s.get("id") or not s.get("at"):
                errs.append(f"{lid}: a source needs id and at (its date): {s}")
    for f in c["findings"]:
        fid = f.get("id", "")
        if not fid.startswith("finding:") or fid in seen:
            errs.append(f"findings.yaml: bad or repeated id {fid!r}")
        seen.add(fid)
        for k in ("title", "kind", "law", "severity", "says", "evidence", "targets"):
            if not f.get(k):
                errs.append(f"{fid}: no {k}")
        if f.get("kind") not in KINDS:
            errs.append(f"{fid}: kind {f.get('kind')!r} is not one of {sorted(KINDS)}")
        if f.get("severity") not in SEVERITY:
            errs.append(f"{fid}: severity {f.get('severity')!r} is not one of {sorted(SEVERITY)}")
        if f.get("law") and f["law"] not in laws:
            errs.append(f"{fid}: law {f['law']!r} is not in laws.yaml")
        if f.get("check") and f["check"] not in CHECKS:
            errs.append(f"{fid}: unknown check {f['check']!r}")
        for e in f.get("evidence") or []:
            if not e.get("id") or not e.get("at"):
                errs.append(f"{fid}: evidence needs id and at (its date): {e}")
        res = f.get("resolution")
        if res is not None and (res.get("state") not in {"met", "partly"} or not res.get("at") or not res.get("note")):
            errs.append(f"{fid}: resolution needs state (met|partly), at and note: {res}")
    g = c["grammar"]
    for el in ELEMENTS.values():
        if el not in (g.get("grammar") or {}):
            errs.append(f"grammar.yaml: no reading for {el}")
    cells = set()
    for cell in g.get("cells") or []:
        key = (cell.get("vessel"), cell.get("element"))
        if key in cells:
            errs.append(f"grammar.yaml: {key} twice")
        cells.add(key)
        if cell.get("verdict") not in VERDICTS:
            errs.append(f"grammar.yaml: {key} verdict {cell.get('verdict')!r} is not one of {sorted(VERDICTS)}")
    for t in (c["factions"].get("types") or []):
        if t.get("status") not in {"kept", "renamed", "dropped", "new"}:
            errs.append(f"faction-work.yaml: {t.get('type')} status {t.get('status')!r}")
    return errs


# ---------------------------------------------------------------------------------------------------------------
# checks: each returns [{"check", "target", "text", "pair"?}]
def ability_maps(repo: Path = fa.REPO) -> dict[str, dict[str, str]]:
    """Vessel -> element -> AbilityLabel, read from Assets/Resources/ElementalAbilityMaps/*.asset."""
    out = {}
    for p in sorted((repo / "Assets/Resources/ElementalAbilityMaps").glob("*.asset")):
        cur, labels = None, {}
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"\s*- Element: (\d+)", line)
            if m:
                cur = ELEMENTS.get(int(m.group(1)))
                continue
            m = re.match(r"\s*AbilityLabel: (.*)$", line)
            if m and cur:
                labels[cur] = m.group(1).strip().strip("'\"")
                cur = None
        out[p.stem] = labels
    return out


def check_element_grammar(c: dict, repo: Path = fa.REPO) -> list[dict]:
    obs = []
    codex = json.loads((repo / "Docs/FleetCodex/abilities.json").read_text(encoding="utf-8"))
    maps = ability_maps(repo)
    cells = {(x["vessel"], x["element"]): x for x in c["grammar"].get("cells") or []}
    for v in sorted(maps):
        if v not in codex:
            obs.append({"check": "element-grammar", "target": f"V:{v}",
                        "text": f"{v} has an ability map but no Fleet Codex entry"})
    for v, els in codex.items():
        if v.startswith("_"):
            continue
        for el in ELEMENTS.values():
            e = els.get(el)
            if not e:
                continue
            tid = f"A:{v}/{el}"
            label = maps.get(v, {}).get(el)
            if label and e.get("ability") and label != e["ability"]:
                obs.append({"check": "element-grammar", "target": tid,
                            "text": f"Codex says {e['ability']!r}, the ability map says {label!r}"})
            cell = cells.get((v, el))
            if cell is None:
                obs.append({"check": "element-grammar", "target": tid, "text": "no grammar verdict for this slot yet"})
                continue
            if (cell.get("seen") or "").strip() != (e.get("scales") or "").strip():
                obs.append({"check": "element-grammar", "target": tid,
                            "text": "the Codex's scaling text changed since the verdict: judge it again"})
            if cell["verdict"] in {"off", "mixed", "crossed", "none"}:
                g = c["grammar"]["grammar"]
                obs.append({"check": "element-grammar", "target": tid,
                            "text": f"{el} should read as {g[el]['reads']}; here it is {cell['verdict']}"
                                    + (f" ({cell.get('reads')})" if cell.get("reads") not in (None, "-") else "")})
    return obs


def check_faction_work(c: dict, repo: Path = fa.REPO) -> list[dict]:
    import yaml
    obs = []
    lore = (yaml.safe_load((repo / "Docs/Lore/factions.yaml").read_text(encoding="utf-8")) or {}).get("entries") or []
    types = {t["now"]: t for t in c["factions"].get("types") or [] if t.get("now")}
    canon_name = {n.lower(): n for n in types}
    lore_types = {canon_name.get(e["name"].replace(" ", "").lower(), e["name"]): e
                  for e in lore if e.get("kind") == "faction-type"}
    for name, t in types.items():
        if name not in lore_types and t["status"] != "dropped":
            obs.append({"check": "faction-work", "target": "lore:factions",
                        "text": f"faction type {name} is in the 2025 work table but not in lore"})
        lt = lore_types.get(name)
        if not lt:
            continue
        tid = f"lore:{lt['id']}"
        if t["status"] == "new":
            obs.append({"check": "faction-work", "target": tid,
                        "text": f"{name} has no designed work, ranks or trades (the 2025 board predates it)"})
        if t["status"] == "renamed":
            obs.append({"check": "faction-work", "target": tid, "text": f"{t['type']} on the 2025 board is {name} now"})
    for name in lore_types:
        if name not in types:
            obs.append({"check": "faction-work", "target": f"lore:{lore_types[name]['id']}",
                        "text": f"{name} is in lore but has no row in faction-work.yaml"})
    for e in lore:
        if e.get("kind") != "faction":
            continue
        t = types.get(e.get("type", ""))
        if not t:
            continue
        txt = " ".join([e.get("summary", "")] + [a.get("line", "") for a in e.get("also") or []]).lower()
        if not any(re.search(r"\b" + re.escape(w.lower()), txt) for w in t.get("lexicon") or []):
            obs.append({"check": "faction-work", "target": f"lore:{e['id']}",
                        "text": f"its work says none of a {e['type']}'s words ({', '.join(t.get('lexicon') or [])})"})
    traded = [t for t in types.values() if t.get("trades")]
    for t in traded:
        lt = lore_types.get(t["now"])
        # a type's trades are in lore when it lists them (`trades_with` / `preys_on`, finding:faction-trades) or its
        # summary names another type
        listed = (lt or {}).get("trades_with") or (lt or {}).get("preys_on")
        if lt and not listed and not any(o in (lt.get("summary") or "") for o in types if o != t["now"]):
            obs.append({"check": "faction-work", "target": "lore:factions",
                        "text": f"{t['now']}: lore names none of its designed trades ({'; '.join(t['trades'])})"})
    return obs


def _toks(s: str) -> set:
    return {w for w in re.findall(r"[a-z]+", s.lower()) if len(w) > 3}


def check_ledger_duplicates(c: dict, repo: Path = fa.REPO) -> list[dict]:
    entries = json.loads((repo / "Docs/claude/principles.json").read_text(encoding="utf-8")).get("entries") or []
    # live = not superseded (principles.py); `retired` names what a rule retired, not that the entry is retired
    live = [p for p in entries if not p.get("superseded_by")]
    toks = {p["id"]: _toks(p.get("rule", "") + " " + p.get("words", "")) for p in live}
    ids = list(toks)
    obs = []
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ta, tb = toks[a], toks[b]
            if ta and tb and len(ta & tb) / len(ta | tb) >= DUP_JACCARD:
                obs.append({"check": "ledger-duplicates", "target": f"rule:{a}", "pair": [a, b],
                            "text": f"{a} and {b} say nearly the same thing"})
    return obs


# law:canon-is-froglets (OWNERSHIP.md): the README says which layer is open, and no canon file grants a license.
OWNERSHIP_DIRS = ("Docs/Lore", "Docs/Canon", "Docs/Pilots")
OPEN_GRANT = re.compile(r"creativecommons\.org/(licenses|publicdomain)|SPDX-License-Identifier:\s*\S"
                        r"|^\s*\"?licen[cs]e\"?\s*:\s*\"?(CC|MIT|Apache|GPL|BSD|Unlicense|public)", re.I | re.M)


def check_canon_ownership(c: dict, repo: Path = fa.REPO) -> list[dict]:
    obs = []
    readme = repo / "README.md"
    if "Docs/Canon/OWNERSHIP.md" not in (readme.read_text(encoding="utf-8") if readme.exists() else ""):
        obs.append({"check": "canon-ownership", "target": "f:README.md",
                    "text": "the README does not say that the HyperSea's canon is Froglet's (link Docs/Canon/OWNERSHIP.md)"})
    for d in OWNERSHIP_DIRS:
        for p in sorted((repo / d).rglob("*")) if (repo / d).exists() else []:
            if not p.is_file():
                continue
            rel = p.relative_to(repo).as_posix()
            if p.name.upper().startswith(("LICENSE", "LICENCE", "COPYING")):
                obs.append({"check": "canon-ownership", "target": f"f:{rel}", "text": "a license file inside canon"})
                continue
            if p.suffix.lower() not in {".md", ".yaml", ".yml", ".json", ".txt", ".html"}:
                continue
            m = OPEN_GRANT.search(p.read_text(encoding="utf-8", errors="ignore"))
            if m:
                obs.append({"check": "canon-ownership", "target": f"f:{rel}",
                            "text": f"grants or names an open license on canon: {m.group(0).strip()[:60]!r}"})
    return obs


RUNNERS = {"element-grammar": check_element_grammar, "faction-work": check_faction_work,
           "ledger-duplicates": check_ledger_duplicates, "canon-ownership": check_canon_ownership}


def run_checks(c: dict, repo: Path = fa.REPO) -> dict[str, list[dict]]:
    """check id -> observations, each marked with `finding` (the finding that carries it) or None (NEW)."""
    out = {}
    for cid, fn in RUNNERS.items():
        try:
            obs = fn(c, repo)
        except (OSError, ValueError, KeyError) as e:
            obs = [{"check": cid, "target": "", "text": f"the check could not run: {e}", "error": True}]
        for o in obs:
            o["finding"] = None
            for f in c["findings"]:
                if f.get("check") != cid:
                    continue
                pairs = [sorted(p) for p in f.get("pairs") or []]
                if ("pair" in o and sorted(o["pair"]) in pairs) or ("pair" not in o and o["target"] in (f.get("targets") or [])):
                    o["finding"] = f["id"]
                    break
        out[cid] = obs
    return out


def run(strict: bool = False) -> int:
    c = load()
    errs = validate(c)
    for e in errs:
        print("  ERROR " + e)
    res = run_checks(c)
    new = 0
    print(f"canon: {len(c['laws'])} laws, {len(c['findings'])} findings, "
          f"{len(c['grammar'].get('cells') or [])} grammar verdicts, {len(c['factions'].get('types') or [])} faction types")
    for cid, obs in res.items():
        known = [o for o in obs if o["finding"]]
        fresh = [o for o in obs if not o["finding"]]
        new += len(fresh)
        print(f"  {'ok  ' if not fresh else 'NEW '} {cid}: {len(known)} known, {len(fresh)} new  ({CHECKS[cid]})")
        for o in fresh[:25]:
            print(f"       {o['target']}: {o['text']}")
    if errs:
        print(f"{len(errs)} errors in Docs/Canon")
        return 1
    if new and strict:
        print(f"{new} departures no finding carries yet: write them into Docs/Canon/findings.yaml")
        return 1
    return 0
