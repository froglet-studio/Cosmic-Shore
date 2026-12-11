"""The committed history snapshot: the People and Time views, and every "Worked on" / "Who worked on it" list, on a clone
that holds no git history (a shallow clone, CI, a `git archive`, the froglet.games port).

    python3 Tools/Build/froglet_atlas fetch-history              # PRs (gh api) + the full git history -> the snapshot
    python3 Tools/Build/froglet_atlas fetch-history --no-github  # reuse Docs/LoopAtlas/history-cache/prs.jsonl as it is

The History Atlas (Tools/Build/history_atlas.py, method in Docs/LoopAtlas/HISTORY.md) reads the whole git history and
every pull request; its full output (history-out/, ~47 MB) is not committed. This writes a compact summary of the same
build into Docs/LoopAtlas/views-in/history/ (well under 2 MB, plain JSON so git stores each refresh as a small delta):

  history.json  the History Atlas summary as the views read it: every person (hours, commits, months, kinds, lanes,
                loops, folders, reviews, rhythm), every pull request (number, title, author, state, dates, size,
                reviewers, lanes), the swim lanes, loops, owned areas, kinds of work, and the months / weeks / days
  lenses.json   the folder (`d:`) lenses (effort, attended, agent, review, commits, first and last touched, people,
                bus factor, top contributor, last touched by) and, per file, effort hours split by person (top 5;
                a `.meta` file's hours go to its asset) - what "Worked on" and "Who worked on it" are made from
  recent.json   the commits of the last RECENT_COMMIT_DAYS days with their files (the Time view's commit cards) and
                the precomputed recent-effort lens (last 90 days, by person)

Which history a build reads (views/_history.py, first that holds):
  1. Docs/LoopAtlas/history-out/ (an explicit `history_atlas.py build`): the full output
  2. a full clone (not shallow) that also has the PR cache (history-cache/prs.jsonl): built live, in memory
  3. this snapshot
  4. a full clone without the PR cache: built live, without pull requests, reviews or who asked for the work
Privacy: names are the ones the map already shows (Docs/TEAM.json names, else the GitHub handle); no emails, no PR
bodies, no logins table.
"""
from __future__ import annotations

import collections
import datetime as dt
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SNAP = Path("Docs/LoopAtlas/views-in/history")
RECENT_COMMIT_DAYS = 14   # commit cards kept (older days keep their day card and totals)
RECENT_DAYS = 90          # the recent-effort lens window (views/time.py RECENT_DAYS)
FILES_PER_COMMIT = 12
TOP_BY = 5
MIN_H = 0.05
PR_KEYS = ("n", "title", "author", "state", "created", "merged", "closed", "mergedBy", "days", "requested",
           "reviewers", "adds", "dels", "files", "commits", "head", "base", "lanes")


def _r(x: float, nd: int = 2) -> float:
    return round(float(x), nd)


