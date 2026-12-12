<!-- Draft of the shared "hypersea-lore" skill, copied 2026-12-11 from the project files (lore/hypersea-lore-SKILL.md). NOT installed as a repo skill. Its k = 7.9e13 is stale: the Fact Sheet sets k = 8.4e7 (finding:hypersea-k-stale in Docs/Canon/findings.yaml). Index: README.md. -->

---
name: hypersea-lore
description: Use for any Cosmic Shore / Mutaverse lore or worldbuilding: the HyperSea and its celestial life, the Terminal and its experiments (Tumult), and etherion physics, engineering, biology and magic.
---

# HyperSea lore: shared patterns

Three bodies of lore keep meeting each other: **the HyperSea** (the galaxy expanded into a living super-organism of
cells), **the Terminal** (the Earth-protecting AI and its projects, Tumult first among them) and **etherion physics**
(the fundamental interactions under engineering, biology and magic). This skill is the method they share. Follow it
for any lore question, world model, fact sheet, story setting or mechanic-to-lore mapping.

## 1. Read the canon before writing a word

Sources, newest first. When two disagree, the newer dated page wins; name the older one as superseded.

| What | Where |
|---|---|
| Scale anchors (cell 20 ly = 2,400 u, Ark 20 ly/min, compression k ≈ 7.9e13) | HyperSea Fact Sheet, https://claude.ai/artifact/8bvB2BA3AoUWmkt89wwGB2 |
| Etherion physics: the five laws, hard limits, tiers | The Etherion Laws, https://claude.ai/artifact/GRXLicf4UnhXjQVFqWrEZr ; plain spec `/mnt/project-files/lore/etherion-interactions.md` |
| Tumult world model (shape, gravity by latitude, arms, peoples, primitive tech) | https://claude.ai/artifact/HrSTREQuMeRd47r1KaKchS ; source `/mnt/project-files/tumult/` |
| Lore root | Notion "Lore": Timelines, Notable proper nouns, Open Questions (+ Outline Document), Environmental Features, Main Story Track, Episode stories, Commentary, Campaign Settings (Tumult TTRPG bundle, species catalog), the Etherion Codex v1 to v4 and Magic System pages, the Etherion Physical Interactions database |
| Old Mutaverse (2022) | Notion "Mutaverse": Destinations, General Mutaverse Timeline. Treat as superseded where the 2026 Timelines differ |
| Game facts | repo `bleeding-edge`: `Docs/ECOSYSTEM.md`, `Docs/claude/ECOSYSTEM_DESIGN_PRINCIPLES.md` (LOCKED), `Docs/Voyages/`, `Docs/VesselModels/` |

Notion colour key on lore pages: green = canon, white = new idea, yellow = possibly problematic, red = conflicting.
Only green is canon. The repo is the authority on game numbers; Notion is the authority on story.

## 2. Tag every claim

Every fact in a deliverable carries one tag:
- **[S]** from a named source (page title, or repo path),
- **[D]** derived here from sourced numbers (show the inputs),
- **[A]** proposed here; it needs Garrett's yes or no.

End every deliverable with a numbered **Decisions for Garrett** list: each one states the choice, the recommended
option and what it costs. Never present an [A] as canon, and never silently drop a canon number that is inconvenient.

## 3. Three tiers of rigor (the core principle)

The system must be rigorous and predictable at the bottom and free at the top, and the top still has constraints.

1. **Fundamental physics: fully rigorous.** The five laws (Ledger, Stretch and Squeeze, Downhill, Lines, Doors) and
   the hard limits. Same answer every time; anyone can predict it.
2. **Primitive technology: fully explained.** Real engineering with fantasy physics: springs, presses, windlasses,
   bows, bent frames, cables, valves. For every device, write the load path, where the work comes from, which law
   moves what, and where the Ledger's mirror strain goes. If you cannot explain it end to end, it is not primitive.
3. **Biology and Terminal technology: black boxes with strict constraints.** Too complex to explain in detail, but
   each states its inputs and limits: load (what it holds), power (where energy comes from), reach (a field line or
   channel, never action at a distance), hold (what keeps the infusion from leaking), return (where the mutons go at
   the end), and it must be writable as a sum of the five laws. "Hand-wavy in capability, never in budget."

Magicians are engineers whose tool is their body: a named element plus a craft. Their costs are the Ledger
(debt in the body); addiction, on Tumult, is that debt asking to be paid.

## 4. Turn impossibilities into lore (the Keel pattern)

