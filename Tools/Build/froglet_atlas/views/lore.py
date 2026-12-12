"""Lore view: Cosmic Shore's canon, from Docs/Lore (world, factions, places) and the shipped pilots.

lore > The world (the ideas everything stands on, drawn as a web: each idea linked to the ideas it names; the story's
       characters among them)
     > Ruby / Gold / Jade (the domains) > faction type > founding faction > its pilots; faction types are linked by
       their trades ("Trades with", "Preys on", from the 2025 board)
     > Places > each pilot's home, with the pilots who live there
     > Proposed lore (items.yaml ideas in the `lore` area: speculation, drawn dashed, never canon)
     > Open questions (canon that disagrees with itself, found by Tools/Build/lore.py; pinned to the rim of what it
       concerns)

Pilots come from Docs/Pilots/art/scenes/people.json (what the game shows); everything else from the YAML. Ids are
`lore:<lore id>` and `lore:pilot/<word>`; a pilot links to its callsign (`pilot:<CALLSIGN>` in the fleet view).
"""
import collections
import json
import sys

import froglet_atlas as fa

sys.path.insert(0, str(fa.REPO / "Tools" / "Build"))
import lore as L  # noqa: E402

LAYER = {"canon": "now", "planned": "plan", "proposed": "prop"}
DOMAIN_COLOR = {"Ruby": "#e0465a", "Gold": "#e8b83a", "Jade": "#2fbf8f"}
PREVIEWS = fa.ATLAS / "previews-out" / "index.json"


