"""Read about it: the docs about every record, and the reverse, "This doc shapes", on every doc (VIEWS.md 4.1).

A post-build pass over every view (like `link_views` and `depict.apply`): for each record it finds the doc sections
(`s:`) and docs (`f:`) of the Docs view that are about it, best first, and writes their ids under the relation `read`
with one short reason each in `rn.read`. A doc earns its place by naming the record's canonical id, its name or other
names (`x` twins, tags), the code it is built from (type, file and folder names from `code` and `path`) or its asset
paths; a title outranks a heading, and a heading outranks passing mentions, which only count for words rare enough to
mean something. A doc a session linked by hand (`docs`, `about`, `cites`) always comes first.

The doc side gets `shapes` (what the doc or section governs, from title, heading, code and hand links only, never a
passing mention), so a person can stand on Docs/AudioSystem and see which game parts it shapes.

Reasons (`rn` items, expanded by the page): `l` linked by hand; `t:<term>` names it in the title; `h:<term>` names it
in a heading; `c:<term>` governs its code (a code name in a title or heading); `m:<term>:<n>` mentions it n times; `v:<name>` (a task) is
about <name>, which the doc is about. Ties go to the unit with the most mentions of the record's names. A task (`k`
task) lists its own title and heading hits, then the first docs of each thing it is about (`worksOn`, `about`), then
its passing mentions.
Only ids go in `r`; the Docs view holds the text. Never reads git, never writes files.
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

import froglet_atlas as fa

TOP = 8            # read-about entries per record
PER_DOC = 2        # at most this many entries from one doc file
SHAPES_TOP = 12    # shapes entries per doc or section
MIN_SCORE = 2.0    # a target below this is noise
DF_BODY_MAX = 0.02  # a word in more than this share of sections only counts in titles and headings
SKIP_VIEWS = {"docs", "time", "code", "players"}
SKIP_KINDS = {("team", "approval"), ("figma", "event"), ("figma", "month"), ("drive", "build"), ("studio", "pr"),
              ("people", "pr"), ("people", "month"), ("people", "year"), ("people", "kind"), ("people", "lane"),
              ("people", "loop"), ("people", "dir"), ("people", "reviewee"), ("tests", "scene"),
              ("decisions", "decision"), ("decisions", "move"), ("notion", "month"), ("tasks", "call"),
              ("loops", "kit")}  # a kit slot stands in for the vessel picked under the map: its reading is the vessel's
GAME_PARTS = ("G:", "V:", "A:", "E:", "L:", "sys:", "lore:", "kit:", "pilot:", "learn:", "concept:")
CODE_PARTS = ("asset:", "asm:", "d:", "f:", "t:")
WORK = ("lane:", "area:", "skill:", "tool:", "wf:", "test:", "qa:", "exp:", "job:", "I:", "risk:", "law:", "finding:",
        "term:", "P:", "ev:", "metric:", "blocker:", "stage:")
HAND = ("docs", "about", "cites", "citedBy")
STOP = set("""a an and are as at be by for from has have in into is it its of on or that the this to was were will with
not no yes all any one two new old more most less top end use used using make made how why what when where who which
your our their you we they he she them his her via per vs etc see also only just than then there here each every
other same some such over under out off up down about after before again first last next good best open close
docs doc readme notes note file files folder page view card node data list item items name names type types thing
things part parts set get run test tests tool tools build builds code system systems main core base default common
plan plans idea ideas task tasks day days week game games play player players level levels mode modes""".split())
# Unity and C# words that name no part of the game: a task about "a ScriptableObject" is not about the docs naming one
GENERIC = set("""scriptableobject monobehaviour gameobject gameobjects scriptableobjects prefab prefabs playmode editmode
unityevent serializefield textmeshpro networkbehaviour networkobject shadergraph urp hdrp""".split())
TASK_KINDS = ("task",)   # a task gets its docs through the things it is about (worksOn, about), VIEWS.md 4.1
TASK_FROM = ("worksOn", "about")
TASK_PER = 3             # docs inherited from each thing a task is about
WORD = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
CAMEL = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")
IDENT = re.compile(r"^(?:[A-Z][a-z0-9]+){2,}[A-Za-z0-9]*$|^[A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]+$")


def words(s: str) -> list[str]:
    return [w.lower() for w in WORD.findall(s or "")]


def split_words(s: str) -> list[str]:
    """`PerchRun` and `IMPACT_EFFECTS_AND_AUDIO` -> their parts, lowercased."""
    out = []
    for w in WORD.findall(s or ""):
        for part in re.split(r"_+", w):
            out += [p.lower() for p in CAMEL.findall(part)]
    return out


# ---------------------------------------------------------------------------------------------------------------
# the docs: units (a doc's preamble, or a section the Docs view shows) and their word postings
class Corpus:
    def __init__(self, docs_view: fa.View, repo):
        self.units: list[dict] = []        # {id, doc, head, n}
        self.body: dict[str, dict] = defaultdict(dict)   # word -> {unit: count}
        self.head: dict[str, set] = defaultdict(set)     # word -> units whose heading holds it
        self.title: dict[str, set] = defaultdict(set)    # word -> doc units (the f: unit) whose title holds it
        self.text: list[str] = []          # " word word " per unit, for phrase checks
        self.head_text: list[str] = []
        self.title_text: dict[int, str] = {}
        self.title_len: dict[int, int] = {}
        self.unit_of: dict[str, int] = {}
        R = docs_view.records
        for did, r in R.items():
            if r.get("k") != "md" or not r.get("path"):
                continue
            try:
                text = (repo / r["path"]).read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            self._add_doc(did, r, text, R)
        n = max(1, len(self.units))
        self.df_max = max(8, int(n * DF_BODY_MAX))
        self.n = n

    def _new(self, uid: str, doc: str, head: str) -> int:
        i = len(self.units)
        self.units.append({"id": uid, "doc": doc, "head": head})
        self.unit_of[uid] = i
        return i

    def _add_doc(self, did, r, text, R):
        path = r["path"]
        parts = path.split("/")
        tw = split_words(r.get("n", "")) + split_words(parts[-1].rsplit(".", 1)[0])
        if len(parts) > 2:
            tw += split_words(parts[-2])
        tw += [w.lower() for w in WORD.findall(parts[-1].rsplit(".", 1)[0])]  # the file stem whole (AudioSystem)
        if len(parts) > 2:
            tw += [w.lower() for w in WORD.findall(parts[-2])]
        root = self._new(did, did, r.get("n", ""))
        self.title_text[root] = " " + " ".join(split_words(r.get("n", "")) + split_words(parts[-1])) + " "
        self.title_len[root] = len(set(split_words(r.get("n", ""))) or {1})
        for w in set(tw):
            self.title[w].add(root)
        # sections: same slugs as the Docs view (views/docs.py sections); deeper headings fold into their parent
        cur, stack, slugs, fence = root, [], set(), False
        buf: dict[int, list] = defaultdict(list)
        for line in text.split("\n"):
            if line.startswith("```"):
                fence = not fence
            m = None if fence else re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
            if not m:
                buf[cur].append(line)
                continue
            lvl, title = len(m.group(1)), m.group(2)
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60] or "h"
            s0, k = slug, 2
            while slug in slugs:
                slug = f"{s0}-{k}"
                k += 1
            slugs.add(slug)
            sid = f"s:{path}#{slug}"
            if lvl == 1 and not stack and sid not in R:
                buf[cur].append(title)
                continue
            if sid in R:
                while stack and stack[-1][0] >= lvl:
                    stack.pop()
                cur = self._new(sid, did, title)
                stack.append((lvl, cur))
                for w in set(split_words(title)) | set(words(title)):
                    self.head[w].add(cur)
            else:
                buf[cur].append(title)
        for u, lines in buf.items():
            toks = words("\n".join(lines)) + split_words(" ".join(re.findall(r"[A-Z][A-Za-z0-9]+", "\n".join(lines))))
            for w, c in Counter(toks).items():
                self.body[w][u] = c
        for u in range(len(self.head_text), len(self.units)):
            lines = buf.get(u, [])
            self.text.append(" " + " ".join(words("\n".join(lines))) + " ")
            hd = self.units[u]["head"]
            self.head_text.append(" " + " ".join(words(hd) + split_words(hd)) + " ")


# ---------------------------------------------------------------------------------------------------------------
# a record's keys: (display term, word sequence, weight, kind)
def tail(id: str) -> str:
    s = id.split(":", 1)[-1]
    return re.split(r"[/#|]", s)[-1]


def keys_of(id: str, r: dict) -> list[tuple]:
    out, seen = [], set()

    def add(term, kind, w):
        term = (term or "").strip().lstrip("/")
        if not term or len(term) < 3:
            return
        seq = tuple(words(term)) if " " in term or "-" in term else tuple([term.lower()])
        if not seq or len(seq) > 5:
            return
        if len(seq) == 1 and (seq[0] in STOP or len(seq[0]) < 3 or seq[0].isdigit()):
            return
        if len(seq) > 1 and not any(len(x) >= 4 and x not in STOP for x in seq):  # "The bar" names nothing
            return
        if seq in seen:
            return
        seen.add(seq)
        out.append((term, seq, w, kind))
        if len(seq) == 1 and IDENT.match(term):  # PerchRun also as "perch run"
            sp = tuple(split_words(term))
            if len(sp) > 1 and sp not in seen:
                seen.add(sp)
                out.append((term, sp, w * 0.9, kind))
        elif len(seq) > 1:  # "Perch Run" also as perchrun
            j = ("".join(seq),)
            if j not in seen:
                seen.add(j)
                out.append((term, j, w * 0.9, kind))

    n = r.get("n") or ""
    if len(n.split()) <= 5:
        nm = re.sub(r"\s*[·(].*$", "", n)
        add(nm, "name", 1.0)
        add(re.sub(r"^(?:the|a|an)\s+", "", nm, flags=re.I), "name", 1.0)  # The HyperSea is HyperSea in a title
    for w in WORD.findall(n):  # a code-style name inside a longer name (a task about AudioSystem)
        if IDENT.match(w) and w.lower() not in GENERIC:
            add(w, "name", 0.8)
    for x in [id] + list(r.get("x", [])):
        if ":" in x and not x.startswith(("bucket:", "f:", "d:", "s:")) and "/" not in x.split(":", 1)[1]:
            add(tail(x), "name", 0.9)  # A:Scarab/Charge says Charge, which is not this ability: one-part ids only
    for t in (r.get("tg") or [])[:12]:
        if not isinstance(t, str):
            continue
        if IDENT.match(t):  # a plain-word tag (an element, a vessel) says too little about this record
            add(t, "tag", 0.6)
    code = list((r.get("r") or {}).get("code", []))[:20]
    if r.get("path") and not r["path"].endswith(".md"):  # a record kept in a doc is linked to it (see score_record)
        code.append("f:" + r["path"])
    for c in code:
        if c.startswith("t:"):
            add(c.rsplit(".", 1)[-1], "code", 0.9)
        elif c.startswith(("f:", "d:")):
            stem = c.split("/")[-1].rsplit(".", 1)[0] if c.startswith("f:") else c.split("/")[-1]
            if IDENT.match(stem):
                add(stem, "code", 0.9)
    return out


# ---------------------------------------------------------------------------------------------------------------
def _seq_units(C: Corpus, seq: tuple) -> tuple[set, set, dict]:
    """(title units, heading units, {body unit: count}) holding the word sequence."""
    if len(seq) == 1:
        w = seq[0]
        return set(C.title.get(w, ())), set(C.head.get(w, ())), dict(C.body.get(w, {}))
    t = set.intersection(*[C.title.get(w, set()) for w in seq])
    h = set.intersection(*[C.head.get(w, set()) for w in seq])
    cand = set(C.body.get(seq[0], {}))
    for w in seq[1:]:
        cand &= set(C.body.get(w, {}))
    phrase = " " + " ".join(seq) + " "
    t = {u for u in t if phrase in C.title_text.get(u, "")}
    h = {u for u in h if phrase in C.head_text[u]}
    b = {u: C.text[u].count(phrase) for u in cand}
    return t, h, {u: c for u, c in b.items() if c}


def score_record(C: Corpus, id: str, r: dict, cache: dict) -> list[tuple]:
    """[(unit, score, reason)] best first, for one record."""
    best: dict[int, tuple] = {}
    ment: Counter = Counter()  # mentions of any of its names per unit: breaks ties (most mentions first)

    def offer(u, s, why):
        if u not in best or s > best[u][0]:
            best[u] = (s, why)

    loose = _tier(id) == 3  # an outside page or a decision: one plain word in a title is not about it
    for term, seq, w, kind in keys_of(id, r):
        if loose and len(seq) == 1 and not IDENT.match(term):
            continue
        hit = cache.get(seq)
        if hit is None:
            hit = cache[seq] = _seq_units(C, seq)
        t, h, b = hit
        if len(t) > max(20, C.n * 0.05) and len(seq) == 1:  # a word in very many titles says nothing
            t = set()
        if len(h) > C.df_max * 2 and len(seq) == 1:
            h = set()
        code = kind == "code"
        for u in t:
            spec = len(seq) / max(len(seq), C.title_len.get(u, 1))
            offer(u, 10 * w * (0.5 + 0.5 * spec), ("c:" if code else "t:") + term)
        for u in h:
            hl = len(set(words(C.units[u]["head"]))) or 1
            spec = len(seq) / max(len(seq), hl)
            offer(u, 6 * w * (0.5 + 0.5 * spec), ("c:" if code else "h:") + term)
        if len(b) <= C.df_max or len(seq) > 1 and len(b) <= C.df_max * 3:
            idf = math.log(C.n / (1 + len(b))) / math.log(C.n)
            for u, c in b.items():
                ment[u] += c
                rare = 2.5 if len(seq) == 1 and IDENT.match(term) else 1.0  # one mention of AudioSystem counts
                offer(u, min(4.0, w * rare * (1 + math.log2(c)) * (0.4 + idf)), f"m:{term}:{c}")
    hand = [t for name in HAND for t in (r.get("r") or {}).get(name, [])]
    if (r.get("path") or "").endswith(".md"):
        hand.append("f:" + r["path"])
    for t in hand:
        u = C.unit_of.get(t)
        if u is not None:
            offer(u, 40.0, "l")
    ranked = sorted(((u, s, why) for u, (s, why) in best.items() if s >= MIN_SCORE),
                    key=lambda x: (-round(x[1], 6), -ment[x[0]], x[0]))
    out, per = [], Counter()
    for u, s, why in ranked:
        d = C.units[u]["doc"]
        if per[d] >= PER_DOC:
            continue
        per[d] += 1
        out.append((u, s, why))
        if len(out) >= TOP:
            break
    return out


def _tier(id: str) -> int:
    """Shapes lists game parts first, then the studio's work, then everything else (decisions, outside pages)."""
    return 0 if id.startswith(GAME_PARTS) else 1 if id.startswith(CODE_PARTS) else 2 if id.startswith(WORK) else 3


