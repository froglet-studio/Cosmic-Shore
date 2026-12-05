"""Snapshot Froglet Games' Notion workspace into Docs/LoopAtlas/views-in/notion/ for the atlas's `notion` view.

Two ways in, one output (pages.json, databases.json):

    # 1. Notion's API (repeatable; a Notion integration shared with the teamspaces you want indexed)
    NOTION_TOKEN=secret_... python3 Tools/Build/froglet_atlas/fetch_notion.py --api

    # 2. A crawl someone made with the Notion connector in a Claude session (JSON lists, see --from-dump)
    python3 Tools/Build/froglet_atlas/fetch_notion.py --from-dump <dir with design.json, ops.json, databases.json>

Every page keeps: id, title, url, type, breadcrumb path, last edit, its database (if a row), a one-line summary when
someone wrote one, topics, and `links`: atlas ids it is about (`L:<loop>`, `V:<Vessel>`, `GM:<mode>`). Hand links
from the dump are kept; the rest are found by name (a vessel, game mode or loop named in the title or path).

Privacy: no email addresses, no Notion user ids. People in database counts are reduced to the names in
Docs/TEAM.json; everyone else is counted under "others". Summaries under people pages (bios, personnel) are dropped.
"""
from __future__ import annotations

import argparse
import collections
import datetime as _dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "Docs" / "LoopAtlas" / "views-in" / "notion"
MODEL = REPO / "Docs" / "LoopAtlas" / "model.json"
TEAM = REPO / "Docs" / "TEAM.json"
MODES = REPO / "Tools" / "Analytics" / "server" / "mode_elements.json"

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PRIVATE_PATH = re.compile(r"\b(bios?|personnel|hr|hiring|salary|payroll|contracts?)\b", re.I)
# Loop names people use in Notion that differ from the map's names.
LOOP_WORDS = {
    "toybox": "toybox", "freestyle": "toybox", "lava lamp": "toybox", "arcade": "arcade", "arena": "arena",
    "voyage": "voyages", "hypersea": "era.world", "ftue": "arc.activation", "onboarding": "arc.activation",
    "activation": "arc.activation", "quest": "arc.unlock", "economy": "arc.fleet", "crystals": "arc.fleet",
    "store": "arc.fleet", "hangar": "arc.fleet", "pilot": "arc.squad", "callsign": "sys.sight", "artifact": "arc.hoard",
    "party": "arc.social", "friends": "arc.social", "multiplayer": "arc.social", "replay": "arc.replay",
    "episode": "arc.support", "season": "arc.support", "regatta": "round.regatta", "broadside": "round.broadside",
    "brood rush": "round.broodrush", "astro league": "round.astro", "petal": "sys.petals", "silence": "sys.petals",
    "element": "sys.element", "heart": "sys.hearts", "flora": "era.world", "fauna": "era.world",
    "trail": "sys.trail", "prism": "sys.trail", "cell": "sys.cellphase", "ark": "voyages", "crew": "seat.crew",
    "port": "voy.port", "ladder": "ladder", "intensity": "ladder",
}


def team_names() -> dict:
    """Map spellings of a core person's name to their TEAM.json name."""
    team = json.loads(TEAM.read_text(encoding="utf-8"))
    out = {}
    for p in team.get("people", []):
        name = p.get("name") if isinstance(p, dict) else p
        if not name:
            continue
        out[name.lower()] = name
        for alias in (p.get("names") or p.get("aliases") or []) if isinstance(p, dict) else []:
            if isinstance(alias, str) and "@" not in alias:
                out[alias.lower()] = name
    return out


def person(name: str, names: dict) -> str:
    n = (name or "").strip()
    if n.lower() in names:
        return names[n.lower()]
    first = n.split(" ")[0].lower()
    return names.get(first, "others")


class Linker:
    """Finds the atlas things a page is about from its title and path."""

    def __init__(self):
        m = json.loads(MODEL.read_text(encoding="utf-8"))
        self.loops = {n["id"] for n in m["nodes"]}
        self.vessels = list(m["fleetOrder"])
        modes = json.loads(MODES.read_text(encoding="utf-8"))["modes"] if MODES.exists() else {}
        self.modes = sorted(modes, key=len, reverse=True)
        self.loop_names = {n["name"].lower(): n["id"] for n in m["nodes"] if len(n["name"]) > 5}

    @staticmethod
    def _split(name: str) -> str:
        return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name).lower()

    def find(self, text: str) -> list[str]:
        t = " " + re.sub(r"[^a-z0-9 ]+", " ", text.lower()) + " "
        out = []
        for v in self.vessels:
            if f" {self._split(v)} " in t or f" {v.lower()} " in t:
                out.append(f"V:{v}")
        for md in self.modes:
            words = self._split(md)
            if len(words) > 3 and (f" {words} " in t or f" {md.lower()} " in t):
                out.append(f"GM:{md}")
        for word, lid in {**LOOP_WORDS, **self.loop_names}.items():
            if re.search(rf"\b{re.escape(word)}s?\b", t) and lid in self.loops:
                out.append(f"L:{lid}")
        return list(dict.fromkeys(out))

    def translate(self, atlas_ids: list[str]) -> list[str]:
        out = []
        for a in atlas_ids or []:
            if a.startswith("vessel."):
                out.append(f"V:{a[7:]}")
            elif a in self.loops:
                out.append(f"L:{a}")
        return out


