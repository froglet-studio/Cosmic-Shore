"""Snapshot the team's tasks for the atlas's Tasks page and `tasks` view: Docs/LoopAtlas/views-in/tasks/tasks.json.

Froglet is moving its project management from Notion to the Froglet Atlas (Garrett, 2026-12-11: "we need tools so
that jake can use the froglet atlas and stop updating notion"). Where the data lives (Docs/LoopAtlas/TASKS.md):

- **The live atlas database** (collections `tasks`, `taskcomments`, `calls`) is the source of truth from the cutover.
  The Tasks page (tasks.html) writes there, in real time, for everyone at once.
- **This snapshot** is the committed copy: the Notion import it started from, plus every database change folded in by
  `--from-db` (the daily steward run does it). History, CI, the `tasks` view and Claude sessions read it.
- **Notion** is a frozen archive from the import date. Nothing here writes to Notion.

Three ways in, one output:

    # 1. The Notion import (done once, 2026-12-11): a Claude session's Notion connector dumps the trackers as JSON
    python3 Tools/Build/froglet_atlas/fetch_tasks.py --notion <dir with jog2026.json, notes.json, lanes.json>

    # 2. Fold the live database back into the snapshot (db_list each collection into <dir>/<collection>/<id>.json
    #    as {"id", "data"}, the same export the steward's `gather` reads)
    python3 Tools/Build/froglet_atlas/fetch_tasks.py --from-db <dir>

    # 3. Check the snapshot (CI runs this through `froglet_atlas check`)
    python3 Tools/Build/froglet_atlas/fetch_tasks.py --check

The Notion dump files: jog2026.json is the Jog Builds Table 2026 as a JSON list (keys u, c, id, ds, de, cat, note, ms,
rep, pri, type, as, st, proj, t, fr, ck: one SQL `json_group_array` over the data source); notes.json is the "Notes
staging area" page as the connector's fetch returns it ({"text": ...}); lanes.json is the Swimlanes database.

Privacy: no email addresses and no Notion user ids are written. People are first names: the core four and the
collaborators named in Docs/TEAM.json or below; anyone else is "Notion guest <4 hex>", which a person can rename in
PEOPLE. Full call notes stay in Notion: only each call's title, speakers, counts and the lines still marked for action
(make a task, send to Garrett/Caleb, update a document) are kept.
"""
from __future__ import annotations

import argparse
import collections
import datetime as _dt
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = REPO / "Docs" / "LoopAtlas" / "views-in" / "tasks"
sys.path.insert(0, str(HERE.parent))

# Notion user ids (first 8 hex digits only) -> the name the atlas uses. Found 2026-12-11 from the workspace's members,
# its guest search, and the per-person views on Caleb's Dashboard of Dashboards. A person not here is "Notion guest".
PEOPLE = {"2ded6dbb": "Garrett", "92c56657": "Caleb", "1c5d872b": "Shombith", "124d872b-594c-8192": "Yash",
          "3d8d872b": "Jake", "1c87a4a3": "Will", "2b2d872b": "Sally"}
# A Notion permission group (a whole team assigned at once)
GROUP = "Team"

# The vocabulary the Jog Builds Table used, kept as is so nobody relearns words. "Jog" is Froglet's sprint.
STATUSES = [
    {"id": "Known", "is": "Known about, not yet taken up.", "open": True},
    {"id": "Open", "is": "Ready for someone to take.", "open": True},
    {"id": "In Frogress", "is": "Someone is on it now.", "open": True},
    {"id": "Paused", "is": "Started, then put down.", "open": True},
    {"id": "Test", "is": "Built; waiting for someone to test it.", "open": True},
    {"id": "Done", "is": "Finished and checked.", "open": False},
    {"id": "Closed", "is": "Dropped or no longer needed.", "open": False},
]
PRIORITIES = ["0 - Critical", "1 - High", "2 - Low"]
CATEGORIES = ["core", "gameplay", "multiplayer", "Activation", "App Shell", "Back End", "Data", "bug", "Lore",
              "Definition", "website", "trailer", "Video", "Marketing", "pitch", "Biz Dev", "Admin"]
