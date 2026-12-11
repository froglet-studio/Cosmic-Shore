"""The Labs manifest (Docs/LoopAtlas/labs/labs.yaml) and the lab pages the atlas publishes beside itself.

`load()` reads the manifest; `publish(html_dir)` writes labs/<id>.html beside a built page for every lab whose page
has a home in the repo (its `source` file, or the copy kept in Docs/LoopAtlas/labs/), so the published atlas runs its
labs without the artifact's old copies. Labs whose page lives only on the artifact (`home: artifact`) are listed by
`artifact_only()`; a republish in patch mode leaves their artifact copies in place.

    python3 Tools/Build/froglet_atlas labs          # where every lab page lives, and which still need a home
"""
from __future__ import annotations

from pathlib import Path

import froglet_atlas as fa

MANIFEST = "Docs/LoopAtlas/labs/labs.yaml"
HEAD = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'


def load(repo: Path = fa.REPO) -> dict:
    import yaml  # noqa: PLC0415
    p = repo / MANIFEST
    if not p.exists():
        return {"groups": [], "labs": []}
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    data.setdefault("groups", [])
    data.setdefault("labs", [])
    return data


def page_source(lab: dict, repo: Path = fa.REPO) -> Path | None:
    """The repo file the lab's page is made from, when it has a page and that file exists."""
    src = lab.get("source")
    if not lab.get("page") or not src:
        return None
    p = repo / src
    return p if p.is_file() else None


def artifact_only(data: dict | None = None) -> list[dict]:
    data = data or load()
    return [lab for lab in data["labs"] if lab.get("home") == "artifact"]


def publish(html_dir: Path, repo: Path = fa.REPO) -> int:
    """Write labs/<id>.html beside the built page for every lab page kept in the repo. Returns how many."""
    data = load(repo)
    out = html_dir / "labs"
    n = 0
    for lab in data["labs"]:
        src = page_source(lab, repo)
        if src is None:
            continue
        out.mkdir(parents=True, exist_ok=True)
        raw = src.read_bytes()
        head = raw[:200].lstrip().lower()
        if not head.startswith(b"<!doctype"):  # the artifact's copies carried this line; the studio pages do not
            raw = HEAD.encode() + raw
        (out / f"{lab['id']}.html").write_bytes(raw)
        n += 1
    left = artifact_only(data)
    print(f"labs: {n} lab pages beside the page" + (f"; {len(left)} live only on the artifact "
                                                   f"({', '.join(lab['id'] for lab in left)})" if left else ""))
    return n


def report(repo: Path = fa.REPO) -> int:
    """Where every lab page lives; non-zero when a lab with a page has no file for it."""
    data = load(repo)
    bad = 0
    for lab in data["labs"]:
        home = lab.get("home", "?")
        where = lab.get("source") or lab.get("url") or ""
        if lab.get("page") and home in ("repo", "committed") and page_source(lab, repo) is None:
            home, bad = "MISSING", bad + 1
        print(f"{home:10} {lab.get('mb', ''):>6} {lab['id']:28} {where}")
    left = artifact_only(data)
    if left:
        print(f"\n{len(left)} lab pages live only on the artifact and need a home (web/PORT.md step 3): "
              + ", ".join(f"{lab['id']} ({lab.get('mb')} MB)" for lab in left))
    return 1 if bad else 0
