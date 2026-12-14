# Brief: one new Small fauna for the prism ladder (a rung body)

A brief to hand to ONE maker (an agent or a person) for ONE creature. It was used for sixteen bodies on 2026-12-11;
this copy has that day's lessons folded in. Before you send it, fill in: the creature block at the end, a scratch
folder (written `<work>` below; `/tmp/ladder` on the day), a UTC time to report by, and CHECK THE NAME IS FREE
(`ls Tools/Build/fauna_kit/specs/` and `git ls-files Tools/Build/fauna_kit/specs | grep -i <name>`).

---

Work in the repo's worktree. DO NOT commit, push, switch branch, or touch any file except the ones under "Your files".

## Why
Garrett (studio co-owner) wants a fauna for EVERY prism count from 1 to 20 (one crystal each). A fauna that loses a
prism transforms into the fauna one rung down. His words: "fill in the needed fauna ... don't do it lazily. each one
is an opportunity ... I want the different missing fauna to be incredible", and he wants "the largest possible
diversity of recognizable aquatic, subcellular, oceanic, and aerial silhouettes". Most grown fauna read as sparse wire
scribbles; yours must read as THE animal at a glance.

## How to make it (the studio's own procedure; follow it exactly)
1. Read `.claude/skills/fauna-maker/SKILL.md` (steps 1 to 5 and 6.5 are yours; SKIP step 6 "Put it in the lab",
   step 7, and everything under "Into Unity").
2. Read `.claude/skills/spindle/SKILL.md` sections 2 and 3 (limb designs, and `sway`: how limbs move).
3. Read two good specs before you write: `Tools/Build/fauna_kit/specs/ray.py` and `specs/plume.py` (or `nettle.py`,
   `ammon.py`, `lantern.py`, whichever plan is nearest yours), and the helper `specs/_kit.py`.
4. `python3 Tools/Build/fauna_kit/fauna.py new <name>`, then change ONE thing at a time, running
   `python3 Tools/Build/fauna_kit/fauna.py check <name>` after each (about a second).
5. Draw it with the ladder's viewer (`fauna.py sheet` does not draw grown limbs):
   `python3 Tools/Build/fauna_kit/ladder/view.py <name> <work>/sheets/<name>.png` (side, above, ahead, three-quarter;
   `--form Charge` etc. for an element form). LOOK at the picture every round. Do at least FOUR look-and-improve
   rounds after the first PASS.
6. **Recognition is the bar.** Each round, look at the picture cold and write the first three things a stranger
   would call it. If your animal is not first, change the body: PROPORTIONS and the two or three big nouns before any
   detail. A body that passes every check and is not the animal is a failure.
7. The outline number is REPORTED, not chased: `python3 Tools/Build/fauna_kit/elements.py --silhouette <name>` (about
   10 seconds) prints the base body's distance to its nearest body, that body's name, and a bar. In a checkout
   without the vessel hull models that bar is NOT the game's (it printed 0.522 where the game's is 0.406), so write
   down the number and the nearest body and move on. Under about 0.40 against a body that is not shelved means you
   are a near twin: change the PLAN (a different arrangement of the big shapes), never the detail. Never run a search
   over your shape numbers to raise it: that is how an axolotl got a gill crown four times its head.
8. Then the four element forms (fauna-maker step 6.5, layer 3): one function each, the Ray's are the example. Check
   with `elements.py --check <name>` and look at each with `view.py ... --form <Element>`. If you are past your time,
   skip forms and say so.

## Hard rules
- The prism count is FIXED: health prisms plus sting(s) total exactly that. State the arithmetic at the top of the spec.
- Every limb MOVES: give limbs `sway` that fits the animal's real motion (state the motion in the spec's docstring).
- Laws are the owner's: never edit `celestial.py`, `organic.py`, `elements.py`, `spindle.py`, `silhouette.py`,
  `_kit.py` or any other kit file. If a law blocks the animal, redesign; if it truly cannot be met, stop and say why.
- Never write over a spec that already exists under another meaning. If your name is taken, stop and report.
- Other makers may be writing other specs in the same folder. Touch only your own files. If a kit command fails on
  SOMEONE ELSE'S spec, wait 30 seconds and retry.
