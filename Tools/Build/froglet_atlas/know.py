"""The Froglet Atlas as a dictionary: the knowledge files the website's lookup API reads (web/KNOW.md).

  python3 Tools/Build/froglet_atlas build --web site     # writes site/know/ with the rest of the site
  python3 Tools/Build/froglet_atlas know site            # (re)write site/know/ from a site already built

Every record of every view, merged by canonical id, in three shapes the Worker (web/server/src/know.js) reads:

  know/index.json     one row per record, small enough to search in the Worker: [id, name, kind, view, gist, words]
  know/r/<nn>.json    the whole record, sharded by fnv1a32(id) % SHARDS so one lookup reads one small file
  know/terms.json     the glossary (glossary.yaml), the words Find answers first

The shard function must match `shardOf` in web/server/src/know.js (both are tested against the same ids).
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import froglet_atlas as fa

SHARDS = 256
GIST = 180          # characters of the description kept in the search index
MAX_CHILDREN = 400  # a container's children kept in its shard record (the rest are counted)


def fnv1a32(s: str) -> int:
    h = 0x811C9DC5
    for b in s.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def shard_of(rid: str) -> str:
    return f"{fnv1a32(rid) % SHARDS:02x}"


_MD = re.compile(r"\*\*|__|`|\[([^\]]*)\]\([^)]*\)")


def plain(text: str, limit: int = GIST) -> str:
    t = _MD.sub(lambda m: m.group(1) or "", str(text or ""))
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= limit else t[: limit - 1].rsplit(" ", 1)[0] + "…"


def _words(rec: dict) -> str:
    """Other words a record is found by: tags, equivalents' ids, path."""
    out = []
    for t in rec.get("tg") or []:
        out.append(str(t))
    for x in rec.get("x") or []:
        out.append(str(x))
    if rec.get("path"):
        out.append(str(rec["path"]))
    return " ".join(out)[:300]


def terms() -> list[dict]:
    from froglet_atlas import glossary  # noqa: PLC0415

    g = glossary.load()
    groups = {x["id"]: x.get("name", x["id"]) for x in g.get("groups", [])}
    out = []
    for t in g.get("terms", []):
        out.append({
            "id": t["id"], "term": t["term"], "group": groups.get(t.get("group"), t.get("group", "")),
            "is": str(t.get("is", "")).strip(), "code": t.get("code", ""), "aka": t.get("aka") or [],
            "see": t.get("see") or [], "node": f"term:{t['id']}",
        })
    return out


def write(site: Path) -> dict:
    views_dir = site / "views"
    if not views_dir.is_dir():
        raise SystemExit(f"{views_dir} not found: build the site first (froglet_atlas build --web {site})")
    atlas = json.loads((views_dir / "atlas.json").read_text(encoding="utf-8"))
    order = [v["id"] for v in sorted(atlas.get("views", []), key=lambda v: v.get("order", 999))]
    names = {v["id"]: v.get("name", v["id"]) for v in atlas.get("views", [])}
    merged: dict[str, dict] = {}
    for vid in order:
        p = views_dir / vid / "records.json"
        if not p.is_file():
            continue
        for rid, rec in json.loads(p.read_text(encoding="utf-8")).items():
            if not isinstance(rec, dict):
                continue
            have = merged.get(rid)
            if have is None:
                merged[rid] = {**rec, "views": [vid]}
            else:  # the same node in another view: keep the first view's record, add what it lacks
                have["views"].append(vid)
                for k, v in rec.items():
                    if k not in have or (not have[k] and v):
                        have[k] = v

    rows, shards = [], {}
    for rid, rec in merged.items():
        rows.append([rid, rec.get("n", rid), rec.get("k", ""), rec["views"][0], plain(rec.get("d") or rec.get("hl") or ""),
                     _words(rec)])
        kids = rec.get("c")
        if isinstance(kids, list) and len(kids) > MAX_CHILDREN:
            rec = {**rec, "c": kids[:MAX_CHILDREN], "cMore": len(kids) - MAX_CHILDREN}
        shards.setdefault(shard_of(rid), {})[rid] = rec

    out = site / "know"
    if out.exists():
        import shutil  # noqa: PLC0415
        shutil.rmtree(out)
    (out / "r").mkdir(parents=True)
    built = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    dump = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False)  # noqa: E731
    (out / "index.json").write_text(dump({"v": 1, "built": built, "shards": SHARDS, "views": names, "rows": rows}),
                                    encoding="utf-8")
    for s, recs in shards.items():
        (out / "r" / f"{s}.json").write_text(dump(recs), encoding="utf-8")
    t = terms()
    (out / "terms.json").write_text(dump({"v": 1, "built": built, "terms": t}), encoding="utf-8")
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"know: {len(rows)} records, {len(t)} terms, {len(shards)} shards, {size / 1e6:.1f} MB")
    return {"records": len(rows), "terms": len(t), "bytes": size}


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    write(Path(argv[0]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
