"""Snapshot how much each Claude skill and build tool is used: Docs/LoopAtlas/views-in/skills/usage.json.

Garrett, 2026-12-11, on the Tools view's Skills card: "there should be other views into skills like their usage. we use
ship all the time but it is buried. the skills in frequent usage should have a view that shows that." The Tools view
(`views/tools.py`) groups skills by how often they are used and sizes them by it, from this snapshot.

Nothing in the repo logs a skill being run (no hook under .claude/ records invocations), so usage is read from the
traces a run leaves behind, and each count says exactly what it is:

  prs30 / prs90        pull requests OPENED in the last 30 / 90 days whose title or body names the skill as
                       `/<name>` (a slash command), a path under `.claude/skills/<name>/`, or one of the scripts in
                       that folder by file name (`gates.sh` counts for /ship: the verify rule runs it on every C# PR).
                       HTML comments are stripped first, so the PR template's own words do not count.
  commits30 / commits90 non-merge commits on bleeding-edge in that window whose message names it the same way.
  last / last_pr       the newest PR or commit that named it.
  who                  per person, the PRs that named it: the person on the body's "Requested by **X**" line, else the
                       owner of the PR's branch prefix (Docs/TEAM.json). PRs with neither are counted, not attributed.
  prs                  the newest PR numbers that named it (at most 12), for the card's links.
  edits30 / edits90    commits on bleeding-edge that changed the skill's folder (how alive the skill itself is).
  created, by, landed  from .claude/skills/froglet-skills/froglet_skills.py (oldest commit of the SKILL.md, its
                       person, the PR that landed it). Needs the deep history this script fetches.

Build tools (`Tools/Build/<stem>.py` and packages) get the same prs / commits / edits counts, named as
`Tools/Build/<stem>` or `<stem>.py`.

    python3 Tools/Build/froglet_atlas/fetch_skill_usage.py            # fetch PRs (gh api) + history, write the snapshot
    python3 Tools/Build/froglet_atlas/fetch_skill_usage.py --no-fetch # use the local history as it is (may be shallow)
    python3 Tools/Build/froglet_atlas/fetch_skill_usage.py --prs <dir> # read already-downloaded PR pages (p*.json)
    python3 Tools/Build/froglet_atlas/fetch_skill_usage.py --check    # the snapshot parses and names real skills

Privacy: only first names already in Docs/TEAM.json (or written on a PR's "Requested by" line) and PR numbers are
written; no emails, no logins, no PR text.
"""
from __future__ import annotations

import argparse
import collections
import datetime as _dt
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = REPO / "Docs" / "LoopAtlas" / "views-in" / "skills" / "usage.json"
GH_REPO = "froglet-studio/cosmic-shore"
BASE = "origin/bleeding-edge"
WINDOW = 90
COMMENT = re.compile(r"<!--.*?-->", re.S)
REQ = re.compile(r"Requested by \*\*([^*]{1,40})\*\*")


def git(*a: str) -> str:
    r = subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def skill_names() -> list[str]:
    return sorted(p.parent.name for p in (REPO / ".claude/skills").glob("*/SKILL.md"))


def tool_names() -> list[str]:
    tb = REPO / "Tools/Build"
    out = [p.stem for p in tb.glob("*.py")]
    out += [d.name for d in tb.iterdir() if d.is_dir() and not d.name.startswith(("_", "."))]
    return sorted(set(out))


def skill_scripts(name: str) -> list[str]:
    """The scripts a skill ships in its own folder (ship/gates.sh, swimlanes/swimlanes.py): naming one is running it."""
    d = REPO / ".claude/skills" / name
    return sorted({p.name for p in d.rglob("*") if p.suffix in (".sh", ".py") and len(p.stem) >= 5})


def skill_rx(name: str) -> re.Pattern:
    """`/ship` as a command (not inside a path or URL, not the start of `/ship-quick`), `.claude/skills/ship/`, or one
    of the skill's own scripts by file name (`gates.sh`)."""
    n = re.escape(name)
    alts = [rf"(?<![\w/.\-])/{n}(?![\w\-])", rf"\.claude/skills/{n}/"]
    alts += [rf"(?<![\w\-]){re.escape(f)}\b" for f in skill_scripts(name)]
    return re.compile("|".join(alts), re.I)


def tool_rx(name: str) -> re.Pattern:
    n = re.escape(name)
    return re.compile(rf"Tools/Build/{n}(?![\w\-])|(?<![\w/.\-]){n}\.py\b")