TYPES = ["Game Design", "System Engineering", "UX Engineering", "3D Engineering", "3D Modeling", "2D graphics",
         "Animation/puppetry", "Haptic/Sound/Visual FX", "Theme/Colors/Music", "Roster expansion",
         "Episodes/backstories/mission chains", "Parametric tuning", "Analytics", "Performance", "Administration"]
# Jogs (milestones) in the order they ran; the last dated one is the current jog unless the database names another.
JOGS = [
    {"id": "Q1 J1", "q": 1}, {"id": "Q1 J2", "q": 1}, {"id": "Q1 J3", "q": 1}, {"id": "Q1 J4", "q": 1},
    {"id": "Q2 J1", "q": 2}, {"id": "Q2 J2", "q": 2}, {"id": "Q2 J3", "q": 2}, {"id": "Q2 J4", "q": 2},
    {"id": "Q3 J1", "q": 3}, {"id": "Q3 J2", "q": 3}, {"id": "Q3 J3", "q": 3}, {"id": "Q3 J4", "q": 3},
    {"id": "Q4J1", "q": 4}, {"id": "Q4J2", "q": 4}, {"id": "Q4J3", "q": 4}, {"id": "Q4J4", "q": 4},
    {"id": "Sprint", "is": "The spring 2026 sprint list."},
    {"id": "Froglet", "is": "Work for Froglets (newer collaborators), named in the task's Froglet field."},
    {"id": "Recurring", "is": "Chores that come back."},
    {"id": "Vlater", "is": "Later: kept, not planned into a jog."},
    {"id": "Final", "is": "For the final release."},
]
# Jake's colour key on the Notes staging area, kept as the marks of the Calls inbox
MARKS = {"red": "ignore", "green": "send", "blue": "task", "orange": "doc", "purple": "addressed"}
MARK_WORDS = [
    {"id": "task", "name": "Make task", "key": "1", "color": "#58b4f0"},
    {"id": "send", "name": "Send to Garrett/Caleb", "key": "2", "color": "#5bd38a"},
    {"id": "doc", "name": "Update document", "key": "3", "color": "#f39a4f"},
    {"id": "addressed", "name": "Addressed", "key": "4", "color": "#a978f2"},
    {"id": "ignore", "name": "Ignore", "key": "5", "color": "#e8452c"},
]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def who(uid: str, names: dict) -> str:
    uid = uid.replace("user://", "").replace("notion_user-", "")
    if uid.startswith("space_permission_group"):
        return GROUP
    for k, n in PEOPLE.items():
        if uid.startswith(k):
            return n
    return f"Notion guest {uid[:4]}"


def clean(s) -> str:
    return EMAIL.sub("[email]", str(s or "")).strip()


def linker():
    try:
        from froglet_atlas.fetch_notion import Linker
        return Linker()
    except Exception as e:  # noqa: BLE001  links are a bonus; the import still works without the model
        print(f"no atlas links ({e})")
        return None


def norm_task(r: dict, link) -> dict:
    title = clean(r.get("t")) or "Untitled"
    note = clean(r.get("note"))
    x = link.find(f"{title} {note}") if link else []
    due = [d for d in (r.get("ds"), r.get("de")) if d]
    t = {
        "id": f"JOG-{r['id']}", "n": int(r["id"]), "title": title, "status": r.get("st") or "Known",
        "priority": r.get("pri"), "jog": r.get("ms"), "cat": r.get("cat"), "type": r.get("type"),
        "who": list(dict.fromkeys(who(a, {}) for a in json.loads(r.get("as") or "[]"))),
        "by": who(r.get("rep") or "", {}), "at": (r.get("c") or "").replace(" ", "T"),
        "due": due or None, "note": note or None, "froglet": clean(r.get("fr")) or None, "x": x or None,
        "src": (r.get("u") or "").split("?")[0] or None, "from": "notion",
    }
    return {k: v for k, v in t.items() if v not in (None, [], "")}


