"""Drive view: Froglet's Google Drive (shared drives, plus Froglet files in My Drive) as a tree, metadata only.

Reads only the committed snapshot Docs/LoopAtlas/views-in/drive/files.json, written by
Tools/Build/froglet_atlas/fetch_drive.py. Shared drives are grouped by what they hold (a game or project, media and
builds, the studio's own business), then folders > files as they sit in Drive. Pictures, sound, video and build
binaries are tallied on the folder that holds them, not shown one by one. A file or folder named after a loop, vessel
or game mode relates to it with `same`. Lenses: files per node, and days since the last change.
"""
import datetime as _dt
import json

import froglet_atlas as fa

GROUPS = [  # (bucket key, name, blurb, drive names)
    ("games", "Games and projects",
     "One shared drive per Froglet game or project: Cosmic Shore, and the earlier games it grew out of.",
     ["Cosmic Shore", "Slipstream", "Tail Glider", "Happy Rails", "Mutaverse", "Disillusioned", "UpBright", "GAMA",
      "Artified"]),
    ("media", "Media, models and builds",
     "Where the recordings, captures, 3D models, licensed packs and Android builds live.",
     [".apk Sandbox", "Audio/Video", "Models", "Licensable Assets", "Graphic/Design/Illustration"]),
    ("studio", "The studio",
     "Froglet's own business: administration (totals only), resources, social media, the website, the vault.",
     ["Administration", "General Resources", "Social Media", "Froglet.Studios", "Froglet Vault", "Collective"]),
    ("personal", "Garrett's Froglet files",
     "Froglet documents in Garrett's My Drive, and Froglet documents others shared with him.",
     ["My Drive (Froglet files)", "Shared with Garrett"]),
]
KIND_COLORS = {"drive": "#4fc1c6", "folder": "#9aa7b8", "doc": "#58b4f0", "sheet": "#5bd38a", "slides": "#f7c948",
               "pdf": "#e8452c", "office": "#6c8cff", "text": "#c8d0da", "design": "#a978f2", "build": "#f39a4f",
               "archive": "#8a6d3b", "shortcut": "#7a8592", "form": "#e478c0"}
KIND_LABELS = {"drive": "Shared drive", "folder": "Folder", "doc": "Google Doc", "sheet": "Google Sheet",
               "slides": "Google Slides", "pdf": "PDF", "office": "Office file", "text": "Text file",
               "design": "Design source", "build": "Build", "archive": "Archive", "shortcut": "Shortcut",
               "form": "Form or drawing"}


def _mb(n: int) -> str:
    return f"{n / 1e6:,.1f} MB" if n < 1e9 else f"{n / 1e9:,.1f} GB"


def _tally_text(t: dict) -> str:
    fam = ", ".join(f"{n} {k}" for k, n in (t.get("families") or t.get("kinds") or {}).items())
    return f"{fam} ({_mb(t.get('bytes') or 0)})"


def _who(by: dict) -> list:
    return [f"P:{p}" for p in by if p not in ("others", "(unknown)")]


