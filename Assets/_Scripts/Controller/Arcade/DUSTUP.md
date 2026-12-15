# Dustup (`GameModes.Dustup = 59`)

> **Flown by the Tiger Moth since 2026-10-29**, when it replaced the Butterfly (`R_VesselActions/TIGER_MOTH.md`): the
> same airframe, dust and modes. "Butterfly" below
> means that airframe.
>
> **2026-12-01: the fun pass and the petal bank** (sections "Fun pass" and "The petal bank" below). The dust takes
> only petals a rival holds, and at I1 nobody held any: the mode now lays a bank of elemental crystals that grow
> back, and an AI hunts rivals who hold petals and banks a crystal when none does.

The Butterfly's **CHARGE** game — a dust duel. The Butterfly carries no gun; its one weapon is the
**Scale Dust**, a capsule that hangs **below** the hull while it is in Dust mode. So a rival is hit
by flying **over** them. While an opposing pilot stays in the dust it **shreds** them: one petal of
one random element they hold, once a second at Charge 0 and ten a second at Charge 10 (since
2026-10-31, `TIGER_MOTH.md` §1.3). Every 3.2 petals shredded pays one **dusting** (a Strike's fleet
price, so the score stays proportional to the petals); the first **DOMAIN** to the point target wins.

It is one of the Butterfly's four element games, one per element and one per genre petal
(`ModeGenre`): **Waystation** is Time (a race), **Tapestry** Mass (making mass),
**Sirocco** Space (destroying mass), and this is Charge (working other pilots over).

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigameDustup.unity` |
| Controller | `DustupController : MultiplayerDomainGamesController` |
| Metric | `ScoringMetric.CombatPoints` (8) — **reused** |
| Rule | `DustupScoringRuleSO` — a dusting (`CombatHitClass.Strike`) is 1 point, every other class 0 |
| Turn monitor | `DustupPointTurnMonitor : CombatPointTurnMonitorBase` |
| Target | `EndConditionOverridesSO.dustupPointTarget` (**4**; 10 until 2026-10-26, when it was unreached at 211 s) |
| Comeback | rate **1.5** — a quarter of the race behind (1 dusting) buys 1.5 element levels |
| Arena | Dog Fight's **Boneyard**, referenced read-only (four intensity configs), plus the mode's own **petal bank** |
| Objective arrow | `BendsObjectiveProvider` — the nearest pilot you may dust |
| Generator | `Tools/Build/author_dustup_assets.py` (`--check`) |

## The loop, in the Butterfly's own terms

1. **Flip to Dust mode** (right trigger). The wings fold, the wake narrows to a line, and a fall of
   motes in your domain's shielded colour appears **under** the hull — the capsule, 24 across and
   60 long at rest.
2. **Get above a rival.** Both of you turn at 45°/s. The duel is won by whoever finds the other
   first and gets on top — the Boneyard's wrecks are somewhere to lose a pursuer and somewhere to
   wait above a canyon.
3. **Stay on them.** The dust shreds one petal a second at Charge 0, ten a second at Charge 10, and
   each shred is stolen: the petal is yours. Each shred silences the rival for one petal's worth, and
   every 3.2 petals is one dusting. An ALLY in the dust is cleansed instead (silence and temporary
   debuffs lifted). Charge 5 is *Toll Gate*, the wormhole's toll, not a deeper shred.
4. **Hovering now pays.** Until 2026-10-31 the dust took once per pass (a skimmer runs its vessel
   effects on entry), so the duel was "break off and come round again". The dust's reporter now
   re-runs every frame a rival stays inside (`repeatWhileInside`, driven by `ButterflyDustField`), so
   time in the dust is what scores. A rival with no petals left is shredded for nothing and scores
   nothing.

The other two elements matter too: **Space** lengthens the capsule (60 → 150), which is reach, and
**Time**'s Fold is the best way to get above someone who has not seen you yet. **Mass** mode still
exists — a wide wake laid across a canyon is a wall — but it switches the dust off.

## What the mode reuses, and the one thing it adds

**Nothing outside the mode is edited.** The dust container has carried a Strike-class
`VesselCombatHitBySkimmerEffectSO` (`ButterflyCombatHitBySkimmerEffect`, 1 s same-victim window,
`requireOwningMachine`) since the hull shipped, so every dusting was already **counted** in every
mode; `DustupScoringRuleSO` is the first rule that **pays** for one. The generator asserts both
halves of that assumption — the reporter is still Strike-class, and it is still in the dust
container — because if either moved, the scoreboard would sit at zero with nothing to say why.

**The one addition is `ButterflyAutopilotModeDriver`**, shared by all three new Butterfly games.
`AIPilot` writes a stick and a throttle and nothing else, and a Butterfly spawns in **Mass** mode,
so without it every AI would fly the whole match with its only weapon switched off — an all-AI
domain that cannot play (the Tollway rule). It presses the mode switch through
`PerformShipControllerActionsReplicated` (an AI is simulated server-only, and the mode is
simulated on every peer), finds the control by capability (`TryGetBoundAction<SpreadWingsActionSO>`),
and reads the mode **back** off `SpreadWingsActionExecutor.IsDustMode` rather than counting its own
presses — a toggle a driver counts drifts the first time a press is lost or doubled.

## AI

Every AI Butterfly **hunts**: it holds Dust mode for the whole turn and steers to a point **above**
an intercept on the nearest opposing pilot (humans preferred by `aiHumanFocus`), above along its
**own** up axis because the capsule hangs along its own down (`aiDustHover` 30 = half the resting
capsule). A hull flown *at* a rival meets them with its body and misses with its dust. With no rival
it flies to the arena centre. Steering is `SetExternalTargetProvider` and nothing else, cleared on
despawn, on the whistle and on replay.

## Numbers

| | value | why |
|---|---|---|
| target | 4 | 12.8 petals shredded: 12.8 s of dust contact at Charge 0, 7 s at Charge 5, 1.3 s at Charge 10, on rivals who hold that many (10 until 2026-10-26) — **re-tune after a playtest** |
| petal bank | 18 / 12 / 8 / 6 crystals, regrow 10 s | what there is to shred at I1; scarcer up the ladder (section "The petal bank") |
| points per dusting | 1 | the only scoring event, so it needs no weighting |
| min players / domains | 2 / 2 | a **rule**: the dust spares teammates, so a solo lobby has nobody to score on |
| spawn ring | 40 outside, floor 700, Symmetric | Dog Fight's own — the Boneyard has no nucleus |
| `noNucleusSpawnRadius` | 420 | Dog Fight's — without it every omni crystal spawns at the exact centre |

## Fun pass (2026-12-01, elemental loop step 1, on paper)

Scored on the six dimensions of `Docs/AI_SYSTEM/TIME_GAME_FUN_SCORES.md` from the code, this doc and the one
measurement there is (the 10-point target unreached at 211 s). Nobody has flown it, so Rivals and Fairness are low.

| | Verb | Flow | Ladder | Feedback | Rivals | Fairness | Fun | Floor |
|---|---|---|---|---|---|---|---|---|
| Before | 7 | 3 | 3 | 5 | 3 | 3 | **4.0** | 3 Flow / Ladder / Fairness |
| With the petal bank (est.) | 7 | 6 | 6 | 5 | 4 | 5 | **5.5** | 4 Rivals |

- **The abilities and the game together.** The Tiger Moth's Charge is the Scale Dust on pilots: it steals one petal
  of one element the rival HOLDS, once a second at Charge 0 and ten a second at Charge 10, and a dusting is 3.2
  petals. So the score is made of rivals' petals, and nothing else in the kit scores.
- **The lowest floor was the same thing three times: nothing to take.** At I1 every hull starts at rest
  (`ElementLadder`), so no pilot holds a petal, and the cell gives one omni crystal. Flow: no rival was worth
  chasing. Ladder: I1 could not score until somebody found that crystal. Fairness: a rival stripped to zero pays
  nothing, so a match could stall under the target. That is why 10 points was not reached in 211 s.
- **Raised through the environment, not the kit:** the petal bank (next section). The vessel is not changed.
- **What is still low.** Rivals: the hunters are hand-set and unflown; their hover is a guess (Known limitations).
  Feedback: a shred shows on the victim's flowers and the thief's, and there is no sound slot for it.

## The petal bank (2026-12-01)

Elemental crystals scattered through the Boneyard (a 420 u shell, a fixed seed, one random element each) that grow
back 10 s after they are taken. Laid and regrown by the mode on every peer (`DustupController.Bank.cs`, Tapestry's
recipe); the Boneyard's cell configs are not edited, because Dog Fight and Salvo share them.

**Held as a standard (2026-12-11, Loop Atlas hole sys.petals 1).** `Tools/Build/charge_wildlife.json`'s
`petal_sources` names this bank, and `author_charge_wildlife.py --check` (a ship gate) finds every Charge card that
scores on petals a rival holds by itself - an asset whose script implements `IPacedContactPetalTake`, or a rule on
`ScoringMetric.PetalsTaken` - and fails one with no bank row, or a bank that is empty at I1, never grows back or no
longer matches `DustupSettings.asset`. On 2026-12-11 Dustup is the only such card: every other Charge card scores a
hit whether or not the victim holds petals (`CombatHitDrain.TryAdmit`). Creatures are petals too (every one drops
its elemental crystal), but only after a kill, so they are not counted as the source.

A crystal is a petal you carry, and a petal you carry is what a rival's dust is after. So banking is a decision:
it makes your own dust stronger (a Charge crystal is shred rate, a Space crystal is reach) and makes you worth
dusting. A stolen petal goes to the thief, so the pilot who has been winning carries the most and is the best target.

| Rung | Bank | What the rung adds | Boneyard prisms |
|---|---|---|---|
| I1 | 18 crystals | the bank is the only source of petals: bank, or wait above the crystal a rival wants | 9,043 |
| I2 | 12 | every hull starts at Charge 5 (the standard ladder): worth 1.5 dustings at GO, shredding about 1.8 a second | 16,100 |
| I3 | 8 | team Charge crystals (the standard ladder): your shred rate grows where a rival cannot take the crystal | 24,807 |
| I4 | 6 | Charge fauna (the standard ladder), the thickest wreckage, and the fewest crystals: a petal is rare | 34,654 |

Supply against the target: 4 dustings is 12.8 petals. At I1 a 1v1 needs the rival to have banked about 13 crystals
over the match; 18 stand at once and each slot refills in 10 s. At I4 a rival starts with 5 petals (1.5 dustings)
and the bank adds 6 at a time.

**The AI** (`DustupController.ArmHunters`, inputs only): a hunter weighs a rival who holds no petals as four times
farther away (`aiEmptyRivalPenalty`), and when its chosen rival holds none it flies for the nearest bank crystal
within 600 u (`aiCrystalReach`) instead. That is also what puts petals on the bots for a person to take.

## The numbers: measured, modelled, guessed (2026-12-01)

| Number | Value | Standing |
|---|---|---|
| The 10-point target was not reached | 211 s without a winner | **Measured** (2026-10-26, `Docs/ARCADE_MATCH_LENGTH.md`); the only measurement this game has |
| Hulls hold no petal at I1, 5 Charge petals from I2 | 0 / 5 | **Read from code** (`ElementLadder`: I1 at rest, level 5 in the game's element from I2) |
| Shred rate | 1 petal a second at Charge 0, about 1.8 at Charge 5, 10 at Charge 10 | **Read from the asset** (`shredInterval` 1 s to 0.1 s) |
| Target | 4 dustings = 12.8 petals | **Guess**, never reached or timed |
| Bank size and regrow | 18 / 12 / 8 / 6, 10 s | **Guess**, sized so a 1v1 at I1 can supply 13 banked crystals in a match |
| Match length | about 90 s wanted | **Unknown**: no model. It depends on how often a hull gets above a rival, which nothing here predicts |
| AI hover, human focus, empty-rival penalty | 30 u, 3x, 4x | **Guess**, hand-set |

**What to measure in the flight.** Switch the `[Arcade]` channel on (FrogletTools > Toolbox > Logging) before the flight: when a match ends the host prints one line (`[Dustup] I<n> ended at <s> s ...`) with: the match length, the
target, dustings by team, how many bank crystals were taken and regrown, and the petals each pilot ended with.
One match a rung gives:

- match length against 90 s, per rung (the target's first real number);
- crystals taken a minute (is the bank used, or ignored?);
- petals held at the end (a winner on 0 petals and losers on many means the dust is not connecting);
- by eye: seconds of dust contact it takes to get above an AI and stay there, and whether the AIs bank at all.

## Verification status

**Type-checked, not run.** The three scripts are in the open editor's `Assembly-CSharp.dll` (2026-12-01), so the
original controller, rule and driver compile in Unity. The petal bank and the petal-aware hunt were type-checked
with Unity's own Roslyn and references outside the editor (2026-12-01), not by an editor compile, and no test
covers them. Also proved: the generator's `--check`, and the clone's diff against its donor (the identity, the
four AI hulls, the spawn ring, the crystal volume and the four cell configs, and nothing else). Not proved: that
it plays. `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Dustup: the petal bank".

## Known limitations

- **The target is reasoned, not measured, and the shred changed what it measures.** It was ten
  passes; it is now 32 petals' worth of dust contact (32 s at Charge 0, 3.2 s at Charge 10), and a
  rival stripped to zero petals stops paying. A play-test number.
- **The AI's hover is a guess at geometry it does not control.** `AIPilot` owns the vessel's roll,
  so "above along its own up" is only right while the AI flies roughly level. If bots overfly
  rivals without dusting them, `aiDustHover` is the dial.
- **Wildlife is not scored.** The dust also withers opposing-domain fauna and nourishes your own
  (`sparesOwnDomain` on the Butterfly's wither effect), which in a one-colour swarm is asymmetric by
  domain — so creature kills are deliberately left unpaid rather than handed to whoever does not
  share the swarm's colour.
- **The preview is open-ended**: it scores on rival pilots and a solo preview has none.
- **Card art** is rendered by `/cardart` (MODEL tier over the Boneyard at intensity 2: a Butterfly's dust
  capsule falling across a rival below it). It is staging, not a screenshot.