def clean_text(s: str) -> str:
    return EMAIL.sub("[email]", s or "").strip()


def norm_page(p: dict, linker: Linker, hand: list[str] | None = None) -> dict:
    path = clean_text(p.get("path") or "")
    title = clean_text(p.get("title") or "Untitled")
    summary = "" if PRIVATE_PATH.search(path + " " + title) else clean_text(p.get("summary") or "")
    hand = linker.translate(hand or p.get("nodes") or [])
    auto = [x for x in linker.find(f"{title} / {path}") if x not in hand]
    return {k: v for k, v in {
        "id": p["id"].replace("-", ""), "title": title, "url": p.get("url", "").split("?")[0],
        "type": p.get("type", "page"), "path": path, "edited": (p.get("edited") or "")[:10],
        "db": (p.get("data_source") or "").replace("collection://", "").replace("-", "") or None,
        "summary": summary or None, "topics": sorted(set(p.get("topics") or [])) or None,
        "links": hand or None, "auto": auto or None,
    }.items() if v is not None}


def norm_db(d: dict, names: dict) -> dict:
    by_person = collections.Counter()
    for who, n in (d.get("by_person") or {}).items():
        if who.startswith(("(unassigned)", "(no lead)")):
            by_person["(unassigned)"] += n
        else:
            by_person[person(who if not who.startswith(("unresolved", "group:", "other")) else "", names)] += n
    title = re.sub(r"\s*\((database titled|data source:)[^)]*\)", "", d.get("title", "")).strip()
    return {k: v for k, v in {
        "id": d["id"].replace("-", ""), "title": clean_text(title), "url": (d.get("url") or "").split("?")[0] or None,
        "data_source": (d.get("data_source") or "").replace("collection://", "").replace("-", "") or None,
        "properties": d.get("properties") or None, "rows": d.get("rows"), "date_range": d.get("date_range"),
        "by_status": d.get("by_status") or None, "by_person": dict(by_person.most_common()) or None,
        "by_month": dict(sorted((d.get("by_month") or {}).items())) or None,
        "by_category": d.get("by_category") or None, "by_category_month": d.get("by_category_month") or None,
        "by_person_category": {person(k, names): v for k, v in (d.get("by_person_category") or {}).items()} or None,
        "notes": clean_text(d.get("notes") or "") or None,
    }.items() if v is not None}


