"""Snapshot Froglet's Figma and FigJam files into Docs/LoopAtlas/views-in/figma/ for the atlas's `figma` view.

Two ways in, one output (files.json):

    # 1. Figma's REST API (repeatable, complete): every file of every project of the given teams, with each file's
    #    pages, full version history and comments. A personal access token with the scopes file_content:read,
    #    file_versions:read, projects:read and file_comments:read; api.figma.com must be reachable. FigmaToken (the
    #    name in the project environment) works too. Without projects:read only the team's library files are listed;
    #    every file an earlier run found is always refreshed.
    FIGMA_TOKEN=figd_... python3 Tools/Build/froglet_atlas/fetch_figma.py --api --team 1020769194444025341

    # 2. A crawl someone made with the Figma connector in a Claude session (one JSON per file, see --from-dump).
    #    The connector opens a file only by its key and has no version history, so a dump holds pages, comments,
    #    the dates Figma's notification emails were sent and the Notion pages that link the file.
    python3 Tools/Build/froglet_atlas/fetch_figma.py --from-dump <dir of <key>.json files>

Both merge into the existing files.json: a file the API run does not see keeps what an earlier dump knew about it,
and an API run adds versions to files a dump found. Every file keeps: key, name, type (design, figjam, slides),
url, team and project, pages, the copy it was made from, `history` (every dated event: a version saved, a comment, a
notification email, a Notion page linking it), monthly counts, and `links`/`auto`: the atlas ids it is about
(loops, vessels, game modes), found by name in the file name, page names and comment text.

Versions Figma saves on its own (author "Figma", no label) are left out: they are not anyone's work, and some are
made just by a crawl opening the file.

Privacy: no email addresses, no Figma user ids, no avatars, no comment attachments. People are reduced to the names
in Docs/TEAM.json; everyone else is "others", and their names are taken out of comment text too.
"""
from __future__ import annotations

import argparse
import collections
import datetime as _dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_notion as FN  # noqa: E402  (team names, the name linker, e-mail scrub)

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "Docs" / "LoopAtlas" / "views-in" / "figma"
FILE = OUT / "files.json"
KEY = re.compile(r"^[0-9A-Za-z]{22,128}$")
TEXT_MAX = 160
KIND_URL = {"design": "design", "figjam": "board", "slides": "slides"}
# Figma's editorType -> ours
EDITOR = {"figma": "design", "figjam": "figjam", "slides": "slides", "sites": "design"}


def url_of(key: str, kind: str, name: str = "") -> str:
    tail = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-")
    return f"https://www.figma.com/{KIND_URL.get(kind, 'design')}/{key}/{tail}".rstrip("/")


class Scrub:
    """Reduce people to TEAM.json names and take other people's names out of free text."""

    def __init__(self, handles: set[str] | None = None):
        self.names = FN.team_names()
        self.others: set[str] = set()
        for h in handles or ():
            self.see(h)

    def see(self, handle: str) -> str:
        who = FN.person(handle, self.names)
        if who == "others" and handle:
            self.others.add(handle)
            first = handle.split(" ")[0]
            if len(first) > 2:
                self.others.add(first)
        return who

    def text(self, s: str) -> str:
        s = FN.clean_text(s or "")
        for h in sorted(self.others, key=len, reverse=True):
            s = re.sub(rf"\b{re.escape(h)}\b", "someone", s)
        for full, short in (("Garrett Milliron", "Garrett"), ("Shombith Chakraborty", "Shombith"),
                            ("Caleb Steinhagen", "Caleb")):
            s = s.replace(full, short)
        s = re.sub(r"\s+", " ", s).strip()
        return s if len(s) <= TEXT_MAX else s[:TEXT_MAX - 1].rstrip() + "…"


def month(t: str) -> str:
    return (t or "")[:7]


