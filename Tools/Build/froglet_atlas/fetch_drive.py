"""Snapshot Froglet's Google Drive (shared drives + Froglet files in My Drive) into Docs/LoopAtlas/views-in/drive/.

The atlas's `drive` view reads the result (`views/drive.py`). Metadata only: no file contents are fetched or stored.

    # A crawl made with the Google Drive connector in a Claude session (search_files JSON pages + drives.json)
    python3 Tools/Build/froglet_atlas/fetch_drive.py --from-dump <dir>

The dump folder holds `drives.json` (`{"sharedDrives": [{id, name, createTime, creator, hidden}]}`, creator = the
first name of the account that made the drive) and any number of `search_files` result pages (`{"files": [...]}`),
in subfolders too. A page under a folder named `mydrive/` is My Drive; one whose file name holds `shared` lists files
shared with the crawling account.

What is kept, per file: id, drive, parent folder, title, kind (folder, doc, sheet, slides, pdf, office, text, design,
build, archive), created and modified dates, who last changed it (reduced to a `Docs/TEAM.json` name, else "others"),
size, its Drive link, and the atlas things it is about (`auto`: a vessel, game mode or loop named in its title or
title, found by the same Linker as the Notion snapshot). Pictures, sound, video and build binaries are not kept
one by one: each folder carries a `media` tally of them (count per family, bytes, first and last date, per person,
per month), so the view shows where the media is and how it grew without thousands of nodes.

Privacy (the atlas is headed for the Froglet website, roster-only viewing):
- no email addresses, no Drive user ids; people reduced to TEAM.json names, everyone else "others";
- the Administration drive (legal, HR, investors, accounting) is kept as totals only: no titles, no links;
- pitch and investor documents count as private too (they name the people Froglet pitched);
- any other file whose title or folder path reads as personal, legal, financial or a credential (CV, letter of
  recommendation, employment, contract, invoice, accounting, password vault, accounts, ...) keeps its kind, dates and
  folder but its title becomes "Private document" and it has no link;
- shared-with-me files owned outside Froglet are dropped unless their title names a Froglet project;
- the script refuses to write a file that holds an email address.
"""
from __future__ import annotations

import argparse
import collections
import datetime as _dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_notion import EMAIL, Linker, person, team_names  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "Docs" / "LoopAtlas" / "views-in" / "drive"

FOLDER = "application/vnd.google-apps.folder"
PRIVATE_DRIVES = {"Administration"}
# Drives whose crawl stopped at the connector's 1,000-file page: their counts are lower bounds.
PRIVATE_WORDS = re.compile(
    r"\b(cv|resume|r[ée]sum[ée]|recommendation|employment|verification letter|intern?ship|intenship|offer letter|"
    r"contracts?|contractor|nda|w-?9|w-?2|1099|tax(es)?|payroll|salary|invoices?|receipts?|bank|accounting|budget|"
    r"cap table|equity|shareholder|stock option|term ?sheet|83\(b\)|incorporation|notice of change|discontinuance|"
    r"legal|passport|ssn|passwords?|credentials?|accounts|kdbx|contacts|ficha\w*|cover letter|vacant lots|ethics|"
    r"medical|insurance|headshots?|people|personnel|bios?|financ\w*|statements?|hours|projections|counter ?offer|"
    r"seller|petition|name change|lease|mortgage|\w*pitch\w*|ptich|investors?|venture|fundrais\w*)\b", re.I)
PRIVATE_EXT = {"kdbx", "pem", "key", "p12", "keystore", "jks", "env"}
PROJECT_WORDS = re.compile(r"slipstream|cosmic ?shore|froglet|tail ?glider|trail ?glider|happy ?rails|upbright|"
                           r"mutaverse|disillusioned|amoebius|tumult|hypersea|gama|artified", re.I)

