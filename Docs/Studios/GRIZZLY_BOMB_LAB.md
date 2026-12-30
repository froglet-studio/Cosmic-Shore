# Grizzly Bomb Lab

A playable design lab for the Grizzly's trigger bombs and the Time game built on them (Grizzly Time, the powder kegs).
It exists to answer one question before anything changes in the game: **which way of throwing yourself with your own
bomb is the most fun to fly?** Round 1, 2026-12-30. **Yash chose C, plant and pop, the same day, and it is built in the game**
(`Assets/_Scripts/Controller/Vessel/R_VesselActions/GRIZZLY_TRIGGER_BOMBS.md`, "Plant and pop"). The keg proposal
below got no answer and is not built. Nobody has flown C in the game yet.

- **Live page (private artifact):** https://claude.ai/artifact/SwcmyS41Wj2r1kBKSPNJUz
- **Source:** `Docs/Studios/GrizzlyBombLab/index.html` (the page) and `sim.js` (the simulation: no drawing, no random
  draws). The page and the check run the same step.
- **Check:** `node Docs/Studios/GrizzlyBombLab/check.cjs` (the shipped launch sums, the course, each option's rule,
  and the pace table below).
- It is a lab with its own artifact (`/vessel-studio` section 0), not a page of the shared Vessel Studio. The Grizzly
  has no studio page.

## Why a lab: what the audit found (read in code and docs; no game was run)

1. **Hands, not powder, limit a pilot.** One forward throw is pull, release, pull, release inside about a second.
   The recorded hand flights (`GRIZZLYTIME.md` section 0.1) held 0.66 to 0.81 of the powder meter: pilots could not
   spend what they had. The lab's pilot with human hands holds 0.80 on the same gesture.
2. **Throw, then crawl.** A throw is 300 u/s for one second (about 300 u). Then the hull is back at 50 u/s until the
   next bomb is fired, frozen and passed. The throw cannot be steered.
3. **A good pop earns nothing.** The throw sits on its 300 u/s ceiling, so a bomb blown at the blast's edge still
   carries 273 u against 300 u for one blown right behind the hull (computed by the check).
4. **Time barely reaches the race.** Rush costs 0.25 energy and energy returns at 0.05 a second from empty: one Rush
   every 5 seconds whatever the Time level.
5. **The HUD does not show the bombs.** The executor raises `OnBombStateChanged`, `OnBombFired` and
   `OnBombDetonated`; the Grizzly HUD reads none of them, so nothing shows which trigger has a bomb out or frozen.
6. **Space level 5 does nothing for a player.** "Safe Detonation" is gated only in `GrizzlyChargedShotActionExecutor`,
   the retired cannon, which has no button. The other three level 5 upgrades are gated in live code.

## The three options

| | What a throw takes | New rule | Stays |
|---|---|---|---|
| **A. Today** | pull, release, pull and hold, fly past, release | none | everything |
| **B. Rush the blast** | as A, then Rush before letting go | a blast taken while Rushing throws you along your nose | thrown away from the bomb otherwise |
| **C. Plant and pop** | tap, fly over it, tap | a tap plants a frozen bomb 6 u ahead of the nose; a pop with the bomb inside 15 u behind you gives 0.2 powder back; Rush aims the throw as in B | a held pull still throws the bomb down range as today; thrown away from the bomb |

B is the design owner's own ask of 2026-11-26. It was built on the branch `grizzly-v4` (one commit, never merged),
which also made Space grow the blast; the canon pass of 2026-12-11 has since given blast width to Charge and throw
reach to Space, and that branch conflicts with it in four files.

**Recommended: C.** It removes the hand load the recorded flights showed, keeps the rule that a blast throws you away
from the bomb, makes the pop a timing skill with a reward, and includes B's Rush aim.

A Time game proposal rides beside the options as its own switch: **an opened keg fills the powder and gives one Rush
of energy.** It is a Grizzly Time change only and needs a yes against the rule that a mode never changes the vessel.
Yash said "Build it" on 2026-12-31. It is built without breaking that rule, as a crystal in the heart of every second
keg, which is not the lab's rule exactly: the crystal fills the whole Energy tank, and the pilot at the keg takes it
opened or not (`Assets/_Scripts/Controller/Arcade/GRIZZLYTIME.md` §0, "Keg crystals").

## What each option would change in the game

- **A:** nothing.
- **B and C are vessel changes.** They apply wherever the Grizzly flies: Grizzly Time, Grizzly Charge, Standoff,
  Brood Rush and Regatta. C also changes the powder economy, so the Grizzly's pace in Regatta must be measured again,
  and the autopilot's presses, the AI and the HUD follow.
- Both waited on Yash's choice. C is built (2026-12-30) with the lab's numbers: tap 0.2 s, planted 6 u ahead, clean
  inside 15 u and within 60 degrees of the nose, 0.2 powder back, Rush grace 0.15 s. It is in Garrett's approval queue.
  One difference from the lab: in the game the old gesture is kept beside the new one (a held pull still throws the
  bomb), and a planted bomb is always a full bomb.

## The lab pilot's lap (a rough guide, not a result)

One lap of the lab's course on the mouth line, seconds. The lab pilot is not the game's AI and the course is not the
game's course: it copies the corner profile, the mouths and the keg rule only.

| Hands | Option | I1 | I2 | I3 | I4 |
|---|---|---|---|---|---|
| human (0.12 s between presses) | A. Today | 25.5 | 30.0 | 31.5 | 32.4 |
| human | B. Rush the blast | 25.4 | 29.7 | 30.8 | 31.5 |
| human | C. Plant and pop | 23.7 | 25.2 | 25.1 | 22.7 |
| machine | A. Today | 23.0 | 25.4 | 25.3 | 25.0 |
| machine | C. Plant and pop | 19.8 | 21.0 | 29.1 | 21.8 |

With human hands C is faster on every rung. With machine hands the order flips at I3, so the times move a few seconds
with small changes; read them as "about level, C ahead when hands are the limit". How it feels is for a person to say.

## What the lab reads, and what it makes up

Shipped numbers, each named beside its value in `sim.js`: cruise 50 u/s, turn 95 deg/s, bomb speed 180 u/s, blast
reach 40 u, throw 750 impulse under a 300 ceiling for 1 s, bomb cost 0.35, powder 0.15 a second, Rush 80 u/s for 1 s
at 0.25 energy with a 2 s wait, energy 0.05 a second, mouths 96 / 84 / 74 / 66, keg 140 u off its ring, credit
160 / 140 / 120 / 100, regrow 3 / 3 / 2.5 / 2, shielded kegs at I3 and I4.

Lab only (the page marks each): the planted bomb's 6 u, the 0.2 s tap, the clean pop's 15 u and 0.2 powder, the 0.15 s
Rush grace (the number `grizzly-v4` used), the keg's powder and energy, the reach and throw preview, the lab pilot.

Not modelled: bomb size by trigger pressure (every bomb is a full squeeze), Dig In, the claw and the sniper, element
levels, rivals' blasts, prism collisions, the I4 ruins.
