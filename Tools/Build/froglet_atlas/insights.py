"""Insights: findings no single source could give, computed by crossing every view of the atlas.

Each detector reads the built views (after `link_views`, so reverse relations are in place) and returns findings:
one short sentence, the nodes it is about, a "do this" line, a severity (3 high, 2 medium, 1 low) and a size (how
many things it touches). The Insights view groups them by the kind of action they ask for; every node a finding
names gets an `insights` relation back to it, and the lens `insights` counts open findings per node so any view can
light up the nodes that carry one.

    python3 Tools/Build/froglet_atlas insights [--fresh] [--all] [--group G] [--json]

The build calls `apply(views, xref, near_scores)` after `near_links`; it is deterministic (no clock, no network) and
runs in a few seconds. Contract: Docs/LoopAtlas/VIEWS.md section 9 (Insights) and section 2 (`insight:`).
To add a detector: write `def det_<name>(X) -> list[dict]` with `finding(...)`, add it to DETECTORS, and give it a
group from GROUPS.
"""
from __future__ import annotations

import collections
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import froglet_atlas as fa

# The kinds of action a finding asks for, in the order the view shows them. (id, name, what it holds and what to do)
GROUPS = [
    ("promised", "Promised to players but untested",
     "Things players touch (game cards, vessels, abilities) that no test, sign-off or QA pass has ever covered."),
    ("blind", "Played but not measured",
     "Loops the player journeys pass through that no analytics event counts, so nobody can see whether they work."),
    ("canon", "The canon and the game disagree",
     "Where a law of the canon, the lore or a design rule says one thing and the code or the cards do another."),
    ("uneven", "Uneven across the fleet and the roster",
     "A vessel or game card missing pieces most of its siblings have (a doc, tests, a kit, Notion pages, tasks)."),
    ("designed", "Designed but never built",
     "Ideas drawn on the flow charts or written in the loop model that the game does not have, with no task on them."),
    ("docs", "Docs out of date with the code",
     "Docs and LOCKED rules that name files, C# types or members which are no longer in the repo; a reader following "
     "them hits a dead end."),
    ("locked", "LOCKED rules the code has moved on from",
     "LOCKED rules whose files kept changing after the rule was set: the rule's owner should read those commits."),
    ("skills", "Skills that send Claude to dead ends",
     "Skills (.claude/skills) that name files, tools or other skills that no longer exist, so every session that "
     "loads them starts from a wrong map."),
    ("forgotten", "Ideas everyone forgot",
     "Proposals and ideas that nothing links to: no task, no decision, no experiment, no commit."),
    ("homeless", "Work outside the repo with no home in the canon",
     "Recent Figma, FigJam and Notion design work linked to no loop, vessel or game card, and lab pages that live "
     "only on the live artifact."),
    ("twins", "Probably the same thing, never linked",
     "Records in two sources that share so many neighbours they are almost certainly about the same thing."),
    ("dangling", "Dangling links",
     "Relations that point at an id no view holds: a typo, a renamed thing, or a source the atlas does not read yet."),
    ("lessons", "Lessons to teach",
     "The same kind of finding in many places is a missing check or skill rule, not many chores: what to add, and "
     "which skill or check to amend, so it stops recurring."),
]
# the area a finding's proposal lands in (PROCESS.md areas: game, app, ai, art, launch, tooling)
AREA = {"promised": "game", "blind": "app", "canon": "game", "uneven": "game", "designed": "game", "docs": "tooling",
        "locked": "tooling", "skills": "tooling", "forgotten": "game", "homeless": "game", "twins": "tooling",
        "dangling": "tooling", "lessons": "tooling"}
GROUP_NAME = {g: n for g, n, _ in GROUPS}
# what a group is called on the map, short enough to read on a small circle; the full name opens its card
SHORT = {"promised": "Untested promises", "blind": "Played, not measured", "canon": "Canon vs game",
         "uneven": "Uneven siblings", "designed": "Designed, not built", "docs": "Stale docs",
         "locked": "Stale LOCKED rules", "skills": "Broken skills", "forgotten": "Forgotten ideas",
         "homeless": "Design work with no home", "twins": "Likely twins", "dangling": "Dangling links",
         "lessons": "Lessons to teach"}
SEV_WORD = {3: "high", 2: "medium", 1: "low"}

# Folders whose docs are dated records (reports, prompts, night logs), not instructions: a dead path there matters less.
HISTORICAL = ("Docs/Reports/", "Docs/prompts/", "/night/", "Docs/BranchArchive/", "LEARNINGS.md", "_DONE.md",
              "Docs/Handoffs/", "Docs/Archive/", "Docs/archive/", "/archive/", "HISTORY", "CHANGELOG", "SYNC_LOG",
              "_LOG", "AUDIT")
PATH_RE = re.compile(r"(?<![\w/.-])((?:Assets|Tools|Docs|Port|ProjectSettings)/[\w./ -]*?"
                     r"\.(?:cs|md|asset|prefab|unity|shader|shadergraph|mat|py|json|yaml|uxml|uss|asmdef))(?![\w./-])")
PLACEHOLDER = re.compile(r"(\.\.\.|…|<|>|\{|\}|\*|/[XxYy]\.|/Foo|/Bar|/Name\.|/MyNew|/My[A-Z]|/New[A-Z]\w*\.|/Your|/Example|_x[_.]|_X[_.]|/x_)")


def finding(det: str, key: str, n: str, nodes: list, do: str, sev: int, group: str, d: str = "",
            facts: list | None = None, size: int | None = None, tags: list | None = None) -> dict:
    nodes = list(dict.fromkeys(x for x in nodes if x))
    return {"id": f"insight:{det}/{fa.slug(key)}", "det": det, "n": n, "nodes": nodes, "do": do, "sev": sev,
            "group": group, "d": d, "facts": facts or [], "size": size if size is not None else len(nodes),
            "tags": tags or []}


def score(f: dict) -> float:
    return f["sev"] * 10 + math.log2(1 + f["size"])


# ---------------------------------------------------------------------------------------------------------------
# what every detector reads
class X:
    """The crossed views: every record by id, its home view, the repo's files, and small helpers."""

    def __init__(self, views: list, xref: dict, near_scores: dict | None = None, repo: Path = fa.REPO):
        self.views = {v.id: v for v in views if not v.external}
        self.xref = xref
        self.near = near_scores or {}
        self.repo = repo
        self.R: dict[str, dict] = {}
        self.home: dict[str, str] = {}
        for v in views:
            if v.external:
                continue
            for id, r in v.records.items():
                if id not in self.R:
                    self.R[id], self.home[id] = r, v.id
        self.twin = {}
        for id, r in self.R.items():
            for x in r.get("x", []):
                self.twin.setdefault(x, id)
        out = subprocess.run(["git", "-C", str(repo), "ls-files"], capture_output=True, text=True).stdout
        self.files = set(out.splitlines())
        self.dirs = set()
        for f in self.files:
            p = f
            while "/" in p:
                p = p.rsplit("/", 1)[0]
                if p in self.dirs:
                    break
                self.dirs.add(p)
        self.by_base: dict[str, list] = {}
        for f in self.files:
            self.by_base.setdefault(f.rsplit("/", 1)[-1], []).append(f)

    def view(self, vid: str) -> dict:
        v = self.views.get(vid)
        return v.records if v else {}

    def rec(self, id: str) -> dict:
        return self.R.get(id) or self.R.get(self.twin.get(id, ""), {}) or {}

    def rel(self, id: str, name: str) -> list:
        r = self.rec(id)
        return list((r.get("r") or {}).get(name, []))

    def name(self, id: str) -> str:
        r = self.rec(id)
        return r.get("n") or id.split(":", 1)[-1]

    def held(self, id: str) -> bool:
        return id in self.xref or id in self.twin

    def exists(self, path: str) -> bool:
        return path in self.files or path.rstrip("/") in self.dirs

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-c", "gc.auto=0", "-C", str(self.repo), *args], capture_output=True, text=True,
                              errors="replace").stdout

    _code = None

    def code(self) -> dict:
        """The C# types in the repo now (name -> files) and the ones history deleted or renamed
        (name -> (new name or None, commit, date)), from one `git grep` and one `git log`."""
        if self._code is not None:
            return self._code
        types: dict[str, list] = collections.defaultdict(list)
        for line in self.git("grep", "-o", "-E", r"\b(class|struct|enum|interface|record)\s+[A-Za-z_][A-Za-z0-9_]*",
                             "--", "*.cs").splitlines():
            f, _, decl = line.partition(":")
            types[decl.split()[-1]].append(f)
        gone: dict[str, tuple] = {}
        sha = date = ""
        for line in self.git("log", "-M", "--diff-filter=DR", "--name-status", "--format=@%h %ad", "--date=short",
                             "--", "*.cs").splitlines():
            if line.startswith("@"):
                sha, date = line[1:].split(" ", 1)
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            old = parts[1].rsplit("/", 1)[-1][:-3]
            new = parts[2].rsplit("/", 1)[-1][:-3] if parts[0].startswith("R") and len(parts) > 2 else None
            if old in types or old in gone or new == old:
                continue
            gone[old] = (new if new in types else None, sha, date)
        # a name still written in some C# file (an enum member, a property, a namespace) is not gone
        camel = set(self.git("grep", "-h", "-o", "-E", r"\b[A-Z][a-z0-9]+[A-Z][A-Za-z0-9_]*", "--", "*.cs").split())
        gone = {k: v for k, v in gone.items() if k not in camel}
        self._code = {"types": dict(types), "gone": gone, "members": {}, "camel": camel}
        return self._code

    def member_gone(self, typ: str, member: str) -> bool:
        """True when no C# file has the word `member` (checked in the type's own files first, then the repo)."""
        memo = self.code()["members"]
        if re.match(r"[A-Z][a-z0-9]+[A-Z]", member):
            return member not in self.code()["camel"]
        if member not in memo:
            hit = False
            for f in self.code()["types"].get(typ, []):
                try:
                    if re.search(r"\b" + re.escape(member) + r"\b", (self.repo / f).read_text(errors="ignore")):
                        hit = True
                        break
                except OSError:
                    pass
            if not hit:  # past the budget, assume it exists: a false "gone" costs a reader more than a miss
                hit = len(memo) >= 400 or bool(self.git("grep", "-l", "-w", "-F", "-m", "1", member, "--", "*.cs").strip())
            memo[member] = not hit
        return memo[member]