KINDS = [  # (kind, test on mime type or extension)
    ("doc", lambda m, e: m == "application/vnd.google-apps.document"),
    ("sheet", lambda m, e: m == "application/vnd.google-apps.spreadsheet"),
    ("slides", lambda m, e: m == "application/vnd.google-apps.presentation"),
    ("form", lambda m, e: m in ("application/vnd.google-apps.form", "application/vnd.google-apps.jam",
                                "application/vnd.google-apps.drawing")),
    ("pdf", lambda m, e: m == "application/pdf"),
    ("office", lambda m, e: "officedocument" in m or "opendocument" in m or m in ("application/msword",
                                                                                 "application/vnd.ms-excel")),
    ("text", lambda m, e: e in ("md", "txt", "csv", "json", "yaml", "yml") and m.startswith(("text/", "application/json"))),
    ("design", lambda m, e: e in ("psd", "ai", "fbx", "blend", "obj", "sketch", "fig", "aep", "prproj", "max", "ma",
                                  "mb", "spp", "sbs", "kra", "procreate", "xd", "dra", "dxf", "svg")),
    ("build", lambda m, e: e in ("apk", "aab", "ipa", "unitypackage") or m == "application/vnd.android.package-archive"),
    ("archive", lambda m, e: e in ("zip", "7z", "rar", "gz", "tar")),
]
MEDIA = [("images", ("image/",)), ("audio", ("audio/",)), ("video", ("video/",))]


def kind_of(mime: str, ext: str) -> str | None:
    if mime == FOLDER:
        return "folder"
    if mime == "application/vnd.google-apps.shortcut":
        return "shortcut"
    for k, test in KINDS:
        if test(mime, ext):
            return k
    return None


def media_family(mime: str) -> str:
    for fam, prefixes in MEDIA:
        if mime.startswith(prefixes):
            return fam
    return "binaries"


def load_pages(folder: Path) -> tuple[dict, set, set]:
    files, mydrive, shared = {}, set(), set()
    for f in sorted(folder.rglob("*.json")):
        if f.name == "drives.json":
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        for x in data.get("files", []) if isinstance(data, dict) else []:
            files[x["id"]] = x
            if "mydrive" in f.parts and not x.get("sharedDriveId"):
                (shared if "shared" in f.name else mydrive).add(x["id"])
    return files, mydrive, shared