def _ha(repo: Path):
    spec = importlib.util.spec_from_file_location("history_atlas", repo / "Tools/Build/history_atlas.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# -- packing: ids keyed by folder, so a long path is written once ---------------------------------------------
def pack(vals: dict) -> dict:
    """{"f:A/B/c.cs": x, "d:A/B": y, "lane:z": w} -> {"f": {"A/B": {"c.cs": x}}, "d": {"A/B": y}, "o": {"lane:z": w}};
    a split by person ({"P:Yash": 1.0}) is written without its `P:`."""
    out: dict = {}
    for k, x in vals.items():
        if isinstance(x, dict):
            x = {(p[2:] if p.startswith("P:") else "~" + p): h for p, h in x.items()}
        if k.startswith("f:"):
            d, _, n = k[2:].rpartition("/")
            out.setdefault("f", {}).setdefault(d, {})[n] = x
        elif k.startswith("d:"):
            out.setdefault("d", {})[k[2:]] = x
        else:
            out.setdefault("o", {})[k] = x
    return out


def unpack(packed: dict) -> dict:
    out = {}
    def un(x):
        return {(p[1:] if p.startswith("~") else "P:" + p): h for p, h in x.items()} if isinstance(x, dict) else x
    for d, files in packed.get("f", {}).items():
        for n, x in files.items():
            out["f:" + (d + "/" if d else "") + n] = un(x)
    for d, x in packed.get("d", {}).items():
        out["d:" + d] = un(x)
    for k, x in packed.get("o", {}).items():
        out[k] = un(x)
    return out


def columns(lenses: dict, by: dict) -> dict:
    """Folder lenses as columns over one folder list (a path written once, not once per lens); the rest packed."""
    dirs = sorted({k[2:] for vals in list(lenses.values()) + list(by.values()) for k in vals if k.startswith("d:")})
    def col(vals):
        return [vals.get("d:" + d) for d in dirs]
    def strip(x):
        return pack({"_": x})["o"]["_"] if isinstance(x, dict) else x
    return {"dirs": dirs,
            "lenses": {n: {"d": col(v), "rest": pack({k: x for k, x in v.items() if not k.startswith("d:")})}
                       for n, v in lenses.items()},
            "lensBy": {n: {"d": [strip(x) for x in col(v)],
                           "rest": pack({k: x for k, x in v.items() if not k.startswith("d:")})}
                       for n, v in by.items()}}


def uncolumns(c: dict) -> tuple[dict, dict]:
    dirs = c.get("dirs", [])
    def un(group):
        out = {}
        for n, x in c.get(group, {}).items():
            vals = unpack(x.get("rest", {}))
            for d, v in zip(dirs, x.get("d", [])):
                if v is not None:
                    vals["d:" + d] = unpack({"o": {"_": v}})["_"]
            out[n] = vals
        return out
    return un("lenses"), un("lensBy")


# -- reduce a full build to the snapshot ---------------------------------------------------------------------
def reduce(history: dict, lenses: dict, facts: dict) -> dict[str, dict]:
    """{"history": ..., "lenses": ..., "recent": ...} from the History Atlas output (history, lenses, facts)."""
    h = {k: v for k, v in history.items() if k not in ("lenses", "lensBy", "logins", "sessions")}
    rows = []
    for pr in history.get("prs", []):
        row = []
        for k in PR_KEYS:
            x = pr.get(k)
            if k in ("created", "merged", "closed") and x:
                x = x[:10]  # the cards show dates
            if k == "closed" and pr.get("merged"):
                x = None    # a merged PR closed when it merged
            if k == "title" and x:
                x = x[:140]
            row.append(None if x in ("", [], 0) else x)
        while row and row[-1] is None:
            row.pop()
        rows.append(row)
    h["prs"] = {"cols": list(PR_KEYS), "rows": rows}
    h["snapshot"] = {"of": history.get("built"), "head": history.get("head"),
                     "recentCommitDays": RECENT_COMMIT_DAYS, "by": "Tools/Build/froglet_atlas/history_snapshot.py"}

    # lenses: every folder lens, and per file only effort (value + split by person)
    lz, by = lenses.get("lenses", {}), lenses.get("lensBy", {})
    out_l: dict[str, dict] = {}
    for name, vals in lz.items():
        kept = {k: (_r(x) if isinstance(x, float) else x[:10] if name in ("first", "last") and isinstance(x, str) else x)
                for k, x in vals.items() if not k.startswith("f:")}
        if any(kept.values()):  # `lines` is all zero without line counts
            out_l[name] = kept
    file_by: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for k, split in by.get("effort", {}).items():
        if k.startswith("f:"):
            base = k[:-5] if k.endswith(".meta") else k
            for p, x in split.items():
                file_by[base][p] += x
    eff_by = {}
    for k, split in by.get("effort", {}).items():
        if not k.startswith("f:"):
            eff_by[k] = {p: _r(x, 1) for p, x in sorted(split.items(), key=lambda kv: -kv[1])[:8] if x >= MIN_H}
    for k, c in file_by.items():
        top = {p: _r(x, 2) for p, x in c.most_common(TOP_BY) if x >= MIN_H}
        if top:
            eff_by[k] = top  # its effort value is the sum of the split (load)
    com_by = {k: {p: int(x) for p, x in sorted(split.items(), key=lambda kv: -kv[1])[:TOP_BY] if x}
              for k, split in by.get("commits", {}).items() if not k.startswith("f:")}
    out_lenses = columns(out_l, {"effort": eff_by, "commits": com_by})

    # recent: commit cards of the last RECENT_COMMIT_DAYS days, plus the 90-day recent-effort lens
    C, T = facts["commit"], facts["touch"]
    end = max(C["t"]) if C["t"] else 0
    keep = [i for i, t in enumerate(C["t"]) if t >= end - RECENT_COMMIT_DAYS * 86400]
    newc = {old: new for new, old in enumerate(keep)}
    touches = collections.defaultdict(list)
    for ci, fi, hh in zip(T["c"], T["f"], T["h"]):
        if ci in newc:
            touches[ci].append((hh, fi))
    files_used: dict[int, int] = {}
    tc, tf, th = [], [], []
    for ci in keep:
        for hh, fi in sorted(touches.get(ci, []), key=lambda x: -x[0])[:FILES_PER_COMMIT]:
            tc.append(newc[ci])
            tf.append(files_used.setdefault(fi, len(files_used)))
            th.append(_r(hh, 3))
    dirs_used: dict[int, int] = {}
    F = facts["file"]
    fn, fd, flive = [], [], []
    for fi in files_used:  # insertion order == new index
        fn.append(F["n"][fi])
        fd.append(dirs_used.setdefault(F["d"][fi], len(dirs_used)))
        flive.append(F["live"][fi])
    dirs = [facts["dirs"][d] for d in dirs_used]
    commit = {k: [C[k][i] for i in keep] for k in ("sha", "t", "who", "mode", "pr", "h", "s", "adds", "dels")}
    commit["s"] = [s[:160] for s in commit["s"]]
    commit["h"] = [_r(x, 3) for x in commit["h"]]
    recent = {"persons": facts["persons"], "commit": commit, "touch": {"c": tc, "f": tf, "h": th},
              "dirs": dirs, "file": {"n": fn, "d": fd, "live": flive}}
    vals, split = recent_effort(facts)
    recent["recentEffort"] = {"values": pack(vals), "by": pack(split)}
    return {"history": h, "lenses": out_lenses, "recent": recent}


def recent_effort(F: dict, days: int = RECENT_DAYS) -> tuple[dict, dict]:
    """Hours per live file and folder from commits in the last `days` days, split by person (views/time.py)."""
    C, T_ = F["commit"], F["touch"]
    if not C["t"]:
        return {}, {}
    start = max(C["t"]) - days * 86400
    persons = F["persons"]
    dirs, names, fdir, live = F["dirs"], F["file"]["n"], F["file"]["d"], F["file"]["live"]
    val = collections.Counter()
    by = collections.defaultdict(collections.Counter)
    for ci, fi, hh in zip(T_["c"], T_["f"], T_["h"]):
        if C["t"][ci] < start or not hh or not live[fi]:
            continue
        who = "P:" + (persons[C["who"][ci]] if C["who"][ci] >= 0 else "unattributed")
        d = dirs[fdir[fi]]
        path = (d + "/" if d else "") + names[fi]
        if path.endswith(".meta"):
            path = path[:-5]
        parts = path.split("/")
        for k in ["f:" + path] + ["d:" + "/".join(parts[:i]) for i in range(1, len(parts))]:
            val[k] += hh
            by[k][who] += hh
    floor = {"f": 0.5, "d": 0.05}
    values = {k: _r(x) for k, x in val.items() if x >= floor[k[0]]}
    split = {k: {p: _r(x, 1) for p, x in c.most_common(4) if x >= 0.05} for k, c in by.items() if k in values}
    return values, split


# -- read --------------------------------------------------------------------------------------------------------
def load(repo: Path) -> dict | None:
    """{"history", "lenses", "facts", "recentEffort", "snapshot"} for views/_history.py, or None without a snapshot."""
    d = Path(repo) / SNAP
    if not (d / "history.json").exists():
        return None
    h = json.loads((d / "history.json").read_text(encoding="utf-8"))
    if isinstance(h.get("prs"), dict):  # columns -> the History Atlas's list of PR dicts
        cols = h["prs"]["cols"]
        h["prs"] = [{k: x for k, x in zip(cols, row) if x is not None} for row in h["prs"]["rows"]]
        for pr in h["prs"]:
            if pr.get("merged"):
                pr["closed"] = pr["merged"]
    lp, rp = d / "lenses.json", d / "recent.json"
    lenses = json.loads(lp.read_text(encoding="utf-8")) if lp.exists() else {"lenses": {}, "lensBy": {}}
    recent = json.loads(rp.read_text(encoding="utf-8")) if rp.exists() else None
    lz, by = uncolumns(lenses)
    eff = lz.setdefault("effort", {})
    for k, split in by.get("effort", {}).items():
        if k.startswith("f:") and k not in eff:
            eff[k] = round(sum(split.values()), 2)
    out = {"history": h, "lenses": {"lenses": lz, "lensBy": by}, "facts": None, "recentEffort": None,
           "snapshot": h.get("snapshot") or {}}
    if recent:
        re_ = recent.pop("recentEffort", None) or {}
        out["recentEffort"] = {"values": unpack(re_.get("values", {})), "by": unpack(re_.get("by", {}))}
        out["facts"] = recent
    return out


# -- write -------------------------------------------------------------------------------------------------------
def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, errors="replace").stdout