# ---------------------------------------------------------------------------------------------------------------
# detectors
def det_untested(X: X) -> list:
    """Game cards on a live roster and vessels in the fleet with no test of any kind."""
    out = []
    games = {i: r for i, r in X.view("games").items() if r.get("k") == "game" and r.get("st") == "listed"}
    scenes = [s for i in games for s in X.rel(i, "testedBy") if s.startswith("scene:")]
    signed = [s for s in scenes if (X.rec(s).get("m") or {}).get("signoffs", 0) > 0]
    unsigned = sorted(i for i in games if not any((X.rec(s).get("m") or {}).get("signoffs", 0) > 0
                                                  for s in X.rel(i, "testedBy") if s.startswith("scene:")))
    if games and len(unsigned) > len(games) * 0.5:
        out.append(finding("untested", "roster-unsigned",
                           f"{len(unsigned)} of {len(games)} listed game cards have no scene sign-off "
                           f"({len(scenes) - len(signed)} of {len(scenes)} Amoebius test scenes never flown)",
                           unsigned, "Open a game card, press Build, fly its I1 scene in Amoebius and press Sign off "
                                     "(it lands in Docs/QA/scene_signoffs.jsonl); start with the cards that have open "
                                     "tasks.",
                           3, "promised", size=len(unsigned),
                           d="The tests view lists a scene per card and intensity; the games view lists the cards on "
                             "the Arcade and Arena rosters. Crossed, every card a player can pick today is unproven."))
    # vessels: QA items, AI experiments, test suites
    fleet = {i: r for i, r in X.view("fleet").items() if r.get("k") == "vessel"}
    none = []
    for i in sorted(fleet):
        tb = X.rel(i, "testedBy") + X.rel(fleet[i].get("x", [""])[0], "testedBy")
        qa = [t for t in tb if t.startswith("qa:")]
        ai = [t for t in tb if t.startswith(("exp:", "job:"))]
        if not qa and not ai and not tb:
            none.append(i)
    for i in none:
        games_ = X.rel(i, "games")
        out.append(finding("untested", f"vessel-{i}", f"{X.name(i)} flies in {len(games_)} game cards, and no QA item, "
                           "test suite or AI experiment tests it", [i] + games_[:6],
                           f"Add a QA block for {X.name(i)} (Docs/QA/QA_BACKLOG.md) or an AI parity run "
                           "(/vessel-ai) before the next playtest.", 2 if games_ else 1, "promised"))
    # QA items that failed and still name live things
    for i, r in sorted(X.view("tests").items()):
        if r.get("k") == "qa" and r.get("st") in ("fail", "retest", "blocked") \
                and not re.match(r"(superseded|replaced|retired)\b", r.get("n", ""), re.I):
            about = X.rel(i, "tests")
            out.append(finding("untested", f"qa-{i}", f"QA item “{r['n'][:80]}” is marked {r['st']}"
                               + (f" and names {', '.join(X.name(a) for a in about[:3])}" if about else ""),
                               [i] + about, "Fix what failed and run the item again; record the result with "
                                            "/qa-backlog.", 2, "promised"))
    return out


def det_blind(X: X) -> list:
    """Current loops no event measures, ranked by how often the persona journeys pass through them."""
    visits, later = collections.Counter(), collections.Counter()
    churn = collections.Counter()
    for i, r in X.view("players").items():
        if r.get("k") != "step":
            continue
        today = "/now/" in i
        for t in (r.get("r") or {}).get("visits", []) + (r.get("r") or {}).get("loops", []):
            (visits if today else later)[t] += 1
            if today and (r.get("st") == "churn" or "churn" in (r.get("tg") or [])):
                churn[t] += 1
    loop_file = {}
    for f in sorted((X.repo / "Docs/LoopAtlas/model/loops").glob("*.yaml")):
        for m in re.finditer(r"^- id: (\S+)", f.read_text(encoding="utf-8", errors="ignore"), re.M):
            loop_file[m.group(1)] = f"Docs/LoopAtlas/model/loops/{f.name}"
    # the instrumentation plan: loop -> (event, rank, the member it fires in), best-ranked event first
    plan_of = {}
    try:
        import yaml
        plan = yaml.safe_load((X.repo / "Docs/LoopAtlas/instrumentation-plan.yaml").read_text(encoding="utf-8")) or {}
    except Exception:  # no plan, or one that does not parse: the findings say what they said before
        plan = {}
    ranked = sorted((plan.get("events") or {}).items(), key=lambda kv: (kv[1].get("rank", 99), kv[0]))
    for rank, (e, spec) in enumerate(ranked, 1):
        for lid in spec.get("loops") or []:
            code = next((c for c in spec.get("code") or [] if lid in (c.get("for") or [lid])), {})
            at = (code.get("at") or "")[2:]
            marks = lid in (spec.get("marks") or {})
            if lid not in plan_of or (marks and not plan_of[lid][3]):   # the event that marks the loop's step wins
                plan_of[lid] = (e, rank, ".".join(at.split(".")[-2:]) or "the code", marks)
    out, quiet = [], []
    for i, r in sorted(X.view("loops").items()):
        if r.get("k") not in ("loop", "verb", "combo") or r.get("ly") in ("x", "plan", "prop"):
            continue
        if r.get("st") not in ("built", "part"):
            continue
        if X.rel(i, "measuredBy"):
            continue
        v, lv = visits.get(i, 0), later.get(i, 0)
        if not v and not lv:
            if r.get("k") == "loop":
                quiet.append(i)
            continue
        personas = sorted({s.split("/")[0] for s in X.rel(i, "visitedBy")})
        sev = 3 if v >= 25 else 2 if v >= 8 or lv >= 40 else 1
        built = "built" if r.get("st") == "built" else "partly built"
        n = (f"Today's player journeys pass through “{r['n']}” {v} times, and no analytics event counts it" if v else
             f"“{r['n']}” is {built} and the Proposed journeys pass through it {lv} times, yet no event counts it")
        if churn.get(i):
            n += f" ({churn[i]} journey{'s' if churn[i] > 1 else ''} churn{'' if churn[i] > 1 else 's'} there)"
            sev = max(sev, 2)
        lid = i[2:]
        planned = plan_of.get(lid)
        do = (f"Build `{planned[0]}` (#{planned[1]} in Docs/LoopAtlas/instrumentation-plan.yaml, the Data view's Blind "
              f"spots): it fires in `{planned[2]}`." if planned else
              f"`game_completed` already carries the mode: add `{lid}` to its loops in Docs/LoopAtlas/instrumentation.yaml "
              f"if one completed match of {r['n']} is one pass; otherwise give it a `measure` in {loop_file.get(lid, 'model/loops')}."
              if lid.startswith("round.") else
              f"Give `{lid}` a `measure` (the event that marks one pass) in {loop_file.get(lid, 'Docs/LoopAtlas/model/loops')}, "
              "and if the game does not send that event yet, add it to Docs/Analytics/EVENT_SCHEMA.json.")
        out.append(finding("blind", i, n, [i] + personas, do, sev, "blind",
                           size=max(v, lv // 3, 1), facts=[["Journey steps today", str(v)],
                                                         ["Journey steps, Proposed layer", str(lv)],
                                                         ["Journeys that churn here today", str(churn.get(i, 0))],
                                                         ["Loop file", loop_file.get(lid, "—")]]))
    if quiet:
        out.append(finding("blind", "quiet-built-loops", f"{len(quiet)} built loops no journey passes through have no "
                           f"event either ({_join([X.name(q) for q in quiet[:4]])}" + (", …)" if len(quiet) > 4 else ")"),
                           quiet, ("Build their events from Docs/LoopAtlas/instrumentation-plan.yaml (" +
                                   ", ".join(sorted({f"`{plan_of[q[2:]][0]}`" for q in quiet if q[2:] in plan_of})) +
                                   "); until then nobody can tell whether anyone plays them.")
                           if any(q[2:] in plan_of for q in quiet) else
                           "Give each a `measure` when its loop is next touched; until then nobody can tell "
                           "whether anyone plays them.", 1, "blind", size=len(quiet)))
    return out


def det_canon(X: X) -> list:
    """The canon's own findings (each departs from a law), strongest first, with the cards they touch."""
    out = []
    w = {"high": 3, "medium": 2, "low": 1}
    for i, r in sorted(X.view("canon").items()):
        if r.get("k") != "finding":
            continue
        sev = w.get(r.get("st"), 1)
        nodes = [i] + X.rel(i, "breaks") + X.rel(i, "riskTo") + X.rel(i, "questionOf")
        law = X.rel(i, "breaks")
        sug = re.search(r"\*\*Suggested\.?\*\*\s*(.+?)(?:\n\n|$)", r.get("body") or "", re.S)
        lawname = f"the law “{X.name(law[0])}”" if law else "the canon"
        do = (f"{' '.join(sug.group(1).split())[:300].rstrip('.')}. If {lawname} is what should change instead, "
              "record that as a dated decision (/canon-check)."
              if sug else f"Change the game to match {lawname}, or change the law with a dated decision (/canon-check).")
        out.append(finding("canon", i.split(":", 1)[1], r["n"], nodes, do, sev, "canon",
                           d=(r.get("d") or "")[:400]))
    # the lore never names a vessel
    vessels = [i for i, r in X.view("fleet").items() if r.get("k") == "vessel"]
    lore = X.view("lore")
    if vessels and lore:
        text = " ".join(f"{r.get('n', '')} {r.get('d', '')} {r.get('body', '')} "
                        + " ".join(str(f[1]) for f in r.get("f", []) if len(f) > 1) for r in lore.values())
        named = [v for v in vessels if re.search(r"\b" + re.escape(X.name(v)) + r"\b", text)]
        unnamed = [v for v in vessels if v not in named]
        if len(unnamed) >= len(vessels) * 0.75:
            out.append(finding("canon", "lore-has-no-vessels",
                               f"The lore names {len(named)} of the {len(vessels)} vessels; "
                               f"{len(unnamed)} hulls players fly every match have no place in the world's story",
                               sorted(unnamed), "Give each vessel a line in Docs/Lore (who builds it, which domain "
                                                "flies it) so pilots, factions and hulls belong to one world.",
                               2, "canon"))
    return out


