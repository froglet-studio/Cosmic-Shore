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
     "Docs and LOCKED rules that name files which are no longer in the repo; a reader following them hits a dead end."),
    ("forgotten", "Ideas everyone forgot",
     "Proposals and ideas that nothing links to: no task, no decision, no experiment, no commit."),
    ("homeless", "Work outside the repo with no home in the canon",
     "Recent Figma, FigJam and Notion design work that is linked to no loop, vessel or game card."),
    ("twins", "Probably the same thing, never linked",
     "Records in two sources that share so many neighbours they are almost certainly about the same thing."),
    ("dangling", "Dangling links",
     "Relations that point at an id no view holds: a typo, a renamed thing, or a source the atlas does not read yet."),
]
GROUP_NAME = {g: n for g, n, _ in GROUPS}
SEV_WORD = {3: "high", 2: "medium", 1: "low"}

# Folders whose docs are dated records (reports, prompts, night logs), not instructions: a dead path there matters less.
HISTORICAL = ("Docs/Reports/", "Docs/prompts/", "/night/", "Docs/BranchArchive/", "LEARNINGS.md", "_DONE.md",
              "Docs/Handoffs/", "Docs/Archive/", "Docs/archive/", "/archive/", "HISTORY", "CHANGELOG", "SYNC_LOG",
              "_LOG", "AUDIT")
PATH_RE = re.compile(r"(?<![\w/.-])((?:Assets|Tools|Docs|Port|ProjectSettings)/[\w./ -]*?"
                     r"\.(?:cs|md|asset|prefab|unity|shader|shadergraph|mat|py|json|yaml|uxml|uss|asmdef))(?![\w./-])")
