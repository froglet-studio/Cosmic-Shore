# Termite Lab: the queen who flies her deck

Page: `Docs/Studios/TermiteLab.html` (built by `python3 Docs/Studios/TermiteLab/build.py` from `src/`; the model is
`src/core.js`, the input-only bots `src/bots.js`, the scorecard `src/batch.js`). Branch `cece/exciting-thompson-wdi3wm`,
2026-12-09, Garrett's ask ("revive the termite ... between the Angler and the Starlings ... give Clash Royale players a
better time than Clash Royale"). Artifact link: see `.claude/skills/labmaker/CATALOG.md`.

**Where it stands after six rounds:** the deck works as a Clash Royale-style economy once two holes are closed (R5: a
swarm needs an answer the queen FLIES; R6: a push has to land). Spam now loses everywhere, pushing beats trickling,
flying and placing each decide most of a match, and the expert beats a sloppy rookie 0.70-0.75 at I2. **Three things
are still not fun, and are the next round:** the I3-I4 rungs (fleet gunners drown the deck), the race at I3+ (cards
barely beat no cards), and the duel's first minute (about 4 hits in 120 s at I1). Nothing here is in Unity yet.

## Design brief: the Termite revival, 2026-12-09, cece/exciting-thompson-wdi3wm

```
The fundamental it serves      composition with the fundamentals: the deck spends pheromone on castes that are
                               prisms, mass and petal hits, nothing beside them (P-vessel-35)
The principles it obeys        P-vessel-02/11/12/14 (petals only, silence removes harm), P-vessel-07 and -34 (no unit
                               moves a vessel or takes its controls), P-vessel-20 (hull + games + four abilities with
                               L5s as one package), P-vessel-10 (a spaceship inspired by a termite queen), the LOCKED
                               four-icon row (one slot per element), "a game mode never changes the vessel"
The one it comes closest to    P-vessel-32 (Yash: no new vessels unless an owner asks). Garrett asked on 2026-12-09;
                               Termite is an existing class (VesselClassType.Termite = 8, prefab on bleeding-edge)
                               being revived, not a new one. P-vessel-05: the 2026-09 hull was a C# HullForm; the
                               revival's hull comes from /vessel-model.
What it changes for a player   you fly a slow queen whose trail is a lane: cards played on it march your castes back
                               along it, and a chasing swarm breaks in your wake
The cheapest prototype         this lab
Who judges it, and where       Garrett, on the page (Play mode, then the decision log); Yash for the AI plan step
The retire condition           a human who plays both says a card battler on a lane is more fun than flying the queen,
                               or that flying the queen is busywork between card plays
```

## The itch, as columns

Clash Royale's loop is: a shared, slow economy (elixir) -> a choice of card per pip -> where you put it -> counters ->
when you commit (a push) -> the push lands on a tower. Each is one column on the scorecard (`batch.js`):

| Clash itch | Column | Healthy reads as |
|---|---|---|
| Every pip is a choice | `choice` (share of plays made with 2+ cards affordable), `leak` (time at the cap) | choice high, leak ~0 |
| Cheap spam is answerable | spam vs expert (head-to-head) | spam loses |
| When you commit matters | expert (push) vs trickle, bank vs expert | push >= trickle |
| Where you put it matters | expert vs scatter (same cards, random placement) | well above 0.5 |
| Counters | the counter table firing (soldier > worker/sapper, alate > soldier/escort, Autothysis > alate) | spam and mono-card lose |
| The push lands | `qhits` per match, `fights` per minute | both high at I1-I2 |
| Comebacks, tension | `swings` (lead changes), `comeback` (won from behind at half) | above 0 |
| **Better than Clash: you fly** | expert vs autopilot (same cards, the queen roams on her own) | flying decides a lot, but less than the Angler's aim |

**Between the Starlings and the Angler.** The Starlings' lab found card choice is the whole skill and flying adds
little ("speed without turning is a trap"). The Angler's lab found every unit must obey at once and the pilot aims
each beam. The Termite sits between: flying lays the lane and the wake (so it matters), but units act on their own once
placed (so it is not aiming). Measured at R6, I2: expert vs autopilot **0.82 duel / 1.00 brood**, expert vs scatter
**0.95 / 0.90**.

## The ability matrix (R6 deck; L5 upgrades proposed, not built)