def from_dump(folder: Path) -> None:
    linker, names = Linker(), team_names()
    drives_raw = json.loads((folder / "drives.json").read_text(encoding="utf-8"))["sharedDrives"]
    files, mine, shared = load_pages(folder)
    by_id = {d["id"]: d for d in drives_raw}
    # who: the last person to change it; fall back to the drive's creator
    def who_of(x: dict) -> str:
        n = x.get("lastModifyingUserName") or ""
        return person(n, names) if n else "(unknown)"

    keep = {}
    for fid, x in files.items():
        drive = x.get("sharedDriveId")
        if not drive:
            owner = x.get("owner") or x.get("lastModifyingUserEmail") or ""
            froglet = owner.endswith("@froglet.studio") or fid in mine
            if not froglet and not PROJECT_WORDS.search(x.get("title", "")):
                continue
        keep[fid] = x

    # folder paths, for privacy and linking (titles of the folders above a file)
    def path_of(x: dict, depth: int = 0) -> list[str]:
        p = x.get("parentId")
        if not p or p not in keep or depth > 30:
            return []
        return path_of(keep[p], depth + 1) + [keep[p].get("title", "")]

    items, tallies, totals = [], collections.defaultdict(lambda: {"n": 0, "bytes": 0, "fam": collections.Counter(),
                                                                   "by": collections.Counter(),
                                                                   "months": collections.Counter(),
                                                                   "first": "", "last": ""}), {}
    drive_tot = collections.defaultdict(lambda: {"files": 0, "folders": 0, "bytes": 0, "first": "", "last": "",
                                                 "by": collections.Counter(), "months": collections.Counter(),
                                                 "kinds": collections.Counter()})

    def stamp(t: dict, created: str, modified: str, who: str, size: int) -> None:
        t["bytes"] += size
        t["by"][who] += 1
        t["months"][created[:7]] += 1
        if created and (not t["first"] or created < t["first"]):
            t["first"] = created
        last = max(created, modified)
        if last > t["last"]:
            t["last"] = last

    for fid, x in keep.items():
        drive = x.get("sharedDriveId") or ("mydrive" if fid in mine else "shared")
        mime, title = x.get("mimeType", ""), x.get("title", "")
        ext = (x.get("fileExtension") or (title.rsplit(".", 1)[-1] if "." in title else "")).lower()
        created, modified = (x.get("createdTime") or "")[:10], (x.get("modifiedTime") or "")[:10]
        who, size = who_of(x), int(x.get("fileSize") or 0)
        k = kind_of(mime, ext)
        dname = by_id.get(drive, {}).get("name", drive)
        tot = drive_tot[drive]
        tot["folders" if k == "folder" else "files"] += 1
        tot["kinds"][k or media_family(mime)] += 1
        stamp(tot, created, modified, who, size)
        if dname in PRIVATE_DRIVES:
            continue
        path = path_of(x)
        parent = x.get("parentId") if x.get("parentId") in keep else None
        if k is None:  # media and binaries: tally on the folder that holds them
            t = tallies[parent or f"drive:{drive}"]
            t["n"] += 1
            t["fam"][media_family(mime)] += 1
            stamp(t, created, modified, who, size)
            continue
        words = re.sub(r"[_\-.]+", " ", f"{title} / {' / '.join(path)}")  # Report_Accounting_v2 -> words
        private = bool(PRIVATE_WORDS.search(words) or ext in PRIVATE_EXT)
        text = title  # a file's own title only: a folder's name already links the folder that holds it
        rec = {"id": fid, "drive": drive, "parent": parent, "kind": k, "created": created, "modified": modified,
               "by": who, "size": size or None}
        if private:
            rec.update(title="Private document", private=True)
        else:
            rec.update(title=EMAIL.sub("[email]", title), url=(x.get("viewUrl") or "").split("?")[0] or None,
                       auto=linker.find(text) or None)
            if k == "shortcut" and x.get("shortcutDetails"):
                rec["target"] = x["shortcutDetails"].get("targetFileId")
        items.append({a: b for a, b in rec.items() if b is not None})

    def tally_out(t: dict) -> dict:
        return {"n": t["n"], "bytes": t["bytes"], "families": dict(t["fam"].most_common()),
                "by": dict(t["by"].most_common()), "months": dict(sorted(t["months"].items())),
                "first": t["first"], "last": t["last"]}

    media = {k: tally_out(t) for k, t in tallies.items()}
    for it in items:
        if it["kind"] == "folder" and it["id"] in media:
            it["media"] = media.pop(it["id"])
    drives = []
    for d in drives_raw + [{"id": "mydrive", "name": "My Drive (Froglet files)", "createTime": "", "creator": ""},
                           {"id": "shared", "name": "Shared with Garrett", "createTime": "", "creator": ""}]:
        tot = drive_tot.get(d["id"])
        rec = {"id": d["id"], "name": d["name"].strip(), "created": d.get("createTime", "")[:10],
               "creator": person(d.get("creator") or "", names) if d.get("creator") else None,
               "hidden": d.get("hidden") or None, "private": d["name"] in PRIVATE_DRIVES or None,
               "partial": (tot and tot["files"] + tot["folders"] >= 1000) or None}
        if tot:
            rec.update(files=tot["files"], folders=tot["folders"], bytes=tot["bytes"], first=tot["first"],
                       last=tot["last"], by=dict(tot["by"].most_common()), months=dict(sorted(tot["months"].items())),
                       kinds=dict(tot["kinds"].most_common()))
        if f"drive:{d['id']}" in media:
            rec["media"] = media.pop(f"drive:{d['id']}")
        drives.append({a: b for a, b in rec.items() if b not in (None, "")})
    write(drives, items, f"connector crawl, {len(files)} files seen")


def write(drives: list[dict], items: list[dict], how: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {"schema": 1, "fetched": _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat(), "how": how}
    items = sorted(items, key=lambda i: (i["drive"], i.get("parent") or "", i["title"], i["id"]))
    text = json.dumps({**meta, "drives": drives, "items": items}, indent=0, ensure_ascii=False, sort_keys=True) + "\n"
    if EMAIL.search(text.replace("[email]", "")):
        sys.exit("Refusing to write files.json: it holds an email address.")
    (OUT / "files.json").write_text(text, encoding="utf-8")
    print(f"wrote {len(drives)} drives, {len(items)} items ({sum(1 for i in items if i.get('private'))} private) "
          f"to {(OUT / 'files.json').relative_to(REPO)}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--from-dump", type=Path, required=True, help="folder of connector search pages + drives.json")
    a = ap.parse_args(argv)
    from_dump(a.from_dump)
    return 0


if __name__ == "__main__":
    sys.exit(main())