def strip_tags(s: str) -> str:
    s = re.sub(r"<br\s*/?>", " ", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("\\[", "[").replace("\\]", "]").replace("\\<", "<").replace("\\", "")
    return " ".join(html.unescape(s).split())


CALL = re.compile(r'<toggle heading="h1">\n(\d\d)/(\d\d)/(\d{4})[^\n]*\n')
ITEM = re.compile(r'<(li|p|h\d|toggle)( color="(\w+?)_bg")?>\n?(.*?)\n?</\1>', re.S)


def parse_calls(text: str, link) -> tuple[list, list]:
    """The Notes staging area -> calls (one per pasted call summary) and the lines still marked for action."""
    hits = list(CALL.finditer(text))
    calls, triage = [], []
    seen = collections.Counter()
    for i, m in enumerate(hits):
        body = text[m.end(): hits[i + 1].start() if i + 1 < len(hits) else len(text)]
        date = f"{m.group(3)}-{m.group(1)}-{m.group(2)}"
        seen[date] += 1
        cid = f"call:{date}" + (f"-{seen[date]}" if seen[date] > 1 else "")
        lines = [re.sub(r"^(#+|\d+\.)\s*", "", strip_tags(x)) for x in body.split("\n")]
        lines = [ln for ln in lines if not re.fullmatch(r"Part \d+/\d+", ln)]
        title = next((ln for ln in lines if ln and not ln.startswith(("Notes from the Call", "Speakers", "Part ", "!"))
                      and len(ln) > 3), "Team call")
        part = re.search(r"Part 1/\d+<br />([^<\n]{4,})", body)
        if part:
            title = strip_tags(part.group(1))
        title = re.sub(r"^#+\s*", "", title)
        if len(title) > 90:
            title = title[:90].rsplit(" ", 1)[0] + "..."
        sp = re.search(r"Speakers:\s*([^<\n]+)", body)
        speakers = [s.strip() for s in sp.group(1).split(",") if s.strip()][:12] if sp else []
        counts = collections.Counter()
        for it in ITEM.finditer(body):
            col = it.group(3)
            txt = strip_tags(it.group(4))
            if not txt or len(txt) < 4:
                continue
            mark = MARKS.get(col or "", "open")
            counts[mark] += 1
            if mark in ("task", "send", "doc"):
                tid = f"{cid}/{counts[mark]}{mark[0]}"
                triage.append({k: v for k, v in {"id": tid, "call": cid, "mark": mark, "text": clean(txt)[:700],
                                                  "x": (link.find(txt) if link else None) or None}.items() if v})
        calls.append({"id": cid, "date": date, "title": clean(title), "speakers": speakers or None,
                      "counts": dict(counts), "from": "notion"})
    calls = [{k: v for k, v in c.items() if v} for c in calls]
    return calls, triage


def norm_lanes(rows: list) -> list:
    out = []
    for r in rows:
        lead = [who(a, {}) for a in json.loads(r.get("lead") or "[]")]
        out.append({k: v for k, v in {"name": clean(r.get("name")), "type": r.get("type"), "lead": lead or None,
                                      "src": (r.get("u") or "").split("?")[0]}.items() if v})
    return sorted(out, key=lambda r: (r.get("type") or "", r["name"].lower()))


def meta() -> dict:
    return {"statuses": STATUSES, "priorities": PRIORITIES, "categories": CATEGORIES, "types": TYPES, "jogs": JOGS,
            "marks": MARK_WORDS}


def from_notion(src: Path) -> dict:
    link = linker()
    rows = json.loads((src / "jog2026.json").read_text(encoding="utf-8"))
    tasks = sorted((norm_task(r, link) for r in rows), key=lambda t: t["n"])
    calls, triage = [], []
    if (src / "notes.json").exists():
        text = json.loads((src / "notes.json").read_text(encoding="utf-8"))["text"]
        calls, triage = parse_calls(text, link)
    lanes = norm_lanes(json.loads((src / "lanes.json").read_text(encoding="utf-8"))) if (src / "lanes.json").exists() else []
    people = collections.Counter(p for t in tasks for p in t.get("who", []))
    return {
        "schema": 1, "imported": _dt.date.today().isoformat(), "updated": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "source": {"notion": {
            "tasks": "https://www.notion.so/2e640e33b3f5814798c3c2c1995c367b",
            "notes": "https://www.notion.so/29640e33b3f5803bb875fadebf8d7bdd",
            "dashboard": "https://www.notion.so/34c40e33b3f580cb821dc15409969fb7",
            "is": "Jog Builds Table 2026 (every row), the Notes staging area (Jake's call notes), Swimlanes. Frozen "
                  "archive from the import date: the atlas database is the source of truth after it."}},
        **meta(), "next": max((t["n"] for t in tasks), default=0) + 1,
        "people": [{"name": n, "tasks": c} for n, c in people.most_common()],
        "tasks": tasks, "calls": calls, "triage": triage, "lanes": lanes,
    }


def load_db(src: Path, coll: str) -> list:
    d = src / coll
    out = []
    if d.exists():
        for f in sorted(d.glob("*.json")):
            b = json.loads(f.read_text(encoding="utf-8"))
            out.append((b.get("id") or f.stem, b.get("data") or {}))
    return out


TASK_KEYS = {"title": 300, "status": 20, "priority": 20, "jog": 30, "cat": 30, "type": 60, "note": 4000,
             "froglet": 60, "project": 80}


def fold_task(base: dict | None, doc: dict, tid: str) -> dict | None:
    """One `tasks/<id>` database document over the snapshot's record of it. A deleted task has `gone: true`."""
    t = dict(base or {"id": tid, "from": "atlas"})
    for k, n in TASK_KEYS.items():
        if k in doc:
            v = clean(doc[k])[:n]
            if v:
                t[k] = v
            else:
                t.pop(k, None)
    for k in ("who", "x"):
        if isinstance(doc.get(k), list):
            t[k] = [clean(s)[:80] for s in doc[k] if isinstance(s, str) and s.strip()][:12]
            if not t[k]:
                t.pop(k)
    if isinstance(doc.get("due"), list):
        t["due"] = [str(d)[:10] for d in doc["due"] if d][:2] or None
    for k in ("by", "at", "edited", "editedBy", "call"):
        if isinstance(doc.get(k), str) and doc[k]:
            t[k] = clean(doc[k])[:80]
    if isinstance(doc.get("n"), int):
        t["n"] = doc["n"]
    if isinstance(doc.get("log"), list):
        t["log"] = [e for e in doc["log"] if isinstance(e, dict)][-50:]
    if doc.get("gone"):
        return None
    return {k: v for k, v in t.items() if v not in (None, [], "")}


def from_db(src: Path) -> dict:
    snap = json.loads((OUT / "tasks.json").read_text(encoding="utf-8"))
    by = {t["id"]: t for t in snap["tasks"]}
    for tid, doc in load_db(src, "tasks"):
        if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,60}", tid):
            continue
        t = fold_task(by.get(tid), doc, tid)
        if t is None:
            by.pop(tid, None)
        else:
            by[tid] = t
    snap["tasks"] = sorted(by.values(), key=lambda t: (t.get("n") or 10 ** 9, t["id"]))
    comments = collections.defaultdict(list)
    for cid, doc in load_db(src, "taskcomments"):
        if isinstance(doc.get("task"), str) and doc.get("text"):
            comments[doc["task"]].append({"id": cid, "text": clean(doc["text"])[:2000], "by": clean(doc.get("by"))[:80],
                                          "at": clean(doc.get("at"))[:40]})
    for t in snap["tasks"]:
        if t["id"] in comments:
            old = {c["id"] for c in t.get("comments", [])}
            t["comments"] = (t.get("comments", []) + [c for c in comments[t["id"]] if c["id"] not in old])[-100:]
    calls = {c["id"]: c for c in snap.get("calls", [])}
    for cid, doc in load_db(src, "calls"):
        if not isinstance(doc.get("lines"), list):
            continue
        counts = collections.Counter(str(ln.get("m") or "open") for ln in doc["lines"] if isinstance(ln, dict))
        calls[cid] = {k: v for k, v in {"id": cid, "date": clean(doc.get("date"))[:10], "title": clean(doc.get("title"))[:120],
                                        "speakers": [clean(s)[:40] for s in doc.get("speakers") or []][:12] or None,
                                        "counts": dict(counts), "by": clean(doc.get("by"))[:80], "from": "atlas"}.items() if v}
        snap["triage"] = [t for t in snap.get("triage", []) if t.get("call") != cid] + [
            {"id": f"{cid}/{i}", "call": cid, "mark": ln.get("m"), "text": clean(ln.get("t"))[:700],
             **({"task": ln["task"]} if isinstance(ln.get("task"), str) else {})}
            for i, ln in enumerate(doc["lines"]) if isinstance(ln, dict) and ln.get("m") in ("task", "send", "doc")]
    snap["calls"] = sorted(calls.values(), key=lambda c: c.get("date", ""), reverse=True)
    for tid, doc in load_db(src, "triage"):  # a triage line handled (made into a task, sent, done) from the inbox
        for t in snap.get("triage", []):
            if t["id"] == doc.get("line"):
                for k in ("mark", "task", "by", "at"):
                    if isinstance(doc.get(k), str):
                        t[k] = clean(doc[k])[:80]
    snap["next"] = max([snap.get("next", 1)] + [t.get("n", 0) + 1 for t in snap["tasks"]])
    people = collections.Counter(p for t in snap["tasks"] for p in t.get("who", []))
    snap["people"] = [{"name": n, "tasks": c} for n, c in people.most_common()]
    snap["updated"] = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    snap.update(meta())
    return snap


