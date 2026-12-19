#!/usr/bin/env python3
"""Amoebius test-scene sign-offs: keep what people signed off on the Froglet Atlas in the repo.

A sign-off is one `requests` row in the atlas database with step `signoff` (the Sign off form under a card's Test
scenes, Docs/LoopAtlas/page/froglet.template.html): {on: "scene:<Mode>/I<n>", fields: {verdict: right|off|broken,
build, missed, mode, game}, note, by, at}. The daily steward exports the database (/loop-atlas section 8) and runs:

    python3 Tools/Build/scene_signoffs.py ingest <export folder> [--names names.json]   # append new rows
    python3 Tools/Build/scene_signoffs.py list [--scene SkimRace/I2]                     # what was signed off
    python3 Tools/Build/scene_signoffs.py --self-test

Rows land in Docs/QA/scene_signoffs.jsonl, one JSON object per line, keyed by the database row id (re-running is a
no-op). The atlas Tests view colours each scene by its last sign-off; a game's `scene-signoffs` lens counts them.
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Docs/QA/scene_signoffs.jsonl"
VERDICTS = ("right", "off", "broken")


def read(path: Path = OUT) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def rows_from_export(folder: Path, names: dict) -> list[dict]:
    """Sign-off rows from a database export: <folder>/requests/<id>.json, each {"id", "data"} or the bare row."""
    out = []
    for f in sorted((folder / "requests").glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        rid, d = (doc.get("id", f.stem), doc["data"]) if isinstance(doc, dict) and "data" in doc else (f.stem, doc)
        if not isinstance(d, dict) or d.get("step") != "signoff":
            continue
        on, fl = str(d.get("on", "")), d.get("fields") or {}
        verdict = str(fl.get("verdict", ""))
        if not on.startswith("scene:") or verdict not in VERDICTS:
            continue
        out.append({"id": rid, "scene": on[len("scene:"):][:80], "verdict": verdict, "build": str(fl.get("build", ""))[:80],
                    "missed": str(fl.get("missed", ""))[:600], "note": str(d.get("note", ""))[:1000],
                    "game": str(fl.get("game", ""))[:80], "by": names.get(d.get("by") or "", "") or "a teammate",
                    "at": str(d.get("at", ""))[:40]})
    return out


def ingest(folder: Path, names: dict, path: Path = OUT) -> int:
    have = {r["id"] for r in read(path)}
    new = [r for r in rows_from_export(folder, names) if r["id"] not in have]
    if new:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            for r in sorted(new, key=lambda r: r["at"]):
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(new)


def self_test() -> int:
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "requests").mkdir()
        (t / "requests" / "a.json").write_text(json.dumps({"id": "a", "data": {"step": "signoff", "on": "scene:SkimRace/I2", "by": "u1",
                                                         "fields": {"verdict": "off", "build": "be @ 1"}, "note": "slow", "at": "2026-12-09T22:00Z"}}))
        (t / "requests" / "b.json").write_text(json.dumps({"id": "b", "data": {"step": "idea", "target": "x"}}))
        (t / "requests" / "c.json").write_text(json.dumps({"id": "c", "data": {"step": "signoff", "on": "G:x", "fields": {"verdict": "right"}}}))
        out = t / "s.jsonl"
        assert ingest(t, {"u1": "Garrett"}, out) == 1
        assert ingest(t, {"u1": "Garrett"}, out) == 0, "re-running adds nothing"
        r = read(out)[0]
        assert r["scene"] == "SkimRace/I2" and r["verdict"] == "off" and r["by"] == "Garrett", r
    print("scene_signoffs self-test: ok")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    a = sub.add_parser("ingest")
    a.add_argument("folder", type=Path)
    a.add_argument("--names", type=Path, help="JSON {person id: name}")
    a = sub.add_parser("list")
    a.add_argument("--scene")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd == "ingest":
        names = json.loads(a.names.read_text()) if a.names else {}
        print(f"{ingest(a.folder, names)} new sign-off(s) -> {OUT.relative_to(REPO)}")
    elif a.cmd == "list":
        for r in read():
            if not a.scene or r["scene"] == a.scene:
                print(f"{r['at'][:10]}  {r['scene']:<24} {r['verdict']:<7} {r['build']:<24} {r['by']}: {r['note'][:80]}")
    else:
        ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
