# Froglet's first rule: the canon of the HyperSea is Froglet's

**LOCKED, Garrett, 2026-12-12. This rule outranks every other rule, law, plan and habit in every Froglet repository,
document and session. Where anything else disagrees with it, this rule wins and the other is wrong.** It is
`law:canon-is-froglets` in [`laws.yaml`](laws.yaml), the first law of the canon, and every other Froglet repository
points here.

## The rule

Froglet keeps one thing: **the canon of the HyperSea**. Everything else Froglet makes is open to discover, learn from
and build on.

In Garrett's words (2026-12-12):

> "Anyone can discover, learn from, and build on what we do, but only we can update our codebases."
>
> "We don't want to inconvenience those who build. They should not have to worry or consider getting in trouble for
> creating art that builds on anything we do."
>
> "We are fine with fan art, fiction, etc. but the single thing that Froglet Games should own is the canon of the
> HyperSea. We want to create a stage gate structure where we could enable players to crowd source content, but each
> stage gate will need rigor, and only the final gate creates canon. The canon of the HyperSea is the most valuable
> thing we must maintain control of. Then all the multimedia cross pollination in the future revolves around people
> who care about and connect in our universe wanting to discover more of its secrets and care about the evolution of
> its stories. Star Wars, Dune, Marvel, and the Cosmere all do this very well. That is the true property of Froglet
> Games and what every individual property only needs to break even in order to support."

So every game (Cosmic Shore, Slipstream, Tumult's two games, and any that follows) is a door into the HyperSea. A game
only has to pay for itself; the canon is what Froglet is building.

## Three layers

| Layer | What it covers | Who may use it | Who may change it |
|---|---|---|---|
| **Code** | Source code, tools, build scripts, shaders, tests | Anyone, under the MIT license | Only the Froglet team: repositories are publicly readable and only the team can write |
| **Canon** | What is true in the HyperSea (below) | Fans, freely, for fan works (next row); nobody else as if it were theirs | Only Froglet, and only through the final canon gate ([`STAGE_GATES.md`](STAGE_GATES.md)) |
| **Fan works** | Fan art, fiction, music, videos, streams, mods, tabletop homebrew, wikis, cosplay | Welcome, with no permission needed and no fear of trouble; they are the fan's own work | The fan. A fan work is never canon unless it passes every gate |

**The canon** is: the HyperSea's history and its present; its places, peoples, clades, factions, creatures and
lifeforms; its pilots and every other character, their names, faces, voices and stories; the physics and laws of the
sea as told in the fiction; the names of things in the world; and Froglet's marks (Froglet, the game titles, logos).
Game rules and mechanics are not canon: as ideas they are free to everyone, and the code that runs them is MIT.

## What the rule means in practice

For every person and every Claude session, in every repository and document:

1. **Never put canon under an open content license.** No Creative Commons (any variant, CC0 included), no public
   domain dedication, no MIT, Apache or GPL grant that names story, lore, characters, names or art. Code stays MIT.
2. **Say which layer a file is in.** A repository's README states that MIT covers its code and that the HyperSea's
   story, world, characters, names and marks are Froglet's, all rights reserved. A new repository gets that notice
   on its first commit.
3. **Nothing becomes canon outside the final gate.** A design doc, a lore proposal, a Claude session's draft, a
   player's note and a team member's pitch are all *proposals*. Only the final gate (the canon keeper's decision,
   recorded) makes canon. A `layer: canon` law in this folder about game design is not story canon; story canon is
   what the final gate records.
4. **Never make a fan feel at risk.** Public text about fan works is friendly and plain: they are welcome. Takedowns
   are reserved for confusion (a fan work passed off as official or as canon), for use of Froglet's marks as if the
   work were Froglet's, and for harm; never for a fan making something.
5. **Contributions to canon need terms first.** Anything a player, tester, contractor or collaborator writes can
   become canon only once they have agreed to the canon contributor terms (being drafted for counsel; see "Legal
   drafts" below), with credit to them. Until then a submission may inspire Froglet's own words but is not copied
   into canon.
6. **Unreleased canon stays private.** Public repositories hold only canon already released to players (the rule
   Tumult follows for `docs/canon/public.jsonl`). Unreleased story beats and named canon characters stay in
   Froglet's private canon home.
7. **Third-party material is not Froglet's to license.** Assets, music, fonts and libraries under their own licenses
   (`Docs/THIRD_PARTY_REGISTER.md`) keep them. Never relicense them, and never put them in the canon.

When a change would break any of these, stop and ask a co-owner of canon (Garrett first) before going on.

## How canon is made

Players, testers and the team may all propose; only Froglet makes canon. The process is a series of gates, each with
its own rigor, and only the last one creates canon: [`STAGE_GATES.md`](STAGE_GATES.md) (proposed design, 2026-12-12).

## Legal drafts

Two documents put this rule into legal form: a **fan content policy** (what fans may freely do) and a **canon
contributor agreement** (so a contribution can become Froglet's canon, credited). Both are drafts for a lawyer to
review and are kept out of public repositories until counsel signs off (`Docs/Legal/README.md`). Nothing in this
folder is legal advice.

## Where the rule is repeated

The rule is said once, here. Each of these points to it and must never restate it differently:

- Cosmic Shore: `CLAUDE.md` (first section), `Docs/claude/LOCKED_RULES.md`, `README.md`, `Docs/Canon/laws.yaml`
- Tumult (`froglet-studio/TumultTTG`): `CLAUDE.md`, `README.md`, `CONTRIBUTING.md`, `docs/reference/CANON.md`
- Slipstream (`froglet-studio/Slipstream`): `CLAUDE.md`, `README.md`
- Every new Froglet repository: its `CLAUDE.md` and `README.md`, from its first commit

`python3 ../froglet-tools/atlas/froglet_atlas canon` runs the `canon-ownership` check on this repository: the README notice is
present and no file under `Docs/Lore`, `Docs/Canon` or `Docs/Pilots` grants an open content license.