def check(snap: dict) -> list[str]:
    errs = []
    st = {s["id"] for s in snap.get("statuses", [])}
    ids = set()
    for t in snap.get("tasks", []):
        if t["id"] in ids:
            errs.append(f"duplicate task id {t['id']}")
        ids.add(t["id"])
        if t.get("status") and t["status"] not in st:
            errs.append(f"{t['id']}: unknown status {t['status']!r}")
        if EMAIL.search(json.dumps(t)):
            errs.append(f"{t['id']}: an email address")
        if re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}", json.dumps(t.get("who", [])) + str(t.get("by"))):
            errs.append(f"{t['id']}: a Notion user id in who/by")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--notion", type=Path, help="dir with the Notion dump (jog2026.json, notes.json, lanes.json)")
    g.add_argument("--from-db", type=Path, help="dir with the atlas database export (<collection>/<id>.json)")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.check:
        snap = json.loads((OUT / "tasks.json").read_text(encoding="utf-8"))
        errs = check(snap)
        for e in errs:
            print("tasks:", e)
        print(f"tasks.json: {len(snap['tasks'])} tasks, {len(snap.get('calls', []))} calls, "
              f"{len(snap.get('triage', []))} triage lines, {len(errs)} problems")
        return 1 if errs else 0
    snap = from_notion(a.notion) if a.notion else from_db(a.from_db)
    errs = check(snap)
    if errs:
        print("\n".join(errs[:20]))
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "tasks.json").write_text(json.dumps(snap, ensure_ascii=False, indent=0, separators=(",", ":")) + "\n",
                                    encoding="utf-8")
    print(f"wrote {OUT / 'tasks.json'}: {len(snap['tasks'])} tasks, {len(snap['calls'])} calls, "
          f"{len(snap['triage'])} lines to act on, {len(snap['lanes'])} lanes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
