"""Tumult view: the web tabletop game set in Cosmic Shore's world, and the link that brings its pilots into your crew.

tumult > The link with Cosmic Shore (an orbit: sign in with your Cosmic Shore account > make a pilot > Tumult's Worker >
         the tumult-pilots Cloud Code script > TumultPilotsService > TumultCrew.Reconcile > your crew)
       > Tumult's loops (its own Loop Atlas, docs/loopatlas/model.json there: era > sitting > expedition > mission ...)
       > Pilots and bloodlines (the 324 paintings both games show, each the same pilot as the Lore view's; the
         bloodlines by branch > their trait cards)
       > The island (places, threats, patrons, missions, foes, vehicles, gear)
       > Server (the Worker's modules and its database tables)
       > Docs (Tumult's design and reference docs, each a link to GitHub)

Tumult's source is froglet-studio/TumultTTG, another repository, so this view reads the committed snapshot
Docs/LoopAtlas/views-in/tumult/tumult.json (`fetch_tumult.py`); the link's Cosmic Shore half is read from this repo.
Ids are `tumult:<...>`; the link's steps are `tumult:link/<step>`.
"""
import json

import froglet_atlas as fa

EL = {"M": "Mass", "C": "Charge", "S": "Space", "T": "Time", "O": "Omni"}
LAYER = {"now": "now", "plan": "plan", "prop": "prop"}
KIND = {"loop": "loop", "hub": "hub", "place": "place", "fleet": "hub"}
PREVIEWS = fa.ATLAS / "previews-out" / "index.json"

# The link, in the order a pilot travels it. (id, name, side, what it is, Cosmic Shore paths, Tumult paths, `x`)
LINK = [
    ("account", "Sign in with your Cosmic Shore account", "tumult",
     "In Tumult the player signs in with their Cosmic Shore username and password. Tumult's Worker checks them against "
     "UGS's Username & Password sign-in and keeps only the UGS player id (in each UGS environment it is set up for); "
     "the password is never stored. One account, two games.",
     [], ["server/src/auth/providers.js", "server/src/auth/index.js", "docs/reference/ACCOUNTS.md"], None),
    ("make", "Make a pilot in Tumult", "tumult",
     "The player makes up to {cap} pilots in Tumult. Each takes one of Cosmic Shore's eighteen callsigns (the top three "
     "Tumult's rule offers for its kit; one pilot a callsign), a bio, and story lines written in play.",
     [], ["src/engine/cosmicshore.js", "src/engine/story.js"], None),
    ("worker", "Tumult's Worker answers", "tumult",
     "GET /api/cosmicshore/pilots?player=<UGS player id>, with the shared secret: the player's made pilots, newest "
     "first, each with its callsign, clades, domain, bio, story and the painting Tumult shows it with. A pilot "
     "deleted or replaced in Tumult is gone from the next answer.",
     [], ["server/src/cosmicshore.js", "server/address.json"], None),
    ("cloudcode", "Cloud Code: tumult-pilots", "cosmic",
     "Cosmic Shore's UGS Cloud Code script asks Tumult's Worker for the signed-in player's pilots (the player id comes "
     "from the context, never from params), cleans the answer and returns it.",
     ["Tools/UGS/CloudCode/tumult-pilots.js"], [], None),
    ("service", "TumultPilotsService", "cosmic",
     "Once per run, when UGS sign-in completes, the game calls the script; the Pilots tab's Tumult list shows where "
     "the link stands (linked, not linked, not set up, unreachable) and can Refresh.",
     ["Assets/_Scripts/System/CloudData/TumultPilotsService.cs"], [], None),
    ("reconcile", "TumultCrew.Reconcile", "cosmic",
     "Makes the crew's pilots of origin `tumult` equal to the answer and saves: new pilots join, changed ones are "
     "rewritten, deleted ones leave (out of the captain's chair and the Hangar too). The painted crew is never touched.",
     ["Assets/_Scripts/Data/Inventory/TumultCrew.cs", "Assets/_Scripts/Data/Inventory/PilotRecord.cs"], [], None),
    ("crew", "Your crew in Cosmic Shore", "cosmic",
     "The Tumult pilot flies in the player's Cosmic Shore crew: the line-up, profile and avatar picker draw the "
     "painting of the same word. Then the player goes back to Tumult and the pilot's story grows.",
     ["Assets/_Scripts/UI/Elements/Ark/ArkCrewScreen.cs", "Assets/_Scripts/UI/Modals/PilotProfileModal.cs"], [],
     ["lore:crew"]),
]