def build(ctx):
    v = fa.View("lore", "Lore", "lore", order=26, root_name="The world of Cosmic Shore",
                blurb="Canon from Docs/Lore and the pilots the game ships: the world's ideas, the domains and their "
                      "factions, places, and every pilot's story. Proposed lore is dashed; questions sit on the rim.",
                kinds={"concept": {"label": "Idea", "color": "#a978f2", "shape": "page"},
                       "domain": {"label": "Domain", "color": "#9aa7b8"},
                       "faction-type": {"label": "Faction type", "color": "#58b4f0"},
                       "faction": {"label": "Faction", "color": "#4fc1c6", "shape": "page"},
                       "place": {"label": "Place", "color": "#7fd47f", "shape": "page"},
                       "pilot": {"label": "Pilot", "color": "#f2a65a", "shape": "pill"},
                       "person": {"label": "Character", "color": "#f07fb4", "shape": "pill"},
                       "idea": {"label": "Proposed lore", "color": "#c45cff", "shape": "spark"},
                       "question": {"label": "Open question", "color": "#9aa7b8", "shape": "question"},
                       "group": {"label": "Group"}},
                status={"starter": "#99ff80"},
                rels={"refs": "Names", "feeds": "Feeds", "fedBy": "Fed by", "in": "In", "holds": "Holds", "home": "Home", "homeOf": "Home of",
                      "sight": "Callsign", "shownIn": "Shown in", "questions": "Open questions",
                      "questionOf": "About", "tradesWith": "Trades with", "tradedWithBy": "Traded with by",
                      "preysOn": "Preys on", "preyedOnBy": "Preyed on by"},
                src=["Docs/Lore", "Docs/Pilots/art/scenes/people.json"])
    entries = L.all_entries()
    if not entries:
        return v
    pv = json.loads(PREVIEWS.read_text()) if PREVIEWS.exists() else {}
    ids = {e["id"]: e for e in entries}

    def lid(i):
        return "lore:" + i

    def common(e):
        return dict(d=e.get("summary"), ly=LAYER.get(e.get("layer"), "now"), path="Docs/Lore",
                    tg=[e["name"], e.get("kind", "")])

    def more(e):
        """Facts every entry may carry: what lore inferred, its questions (answered or open), its outside sources."""
        out = []
        if e.get("inferred"):
            out.append(["Inferred by lore", e["inferred"]])
        for q in e.get("questions", []) or []:
            if q.get("answer"):
                out.append([f"Answered: {q['q']}", q["answer"] + (f" ({q['by']})" if q.get("by") else "")])
            else:
                out.append([f"Open question: {q['q']}", q.get("note", "Not answered yet.")])
        for c in e.get("cites", []) or []:
            if isinstance(c, dict):
                out.append(["Cites", f"{c.get('id')} ({c.get('at', '')}): {c.get('says', '')}"])
            else:
                out.append(["Cites", str(c)])
        return out

    # the world: a web of ideas
    world = v.bucket("lore", "world", "The world", d="The ideas every story, pilot, faction and place stands on.",
                     form="web")
    for e in entries:
        if e["kind"] in ("concept", "era", "event", "thing", "person"):
            facts = [["Sources", ", ".join(e.get("sources", []))]] + more(e)
            v.add(lid(e["id"]), "person" if e["kind"] == "person" else "concept", e["name"], world, f=facts,
                  **common(e))
    # domains > types > factions
    cat = L.catalog()
    for dom in ("Ruby", "Gold", "Jade"):
        v.add(f"lore:domain/{dom}", "domain", f"{dom}: {L.DOMAIN_WORD[dom]}", "lore",
              d=f"The {dom} domain ({L.DOMAIN_WORD[dom]}) and its faction types.")
    for e in entries:
        if e["kind"] == "faction-type":
            facts = [["Domain", e.get("domain", "")]]
            for key, word in (("trades_with", "Trades with"), ("preys_on", "Preys on")):
                for t in e.get(key, []) or []:
                    other = ids.get(t["to"], {}).get("name", t["to"])
                    facts.append([f"{word} {other}", t["does"] + (f" ({t['layer']})" if t.get("layer") else "")
                                  + (f" Inferred: {t['inferred']}" if t.get("inferred") else "")
                                  + f" [{t.get('source', '')}]"])
            v.add(lid(e["id"]), "faction-type", e["name"], f"lore:domain/{e.get('domain', 'Jade')}",
                  f=facts + more(e), **common(e))
    for e in entries:
        if e["kind"] == "faction":
            parent = lid("faction-type-" + L.slug(e.get("type", "")))
            facts = [["Type", cat.get(e.get("type"), {}).get("name", e.get("type", ""))], ["Domain", e.get("domain", "")]]
            for w in e.get("also", []):
                facts.append(["Also told", w["line"]])
            v.add(lid(e["id"]), "faction", e["name"], parent if v.has(parent) else "lore", f=facts, **common(e))
    # places
    places = v.bucket("lore", "places", "Places", d="Every pilot's home, shown by the stories set there.")
    for e in entries:
        if e["kind"] == "place":
            facts = [["Seen", w["line"]] for w in e.get("seen", [])] + more(e)
            v.add(lid(e["id"]), "place", e["name"], places, f=facts, **common(e))
    # links between lore entries
    for e in entries:
        refs = [lid(r) for r in e.get("refs", []) or [] if r in ids and v.has(lid(r))]
        if refs and v.has(lid(e["id"])):
            v.rel(lid(e["id"]), "refs", refs, reverse=False)
        # `feeds`: this idea sends players or pilots into another (Tumult's pilots into the crew); a cyan arrow
        feeds = [lid(r) for r in e.get("feeds", []) or [] if r in ids and v.has(lid(r))]
        if feeds and v.has(lid(e["id"])):
            v.rel(lid(e["id"]), "feeds", feeds)
        # trades between faction types (finding:faction-trades): drawn both ways so each side sees the other
        for key, fwd, back in (("trades_with", "tradesWith", "tradedWithBy"), ("preys_on", "preysOn", "preyedOnBy")):
            for t in e.get(key, []) or []:
                a, b = lid(e["id"]), lid(t["to"])
                if v.has(a) and v.has(b):
                    v.rel(a, fwd, b, reverse=False)
                    v.rel(b, back, a, reverse=False)
        shown = []
        for t in e.get("shown_in", []) or []:
            shown.append(t if L.ATLAS_ID.match(t) else fa.file_id(t))
        if shown and v.has(lid(e["id"])):
            v.rel(lid(e["id"]), "shownIn", shown, reverse=False)
            v.records[lid(e["id"])]["x"] = shown
    # pilots, under their faction
    ppl = L.people()
    for word, p in ppl.items():
        fid = lid("faction-" + L.slug(p["faction"][1]))
        pid = f"lore:pilot/{word}"
        story = "\n\n".join(p.get("story", []))
        facts = [["Callsign", p["callsign"]], ["Heritage", " and ".join(p.get("species", [])) + ", and human"],
                 ["Faction", f"{p['faction'][1]} ({p['faction'][0]})"], ["Home", p.get("home", "")],
                 ["In every starter crew", "yes" if p.get("starter") else "no"]]
        thumb = pv.get(f"pilot:{word}") or {}
        v.add(pid, "pilot", f"{p['given']} {p['family']}", fid if v.has(fid) else "lore", d=story, f=facts,
              st="starter" if p.get("starter") else None, path="Docs/Pilots/art/scenes/people.json",
              tg=[word, p["callsign"], p["given"], p["family"]] + p.get("species", []), img=thumb.get("img"),
              big=thumb.get("big"),
              x=[f"pilot:{p['callsign'].title()}"] if p.get("callsign") else None)
        v.rel(pid, "sight", f"pilot:{p['callsign'].title()}", reverse=False)
        home = lid("place-" + L.slug(p.get("home", "")))
        if v.has(home):
            v.rel(pid, "home", home, reverse=False)
            v.rel(home, "homeOf", pid, reverse=False)
    for rec in v.records.values():
        if rec.get("k") in ("faction", "place", "faction-type"):
            n = len(rec.get("c", [])) if rec["k"] != "place" else len((rec.get("r") or {}).get("homeOf", []))
            rec.setdefault("m", {})["pilots"] = n
    # proposed lore from items.yaml (the steward applies workbench requests there, area `lore`)
    try:
        import yaml
        items = (yaml.safe_load((fa.ATLAS / "model" / "items.yaml").read_text()) or {}).get("items", [])
    except Exception:  # noqa: BLE001
        items = []
    mine = [it for it in items if it.get("area") == "lore"]
    if mine:
        prop = v.bucket("lore", "proposed", "Proposed lore", d="Speculation and planned canon, from the lore workbench.")
        for it in mine:
            ly = {"x": "prop", "plan": "plan", "now": "now"}.get(it.get("in"), "prop")
            v.add(f"lore:idea/{it['id']}", "idea", it.get("name", it["id"]), prop, d=it.get("note") or it.get("is"),
                  ly=ly, path="Docs/LoopAtlas/model/items.yaml", x=[f"I:{it['id']}"])
            on = it.get("on")
            if on and v.has(on):
                v.rel(f"lore:idea/{it['id']}", "refs", on, reverse=False)
    # open questions: canon that disagrees with itself
    qs = L.questions()
    if qs:
        qb = v.bucket("lore", "questions", "Open questions", d="Places where canon disagrees with itself "
                      "(Tools/Build/lore.py questions). Each one is pinned to the rim of what it is about.")
        for i, (about, text) in enumerate(qs):
            qid = f"lore:question/{i}"
            v.add(qid, "question", text[:80], qb, d=text, path="Docs/Pilots/art/scenes/people.json")
            target = lid(about) if not about.startswith("pilot/") else f"lore:{about}"
            if v.has(target):
                v.rel(qid, "questionOf", target, reverse=False)
                v.rel(target, "questions", qid, reverse=False)
    # places group by whose home they are: the domain most of their pilots answer to (a place where two domains share
    # the pilots is named for both), so the map of homes reads as a map of the three domains
    R = v.records
    pb = "bucket:lore/places"

    def domain_of(i):
        while i and not i.startswith("lore:domain/"):
            i = R.get(i, {}).get("p")
        return i.split("/", 1)[1] if i else None
    if pb in R:
        for pl in list(R[pb].get("c", [])):
            if R.get(pl, {}).get("k") != "place":
                continue
            ds = collections.Counter(d for d in map(domain_of, (R[pl].get("r") or {}).get("homeOf", [])) if d)
            if not ds:
                key, name = "none", "No pilot lives here yet"
            else:
                top = ds.most_common(2)
                if top[0][1] >= 0.6 * sum(ds.values()) or len(top) == 1:
                    key, name = top[0][0].lower(), f"{top[0][0]} homes ({L.DOMAIN_WORD.get(top[0][0], '')})"
                else:
                    pair = sorted(d for d, _ in top)
                    key, name = "-".join(pair).lower(), f"{pair[0]} and {pair[1]} homes"
            v.place(pl, v.bucket(pb, f"places/{key}", name, d="Places most of whose pilots answer to this domain."
                                 if "and" not in name else "Places whose pilots split between these two domains."))
        R[pb]["c"].sort(key=lambda c: (c.endswith("/none"), "-" in c.rsplit("/", 1)[-1], c))
        R[pb]["form"] = "rows"  # single domains first, then the shared ones, then the empty
        for c in R[pb].get("c", []):
            n = len(R[c].get("c", []))
            R[c]["hl"] = f"{n} place{'s' if n > 1 else ''}"
    v.lens_add("pilots", "Pilots", {i: r["m"]["pilots"] for i, r in v.records.items() if (r.get("m") or {}).get("pilots")},
               unit="pilots", src="Docs/Pilots/art/scenes/people.json")
    return v