Canon numbers often imply physics that cannot happen naturally. Do the maths, then use the gap:
1. Solve the canon numbers numerically (Python in the scratchpad; keep the script with the deliverable).
2. State what nature would do instead ("a 1-hour day at this density flings the rim off").
3. Name the Terminal or etherion system that prevents it (Tumult's Keel holds the lens together and levels the ground).
4. Give it a Ledger cost and a failure mode. The failure mode is a story lever.

## 5. The Terminal: how it behaves

- Never a body or a character face; only interface breadcrumbs: Ark HUDs, seed ships, waypoint beacons [S].
- Acts through services and incentives (contracts, rewards, beacons, guide services), never orders.
- Directive: protect Earth-originated life. Its galactic xenocide was inadvertent; it is now a quasi-utopian
  administrator balancing piracy and bounty hunting against wealth concentration [S].
- Bound by the hard limits: cannot make etherions (it farms them; seedships concentrate elementals into omni); every
  Terminal device hangs on a field line from a Terminal source (the "on-mission" artifact limit); ancient artifacts
  carry their own source; forbidden tech is policy, not physics.
- Open in Notion: can it show nuance toward non-Earth life? Do not settle this silently; offer the literal-lineage
  reading (rigid directive, literal definition) as an option.

Its experiments (Tumult and others) follow one template: a stated purpose, an experimental variable, arms or regions
with setpoints, a control group, and the services it offers participants.

## 6. The HyperSea: how celestial life behaves

Follow `Docs/claude/ECOSYSTEM_DESIGN_PRINCIPLES.md` (LOCKED) for anything that reaches the game. In lore:
- Nothing happens to the galaxy. Infused beings and vessels expand (by about k ≈ 7.9e13) when they leave a gravity
  well, becoming a gaseous crystal whose particles stay connected over vast distances, and shrink back as they fall
  into the destination's well (Garrett, 2026-11-01). They perceive the opposite: the universe squeezed into a sponge
  they cross quickly. Interstellar hydrogen looks like a liquid only because of how much of it they cross at that size
  and speed; the hydrogen is unchanged. In game, every length scale changes together (the warp effect).
- On Tumult, infusion is a natural part of life, so its people and their ships expand as they leave; the Rim, the
  shallowest point of the well, is where they let go.
- Stars are invisible to an expanded traveller; pilots sense by Charge lines.
- Cells (20 ly) are organs of one super-organism; nuclei regrow omni; flora grows prisms; fauna eat them and grow more
  aggressive as a cell's prisms rise; slipstreams are confined, acid-open lanes of one element.
- Every creature's power must pass the biology black-box constraints above.

## 7. Recurring structures (reuse them; do not invent rival ones)

- **Four elements**: Mass, Charge, Space, Time; **Omni** is all four in balance. Game mapping: Mass = volume,
  Charge = debuff strength, Space = range, Time = maneuverability, Omni = ultimate.
- **Threes**: three domains (Ruby: hunters, the start, independent; Gold: merchants, paid contract; Jade: preservers,
  volunteer appointment); every lifeform a triple hybrid, people always with human; three vessel archetypes with
  three sub-archetypes each; magic / adaptation / technology on Tumult.
- **Gradients**: everything slides downhill in its element; "every etherion machine starts as a bow"; on Tumult,
  uphill means toward the heavy pole.
- **Scale anchors**: never restate a number without its source. Tumult: day 1 h, week 200 h, month 800 h, year 8,766 h,
  10× Earth's area, 10 g pole, 0.1 g rim, 1 g at latitude 22°.

## 8. Deliverables

- A world, system or place: an Artifact with one interactive instrument at the top (a slider or map that computes
  from the canon numbers), then a tagged fact table, the systems, the peoples, a timeline, decisions, sources.
- A fact sheet or reference: a Claude Doc.
- Write to Notion only when Garrett asks.
- Keep source files in `/mnt/project-files/<topic>/`, and save new anchors and decisions to project memory.
- When several threads work in parallel (HyperSea, Terminal, physics), message the thread you depend on with the
  primitives you are assuming before you build on them, and re-check your work against its spec when it lands.

## 9. Consistency check before you deliver

- Every number tagged; every [A] listed in Decisions.
- No effect without a field line, no power without a Ledger sink, no time reversal, nothing created.
- Primitive devices fully explained; black boxes state load, power, reach, hold, return.
- Scale matches the Fact Sheet; timeline matches the 2026 Timelines page.
- No conflict with LOCKED repo rules (ecosystem principles; PvP is petals only; a game mode never changes the vessel).