def build(ctx):
    fj = ctx.snapshot("drive") / "files.json"
    data = json.loads(fj.read_text(encoding="utf-8")) if fj.exists() else {"drives": [], "items": []}
    drives, items = data.get("drives", []), data.get("items", [])
    v = fa.View("drive", "Drive", "drive", order=81, root_name="Froglet Google Drive", root_kind="workspace",
                blurb="Froglet's Google Drive: every shared drive by what it holds, then its folders and documents "
                      "as they sit in Drive, who changed them and when. Metadata only; private documents show no "
                      "title.",
                kinds={"workspace": {"label": "Drive"}, "section": {"label": "Group"},
                       **{k: {"label": KIND_LABELS[k], "color": c} for k, c in KIND_COLORS.items()}},
                status={"fresh": "#5bd38a", "aging": "#f7c948", "stale": "#e8452c", "private": "#7a8592"},
                rels={"same": "About", "by": "Changed by"}, lens="drive-files",
                src=["Docs/LoopAtlas/views-in/drive/"], color="#4fc1c6")
    today = _dt.date.today()

    def age_of(day: str):
        try:
            return (today - _dt.date.fromisoformat(day[:10])).days
        except (TypeError, ValueError):
            return None

    def status(age):
        return None if age is None else "fresh" if age <= 90 else "aging" if age <= 365 else "stale"

    group_of = {}
    for key, name, blurb, names in GROUPS:
        b = v.bucket("drive", key, name, k="section", d=blurb)
        for n in names:
            group_of[n] = b
    files_count, ages = {}, {}
    for d in drives:
        did = f"drive:{d['id']}"
        facts = [["Created", d.get("created") or "unknown"]]
        if d.get("creator"):
            facts.append(["Made by", d["creator"]])
        facts += [["Files", d.get("files", 0)], ["Folders", d.get("folders", 0)],
                  ["Spans", f"{d.get('first', '?')} to {d.get('last', '?')}"]]
        if d.get("kinds"):
            facts.append(["What it holds", _tally_text({"kinds": d["kinds"], "bytes": d.get("bytes", 0)})])
        if d.get("by"):
            facts.append(["Changed by", ", ".join(f"{p} {n}" for p, n in d["by"].items())])
        if d.get("partial"):
            facts.append(["Crawl", "stopped at 1,000 files: counts are a lower bound"])
        if d.get("private"):
            facts.append(["Privacy", "legal, HR, investor and accounting files: totals only, no titles"])
        age = age_of(d.get("last"))
        name = d["name"] + (" (older)" if d.get("hidden") else "")
        v.add(did, "drive", name, group_of.get(d["name"], "drive"), f=facts,
              d=f"Shared drive with {d.get('files', 0)} files in {d.get('folders', 0)} folders."
              if d["id"] not in ("mydrive", "shared") else None,
              t=[d["first"], d["last"]] if d.get("first") else None, who=_who(d.get("by") or {}) or None,
              st="private" if d.get("private") else status(age),
              m={"files": d.get("files", 0), "mb": round((d.get("bytes") or 0) / 1e6)},
              tg=["drive"] + (["partial"] if d.get("partial") else []),
              url=f"https://drive.google.com/drive/folders/{d['id']}" if d["id"] not in ("mydrive", "shared") else None,
              src="snapshot:views-in/drive/files.json")
        if d.get("media"):
            v.records[did]["f"].append(["Media at the top level", _tally_text(d["media"])])
        if age is not None:
            ages[did] = age
    # files and folders: add all, then place, so a folder exists before its children look for it
    for it in items:
        rid = f"drive:{it['id']}"
        facts = [["Created", it.get("created") or "?"], ["Last changed", it.get("modified") or "?"]]
        if it.get("by") and it["by"] != "(unknown)":
            facts.append(["Last changed by", it["by"]])
        if it.get("size"):
            facts.append(["Size", _mb(it["size"])])
        m = {}
        if it.get("media"):
            md = it["media"]
            facts.append(["Media here", _tally_text(md)])
            facts.append(["Media added", f"{md.get('first', '?')} to {md.get('last', '?')}"])
            m["media"] = md["n"]
        if it.get("auto"):
            facts.append(["About (found by name)", ", ".join(it["auto"])])
        age = age_of(it.get("modified"))
        v.add(rid, it["kind"], it["title"], None, f=facts, url=it.get("url"),
              t=[it["created"], max(it.get("modified") or "", it["created"])] if it.get("created") else None,
              who=[f"P:{it['by']}"] if it.get("by") not in (None, "others", "(unknown)") else None,
              st="private" if it.get("private") else status(age), m=m or None,
              tg=[it["kind"]] + (["private"] if it.get("private") else []),
              src="snapshot:views-in/drive/files.json")
        if it["kind"] != "folder":
            files_count[rid] = 1 + (it.get("media") or {}).get("n", 0)
        elif it.get("media"):
            files_count[rid] = it["media"]["n"]
        if age is not None:
            ages[rid] = age
    for it in items:
        rid = f"drive:{it['id']}"
        parent = f"drive:{it['parent']}" if it.get("parent") and v.has(f"drive:{it['parent']}") else None
        v.place(rid, parent or (f"drive:{it['drive']}" if v.has(f"drive:{it['drive']}") else "drive"))
        if it.get("auto"):
            v.rel(rid, "same", it["auto"], reverse=False)
        if it.get("target") and v.has(f"drive:{it['target']}"):
            v.rel(rid, "same", f"drive:{it['target']}")
    v.records["drive"]["f"] = [["Shared drives", sum(1 for d in drives if d["id"] not in ("mydrive", "shared"))],
                               ["Files and folders seen", sum(d.get("files", 0) + d.get("folders", 0) for d in drives)],
                               ["Shown one by one", len(items)],
                               ["Snapshot", (data.get("fetched") or "none")[:10]]]
    v.lens_add("drive-files", "Drive files", files_count, unit="files", rollup="sum",
               src="views-in/drive/files.json")
    v.lens_add("drive-age", "Days since a Drive change", ages, unit="days", rollup="min",
               src="views-in/drive/files.json")
    return v