def det_uneven(X: X) -> list:
    """A vessel or a game card that lacks pieces most of its siblings have."""
    out = []
    fleet = {i: r for i, r in X.view("fleet").items() if r.get("k") == "vessel"}
    kits = {r.get("x", [""])[0]: i for i, r in X.view("assets").items() if r.get("k") == "kit"}
    flown = collections.Counter()
    for i, r in X.view("fleet").items():
        if r.get("k") == "pilot":
            for c in X.rel(i, "flies"):
                if c.startswith("L:combo/"):
                    flown[c.split("/")[1]] += 1
    feats: dict[str, dict[str, bool]] = {}
    for i, r in fleet.items():
        alt = r.get("x", [])
        rels = lambda n: X.rel(i, n) + [t for a in alt for t in X.rel(a, n)]  # noqa: E731
        key = i.split(":", 1)[1].replace(" ", "")
        feats[i] = {
            "a vessel doc": bool(rels("docs")),
            "four abilities": sum(1 for a in X.view("fleet") if a.startswith(f"A:{key}/")) >= 4,
            "game cards": bool(rels("games")),
            "combos in the loop model": bool(rels("combos")),
            "pilots who fly it": bool(flown.get(key)),
            "an asset kit": i in kits,
            "tasks": bool(rels("work")),
            "a QA item": any(t.startswith("qa:") for t in rels("testedBy")),
            "an AI experiment": any(t.startswith(("exp:", "job:")) for t in rels("testedBy")),
        }
    out += _outliers("fleet", feats, X, "vessel", "fleet")
    games = {i: r for i, r in X.view("games").items() if r.get("k") == "game" and r.get("st") == "listed"}
    gfeats = {}
    for i, r in games.items():
        gfeats[i] = {
            "a design doc": bool(X.rel(i, "docs")),
            "tasks": bool(X.rel(i, "work")),
            "a QA item": any(t.startswith("qa:") for t in X.rel(i, "testedBy")),
            "an AI or compute run": any(t.startswith(("exp:", "job:")) for t in X.rel(i, "testedBy")),
            "a card picture": bool(r.get("img") or r.get("vs")),
        }
    out += _outliers("roster", gfeats, X, "game card", "roster")
    # vessels a game card seats that the fleet does not have
    for i, r in sorted(games.items()):
        bad = [t for t in X.rel(i, "vessels") if t.startswith("V:") and not X.held(t)]
        if bad:
            out.append(finding("uneven", f"seat-{i}", f"{r['n']} seats {', '.join(b[2:] for b in bad)}, which the fleet "
                               "does not know by that name", [i] + bad, "Use the fleet's vessel id (no spaces: "
                               "`V:BrittleStar`) in the card's vessel list.", 1, "dangling"))
    # element grammar: slots the canon judged off, per vessel
    off = collections.defaultdict(list)
    for i, r in X.view("canon").items():
        if r.get("k") == "cell" and r.get("st") == "off" and i.startswith("canon:grammar/"):
            off[i.split("/")[1]].append(i)
    for v, cells in sorted(off.items()):
        if len(cells) >= 2:
            out.append(finding("uneven", f"grammar-{v}", f"{v}: {len(cells)} of its four element slots read as another "
                               "element's verb (element grammar)", [f"V:{v}"] + cells,
                               f"Rework {v}'s off slots so each element does its one thing (/elemental-loop step 4).",
                               2, "canon"))
    return out


# where each missing piece of a vessel or a game card is made (the Notion pages were dropped: the team left Notion)
GAP_HOW = {
    "a vessel doc": "write Assets/_Scripts/Controller/Vessel/R_VesselActions/{doc}.md (/vessel)",
    "four abilities": "finish the kit (/vessel, /elemental-loop)",
    "game cards": "give it a Time game first (/arcadegame, /elemental-loop step 0)",
    "combos in the loop model": "name two combos in Docs/LoopAtlas/model/loops (/loop-atlas)",
    "pilots who fly it": "add a pilot who flies it (/pilot-creator)",
    "an asset kit": "add its kit to the Assets view's kits (Tools/Build/froglet_atlas/views/assets.py)",
    "tasks": "add a task for its next step",
    "a QA item": "add a QA block to Docs/QA/QA_BACKLOG.md (/qa-backlog)",
    "an AI experiment": "run an AI parity check (/vessel-ai)",
    "an AI or compute run": "run its AI at I1 to I4 (/vessel-ai)",
    "a design doc": "write its design doc beside its controller (/arcadegame)",
    "a card picture": "render its card art (/cardart)",
}


def _outliers(det: str, feats: dict, X: X, what: str, where: str) -> list:
    if not feats:
        return []
    names = list(next(iter(feats.values())).keys())
    share = {f: sum(1 for v in feats.values() if v[f]) / len(feats) for f in names}
    common = [f for f in names if share[f] >= 0.6]
    out = []
    for i in sorted(feats):
        miss = [f for f in common if not feats[i][f]]
        if len(miss) < 2:
            continue
        has = [f for f in names if feats[i][f]]
        sev = 3 if len(miss) >= 4 else 2 if len(miss) >= 3 else 1
        do = "; ".join(f"{m}: {GAP_HOW.get(m, 'add it')}" for m in miss[:4]).format(
            doc=X.name(i).upper().replace(" ", "_")) + "."
        do = do[:1].upper() + do[1:]
        out.append(finding(det, i, f"{X.name(i)} lacks {_join(miss)}, which most of the {where} has",
                           [i], do,
                           sev, "uneven", size=len(miss),
                           facts=[["Missing", ", ".join(miss)], ["Has", ", ".join(has) or "—"],
                                  ["How common", ", ".join(f"{f} {round(share[f] * 100)}%" for f in common)]]))
    return out


def _join(xs: list) -> str:
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1] if xs else ""


def det_designed(X: X) -> list:
    """Concepts the flow charts carry that the game lacks, and Planned loops with no task."""
    out = []
    for i, r in sorted(X.view("planning").items()):
        if r.get("k") != "concept" or r.get("st") not in ("absent", "part"):
            continue
        shapes = len(X.rel(i, "holds"))
        about = [t for t in X.rel(i, "about") if not t.startswith("term:")]
        work = [t for a in about for t in X.rel(a, "work") if (X.rec(t).get("m") or {}).get("open")]
        if r["st"] == "part" and work:
            continue  # partly built and an open task is on it: work in progress, not a finding
        word = "absent from" if r["st"] == "absent" else "only partly in"
        sev = (3 if shapes >= 10 else 2) if r["st"] == "absent" else (2 if shapes >= 15 else 1)
        out.append(finding("designed", i.split(":", 1)[1],
                           f"“{r['n']}” is drawn on {shapes} flow-chart shape{'s' if shapes != 1 else ''} and is {word} the game"
                           + ("" if work else "; no open task is about it"),
                           [i] + about, (f"Decide at the next design review: give “{r['n']}” a task and a Planned loop, "
                                         "or set its `now: dropped` in Docs/LoopAtlas/flows/concepts.yaml so nobody designs against it."
                                         if r["st"] == "absent" else
                                         f"Name the missing half of “{r['n']}” (the card's “The game today” says what "
                                         "exists) and give it a task, or write in its `game` line (flows/concepts.yaml) that the rest was dropped."),
                           sev if not work else max(1, sev - 1), "designed", size=shapes,
                           facts=[["The game today", next((f[1] for f in r.get("f", []) if f[0] == "The game today"), "—")]]))
    for i, r in sorted(X.view("loops").items()):
        if r.get("k") == "loop" and r.get("ly") == "plan":
            if not X.rel(i, "work"):
                out.append(finding("designed", f"plan-{i}", f"The loop “{r['n']}” is on the Planned layer and no task "
                                   "works on it", [i], "Add a task for its first step, or move it back to Proposed.",
                                   2, "designed"))
    return out


CODE_SPAN = re.compile(r"`([A-Z][a-z0-9]+[A-Z][A-Za-z0-9]*)(?:\.([A-Za-z_][A-Za-z0-9_]*))?(?:\(\))?`")


# A line that says its subject is gone ("deleted 2026-10-16", "retired", "on the lab branch") names it on purpose, and a
# section headed as a log, a history or superseded is a dated record: neither sends a reader to a dead end.
GONE_SAID = re.compile(r"\b(deleted|retired|removed|renamed|no longer exists?|since gone|was retired|"
                       r"on (?:the|its|a) (?:lab |research )?branch|lab branch(?:es)?)\b", re.I)
LOG_HEAD = re.compile(r"^(#{1,6})\s+.*\b(log|history|changelog|learnings|discoveries|superseded|retired|archived)\b",
                      re.I)


def living(text: str) -> str:
    """The part of a doc that instructs today: drop log/history sections and lines that already say their subject is
    gone. Fenced code is kept as it is (a `#` comment there is not a heading)."""
    out, skip, fence = [], 0, False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        h = None if fence else re.match(r"^(#{1,6})\s", line)
        if h:
            if skip and len(h.group(1)) <= skip:
                skip = 0
            m = LOG_HEAD.match(line)
            if m and not skip:
                skip = len(m.group(1))
        if skip or GONE_SAID.search(line):
            continue
        out.append(line)
    return "\n".join(out)


