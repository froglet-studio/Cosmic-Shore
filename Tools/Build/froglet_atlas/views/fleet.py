"""Fleet view: every vessel class, its five abilities with their level-5 upgrades, its games, combos and genes.

fleet > Vessels (by lean) > a vessel > its abilities ; fleet > Elements > E:<el> (the abilities of every vessel for it);
fleet > Pilots (the eighteen callsigns, and the combos whose genes lean on their sight) ; fleet > AI senses.
Reads the shipped ability maps (Assets/Resources/ElementalAbilityMaps/), the Fleet Codex's hand tables
(Docs/FleetCodex/abilities.json, tiers.json) and the Loop Atlas fleet model.
"""
import re

import froglet_atlas as fa

ELEMENTS = ["Time", "Charge", "Mass", "Space", "Omni"]
EL_ENUM = {1: "Charge", 2: "Mass", 3: "Space", 4: "Time", 5: "Omni"}
EL_COLOR = {"Time": "#58b4f0", "Charge": "#f7c948", "Mass": "#e8452c", "Space": "#a978f2", "Omni": "#9aa7b8"}
EL_WORDS = {"Time": "speed and boost", "Charge": "petals, jousts and crystal blasts", "Mass": "building prisms",
            "Space": "taking and destroying space", "Omni": "the omni crystal every hull shares"}


def ability_map(text):
    out = {}
    for blk in re.split(r"\n  - Element: ", "\n" + text.split("entries:", 1)[-1])[1:]:
        el = EL_ENUM.get(int(re.match(r"(\d+)", blk).group(1)))

        def g(k):
            m = re.search(rf"^    {k}: (.*(?:\n      .*)*)", blk, re.M)
            if not m:
                return ""
            v = re.sub(r"\s+", " ", m.group(1)).strip()
            if len(v) >= 2 and v[0] == v[-1] == "'":  # YAML single quotes: '' is one quote
                return v[1:-1].replace("''", "'")
            return v.strip("'\"")
        out[el] = {"label": g("AbilityLabel"), "desc": g("AbilityDescription"), "unlock": g("UnlockLevel"),
                   "upgrade": g("UpgradeLabel"), "upgradeDesc": g("UpgradeDescription"), "input": g("Input")}
    return out