def fetch_prs(since: _dt.datetime, max_pages: int = 40) -> list[dict]:
    rows = []
    for page in range(1, max_pages + 1):
        r = subprocess.run(["gh", "api", f"repos/{GH_REPO}/pulls?state=all&per_page=100&page={page}"
                            "&sort=created&direction=desc"], capture_output=True, text=True)
        if r.returncode != 0:
            print(f"fetch_skill_usage: gh api page {page} failed: {r.stderr.strip()[:200]}", file=sys.stderr)
            break
        batch = json.loads(r.stdout or "[]")
        rows += batch
        if not batch or _iso(batch[-1]["created_at"]) < since:
            break
    return rows


def read_prs(d: Path) -> list[dict]:
    rows = []
    for f in sorted(d.glob("p*.json"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0)):
        rows += json.loads(f.read_text())
    return rows


def _iso(s: str) -> _dt.datetime:
    return _dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def load_team():
    sys.path.insert(0, str(REPO / "Tools" / "Build"))
    try:
        from who_works_where import Team  # type: ignore
        return Team.load(str(REPO))
    except Exception:  # noqa: BLE001 - attribution is a nicety
        return None


def creation_info() -> dict:
    sys.path.insert(0, str(REPO / ".claude/skills/froglet-skills"))
    try:
        import froglet_skills  # type: ignore
        skills, _, _ = froglet_skills.collect(str(REPO))
    except Exception as e:  # noqa: BLE001
        print(f"fetch_skill_usage: froglet_skills failed ({e}); no creation dates", file=sys.stderr)
        return {}
    out = {}
    for s in skills:
        pr = s.get("pr")
        out[s["folder"]] = {k: v for k, v in {"created": s.get("created"), "by": s.get("by"),
                                               "landed": pr if isinstance(pr, int) else None}.items() if v}
    return out


def blank() -> dict:
    return {"prs30": 0, "prs90": 0, "commits30": 0, "commits90": 0, "edits30": 0, "edits90": 0}


def measure(prs: list[dict], now: _dt.datetime, names: list[str], rx_of, team) -> tuple[dict, dict]:
    t30, t90 = now - _dt.timedelta(days=30), now - _dt.timedelta(days=WINDOW)
    rxs = {n: rx_of(n) for n in names}
    out = {n: blank() for n in names}
    who = {n: collections.Counter() for n in names}
    nums = {n: [] for n in names}
    lastd = {}
    seen = 0
    for pr in prs:
        at = _iso(pr["created_at"])
        if at < t90:
            continue
        seen += 1
        body = pr.get("body") or ""
        text = (pr.get("title") or "") + "\n" + COMMENT.sub("", body)
        m = REQ.search(body)
        person = m.group(1).strip() if m else (team.branch_owner(pr["head"]["ref"]) if team else None)
        for n, rx in rxs.items():
            if not rx.search(text):
                continue
            o = out[n]
            o["prs90"] += 1
            if at >= t30:
                o["prs30"] += 1
            if person:
                who[n][person] += 1
            nums[n].append(pr["number"])
            d = pr["created_at"][:10]
            if d > lastd.get(n, ("", 0))[0]:
                lastd[n] = (d, pr["number"])
    for n in names:
        if who[n]:
            out[n]["who"] = dict(who[n].most_common())
        if nums[n]:
            out[n]["prs"] = sorted(nums[n], reverse=True)[:12]
        if n in lastd:
            out[n]["last"], out[n]["last_pr"] = lastd[n]
    return out, {"opened_in_window": seen}


def commit_counts(now: _dt.datetime, names: list[str], rx_of, out: dict, prefix_of) -> dict:
    t30 = (now - _dt.timedelta(days=30)).date().isoformat()
    since = (now - _dt.timedelta(days=WINDOW)).date().isoformat()
    log = git("log", BASE, "--no-merges", f"--since={since}", "--format=%x1e%ad%x1f%B", "--date=short")
    rxs = {n: rx_of(n) for n in names}
    total = 0
    for chunk in log.split("\x1e")[1:]:
        date, _, msg = chunk.partition("\x1f")
        total += 1
        for n, rx in rxs.items():
            if rx.search(msg):
                o = out[n]
                o["commits90"] += 1
                if date >= t30:
                    o["commits30"] += 1
                if date > o.get("last", ""):
                    o["last"] = date
                    o.pop("last_pr", None)
    # edits: commits that changed the thing itself
    log = git("log", BASE, "--no-merges", f"--since={since}", "--format=%x1e%ad", "--date=short", "--name-only",
              "--", ".claude/skills", "Tools/Build")
    for chunk in log.split("\x1e")[1:]:
        lines = [x for x in chunk.strip().splitlines() if x.strip()]
        if not lines:
            continue
        date, files = lines[0], lines[1:]
        hit = {prefix_of(f) for f in files} - {None}
        for n in hit:
            if n in out:
                out[n]["edits90"] += 1
                if date >= t30:
                    out[n]["edits30"] += 1
                if date > out[n].get("edited", ""):
                    out[n]["edited"] = date
    return {"commits_in_window": total}