def stale_in(X: X, text: str) -> dict:
    """What a doc's text names that the repo no longer has: files (gone or moved), C# types and members."""
    dead, moved, types, members = [], [], [], []
    paths = {re.split(r"\s(?=(?:Assets|Tools|Docs|Port|ProjectSettings)/)", m)[-1] for m in PATH_RE.findall(text)}
    for m in sorted(paths):  # (a path may hold spaces, so "see Docs/A Docs/B.md" is cut at the second root)
        if PLACEHOLDER.search(m) or X.exists(m) or re.search(r"\s--?[a-z]|\.(?:sh|py|cjs|mjs|js)\s", m):
            continue  # "tool.cjs --ref x.json" / "trace.sh x.json" is a command line, not a path
        top = m.split("/", 1)[0]  # Port/ mirrors Assets/ in C#: a twin there is not where the file moved
        cand = [c for c in X.by_base.get(m.rsplit("/", 1)[-1], []) if c.split("/", 1)[0] == top]
        (moved if len(cand) == 1 else dead).append((m, cand[0] if len(cand) == 1 else None))
    code = X.code()
    seen = set()
    for typ, mem in CODE_SPAN.findall(text):
        if (typ, mem) in seen:
            continue
        seen.add((typ, mem))
        if typ in code["gone"]:
            new = code["gone"][typ][0]
            # "`Old` → `New`" on one line is a rename note, not a dead end
            if new and all(new in ln for ln in text.splitlines() if f"`{typ}" in ln):
                continue
            if typ not in [t for t, _ in types]:
                types.append((typ, code["gone"][typ]))
        elif mem and mem[0].isupper() and len(mem) > 3 and typ in code["types"] and X.member_gone(typ, mem):
            members.append(f"{typ}.{mem}")
    return {"dead": dead, "moved": moved, "types": types, "members": members}


def _stale_count(st: dict) -> int:
    return len(st["dead"]) + len(st["moved"]) + len(st["types"]) + len(st["members"])


def _type_note(typ: str, g: tuple) -> str:
    new, sha, date = g
    return f"`{typ}` → `{new}` (renamed {date}, {sha})" if new else f"`{typ}` (deleted {date}, {sha})"