def write(pages: list[dict], dbs: list[dict], how: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pages = sorted({p["id"]: p for p in pages}.values(), key=lambda p: (p.get("path", ""), p["title"]))
    meta = {"schema": 1, "fetched": _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat(), "how": how}
    for name, data in (("pages.json", {**meta, "pages": pages}), ("databases.json", {**meta, "databases": dbs})):
        text = json.dumps(data, indent=0, ensure_ascii=False, sort_keys=True) + "\n"
        if EMAIL.search(text.replace("[email]", "")):
            sys.exit(f"Refusing to write {name}: it holds an email address.")
        (OUT / name).write_text(text, encoding="utf-8")
    print(f"wrote {len(pages)} pages, {len(dbs)} databases to {OUT.relative_to(REPO)}")


def from_dump(folder: Path) -> None:
    linker, names = Linker(), team_names()
    raw = []
    for f in ("design.json", "ops.json"):
        if (folder / f).exists():
            raw += json.loads((folder / f).read_text(encoding="utf-8"))
    merged: dict[str, dict] = {}
    for p in raw:  # the same page from two crawls: keep the richer fields of each
        cur = merged.setdefault(p["id"], dict(p))
        for k, v in p.items():
            if v and not cur.get(k):
                cur[k] = v
        cur["nodes"] = list(dict.fromkeys((cur.get("nodes") or []) + (p.get("nodes") or [])))
        cur["topics"] = list(dict.fromkeys((cur.get("topics") or []) + (p.get("topics") or [])))
    dbs = json.loads((folder / "databases.json").read_text(encoding="utf-8")) if (folder / "databases.json").exists() else []
    write([norm_page(p, linker) for p in merged.values()], [norm_db(d, names) for d in dbs],
          "a Claude session's crawl with the Notion connector (search, fetch, query)")


# ---------------------------------------------------------------- the API path

API = "https://api.notion.com/v1"


def api(token: str, method: str, path: str, body: dict | None = None) -> dict:
    for attempt in range(5):
        req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body else None,
                                     headers={"Authorization": f"Bearer {token}", "Notion-Version": "2022-06-28",
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(float(e.headers.get("Retry-After", 2)))
                continue
            raise SystemExit(f"Notion API {method} {path}: {e.code} {e.read().decode()[:300]}")
    raise SystemExit("Notion API kept rate-limiting; try again later.")


def _title_of(obj: dict) -> str:
    if obj.get("object") == "database":
        return "".join(t.get("plain_text", "") for t in obj.get("title", []))
    for prop in obj.get("properties", {}).values():
        if prop.get("type") == "title":
            return "".join(t.get("plain_text", "") for t in prop.get("title", []))
    return ""


def from_api(token: str, max_rows: int) -> None:
    linker, names = Linker(), team_names()
    objs, cursor = {}, None
    while True:
        res = api(token, "POST", "/search", {"page_size": 100, **({"start_cursor": cursor} if cursor else {})})
        for o in res["results"]:
            objs[o["id"]] = o
        if not res.get("has_more"):
            break
        cursor = res["next_cursor"]
    titles = {i: _title_of(o) or "Untitled" for i, o in objs.items()}

    def parent_of(o):
        p = o.get("parent", {})
        return p.get("page_id") or p.get("database_id")

    def path_of(o):
        out, seen, cur = [], set(), parent_of(o)
        while cur and cur in objs and cur not in seen:
            seen.add(cur)
            out.append(titles[cur])
            cur = parent_of(objs[cur])
        return " / ".join(reversed(out))

    pages = [norm_page({"id": i, "title": titles[i], "url": o.get("url", ""), "type": o["object"],
                        "path": path_of(o), "edited": o.get("last_edited_time", ""),
                        "data_source": o.get("parent", {}).get("database_id")}, linker) for i, o in objs.items()]
    users = {}
    try:
        res = api(token, "GET", "/users?page_size=100")
        users = {u["id"]: u.get("name") or "" for u in res.get("results", [])}
    except SystemExit:
        pass
    dbs = []
    for i, o in objs.items():
        if o["object"] != "database":
            continue
        props = {k: v["type"] for k, v in o.get("properties", {}).items()}
        status_p = next((k for k, t in props.items() if t in ("status", "select") and "status" in k.lower()), None)
        person_p = next((k for k, t in props.items() if t == "people"), None)
        d = {"id": i, "title": titles[i], "url": o.get("url"), "data_source": i, "properties": props,
             "by_status": collections.Counter(), "by_person": collections.Counter(), "by_month": collections.Counter()}
        rows, cursor, dates = 0, None, []
        while rows < max_rows:
            res = api(token, "POST", f"/databases/{i}/query", {"page_size": 100, **({"start_cursor": cursor} if cursor else {})})
            for r in res["results"]:
                rows += 1
                created = r.get("created_time", "")[:10]
                dates.append(created)
                d["by_month"][created[:7]] += 1
                pr = r.get("properties", {})
                if status_p and pr.get(status_p):
                    v = pr[status_p].get(pr[status_p]["type"]) or {}
                    d["by_status"][v.get("name", "(none)") if isinstance(v, dict) else "(none)"] += 1
                if person_p and pr.get(person_p):
                    ppl = pr[person_p].get("people") or []
                    for u in ppl or [{"id": None}]:
                        d["by_person"][users.get(u.get("id"), "") if u.get("id") else "(unassigned)"] += 1
            if not res.get("has_more"):
                break
            cursor = res["next_cursor"]
        d.update(rows=rows, date_range=[min(dates), max(dates)] if dates else None,
                 by_status=dict(d["by_status"]), by_person=dict(d["by_person"]), by_month=dict(d["by_month"]))
        dbs.append(norm_db(d, names))
    write(pages, dbs, "Notion API (fetch_notion.py --api), every page the integration can see")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--api", action="store_true", help="crawl with NOTION_TOKEN")
    g.add_argument("--from-dump", type=Path, help="folder with a connector crawl's design.json / ops.json / databases.json")
    ap.add_argument("--max-rows", type=int, default=5000, help="rows read per database for its counts (API path)")
    a = ap.parse_args(argv)
    if a.from_dump:
        from_dump(a.from_dump)
    else:
        token = os.environ.get("NOTION_TOKEN") or sys.exit("Set NOTION_TOKEN to a Notion integration's secret.")
        from_api(token, a.max_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