def build(ctx):
    v = fa.View("tumult", "Tumult", "tumult", order=42, root_name="Tumult, the tabletop game",
                blurb="Tumult, the web tabletop game set in the same world: its loops, bloodlines, pilots, island, "
                      "server and docs, and the link that brings the pilots a player makes there into their Cosmic "
                      "Shore crew (same accounts).",
                kinds={"link": {"label": "Link between the games", "color": "#3FD0E0", "form": "orbit"},
                       "step": {"label": "Step of the link", "color": "#3FD0E0"},
                       "loop": {"label": "Loop", "color": "#58b4f0"}, "hub": {"label": "Hub", "color": "#58b4f0"},
                       "place": {"label": "Place", "color": "#7fd47f", "shape": "page"},
                       "proposal": {"label": "Proposal", "color": "#c45cff", "shape": "spark"},
                       "pilot": {"label": "Pilot", "color": "#f2a65a", "shape": "pill"},
                       "bloodline": {"label": "Bloodline", "color": "#e8b83a"},
                       "card": {"label": "Trait card", "color": "#a978f2"},
                       "foe": {"label": "Foe", "color": "#e0465a"}, "mission": {"label": "Mission", "color": "#f7c948"},
                       "thing": {"label": "Thing", "color": "#9aa7b8"},
                       "module": {"label": "Server module", "color": "#4fc1c6", "shape": "tool"},
                       "table": {"label": "Database table", "color": "#4fc1c6"},
                       "doc": {"label": "Doc", "color": "#9aa7b8", "shape": "page"}, "group": {"label": "Group"}},
                status={"runs in Tumult": "#e8b83a", "runs in Cosmic Shore": "#3FD0E0"},
                rels={"feeds": "Next", "fedBy": "Comes from", "code": "Code", "docs": "Docs", "same": "Same as",
                      "train": "Trains", "pilots": "Shown as", "cards": "Trait cards", "in": "In", "holds": "Holds"},
                src=["Docs/LoopAtlas/views-in/tumult/tumult.json", "Docs/Pilots/TUMULT_PILOTS.md"], color="#e8b83a")
    snap = ctx.json("Docs/LoopAtlas/views-in/tumult/tumult.json", {})
    repo = snap.get("repo", "https://github.com/froglet-studio/TumultTTG")
    commit = snap.get("commit") or "bleeding-edge"

    def gh(path):
        return f"{repo}/blob/{commit}/{path}"

    root = v.records["tumult"]
    root.update(d="A character-driven tabletop game about completing missions on Tumult, playable in a browser, set "
                  "in the same world as Cosmic Shore. It signs in with Cosmic Shore accounts, and the pilots a player "
                  "makes there join their Cosmic Shore crew.",
                url=repo, src="snapshot:views-in/tumult/tumult.json",
                f=[["Version", snap.get("version", "")], ["Commit", (snap.get("commit") or "")[:10]],
                   ["Snapshot", snap.get("fetched", "")], ["Repository", repo]])

    # ---- the link: one orbit whose ring is the path a pilot takes from Tumult into the crew
    v.add("tumult:link", "link", "Tumult pilots join your Cosmic Shore crew", "tumult", form="orbit",
          d="Same accounts: a player signs in to Tumult with their Cosmic Shore account, and the pilots they make "
            "there are in their Cosmic Shore crew on the next run. Tumult owns the pilots; the crew keeps a copy. "
            "Gold steps run in Tumult, cyan steps in Cosmic Shore.",
          path="Docs/Pilots/TUMULT_PILOTS.md", tg=["Tumult", "crew", "accounts", "UGS", "backend"],
          f=[["Owner", "Shombith (2026-12-02)"], ["Shared", "UGS player accounts, callsigns, pilot paintings"],
             ["Cap", f"{snap.get('madeCap', 5)} Tumult pilots per crew"]])
    v.rel("tumult:link", "docs", "f:Docs/Pilots/TUMULT_PILOTS.md", reverse=False)
    prev = None
    for sid, name, side, d, cs_paths, t_paths, x in LINK:
        nid = f"tumult:link/{sid}"
        facts = [["Runs in", "Tumult" if side == "tumult" else "Cosmic Shore"]]
        facts += [["Tumult", p] for p in t_paths] + [["Cosmic Shore", p] for p in cs_paths]
        v.add(nid, "step", name, "tumult:link", st="runs in Tumult" if side == "tumult" else "runs in Cosmic Shore", d=d.format(cap=snap.get("madeCap", 5)), f=facts,
              path=cs_paths[0] if cs_paths else None, url=gh(t_paths[0]) if t_paths else None,
              tg=["Tumult"] + [p.rsplit("/", 1)[-1] for p in cs_paths + t_paths])
        code = [fa.file_id(p) for p in cs_paths if ctx.exists(p)]
        if code:
            v.rel(nid, "code", code, reverse=False)
        if x:
            v.rel(nid, "feeds", x, reverse=False)
        if prev:
            v.rel(prev, "feeds", nid)
        prev = nid

    # ---- Tumult's own Loop Atlas
    v.add("tumult:loops", "group", "Tumult's loops", "tumult", url=gh("docs/loopatlas/BOARD.md"),
          d="Tumult's own Loop Atlas (docs/loopatlas there), on the same ladder of tiers as Cosmic Shore's: Pulse, "
            "Verb, Combo, Round, Mission, Expedition, Arc, Era.")
    loops = {n["id"]: n for n in snap.get("loops", [])}
    tier = {t["id"]: t["term"] for t in snap.get("tiers", [])}
    pending = list(loops)
    while pending:  # parents first
        left = []
        for lid in pending:
            n = loops[lid]
            par = f"tumult:L:{n['parent']}" if n.get("parent") else "tumult:loops"
            if n.get("parent") and not v.has(par):
                if n["parent"] in loops:
                    left.append(lid)
                    continue
                par = "tumult:loops"
            facts = [["Tier", tier.get(n.get("tier"), str(n.get("tier", "")))]]
            facts += [[f"Step {i + 1}", p] for i, p in enumerate(n.get("phases", [])) if p]
            facts += [["Hole", h] for h in n.get("holes", []) if h]
            v.add(f"tumult:L:{lid}", KIND.get(n.get("kind"), "loop"), n.get("name", lid), par, d=n.get("is"),
                  ly=LAYER.get(n.get("layer"), "now"), f=facts, url=gh("docs/loopatlas/model/loops/"),
                  tg=["Tumult", lid], m={"holes": len(n.get("holes", []))})
        if len(left) == len(pending):
            break
        pending = left
    for e in snap.get("loopEdges", []):
        a, b = f"tumult:L:{e.get('from')}", f"tumult:L:{e.get('to')}"
        if v.has(a) and v.has(b):
            v.rel(a, "train" if e.get("kind") == "train" else "feeds", b, reverse=e.get("kind") != "train")
    # Tumult's own loop toward Cosmic Shore: a finished dossier leaves Tumult and flies in the Hypersea
    if v.has("tumult:L:era.shore"):
        v.rel("tumult:L:era.shore", "feeds", ["tumult:link", "L:era"])
    if snap.get("proposals"):
        pb = v.bucket("tumult:loops", "proposals", "Proposals", d="Tumult's loop proposals (P1...), from its model.")
        for p in snap["proposals"]:
            pid = f"tumult:P:{p['id']}"
            v.add(pid, "proposal", f"{p['id']}: {p.get('title', '')}", pb, d=p.get("what"), ly="prop")
            touched = [f"tumult:L:{t}" for t in p.get("touches", []) if v.has(f"tumult:L:{t}")]
            if touched:
                v.rel(pid, "in", touched)

    # ---- pilots and bloodlines
    v.add("tumult:pilots", "group", "Pilots and bloodlines", "tumult",
          d="Every pilot is human plus two other bloodlines; every trait is a two-faced card (a Physical face and an "
            "Ethereal face).")
    pv = json.loads(PREVIEWS.read_text()) if PREVIEWS.exists() else {}
    people = (ctx.json("Docs/Pilots/art/scenes/people.json", {}) or {}).get("people", {})
    by_word = {w.upper(): w for w in people}
    by_name = {f"{p.get('given', '')} {p.get('family', '')}": w for w, p in people.items()}
    ab = v.bucket("tumult:pilots", "paintings", "Paintings both games show",
                  d="Tumult draws its pilots with Cosmic Shore's paintings (PILOT_ART): a pilot made in Tumult takes "
                    "the painting its clade pair picks, and Cosmic Shore draws the same one in the crew.")
    species = snap.get("species", {})
    for a in snap.get("pilotArt", []):
        key = a["key"]
        word = by_word.get(key.upper()) or by_name.get(a.get("name", ""))
        thumb = pv.get(f"pilot:{word}") or {}
        v.add(f"tumult:art/{key}", "pilot", a.get("name", key), ab, img=thumb.get("img"), big=thumb.get("big"),
              f=[["Painting", key], ["Bloodlines", " and ".join(species.get(c, {}).get("name", c)
                                                                for c in a.get("clades", [])) + ", and human"]],
              tg=[key, a.get("name", "")] + a.get("clades", []), x=[f"lore:pilot/{word}"] if word else None)
    bl = v.bucket("tumult:pilots", "bloodlines", "Bloodlines",
                  d="The bloodlines a pilot can carry, by branch of the tree of life, each with its trait cards.")
    by_sp = {}
    for c in snap.get("cards", []):
        by_sp.setdefault(c.get("sp"), []).append(c)
    counts = {}
    for sid, s in species.items():
        br = v.bucket(bl, f"branch/{fa.slug(s.get('branch') or 'other')}", s.get("branch") or "Other")
        lean = "/".join(EL.get(x, x) for x in (s.get("lean") or "").split("/") if x)
        nid = f"tumult:sp/{sid}"
        v.add(nid, "bloodline", s.get("name", sid), br, d=s.get("tagline"),
              f=[["Leans", lean], ["Taxon", s.get("taxon", "")], ["Trait cards", str(len(by_sp.get(sid, [])))]],
              tg=[sid, s.get("taxon", "")], m={"cards": len(by_sp.get(sid, []))})
        counts[nid] = len(by_sp.get(sid, []))
        for c in by_sp.get(sid, []):
            P, E = c.get("P") or {}, c.get("E") or {}
            el = EL.get(c.get("el"), c.get("el") or "")
            v.add(f"tumult:card/{c['id']}", "card", c.get("name", c["id"]), nid, d=c.get("flavor"),
                  f=[["Element", el], ["Physical face", f"{P.get('n', '')} ({P.get('ap', 0)} AP, cooldown "
                                                        f"{P.get('cd', 0)})"],
                     ["Ethereal face", f"{E.get('n', '')} ({E.get('el', 0)} etherion, cooldown {E.get('cd', 0)})"]],
                  tg=[c["id"], el])

    # ---- the island
    v.add("tumult:world", "group", "The island", "tumult",
          d="Where an expedition goes and what it meets: places, threats and patrons, missions, foes, vehicles, gear.")
    pl = v.bucket("tumult:world", "places", "Places")
    for p in snap.get("places", []):
        v.add(f"tumult:place/{p['id']}", "place", p.get("name", p["id"]), pl, d=p.get("blurb"),
              f=[["Ground", p.get("ground", "")], ["Weather", p.get("weather", "")], ["Painted from", p.get("from", "")]])
    th = v.bucket("tumult:world", "threats", "Threats and patrons",
                  d="What an expedition sets out against, and who sends it (by domain: Jade, Ruby, Gold).")
    for t in snap.get("threats", []):
        v.add(f"tumult:threat/{t['id']}", "thing", t.get("name", t["id"]), th, d=t.get("look"),
              f=[["Ground", t.get("ground", "")], ["Boss", t.get("foe", "")]])
    for p in snap.get("patrons", []):
        dom = (p.get("domain") or "").title()
        v.add(f"tumult:patron/{p['id']}", "thing", p.get("title", p["id"]), th, d=p.get("brief"),
              f=[["Domain", dom]])
        if dom in ("Ruby", "Gold", "Jade"):
            v.rel(f"tumult:patron/{p['id']}", "in", f"lore:domain/{dom}", reverse=False)
    mi = v.bucket("tumult:world", "missions", "Missions")
    for mid, m in snap.get("missions", {}).items():
        titles = m.get("title") or [mid]
        v.add(f"tumult:mission/{mid}", "mission", titles[0], mi, d=m.get("blurb"),
              f=[["Also called", ", ".join(titles[1:])]])
    fo = v.bucket("tumult:world", "foes", "Foes")
    for fid, e in snap.get("enemies", {}).items():
        hp = e.get("hp")
        v.add(f"tumult:foe/{fid}", "foe", e.get("name", fid), fo, d=e.get("flavor"),
              f=[["Role", e.get("role", "")], ["Health", "/".join(map(str, hp)) if isinstance(hp, list) else str(hp)],
                 ["Speed", str(e.get("speed", ""))], ["Abilities", ", ".join(e.get("abilities", []))],
                 ["Bloodlines", ", ".join(e.get("clades", []))]])
    ve = v.bucket("tumult:world", "vehicles", "Vehicles and gear")
    for x in snap.get("vehicles", []):
        v.add(f"tumult:vehicle/{x['id']}", "thing", x.get("name", x["id"]), ve, d=x.get("blurb"),
              f=[["Seats", str(x.get("seats", ""))], ["Speed", str(x.get("speed", ""))], ["Hull", str(x.get("hull", ""))],
                 ["Cards", ", ".join(x.get("cards", []))]])
    for x in snap.get("gear", []):
        v.add(f"tumult:gear/{x['id']}", "thing", x.get("name", x["id"]), ve, d=x.get("desc"),
              f=[["Passive", x.get("passive", "")]])

    # ---- server
    v.add("tumult:server", "group", "Server", "tumult", url=gh("docs/reference/BACKEND.md"),
          d="Tumult's one Cloudflare Worker (tumult-api): accounts, the shared store, live game rooms, the lobby, and "
            "the route Cosmic Shore reads pilots from.")
    for s in snap.get("server", []):
        nid = f"tumult:server/{s['path']}"
        about = s.get("about", "")
        title = about.split("\n", 1)[0].replace("TUMULT SERVER", "").replace("TUMULT ACCOUNTS", "Accounts").strip(" -")
        v.add(nid, "module", s["path"].replace("server/src/", ""), "tumult:server", d=title or None, body=about,
              url=gh(s["path"]), m={"lines": s.get("lines", 0)}, tg=["Tumult", "server"])
    for t in snap.get("tables", []):
        v.add(f"tumult:table/{t['name']}", "table", t["name"], "tumult:server", f=[["Migration", t["migration"]]],
              url=gh(t["migration"]))
    for mod, step in (("server/src/cosmicshore.js", "worker"), ("server/src/auth/providers.js", "account"),
                      ("server/src/auth/index.js", "account")):
        if v.has(f"tumult:server/{mod}"):
            v.rel(f"tumult:link/{step}", "code", f"tumult:server/{mod}")
    if v.has("tumult:table/identities"):
        v.rel("tumult:link/account", "uses", "tumult:table/identities")

    # ---- docs
    v.add("tumult:docs", "group", "Docs", "tumult", d="Tumult's README, design proposals and reference docs.")
    for dct in snap.get("docs", []):
        p = dct["path"]
        top = p.split("/")[1] if p.startswith("docs/") and p.count("/") > 1 else "top"
        b = v.bucket("tumult:docs", f"docs/{top}", {"top": "Overview", "design": "Design", "reference": "Reference",
                                                    "loopatlas": "Loop Atlas", "canon": "Canon",
                                                    "analytics": "Analytics"}.get(top, top.title()))
        v.add(f"tumult:doc/{p}", "doc", dct.get("title") or p, b, d=fa.first_sentences(dct.get("intro", ""), 2, 360),
              url=gh(p), tg=[p])
    # the link leads: top-level circles share the root by these weights (VIEWS.md `w`), so the link is the biggest
    for nid, w in (("tumult:link", 6), ("tumult:loops", 4), ("tumult:pilots", 4.5), ("tumult:world", 3.5),
                   ("tumult:server", 3), ("tumult:docs", 3)):
        if v.has(nid):
            v.records[nid]["w"] = w
    v.lens_add("tumult-cards", "Trait cards", counts, unit="cards", src="views-in/tumult/tumult.json")
    return v
