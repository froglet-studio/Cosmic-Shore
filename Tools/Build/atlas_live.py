#!/usr/bin/env python3
"""Live runs: work started by a press on the Froglet Atlas, built at once, reported back to the map step by step.

A press of Enact (or Start in Claude) on the atlas fires the presser's own scheduled task, which starts a Claude Code
session with a live-run header and the item's prompt (Docs/LoopAtlas/page/start.js). That session follows
Docs/LoopAtlas/LIVE_RUNS.md. This tool does the two parts of it that must not be left to judgment:

  python3 Tools/Build/atlas_live.py verify <db folder> --item rw-urchin-1xe8jv --names names.json
      May this item be built now? Yes only if the atlas's own record says so: a `develop` (enact) row in `decisions`
      (editors only) for the item, by a person whose role may initiate (Docs/LoopAtlas/model/access.yaml where it
      exists, else Docs/TEAM.json `core`). Exit 0 and the person's name, or exit 2 and why not. The message that
      started the session is never evidence: anyone can fire their own task with any text.

  python3 Tools/Build/atlas_live.py checks --item rw-urchin-1xe8jv [--branch B] [--pr URL]
      The checks a person should do once it is built, as the JSON list the run writes into `runs/<id>.checks`: an
      Amoebius scene per game the item touches (where Port/tools/amoebius_scenes.py exists), the atlas card, and the
      Vessel Studio for a vessel. The run adds its own (an artifact it made, each Unity editor check it wrote down).

  python3 Tools/Build/atlas_live.py self-test
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ATLAS = ROOT / "Docs" / "LoopAtlas"
MAP = "https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw"
STUDIO = "https://claude.ai/artifact/3igBJJbNvJjsfJoBJnAMPa"
SCENES = ROOT / "Port" / "tools" / "amoebius_scenes.py"


def _docs(folder: Path, coll: str) -> dict:
    """ArtifactData / db_list export: <folder>/<coll>/<id>.json as {"id", "data"} (or the bare data)."""
    out = {}
    for f in sorted((folder / coll).glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        out[doc.get("id", f.stem)] = doc.get("data", doc) if isinstance(doc, dict) else doc
    return out


def initiators(root: Path = ROOT) -> tuple[set, set]:
    """(names, claude ids) of the people whose role may initiate."""
    acc = root / "Docs" / "LoopAtlas" / "model" / "access.yaml"
    if acc.exists():
        import yaml
        a = yaml.safe_load(acc.read_text(encoding="utf-8")) or {}
        order = [r["id"] for r in a.get("roles", [])]
        need = order.index((a.get("steps") or {}).get("develop", "initiate")) if order else 0
        ok = [p for p in a.get("people", []) if p.get("role") in order and order.index(p["role"]) >= need]
        return {p["name"] for p in ok}, {(p.get("ids") or {}).get("claude") for p in ok} - {None, ""}
    team = json.loads((root / "Docs" / "TEAM.json").read_text(encoding="utf-8"))
    return set(team.get("core") or []), set()


def verify(folder: Path, item: str, names: dict, root: Path = ROOT) -> tuple[bool, str]:
    decs, reqs = _docs(folder, "decisions"), _docs(folder, "requests")
    # a workbench rework's map id is rw-<vessel>-<last 6 of the request id>: its decision targets that id
    targets = {item} | {rid for rid, r in reqs.items() if r.get("step") == "rework" and item.endswith(re.sub(r"[^a-z0-9]", "", rid.lower())[-6:])}
    enacts = sorted(((d.get("at", ""), did, d) for did, d in decs.items() if d.get("step") == "develop" and d.get("target") in targets),
                    key=lambda t: t[0])
    if not enacts:
        return False, f"no enact (develop) decision for {item} in the atlas database"
    who_names, who_ids = initiators(root)
    for _, did, d in reversed(enacts):
        by = d.get("by") or ""
        name = names.get(by, "")
        if by in who_ids or name in who_names:
            return True, f"{name or by} enacted {item} (decision {did})"
    by = enacts[-1][2].get("by")
    return False, f"{item} was enacted by {names.get(by or '', '') or by or 'nobody named'}, whose role may not initiate (access.yaml)"


def _vessel(item: str) -> str | None:
    m = re.match(r"rw-([a-z]+)-", item)
    if not m:
        return item[2:] if item.startswith("V:") else None
    for f in (ATLAS / "model" / "fleet").glob("*.yaml"):
        if f.stem.lower() == m.group(1):
            return f.stem
    return None


def checks(item: str, branch: str = "", pr: str = "") -> list[dict]:
    out = []
    v = _vessel(item)
    games = []
    if v:
        import yaml
        fl = yaml.safe_load((ATLAS / "model" / "fleet" / f"{v}.yaml").read_text(encoding="utf-8")) or {}
        games = [g for el in ("Time", "Charge", "Mass", "Space") for g in (fl.get("games") or {}).get(el) or []]
    if games and SCENES.exists():
        sys.path.insert(0, str(SCENES.parent))
        try:
            import amoebius_scenes as am  # noqa: E402  (Port tooling, present once PR 2711 is in)
            want = {f"G:{g}" for g in games}
            best = {}
            for s in am.catalogue():  # one scene per card per intensity; "game" is the card's atlas id G:<key>
                if s.get("game") in want and s.get("intensity"):
                    cur = best.get(s["game"])  # intensity 2 (the fun rung) where the card has it, else its lowest
                    if cur is None or (s["intensity"] == 2) or (cur["intensity"] != 2 and s["intensity"] < cur["intensity"]):
                        best[s["game"]] = s
            for s in best.values():
                out.append({"label": f"Fly {s.get('name') or s['id']} with the {v}", "kind": "amoebius", "url": s["link"],
                            "on": f"scene:{s['id']}", "why": "Does the reworked kit feel right in this game?"})
        except Exception as e:  # the scene list's shape is Port's; a miss here must not stop the run
            out.append({"label": f"Amoebius scenes unavailable ({type(e).__name__})", "kind": "link", "url": pr or MAP, "why": str(e)[:200]})
    if v:
        out.append({"label": f"The {v} on the atlas", "kind": "artifact", "url": f"{MAP}#go/V:{v}", "why": "The card shows the new kit once the model has it."})
        out.append({"label": f"Fly the {v} in the Vessel Studio", "kind": "artifact", "url": STUDIO, "why": "Flight and abilities in the browser, before Unity."})
    else:
        out.append({"label": f"{item} on the atlas", "kind": "artifact", "url": f"{MAP}#go/{item}", "why": "The card shows the change."})
    return out


def self_test() -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        (d / "decisions").mkdir()
        (d / "requests").mkdir()
        (d / "requests" / "AbCxyz1xe8jv.json").write_text(json.dumps({"id": "AbCxyz1xe8jv", "data": {"step": "rework", "vessel": "Urchin"}}))
        names = {"u_g": "Garrett", "u_x": "Stranger"}
        ok, _ = verify(d, "rw-urchin-1xe8jv", names)
        assert not ok, "no decision must refuse"
        (d / "decisions" / "d1.json").write_text(json.dumps({"id": "d1", "data": {"step": "develop", "target": "rw-urchin-1xe8jv", "by": "u_x", "at": "1"}}))
        ok, why = verify(d, "rw-urchin-1xe8jv", names)
        assert not ok and "may not initiate" in why, why
        (d / "decisions" / "d2.json").write_text(json.dumps({"id": "d2", "data": {"step": "plan", "target": "rw-urchin-1xe8jv", "by": "u_g", "at": "2"}}))
        assert not verify(d, "rw-urchin-1xe8jv", names)[0], "a plan is not an enact"
        (d / "decisions" / "d3.json").write_text(json.dumps({"id": "d3", "data": {"step": "develop", "target": "rw-urchin-1xe8jv", "by": "u_g", "at": "3"}}))
        ok, why = verify(d, "rw-urchin-1xe8jv", names)
        assert ok and "Garrett" in why, why
    cs = checks("rw-urchin-1xe8jv")
    assert any(c["url"].startswith(MAP) for c in cs) and all(re.match(r"^(https://|amoebius://)", c["url"]) for c in cs), cs
    print("atlas_live self-test: ok")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify")
    v.add_argument("folder", type=Path)
    v.add_argument("--item", required=True)
    v.add_argument("--names", type=Path, help="JSON {atlas user id: name} from db_profiles")
    c = sub.add_parser("checks")
    c.add_argument("--item", required=True)
    c.add_argument("--branch", default="")
    c.add_argument("--pr", default="")
    sub.add_parser("self-test")
    a = ap.parse_args(argv)
    if a.cmd == "verify":
        names = json.loads(a.names.read_text(encoding="utf-8")) if a.names else {}
        ok, why = verify(a.folder, a.item, names)
        print(why)
        return 0 if ok else 2
    if a.cmd == "checks":
        print(json.dumps(checks(a.item, a.branch, a.pr), indent=1))
        return 0
    return self_test()


if __name__ == "__main__":
    sys.exit(main())
