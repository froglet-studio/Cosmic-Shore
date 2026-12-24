"""Time view: when Cosmic Shore was built and how much effort went into each aspect (the time atlas).

time > years > months > ISO weeks > days > the commits of that day (each with its files' share of the hours), and
time > Aspects > by kind of work / by swim lane / by loop / by owned area > year > month. Ids: `month:YYYY-MM`,
`week:YYYY-Www`, `day:YYYY-MM-DD`, `commit:<sha10>` (VIEWS.md section 2). Built from the History Atlas
(Tools/Build/history_atlas.py; the effort method and how far to trust it: Docs/LoopAtlas/HISTORY.md).

Lenses keyed by Code Atlas ids (`f:`/`d:`): attended-hours, agent-hours, review-hours, recent-effort (last 90 days,
by person), lines-changed, first-touched and last-touched (dates), agent-share.
"""
from __future__ import annotations

import collections
import datetime as dt
import importlib.util
from pathlib import Path

import froglet_atlas as fa

_spec = importlib.util.spec_from_file_location("_history", Path(__file__).with_name("_history.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

RECENT_DAYS = 90
RANGE_NOTE = ("Two estimates. The low one is this aspect's own share: a commit's hours are split over every file it "
              "touched, so work that also changed shared code counts only partly. The high one counts every commit "
              "that touched it whole. The real effort lies between them (Docs/LoopAtlas/HISTORY.md).")
MODE_NAMES = ["human", "paired", "agent", "merge"]


def _iso_week(d: dt.date) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def _week_month(wk: str) -> str:
    """A week belongs to the month of its Thursday (ISO)."""
    y, w = wk.split("-W")
    thu = dt.date.fromisocalendar(int(y), int(w), 4)
    return thu.strftime("%Y-%m")


def _top(cnt: dict, n=3, fmt=H.hours_str):
    return ", ".join(f"{k} {fmt(v)}" for k, v in sorted(cnt.items(), key=lambda x: -x[1])[:n])


def build(ctx):
    v = fa.View("time", "Time", "time", order=65, root_name="Four and a half years of Cosmic Shore",
                blurb="When the game was built and how much effort went into each aspect: months, weeks, days, commits.",
                kinds={"year": {"label": "Year", "color": "#f7c948"}, "month": {"label": "Month", "color": "#f39a4f"},
                       "week": {"label": "Week", "color": "#e8a13c"}, "day": {"label": "Day", "color": "#d98b5f"},
                       "commit": {"label": "Commit", "color": "#58b4f0"}, "aspect": {"label": "Aspect"},
                       "group": {"label": "Group"}},
                status={"human": "#5bd38a", "paired": "#4fc1c6", "agent": "#a978f2", "merge": "#9aa7b8"},
                rels={"by": "By", "lanes": "Swim lanes", "loops": "Loops", "prs": "Pull requests", "code": "Files",
                      "when": "When"},
                lens="effort-hours", color="#f7c948",
                src=["Tools/Build/history_atlas.py", "Docs/LoopAtlas/history-out/", "Docs/LoopAtlas/views-in/history/"])
    v.get("time")["url"] = H.EXPLORER
    data = H.load(ctx)
    if not data:
        v.get("time")["d"] = H.MISSING
        return v
    h, L, F = data["history"], data["lenses"], data["facts"]
    s = h["summary"]
    v.get("time").update({
        "d": (f"{s['commits']:,} commits from {s['from'][:10]} to {s['to'][:10]}. Hours are estimates from commit, "
              f"review and merge times (Docs/LoopAtlas/HISTORY.md): attended {H.hours_str(s['attendedHours'])}, "
              f"cloud agent {H.hours_str(s['agentHours'])}."),
        "t": [s["from"][:10], s["to"][:10]], "src": "Docs/LoopAtlas/HISTORY.md",
        "m": {"attended": s["attendedHours"], "agent": s["agentHours"], "commits": s["commits"]}})
    if H.snapshot_fact(data):
        v.get("time")["f"] = [H.snapshot_fact(data)]
    T = h["time"]
    lane_names = {k: x.get("name", k) for k, x in h["lanes"].items()}
    kinds = h["kinds"]

    # -- calendar: years > months > weeks > days > commits
    cal = v.bucket("time", "calendar", "Calendar", "group", d="Years, months, ISO weeks and days, down to each commit.")
    years: dict[str, float] = collections.Counter()
    for mo, x in T["months"].items():
        years[mo[:4]] += sum(x["h"].values())
    for y in sorted(years):
        v.add(f"bucket:time/y{y}", "year", f"{y} · {H.hours_str(years[y])}", cal, t=[f"{y}-01-01", f"{y}-12-31"],
              m={"effort": round(years[y], 1)}, w=max(1.0, years[y] ** 0.5))
    for mo, x in T["months"].items():
        tot = sum(x["h"].values())
        mode = x.get("mode", {})
        facts = [["Effort", f"{H.hours_str(tot)} (agent {H.hours_str(mode.get('agent', 0))}, review "
                            f"{H.hours_str(mode.get('review', 0))})"],
                 ["Commits", f"{sum(x['c'].values()):,}"], ["Pull requests merged", str(x.get("prs", 0))],
                 ["Lines", f"+{x.get('adds', 0):,} −{x.get('dels', 0):,}"],
                 ["Who", _top(x["h"], 5)],
                 ["Kinds", _top({kinds.get(k, {}).get("label", k): hv for k, hv in x["kinds"].items()}, 4)]]
        if x.get("lanes"):
            facts.append(["Swim lanes", _top({lane_names.get(k, k): hv for k, hv in x["lanes"].items()}, 5)])
        rec = v.add("month:" + mo, "month", f"{mo} · {H.hours_str(tot)}", f"bucket:time/y{mo[:4]}", f=facts,
                    t=[mo + "-01", mo + "-28"], who=[H.person_id(p) for p, _ in sorted(x["h"].items(), key=lambda kv: -kv[1])[:5]],
                    m={"effort": round(tot, 1), "commits": sum(x["c"].values()), "prs": x.get("prs", 0),
                       "lines": x.get("adds", 0) + x.get("dels", 0), "agent": mode.get("agent", 0),
                       "review": mode.get("review", 0)}, w=max(1.0, tot ** 0.5))
        if x.get("lanes"):
            rec.setdefault("r", {})["lanes"] = ["lane:" + k for k, _ in sorted(x["lanes"].items(), key=lambda kv: -kv[1])[:10]]
        if x.get("loops"):
            rec.setdefault("r", {})["loops"] = [k for k, _ in sorted(x["loops"].items(), key=lambda kv: -kv[1])[:10]]
        rec.setdefault("r", {})["by"] = rec["who"]
    for wk, x in T["weeks"].items():
        mo = _week_month(wk)
        if "month:" + mo not in v.records:
            continue
        tot = sum(x["h"].values())
        rec = v.add("week:" + wk, "week", f"{wk} · {H.hours_str(tot)}", "month:" + mo,
                    f=[["Effort", H.hours_str(tot)], ["Commits", f"{sum(x['c'].values()):,}"], ["Who", _top(x["h"], 5)]]
                    + ([["Swim lanes", _top({lane_names.get(k, k): hv for k, hv in x["lanes"].items()}, 4)]] if x.get("lanes") else []),
                    who=[H.person_id(p) for p, _ in sorted(x["h"].items(), key=lambda kv: -kv[1])[:4]],
                    m={"effort": round(tot, 1), "commits": sum(x["c"].values())}, w=max(1.0, tot ** 0.5))
        y, w = wk.split("-W")
        mon = dt.date.fromisocalendar(int(y), int(w), 1)
        rec["t"] = [mon.isoformat(), (mon + dt.timedelta(days=6)).isoformat()]
        if x.get("lanes"):
            rec["r"] = {"lanes": ["lane:" + k for k, _ in sorted(x["lanes"].items(), key=lambda kv: -kv[1])[:6]]}
    for d, x in T["days"].items():
        wk = _iso_week(dt.date.fromisoformat(d))
        if "week:" + wk not in v.records:
            continue
        v.add("day:" + d, "day", f"{d} · {H.hours_str(x['h'])}", "week:" + wk, t=[d, d],
              f=[["Effort", H.hours_str(x["h"])], ["Commits", str(x["c"])], ["Who", _top(x["who"], 4)]],
              who=[H.person_id(p) for p, _ in sorted(x["who"].items(), key=lambda kv: -kv[1])[:4]],
              m={"effort": x["h"], "commits": x["c"]}, w=max(1.0, x["h"] ** 0.5))

    # commits under their day, with their files (Code Atlas ids) as a relation (the snapshot keeps only recent ones)
    F = F or {"persons": [], "commit": {k: [] for k in ("sha", "t", "who", "mode", "pr", "h", "s", "adds", "dels")},
              "touch": {"c": [], "f": [], "h": []}, "dirs": [], "file": {"n": [], "d": [], "live": []}}
    persons = F["persons"]
    C = F["commit"]
    files_of = collections.defaultdict(list)
    T_ = F["touch"]
    dirs, names = F["dirs"], F["file"]["n"]
    fdir = F["file"]["d"]
    live = F["file"]["live"]
    for ci, fi, hh in zip(T_["c"], T_["f"], T_["h"]):
        if len(files_of[ci]) < 40:
            files_of[ci].append((fi, hh))
    prs = {pr["n"]: pr for pr in h["prs"]}
    for i, sha in enumerate(C["sha"]):
        mode = MODE_NAMES[C["mode"][i]]
        if mode == "merge" and not C["h"][i]:
            continue
        ts = C["t"][i]
        d = dt.datetime.fromtimestamp(ts, dt.timezone.utc)
        dkey = "day:" + d.strftime("%Y-%m-%d")
        if dkey not in v.records:
            continue
        who = persons[C["who"][i]] if C["who"][i] >= 0 else "unattributed"
        facts = [["When", d.strftime("%Y-%m-%d %H:%M UTC")], ["Who", f"{who} ({mode})"],
                 ["Hours", H.hours_str(C["h"][i])], ["Lines", f"+{C['adds'][i]:,} −{C['dels'][i]:,}"]]
        n = C["pr"][i]
        if n and n in prs:
            facts.append(["Pull request", f"#{n} {prs[n].get('title', '')}"[:120]])
        r = {"by": [H.person_id(who)]}
        fl = files_of.get(i, [])
        if fl:
            r["code"] = [("f:" if live[fi] else "f:") + (dirs[fdir[fi]] + "/" if dirs[fdir[fi]] else "") + names[fi]
                         for fi, _ in fl]
        if n and n in prs:  # only a PR the cache knows has a record (people view); others would dangle
            r["prs"] = [f"pr:{n}"]
        v.add("commit:" + sha, "commit", C["s"][i][:90] or sha, dkey, d=C["s"][i], f=facts, t=[d.isoformat()[:19]] * 2,
              who=[H.person_id(who)], st=mode, m={"hours": C["h"][i], "lines": C["adds"][i] + C["dels"][i]},
              url=f"https://github.com/froglet-studio/cosmic-shore/commit/{sha}", r=r)

    # -- aspects: effort per kind, swim lane, loop and owned area, through the years
    asp = v.bucket("time", "aspects", "Effort by aspect", "group",
                   d="How many hours each kind of work, swim lane, loop and owned area took, and when.")
    kb = v.bucket(asp, "aspects/kinds", "By kind of work", "group")
    for k, x in sorted(kinds.items(), key=lambda kv: -kv[1]["h"]):
        if not x["h"]:
            continue
        b = v.add(f"bucket:time/kind/{k}", "aspect", f"{x['label']} · {H.hours_str(x['h'])}", kb,
                  m={"effort": x["h"], "commits": x["commits"]}, f=[["Who", _top(x["by"], 5)]],
                  who=[H.person_id(p) for p in list(x["by"])[:5]], w=max(1.0, x["h"] ** 0.5))
        b["r"] = {"by": b.get("who", [])} if b.get("who") else {}
        _months_under(v, f"kind/{k}", {mo: mx["kinds"].get(k, 0) for mo, mx in T["months"].items()})
    for key, title, group, rel in (("lanes", "By swim lane", h["lanes"], "lanes"), ("loops", "By loop", h["loops"], "loops"),
                                   ("areas", "By owned area", h["areas"], None)):
        gb = v.bucket(asp, f"aspects/{key}", title, "group")
        sub = {}
        if key == "lanes":
            for kind in ("vessel", "game", "shell", "system"):
                sub[kind] = v.bucket(gb, f"aspects/lanes/{kind}", {"vessel": "Vessels", "game": "Games",
                                                                    "shell": "App shell", "system": "Systems"}[kind], "group")
        for k, x in sorted(group.items(), key=lambda kv: -kv[1]["h"]):
            if x["h"] < 0.05:
                continue
            parent = sub.get(x.get("kind"), gb) if key == "lanes" else gb
            facts = [["Effort", f"{H.hours_str(x['h'])} (attended {H.hours_str(x['attended'])}, agent "
                                f"{H.hours_str(x['agent'])})"], ["Commits", f"{x['commits']:,} over {x['files']:,} files"],
                     ["Span", f"{x.get('first')} to {x.get('last')}"], ["Who", _top(x["by"], 5)]]
            if x.get("touched") is not None:
                facts.insert(1, ["Commits that touched it", f"{H.hours_str(x['touched'])} counted whole (attended "
                                 f"{H.hours_str(x.get('touchedAttended', 0))})"])
            if x.get("owner"):
                facts.append(["Owner", x["owner"]])
            rng = (f"{H.hours_str(x['h']).removesuffix(' h')}–{H.hours_str(x['touched'])}" if x.get("touched", 0) > x["h"] * 1.2
                   else H.hours_str(x["h"]))
            b = v.add(f"bucket:time/{key}/{k}", "aspect", f"{x.get('name', k)} · {rng}", parent, f=facts, d=RANGE_NOTE,
                      m={"effort": x["h"], "attended": x["attended"], "agent": x["agent"], "commits": x["commits"],
                         **({"touched": x["touched"]} if x.get("touched") is not None else {})},
                      t=[x.get("first"), x.get("last")] if x.get("first") else None,
                      who=[H.person_id(p) for p in list(x["by"])[:5]], w=max(1.0, x["h"] ** 0.5))
            b["r"] = {"by": b.get("who", [])} if b.get("who") else {}
            if rel == "lanes":
                b["r"]["lanes"] = ["lane:" + k]
            elif rel == "loops":
                b["r"]["loops"] = [k]
            _months_under(v, f"{key}/{k}", x.get("months", {}))

    # -- lenses
    lz = L["lenses"]
    v.lens_add("attended-hours", "Attended hours", lz.get("attended", {}), unit="h", rollup="none", scale="sqrt",
               src="history_atlas.py: human and paired commits, reviews and merges, as sittings")
    v.lens_add("agent-hours", "Agent hours", lz.get("agent", {}), unit="h", rollup="none", scale="sqrt",
               src="history_atlas.py: cloud Claude session time")
    v.lens_add("review-hours", "Review hours", lz.get("review", {}), unit="h", rollup="none", scale="sqrt",
               src="history_atlas.py: reviews and merges, spread over the PR's files")
    v.lens_add("lines-changed", "Lines changed", lz.get("lines", {}), unit="lines", rollup="none", scale="sqrt",
               src="history_atlas.py: lines added + removed (text files the clone holds)")
    v.lens_add("first-touched", "First touched", {k: x for k, x in lz.get("first", {}).items() if x}, kind="date",
               rollup="min", src="history_atlas.py: the oldest commit on the path")
    v.lens_add("last-touched", "Last touched", {k: x for k, x in lz.get("last", {}).items() if x}, kind="date",
               rollup="max", src="history_atlas.py: the newest commit on the path")
    share = {}
    for k, tot in lz.get("effort", {}).items():
        if tot:
            share[k] = round(lz.get("agent", {}).get(k, 0) / tot, 3)
    v.lens_add("agent-share", "Agent share of effort", share, unit="", rollup="none", scale="linear",
               src="history_atlas.py: agent hours / all hours on the path")
    rec = data.get("recentEffort")  # the snapshot precomputes it: its commit table is only the last days
    rec_v, rec_by = (rec["values"], rec["by"]) if rec else _recent(F, h)
    v.lens_add("recent-effort", f"Effort, last {RECENT_DAYS} days", rec_v, unit="h", rollup="none", scale="sqrt",
               by=rec_by, src=f"history_atlas.py facts: file hours of commits in the {RECENT_DAYS} days before the build")
    return v


def _months_under(v, key, months: dict):
    """Year > month buckets under an aspect bucket, sized by hours."""
    parent = f"bucket:time/{key}"
    years = collections.Counter()
    for mo, hv in months.items():
        if hv:
            years[mo[:4]] += hv
    for y, hv in sorted(years.items()):
        if hv < 0.05:
            continue
        yid = v.add(f"bucket:time/{key}/y{y}", "year", f"{y} · {H.hours_str(hv)}", parent, m={"effort": round(hv, 1)},
                    t=[f"{y}-01-01", f"{y}-12-31"], w=max(1.0, hv ** 0.5))
        del yid
        for mo, mv in sorted(months.items()):
            if mo[:4] == y and mv >= 0.05:
                v.add(f"bucket:time/{key}/m{mo}", "month", f"{mo} · {H.hours_str(mv)}", f"bucket:time/{key}/y{y}",
                      m={"effort": round(mv, 1)}, t=[mo + "-01", mo + "-28"], r={"when": ["month:" + mo]},
                      w=max(1.0, mv ** 0.5))


def _recent(F, h):
    """Hours per path (live files and their folders) from commits in the last RECENT_DAYS days, split by person."""
    C, T_ = F["commit"], F["touch"]
    if not C["t"]:
        return {}, {}
    end = max(C["t"])
    start = end - RECENT_DAYS * 86400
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
        keys = ["f:" + path]
        parts = path.split("/")
        keys += ["d:" + "/".join(parts[:i]) for i in range(1, len(parts))]
        for k in keys:
            val[k] += hh
            by[k][who] += hh
    values = {k: round(x, 2) for k, x in val.items() if x >= 0.01}
    split = {k: {p: round(x, 2) for p, x in c.most_common(6) if x >= 0.01} for k, c in by.items() if k in values}
    return values, split
