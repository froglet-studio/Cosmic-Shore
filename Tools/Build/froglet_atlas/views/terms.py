"""Terms view: the atlas's own words (Docs/LoopAtlas/glossary.yaml) and the loop ladder's (model/vocabulary.yaml).

terms > groups (Finding your way, What a view is made of, How work moves, Workbenches, Building on the atlas, Game
words) > each term, with where it lives and the terms it points to ; terms > The loop ladder > layers, tiers (Pulse to
Era), drivers, handoffs. A term that names a game thing (vessel, element) is related to that thing's view.
"""
import froglet_atlas as fa
from froglet_atlas import glossary

# glossary term id -> the node the term is about, where a view holds one
ABOUT = {"vessel": "fleet", "element": "fleet", "ability": "fleet", "game-card": "games", "skill": "tools",
         "tool": "tools", "loop-atlas": "L:era", "code-atlas": "code"}


def build(ctx):
    g = glossary.load(ctx.repo / "Docs/LoopAtlas/glossary.yaml")
    v = fa.View("terms", "Terms", "terms", order=200, root_name="The atlas's words",
                blurb="Every word the atlas, its workbenches, docs and tools use, what it means and where it lives.",
                kinds={"term": {"label": "Term", "color": "#4fc1c6"}, "group": {"label": "Group"},
                       "layer": {"label": "Layer", "color": "#f7c948"}, "tier": {"label": "Loop tier",
                                                                                 "color": "#a978f2"},
                       "driver": {"label": "Driver", "color": "#e478c0"}, "handoff": {"label": "Handoff",
                                                                                      "color": "#58b4f0"}},
                rels={"see": "See also", "about": "About", "docs": "Docs"},
                src=["Docs/LoopAtlas/glossary.yaml", "Docs/LoopAtlas/model/vocabulary.yaml"], color="#4fc1c6")
    names = {t["id"]: t["term"] for t in g["terms"]}
    for grp in g["groups"]:
        v.add(f"bucket:terms/{grp['id']}", "group", grp["name"], "terms", d=grp.get("is"))
    for t in g["terms"]:
        tid = f"term:{t['id']}"
        facts = []
        if t.get("code"):
            facts.append(["Where it lives", " ".join(str(t["code"]).split())])
        if t.get("aka"):
            facts.append(["Also known as", ", ".join(t["aka"])])
        for phrase, instead in t.get("avoid") or []:
            facts.append(["Avoid", f"\"{phrase}\": say \"{instead}\""])
        v.add(tid, "term", t["term"], f"bucket:terms/{t['group']}", d=" ".join(str(t["is"]).split()), f=facts,
              tg=[t["id"]] + list(t.get("aka") or []), src="Docs/LoopAtlas/glossary.yaml",
              path="Docs/LoopAtlas/GLOSSARY.md")
    for t in g["terms"]:
        see = [f"term:{s}" for s in t.get("see") or [] if s in names]
        if see:
            v.rel(f"term:{t['id']}", "see", see, reverse=False)
        if t["id"] in ABOUT:
            v.rel(f"term:{t['id']}", "about", ABOUT[t["id"]], reverse=False)
    voc = ctx.yaml("Docs/LoopAtlas/model/vocabulary.yaml", default={}) or {}
    v.add("bucket:terms/ladder", "group", "The loop ladder", "terms",
          d="The words every loop of the Loop Atlas uses, from model/vocabulary.yaml: layers, the eight tiers, drivers "
            "and handoffs.")
    for key, kind, label in (("layers", "layer", "Layers"), ("tiers", "tier", "Tiers"), ("drivers", "driver", "Drivers"),
                             ("handoffs", "handoff", "Handoffs")):
        items = voc.get(key) or []
        if not items:
            continue
        gid = v.bucket("bucket:terms/ladder", key, label)
        for it in items:
            if not isinstance(it, dict):
                continue
            name = it.get("name") or it.get("term") or it.get("n") or str(it.get("id"))
            facts = []
            if it.get("span"):
                facts.append(["Timescale (s)", f"{it['span'][0]} to {it['span'][1]}"])
            if it.get("ask"):
                facts.append(["Asks", it["ask"]])
            v.add(f"term:{key}/{it.get('id')}", kind, name, gid, d=" ".join(str(it.get("is") or it.get("d") or "").split())
                  or None, f=facts, src="Docs/LoopAtlas/model/vocabulary.yaml", tg=[str(it.get("id"))])
    return v