def write(snap: dict[str, dict], dest: Path) -> list[tuple[str, int]]:
    dest.mkdir(parents=True, exist_ok=True)
    out = []
    for name in ("history", "lenses", "recent"):
        p = dest / f"{name}.json"
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(snap[name], separators=(",", ":"), ensure_ascii=False, sort_keys=True) + "\n",
                       encoding="utf-8")
        tmp.replace(p)
        out.append((name, p.stat().st_size))
    return out


def run(github: bool = True, repo: Path = REPO, ref: str = "HEAD") -> int:
    repo = Path(repo)
    if git(repo, "rev-parse", "--is-shallow-repository").strip() != "false":
        print("fetch-history needs the whole git history: this clone is shallow (or not a git clone). Run it on a full "
              "clone (`git fetch --unshallow origin`), never on a CI checkout.", file=sys.stderr)
        return 1
    if github:
        spec = importlib.util.spec_from_file_location("history_atlas_github", repo / "Tools/Build/history_atlas_github.py")
        gh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gh)
        rc = gh.fetch(full=False, workers=6)
        if rc:
            print("the PR fetch failed; the snapshot keeps the PRs the cache holds", file=sys.stderr)
    ha = _ha(repo)
    if not (ha.CACHE / "prs.jsonl").exists():
        print("no PR cache (Docs/LoopAtlas/history-cache/prs.jsonl): run without --no-github, or "
              "`python3 Tools/Build/history_atlas_github.py fetch` first. A snapshot without PRs would lose who asked "
              "for the work.", file=sys.stderr)
        return 1
    built = ha.build(str(repo / ".git"), ref, do_churn=False, code_out=repo / "Docs/LoopAtlas/code-out",
                     say=lambda m: print("   history:", m, file=sys.stderr))
    h = built["history"]
    snap = reduce({k: v for k, v in h.items() if k not in ("lenses", "lensBy")},
                  {"lenses": h["lenses"], "lensBy": h["lensBy"]}, built["facts"])
    sizes = write(snap, repo / SNAP)
    s = snap["history"]["summary"]
    print(f"history snapshot of {snap['history'].get('built', '')[:16]} ({s['people']} people, {s['commits']:,} commits, "
          f"{len(snap['history']['prs']['rows']):,} PRs): " + ", ".join(f"{n}.json {b / 1e6:.2f} MB" for n, b in sizes)
          + f", {sum(b for _, b in sizes) / 1e6:.2f} MB in {SNAP}")
    return 0