def det_docs(X: X) -> list:
    """Docs and LOCKED rules that name repo files, C# types or members which no longer exist. A file or type that is
    gone from many docs at once is one finding (fix it everywhere); dated records (reports, prompts, logs) are left
    alone, since they describe the past."""
    out = []
    docs = [i for i, r in X.view("docs").items() if r.get("k") == "md" and i.startswith("f:")]
    per: dict[str, dict] = {}
    for i in sorted(docs):
        path = i[2:]
        if any(h in path for h in HISTORICAL):
            continue
        try:
            text = (X.repo / path).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        st = stale_in(X, living(text))
        if _stale_count(st):
            per[path] = st
    # the dead files and types the most docs still name (four or more): fix each everywhere in one pass
    named = collections.defaultdict(list)
    for path, st in per.items():
        for m, _ in st["dead"]:
            named[("file", m.rsplit("/", 1)[-1])].append(path)
        for t, _ in st["types"]:
            named[("type", t)].append(path)
    shared = dict(sorted(((k, v) for k, v in named.items() if len(v) >= 4), key=lambda kv: -len(kv[1]))[:12])
    for (kind, name), paths in sorted(shared.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        g = X.code()["gone"].get(name) if kind == "type" else None
        what = f"The C# type `{name}`" if kind == "type" else f"`{name}`"
        fix = (f"Replace `{name}` with `{g[0]}` in these {len(paths)} docs (renamed {g[2]}, {g[1]})" if g and g[0] else
               f"Remove or replace `{name}` in these {len(paths)} docs" +
               (f" (deleted {g[2]}, {g[1]})" if g else "; `git log --diff-filter=D -- '**/" + name + "'` shows what replaced it"))
        out.append(finding("docs", f"shared-{kind}-{name}", f"{what} is gone, and {len(paths)} docs still send readers to it",
                           [f"f:{p}" for p in paths], fix + ".", 2 if len(paths) >= 5 else 1, "docs", size=len(paths),
                           facts=[["Docs", ", ".join(paths[:12]) + (" …" if len(paths) > 12 else "")]],
                           tags=["stale-" + kind]))
        for p in paths:
            st = per[p]
            if kind == "file":
                st["dead"] = [(m, c) for m, c in st["dead"] if m.rsplit("/", 1)[-1] != name]
            else:
                st["types"] = [(t, x) for t, x in st["types"] if t != name]
    # the instructions every session reads, and the 20 most out-of-date other docs, each get their own finding; the rest
    # are summed up per folder (one finding a folder owner can work through)
    core_p = lambda p: p.startswith(("Docs/claude/", "CLAUDE.md")) or p.endswith("SKILL.md")  # noqa: E731
    ranked = sorted((p for p in per if _stale_count(per[p]) and not core_p(p)), key=lambda p: (-_stale_count(per[p]), p))
    own = set(ranked[:20]) | {p for p in per if core_p(p) and _stale_count(per[p])}
    folders = collections.defaultdict(list)
    for p in ranked[20:]:
        folders["/".join(p.split("/")[:2]) if p.count("/") >= 2 else (p.split("/")[0] if "/" in p else "(top level)")].append(p)
    for folder, paths in sorted(folders.items(), key=lambda kv: (-sum(_stale_count(per[p]) for p in kv[1]), kv[0])):
        k = sum(_stale_count(per[p]) for p in paths)
        if len(paths) == 1:
            own.add(paths[0])
            continue
        tops = sorted(paths, key=lambda p: -_stale_count(per[p]))
        out.append(finding("docs", f"folder-{folder}", f"{len(paths)} docs in {folder}/ name {k} files, C# types or "
                           f"members the code no longer has (most in {tops[0].rsplit('/', 1)[-1]}, "
                           f"{_stale_count(per[tops[0]])})", [f"f:{p}" for p in tops],
                           f"Whoever owns {folder}/ walks these {len(paths)} docs (the facts list each doc's count; each "
                           "doc's card names what is gone) and fixes or archives them in one pass.",
                           2 if k >= 20 else 1, "docs", size=k, tags=["stale-folder"],
                           facts=[["Docs", "; ".join(f"{p.rsplit('/', 1)[-1]} {_stale_count(per[p])}" for p in tops[:15])
                                   + (" …" if len(tops) > 15 else "")]]))
    for path, st in sorted(per.items()):
        k = _stale_count(st)
        if not k or path not in own:
            continue
        core = core_p(path)
        sev = 3 if k >= 15 or (core and k >= 3) else 2 if k >= 4 or core else 1
        names = [m.rsplit("/", 1)[-1] for m, _ in st["dead"] + st["moved"]] + [t for t, _ in st["types"]] + st["members"]
        parts = []
        if st["dead"] or st["moved"]:
            nf = len(st["dead"]) + len(st["moved"])
            parts.append(f"{nf} file{'s' if nf > 1 else ''}")
        if st["types"]:
            parts.append(f"{len(st['types'])} C# type{'s' if len(st['types']) > 1 else ''}")
        if st["members"]:
            parts.append(f"{len(st['members'])} member{'s' if len(st['members']) > 1 else ''}")
        n = f"{path} names {_join(parts)} that the code no longer has ({', '.join(names[:3])}" + (", …)" if k > 3 else ")")
        steps = []
        if st["moved"]:
            steps.append("point " + ", ".join(f"`{m.rsplit('/', 1)[-1]}` at `{c}`" for m, c in st["moved"][:3])
                         + (" and the rest that moved" if len(st["moved"]) > 3 else ""))
        ren = [(t, g) for t, g in st["types"] if g[0]]
        if ren:
            steps.append("rename " + ", ".join(f"`{t}` to `{g[0]}`" for t, g in ren[:3]))
        if st["dead"] or len(ren) < len(st["types"]) or st["members"]:
            gone = [m.rsplit("/", 1)[-1] for m, _ in st["dead"]] + [t for t, g in st["types"] if not g[0]] + st["members"]
            steps.append(f"cut or replace what was deleted ({', '.join(gone[:3])}{', …' if len(gone) > 3 else ''})")
        do = (steps[0][0].upper() + steps[0][1:] + "".join("; " + x for x in steps[1:]) + ".") if steps else "Update it."
        tags = (["stale-file"] if st["dead"] else []) + (["moved-file"] if st["moved"] else []) + \
               (["stale-type"] if st["types"] else []) + (["stale-member"] if st["members"] else [])
        out.append(finding("docs", path, n, [f"f:{path}"], do, sev, "docs", size=k, tags=tags,
                           facts=[["Gone", ", ".join(m for m, _ in st["dead"][:8]) or "—"],
                                  ["Moved", ", ".join(f"{m} → {c}" for m, c in st["moved"][:6]) or "—"],
                                  ["C# types gone", "; ".join(_type_note(t, g) for t, g in st["types"][:6]) or "—"],
                                  ["Members gone", ", ".join(st["members"][:8]) or "—"]]))
    # LOCKED rules naming missing files
    for i, r in sorted(X.view("decisions").items()):
        if r.get("k") != "rule":
            continue
        text = f"{r.get('d', '')} {r.get('body', '')}"
        gone = [m for m in sorted(set(PATH_RE.findall(text))) if not PLACEHOLDER.search(m) and not X.exists(m)]
        if gone:
            out.append(finding("docs", f"rule-{i}", f"A LOCKED rule names {len(gone)} file{'s' if len(gone) > 1 else ''} "
                               f"that no longer exist ({', '.join(g.rsplit('/', 1)[-1] for g in gone[:3])}): "
                               f"“{r['n'][:70]}”", [i] + X.rel(i, "docs"),
                               "Point the rule at the file that does the job now, or retire the rule with a dated "
                               "decision; a LOCKED rule on a dead path guards nothing.", 3, "docs", size=len(gone),
                               facts=[["Gone", ", ".join(gone)]]))
    return out


LOCK_RE = re.compile(r"LOCKED(?: rule)?,?\s*\(?([A-Z][a-z]+),?\s+(20\d\d-\d\d-\d\d)|\(LOCKED(?: rule)?,\s*([A-Z][a-z]+),?\s+"
                     r"(20\d\d-\d\d-\d\d)")
CODE_EXT = (".cs", ".py", ".shader", ".shadergraph", ".asset", ".prefab", ".mat", ".unity", ".uxml", ".uss", ".json",
            ".yaml", ".sh", ".asmdef")


def _rule_text(X: X, path: str, line: int) -> str:
    """The rule's own text: its section (a `##` heading) or its paragraph, from the doc."""
    try:
        lines = (X.repo / path).read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return ""
    i = max(0, min(line - 1, len(lines) - 1))
    j = i + 1
    if lines[i].startswith("#"):
        while j < len(lines) and not lines[j].startswith("#"):
            j += 1
    elif re.match(r"\s*([-*|]|\d+\.)\s", lines[i]):  # a list item: its own line and its indented continuation
        while j < len(lines) and lines[j].startswith(("  ", "\t")) and not re.match(r"\s*([-*|]|\d+\.)\s", lines[j]):
            j += 1
    else:
        while j < len(lines) and lines[j].strip() and not lines[j].startswith(("#", "- ", "* ", "**")):
            j += 1
    return "\n".join(lines[i:j])


def det_locked(X: X) -> list:
    """LOCKED rules whose governed files (the code its text names: paths and C# types) changed after the rule's date,
    with the commits, so the owner can read them against the rule."""
    rules = []
    for i, r in sorted(X.view("decisions").items()):
        if r.get("k") != "rule" or not r.get("t") or "LOCKED" not in (r.get("d") or ""):
            continue
        where = next((f[1] for f in r.get("f", []) if f[0] == "Where"), "")
        path, _, ln = where.rpartition(":")
        if not path or not ln.isdigit():
            continue
        if re.match(r"[`>]", r.get("d", "")) or path.endswith("INDEX.md"):
            continue  # an index line describing another doc, or a generated banner: not a rule
        text = _rule_text(X, path, int(ln)) or r.get("d", "")
        m = LOCK_RE.search(r.get("d", "")) or LOCK_RE.search(text)
        owner = (m.group(1) or m.group(3)) if m else (r.get("who") or ["P:?"])[0][2:]
        date = (m.group(2) or m.group(4)) if m else str(r["t"][0])[:10]
        files = {f for f in PATH_RE.findall(text) if X.exists(f) and f.endswith(CODE_EXT)}
        for typ, _ in CODE_SPAN.findall(text):
            for f in X.code()["types"].get(typ, [])[:2]:
                if f.startswith("Assets/"):
                    files.add(f)
        files -= {"Docs/claude/LOCKED_RULES.md", "CLAUDE.md"}
        if files:
            rules.append((i, r, owner, date, sorted(files)))
    if not rules:
        return []
    since = min(d for _, _, _, d, _ in rules)
    commits, cur = [], None
    for line in X.git("log", f"--since={since}", "--no-merges", "--name-only", "--format=@%h|%ad|%an|%s",
                      "--date=short").splitlines():
        if line.startswith("@"):
            sha, date, who, subj = (line[1:].split("|", 3) + ["", "", ""])[:4]
            cur = {"sha": sha, "date": date, "who": who, "subj": subj, "files": set()}
            commits.append(cur)
        elif line.strip() and cur is not None:
            cur["files"].add(line.strip())
    by_rule: dict[tuple, list] = collections.defaultdict(list)  # one rule said in several docs is one rule
    for i, r, owner, date, files in rules:
        by_rule[(owner, date)].append((i, r, files))
    out = []
    for (owner, date), said in sorted(by_rule.items()):
        said.sort(key=lambda x: (not x[1].get("path", "").endswith("LOCKED_RULES.md"), x[1].get("path") != "CLAUDE.md",
                                 len(x[1]["n"])))
        i, r, _ = said[0]
        files = sorted({f for _, _, fs_ in said for f in fs_})
        fs = set(files)
        hits = [c for c in commits if c["date"] > date and c["files"] & fs
                and owner.lower() not in c["who"].lower()]
        if len(hits) < 3:
            continue
        touched = collections.Counter(f for c in hits for f in c["files"] & fs)
        who = collections.Counter(c["who"] for c in hits)
        title = re.split(r"\s*\(LOCKED|\s*\(\w+, 20\d\d|:\s", re.sub(r"[*`>]", "", r["n"]).strip())[0].strip(" .")[:80]
        sec = next((d for d in X.view("docs") if d.startswith(f"s:{r.get('path', '')}#") and
                    fa.slug(title)[:30] in d), None)
        out.append(finding("locked", f"{i}", f"Since “{title}” was locked ({owner}, {date}), {len(hits)} commits by "
                           f"{_join([w.split()[0] for w, _ in who.most_common(3)])} changed the files it governs "
                           f"({', '.join(f.rsplit('/', 1)[-1] for f, _ in touched.most_common(3))})",
                           [i, sec or f"f:{r.get('path', '')}", f"P:{owner}"] + [x for x, _, _ in said[1:4]]
                           + [f"f:{f}" for f, _ in touched.most_common(6)],
                           f"{owner} reads the {min(len(hits), 8)} newest of these commits against the rule (newest: "
                           f"{hits[0]['sha']} “{hits[0]['subj'][:60]}”); revert or fix any that break it, or add a "
                           "dated note to the rule if it has moved on.", 2 if len(hits) >= 10 else 1, "locked",
                           size=len(hits),
                           facts=[["Owner", owner], ["Locked on", date], ["Commits since", str(len(hits))],
                                  ["Said in", ", ".join(x[1].get("path", "") for x in said[:6])],
                                  ["Files it governs", ", ".join(files[:10]) + (" …" if len(files) > 10 else "")],
                                  ["Newest commits", "; ".join(f"{c['sha']} {c['date']} {c['who'].split()[0]}: "
                                                               f"{c['subj'][:70]}" for c in hits[:8])]]))
    out.sort(key=lambda f: -f["size"])
    return out[:12]


SKILL_REF = re.compile(r"(?:(?<=[\s`(\"'])|^)/([a-z][a-z0-9]*(?:-[a-z0-9]+)*)(?=[\s`),.;:\"']|$)", re.M)


def det_skills(X: X) -> list:
    """Skills that name files, C# types or other skills that are gone: every session that loads one starts wrong."""
    root = X.repo / ".claude/skills"
    if not root.is_dir():
        return []
    names = {p.name for p in root.iterdir() if (p / "SKILL.md").exists()}
    old: dict[str, tuple] = {}  # a skill that was deleted or renamed: name -> (new name or None, commit, date)
    sha = date = ""
    for line in X.git("log", "-M", "--diff-filter=DR", "--name-status", "--format=@%h %ad", "--date=short", "--",
                      ".claude/skills").splitlines():
        if line.startswith("@"):
            sha, date = line[1:].split(" ", 1)
            continue
        parts = line.split("\t")
        if len(parts) >= 2 and parts[1].endswith("/SKILL.md"):
            o = parts[1].split("/")[-2]
            n = parts[2].split("/")[-2] if parts[0].startswith("R") and len(parts) > 2 else None
            if o not in names and o not in old:
                old[o] = (n if n in names else None, sha, date)
    out, never = [], collections.defaultdict(set)
    for name in sorted(names):
        text = ""
        for md in sorted((root / name).rglob("*.md")):
            if any(h in md.name for h in HISTORICAL):  # a skill's LEARNINGS.md is a dated log, like a doc's
                continue
            text += md.read_text(encoding="utf-8", errors="ignore") + "\n"
        st = stale_in(X, living(text))
        body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)  # trigger phrases keep old names on purpose
        refs = sorted({m for m in SKILL_REF.findall(body) if m not in names})
        gone_sk = [(m, old[m]) for m in refs if m in old]
        for m in refs:
            if m not in old and "-" in m:
                never[m].add(name)
        k = _stale_count(st) + len(gone_sk)
        if not k:
            continue
        bits = [m.rsplit("/", 1)[-1] for m, _ in st["dead"] + st["moved"]] + [t for t, _ in st["types"]] + \
               ["/" + m for m, _ in gone_sk] + st["members"]
        steps = [f"`/{m}` is now `/{g[0]}`" for m, g in gone_sk if g[0]] + \
                [f"`{m.rsplit('/', 1)[-1]}` is now `{c}`" for m, c in st["moved"][:3]] + \
                [f"`{t}` is now `{g[0]}`" for t, g in st["types"] if g[0]]
        gone_n = len(st["dead"]) + sum(1 for _, g in gone_sk if not g[0]) + sum(1 for _, g in st["types"] if not g[0])
        gone_names = [m.rsplit("/", 1)[-1] for m, _ in st["dead"]] + ["/" + m for m, g in gone_sk if not g[0]] + \
                     [t for t, g in st["types"] if not g[0]]
        do = f"Edit .claude/skills/{name}/SKILL.md: " + "; ".join(steps[:4] + ([("cut or replace the one that was deleted" if gone_n == 1 else
                                                                   f"cut or replace the {gone_n} that were deleted")
                                                                  + f" ({', '.join(gone_names[:3])}{', …' if gone_n > 3 else ''})"
                                                                  + "; a line that says it was retired on purpose can stay"]
                                                                 if gone_n else [])) + "."
        use = (X.rec(f"skill:{name}").get("m") or {}).get("PRs in 90 days", 0)  # the tools view's usage snapshot
        sev = 3 if k >= 6 else 2 if k >= 2 else 1
        if use >= 15:  # a skill sessions load every week: its dead ends cost the most
            sev = min(3, sev + 1)
        out.append(finding("skills", name, f"The /{name} skill names {k} thing{'s' if k > 1 else ''} that no longer "
                           f"exist{'s' if k == 1 else ''} ({', '.join(bits[:3])}" + (", …)" if k > 3 else ")")
                           + (f", and {use} pull requests in 90 days used it" if use >= 15 else ""),
                           [f"skill:{name}"], do, sev, "skills", size=k,
                           tags=(["stale-skill-ref"] if gone_sk else []) + (["stale-file"] if st["dead"] else [])
                           + (["moved-file"] if st["moved"] else []) + (["stale-type"] if st["types"] else [])
                           + (["stale-member"] if st["members"] else []),
                           facts=[["Used in", f"{use} pull requests in 90 days"],
                                  ["Files gone", ", ".join(m for m, _ in st["dead"][:8]) or "—"],
                                  ["Moved", ", ".join(f"{m} → {c}" for m, c in st["moved"][:6]) or "—"],
                                  ["Skills gone", ", ".join(f"/{m}" + (f" → /{g[0]}" if g[0] else f" (deleted {g[2]})")
                                                            for m, g in gone_sk) or "—"],
                                  ["C# types gone", "; ".join(_type_note(t, g) for t, g in st["types"][:6]) or "—"]]))
    for m, who in sorted(never.items(), key=lambda kv: -len(kv[1])):
        if len(who) >= 3:
            out.append(finding("skills", f"missing-{m}", f"{len(who)} skills send sessions to `/{m}`, and no such skill "
                               "has ever existed", [f"skill:{w}" for w in sorted(who)],
                               f"Write the /{m} skill (/skill-creator) or change the {len(who)} skills to name what "
                               "does that job today.", 2, "skills", size=len(who),
                               facts=[["Named in", ", ".join("/" + w for w in sorted(who))]]))
    return out