PLACEHOLDER = re.compile(r"(\.\.\.|…|<|>|\{|\}|\*|/[XxYy]\.|/Foo|/Bar|/Name\.|/MyNew|/New[A-Z]\w*\.|/Your|/Example)")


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
                           unsigned, "Fly the I1 scene of each card in Amoebius and record a sign-off "
                                     "(Docs/QA/scene_signoffs.jsonl); start with the cards that have open tasks.",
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
        if r.get("k") == "qa" and r.get("st") in ("fail", "retest", "blocked"):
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
    out = []
    for i, r in sorted(X.view("loops").items()):
        if r.get("k") not in ("loop", "verb", "combo") or r.get("ly") in ("x", "plan", "prop"):
            continue
        if r.get("st") not in ("built", "part"):
            continue
        if X.rel(i, "measuredBy"):
            continue
        v, lv = visits.get(i, 0), later.get(i, 0)
        if not v and not lv and r.get("k") != "loop":
            continue
        personas = sorted({s.split("/")[0] for s in X.rel(i, "visitedBy")})
        sev = 3 if v >= 25 else 2 if v >= 8 or lv >= 40 else 1
        built = "built" if r.get("st") == "built" else "partly built"
        n = (f"Today's player journeys pass through “{r['n']}” {v} times, and no analytics event counts it" if v else
             f"“{r['n']}” is {built} and the Proposed journeys pass through it {lv} times, yet no event counts it"
             if lv else f"“{r['n']}” is {built}, and no analytics event counts it")
        if churn.get(i):
            n += f" ({churn[i]} journey{'s' if churn[i] > 1 else ''} churn{'' if churn[i] > 1 else 's'} there)"
            sev = max(sev, 2)
        out.append(finding("blind", i, n, [i] + personas, "Name the event that counts one pass of this loop in its "
                           "`measure` (model/loops) and add it to Docs/Analytics/instrumentation.yaml.", sev, "blind",
                           size=max(v, lv // 3, 1), facts=[["Journey steps today", str(v)],
                                                         ["Journey steps, Proposed layer", str(lv)],
                                                         ["Journeys that churn here today", str(churn.get(i, 0))]]))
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
        out.append(finding("canon", i.split(":", 1)[1], r["n"], nodes,
                           f"Settle it against {X.name(law[0]) if law else 'the canon'}: change the game, or change "
                           "the law with a dated decision (/canon-check).", sev, "canon",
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
            "Notion pages": any(t.startswith("notion:") for t in rels("same")),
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
            "Notion pages": any(t.startswith("notion:") for t in X.rel(i, "same")),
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
        out.append(finding(det, i, f"{X.name(i)} lacks {_join(miss)}, which most of the {where} has",
                           [i], f"Fill the gaps in that order; the {what} has {_join(has) or 'none of them'}.",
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
        word = "absent from" if r["st"] == "absent" else "only partly in"
        sev = (3 if shapes >= 10 else 2) if r["st"] == "absent" else (2 if shapes >= 15 else 1)
        out.append(finding("designed", i.split(":", 1)[1],
                           f"“{r['n']}” is drawn on {shapes} flow-chart shape{'s' if shapes != 1 else ''} and is {word} the game"
                           + ("" if work else "; no open task is about it"),
                           [i] + about, "Decide: plan it (a task and a loop change) or drop it from the charts.",
                           sev if not work else max(1, sev - 1), "designed", size=shapes,
                           facts=[["The game today", next((f[1] for f in r.get("f", []) if f[0] == "The game today"), "—")]]))
    for i, r in sorted(X.view("loops").items()):
        if r.get("k") == "loop" and r.get("ly") == "plan":
            if not X.rel(i, "work"):
                out.append(finding("designed", f"plan-{i}", f"The loop “{r['n']}” is on the Planned layer and no task "
                                   "works on it", [i], "Add a task for its first step, or move it back to Proposed.",
                                   2, "designed"))
    return out


def det_docs(X: X) -> list:
    """Docs and LOCKED rules that name repo files which no longer exist."""
    out = []
    docs = [i for i, r in X.view("docs").items() if r.get("k") == "md" and i.startswith("f:")]
    by_folder = collections.defaultdict(list)
    for i in sorted(docs):
        path = i[2:]
        try:
            text = (X.repo / path).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        dead, moved = [], []
        for m in sorted(set(PATH_RE.findall(text))):
            if PLACEHOLDER.search(m) or X.exists(m):
                continue
            top = m.split("/", 1)[0]  # Port/ mirrors Assets/ in C#: a twin there is not where the file moved
            cand = [c for c in X.by_base.get(m.rsplit("/", 1)[-1], []) if c.split("/", 1)[0] == top]
            (moved if len(cand) == 1 else dead).append((m, cand[0] if len(cand) == 1 else None))
        if not dead and not moved:
            continue
        hist = any(h in path for h in HISTORICAL)
        k = len(dead) + len(moved)
        core = path.startswith(("Docs/claude/", "CLAUDE.md", ".claude/skills/")) or path.endswith("SKILL.md")
        sev = 1 if hist else (3 if k >= 5 or (core and k >= 2) else 2 if k >= 2 or core else 1)
        ex = [m for m, _ in (dead + moved)[:3]]
        n = f"{path} names {k} file{'s' if k > 1 else ''} no longer in the repo ({', '.join(e.rsplit('/', 1)[-1] for e in ex)}" \
            + (", …)" if k > 3 else ")")
        do = ("Update the paths" + (f"; {len(moved)} moved (e.g. now `{moved[0][1]}`)" if moved else "")
              + ("; remove or mark as history the ones that were deleted" if dead else "") + ".")
        f = finding("docs", path, n, [i], do, sev, "docs", size=k,
                    facts=[["Gone", ", ".join(m for m, _ in dead[:8]) or "—"],
                           ["Moved", ", ".join(f"{m} → {c}" for m, c in moved[:6]) or "—"],
                           ["A dated record", "yes (lower priority)" if hist else "no"]])
        by_folder[path.rsplit("/", 1)[0] if "/" in path else "(top level)"].append(f)
    for fs in by_folder.values():
        out += fs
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
                               [i] + became, "Close the proposal with a dated decision and move its loop off the "
                               "Proposed layer (model/proposals.yaml).", 1, "forgotten"))
            continue
        out.append(finding("forgotten", i.split(":", 1)[1], f"{'Proposal' if r.get('k') == 'proposal' else 'Idea'} “{r['n']}” has no task, decision, experiment "
                           "or commit linked to it", [i] + touches,
                           "Give it a task or a dated decision (keep, park, drop) so it stops waiting silently.",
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
            src = "FigJam board" if r.get("k") == "figjam" else "Figma file" if vid == "figma" else \
                ("Notion lore page" if r.get("k") == "lore" else "Notion design page")
            out.append(finding("homeless", f"{vid}-{i}", f"{src} “{r['n'][:70]}” (last edited {end}) is linked to no "
                               "loop, vessel, game card or flow", [i],
                               "Link it (`same`) to what it is about, import it as a flow chart, or mark it "
                               "superseded (/cross-source-assimilation).", 2 if vid == "figma" else 1, "homeless"))
    return out


def det_twins(X: X) -> list:
    """Pairs across sources the `near` scores tie tightly that no relation links."""
    out = []
    outside = ("notion", "drive", "planning")
    inside = ("loops", "fleet", "games", "lore", "canon", "systems")
    pairs = []
    for (a, b), s in X.near.items():
        ha, hb = X.home.get(a), X.home.get(b)
        if ha in outside and hb in inside and X.rec(a).get("k") in TWIN_KINDS:
            pairs.append((s, a, b))
    seen = set()
    for s, a, b in sorted(pairs, key=lambda p: (-p[0], p[1], p[2])):
        ra = X.rec(a).get("r") or {}
        linked = any(b in v for k, v in ra.items() if k != "near") or any(
            a in v for k, v in (X.rec(b).get("r") or {}).items() if k != "near")
        if linked or a in seen:
            continue
        seen.add(a)
        out.append(finding("twins", f"{a}-{b}", f"“{X.name(a)[:60]}” ({X.home[a]}) and “{X.name(b)[:60]}” "
                           f"({X.home[b]}) share most of their neighbours but are not linked", [a, b],
                           f"If they are about the same thing, add `same` between them in the {X.home[a]} source.",
                           2 if s >= 3 else 1, "twins", facts=[["Closeness", f"{s:.1f}"]]))
        if len(out) >= 25:
            break
    return out


def det_dangling(X: X) -> list:
    """Relation targets no view holds, grouped by where they come from."""
    groups = collections.defaultdict(list)
    for vid, v in X.views.items():
        for id, r in v.records.items():
            for name, lst in (r.get("r") or {}).items():
                if name in ("near", "insights", "flags"):
                    continue
                for t in lst:
                    if X.held(t):
                        continue
                    if t.startswith(("f:", "d:")):
                        if X.exists(t[2:].rstrip("/")) or vid in ("time", "studio", "people"):
                            continue  # history and open PRs name files that are gone or not merged yet
                    elif t.startswith(("t:", "m:", "n:", "o:", "v:", "s:", "img:", "L:", "code")):
                        continue  # the code view resolves these when it is built
                    pre = t.split(":", 1)[0] + ":" if ":" in t else "(no prefix)"
                    groups[(vid, name, pre)].append((id, t))
    out = []
    for (vid, name, pre), lst in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        targets = list(dict.fromkeys(t for _, t in lst))
        sources = list(dict.fromkeys(i for i, _ in lst))
        why = ("files that are not in the repo any more" if pre in ("f:", "d:") else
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


TWIN_KINDS = {"design", "lore", "engineering", "concept", "doc", "slides"}  # not hubs (whole files, build tables)

DETECTORS = [det_untested, det_blind, det_canon, det_uneven, det_designed, det_docs, det_forgotten, det_homeless,
             det_twins, det_dangling]


# ---------------------------------------------------------------------------------------------------------------
# the view
def detect(views: list, xref: dict, near_scores: dict | None = None) -> list:
    x = X(views, xref, near_scores)
    found, seen = [], set()
    for det in DETECTORS:
        for f in det(x):
            if f["id"] in seen:
                continue
            seen.add(f["id"])
            f["nodes"] = [n for n in f["nodes"] if x.held(n) or n.startswith(("f:", "d:"))]
            found.append(f)
    return sorted(found, key=lambda f: (-score(f), f["id"]))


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
        gid = v.bucket("insights", g, f"{name} ({len(fs)})", "group", d=what,
                       f=[["Findings", str(len(fs))], ["High", str(hi)]],
                       m={"findings": len(fs), "high": hi})
        parents = {f["id"]: gid for f in fs}
        if len(fs) > 30:  # split a crowded group by severity, so the strongest are one zoom away
            for s in (3, 2, 1):
                sub = [f for f in fs if f["sev"] == s]
                if sub:
                    sid = v.bucket(gid, f"{g}/{SEV_WORD[s]}", f"{SEV_WORD[s].capitalize()} ({len(sub)})", "group",
                                   d=f"{name}: the {SEV_WORD[s]}-severity findings, strongest first.")
                    for f in sub:
                        parents[f["id"]] = sid
        for f in fs:
            facts = [["Do this", f["do"]], ["Severity", SEV_WORD[f["sev"]]], ["Kind", name],
                     ["Detector", f["det"]], ["Nodes", str(len(f["nodes"]))]] + f["facts"]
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