def norm_file(raw: dict, scrub: Scrub, linker: FN.Linker) -> dict:
    """One file from a dump or the API, in the snapshot's shape."""
    key = raw["key"]
    if not KEY.match(key):
        raise SystemExit(f"bad Figma key {key!r}")
    kind = raw.get("type", "design")
    title = FN.clean_text(raw.get("name") or "Untitled")
    name = scrub.text(title)  # a copy's title can carry a collaborator's name ("X's Copy")
    pages = [[str(p[0]), FN.clean_text(re.sub(r"^[^\w(]+", "", p[1]).strip() or p[1])] for p in raw.get("pages", [])]
    history = []
    for c in raw.get("comments", []):
        t, handle, page, text = c[0], c[1], c[2], c[3]
        ev = {"t": t[:16], "kind": "comment", "who": scrub.see(handle), "page": page,
              "text": None, "resolved": len(c) > 4 and c[4] == "resolved"}
        ev["_raw"] = text
        history.append(ev)
    for v in raw.get("versions", []):
        if v.get("who") == "Figma" and not v.get("label"):
            continue  # Figma's own checkpoints (no author, no label), some made just by opening a file to read it
        history.append({"t": v["t"][:16], "kind": "version", "who": scrub.see(v.get("who", "")),
                        "label": FN.clean_text(v.get("label") or ""), "_raw": v.get("description") or ""})
    for e in raw.get("emails", []):
        history.append({"t": e[0], "kind": "email", "what": e[1]})
    for n in raw.get("notion", []):
        history.append({"t": n[1], "kind": "notion", "notion": n[0], "title": FN.clean_text(n[2])})
    # scrub only after every handle of the file is known, so a name mentioned before its author's first comment goes
    for ev in history:
        raw_text = ev.pop("_raw", None)
        if raw_text:
            if ev["kind"] == "comment":
                ev["text"] = scrub.text(raw_text)
            else:
                ev["description"] = scrub.text(raw_text)
        for k in [k for k, v in ev.items() if v in (None, "", False)]:
            del ev[k]
    history.sort(key=lambda e: e["t"], reverse=True)
    comments = [e for e in history if e["kind"] == "comment"]
    by_person = collections.Counter(e["who"] for e in comments if e.get("who"))
    by_month = collections.Counter(month(e["t"]) for e in history if e["kind"] in ("comment", "version", "email"))
    dated = [e["t"] for e in history]
    hand = list(raw.get("links") or [])
    found = collections.Counter()
    for text in [name] + [p[1] for p in pages] + [e.get("text", "") for e in comments]:
        for x in linker.find(text):
            found[x] += 1
    auto = {x: n for x, n in found.most_common() if x not in hand}
    return {k: v for k, v in {
        "key": key, "name": name, "type": kind, "url": url_of(key, kind, name if name == title else ""),
        "team": raw.get("team"), "project": raw.get("project"), "copy_of": raw.get("copy_of"),
        "access": raw.get("access"), "created": raw.get("created"), "modified": raw.get("modified"),
        "pages": pages or None,
        "first": min(dated) if dated else None, "last": max(dated) if dated else None,
        "comments": {"n": len(comments), "resolved": sum(1 for e in comments if e.get("resolved")),
                     "partial": bool(raw.get("comments_partial")), "by_person": dict(by_person.most_common())},
        "versions": sum(1 for e in history if e["kind"] == "version") or None,
        "by_month": dict(sorted(by_month.items())) or None,
        "history": history or None,
        "links": hand or None, "auto": auto or None,
    }.items() if v not in (None, "", [], {})}


def check_clean(obj) -> list[str]:
    """Anything the snapshot must never hold: e-mail addresses, Figma user ids, signed attachment links."""
    bad = []
    s = json.dumps(obj)
    if FN.EMAIL.search(s):
        bad.append("an e-mail address")
    if re.search(r'"(userId|user_id|imgUrl)"', s):
        bad.append("a Figma user id or avatar")
    if "X-Amz-Signature" in s:
        bad.append("a signed attachment link")
    return bad


