"""Onboarding view: every concept and fact needed to understand Cosmic Shore, each pointing at what to understand first.

onboarding (form `ladder`) > every concept and fact, in rows: the bottom row needs nothing, each row above needs
something below it. A `needs` relation (reverse `neededBy`) is the prerequisite edge, drawn as an arrow down to it.
A concept's card holds its description (what it is, what it does, how to use it), its examples, its test (five
questions drawn from its generators; all five right is a pass) and the people who passed it. Read from
Docs/Onboarding/concepts.yaml; question tables from the Fleet and Games views, the glossary and the loop vocabulary.
"""
import froglet_atlas as fa
from froglet_atlas import onboarding as ob


def build(ctx):
    data = ob.load(ctx.repo / ob.SRC)
    concepts = data["concepts"]
    tables = dict(data.get("tables") or {})
    tables.update(ob.built_tables(ctx, concepts))
    problems = ob.check(data, tables)
    if problems:
        raise ValueError("Docs/Onboarding/concepts.yaml: " + "; ".join(problems[:8]))
    subjects = {s["id"]: s for s in data["subjects"]}
    kinds = {}
    for s in data["subjects"]:
        kinds[s["id"]] = {"label": f"Concept · {s['name']}", "color": s["color"], "shape": "circle"}
        kinds[s["id"] + "-fact"] = {"label": f"Fact · {s['name']}", "color": s["color"], "shape": "page"}
    v = fa.View("onboarding", "Onboarding", "onboarding", order=11, root_name="Understand Cosmic Shore",
                blurb="Every concept and fact you need to understand the game and the studio. An arrow points from each "
                      "one to what you need to understand first; start at the bottom row. Pass a concept's test (five "
                      "random questions, all five right) and your profile keeps it.",
                kinds=kinds, rels={"needs": "Understand first", "neededBy": "Unlocks", "docs": "Source"},
                src=[ob.SRC, "Docs/LoopAtlas/glossary.yaml", "Docs/LoopAtlas/model/vocabulary.yaml",
                     "Docs/FleetCodex/abilities.json", "Assets/Resources/ElementalAbilityMaps/",
                     "Assets/_SO_Assets/Games/"], color="#5bd38a")
    root = v.get("onboarding")
    root["form"] = "ladder"
    root["d"] = ("Every concept and fact needed to understand Cosmic Shore and how Froglet builds it. The bottom row needs "
                 "nothing; every arrow points down to something to understand first.")
    depth = ob.depths(concepts)
    used = set()
    for c in concepts:
        for g in c.get("test") or []:
            if g.get("table"):
                used.add(g["table"])
    for c in sorted(concepts, key=lambda c: (depth[c["id"]], c["subject"], c["name"])):
        fact = c.get("kind") == "fact"
        s = subjects[c["subject"]]
        quiz = {"kind": "fact" if fact else "concept", "subject": s["name"], "row": depth[c["id"]]}
        facts = [["Subject", s["name"]], ["Row", str(depth[c["id"]] + 1)]]
        if not fact:
            n = sum(ob.capacity(g, tables) for g in c["test"])
            quiz.update({"does": _one(c["does"]), "use": _one(c["use"]), "ex": [_one(e) for e in c["examples"]],
                         "gen": c["test"], "pass": ob.PASS_N})
            facts.append(["Questions it can ask", f"{n:,}" if n < 20000 else "20,000 or more"])
        v.add(f"learn:{c['id']}", c["subject"] + ("-fact" if fact else ""), c["name"], "onboarding",
              d=_one(c["what"]), f=facts, quiz=quiz, src=c["src"], tg=[c["id"], s["name"]],
              m={"row": depth[c["id"]] + 1}, path=c["src"] if not c["src"].endswith("/") else None)
    for c in concepts:
        if c.get("needs"):
            v.rel(f"learn:{c['id']}", "needs", [f"learn:{n}" for n in c["needs"]])
    # the tables the tests draw from ride on the root record, once
    root["quiz"] = {"tables": {k: tables[k] for k in sorted(used)}, "pass": ob.PASS_N}
    return v


def _one(text) -> str:
    return " ".join(str(text).split())
