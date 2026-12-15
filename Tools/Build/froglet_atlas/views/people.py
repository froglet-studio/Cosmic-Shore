"""People view: every contributor to Cosmic Shore, what each did, where, when and how much (the contributor atlas).

people > core four / collaborators / past contributors > a person > Where the hours went (kinds, swim lanes, loops,
folders) / Year by year (months) / Pull requests / Reviews given / Rhythm. Ids: `P:<name>` (Docs/TEAM.json names),
`pr:<n>`. Built from the History Atlas (Tools/Build/history_atlas.py; method and trust in Docs/LoopAtlas/HISTORY.md).

Lenses keyed by Code Atlas ids (`f:`/`d:`) with a per-person split, so every view can be coloured by who did the work:
effort-hours, commits, contributors, bus-factor, top-contributor, last-touched-by. Their values also cover `lane:`,
`L:`, `area:` and `P:` ids from the same build.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
from pathlib import Path

import froglet_atlas as fa

_spec = importlib.util.spec_from_file_location("_history", Path(__file__).with_name("_history.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

GROUPS = [("core", "The core four", "#4fc1c6"), ("team", "Collaborators", "#58b4f0"),
          ("past", "Past contributors", "#9aa7b8"), ("others", "Other contributors", "#a978f2"),
          ("nobody", "Not attributed", "#e8452c")]
MODE_WORDS = {"human": "own", "paired": "paired with Claude", "agent": "by cloud sessions", "merge": "merges"}


def _days_since(iso: str | None, ref: dt.datetime) -> float:
    if not iso:
        return 1e9
    t = dt.datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    return (ref - t).total_seconds() / 86400


def build(ctx):
    v = fa.View("people", "People", "people", order=60, root_name="Everyone who built Cosmic Shore",
                blurb="Contributors: who did what, where and when, from the whole git history and every pull request.",
                kinds={"person": {"label": "Person", "color": "#4fc1c6"}, "group": {"label": "Group"},
                       "pr": {"label": "Pull request", "color": "#a978f2"}, "kind": {"label": "Kind of work"},
                       "lane": {"label": "Swim lane", "color": "#58b4f0"}, "loop": {"label": "Loop", "color": "#4fc1c6"},
                       "dir": {"label": "Folder", "color": "#9aa7b8"}, "month": {"label": "Month", "color": "#f7c948"},
                       "year": {"label": "Year"}, "reviewee": {"label": "Reviewed for"}},
                status={"active": "#5bd38a", "quiet": "#f7c948", "past": "#9aa7b8", "merged": "#a978f2",
                        "open": "#5bd38a", "closed": "#e8452c"},
                rels={"lanes": "Swim lanes", "did": "Loops built", "worked": "Folders", "when": "When",
                      "by": "By", "reviewed": "Reviewed", "reviewedBy": "Reviewed by", "prs": "Pull requests"},
                lens="effort-hours", color="#4fc1c6",
                src=["Tools/Build/history_atlas.py", "Docs/LoopAtlas/history-out/", "Docs/LoopAtlas/views-in/history/", "Docs/TEAM.json"])
    v.get("people")["url"] = H.EXPLORER
    data = H.load(ctx)
    if not data:
        v.get("people")["d"] = H.MISSING
        return v
    h, L = data["history"], data["lenses"]
    built = dt.datetime.strptime(h["built"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    s = h["summary"]
    root = v.get("people")
    root["d"] = (f"{s['people']} people, {s['commits']:,} commits and {s['prs']:,} pull requests from {s['from'][:10]} to "
                 f"{s['to'][:10]}. Attended effort {H.hours_str(s['attendedHours'])}, cloud agent time "
                 f"{H.hours_str(s['agentHours'])} (estimates; Docs/LoopAtlas/HISTORY.md).")
    root["f"] = [["Commits by mode", ", ".join(f"{n:,} {MODE_WORDS.get(m, m)}" for m, n in s["byMode"].items())],
                 ["Attended hours", H.hours_str(s["attendedHours"])], ["Agent hours", H.hours_str(s["agentHours"])],
                 ["Review hours", H.hours_str(s["reviewHours"])]]
    if s["adds"] or s["dels"]:
        root["f"].append(["Lines changed", f"+{s['adds']:,} −{s['dels']:,}"])
    root["f"].append(["Built from", f"{h['ref']} @ {h['head'][:10]}"])
    if H.snapshot_fact(data):
        root["f"].append(H.snapshot_fact(data))
    root["m"] = {"attended": s["attendedHours"], "agent": s["agentHours"], "commits": s["commits"], "prs": s["prs"]}
    root["t"] = [s["from"][:10], s["to"][:10]]
    root["src"] = "Docs/LoopAtlas/HISTORY.md"
    for key, name, color in GROUPS:
        v.bucket("people", key, name, "group")

    lane_names = {k: x.get("name", k) for k, x in h["lanes"].items()}
    loop_names = {k: x.get("name", k) for k, x in h["loops"].items()}
    kinds = h["kinds"]
    prs_by_author: dict[str, list] = {}
    for pr in h["prs"]:
        prs_by_author.setdefault(pr.get("author") or "?", []).append(pr)
    known = {p["name"] for p in h["people"]}

    for p in h["people"]:
        name = p["name"]
        pid = H.person_id(name)
        hh = p["hours"]
        att, ag, rv = hh.get("attended", 0.0), hh.get("agent", 0.0), hh.get("review", 0.0)
        quiet = _days_since(p["last"], built)
        if name == "unattributed":
            grp = "nobody"
        elif p["core"]:
            grp = "core"
        elif quiet > 180:
            grp = "past"
        elif p["team"]:
            grp = "team"
        else:
            grp = "others"
        top_lanes = [k for k, _ in p["lanes"][:3]]
        top_kinds = [kinds.get(k, {}).get("label", k) for k, _ in p["kinds"][:3]]
        desc = p["role"] or ""
        if name == "unattributed":
            desc = ("Claude commits no rule could tie to a person: no pull request, no session that names one, no "
                    "person's merge that took them in.")
        work = (f"Mostly {', '.join(top_kinds)}" + (f"; lanes {', '.join(lane_names.get(k, k) for k in top_lanes)}"
                                                     if top_lanes else "") + ".") if top_kinds else ""
        c = p["commits"]
        facts = [["Attended hours", f"{H.hours_str(att + rv)} ({H.hours_str(rv)} of it reviewing)"],
                 ["Agent hours", H.hours_str(ag)],
                 ["Commits", ", ".join(f"{n:,} {MODE_WORDS.get(m, m)}" for m, n in c.items())],
                 ["Pull requests", f"{p['prsAuthored']} opened, {p['prsMerged']} merged, {p['reviews']} reviews"],
                 ["Active", f"{(p['first'] or '')[:10]} to {(p['last'] or '')[:10]}"],
                 ["Sittings", f"{p['sittings']:,} sittings, {p['agentSessions']:,} Claude sessions"]]
        if p["adds"] or p["dels"]:  # line counts only when the build read them (history_atlas.py without --no-churn)
            facts.insert(4, ["Lines", f"+{p['adds']:,} −{p['dels']:,}"])
        if p.get("how"):
            facts.append(["How credited", ", ".join(f"{k} {n}" for k, n in sorted(p["how"].items(), key=lambda x: -x[1]))])
        rec = v.add(pid, "person", name, f"bucket:people/{grp}",
                    d=(desc + (" " if desc and work else "") + work).strip(), f=facts,
                    m={"effort": round(att + ag + rv, 1), "attended": round(att + rv, 1), "agent": round(ag, 1),
                       "review": round(rv, 1), "commits": p["commitsTotal"], "prs": p["prsAuthored"],
                       "reviews": p["reviews"], "lines": p["adds"] + p["dels"]},
                    t=[(p["first"] or "")[:10], (p["last"] or "")[:10]] if p["first"] else None,
                    st="active" if quiet <= 30 else ("quiet" if quiet <= 180 else "past"),
                    tg=["core" if p["core"] else ("team" if p["team"] else "contributor")],
                    w=max(1.0, (att + ag + rv) ** 0.5))
        if top_lanes:
            v.rel(pid, "lanes", ["lane:" + k for k, _ in p["lanes"][:12]], reverse=False)
        if p["loops"]:
            v.rel(pid, "did", [k for k, _ in p["loops"][:12]], reverse=False)
        if p["dirs"]:
            v.rel(pid, "worked", ["d:" + k for k, _ in p["dirs"][:12]], reverse=False)

        # -- where the hours went
        where = v.bucket(pid, f"{name}/where", "Where the hours went", "group",
                         d="Attended and agent hours spread over the files each commit touched.")
        kb = v.bucket(where, f"{name}/kinds", "By kind of work", "group")
        for k, hrs in p["kinds"]:
            v.add(f"bucket:people/{name}/kind/{k}", "kind", f"{kinds.get(k, {}).get('label', k)} · {H.hours_str(hrs)}",
                  kb, m={"effort": hrs}, w=max(1.0, hrs ** 0.5))
        if p["lanes"]:
            lb = v.bucket(where, f"{name}/lanes", "By swim lane", "group")
            for k, hrs in p["lanes"]:
                b = v.add(f"bucket:people/{name}/lane/{k}", "lane", f"{lane_names.get(k, k)} · {H.hours_str(hrs)}", lb,
                          m={"effort": hrs}, w=max(1.0, hrs ** 0.5))
                b.setdefault("r", {})["lanes"] = ["lane:" + k]
        if p["loops"]:
            ob = v.bucket(where, f"{name}/loops", "By loop", "group")
            for k, hrs in p["loops"]:
                b = v.add(f"bucket:people/{name}/loop/{k}", "loop", f"{loop_names.get(k, k)} · {H.hours_str(hrs)}", ob,
                          m={"effort": hrs}, w=max(1.0, hrs ** 0.5))
                b.setdefault("r", {})["did"] = [k]
        if p["dirs"]:
            db = v.bucket(where, f"{name}/dirs", "By folder", "group")
            for k, hrs in p["dirs"]:
                v.add(f"bucket:people/{name}/dir/{k}", "dir", f"{k} · {H.hours_str(hrs)}", db, m={"effort": hrs},
                      path=k, w=max(1.0, hrs ** 0.5), r={"worked": ["d:" + k]})

        # -- year by year
        if p["months"]:
            yb = v.bucket(pid, f"{name}/years", "Year by year", "group")
            years: dict[str, list] = {}
            for mo, x in p["months"].items():
                years.setdefault(mo[:4], []).append((mo, x))
            for y, mos in sorted(years.items()):
                ytot = sum(x.get("attended", 0) + x.get("agent", 0) + x.get("review", 0) for _, x in mos)
                yid = v.add(f"bucket:people/{name}/y{y}", "year", f"{y} · {H.hours_str(ytot)}", yb, m={"effort": round(ytot, 1)},
                            t=[f"{y}-01-01", f"{y}-12-31"], w=max(1.0, ytot ** 0.5))
                for mo, x in mos:
                    tot = x.get("attended", 0) + x.get("agent", 0) + x.get("review", 0)
                    v.add(f"bucket:people/{name}/m{mo}", "month", f"{mo} · {H.hours_str(tot)}", f"bucket:people/{name}/y{y}",
                          m={"effort": round(tot, 1), "attended": x.get("attended", 0), "agent": x.get("agent", 0),
                             "review": x.get("review", 0), "commits": x.get("commits", 0)},
                          f=[["Attended", H.hours_str(x.get("attended", 0))], ["Agent", H.hours_str(x.get("agent", 0))],
                             ["Review", H.hours_str(x.get("review", 0))], ["Commits", str(int(x.get("commits", 0)))]],
                          t=[mo + "-01", mo + "-28"], r={"when": ["month:" + mo]}, w=max(1.0, tot ** 0.5))
                del yid

        # -- pull requests they opened
        mine = prs_by_author.get(name, [])
        if mine:
            pb = v.bucket(pid, f"{name}/prs", f"Pull requests ({len(mine)})", "group")
            by_year: dict[str, list] = {}
            for pr in mine:
                by_year.setdefault((pr.get("created") or "????")[:4], []).append(pr)
            for y, lst in sorted(by_year.items()):
                parent = pb if len(by_year) == 1 else v.bucket(pb, f"{name}/prs/{y}", f"{y} ({len(lst)})", "group")
                for pr in lst:
                    _pr_record(v, pr, parent, lane_names)

        # -- reviews given
        if p["reviewedFor"]:
            rb = v.bucket(pid, f"{name}/reviews", f"Reviews given ({p['reviews']})", "group")
            for other, n in p["reviewedFor"]:
                if other in known:
                    v.add(f"bucket:people/{name}/rev/{other}", "reviewee", f"{other} · {int(n)} reviews", rb,
                          m={"reviews": n}, r={"reviewed": [H.person_id(other)]}, w=max(1.0, n ** 0.5))

        # -- rhythm (UTC)
        if any(p["hoursOfDay"]):
            hod = p["hoursOfDay"]
            peak = max(range(24), key=lambda i: hod[i])
            wd = p["weekday"]
            days = "Mon Tue Wed Thu Fri Sat Sun".split()
            rec["f"].append(["Rhythm (UTC)", f"most commits at {peak:02d}:00; busiest day {days[max(range(7), key=lambda i: wd[i])]}"])
        del rec

    # PRs no known person opened (bots, deleted accounts) hang under Not attributed
    orphans = [pr for a, lst in prs_by_author.items() if a not in known for pr in lst]
    if orphans:
        ob = v.bucket("bucket:people/nobody", "orphan-prs", f"Pull requests by others ({len(orphans)})", "group")
        for pr in orphans:
            _pr_record(v, pr, ob, lane_names)

    # -- lenses (VIEWS.md section 7)
    lz, by = L["lenses"], L["lensBy"]
    eff = dict(lz.get("effort", {}))
    commits = dict(lz.get("commits", {}))
    eff_by = dict(by.get("effort", {}))
    com_by = dict(by.get("commits", {}))
    for k, x in h["lanes"].items():
        eff["lane:" + k] = x["h"]
        eff_by["lane:" + k] = {H.person_id(p): hrs for p, hrs in x["by"].items()}
        commits["lane:" + k] = x["commits"]
    for k, x in h["loops"].items():
        eff[k] = x["h"]
        eff_by[k] = {H.person_id(p): hrs for p, hrs in x["by"].items()}
        commits[k] = x["commits"]
    for k, x in h["areas"].items():
        eff[k] = x["h"]
        eff_by[k] = {H.person_id(p): hrs for p, hrs in x["by"].items()}
    for p in h["people"]:
        hh = p["hours"]
        eff[H.person_id(p["name"])] = round(hh.get("attended", 0) + hh.get("agent", 0) + hh.get("review", 0), 1)
        commits[H.person_id(p["name"])] = p["commitsTotal"]
    v.lens_add("effort-hours", "Effort (hours, by person)", eff, unit="h", rollup="none", scale="sqrt", by=eff_by,
               src="history_atlas.py: attended + agent + review hours spread over files (HISTORY.md)")
    v.lens_add("commits", "Commits (by person)", commits, unit="commits", rollup="none", scale="sqrt", by=com_by,
               src="history_atlas.py: commits that touched the path")
    v.lens_add("contributors", "Contributors", lz.get("people", {}), unit="people", rollup="none", scale="linear",
               src="history_atlas.py: people with effort on the path")
    v.lens_add("bus-factor", "Bus factor", lz.get("busfactor", {}), unit="people", rollup="none", scale="linear",
               src="history_atlas.py: fewest people holding half the path's effort")
    v.lens_add("top-contributor", "Top contributor", {k: "P:" + x for k, x in lz.get("top", {}).items()},
               kind="category", rollup="share", src="history_atlas.py: the person with the most effort on the path")
    v.lens_add("last-touched-by", "Last touched by", {k: "P:" + x for k, x in lz.get("lastwho", {}).items() if x},
               kind="category", rollup="share", src="history_atlas.py: the person behind the newest commit")
    # a reviewer or author with no commits (a bot, a guest) has no record: the PR card's facts still name them
    for rec in v.records.values():
        for name in ("by", "reviewedBy"):
            lst = (rec.get("r") or {}).get(name)
            if lst and any(x not in v.records for x in lst):
                kept = [x for x in lst if x in v.records]
                if kept:
                    rec["r"][name] = kept
                else:
                    del rec["r"][name]
    return v


def _pr_record(v, pr, parent, lane_names):
    n = pr["n"]
    title = pr.get("title") or ""
    facts = [["State", pr["state"]], ["Opened", (pr.get("created") or "")[:10]]]
    if pr.get("merged"):
        facts.append(["Merged", f"{pr['merged'][:10]} by {pr.get('mergedBy') or '?'} after {pr.get('days')} days"])
    if pr.get("requested"):
        facts.append(["Requested by", pr["requested"]])
    if pr.get("reviewers"):
        facts.append(["Reviewers", ", ".join(pr["reviewers"])])
    facts.append(["Size", f"+{pr.get('adds') or 0:,} −{pr.get('dels') or 0:,} in {pr.get('files') or 0} files, "
                          f"{pr.get('commits') or 0} commits"])
    if pr.get("head"):
        facts.append(["Branch", f"{pr['head']} → {pr.get('base')}"])
    if pr.get("lanes"):
        facts.append(["Lanes", ", ".join(lane_names.get(k, k) for k in pr["lanes"])])
    end = (pr.get("merged") or pr.get("closed") or pr.get("created") or "")[:10]
    who = [H.person_id(x) for x in [pr.get("author"), pr.get("mergedBy")] if x]
    rec = v.add(f"pr:{n}", "pr", f"#{n} {title}"[:90], parent, d=title, f=facts,
                t=[(pr.get("created") or "")[:10], end] if pr.get("created") else None,
                st=pr["state"], who=list(dict.fromkeys(who)),
                url=f"https://github.com/froglet-studio/cosmic-shore/pull/{n}",
                m={"adds": pr.get("adds") or 0, "dels": pr.get("dels") or 0, "files": pr.get("files") or 0,
                   "days": pr.get("days") or 0},
                tg=[(pr.get("head") or "").split("/")[0]] if pr.get("head") else None)
    r = {}
    if who:
        r["by"] = list(dict.fromkeys(who))
    if pr.get("reviewers"):
        r["reviewedBy"] = [H.person_id(x) for x in pr["reviewers"]]
    if pr.get("lanes"):
        r["lanes"] = ["lane:" + k for k in pr["lanes"]]
    if r:
        rec["r"] = r
