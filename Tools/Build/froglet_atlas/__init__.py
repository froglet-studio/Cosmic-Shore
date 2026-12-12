"""The Froglet Atlas core: records, views, lenses and the build context.

The contract is Docs/LoopAtlas/VIEWS.md (machine form: Docs/LoopAtlas/views.schema.json). A view generator is a module
in views/ with `build(ctx)` returning a View (or a list of them). It never writes files; the build does.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import subprocess
from pathlib import Path

SCHEMA = 1
REPO = Path(__file__).resolve().parents[3]
ATLAS = REPO / "Docs" / "LoopAtlas"
OUT = ATLAS / "views-out"
VIEWS_IN = ATLAS / "views-in"

# Record keys a generator may write (VIEWS.md section 3). The build refuses any other key.
RECORD_KEYS = {"img", "form", "mesh", "tx", "big", "vs",
    "k", "n", "p", "c", "r", "x", "d", "f", "m", "ly", "st", "who", "t", "tg", "w", "path", "url", "im", "src", "body",
    "run",  # Labs view: the lab page beside the atlas (labs/<id>.html) that "Run it here" opens
    # Code Atlas keys the code view carries through unchanged
    "ck", "cn", "l", "ty", "v", "sig", "tip", "hd", "ser", "mods", "tk", "uc", "wh", "lines", "sum", "ws", "tr", "sc",
    "ps", "doc", "tier", "el", "lid",
    # Onboarding view: a concept's description parts, examples and question generators (Docs/Onboarding/README.md)
    "quiz",
    # a reason or amount per relation item, parallel to `r` (VIEWS.md 3): Read about it, Worked on (the build writes it)
    "rn",
    # Loops view: a loop's steps, the step it hangs off, its pass count, tier and drivers (VIEWS.md section 3)
    "loop",
    # a container's headline at far zoom ('18 open, 10 critical, with Caleb'), drawn under its name (VIEWS.md 5.1)
    "hl",
}
LAYERS = {"now", "plan", "prop", "x"}

# Relation names and their reverse (VIEWS.md section 4). A relation not listed has no automatic reverse.
REVERSE = {
    "code": "loops", "loops": "code", "docs": "about", "about": "docs", "owner": "owns", "owns": "owner",
    "by": "did", "did": "by", "in": "holds", "holds": "in", "uses": "usedBy", "usedBy": "uses",
    "feeds": "fedBy", "fedBy": "feeds", "measures": "measuredBy", "measuredBy": "measures",
    "decides": "decidedBy", "decidedBy": "decides", "risks": "riskTo", "riskTo": "risks",
    "when": "during", "during": "when", "same": "same", "games": "vessels", "vessels": "games",
    "elements": "abilities", "pilots": "flies", "lanes": "laneOf", "laneOf": "lanes",
    "questions": "questionOf", "questionOf": "questions", "home": "homeOf", "homeOf": "home",
    "branchOf": "branches", "branches": "branchOf", "tests": "testedBy", "testedBy": "tests",
    "sparkedFrom": "sparked", "sparked": "sparkedFrom",
    "covers": "coveredBy", "coveredBy": "covers", "verdicts": "verdictOf", "verdictOf": "verdicts",
    "task": "prs", "prs": "task", "checkedBy": "checks", "checks": "checkedBy",
    "needs": "neededBy", "neededBy": "needs",
    "worksOn": "work", "work": "worksOn",
    "governs": "governedBy", "governedBy": "governs", "abstracts": "abstractedBy", "abstractedBy": "abstracts",
    "cites": "citedBy", "citedBy": "cites", "breaks": "brokenBy", "brokenBy": "breaks",
    "supersededBy": "supersedes", "supersedes": "supersededBy",
    "labFor": "labs", "labs": "labFor",
    "flags": "insights", "insights": "flags", "visits": "visitedBy", "visitedBy": "visits",
}

ID_RE = re.compile(r"^\S(.*\S)?$")


def slug(s: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "-", str(s)).strip("-").lower()
    return s or "x"


def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class View:
    """One view: a tree of records under `root`, plus how the page draws it."""

    def __init__(self, id: str, name: str, root: str, blurb: str = "", order: int = 50, root_name: str | None = None,
                 root_kind: str = "root", kinds: dict | None = None, status: dict | None = None,
                 rels: dict | None = None, lens: str | None = None, src: list | None = None, color: str | None = None):
        self.id, self.name, self.root, self.blurb, self.order = id, name, root, blurb, order
        self.kinds = dict(kinds or {})
        self.status = dict(status or {})
        self.rels = dict(rels or {})
        self.lens = lens
        self.src = list(src or [])
        self.color = color
        self.records: dict[str, dict] = {}
        self.lenses: list[dict] = []
        self.external: str | None = None  # a view whose records live elsewhere (the code view)
        self.external_meta: dict = {}
        self.add(root, root_kind, root_name or name)

    # -- records ---------------------------------------------------------------------------------------------
    def add(self, id: str, k: str, n: str, parent: str | None = None, **fields) -> dict:
        """Add (or update) a record and hang it under `parent`. Returns the record."""
        if not id or not ID_RE.match(id):
            raise ValueError(f"{self.id}: bad id {id!r}")
        rec = self.records.get(id)
        if rec is None:
            rec = {"k": k, "n": str(n)}
            self.records[id] = rec
        else:
            rec["k"], rec["n"] = k, str(n)
        for key, val in fields.items():
            if val is None or val == [] or val == {} or val == "":
                continue
            rec[key] = val
        if parent is not None:
            self.place(id, parent)
        return rec

    def place(self, id: str, parent: str):
        """Put `id` under `parent` (its tree parent in this view). Moving it is allowed; it leaves the old parent."""
        rec = self.records[id]
        old = rec.get("p")
        if old == parent:
            return
        if old and old in self.records:
            kids = self.records[old].get("c", [])
            if id in kids:
                kids.remove(id)
        rec["p"] = parent
        self.records[parent].setdefault("c", []).append(id)

    def has(self, id: str) -> bool:
        return id in self.records

    def get(self, id: str) -> dict:
        return self.records[id]

    def rel(self, a: str, name: str, b: str | list, reverse: bool = True):
        """Relate a -> b under `name` (and b -> a under the reverse name when b is in this view)."""
        targets = b if isinstance(b, list) else [b]
        rec = self.records[a]
        lst = rec.setdefault("r", {}).setdefault(name, [])
        for t in targets:
            if t and t != a and t not in lst:
                lst.append(t)
            back = REVERSE.get(name)
            if reverse and back and t in self.records and t != a:
                bl = self.records[t].setdefault("r", {}).setdefault(back, [])
                if a not in bl:
                    bl.append(a)
        if not lst:
            del rec["r"][name]
            if not rec["r"]:
                del rec["r"]

    def bucket(self, parent: str, key: str, name: str, k: str = "group", **fields) -> str:
        """A grouping node local to this view (`bucket:` id)."""
        bid = f"bucket:{self.id}/{key}"
        if bid not in self.records:
            self.add(bid, k, name, parent, **fields)
        return bid

    def lens_add(self, id: str, name: str, values: dict, unit: str = "", kind: str = "number", rollup: str = "sum",
                 scale: str = "linear", by: dict | None = None, src: str = "", categories: list | None = None):
        """A lens over ids. kind "category": values are names; `categories` (optional) orders them and may give each a
        `label`, a colour `family` of the worn set (jade, gold, ruby, ...) and a line `d` for the card and key."""
        lens = {"schema": SCHEMA, "id": id, "name": name, "unit": unit, "kind": kind, "rollup": rollup,
                "scale": scale, "values": values, "src": src or f"Tools/Build/froglet_atlas/views/{self.id}.py",
                "built": now_iso()}
        if by:
            lens["by"] = by
        if categories:
            lens["categories"] = categories
        self.lenses.append(lens)

    def manifest(self) -> dict:
        return {k: v for k, v in {
            "schema": SCHEMA, "id": self.id, "name": self.name, "blurb": self.blurb, "root": self.root,
            "order": self.order, "color": self.color, "kinds": self.kinds, "status": self.status, "rels": self.rels,
            "lens": self.lens, "count": len(self.records), "built": now_iso(), "src": self.src,
        }.items() if v not in (None, "", [], {})}


class Ctx:
    """What a generator may read."""

    def __init__(self, repo: Path = REPO):
        self.repo = Path(repo)
        self._model = None
        self._code = None
        self._cache: dict = {}

    @property
    def model(self) -> dict:
        if self._model is None:
            self._model = json.loads((self.repo / "Docs/LoopAtlas/model.json").read_text())
        return self._model

    def path(self, rel: str) -> Path:
        return self.repo / rel

    def exists(self, rel: str) -> bool:
        return (self.repo / rel).exists()

    def read(self, rel: str, default: str | None = None) -> str:
        p = self.repo / rel
        try:
            return p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            if default is not None:
                return default
            raise

    def json(self, rel: str, default=None):
        try:
            return json.loads(self.read(rel))
        except (OSError, ValueError):
            if default is not None:
                return default
            raise

    def yaml(self, rel: str, default=None):
        import yaml
        try:
            return yaml.safe_load(self.read(rel))
        except (OSError, ValueError):
            if default is not None:
                return default
            raise

    def code_index(self) -> dict | None:
        """The Code Atlas index (Docs/LoopAtlas/code-out/index.json) when it has been built, else None."""
        if self._code is None:
            p = self.repo / "Docs/LoopAtlas/code-out/index.json"
            self._code = json.loads(p.read_text()) if p.exists() else {}
        return self._code or None

    def snapshot(self, source: str) -> Path:
        """The folder of a committed snapshot (Docs/LoopAtlas/views-in/<source>/)."""
        return self.repo / "Docs/LoopAtlas/views-in" / source

    def git(self, *args: str) -> str:
        key = ("git",) + args
        if key not in self._cache:
            self._cache[key] = subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True,
                                              text=True, errors="replace").stdout
        return self._cache[key]

    def files(self, rel: str, pattern: str = "*") -> list[Path]:
        base = self.repo / rel
        return sorted(base.rglob(pattern)) if base.exists() else []

    def rel(self, p: Path) -> str:
        return str(Path(p).relative_to(self.repo)).replace(os.sep, "/")


def file_id(path: str) -> str:
    """The Code Atlas id of a repo path (a file `f:` or a folder `d:`)."""
    path = path.strip().strip("/")
    p = REPO / path
    return ("d:" if p.is_dir() else "f:") + path


def first_sentences(text: str, n: int = 2, limit: int = 320) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text)
    out = " ".join(parts[:n])
    return out if len(out) <= limit else out[: limit - 1].rstrip() + "…"


def md_section(text: str, heading: str) -> str:
    """The body of the first markdown section whose heading matches the regex `heading` (up to the next heading of
    the same or a higher level)."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m and re.search(heading, m.group(2)):
            lvl, out = len(m.group(1)), []
            for nxt in lines[i + 1:]:
                h = re.match(r"^(#{1,6})\s", nxt)
                if h and len(h.group(1)) <= lvl:
                    break
                out.append(nxt)
            return "\n".join(out)
    return ""


def md_tables(text: str) -> list[list[dict]]:
    """Every markdown table in `text` as a list of {header: cell} rows (markdown kept in the cells)."""
    tables, cur, head = [], [], None
    for line in text.split("\n") + [""]:
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if head is None:
                head = cells
            elif all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            else:
                cur.append(dict(zip(head, cells)))
        else:
            if head is not None:
                tables.append(cur)
            cur, head = [], None
    return tables


def plain(md: str) -> str:
    """Markdown cell text without emphasis, code ticks and link targets."""
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md or "")
    return re.sub(r"[*`]", "", s).strip()