def apply(views: list[fa.View], repo=None) -> dict:
    """Write `read` (+ `rn.read`) on every record and `shapes` (+ `rn.shapes`) on docs and sections."""
    byid = {v.id: v for v in views}
    dv = byid.get("docs")
    if dv is None:
        return {"records": 0}
    C = Corpus(dv, repo or fa.REPO)
    cache: dict = {}
    shapes: dict[str, list] = defaultdict(list)
    done = 0
    later = []
    for v in views:
        if v.external or v.id in SKIP_VIEWS:
            continue
        for id, r in v.records.items():
            if id.startswith("bucket:") or (v.id, r.get("k")) in SKIP_KINDS or id == v.root:
                continue
            got = score_record(C, id, r, cache)
            if r.get("k") in TASK_KINDS:
                later.append((id, r, got))
                continue
            if not got:
                continue
            r.setdefault("r", {})["read"] = [C.units[u]["id"] for u, _, _ in got]
            r.setdefault("rn", {})["read"] = [why for _, _, why in got]
            done += 1
            for u, s, why in got:
                if why[0] in "ltch" and (why == "l" or _tier(id) < 3):
                    shapes[C.units[u]["id"]].append((s, id, why))
                    d = C.units[u]["doc"]
                    if d != C.units[u]["id"]:
                        shapes[d].append((s * 0.8, id, why))
    names_of = {id: r.get("n") for v in views if not v.external for id, r in v.records.items()}
    recs = {id: r for v in views if not v.external for id, r in v.records.items()}
    for id, r, got in later:  # a task: its own strong hits, then the docs of what it is about, then mentions
        strong = [(C.units[u]["id"], why) for u, _, why in got if why[0] in "ltch"]
        weak = [(C.units[u]["id"], why) for u, _, why in got if why[0] not in "ltch"]
        inherit = []
        for t in [t for name in TASK_FROM for t in (r.get("r") or {}).get(name, [])]:
            tr = recs.get(t) or {}
            for d in ((tr.get("r") or {}).get("read") or [])[:TASK_PER]:
                inherit.append((d, "v:" + (tr.get("n") or tail(t))))
        keep, seen = [], set()
        for d, why in strong + inherit + weak:
            if d in seen:
                continue
            seen.add(d)
            keep.append((d, why))
            if len(keep) >= TOP:
                break
        if not keep:
            continue
        r.setdefault("r", {})["read"] = [d for d, _ in keep]
        r.setdefault("rn", {})["read"] = [w for _, w in keep]
        done += 1
        for u, s, why in got:
            if why == "l":
                shapes[C.units[u]["id"]].append((s, id, why))
    nshape = 0
    for tid, lst in shapes.items():
        rec = dv.records.get(tid)
        if rec is None:
            continue
        seen, names, keep = set(), set(), []
        doc = tid.split("#")[0][2:]
        for s, id, why in sorted(lst, key=lambda x: (_tier(x[1]), -x[0], x[1])):
            if id in seen or (id.startswith("dec:") and id[4:].split("#")[0] == doc):
                continue
            seen.add(id)
            nm = (names_of.get(id) or id).lower()
            if nm in names:  # Audio the system and Audio the folder: one is enough
                continue
            names.add(nm)
            keep.append((id, why))
            if len(keep) >= SHAPES_TOP:
                break
        rec.setdefault("r", {})["shapes"] = [i for i, _ in keep]
        rec.setdefault("rn", {})["shapes"] = [w for _, w in keep]
        nshape += 1
    return {"records": done, "docs": nshape, "units": C.n}