Each element is one ability-row slot holding a PAIR of cards that flips on play (Clash's 8-card cycle in four icons).
Turning a slot over without playing costs 1 pheromone (R4+). Pheromone: 10 cap, regen 0.357/s at Time 0 to 0.714 at
Time 10 (the old `TermitePheromoneActionSO`, Clash's pace). An Omni crystal adds +1 to every element and +2 pheromone.

| Element | Cards (cost) | What the element scales | Level-5 upgrade (proposal) |
|---|---|---|---|
| **Time** | Alates (2) ↔ Surge (2) | pheromone regen 0.357 -> 0.714/s; queen cruise 70 -> 112; alates 5 -> 8; Surge 4 -> 8 s | **Second Flight**: alates survive their first touch of rival mass (the wake costs them a wing, not their life) |
| **Charge** | Soldiers (3) ↔ Autothysis (3) | blast diameter 60 -> 120; soldiers 4 -> 6 | **Last Bite**: a soldier that dies bursts as a quarter-size Autothysis |
| **Mass** | Workers (2) ↔ Mound (4) | workers 4 -> 7 and their carry; mound seed prisms 24 -> 48 | **Royal Chamber**: a mound's seed prisms arrive shielded |
| **Space** | Sappers (3) ↔ Tunnel (2) | sapper break 3 -> 6 prisms a strike; tunnel jump 250 -> 500 u | **Galleries**: two live holes connect; flying into one brings the queen out of the other |

Castes (`CASTES` in core.js): soldier (slow, guards, presses hulls at a lane's end), alate (fast, bites hulls, clears
wild plugs, breaks on rival mass), worker (grazes and carries mass to a mound), sapper (tough, breaks structures),
escort (the 2026-09 Queen Drones, kept for R1). No unit moves a vessel or touches its controls; a unit's bite is a
scored hit through the one gate (latch 2 s per attacker per victim), and a silenced queen's units are harmless.

**The lane rule** (R2+): a unit card played within 80 u of a fresh point of your own trail (fresh = laid in the last
20 s) retraces the trail toward its oldest fresh point, then does its caste's job. Real termites recruit along
pheromone trails; here the queen's flight IS the order. Off the lane, soldiers guard and alates patrol 120 u.

## The three games (one per core element; a mode never changes the vessel)

| Game | Element / arena game it trains | Rule | I1 -> I4 |
|---|---|---|---|
| **Nuptial Flight** | Time / Regatta | 7 switches, 3 laps, fastest wins | switch radius 90/75/60/50; wild plugs 0/6/8/10 a switch; plugs shielded 0/0/0/50%; gunners 0/0/1/2 |
| **Mandibles** | Charge / Broadside | two queens, 120 s, most petal hits | rival rookie / banker / expert / expert; gunners a side 0/0/1/2 |
| **Termitarium** | Mass-Space / Brood Rush | hold the nucleus with mass; every 30 s the claim hatches a brood; first to 3 | rival rookie / banker / expert / expert; builders 0/0/1/1, gunners 0/0/1/2 |

## Rounds (newest first). Every number below was re-run on the R6 code (scratch runners `h2h.js`, `ladder.js`)

### R6: a push lands (soldiers press)

**Changed:** soldiers that reach their lane's end press any rival hull within 320 u (Clash's "a push that crosses
the bridge hits the tower": the queen is the tower, the lane is the bridge).

Head-to-head, I2, 10 seeds x both seats (row beats column):

| Mandibles | expert | trickle | rookie | bank | spam | autopilot | scatter |
|---|---|---|---|---|---|---|---|
| expert | 0.53 | 0.55 | **0.70** | 0.50 | **0.85** | **0.82** | **0.95** |
| spam | 0.13 | 0.30 | 0.10 | 0.30 | 0.55 | 0.82 | 0.45 |

| Termitarium | expert | trickle | rookie | bank | spam | autopilot | scatter |
|---|---|---|---|---|---|---|---|
| expert | 0.60 | 0.75 | **0.75** | 0.35 | **0.70** | **1.00** | **0.90** |
| bank | 0.45 | 0.60 | 0.85 | 0.45 | 1.00 | 0.95 | 0.95 |

Noise: a self-match should read 0.50; it reads 0.40-0.60, so the band is about ±0.1.

The ladder (expert, 6 seeds; the rival is the rung's):

| | Flight (s, none) | Mandibles win / hits | Termitarium win / broods margin | 
|---|---|---|---|
| I1 | 117 (150) | 0.67 / 4.7 vs 3.8 | 1.00 / +3.8 |
| I2 | 149 (156) | 0.50 / 11.8 vs 10.0 | 0.33 / -1.2 |
| I3 | 148 (161) | 0.33 / 7.8 vs 24.2 | 0.33 / -2.2 (no cards: 0.50) |
| I4 | 167 (169) | 0.25 / 8.8 vs 38.8 | 0.33 / -0.9 (no cards: 0.33) |

**Found (why it still isn't fun):**
1. **I3-I4 drown the deck.** One or two fleet gunners a side take 24-44 hits from the queen in 120 s, and in the
   Termitarium "no cards" ties the expert at I3. The gunners shred castes (alates have 1 hp). In team play the
   Termite's contribution vanishes. Candidate fixes (next round): the castes are worth more against hulls than
   against castes (a soldier press silences a gunner, so the queen's lane becomes the team's shield), or the gunners
   at I3-I4 hunt the nucleus, not the queen.
2. **The race pays only at I1.** Cards save 33 s at I1 and 2-12 s at I2-I4; at I2 the rookie's misplays lose to no
   cards (163 vs 156). The Time game needs a card that is the race (a Surge line, or alates that pre-clear the next
   two switches) rather than a tax.
3. **The duel's first minute is empty.** About 4-5 hits in 120 s at I1. The queens circle at 330 u while castes
   fight in the middle. A Charge crystal heart in the middle (Hood's pattern) would give the queens a reason to meet.
4. **Banker = expert.** Saving to 9 and pushing is as good as the expert's "answer threats, else push at 7". Good
   for Clash's itch (the push is the skill), but the expert should be beatable by reading the rival's bar.

### R5: the wake breaks the swarm (superseded by R6)

**Changed:** alates break on rival mass (the alate and the prism both go), so a queen drags a chasing swarm through
her own wake; Surge costs 2 (was 1). The expert answers a threat at once and otherwise banks to 7 and pushes.

**Why:** at R4 the spammer beat the expert 27 to 10 hits in the duel by cycling the Time slot (Alates 2, Surge 1:
145 alates and 140 surges a match). A cheap heat-seeking swarm with no answer the queen can fly is the whole hole.

**Measured:** spam went from winning 0.95 (R4, vs expert, both games) to 0.13-0.40 (R6). Flying went from 0.60 (R4,
expert vs autopilot, duel) to 0.82. Push vs trickle: 0.55 duel, 0.75 brood.

### R4: element purity, turn-over, crystal tempo (superseded)

Autothysis stops breaking prisms (Charge is not Space), a slot can be turned over for 1 pheromone, an Omni crystal
gives +2 pheromone, a side behind regens 25% faster. **Found:** spam beat the expert 0.95 in both games (above).

### R3: counters + living mounds (superseded)

The counter table, mounds that hatch workers, leashed alates, the burrow. **Found:** the control index sat between the
Starlings and the Angler (duel flying 0.58, placing 0.57), but spam beat the expert, Autothysis won the Mass-Space game
by wiping nucleus mass, and the Mass slot got stuck.

### R2: lanes + the caste deck (superseded)

The lane rule and the four caste pairs. **Found:** cards matter, but bites were spammed into silence lock (fixed with
the latch), alates were heat-seekers (placement 0 in the duel), and the race leaked 41% of its pheromone because half
the deck is dead in a race.

### R1: the 2026-09 deck (baseline)

Autothysis ↔ Team Crystal, Queen Drones ↔ Mound Drones, Teleport ↔ New Mound, Time passive. **Found:** the Termite
had no way to land a petal hit in the duel; placement decided nothing (escorts follow the queen, mound drones go to the
mound); Team Crystal is a dead card; Teleport only matters in a race; a passive Time slot leaves a three-card hand. The
2026-09 playtest's "flying and the deck are two jobs at once" is what the lane rule answers: flying IS the order.

## Checked

- `node .claude/skills/labmaker/verify_lab.cjs Docs/Studios/TermiteLab.html`: PASS (no console error, no page
  overflow at 1600x900 or as an iPhone 13, every `__lab` hook, SPEC keys in SHIPPED and in range, manual clock,
  deterministic `runBatch` within and across loads).
- Screenshots read at 1600x900 and 390x844, mid-match in Watch mode (Termitarium and Mandibles, t = 30 s): no overlap;
  the hand fits two-by-two on the phone.
- The bots write only `input.tx/ty/play/turn`; the human's pointer and keys write the same fields.

## Does NOT model

A 2D top-down stand-in for a 3D cell; the gunners and builders are stand-ins for fleet hulls, not real Sparrows;
no fauna eats trail; the real hull, its camera and the Unity commander controls; frame time on a phone; network
latency. Numbers marked "lab" in `core.js` have no game field yet.

## Decisions needed (Garrett)

1. **Is the lane rule the Termite?** Flying lays the order; the castes march it. Play Mandibles and Termitarium at I2
   in Play mode and say whether flying felt like the game or like busywork.
2. **The R7 direction for I3-I4:** castes that matter against hulls (a soldier press silences a gunner), or gunners
   that hunt the nucleus instead of the queen.
3. **The four L5s** above (Second Flight, Last Bite, Royal Chamber, Galleries): keep, change or strike.
4. **The models (built 2026-12-09, awaiting your flight):** the queen hull (`Termite.fbx`, `specs/termite.py`, on the
   Manta's rig, swapped into `Termite.prefab` by guid) and the worker drone (`TermiteDrone.fbx`, `specs/termitedrone.py`,
   swapped into `TermiteDrone.prefab`). The game has one drone today, so the soldier, alate and sapper castes get models
   when the caste mechanic is decided (R7 above), not before: an unwired model is a dead asset.