def skill_of(path: str):
    m = re.match(r"\.claude/skills/([^/]+)/", path)
    return m.group(1) if m else None


def tool_of(path: str):
    m = re.match(r"Tools/Build/([^/]+?)(?:\.py$|/)", path)
    return m.group(1) if m else None


def shallow_cut() -> str | None:
    if git("rev-parse", "--is-shallow-repository").strip() != "true":
        return None
    shallow = REPO / ".git" / "shallow"
    gd = git("rev-parse", "--git-common-dir").strip()
    if gd:
        shallow = (REPO / gd / "shallow") if not Path(gd).is_absolute() else Path(gd) / "shallow"
    dates = []
    if shallow.exists():
        for sha in shallow.read_text().split()[:200]:
            d = git("log", "-1", "--format=%ad", "--date=short", sha).strip()
            if d:
                dates.append(d)
    return max(dates) if dates else "unknown"


def prune(d: dict) -> dict:
    return {k: v for k, v in d.items() if v not in (0, None, "", [], {})}


def run(args) -> int:
    now = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0)
    if not args.no_fetch:
        # --depth only on a shallow clone: on a full clone it would cut the history (and the People / Time views)
        full = git("rev-parse", "--is-shallow-repository").strip() == "false"
        deep = [] if full else [f"--depth={args.depth}", "--filter=blob:none"]
        subprocess.run(["git", "fetch", *deep, "origin",
                        "bleeding-edge:refs/remotes/origin/bleeding-edge"], cwd=REPO)
    prs = read_prs(Path(args.prs)) if args.prs else fetch_prs(now - _dt.timedelta(days=WINDOW + 2))
    team = load_team()
    skills, tools = skill_names(), tool_names()
    s_out, s_meta = measure(prs, now, skills, skill_rx, team)
    t_out, _ = measure(prs, now, tools, tool_rx, team)
    meta = commit_counts(now, skills, skill_rx, s_out, skill_of)
    commit_counts(now, tools, tool_rx, t_out, tool_of)
    made = creation_info()
    for n in skills:
        s_out[n].update(made.get(n, {}))
    snap = {
        "schema": 1,
        "fetched": now.isoformat().replace("+00:00", "Z"),
        "window_days": WINDOW,
        "prs_opened_in_window": s_meta["opened_in_window"],
        "commits_in_window": meta["commits_in_window"],
        "history_cut": shallow_cut(),
        "telemetry": "none: no hook under .claude/ records a skill being run, so usage is read from what runs leave "
                     "behind (PRs and commits that name the skill)",
        "how": {
            "prs": "pull requests opened in the window whose title or body names /<skill>, a path under "
                   ".claude/skills/<skill>/ or one of that folder's scripts (gates.sh for /ship); for tools, "
                   "Tools/Build/<tool> or <tool>.py",
            "commits": "non-merge commits on bleeding-edge in the window whose message names it the same way",
            "edits": "commits on bleeding-edge that changed the skill's folder or the tool's file",
            "who": "the person on a PR body's 'Requested by' line, else its branch owner in Docs/TEAM.json",
            "created": ".claude/skills/froglet-skills/froglet_skills.py (oldest commit of SKILL.md)",
        },
        "skills": {n: prune(s_out[n]) for n in skills},
        "tools": {n: prune(t_out[n]) for n in tools if prune(t_out[n])},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snap, indent=1, sort_keys=False) + "\n")
    top = sorted(skills, key=lambda n: -s_out[n]["prs30"])[:8]
    print(f"wrote {OUT.relative_to(REPO)}: {snap['prs_opened_in_window']} PRs, {snap['commits_in_window']} commits; "
          "top: " + ", ".join(f"/{n} {s_out[n]['prs30']}" for n in top))
    return 0


def check() -> int:
    if not OUT.exists():
        print("fetch_skill_usage: no snapshot (fine: the Tools view falls back to no usage)")
        return 0
    snap = json.loads(OUT.read_text())
    bad = [k for k in ("schema", "fetched", "skills") if k not in snap]
    if bad:
        print(f"fetch_skill_usage: snapshot lacks {bad}")
        return 1
    print(f"fetch_skill_usage: ok, {len(snap['skills'])} skills, {len(snap.get('tools', {}))} tools, "
          f"fetched {snap['fetched']}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-fetch", action="store_true", help="do not deepen the local history")
    ap.add_argument("--depth", type=int, default=4000, help="commits of bleeding-edge to fetch (no file contents)")
    ap.add_argument("--prs", help="a folder of downloaded PR list pages (p1.json, p2.json, ...)")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    return check() if a.check else run(a)


if __name__ == "__main__":
    sys.exit(main())