def det_forgotten(X: X) -> list:
    """Proposals and ideas that nothing links to: no task, decision, experiment or commit."""
    out = []
    for i, r in sorted(X.view("ideas").items()):
        if r.get("k") not in ("proposal", "idea") or r.get("st") in ("retired",):
            continue
        rels = r.get("r") or {}
        alive = {k for k, v in rels.items() if v and k not in ("sparkedFrom", "touches", "near", "insights", "same")}
        if alive:
            continue
        touches = list(dict.fromkeys(rels.get("touches", []) + rels.get("sparkedFrom", [])))
        if r.get("k") == "idea" and i.startswith("I:loop/"):
            continue  # a loop's own proposed change lives on the loop card; the loops view shows it
        became = [t for t in X.view("loops") if i in X.rel(t, "sparked") and X.rec(t).get("src") == "proposal"
                  and X.rec(t).get("st") == "built"]
        if became:
            out.append(finding("forgotten", f"{i.split(':', 1)[1]}-built", f"Proposal “{r['n']}” is built (loop "
                               f"“{X.name(became[0])}” is marked built) but is still listed as proposed",
                               [i] + became, "Enact it on its card (the loop is built, so the proposal is done) and "
                               "move its loop off the Proposed layer (model/proposals.yaml).", 1, "forgotten"))
            continue
        out.append(finding("forgotten", i.split(":", 1)[1], f"{'Proposal' if r.get('k') == 'proposal' else 'Idea'} “{r['n']}” has no task, decision, experiment "
                           "or commit linked to it", [i] + touches,
                           "Open its card and decide: Plan it (it gets a task on the next steward run) or Drop it; "
                           "without the Plan role, press Ask to plan. Either way it stops waiting silently.",
                           2 if r.get("k") == "proposal" else 1, "forgotten",
                           d=(r.get("d") or "")[:300]))
    return out


def det_homeless(X: X) -> list:
    """Figma, FigJam and Notion design work from the last year that links to no loop, vessel or game card."""
    out = []
    canon_pre = ("L:", "V:", "G:", "GM:", "A:", "flow:", "concept:", "lore:")
    latest = max((str((r.get("t") or ["", ""])[1])[:10] for v in ("figma", "notion")
                  for r in X.view(v).values() if r.get("t")), default="")
    if not latest:
        return out
    y, m = int(latest[:4]), int(latest[5:7])
    cutoff = f"{y - 1:04d}-{m:02d}"
    items = []
    for vid, kinds in (("figma", ("design", "figjam")), ("notion", ("design", "lore"))):
        for i, r in sorted(X.view(vid).items()):
            if r.get("k") not in kinds:
                continue
            end = str((r.get("t") or ["", ""])[1])[:10]
            if not end or end < cutoff:
                continue
            links = [t for n in ("same", "about", "docs", "in") for t in X.rel(i, n) if t.startswith(canon_pre)]
            if links:
                continue
            if re.search(r"\btemplate\b|\(\d\)$", r.get("n", ""), re.I):
                continue  # a template or a duplicated page is not design work
            where = next((f[1] for f in r.get("f", []) if f[0] == "Where"), "") if vid == "notion" else ""
            items.append((vid, i, r, end, " / ".join(where.split(" / ")[:2]) if where and where != "top level" else ""))
    groups = collections.defaultdict(list)
    for it in items:
        groups[(it[0], it[4])].append(it)
    tumult = "tumult" in X.views
    for (vid, where), its in sorted(groups.items()):
        if where and len(its) >= 3:
            names = [r["n"] for _, _, r, _, _ in its]
            tum = tumult and "tumult" in (where + " ".join(names)).lower()
            out.append(finding("homeless", f"{vid}-{where}", f"{len(its)} Notion pages under “{where}” (last edited "
                               f"{max(e for _, _, _, e, _ in its)}) link to no loop, vessel, game card or flow "
                               f"(“{names[0][:40]}”, “{names[1][:40]}”, …)", [i for _, i, _, _, _ in its],
                               ("These are Tumult pages: link them to the Tumult view's records (`links` in "
                                "Docs/LoopAtlas/views-in/notion/pages.json) so the tabletop canon and the game's meet."
                                if tum else
                                "Read the section once and link each page to what it is about (`links` in "
                                "Docs/LoopAtlas/views-in/notion/pages.json), or mark the section superseded "
                                "(/cross-source-assimilation)."), 1, "homeless", size=len(its),
                               facts=[["Pages", "; ".join(n[:60] for n in names[:10])]]))
            continue
        for _, i, r, end, _ in its:
            src = "FigJam board" if r.get("k") == "figjam" else "Figma file" if vid == "figma" else \
                ("Notion lore page" if r.get("k") == "lore" else "Notion design page")
            out.append(finding("homeless", f"{vid}-{i}", f"{src} “{r['n'][:70]}” (last edited {end}) is linked to no "
                               "loop, vessel, game card or flow", [i],
                               ("Link it to what it is about (`links` in Docs/LoopAtlas/views-in/notion/pages.json), "
                                "or mark it superseded (/cross-source-assimilation)." if vid == "notion" else
                                "Import it as a flow chart (Tools/Build/froglet_atlas/import_figjam.py) or link it to "
                                "what it is about (/cross-source-assimilation)."), 2 if vid == "figma" else 1,
                               "homeless"))
    return out


def det_labs(X: X) -> list:
    """Labs (labs.yaml) crossed with the repo and the game: a lab page that lives only on the live artifact (its source
    branch is gone), and labs the game has moved past."""
    out = []
    labs = {i: r for i, r in X.view("labs").items() if r.get("k") in ("lab", "rig", "linked")}
    homeless = sorted(i for i, r in labs.items() if "needs a home" in (r.get("tg") or []))
    if homeless:
        mb = sum((labs[i].get("m") or {}).get("MB", 0) for i in homeless)
        out.append(finding("labs", "artifact-only", f"{len(homeless)} lab pages live only on the live atlas artifact "
                           f"({', '.join(labs[i]['n'] for i in homeless[:3])}" + (", …" if len(homeless) > 3 else "")
                           + f"; {mb:.0f} MB): the branches that made them are deleted, so one bad publish loses them",
                           homeless, "Copy each page from the artifact into Docs/LoopAtlas/labs/ and point its labs.yaml "
                           "entry at it (/labmaker); a page over the size limit goes in as its generator instead.",
                           2, "homeless", size=len(homeless),
                           facts=[["Labs", ", ".join(labs[i]["n"] for i in homeless)]]))
    behind = sorted(i for i, r in labs.items() if r.get("st") == "behind")
    if behind:
        out.append(finding("labs", "behind", f"{len(behind)} labs are behind the game "
                           f"({', '.join(labs[i]['n'] for i in behind[:3])}" + (", …)" if len(behind) > 3 else ")")
                           + ": what they show is no longer what players fly",
                           behind, "For each, rebuild it from the game's current numbers (/labmaker) or mark it retired "
                           "in Docs/LoopAtlas/labs/labs.yaml so nobody decides from it.", 1, "docs", size=len(behind),
                           facts=[["Labs", ", ".join(labs[i]["n"] for i in behind)]]))
    return out


STOP = set("the a an and of in on to for with from by is are its it this that design document doc docs page notes "
           "draft v1 v2 v3 new old plan game games system systems class concept concepts every each one".split())
SAME_IN = {"notion": "its `links` in Docs/LoopAtlas/views-in/notion/pages.json",
           "drive": "its `links` in Docs/LoopAtlas/views-in/drive/files.json",
           "planning": "the concept's `about` in Docs/LoopAtlas/flows/concepts.yaml"}


def _words(name: str) -> set:
    return {w for w in re.findall(r"[a-z]{4,}", name.lower()) if w not in STOP} | \
           {w[:-1] for w in re.findall(r"[a-z]{5,}", name.lower()) if w.endswith("s") and w[:-1] not in STOP}


