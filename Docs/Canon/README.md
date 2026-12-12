# The canon of Cosmic Shore

The canon is what the game *is*, said once: the laws every part of the game and the studio answers to, each traced
to the places it was first said, in every medium, with the date it was said there. It exists so a departure from
the game's own cohesion can be seen anywhere, including in places nobody thought to check.

Started 2026-12-11 (Garrett: "draw the connections that enable the canonical understanding of the game and its
systems so you can succinctly spot when we are deviating from the cohesion, the mission, the important goals").

| File | What it holds |
|---|---|
| `OWNERSHIP.md` | Froglet's first rule: the canon of the HyperSea is Froglet's, everything else is open (LOCKED) |
| `STAGE_GATES.md` | How canon is made: five gates, only the last creates canon (proposed) |
| `laws.yaml` | 16 laws by theme. Each abstracts the ledger rules it generalises (`rule:P-...`), cites dated sources in any medium, and lists what it governs |
| `findings.yaml` | Where the game departs from a law today: kind, severity, dated evidence, the cards it is about, the smallest fix. All on the Proposed layer |
| `grammar.yaml` | What each element means on every hull (Time tempo, Charge strike, Mass substance, Space reach) and a verdict for each of the 92 ability slots |
| `faction-work.yaml` | Each faction type's work, decisions, trades, key events and words, from the 2025 FigJam board, beside today's lore |

The atlas draws all of it as the **Canon** view (`froglet-tools atlas/froglet_atlas/views/canon.py`). A card a law applies to
shows that law under "Canon"; a card a finding is about carries it as a red triangle (a "?" for a question).

## The first law

**`law:canon-is-froglets` outranks every other law here** (LOCKED, Garrett, 2026-12-12): Froglet owns the canon of
the HyperSea, everything else is open, and only the final gate makes canon. The other laws are about the game's
cohesion; this one is about who decides what is true. Full text: [`OWNERSHIP.md`](OWNERSHIP.md); how canon is made:
[`STAGE_GATES.md`](STAGE_GATES.md).

## The laws

| Law | Theme | Standing | Checked by |
|---|---|---|---|
| The canon is Froglet's; everything else is open (`law:canon-is-froglets`) | Ownership | canon (locked) | `canon-ownership` |
| Nothing pops, nothing is free (`law:continuity`) | World and matter | canon | reading |
| One sea, one rule set, one word (`law:one-sea`) | World and matter | canon | `ledger-duplicates` |
| Dominance limits itself (`law:dominance-self-limits`) | World and matter | proposed | reading |
| Each element means one thing everywhere (`law:element-grammar`) | Elements | canon | `element-grammar` |
| The element level is the only dial (`law:element-is-the-dial`) | Elements | canon | reading |
| Nothing outside a vessel rewrites its kit (`law:sovereign-kit`) | Vessels and kit | canon (locked) | reading |
| The mark tells the truth (`law:hud-promise`) | Vessels and kit | canon | `element-grammar` |
| A pilot is a pair of eyes (`law:pilot-is-eyes`) | Vessels and kit | canon | reading |
| Allegiance is a domain, not a colour (`law:three-domains`) | Allegiance | canon | reading |
| A faction is what it does (`law:faction-is-its-work`) | Allegiance | canon | `faction-work` |
| Every reward opens the next door (`law:reward-points-forward`) | Progress and economy | canon | reading |
| Your Ark is you; another's Ark is the level (`law:one-ark`) | Progress and economy | proposed | reading |
| Teach one thing, in play (`law:teach-one-thing`) | Teaching | canon | reading |
| Every change is news in the sea (`law:change-is-news`) | Story | proposed | reading |
| The fundamentals decide outcomes (`law:fundamentals-decide`) | Studio and craft | canon | reading |

## How a law is made

A law is not a new rule. It is the one sentence that several rules already held by their owners turn out to be
instances of. To add one:

1. Find the instances: ledger entries (`Docs/claude/principles.json`), LOCKED rules, decisions, lore, loop
   definitions, and the same idea in Notion, Drive, Figma or FigJam.
2. Write the sentence so that it predicts a case none of the instances names. If it predicts nothing new, it is a
   summary, not a law.
3. Cite every source with its date (`at`). Use atlas ids (`rule:`, `L:`, `lore:`, `notion:`, `drive:`, `figma:`,
   `flow:`, `f:`), so the card links to each.
4. Set `layer`: `canon` only when every instance is held by an owner; `proposed` when the abstraction is Claude's and
   waits for an owner. `authority`: locked, decided, stated or derived.
5. List what it `governs`, and name a `check` if a machine can test it.

## How sources are weighed

Sources are weighed by **who holds them and when they were said**, never by medium.

- An owner's LOCKED rule or dated decision outranks anything older that disagrees.
- A newer source outranks an older one *on the question it answers*. An older source still counts where nothing newer
  speaks: the 2025 FigJam boards answer questions the 2026 repo leaves open (faction work, per-domain standing, the
  world-scale brake), and a finding says so with both dates.
- When an older source disagrees with a newer one, the finding is `stale` (the old one should be marked superseded),
  not `inconsistency`.
- Drive is read by title and date only; private, legal, financial and pitch material never enters the canon.

## Checks

`python3 ../froglet-tools/atlas/froglet_atlas canon` validates these files and runs every check. Each check reports
observations; one a finding already carries is **known**, one no finding carries is **new**. `--strict` fails on new
observations (CI runs it without, so a gameplay change is never blocked by a write-up). The Froglet Atlas check runs
it on every PR that touches the canon, the ability maps, the Codex, lore or the ledger.

| Check | What it tests |
|---|---|
| `element-grammar` | Every ability slot has a verdict; a verdict whose Codex text changed is flagged to be judged again; the Codex names the ability the map binds; every hull with a map has a Codex entry |
| `faction-work` | Every founding faction's work uses its type's words; every lore type has designed work; designed trades appear in lore |
| `ledger-duplicates` | No two live ledger entries share 40% or more of their words |
| `canon-ownership` | The README links `OWNERSHIP.md`; no file under `Docs/Lore`, `Docs/Canon` or `Docs/Pilots` is a license file or grants an open license |

When a check reports something new: judge it, then either fix the source, record a verdict, or write a finding.

## Closest across sources

The build also writes `near` ("Closest across sources") onto every card: up to three cards in other views that share
the most specific neighbours with it (Adamic-Adar over every relation; hubs with more than 300 links are skipped). It
is how a Notion page leads to the FigJam board and doc it is really about, even when no one linked them.