def check(repo: Path = REPO) -> list[str]:
    """Problems with the committed snapshot (missing is fine: the views then say how to fill them)."""
    d = Path(repo) / SNAP
    if not (d / "history.json").exists():
        return []
    errs = []
    total = sum(p.stat().st_size for p in d.glob("*.json"))
    if total > 3_000_000:
        errs.append(f"{SNAP}: {total / 1e6:.1f} MB, over the 3 MB budget (raise RECENT_COMMIT_DAYS cuts or TOP_BY)")
    try:
        snap = load(repo)
    except (OSError, ValueError) as e:
        return [f"{SNAP}: {e}"]
    blob = json.dumps(snap["history"]) + json.dumps(snap["facts"] or {})
    if "@" in blob and any(x in blob for x in ("@users.noreply", ".com\"", "@gmail")):
        errs.append(f"{SNAP}: looks like it holds an email address")
    for key in ("summary", "people", "prs", "time"):
        if key not in snap["history"]:
            errs.append(f"{SNAP}/history.json: no `{key}`")
    return errs


def _age_days(snapshot: dict) -> float | None:
    try:
        t = dt.datetime.strptime((snapshot.get("of") or "")[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None
    return (dt.datetime.now(dt.timezone.utc) - t).total_seconds() / 86400


# -- pull requests newer than the history ------------------------------------------------------------------------
def stub_prs(views) -> int:
    """Give every `pr:<n>` a card: a PR some view links (skill usage, hand-offs, the Studio's open PRs, commits) that
    no view holds, because it is newer than the history the People view was built from, gets a small card under
    People > Newer pull requests with its GitHub link, so following the link opens something. Returns the count."""
    held = {id for v in views if not v.external for id in v.records}
    want: dict[int, set] = {}
    for v in views:
        if v.external:
            continue
        for id, r in v.records.items():
            for lst in (r.get("r") or {}).values():
                for t in lst:
                    if isinstance(t, str) and t.startswith("pr:") and t not in held and t[3:].isdigit():
                        want.setdefault(int(t[3:]), set()).add(v.name)
    pv = next((v for v in views if v.id == "people" and not v.external), None)
    if not want or pv is None or "people" not in pv.records:
        return 0
    b = pv.bucket("people", "newer-prs", f"Newer pull requests ({len(want)})", "group",
                  d="Pull requests other views link to that are newer than the history snapshot "
                    "(Docs/LoopAtlas/views-in/history/); the next `froglet_atlas fetch-history` fills them in.")
    for n in sorted(want, reverse=True):
        pv.add(f"pr:{n}", "pr", f"#{n}", b, url=f"https://github.com/froglet-studio/cosmic-shore/pull/{n}",
               d=f"Pull request #{n}, newer than the history snapshot. Linked from: {', '.join(sorted(want[n]))}.")
    return len(want)
