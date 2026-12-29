# Before the Sky in the Froglet Atlas

Before the Sky is Froglet's action game on Tumult, the counterpart to Windrift (the turn-based game set there). Its
code and design live in [`froglet-studio/before-the-sky`](https://github.com/froglet-studio/before-the-sky); this page
is the Atlas's copy of what that design means for the rest of Froglet, so lore entries, laws and findings can cite it.
Everything here is design (rules and mechanics), not canon; `Docs/Canon/OWNERSHIP.md` governs.

| In the game's repository | Holds |
|---|---|
| `docs/VISION.md` | Garrett's direction of 2026-12-13: what the game is made of, and where it meets older decisions |
| `docs/ENGINE.md` | What Froglet's own engine must be able to do for it, and a phased roadmap (for Shombith) |
| `docs/HANDOFF.md`, `docs/DESIGN.md` | The browser prototype (Tumult: Overland, 11 Dec 2026, 54 rounds) and its bars |

## Garrett's direction, 2026-12-13 (summary)

- **Shared structure with Cosmic Shore.** The same places to play (Toybox, Arcade, Arena, Voyages and an app shell),
  doing very different things; the same four elements; the same domains with very similar if not the same factions,
  with a planetside presence. Cosmic Shore moves far faster than light; Before the Sky is a more realistic world. This
  supersedes the 12 December handoff's "don't lean on the HyperSea games" for structure (`finding:bts-alone-vs-shared`, answered: own identity, shared structure).
- **Vessels** are many, each with its own kit, built by the Terminal, and use Cosmic Shore's visual cues. A kit has four
  abilities: **Mass** adds material to the land (a ramp, a liquid, terrain deformed into a ramp), **Time** enhances the
  vessel's maneuvering, **Space** subtracts material (as in Cosmic Shore, where Space is also tied to reducing an enemy's mass; Garrett, 2026-12-13; `finding:space-subtracts-on-land`, answered), **Charge** attacks vehicles
  and lifeforms.
- **Every flora, fauna and person on Tumult is a triple hybrid**; people are one third human. **Pets** are triple
  hybrids with no human, follow the player and have physical and ethereal abilities by the same system.
- **The spell system is biological** and is Windrift's: out of a vehicle a player's physical and ethereal abilities are
  available; abilities are drafted, with basics for everyone, by Windrift's rules, and **characters move between the
  two games**.
- **Contraptions are the core system**: mechanics like Zelda's, supplemented by etherion physics
  (provisionally the five etherion laws, refined in use; `finding:etherion-two-models`), plus Law VI, the Tide
  (Garrett, 2026-12-19, `Docs/Lore/HyperSea/THE_TIDE.md`): one clock for the whole world, every etherion effect runs
  forward in it, and on Tumult's ground (stretch 1) physics is exact ordinary relativity. Near-zero inventory, no grind, no mining or crafting monotony.
- **Terminal gadgets are magic items**: they do not follow the contraption physics and take in etherion crystals;
  vessels are one. Raw etherion works on the contraption physics; a player carrying a crystal can do basic things of
  its element. Gadgets break the contraption rules but always pay in crystals (`finding:gadgets-outside-the-laws`, answered).

## Where it sits on Garrett's bimodal rule

Exact: rigid bodies, joints, materials, gravity by latitude, raw etherion (the etherion laws), biology (Windrift's
traits). Strikingly aphysical: Terminal gadgets and vessels.

## Sources

Garrett's message in the Before the Sky project thread (2026-12-13); Notion "Tumult Video Game" core ideas (2025-11,
`notion:2a840e33b3f58038ad4de587c17bac22`); `Docs/Lore/HyperSea/TUMULT_WORLD_MODEL.md`, `ETHERION_LAWS.md`;
Notion "Etherion Codex v4" (`notion:34540e33b3f5812d8458c950b9ef5ab5`, 2026-04-30); Windrift `docs/reference/PETS.md`.