def det_twins(X: X) -> list:
    """Pairs across sources the `near` scores tie tightly, that share a word of their names, and that no relation
    links. Closeness alone pairs hubs (a page about everything sits near every loop); a shared name word makes it a
    subject, so a person can check the pair in a minute."""
    out = []
    outside = ("notion", "drive", "planning")
    inside = ("loops", "fleet", "games", "lore", "canon", "systems")
    pairs = []
    for (a, b), s in X.near.items():
        ha, hb = X.home.get(a), X.home.get(b)
        if ha in outside and hb in inside and X.rec(a).get("k") in TWIN_KINDS:
            shared = _words(X.name(a)) & _words(X.name(b))
            if shared:
                pairs.append((s, a, b, sorted(shared)))
    seen = set()
    for s, a, b, shared in sorted(pairs, key=lambda p: (-p[0], p[1], p[2])):
        ra = X.rec(a).get("r") or {}
        linked = any(b in v for k, v in ra.items() if k != "near") or any(
            a in v for k, v in (X.rec(b).get("r") or {}).items() if k != "near")
        if linked or a in seen or b in seen:
            continue
        seen.update((a, b))
        out.append(finding("twins", f"{a}-{b}", f"“{X.name(a)[:60]}” ({X.home[a]}) and “{X.name(b)[:60]}” "
                           f"({X.home[b]}) both name “{shared[0]}” and share most of their neighbours, yet nothing "
                           "links them", [a, b],
                           f"Open both; if they are one subject, add `{b}` to {SAME_IN.get(X.home[a], 'its `same` links')}.",
                           1, "twins", facts=[["Closeness", f"{s:.1f}"], ["Shared words", ", ".join(shared)]]))
        if len(out) >= 12:
            break
    return out


def det_dangling(X: X) -> list:
    """Relation targets no view holds, grouped by where they come from."""
    groups = collections.defaultdict(list)
    commits: set = set()
    for vid, v in X.views.items():
        for id, r in v.records.items():
            for name, lst in (r.get("r") or {}).items():
                if name in ("near", "insights", "flags"):
                    continue
                for t in lst:
                    if X.held(t):
                        continue
                    if t.startswith(("f:", "d:")):
                        if X.exists(t[2:].rstrip("/")) or vid in ("time", "studio", "people", "team") or "*" in t:
                            continue  # history, approvals and open PRs name files that are gone; a glob is a pattern
                    elif t.startswith("pr:"):
                        continue  # a merged PR no view holds opens on GitHub (the PR cache is local-only)
                    elif t.startswith("commit:"):
                        commits.add(t[7:])
                        continue
                    elif t.startswith(("t:", "m:", "n:", "o:", "v:", "s:", "img:", "L:", "code")):
                        continue  # the code view resolves these when it is built
                    pre = t.split(":", 1)[0] + ":" if ":" in t else "(no prefix)"
                    groups[(vid, name, pre)].append((id, t))
    if commits:  # a commit no view holds opens on GitHub when it exists; a sha git does not know is a typo
        res = subprocess.run(["git", "-C", str(X.repo), "cat-file", "--batch-check"], input="\n".join(sorted(commits)),
                             capture_output=True, text=True).stdout.splitlines()
        bad = {c for c, line in zip(sorted(commits), res) if line.endswith("missing")}
        for vid, v in X.views.items():
            for id, r in v.records.items():
                for name, lst in (r.get("r") or {}).items():
                    if name not in ("near", "insights", "flags"):
                        for t in lst:
                            if t.startswith("commit:") and t[7:] in bad and not X.held(t):
                                groups[(vid, name, "commit:")].append((id, t))
    out = []
    for (vid, name, pre), lst in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        targets = list(dict.fromkeys(t for _, t in lst))
        sources = list(dict.fromkeys(i for i, _ in lst))
        why = ("files that are not in the repo any more" if pre in ("f:", "d:") else
               "commits git does not know (a short or mistyped sha)" if pre == "commit:" else
               "a group of another view (groups are never cross-linked)" if pre == "bucket:" else
               f"`{pre}` ids no view holds")
        sev = 2 if len(lst) >= 20 else 1
        out.append(finding("dangling", f"{vid}-{name}-{pre}", f"The {vid} view's “{name}” relation points {len(lst)} "
                           f"time{'s' if len(lst) > 1 else ''} at {why} (e.g. {targets[0]})",
                           [s for s in sources if not s.startswith("bucket:")][:12],
                           "Fix the id in the generator or its source (a twin, a wrong prefix, a renamed thing), or "
                           "give the missing thing a record.", sev, "dangling", size=len(lst),
                           facts=[["Targets", ", ".join(targets[:10]) + (" …" if len(targets) > 10 else "")],
                                  ["Distinct targets", str(len(targets))]]))
    return out


# Lessons: a kind of finding seen in many places is one missing rule. (test, min count, name, skill to amend, the rule to
# add to it, the check that would catch the next one)
LESSONS = [
    (lambda f: f["det"] in ("docs", "skills") and {"stale-type", "stale-member"} & set(f["tags"]), 5,
     "C# renames and deletions leave docs and skills behind", "refactor",
     "After renaming or deleting a C# type or public member, `git grep -w <OldName> -- Docs .claude CLAUDE.md` and "
     "fix every hit in the same PR (a rename is not done while a doc still teaches the old name).",
     "`python3 Tools/Build/froglet_atlas insights --fresh --group docs` in .claude/skills/ship/gates.sh, failing on a "
     "type this branch deleted that a doc still names."),
    (lambda f: f["det"] in ("docs", "skills") and {"stale-file", "moved-file"} & set(f["tags"]), 5,
     "Files move and the docs that point at them do not", "ship",
     "When a PR moves or deletes a file, grep its basename across Docs/, .claude/ and CLAUDE.md and update the "
     "paths before merging.", "A gate in .claude/skills/ship/gates.sh: every path the branch deleted or renamed is "
     "absent from Docs/ and .claude/ (git diff --name-status origin/bleeding-edge... -M)."),
    (lambda f: f["det"] == "skills", 5, "Skills rot faster than the code they teach", "froglet-skills",
     "List each skill's dead references (`froglet_atlas insights --group skills`) when showing the skills, and fix a "
     "skill's dead references whenever it is edited.", "The daily steward run prints `insights --group skills` and "
     "opens one small PR per skill."),
    (lambda f: f["det"] == "blind", 5, "Loops ship without a way to measure them", "loop-atlas",
     "A loop is not marked built until its `measure` names the event that counts one pass and that event is in "
     "Docs/Analytics/EVENT_SCHEMA.json or Docs/LoopAtlas/instrumentation.yaml.",
     "`loop_atlas.py --check` warns on a built loop with no `measure` and no instrumentation.yaml event."),
    (lambda f: f["det"] == "untested" and f["id"].startswith("insight:untested/vessel-"), 3,
     "Vessels join the fleet with no test", "vessel",
     "A new vessel lands with a QA block in Docs/QA/QA_BACKLOG.md and an AI parity run (/vessel-ai) before it is "
     "seated on a game card.", "A vessel registry check: every vessel on a listed card has a QA item or an AI "
     "experiment (the tests view's testedBy)."),
    (lambda f: f["det"] == "forgotten", 8, "Proposals and ideas wait with no decision", "loop-atlas",
     "The steward run gives every proposal and idea older than 30 days with no task a keep, park or drop decision "
     "row, so nothing waits silently.", "`froglet_atlas insights --group forgotten` in the steward's daily report."),
    (lambda f: f["det"] in ("canon", "uneven") and "grammar" in f["id"] + " ".join(f["nodes"]), 3,
     "Element slots keep drifting from the element grammar", "elemental-loop",
     "Before an ability's element scaling is changed, read the canon's element grammar cells for that vessel "
     "(atlas Canon view) and keep each element doing its one thing.",
     "`python3 Tools/Build/froglet_atlas canon --strict` in .claude/skills/ship/gates.sh for branches that touch "
     "Docs/FleetCodex/abilities.json."),
    (lambda f: f["det"] == "homeless", 5, "Design work outside the repo never meets the canon", "froglet-atlas",
     "A Notion or Figma design source that the atlas reads gets its `links` (what it is about) the week it is "
     "written; the assimilation pass links or retires the rest.", "`froglet_atlas insights --group homeless` in "
     "the weekly steward run."),
    (lambda f: f["det"] == "locked", 3, "LOCKED rules are not watched after they are set", "approve",
     "Changes to the files a LOCKED rule names reach that rule's owner on their approval queue, with the rule.",
     "`froglet_atlas insights --group locked` feeds /approve's queue for each owner."),
]


def det_lessons(found: list) -> list:
    """The same kind of finding in many places: the skill rule and the check that would stop the next one."""
    out = []
    for test, least, name, skill, rule, check in LESSONS:
        hits = [f for f in found if f["group"] != "lessons" and test(f)]
        if len(hits) < least:
            continue
        hits.sort(key=lambda f: -score(f))
        kinds = _join([GROUP_NAME[g][0].lower() + GROUP_NAME[g][1:]
                       for g in dict.fromkeys(f["group"] for f in hits)])
        out.append(finding("lessons", fa.slug(name), f"{name}: {len(hits)} findings ({kinds}) share one cause, and "
                           f"one rule in /{skill} would stop the next ones", [f"skill:{skill}"] + [f["id"] for f in hits[:20]],
                           f"Add this rule to .claude/skills/{skill}/SKILL.md: “{rule}”", 3 if len(hits) >= 15 else 2,
                           "lessons", size=len(hits), tags=["lesson"],
                           facts=[["Skill to amend", f"/{skill}"], ["Rule to add", rule], ["Check to add", check],
                                  ["Strongest examples", "; ".join(f["n"][:90] for f in hits[:4])]]))
    return out


TWIN_KINDS = {"design", "lore", "engineering", "concept", "doc", "slides"}  # not hubs (whole files, build tables)

DETECTORS = [det_untested, det_blind, det_canon, det_uneven, det_designed, det_docs, det_locked, det_skills,
             det_labs, det_forgotten, det_homeless, det_twins, det_dangling]