- No git commands that change anything. No lab_export. No new dependencies.
- Bimodal rule: each choice is either true science (the real organism's anatomy and motion, stated with its source)
  or deliberately bonkers and striking. Never "almost real".
- Stop and report by the UTC time in your task (check `date -u`), even if forms are unfinished.

## What costs makers time (read once)
- The sting sits on a limb NOTHING grows from, and nothing reaches further back than it. So Time and Space forms
  cannot trail behind the body: spread sideways or forward.
- `"lead"` (wire ahead of the crystal) is at most a quarter of the body's length.
- Three or more children on one limb makes the attack `"whip"` (law L11).
- An off-axis one-sided feature exists N times. Decide what that looks like before you build it.
- Limb names may not say leg, eye, foot, head, wing, back (law): say strider, stalk, claw, prong, vane.
- Keep the base body under about 3,700 kit vertices or the Mass form has no room under the 5,072 bar. Use `step=2.0`
  on long straight limbs and fewer barbs before you cut structure.
- What a stranger could name had SURFACE: woven mantles, cages, membranes with veins, barbed plumes. Lines alone read
  as a scribble. The page draws wires as glowing ribbons and membranes as translucent skins. But keep the
  silhouette's nouns bold: two or three big shapes.
- Your body will MORPH into its neighbours on the ladder, limb by limb. PAIR every limb with its mirror, let the big
  limbs leave the crystal region cleanly, and name them for what they are.
- A 2- or 3-prism body is a LARVA: put `"larva": N` in SPEC and write it in `specs/` like any species. Every prism
  counts as a health prism under law L4 (Garrett, 2026-12-13), so it must pass `fauna.py check` in full.

## Your files
- `Tools/Build/fauna_kit/specs/<name>.py` (the creature)
- `<work>/sheets/<name>*.png` (pictures)
- `<work>/reports/<name>.md` (at most 25 lines): the three child's-drawing shapes; what a stranger would call the
  final picture and why; the motion and its source; prism arithmetic; `fauna.py check` result and vertex count; the
  base outline distance, its nearest body and the bar it printed; forms done or not (each form's one feeling); what
  is still weak; anything a law forced you to give up.

## The bar
- Floor: `fauna.py check` PASS, exact prism count, every limb with sway, mesh at or under 5,072 vertices in all four
  forms, not a near twin of a kept body.
- Stretch: a stranger names the animal from the four-view picture alone (it is then tested on fresh readers, without
  you); membranes, barbs and limb designs chosen so the body has SURFACE and STRUCTURE; four element forms that each
  change the outline.

---

## The creature (written by whoever sends the brief; two that worked, as models)

Give: the name, the prism count, the habitat; "a child draws: ..."; N and where the crystal sits; each big shape
and which limb makes it; the prism arithmetic; the motion with its source (or "bonkers on purpose"); and an outline
warning naming the kit bodies it must not be mistaken for.

### dandelion  (19 prisms; aerial)
A dandelion seed on the wind. A child draws: a flat umbrella of fine threads, a long thin stalk, a seed at the end.
- N = 9. The crystal is the hub of the pappus. Nine long filaments radiate out and only slightly back (a shallow
  cone, wider than it is deep), each feathered with fine barbs toward its tip; the beak, a very long thin stalk,
  trails straight behind; the achene (the seed) is the sting at its far end.
- Prisms: 18 health (2 on each filament, outer one first) + 1 sting = 19.
- Motion (science): the pappus holds a separated vortex ring above it (Cummins et al. 2018, Nature 562), so the seed
  drifts steadily; filaments tremble at their tips; the stalk swings like a pendulum under the disc.
- Outline warning: the Nettle and the Medusa are bells with trailing lines. Keep yours FLAT and WIDE with ONE thin
  stalk, so it reads as a T, never a bell.

### vorticella  (6 prisms; microscopic)
The bell animalcule. A child draws: a bell (a tulip) with a fringe on its lip, on a long coiled spring of a stalk.
- N = 3. The bell leads ahead of the crystal a little (`"lead"`), woven as ribs and membrane, its lip flared, with a
  crown of cilia (short barbed lines) round the lip. Behind: ONE helix on the axis is impossible (an off-axis coil
  repeats N times), so make it three intertwined helices: a three-strand spring. It ends in a holdfast needle on the
  axis: the sting.
- Prisms: 3 health (one on each strand, outermost) + 2 health on the axis + 1 sting = 6.
- Motion (science): the spasmoneme. The stalk coils shut in milliseconds (among the fastest movements in biology),
  then uncoils slowly; the cilia beat in a travelling wave round the lip. `possession.motion` kind pulse.