def build(ctx):
    M = ctx.model
    codex = ctx.json("Docs/FleetCodex/abilities.json", {})
    tiers = ctx.json("Docs/FleetCodex/tiers.json", {})
    pilots = ctx.json("Docs/Pilots/pilots_and_artifacts.json", {})
    v = fa.View("fleet", "Fleet", "fleet", order=30, root_name="The fleet",
                blurb="Every vessel: its five abilities, level-5 upgrades, games, combos, AI genes and pilots.",
                kinds={"vessel": {"label": "Vessel", "color": "#4fc1c6"}, "ability": {"label": "Ability"},
                       "element": {"label": "Element"}, "pilot": {"label": "Pilot", "color": "#f39a4f"},
                       "sense": {"label": "AI sense", "color": "#6c8cff"}, "group": {"label": "Group"},
                       "artifact": {"label": "Artifact", "color": "#e478c0"}},
                status={"S": "#5bd38a", "A": "#4fc1c6", "B": "#f7c948", "C": "#e8452c", "missing": "#e8452c",
                        "done": "#5bd38a", "redo": "#e8452c", "doing": "#f7c948", "built": "#4fc1c6", "nogame": "#9aa7b8"},
                rels={"games": "Games", "combos": "Combos", "code": "Code", "docs": "Docs", "abilities": "Abilities",
                      "flies": "Combos it leans into", "loops": "Loop"},
                src=["Assets/Resources/ElementalAbilityMaps/", "Docs/FleetCodex/abilities.json",
                     "Docs/LoopAtlas/model/fleet/"], color="#4fc1c6")
    # game display name -> card key
    name_key = {}
    for p in ctx.files("Assets/_SO_Assets/Games", "ArcadeGame*.asset"):
        m = re.search(r"^  DisplayName: (.+)$", p.read_text(errors="replace"), re.M)
        if m:
            name_key[m.group(1).strip()] = p.stem.replace("ArcadeGame", "")
    # vessels group by where they stand in the elemental loop (the top priority, CLAUDE.md) on its current element:
    # the board elemental_loop.py prints, read the same way; without it they fall back to their lean
    loop_state, loop_el = {}, None
    try:
        import sys
        sys.path.insert(0, str(ctx.repo / "Tools/Build"))
        import elemental_loop
        board = elemental_loop.build(root=str(ctx.repo))
        loop_el = board["data"].get("element_order", ["Time"])[0]
        for row in board["rows"]:
            st = {s: x[0] for s, x in row["steps"][loop_el].items()}
            loop_state[row["vessel"]] = st
    except Exception:  # the board is optional here
        loop_state = {}
    LOOP_GROUP = [("done", "fun signed off", "Step 1 (fun) is signed off; on to the I1-I4 ladder and the AI."),
                  ("redo", "sent back to fun", "Step 5 or a playtest sent step 1 back: make the game kit fun again."),
                  ("doing", "being made fun", "Someone is on step 1 now."),
                  ("built", "built, waiting for a fun sign-off", "The game kit exists; nobody has signed off that it is fun."),
                  ("todo", "not started", "Step 1 has not started."),
                  ("nogame", "no game yet", "No arcade game seats this vessel for the element yet: step 0, the kit.")]
    v.add("fleet/vessels", "group", "Vessels", "fleet",
          d=(f"Every hull class, grouped by where it stands in the elemental loop on {loop_el} (the top priority: "
             "Docs/ElementalLoop/PLAYBOOK.md, `python3 Tools/Build/elemental_loop.py`)." if loop_state else
             "Every hull class, grouped by what it does to space."),
          form="rows" if loop_state else None)
    if loop_state:
        for key, words, about in LOOP_GROUP:
            n = sum(1 for st in loop_state.values() if st.get("1") == key)
            if n:
                v.bucket("fleet/vessels", f"loop/{key}", f"{loop_el}: {words}", d=about, st=key,
                         hl=f"{n} vessel{'s' if n > 1 else ''}")
    v.add("fleet/elements", "group", "Elements", "fleet",
          d="The four elements (and the omni crystal): what each one means on every hull.")
    for el in ELEMENTS:
        v.add(f"E:{el}", "element", el, "fleet/elements", d=f"{el}: {EL_WORDS[el]}.", tg=[el])
    combos_by_sight = {}
    abil_count = {}
    l5 = {}
    for vessel in M["fleetOrder"]:
        F = M["fleet"][vessel]
        lean = F.get("lean") or "unsorted"
        lst = loop_state.get(vessel) or loop_state.get(vessel.replace(" ", ""))
        grp = (f"bucket:fleet/loop/{lst.get('1')}" if lst and f"bucket:fleet/loop/{lst.get('1')}" in v.records else
               v.bucket("fleet/vessels", f"lean/{lean}", lean.capitalize() + "s" if lean != "unsorted" else "Unsorted"))
        mp = ctx.read(f"Assets/Resources/ElementalAbilityMaps/{vessel}.asset", "")
        amap = ability_map(mp) if mp else {}
        tier = tiers.get(vessel, {}) if isinstance(tiers.get(vessel), dict) else {}
        games = {el: [name_key.get(g, fa.slug(g)) for g in F.get("games", {}).get(el, [])] for el in ELEMENTS}
        vid = f"V:{vessel}"
        facts = [["Lean", lean], ["Why", F.get("leanWhy", "")],
                 ["Missing", F.get("missing") or "—"], ["Excused", ", ".join(F.get("excused", [])) or "—"],
                 ["Arenas", ", ".join(F.get("arenas", []))]]
        if lst:
            facts.insert(0, [f"Loop on {loop_el}", " · ".join(f"{w} {lst.get(k, '?')}" for k, w in (("1", "fun"), ("2", "ladder"), ("3", "AI")))])
        for el in ("Time", "Charge", "Mass", "Space"):
            if tier.get(el):
                facts.append([f"{el} rating", f"{tier[el]} ({tier.get('_by', '')} {tier.get('_date', '')})".strip()])
        v.add(vid, "vessel", F.get("label", vessel), grp, x=[f"L:vessel/{vessel}"], f=facts,
              d=F.get("leanWhy"), path=f"Assets/Resources/ElementalAbilityMaps/{vessel}.asset" if mp else None,
              tg=[vessel, lean], st="missing" if F.get("missing") else None,
              m={"games": sum(len(x) for x in games.values()), "combos": len(F.get("combos", [])),
                 "upgrades": sum(1 for a in amap.values() if a.get("upgrade"))})
        r = v.records[vid].setdefault("r", {})
        r["games"] = [f"G:{g}" for el in ELEMENTS for g in games[el]] + [f"G:{name_key.get(a, a.replace(' ', ''))}"
                                                                         for a in F.get("arenas", [])]
        r["combos"] = [f"L:combo/{vessel}/{fa.slug(c['name'])}" for c in F.get("combos", [])]
        if F.get("doc") and ctx.exists(F["doc"]):
            r["docs"] = [fa.file_id(F["doc"])]
        for el in ELEMENTS:
            vb = (F.get("verbs") or {}).get(el) or {}
            cx = (codex.get(vessel) or {}).get(el) or {}
            am = amap.get(el) or {}
            name = cx.get("ability") or vb.get("ability") or am.get("label") or el
            if not (vb or cx or am):
                continue
            aid = f"A:{vessel}/{el}"
            facts = [["Element", el], ["Trigger", cx.get("trigger") or vb.get("trigger", "")],
                     ["More " + el, cx.get("scales") or vb.get("scales", "")]]
            if am.get("upgrade"):
                facts += [["Level-5 upgrade", am["upgrade"]], ["Upgrade does", am.get("upgradeDesc", "")],
                          ["Unlocks at", am.get("unlock", "")]]
                l5[aid] = 1
            if games.get(el):
                facts.append(["Its games", ", ".join(games[el])])
            v.add(aid, "ability", name, vid, x=[f"L:verb/{vessel}/{el}"], d=cx.get("does") or vb.get("does"),
                  f=[f for f in facts if f[1]], body=am.get("desc") or None, tg=[el, vessel, name],
                  st=tier.get(el))
            ar = v.records[aid].setdefault("r", {})
            if games.get(el):
                ar["games"] = [f"G:{g}" for g in games[el]]
            src = cx.get("source") or vb.get("source")
            if src and ctx.exists(src):
                ar["docs"] = [fa.file_id(src)]
            v.rel(f"E:{el}", "abilities", aid, reverse=False)
            abil_count[f"E:{el}"] = abil_count.get(f"E:{el}", 0) + 1
        for c in F.get("combos", []):
            s = (c.get("gene") or {}).get("sight")
            if s:
                combos_by_sight.setdefault(s, []).append(f"L:combo/{vessel}/{fa.slug(c['name'])}")
    # pilots
    v.add("fleet/pilots", "group", "Pilots", "fleet", d="The eighteen callsigns. A pilot changes what the AI goes "
          "after, never what the vessel can do (Docs/Pilots/CALLSIGNS.md).")
    for s in M.get("sights", []):
        pid = f"pilot:{s['id']}"
        v.add(pid, "pilot", s["id"].title(), "fleet/pilots", d=f"Sees {s['sees']}.", tg=[s["id"]],
              path="Docs/Pilots/CALLSIGNS.md", m={"combos": len(combos_by_sight.get(s["id"], []))})
        if combos_by_sight.get(s["id"]):
            v.rel(pid, "flies", combos_by_sight[s["id"]], reverse=False)
    if pilots.get("artifacts"):
        v.add("fleet/artifacts", "group", "Artifacts", "fleet", d="What a pilot carries into a voyage.")
        for a in pilots["artifacts"]:
            v.add(f"artifact:{a['id'].split('.')[-1]}", "artifact", a.get("name", a["id"]), "fleet/artifacts",
                  d=a.get("description"), path="Docs/Pilots/pilots_and_artifacts.json",
                  f=[[f"{t['element']} track", f"{t.get('label', '')}: {t.get('atZero')} → {t.get('atTen')}"]
                     for t in a.get("tracks", [])])
    v.add("fleet/senses", "group", "AI senses", "fleet", d="What a gene's cue can read of the world "
          "(Docs/LoopAtlas/model/genes.yaml).")
    for s in M.get("senses", []):
        v.add(f"sense:{s['id']}", "sense", s["id"].replace("_", " "), "fleet/senses", d=s.get("is"),
              f=[["Read from", s.get("from", "")]])
    v.lens_add("level5", "Level-5 upgrades", l5, unit="upgrades", src="ElementalAbilityMaps UpgradeLabel")
    v.lens_add("vessel-games", "Games per vessel", {k: r["m"]["games"] for k, r in v.records.items()
                                                   if r["k"] == "vessel"}, unit="games")
    v.lens_add("vessel-combos", "Combos per vessel", {k: r["m"]["combos"] for k, r in v.records.items()
                                                     if r["k"] == "vessel"}, unit="combos")
    v.lens = "vessel-games"
    return v