# ---------------------------------------------------------------------------------------------------------------
# the view
def detect(views: list, xref: dict, near_scores: dict | None = None) -> list:
    x = X(views, xref, near_scores)
    found, seen = [], set()
    for det in DETECTORS + [lambda _x: det_lessons(found)]:
        for f in det(x):
            if f["id"] in seen:
                continue
            seen.add(f["id"])
            f["nodes"] = [n for n in f["nodes"] if x.held(n) or n.startswith(("f:", "d:", "insight:"))]
            found.append(f)
    _open_prs(x, found)
    return sorted(found, key=lambda f: (-score(f), f["id"]))


def _open_prs(X: X, found: list) -> None:
    """An open pull request (the studio view) that already changes a file a finding is about: say so on the finding,
    so nobody starts the same fix twice."""
    by_file = collections.defaultdict(list)
    for i, r in X.view("studio").items():
        if i.startswith("pr:") and r.get("st") not in ("merged", "closed"):
            for c in X.rel(i, "code"):
                if c.startswith("f:"):
                    by_file[c[2:]].append(i)
    if not by_file:
        return
    for f in found:
        files = []
        for n in f["nodes"]:
            path = n[2:] if n.startswith("f:") else f".claude/skills/{n[6:]}/SKILL.md" if n.startswith("skill:") \
                else X.rec(n).get("path") or ""
            if path in by_file:
                files.append(path)
        prs = list(dict.fromkeys(p for x in files for p in by_file[x]))
        if prs:
            first = X.rec(prs[0]).get("n", prs[0])
            f["facts"].append(["Open pull requests on it", "; ".join(X.rec(p).get("n", p)[:90] for p in prs[:4])])
            f["do"] = (f"Check {first.split(' ', 1)[0]} first: it already changes {files[0].rsplit('/', 1)[-1]}. "
                       + f["do"])
            f["nodes"] += prs[:4]
            f["tags"].append("open-pr")


def build_view(found: list) -> fa.View:
    v = fa.View("insights", "Insights", "insights", order=11,
                blurb="Findings no single source could give: every view crossed with every other, grouped by the "
                      "action each asks for, strongest first.",
                kinds={"insight": {"label": "Insight", "color": "#f2b84b"},
                       "group": {"label": "Kind of action", "color": "#7f8fa6"}},
                status={"high": "#e8452c", "medium": "#f7c948", "low": "#9aa5b1"},
                rels={"flags": "About", "insights": "Insights"}, lens="insight-severity",
                src=["Tools/Build/froglet_atlas/insights.py", "every other view"])
    root = v.records["insights"]
    root["form"] = "rows"  # the groups in the order of GROUPS: what players meet first, then the studio's own upkeep
    root["d"] = ("What the atlas learns by crossing its sources: things promised to players but untested, played but "
                 "not measured, designed but never built, docs that point at files that are gone. Each finding is one "
                 "sentence, the nodes it is about, and what to do. Run `python3 Tools/Build/froglet_atlas insights` "
                 "for the top of the list.")
    by_group = collections.defaultdict(list)
    for f in found:
        by_group[f["group"]].append(f)
    root["f"] = [[GROUP_NAME[g], str(len(by_group[g]))] for g, _, _ in GROUPS if by_group.get(g)]
    for g, name, what in GROUPS:
        fs = by_group.get(g)
        if not fs:
            continue
        hi = sum(1 for f in fs if f["sev"] == 3)
        fs = sorted(fs, key=lambda f: -f["sev"])  # strongest first, and the group keeps that order (form rows)
        worst_sev = max(f["sev"] for f in fs)
        gid = v.bucket("insights", g, SHORT.get(g, name), "group", d=f"{name}. {what}",
                       hl=f"{len(fs)} finding{'s' if len(fs) > 1 else ''}" + (f", {hi} high" if hi else ""),
                       st=SEV_WORD[worst_sev], form="rows",
                       f=[["Findings", str(len(fs))], ["High", str(hi)]],
                       m={"findings": len(fs), "high": hi})
        parents = {f["id"]: gid for f in fs}
        if len(fs) > 30:  # split a crowded group by severity, so the strongest are one zoom away
            for s in (3, 2, 1):
                sub = [f for f in fs if f["sev"] == s]
                if sub:
                    sid = v.bucket(gid, f"{g}/{SEV_WORD[s]}", f"{SEV_WORD[s].capitalize()} · {len(sub)}", "group",
                                   d=f"{name}: the {SEV_WORD[s]}-severity findings, strongest first.")
                    for f in sub:
                        parents[f["id"]] = sid
        for f in fs:
            facts = [["Do this", f["do"]], ["Severity", SEV_WORD[f["sev"]]], ["Kind", name],
                     ["Detector", f["det"]], ["Nodes", str(len(f["nodes"]))]] + f["facts"] + [["Area", AREA.get(g, "tooling")]]
            v.add(f["id"], "insight", f["n"], parents[f["id"]], d=f["d"] or None,
                  f=facts, st=SEV_WORD[f["sev"]], m={"severity": f["sev"], "size": f["size"]},
                  tg=["insight", f["det"], g, SEV_WORD[f["sev"]]] + f["tags"],
                  w=1 + f["sev"], r={"flags": f["nodes"]} if f["nodes"] else None,
                  src="Tools/Build/froglet_atlas/insights.py#" + f["det"])
    count, worst = collections.Counter(), {}
    for f in found:
        if len(f["nodes"]) > 20:  # a roll-up (every card, every vessel) would light everything; its card still lists it
            worst[f["id"]] = f["sev"]
            continue
        for n in f["nodes"]:
            count[n] += 1
            worst[n] = max(worst.get(n, 0), f["sev"])
        worst[f["id"]] = f["sev"]
    v.lens_add("insights", "Open insights", dict(sorted(count.items())), unit="findings",
               src="Tools/Build/froglet_atlas/insights.py: findings that name the node")
    v.lens_add("insight-severity", "Insight severity", dict(sorted(worst.items())), rollup="max",
               src="Tools/Build/froglet_atlas/insights.py: the worst finding that names the node (3 high, 1 low)")
    return v


def apply(views: list, xref: dict, near_scores: dict | None = None) -> fa.View:
    """Detect, add the Insights view to `views`, write the `insights` relation back onto every flagged record (in the
    view that holds it), and register the new ids in `xref`. Returns the view."""
    views[:] = [v for v in views if v.id != "insights"]
    found = detect(views, xref, near_scores)
    v = build_view(found)
    holders = {}
    for vw in views:
        if vw.external:
            continue
        for id in vw.records:
            if not id.startswith("bucket:"):
                holders.setdefault(id, []).append(vw)
        for id, r in vw.records.items():
            for x in r.get("x", []):
                holders.setdefault(x, []).append(vw) if x not in vw.records else None
    for f in found:
        for n in f["nodes"]:
            for vw in holders.get(n, []):
                tid = n if n in vw.records else next((i for i, r in vw.records.items() if n in r.get("x", [])), None)
                if tid is None:
                    continue
                lst = vw.records[tid].setdefault("r", {}).setdefault("insights", [])
                if f["id"] not in lst:
                    lst.append(f["id"])
    for id in v.records:
        if not id.startswith("bucket:"):
            xref.setdefault(id, []).append("insights")
    views.append(v)
    views.sort(key=lambda vw: (vw.order, vw.id))
    return v


# ---------------------------------------------------------------------------------------------------------------
# the CLI: the top findings, for the daily steward
def run(fresh: bool = False, top: int = 25, group: str | None = None, as_json: bool = False,
        out: Path | None = None) -> int:
    recs_p = (out or fa.OUT) / "insights" / "records.json"
    found = None
    if recs_p.exists() and not fresh:
        R = json.loads(recs_p.read_text())
        found = []
        for id, r in R.items():
            if r.get("k") != "insight":
                continue
            facts = {f[0]: f[1] for f in r.get("f", []) if len(f) > 1}
            g = next((k for k, n, _ in GROUPS if n == facts.get("Kind")), "")
            found.append({"id": id, "n": r["n"], "do": facts.get("Do this", ""), "sev": r.get("m", {}).get("severity", 1),
                          "size": r.get("m", {}).get("size", 1), "group": g, "nodes": (r.get("r") or {}).get("flags", [])})
        src = f"{recs_p} (the last build; --fresh to recompute)"
    if found is None:
        from froglet_atlas.__main__ import run as run_views, link_views  # noqa: PLC0415
        skip = {"time", "people", "code"}
        names = {p.stem for p in (Path(__file__).parent / "views").glob("*.py") if not p.name.startswith("_")} - skip
        print("building views (all but time, people and code) ...", file=sys.stderr)
        views = run_views(names, keep_going=True)
        xref, _ = link_views(views)
        found = detect(views, xref)
        src = "a fresh build of every view but time, people and code"
    found.sort(key=lambda f: (-score(f), f["id"]))
    if group:
        found = [f for f in found if f["group"] == group or GROUP_NAME.get(f["group"], "").lower().startswith(group.lower())]
    if as_json:
        print(json.dumps(found[:top] if top else found, indent=1, ensure_ascii=False))
        return 0
    counts = collections.Counter(f["group"] for f in found)
    print(f"Insights: {len(found)} findings from {src}")
    for g, name, _ in GROUPS:
        if counts.get(g):
            hi = sum(1 for f in found if f["group"] == g and f["sev"] == 3)
            print(f"  {counts[g]:>4}  {name}" + (f"  ({hi} high)" if hi else ""))
    print()
    for k, f in enumerate(found[:top] if top else found, 1):
        print(f"{k:>3}. [{SEV_WORD[f['sev']]}] {f['n']}")
        print(f"       do: {f['do']}")
        print(f"       open: {f['id']}" + (f"  ({len(f['nodes'])} nodes: {', '.join(f['nodes'][:3])}"
                                            + (" …" if len(f['nodes']) > 3 else "") + ")" if f["nodes"] else ""))
    return 0
