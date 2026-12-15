---
name: "canon-check"
description: "Check a Cosmic Shore change, design or doc against the canon (Docs/Canon laws) and find where it departs from the game's cohesion; also add laws and findings."
---

# Canon check

The canon (`Docs/Canon/`, README there) is what Cosmic Shore *is*, said once: laws abstracted from the principles ledger, lore, loops, Notion, Drive, Figma and FigJam, each with dated sources. Use this skill before designing or reviewing anything that touches gameplay, economy, lore, factions, vessels or words, and whenever someone asks "does this fit?", "is this consistent?" or "what are we drifting from?".

## 0. The first law outranks the rest

`law:canon-is-froglets` (LOCKED, Garrett, 2026-12-12; `Docs/Canon/OWNERSHIP.md`) is Froglet's highest rule: code is open (MIT), fan works are welcome, and the HyperSea's story, world, characters, names and marks are Froglet's alone, never under an open license; only the final stage gate (`Docs/Canon/STAGE_GATES.md`) creates story canon. Check every change against it first: no open license on lore, no unreleased canon in public places, no player or contributor text copied into canon without the contributor terms, no hostile wording toward fan works. Note that a `layer: canon` design law is about the game's cohesion; story canon is only what the final gate records.

## 1. Run the checks

```
python3 ../froglet-tools/atlas/froglet_atlas canon          # validates Docs/Canon, runs element-grammar, faction-work, ledger-duplicates, canon-ownership
python3 ../froglet-tools/atlas/froglet_atlas canon --strict # fails on a departure no finding carries
```
A NEW observation is a departure nobody has written up. Judge each: fix the source, record a verdict (grammar.yaml), or write a finding.

## 2. Read the change against every law, not only the obvious one

Read `Docs/Canon/laws.yaml`. For each law, ask whether the change is an instance of it, even where no instance names this area. The value is in the overlooked case: a rule derived in ecology that applies to the meta economy (continuity: nothing minted from nothing), a HUD rule that a kit table breaks (the mark tells the truth). Say which laws it touches and how.

The element grammar: Time = tempo (rates, cooldowns, durations, speed), Charge = strike (harder harm), Mass = substance (more/bigger matter), Space = reach (range, zones). Any new or changed ability scaling gets a verdict in `grammar.yaml` (update `seen` to the Codex text).

## 3. Weigh sources by holder and date, never by medium

- An owner's LOCKED rule or dated decision outranks anything older.
- Newer outranks older on the question it answers; older still counts where nothing newer speaks (the 2025 FigJam boards answer faction work, per-domain standing, the world-scale brake).
- Older disagreeing with newer = a `stale` finding, not an inconsistency.
- Drive by title and date only. Private, legal, financial, pitch and investor material never enters the canon or the map (outside guests can open it).

## 4. Write a finding

In `Docs/Canon/findings.yaml`: `id: finding:<slug>`, title, kind (inconsistency | gap | drift | stale | question | duplicate), law, severity (high = players feel it, medium = designers build on the wrong thing, low = words/records), says, evidence `[{id, at, says}]` with atlas ids and dates, targets (atlas ids the card pins to), suggest (smallest fix), check. Validate every id against the built atlas (`Docs/LoopAtlas/views-out/atlas.json` xref; `f:` ids are repo paths). Use YAML `>-` for long text.

Findings are Proposed: insights for an owner. Never graduate, never change an owner's area because a finding says so.

## 5. Add a law (rarely)

A law is the one sentence several owner-held rules are instances of, and it must predict a case none of them names. Cite every source with its date, set layer (`canon` only if every instance is owner-held, else `proposed`), authority, abstracts, governs, check. Add a machine check in `froglet-tools atlas/froglet_atlas/canon.py` (`RUNNERS`) when one is possible, plus a negative control in `self-test`.

## 6. Finish

`froglet_atlas self-test`, `check`, `canon --strict`, `build`. The Canon view and each card's "Canon" and "Closest across sources" boxes show the result. Republishing the map waits for Garrett's OK.