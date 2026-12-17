"""Canon view: the laws Cosmic Shore answers to, where the game departs from them, and the checks that find it.

Reads Docs/Canon/ (laws.yaml, findings.yaml, grammar.yaml, faction-work.yaml; README.md says how they are made) and
runs the checks in froglet_atlas/canon.py. Every law relates to the ledger rules it abstracts (`abstracts`), its dated
sources in any medium (`cites`) and what it applies to (`governs`, so each of those cards shows the law under
"Canon"). Every finding sits on the Proposed layer, `breaks` its law, `cites` its evidence and is pinned to the cards
it is about (`riskTo`: a red triangle on their rim; a question uses `questionOf`: a "?" ring). The grammar and
faction-work tables are drawn as their own containers so a verdict can be seen beside the ability or faction it judges.
Lens `canon-tension`: per card, its findings weighted by severity (high 3, medium 2, low 1).
"""
import froglet_atlas as fa
from froglet_atlas import canon as cn

LAYER = {"canon": "now", "planned": "plan", "proposed": "x"}
SEV = {"high": 3, "medium": 2, "low": 1}
VERDICT_COLOR = {"ok": "#5bd38a", "off": "#ff6b6b", "mixed": "#f7c948", "crossed": "#ff3d7f", "none": "#7a8699",
                 "special": "#6c8cff", "stale": "#f39a4f"}
KIND_NAME = {"inconsistency": "Inconsistencies", "gap": "Gaps", "drift": "Drift", "stale": "Out of date",
             "question": "Questions", "duplicate": "Said twice"}
DOMAIN_COLOR = {"Ruby": "#e0475b", "Gold": "#f2c14e", "Jade": "#3fbf8f"}


def _span(dates):
    ds = sorted(str(d) for d in dates if d)
    return [ds[0], ds[-1]] if ds else None