def write(files: list[dict], named: list[dict], how: str, path: Path = FILE) -> None:
    snap = {"schema": 1, "fetched": FN._dt.datetime.now(FN._dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "how": how, "files": sorted(files, key=lambda f: (f.get("first") or "9999", f["name"])),
            "named_only": named}
    bad = check_clean(snap)
    if bad:
        raise SystemExit(f"refusing to write {path}: it holds {', '.join(bad)}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snap, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {path.relative_to(REPO) if path.is_relative_to(REPO) else path}: {len(files)} files, "
          f"{sum(len(f.get('history', [])) for f in files)} events, {len(named)} known by name only")


def existing() -> dict:
    if FILE.exists():
        return {f["key"]: f for f in json.loads(FILE.read_text(encoding="utf-8")).get("files", [])}
    return {}


def merge(old: dict, new: dict) -> dict:
    """Keep the history an earlier run knew that this run did not see (Notion links, emails, older comments)."""
    if not old:
        return new
    seen = {(e["t"], e["kind"], e.get("text") or e.get("notion") or e.get("label") or e.get("what"))
            for e in new.get("history", [])}
    extra = [e for e in old.get("history", [])
             if (e["t"], e["kind"], e.get("text") or e.get("notion") or e.get("label") or e.get("what")) not in seen]
    out = {**old, **new}
    if extra:
        out["history"] = sorted(new.get("history", []) + extra, key=lambda e: e["t"], reverse=True)
        dated = [e["t"] for e in out["history"]]
        out["first"], out["last"] = min(dated), max(dated)
        bm = collections.Counter(month(e["t"]) for e in out["history"] if e["kind"] in ("comment", "version", "email"))
        out["by_month"] = dict(sorted(bm.items()))
    return out


def from_dump(folder: Path) -> None:
    raws = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json")) if not p.name.startswith("_")]
    handles = {c[1] for r in raws for c in r.get("comments", [])}
    scrub, linker = Scrub(handles), FN.Linker()
    old = existing()
    files = [merge(old.get(r["key"]), norm_file(r, scrub, linker)) for r in raws]
    keys = {f["key"] for f in files}
    files += [f for k, f in old.items() if k not in keys]
    named_raw = json.loads((folder / "_named.json").read_text(encoding="utf-8")).get("named_only", []) \
        if (folder / "_named.json").exists() else []
    named = [{"name": scrub.text(n[0]), "seen": n[1], "kind": n[2], "who": scrub.see(n[3]) if n[3] else None}
             for n in named_raw]
    named = [{k: v for k, v in n.items() if v} for n in named]
    write(files, named, "Figma connector crawl (keys found in Notion and Figma's notification emails), "
                        "fetch_figma.py --from-dump")


# -- Figma REST API ---------------------------------------------------------------------------------------------
def api(token: str, path: str, soft: bool = False) -> dict | None:
    """GET one REST path. Waits out rate limits; with soft, a refused or missing resource returns None."""
    import time
    for attempt in range(6):
        req = urllib.request.Request(f"https://api.figma.com/v1/{path}", headers={"X-Figma-Token": token})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After") or 0)
            if e.code == 429 and wait > 600:
                # a viewer seat gets a tiny monthly budget on file-content calls; don't wait days for it
                msg = f"rate limited for {wait / 3600:.0f} h ({e.headers.get('X-Figma-Rate-Limit-Type')} limit)"
                if soft:
                    print(f"  skipped {path.split('?')[0]}: {msg}", file=sys.stderr)
                    return None
                raise SystemExit(f"Figma API {path}: {msg}")
            if e.code == 429 or e.code >= 500:
                time.sleep(min(wait or 5 * 2 ** attempt, 120))
                continue
            body = e.read()[:300]
            if soft:
                print(f"  skipped {path.split('?')[0]}: HTTP {e.code} {body[:160]!r}", file=sys.stderr)
                return None
            raise SystemExit(f"Figma API {path}: HTTP {e.code} {body!r}")
    raise SystemExit(f"Figma API {path}: still rate limited after retries")


def team_targets(token: str, team: str) -> list[tuple[str, str | None, str | None]]:
    """Every file of every project of a team. A token without projects:read cannot list projects; then fall back to
    the files that publish the team's library (components, component sets, styles), which library scopes can see."""
    got = api(token, f"teams/{team}/projects", soft=True)
    if got is not None:
        out = []
        for proj in got.get("projects", []):
            for f in (api(token, f"projects/{proj['id']}/files", soft=True) or {}).get("files", []):
                out.append((f["key"], got.get("name"), proj.get("name")))
        return out
    print(f"  team {team}: no projects:read scope, so only its library files are found", file=sys.stderr)
    keys: dict[str, None] = {}
    for kind in ("components", "component_sets", "styles"):
        cursor = ""
        while True:
            got = api(token, f"teams/{team}/{kind}?page_size=1000{cursor}", soft=True) or {}
            meta = got.get("meta") or {}
            for item in meta.get(kind, []) or []:
                keys[item["file_key"]] = None
            after = (meta.get("cursor") or {}).get("after")
            if not after:
                break
            cursor = f"&after={after}"
    return [(k, None, None) for k in keys]


def from_api(token: str, teams: list[str], keys: list[str], known: bool = True, raw_dir: Path | None = None) -> None:
    raws = []
    targets = [(k, None, None) for k in keys]
    for team in teams:
        targets += team_targets(token, team)
    if known:  # every file an earlier crawl found, so a narrow token still refreshes them all
        targets += [(k, None, None) for k in existing()]
    seen_keys: dict[str, tuple] = {}
    for key, team, project in targets:
        if key not in seen_keys or (team and not seen_keys[key][0]):
            seen_keys[key] = (team, project)
    skipped, old_files = [], existing()
    for key, (team, project) in seen_keys.items():
        # /meta is a cheap call (name, editor, project folder, last touch); the page list needs the file itself,
        # a costly call a viewer seat can make only a few times a month, so it is skipped when a page list is known
        meta = (api(token, f"files/{key}/meta", soft=True) or {}).get("file")
        if meta is None:
            skipped.append(key)
            continue
        kind = EDITOR.get(meta.get("editorType", "figma"), "design")
        project = project or meta.get("folder_name")
        meta["lastModified"] = meta.get("last_touched_at")
        pages = []
        if not (old_files.get(key) or {}).get("pages"):
            doc = api(token, f"files/{key}?depth=1", soft=True) or {}
            pages = [[p["id"], p["name"]] for p in doc.get("document", {}).get("children", [])]
        versions, page = [], f"files/{key}/versions?page_size=50"
        while page:
            v = api(token, page, soft=True) or {}
            versions += [{"t": x["created_at"], "who": (x.get("user") or {}).get("handle", ""),
                          "label": x.get("label") or "", "description": x.get("description") or ""}
                         for x in v.get("versions", [])]
            nxt = (v.get("pagination") or {}).get("next_page")
            page = urllib.parse.quote(nxt.split("/v1/", 1)[1], safe="/?&=:,") if nxt else None
        comments = [[c["created_at"], (c.get("user") or {}).get("handle", ""),
                     (c.get("client_meta") or {}).get("node_id", "") if isinstance(c.get("client_meta"), dict) else "",
                     c.get("message", ""), "resolved" if c.get("resolved_at") else ""]
                    for c in (api(token, f"files/{key}/comments", soft=True) or {}).get("comments", [])
                    if not c.get("parent_id")]
        print(f"  {meta.get('name')!r}: {len(pages) or 'known'} pages, {len(versions)} versions, {len(comments)} comments",
              file=sys.stderr)
        raws.append({"key": key, "name": meta.get("name"), "type": kind, "team": team, "project": project,
                     "modified": (meta.get("lastModified") or "")[:10], "pages": pages, "versions": versions,
                     "comments": comments})
    if raw_dir:  # unscrubbed: keep it out of the repo
        raw_dir.mkdir(parents=True, exist_ok=True)
        for r in raws:
            (raw_dir / f"{r['key']}.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
    handles = {c[1] for r in raws for c in r["comments"]} | {v["who"] for r in raws for v in r["versions"]}
    scrub, linker = Scrub(handles), FN.Linker()
    old = existing()
    files = [merge(old.get(r["key"]), norm_file(r, scrub, linker)) for r in raws]
    seen = {f["key"] for f in files}
    files += [f for k, f in old.items() if k not in seen]
    prev = json.loads(FILE.read_text(encoding="utf-8")).get("named_only", []) if FILE.exists() else []
    named = [n for n in prev if n["name"] not in {f["name"] for f in files}]
    if skipped:
        print(f"  {len(skipped)} files refused or gone; they keep what earlier runs knew", file=sys.stderr)
    write(files, named, f"Figma REST API (teams {', '.join(teams) or '-'}), fetch_figma.py --api, "
                        "merged with the earlier connector crawl")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--from-dump", type=Path, help="folder of <key>.json files from a connector crawl")
    g.add_argument("--api", action="store_true", help="crawl with FIGMA_TOKEN (or FigmaToken)")
    ap.add_argument("--team", action="append", default=[], help="Figma team id (repeatable)")
    ap.add_argument("--file", action="append", default=[], help="a file key outside those teams (repeatable)")
    ap.add_argument("--raw-out", type=Path, help="also save the unscrubbed API answers here (outside the repo)")
    a = ap.parse_args(argv)
    if a.from_dump:
        from_dump(a.from_dump)
        return 0
    token = (os.environ.get("FIGMA_TOKEN") or os.environ.get("FigmaToken") or "").strip().strip("\"'")
    if not token:
        raise SystemExit("set FIGMA_TOKEN or FigmaToken (a read-only personal access token)")
    from_api(token, a.team, a.file, raw_dir=a.raw_out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