def build(ctx):
    c = cn.load(ctx.path("Docs/Canon"))
    v = fa.View("canon", "Canon", "canon", order=13, root_name="The canon of Cosmic Shore", root_kind="canon",
                blurb="The laws every part of the game answers to, each abstracted from the places it was said (repo, "
                      "ledger, lore, Notion, Drive, Figma, FigJam) with dates; the places the game departs from them; "
                      "and the checks that find those departures again.",
                kinds={"canon": {"label": "Canon"}, "section": {"label": "Part"}, "theme": {"label": "Theme"},
                       "law": {"label": "Law", "color": "#f2c14e"}, "finding": {"label": "Finding", "color": "#ff6b6b"},
                       "check": {"label": "Check", "color": "#6c8cff"}, "cell": {"label": "Grammar verdict"},
                       "element": {"label": "Element"}, "faction": {"label": "Faction type (2025 board)"},
                       "domain": {"label": "Domain"}, "group": {"label": "Group"}},
                status={**VERDICT_COLOR, "high": "#ff3d7f", "medium": "#f39a4f", "low": "#9aa7b8",
                        "kept": "#5bd38a", "renamed": "#f7c948", "dropped": "#ff6b6b", "new": "#6c8cff",
                        "clean": "#5bd38a", "known": "#f7c948", "fresh": "#ff3d7f"},
                rels={"abstracts": "Abstracts these rules", "cites": "Sources", "governs": "Governs",
                      "breaks": "Departs from", "riskTo": "Found in", "questionOf": "Asked of", "tests": "Tests",
                      "same": "Judges"},
                lens="canon-tension", src=["Docs/Canon/"], color="#f2c14e")
    laws = {x["id"]: x for x in c["laws"]}
    v.records["canon"]["body"] = ctx.read("Docs/Canon/README.md", "")

    # ---- laws, grouped by theme
    v.add("canon:laws", "section", "Laws", "canon",
          d="Each law is the one sentence several existing rules turn out to be instances of, said once so it can be "
            "applied where nobody has said it yet.")
    for law in c["laws"]:
        theme = v.bucket("canon:laws", fa.slug(law.get("theme", "other")), law.get("theme", "Other"), k="theme")
        srcs = law.get("sources") or []
        body = [f"**{law['law']}**", "", f"*Why.* {law.get('why', '')}", "", "**Sources**"]
        body += [f"- {s.get('at')} · `{s['id']}`: {s.get('says', '')}" for s in srcs]
        v.add(law["id"], "law", law["name"], theme, d=law["law"], body="\n".join(body), ly=LAYER.get(law.get("layer")),
              st=law.get("authority"), t=_span(s.get("at") for s in srcs),
              f=[["Authority", law.get("authority")], ["Layer", law.get("layer")], ["Sources", len(srcs)],
                 ["Abstracts", len(law.get("abstracts") or [])], ["Check", law.get("check") or "read by hand"]],
              tg=["law", law.get("theme", "")], src="Docs/Canon/laws.yaml")
        v.rel(law["id"], "abstracts", list(law.get("abstracts") or []))
        v.rel(law["id"], "cites", [s["id"] for s in srcs])
        v.rel(law["id"], "governs", list(law.get("governs") or []))

    # ---- findings, grouped by kind
    v.add("canon:findings", "section", "Findings", "canon", ly="x",
          d="Where the game departs from its canon, found by reading every medium against every other. Insights "
            "waiting for an owner: never a decision.")
    tension: dict[str, int] = {}
    for f in c["findings"]:
        grp = v.bucket("canon:findings", f["kind"], KIND_NAME.get(f["kind"], f["kind"]), k="group", ly="x")
        ev = f.get("evidence") or []
        body = [f.get("says", ""), "", "**Evidence**"]
        body += [f"- {e.get('at')} · `{e['id']}`: {e.get('says', '')}" for e in ev]
        if f.get("suggest"):
            body += ["", f"**Suggested.** {f['suggest']}"]
        res = f.get("resolution") or {}
        if res:
            body += ["", f"**{res.get('state', 'met').capitalize()} {res.get('at', '')}.** {res.get('note', '')}"
                     + (f" PRs: {', '.join('#' + str(n) for n in res.get('prs') or [])}." if res.get("prs") else "")]
        v.add(f["id"], "finding", f["title"], grp, d=f.get("says"), body="\n".join(body), ly="x",
              st="met" if res.get("state") == "met" else f["severity"],
              t=_span(e.get("at") for e in ev),
              f=[["Departs from", laws.get(f["law"], {}).get("name", f["law"]), f["law"]], ["Kind", f["kind"]],
                 ["Severity", f["severity"]], ["Evidence", len(ev)], ["Check", f.get("check") or "found by reading"]],
              tg=["finding", f["kind"], f["severity"]], src="Docs/Canon/findings.yaml")
        v.rel(f["id"], "breaks", f["law"])
        v.rel(f["id"], "cites", [e["id"] for e in ev])
        v.rel(f["id"], "questionOf" if f["kind"] == "question" else "riskTo", list(f.get("targets") or []))
        weight = 0 if res.get("state") == "met" else SEV.get(f["severity"], 1)  # a met finding stops weighing on its cards
        for t in f.get("targets") or []:
            tension[t] = tension.get(t, 0) + weight
        tension[f["id"]] = weight

    # ---- checks, with what they found
    v.add("canon:checks", "section", "Checks", "canon",
          d="`python3 Tools/Build/froglet_atlas canon` runs these. An observation a finding carries is known; one no "
            "finding carries is new (`--strict` fails on it).")
    results = cn.run_checks(c, ctx.repo)
    for cid, obs in results.items():
        fresh = [o for o in obs if not o["finding"]]
        body = [cn.CHECKS[cid], ""] + [f"- {'NEW ' if not o['finding'] else ''}`{o['target']}`: {o['text']}"
                                       + (f" ({o['finding']})" if o["finding"] else "") for o in obs]
        v.add(f"canon:check/{cid}", "check", cid, "canon:checks", d=cn.CHECKS[cid], body="\n".join(body),
              st="fresh" if fresh else ("known" if obs else "clean"), m={"observations": len(obs), "new": len(fresh)},
              f=[["Observations", len(obs)], ["Carried by findings", len(obs) - len(fresh)], ["New", len(fresh)]],
              tg=["check"], src="Tools/Build/froglet_atlas/canon.py")
        v.rel(f"canon:check/{cid}", "tests", [x["id"] for x in c["laws"] if x.get("check") == cid])

    # ---- the element grammar, a verdict per ability slot
    g = c["grammar"]
    v.add("canon:grammar", "section", "Element grammar", "canon", d="What each element means on every hull, and each "
          "ability slot's verdict against it (Docs/Canon/grammar.yaml).",
          f=[[el, f"{x['reads']}: {x['is']}"] for el, x in (g.get("grammar") or {}).items()])
    for cell in g.get("cells") or []:
        el = cell["element"]
        eb = v.bucket("canon:grammar", el, f"{el}: {g['grammar'][el]['reads']}", k="element")
        cid = f"canon:grammar/{cell['vessel']}/{el}"
        v.add(cid, "cell", f"{cell['vessel']} · {cell.get('ability', '')}", eb, st=cell["verdict"],
              d=cell.get("note") or cell.get("seen"),
              f=[["Verdict", cell["verdict"]], ["Reads as", cell.get("reads")], ["Codex says", cell.get("seen")]],
              tg=["grammar", cell["verdict"], el], src="Docs/Canon/grammar.yaml")
        v.rel(cid, "same", f"A:{cell['vessel']}/{el}", reverse=False)
        if "law:element-grammar" in laws:
            v.rel("law:element-grammar", "governs", f"A:{cell['vessel']}/{el}")

    # ---- faction work from the 2025 board
    fw = c["factions"]
    board, flow = fw.get("board"), fw.get("flow")
    v.add("canon:factions", "section", "Faction work", "canon",
          d="What each faction type does, decides, trades and is known for, from the 2025 board, beside today's lore.",
          t=_span(fw.get("authored") or []), f=[["Board", board], ["Authored", " to ".join(fw.get("authored") or [])]])
    for dname, dom in (fw.get("domains") or {}).items():
        db = v.bucket("canon:factions", fa.slug(dname), dname, k="domain")
        v.records[db]["d"] = "; ".join(f"{k}: {x}" for k, x in dom.items() if isinstance(x, str))
    for t in fw.get("types") or []:
        parent = v.bucket("canon:factions", fa.slug(t.get("domain") or "unaligned"), t.get("domain") or "Unaligned",
                          k="domain")
        tid = f"canon:faction/{fa.slug(t['type'])}"
        v.add(tid, "faction", t["type"] + (f" (now {t['now']})" if t.get("now") and t["now"] != t["type"] else ""),
              parent, st=t["status"], d=t.get("decides"),
              f=[["Status", t["status"]], ["Decides", t.get("decides")], ["In cells", t.get("cells")],
                 ["Trades", "; ".join(t.get("trades") or [])], ["Key events", "; ".join(t.get("events") or [])],
                 ["Words", ", ".join(t.get("lexicon") or [])]],
              tg=["faction", t["status"]], src="Docs/Canon/faction-work.yaml")
        if t.get("now"):
            v.rel(tid, "same", f"lore:faction-type-{t['now'].lower()}", reverse=False)
            if "law:faction-is-its-work" in laws:
                v.rel("law:faction-is-its-work", "governs", f"lore:faction-type-{t['now'].lower()}")
        if t.get("node") and flow:
            v.rel(tid, "cites", [f"{flow}/{t['node']}", board])

    v.records["canon"]["f"] = [["Laws", len(c["laws"])], ["Findings", len(c["findings"])],
                               ["Grammar verdicts", len(g.get("cells") or [])],
                               ["New departures", sum(1 for o in sum(results.values(), []) if not o["finding"])]]
    v.lens_add("canon-tension", "Canon tension", tension, unit="severity", src="Docs/Canon/findings.yaml")
    return v
