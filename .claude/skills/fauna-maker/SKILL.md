---
name: fauna-maker
description: Make a NEW Cosmic Shore creature step by step, from "make a <animal>" to a body a person can ride in the Fauna Possession Lab, and its FOUR ELEMENT FORMS (Time, Charge, Mass, Space - each a creature of its own on the one body plan, by the game's element law). The short procedural path for any model - where the crystal goes, how to place spindles (limbs) and prisms with exact numbers, a working template to start from, ONE command that checks everything and prints a fix for each failure, and how to put the creature in the lab. Use on "/fauna-maker", "make a creature / fauna / lifeform", "add a <animal> to the lab", "more fauna", "a new species", or whenever asked for a new creature body. For shaping the wire of a limb load /spindle. For why the rules are what they are, and anything that changes a law, load /fauna-creation.
---

# Fauna maker: a creature in seven steps, and its four elements

**This skill makes a lawful body. For one of the shapeshifters' standard, start at `/fauna-ladder` section 0**: the
whole path, with the blind tests and the look pass that decide whether it is good. A creature over 20 prisms is a colony
and starts there too.

You are making a HyperSea lifeform: a body of glowing wire grown round a crystal. Follow the steps in order. Do not
skip the check in step 5; it tells you exactly what to fix.

**Rules that never bend**
- Work only in `Tools/Build/fauna_kit/specs/<name>.py`. Do not edit `celestial.py`, `organic.py` or any law.
- If a law seems wrong for your creature, STOP and tell the person. Laws are Garrett's.
- This makes a LAB creature. Nothing here puts a creature in the Unity game (see "Into Unity" at the end).
- Before you start: `git fetch origin` and `python3 Tools/Build/who_works_where.py query Tools/Build/fauna_kit`, and
  say who else works there in one line (CLAUDE.md, the team rules).

## Step 1. Translate the animal (write this at the top of the spec)

Answer three questions in one line each:
1. **What would a child draw?** Two or three shapes (a manta: a diamond, a whip, two lobes).
2. **How does it move?** One motion (a slow wave from shoulder to tip).
3. **What does the vessel of that name already look like?** `ls "Assets/_Models/Vessel Models"`. Take something else.

**4. What happens to it when it has no up?** This is where most creatures are lost, so answer it before you draw.
A HyperSea body has no belly and no back: everything off the travel axis exists N times round it (N is 2 or more).
A real animal's one-sided feature (a seahorse's curl, a shark's fin, a snail's shell) therefore appears N times.
Decide now what that looks like and whether it still reads as the animal:
- its signature SHAPE goes on the axis if it can (a tail straight behind, a snout straight ahead);
- what cannot go on the axis is repeated, and the repetition is the design (the Ammon is TWO mirrored coils, like a
  ram's horns; a seahorse might be three curled tails round one trunk, a triskelion);
- if neither keeps the animal recognisable, choose a different animal or a different signature, and say so. A body
  that passes every check and is not the animal is a failure; tell the person it is not there yet.

Then choose a body PLAN. Do not reuse a plan by changing a count.

| plan | example to read | made of |
|---|---|---|
| wings woven between two edges | `specs/ray.py` | a core, a leading and a hind edge, a membrane |
| a bell with trailing lines | `specs/nettle.py` | ribs from the crystal, membranes between ribs, tendrils |
| feathered arms round a cup | `specs/plume.py` | a cup, arms with barbs |
| a lit woven body with rows | `specs/lantern.py` | combs from the crystal, membranes, two lines |
| mirrored coils | `specs/ammon.py` | spiral shells (`K.spiral`), feelers |

## Step 2. Start from the working template

```bash
python3 Tools/Build/fauna_kit/fauna.py new <name>
python3 Tools/Build/fauna_kit/fauna.py check <name>      # passes already
```

Change ONE thing, run the check, repeat. Never write a whole body before the first check.

## Step 3. Place the crystal, then the spindles

**The crystal** is always at `[0, 0, 0]` and 3.55 across. You never write it. The creature travels along **+z**, so
the body trails toward **-z**. `P(radius, z)` means: `radius` out from the travel axis, `z` along it.

**Spindles (limbs)** are smooth curves: `K.grown(name, parent, points, girth=(root, tip), design="...")`.

| rule | number |
|---|---|
| points on a limb | 4 to 6, the middle ones OFF the straight line between the ends. Two makes a stick, three makes a bent stick |
| a ROOT limb (`parent None`) starts | within **3.2** of `[0, 0, 0]`. Usual start: `[0, 0, -1.6]` |
| any other limb starts | ON its parent, within **1.5** of the parent's curve |
| nothing reaches ahead of the crystal | every z is 0 or less, unless SPEC has `"lead": n` (a bell, lobes). `n` is at most a quarter of the body's length |
| the body repeats | `N` times round the axis, N is 2 or more. Write a limb ONCE inside `for k, a in enumerate(K.angles(N)):` |
| a limb on the axis | x and y are exactly 0 |
| girth | `(root, tip)`: 1.0 to 1.7 for a core, 0.4 to 0.8 for an arm, 0.15 to 0.3 for a line, tip a third of root or less. A shell is the other way: `(3.2, 0.5)` |
| names | no leg, belly, back, eye, antenna, foot, head, torso, thorax, abdomen, wing. Say spar, rib, lobe, vane, arm, line |

Order the list as parents first: `"spindles": [core] + limbs + [tail]`.

**A membrane** is woven between two limbs that run the same way (root to tip):
`"membranes": [{"name": "Web0", "a": "Lead0", "b": "Trail0", "across": 6}]`.

Pick each limb's `design` from `/spindle` section 2. Give a limb `sway` so it moves (`/spindle` section 3).

## Step 4. Place the prisms

Prisms are the creature's mass and what kills it. They are boxes that ride a limb.

```python
at, axis = K.along(limb, 0.6)          # a point 60% down the limb, and the way the limb runs there
prisms.append({"name": f"Plate{k}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.0], "axis": axis})
```

| rule | number |
|---|---|
| health prisms | 3 or more, on the limbs FURTHEST from the crystal first (it starves from the outside in) |
| distance from the crystal's centre | **4.33** or more |
| the prism's front | behind **z = -1.78** |
| distance from its own limb | **2.5** or less. Always take `at` from `K.along` of the limb named in `"spindle"` |
| size `[thin, wide, long]` | every side from **0.5 to 10**. Long lies along the limb |
| prisms never overlap | move one to a different `t` |
| the STING | exactly as the template: `"kind": "danger", "role": "stinger"`, 4 or longer and 6 times its thickness, on a limb NOTHING grows from, and nothing reaches further back than it. Its back end is at `at` z minus half its length |
| several stings | allowed when they are copies round the axis: `"at": P(radius, z)` with the same radius and z, `"axis": [0, 0, 1]` (not the limb's own direction, or the copies cross), each on its own end limb |

Use `K.elements(prisms)` for `"elements"`. Never type those numbers. (It gives the four body sizes by the game's
law: Time and Charge 1, Mass grown until the heart's swing clears its shields and never under 1, Space 1.6477 x Mass.
Only when a person asks for a bigger Mass form: `K.elements(prisms, mass=1.25)`; the Ray's is.)

**`"possession"` is how the creature FEELS under a rider.** The lab flies these numbers and the game is given the
same ones (the class `GrownFauna` reads them off the prefab; a new creature needs no code). Three are required; add
the others only where the animal calls for it, and say what each is for in `"feel"`.

| key | what it does | values |
|---|---|---|
| `top_speed` (required) | its speed, units a second | 18 (a bell) to 34 (a glider) |
| `mouth_reach` (required) | how far its suction reaches | 30 to 46 |
| `attack` (required) | `"whip"` only when three or more limbs grow from ONE limb (those limbs whip); otherwise `"lunge"` | |
| `turn_rate` | how sharply it answers the sticks; 10 is every shipped creature | 3 a glider, 5 heavy, 7 nimble |
| `speed_ease` | how fast it gains and loses speed; 2.5 is every shipped creature | 0.9 glides |
| `suction` | where it eats from: leave it out for a mouthful ahead; `{"shape": "ram", "radius": 20.0}` eats what passes round its mouth with no wait (a filter feeder); `{"shape": "all"}` eats on every side through its whole reach (a body that is all arms) | |
| `motion` | `{"kind": "pulse", "period": 1.8, "kick": 1.8, "glide": 0.55, "glide_turn": 9.0}`: it kicks (speed x `kick`) for the first 30% of each `period`, then glides (x `glide`) and turns in the glide at `glide_turn` | a bell, a jet swimmer |
| `body_radius` | how big the body is to a rider (camera distance, attack reach); leave it out for a compact body | 20 to 22 for a body that is all reach |
| `aim_cone` | the half-angle in which its attack finds a vessel; 50 by default | 180 for a body that attacks all round |
| `feel` | one line the rider reads in the lab | |

`"steering_up": "carried"` (outside the block) means it has no up and rolls with its rider; every grown creature has it.

## Step 5. Check, and do what it says

```bash
python3 Tools/Build/fauna_kit/fauna.py check <name>
```

It prints every broken law with a **FIX** line, a table of where each prism sits against the numbers above, and the
mesh size (bar: 5,072 vertices). Fix the FIRST failure and run it again. When it says PASS:

```bash
python3 Tools/Build/fauna_kit/fauna.py sheet <name> <scratchpad>/<name>.png
```

Open the picture. Ask: from the side, is it the shapes from step 1? Is anything straight that should curve (add a
point, move a middle point off the line)? Is it a stick figure (use a membrane, barbs or a richer design)? Would a
person name the animal from this picture alone? If not, go back to step 1's fourth question; do not go on.

Then its outline against every other body, before it is in the lab:

```bash
python3 Tools/Build/fauna_kit/elements.py --silhouette <name>     # its first line is the BASE body: its distance, its nearest body, the bar
```

If the base body is under the bar, change its OUTLINE now (wider, longer, limbs opened out, a different plan); the
forms in step 6.5 cannot rescue a base that is too like another body.

**Making several creatures at once?** Each check above compares your body only with what was on disk when it ran. After
the batch, run `python3 Tools/Build/fauna_kit/silhouette.py` (9 s, every body against every body) and reshape the
closest pairs BEFORE writing forms: forty bodies made in parallel all passed alone and stood 0.25 apart together
(`FAUNA_LAB.md` round 14, labmaker L-STU-203).

## Step 6. Put it in the lab

1. Add the name to `NEW_SPECIES` in `Tools/Build/fauna_kit/lab_export.py`.
2. Run:
```bash
python3 Tools/Build/fauna_kit/lab_export.py
node .claude/skills/labmaker/verify_lab.cjs Docs/Studios/FaunaLab.html
python3 Tools/Build/fauna_kit/fauna.py check <name> --silhouette     # about four minutes
```
3. The silhouette line must not say TOO ALIKE. If it does, change the OUTLINE (wider, longer, limbs opened out, a
   different plan), never the detail. If it still fails after two tries, keep it, say so, and let the person decide
   (`silhouette.ACCEPTED` records an outline a person accepted).
4. Publish the lab to the SAME artifact (`Docs/Studios/FAUNA_LAB.md` has the link). Never a new one.

## Step 6.5. The four element forms (a creature is four creatures)

Every creature spawns as one of four elements, and each must be told from the others at a glance. You get all four
from the one spec, in three layers. Do them in this order. The worked example is the Ray: read `comet`, `storm`,
`leviathan`, `ghost` and the `"forms"` line in `specs/ray.py` before you write yours.

**Layer 1, the game's law. You do nothing.** The game changes the prisms and the size by itself: Time is the base
body, 1.4 x faster; Charge makes every prism danger; Mass shields every plain prism; Space is 1.6477 x the Mass body,
thinned, its prisms needles. Never copy any of that into a spec.

**Layer 2, the element's style. You do nothing.** `elements.py` changes the WIRE of every limb by rule (Charge opens
the braid and adds sparks, Mass adds a strand and thickens it into tubes and slows the beat, Space drops a strand,
makes ribbons, weaves membranes sparser, and applies the law's thinning). Look at what you got before you add anything:

```bash
python3 Tools/Build/fauna_kit/elements.py --check <name>                 # the four mesh sizes
python3 Tools/Build/fauna_kit/elements.py --sheet <name> <scratchpad>/<name>_forms.png
python3 Tools/Build/fauna_kit/elements.py --silhouette <name>            # the BASE body's distance and nearest body: write both down
```

**Layer 3, the creature's own anatomy for each element. THIS is your work, and it is what makes a flagship.** Give
each element ONE feeling and one or two things only this creature grows for it:

| element | the feeling to aim for | what to add (the Ray's answer) | what NOT to do |
|---|---|---|---|
| Time | quick, joyful | things that STREAM and show speed, flung OUT from the widest part (two wingtip streamers) | never change the body: a Time form may only ADD (the tool refuses a `"change"` on Time) |
| Charge | beautiful and dangerous | ONE big sharp thing that changes the outline (a talon, a claw from the rim, a great horn, a trident tail), then thorns (`barbs` with a stated `"dir"`) | thorns alone: they do not show at a distance, and the form reads as another |
| Mass | heavy, calm, old | structure: struts between two limbs (`to_limb`), a broad fan (a membrane between two short limbs) | nothing thin or fluttering |
| Space | vast, thin, lonely | things that HANG and drift from the OUTER parts, with gaps between them | never one sheet across the whole body; a membrane the form adds is never bigger than the body |

Write one small function for each form, above `SPEC`, and name them in the spec:

```python
N = 5                                              # the spec's own "symmetry": every form uses the SAME N
arms = [K.find(limbs, f"Arm{k}") for k in range(N)]   # pick the body's limbs by NAME, never by place in the list

def leviathan():
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):            # one copy for EVERY angle, or law L6 fails ("has no partner")
        P = lambda r, z, a=a: K.polar(r, a, z)     # K.angles gives radians, which is what K.polar takes
        at = K.along(arms[k], 0.6)[0]              # a point 60% of the way down a limb of the body ...
        r, z = K.rz(at)                            # ... as (radius, z), ready for P
        add.append(K.grown(f"Brace{k}", "Calyx", [P(1.0, -4.0), P(r * 0.5, z + 1.0), P(r, z)], girth=(0.3, 0.2), design="rib", step=2.0))
        change[f"Arm{k}"] = {"barbs": {"count": 12, "length": [4.0, 1.0], "angle": 58.0, "sides": 2, "dir": "tangent", "flutter": 0.1}}
    return {"feeling": "the leviathan: reverence. Braced and still.",      # one short line, 70 characters at most
            "add": add,                                                    # new limbs
            "membranes": [],                                               # {"name", "a", "b", "across"} between two limbs
            "change": change}                                              # the WIRE of limbs the body already has

SPEC = { ..., "forms": {"Time": comet(), "Charge": storm(), "Mass": leviathan(), "Space": ghost()}, ... }
```

A form needs a `"unity"` entry ONLY when the spec already has a `"unity"` block (a creature that is in Unity). Skip it
otherwise.

**Rules for a form. The tool refuses most of these; knowing them saves the round trip.**
- **Never touch the prisms.** Not their number, seats or sizes. An element changes what a prism IS, by the game's law.
- **Add limbs; never move one.** `"change"` may set a limb's wire only: `barbs`, `strands`, `step`, `twist`, `glow`,
  `sway`. A changed key REPLACES that key whole, so a `barbs` change gives every barbs key (count, length, angle,
  sides, dir, flutter). `"barbs": False` means no barbs and no sparks on that limb.
- **Keep the species' look.** A limb keeps at least half its barbs in every form (a feather is not a whip). Turn
  them, shorten them, still them (`flutter` 0.1); do not strip them.
- **Where to hang what you add.** From a limb of the body, with three limits:
  1. never from a limb that carries a sting. If EVERY arm carries a sting, hang from the root limb (the first one):
     a limb must START on its parent, so run each new limb out from the root BETWEEN the arms
     (`K.angles(N, phase=<half an arm step, in degrees>)` puts the copies in the gaps);
  2. if the spec's `"attack"` is `"lunge"`, no limb may end up with three or more children: hang from a limb's tail
     or from outer limbs that have no children yet (law L11);
  3. a limb that ends on another limb (a strut) says `strut["to_limb"] = "<that limb's name>"` so it stays joined.
- **How far it may reach.** The whole form at most 2.5 x the body's own longest side (the check prints REACH when it
  is more: the creature must still be the creature). Not ahead of the spec's `"lead"` (law L1: for forward points on a body with a small lead,
  use barbs with `"dir": [0, 0, 1]` on limbs already there). Not further back than the sting: `fauna.py check` prints
  the sting's z in its table; end what you add ahead of it.
- **A barb's side is stated**: `"dir": [0, 0, 1]` forward, `[0, 0, -1]` back, `"tangent"` round the axis, or the way out
  (`K.polar(1.0, a, 0.0)`). Without it the barbs of mirrored twins point opposite ways.

**The outline (the silhouette check), which is where most forms fail first.** It compares each form's coarse OUTLINE,
seen from three sides, with every other creature and vessel. It measures filled area and reach, so:
- thin lines close to the body change nothing; they neither help nor hurt;
- something hung straight behind the body, or a membrane across the whole body, FILLS the outline in and fails
  (the Ray's first veil read as the Sparrow hull; a jelly's long central tail read as the Urchin);
- what passes is spread OUTWARD: flung from the widest part of the body, 20 u or more beyond it, with gaps between;
- look at which body the check names. If it is a round one (the Urchin, the Rhino), make the form less round: longer
  one way, or with a few far-flung parts. If it is a delta (the Sparrow), leave notches;
- a membrane between two hanging strands is the usual culprit: narrow it, shorten it, or drop it.

**The four forms must also differ from EACH OTHER.** The check prints `ALIKE` when two forms of the creature are
nearer than 0.18 (the Ray's closest pair is 0.19). It always means one of the two has nothing that changes its
outline: barbs, thorns and thin lines do not. Three of the four creatures made after the Ray failed this on Charge,
each with thorns and one small pair of tines; a claw, a spur and a horn 15 to 25 u long fixed all three.

A species whose BASE outline a person accepted under the bar (the Plume, the Nettle) is held to its base instead: the
check prints the number each form must reach (reaching it exactly passes). Never buy a pass by stripping the body's
own barbs or limbs. When the outline rule and the size rule pull against each other, the size rule wins: keep the form
under 2.5 x the body, report the outline number, and let the person decide.

**Check, in this order, and fix the first thing that fails:**

```bash
python3 Tools/Build/fauna_kit/fauna.py check <name>                      # RESULT must be PASS; a form's broken law prints BREAKS A LAW and a FIX
python3 Tools/Build/fauna_kit/elements.py --check <name>                 # all four at or under 5,072; read the "lightened" note
python3 Tools/Build/fauna_kit/elements.py --silhouette <name> --form Space   # one form, quick; then without --form for all four
python3 Tools/Build/fauna_kit/elements.py --sheet <name> <scratchpad>/<name>_forms.png      # LOOK at it
python3 Tools/Build/fauna_kit/elements.py --self-test
```

| what you see | do |
|---|---|
| `lightened x1.4` beside a form | not a failure: the form was over 5,072 vertices and its rings were spaced further apart to fit. Up to x1.6 is fine. The vertex count is shown AFTER lightening, so it can go DOWN when you add: watch the factor, not the count |
| lightened over x1.6, or still over the bar | the body is heavy (a base over about 3,500 leaves a Mass form little room). In this order: `step=2.0` on straight struts you add; add fewer things (3 a side at most); `"change"` a heavy limb of the body to a larger `step` in THIS form; reduce barbs, never below half |
| `UNDER 0.41` (or the number printed) on a form | read "The outline" above: spread what the form adds outward, or drop the membrane |
| `BREAKS A LAW: L6` | a copy is missing: loop `K.angles(N)` with the spec's own N |
| `BREAKS A LAW: L5` | you hung a limb from a sting's limb, or it reaches behind the sting |
| `BREAKS A LAW: L1` | what you added reaches ahead of the spec's `"lead"` |
| `BREAKS A LAW: L11` | you gave one limb a third child on a `"lunge"` body |
| `Time is the base body` | remove `"change"` from the Time form; add instead |
| `ALIKE: Charge and Mass`, or two forms look the same on the sheet | one of them has nothing of its own that changes the outline. Give it ONE thing 15 u or longer that leaves the body, not more small things |
| `BREAKS A LAW: REACH` | the form is over 2.5 x the body. Shorten its longest parts |
| a membrane the form adds is bigger than the body on the sheet | halve it. The creature must still be the creature |
| you need to know what a limb costs | a long ribbon line (`whip`, `vein`) is about 4 vertices a unit of length; a tube strut 9; a barb 8. `fauna.py check` prints each form's total |

A creature with no `"forms"` block still has four forms (layers 1 and 2). That is enough for a first pass in the lab
and NOT enough to ship: a creature that goes to Unity has its own anatomy for all four.

## Step 7. Record and hand back

- Add a short round section at the top of `Docs/Studios/FAUNA_LAB.md`: what you made, the check's result, the mesh
  size, the silhouette distance, what a person must judge.
- Run before committing: `celestial.py --all`, `spindle.py --budget --check`, `elements.py --check`,
  `recreate.py --check`, `lab_export.py --check` (all under `Tools/Build/fauna_kit/`), then `python3 Tools/Build/approvals.py check --me <person>`.
- Say plainly: it is a lab proposal, nothing is in Unity, and whether it is beautiful is the person's to judge.
- **Make it a form the shapeshifters can take: `/shapeshifter-sync`** (`python3 Tools/Build/fauna_kit/shapeshifter/sync.py run`,
  about ten minutes for one body). A body with 1 to 20 prisms that is not synced is silently missing from the game's
  shapeshifters, and `sync.py --check` fails until it is. Run it again whenever you reshape the body.

## When something goes wrong

| what you see | do |
|---|---|
| a FAIL you fixed comes back | you changed one copy by hand. Write the part once inside the `for k, a` loop |
| `L6 ... has no partner` | a coordinate was typed instead of made with `P(radius, z)`; or a point "on the axis" has a tiny x or y |
| `L5 ... not the trailing extremity` | another prism or sting reaches further back. Lengthen the sting's limb or shorten the other |
| the mesh is OVER | on the heaviest limbs: `section=2`, then a larger `step`, then fewer barbs |
| the body looks like sticks | each limb needs 4+ points with the middle ones OFF the straight line; add a membrane or barbs |
| the lab page errors after export | run `verify_lab.cjs` and read the first error; a limb listed before its parent is the usual cause |

## Lessons from the dune, forest and cave eight (2026-12-24: eight bodies in one sitting, all named by two strangers)

`specs/flittermouse.py`, `barnowl.py`, `ant.py`, `deathstalker.py`, `olm.py`, `sidewinder.py`, `tumbleweed.py`, `stag.py`. Six were
named by both readers at the first try, the other two after one redraw. Read the nearest one before you start.

- **Draw the icon flat, then LIFT it.** Everything in one plane is what gets a body named, and it is also a line seen from two
  sides out of three. Keep the plan, and bend the limbs off it: `K.lifted(r, a, z, h)` with `K.arch(r, reach, up, down)` for
  a jointed limb (up to a knee, down to a foot), a V or an arched wing for a flyer, antlers one way and limbs the other. The view
  from above does not change. It also raised the outline number of nearly every form at no cost to the animal.
- **A flat body is rounded for you** (`rounding.py`, 2026-12-27). Drawn in one plane, a trunk was a sheet of paper from its edge:
  539 of 690 bodies were. Now every web of a flat body bulges to both sides inside its own mesh; no limb or prism moves. Trunks,
  heads and legs get round; a web named like a wing, fin or feather (Sail, Hem, Fan, Vane, Blade ...) stays thin; a marking stays flat.
  Name your limbs so. An animal flat by nature says `"thin": True` in its SPEC (a ray), or names its wings, `"thin": ["Fore", "Hind"]`
  (a butterfly, whose body stays round). Rounder or flatter for one part: `K.round_out(membranes, ["WebDrum0Drum0In"], 0.85)`, 0 for flat.
  A wing, flipper, leg or ear to each side of the body: `K.splay(limb, a, +5)` and `-5` on its twin, before anything is seated on it.
  LOOK at all four views (`ladder/view.py <name> out.png --in-game`), not only the one the judges see.
- **Give a flat trunk a keel**: `K.keel(k, a, parent, outline, depth)` is its outline turned a quarter; weave it to the two flanks
  with four webs and the trunk is a solid with two limbs more.
- **Write the four forms as a table**: `K.form(limbs, N, feeling, grow=[(kind, limb, share, (out, along, off the plane), length)],
  struts=[...], thorns=[...])`, kinds `stream`, `blade`, `prop`, `thread`. Rules that made all four differ first or second time: Time streams off
  the hindmost tip; Charge is ONE blade 25 to 45 u long, OFF the plane; Mass is props and struts IN the plane, so it grows wider; Space
  is two threads, 30 to 50 u, to opposite sides. Charge and Mass were each other's twin whenever both stood on the same side.
- **Look at `"body_scale"` before you port.** Mass grows until every shield clears the crystal, so ONE prism seated close to the
  crystal sets the size of two forms: a diamond 7 u behind it made the sidewinder's Mass 8.7 times its size and its Space 14 times.
  Nothing fails. Seat the first prism 12 u or more from the crystal and Mass stays under 1.5.
- **The crystal leads and prisms trail it, so shift the WHOLE plan back** (a `P` with `z - 8`) and let the lead be wire: ears,
  jaws, pincers, a muzzle. Do that in the first draft; all eight first drafts broke law L1 the same way.
- **A tangle still needs a law.** Six equal twigs made a flower, and both readers said jellyfish. Five twigs, no two bent the same
  way, turned round three times, made a tumbleweed (`tumbleweed.arc`). For anything wild: few copies, many different limbs in each.
- **Crowding hides a signature.** The olm's gills sat beside its front limbs and it was a platypus. Gills alone at the neck, limbs
  moved well down a longer body, and it was "axolotl, salamander" to both.
- **Double the sway you first think of.** `animate.py` showed the bat and the stag almost still at 7 u and 4.5 u; 14 and 9 read.
- **A long body straight in the sheet is not straight in the game.** The snake's loops are its `sway`; judge it in the film.
- **Trim before you decorate**: `section=2, step=2.6` on every long limb took the bat from 5,332 vertices to 3,380 with no change to the eye.

**Eight more the same day** (`treefrog`, `gecko`, `sugarglider`, `harvestman`, `jerboa`, `frilledlizard`, `whipspider`, `toucan`): two strangers named
seven at the first try and the eighth after it changed animals.

- **When both readers agree on another animal, consider BEING it.** The fennec was "long-eared jerboa" to both, and a jerboa suits a dune as well.
  Its limbs and tail were redrawn to match and both named it, sure. Write the new word list before the new readers look.
- **One exaggerated part names a body**: pads on every toe, a sail, feelers three times the length, a bill as big as the bird. Draw that first, at
  twice the size you think, and let the rest stay plain.
- **Charge is what breaks the mesh bar**, because it puts sparks on every limb. Over by a few hundred: name the small limbs in `bare=[...]` (toes, every
  second rib), then `step=5` on straight spars. Over by more: join many short limbs into one (a scalloped hem is ONE limb of thirteen points).
- **A limb must start ON its parent**: root a fan at `K.along(host, share)[0]`, or within 1 u of the core. L2 is the law most first drafts broke here.

**Five more** (`crocodile`, `crayfish`, `koi`, `weaverbird`, `fanworm`): four were named or nearly named by both readers at the first try.

- **Small parts at the nose vote for "insect".** The koi was "cicada, beetle" to both readers: two pairs of whiskers read as feelers, a gap
  between head and body as a neck, and wide side fins as open wing cases. Without the whiskers, with ONE unbroken outline from nose to tail and
  the biggest fin at the tail, it was a fish to both.
- **Let the animal carry its work.** The weaver bird tows its nest. A small brown bird has no outline of its own; bird and nest together were
  "weaver bird" to both readers. Look for the thing the animal makes, holds or lives in.
- **A towed thing hangs from its own cord** (`Cord` from the core, the nest and the last tail both children of it): the sting must ride a limb with no children (law L5).
- **A ring of long feelers in front** leaves no lead for what a form grows on them: hang Time's ribbons and Space's threads from the collar and the tube.

**The ice three** (`penguin`, `walrus`, `narwhal`): the first two were named with certainty by both readers at the first look.

- **Look in the lab before you draw.** The narwhal already had a body and a place in the shapeshifter's corpus; it only lacked its port and four forms.
- **An animal known by its profile may not survive the mirror.** The ibex is its two swept horns seen from the side. Mirrored about the core they read as a
  beetle's jaws, and a second drawing did too. It was dropped. Choose animals whose name is in the outline from above: flippers, tusks and a tail did it here.

**Sixteen more** (2026-12-24: the lab's own shelf, a `horsefly`, a `bonesnake`, a redrawn `marlin`):

**Eight more** (2026-12-24: `firefish`, `manis`, `gorgon`, `mantid`, `peafowl`, `fennec`, `cobra`, `scarab`; both judges named all eight):
- **Look at the file before you write it.** A lab name may be another animal: `mantis.py` is the mantis shrimp. `head -5 specs/<name>.py` first.
- **Overlap is a row of closed points, never one web.** The pangolin's scales vanished while each row was webbed to the next. Give each scale its own two
  limbs that meet in a tip, webbed to each other only, and the notches between them name the animal.
- **Put the health prisms where the animal is already marked**: a block in each eye of the peacock's train, one in each ring of the cobra's hood.
- **Over the mesh bar in Mass at "lightened x2.6"? Longer steps no longer help; count limbs.** One loop in place of two half rings took ten limbs off the
  peacock and passed. On the basket star a twig that curls on as one of its own two ends saved twenty.
- **What a form adds counts as a limb of its parent.** A third child on one limb turns a `lunge` body into a `whip`: hang it from a limb with no children.
- **A thing the animal carries may be half the picture.** The scarab is its ball. Give the ball its own middle limb, and the sting a limb after that.
- **Ask the judges for the one thing that most weakens the likeness**, even when they are sure. Both gave the same three answers here (the mantis's head too big,
  the cobra too short, the peacock's crest like feelers), and each was one edit.

**Three more** (`featherstar`, `moloch`, `seaspider`; both judges named all three, the thorny devil as "horned lizard" by one):
- **A feather is a vane, not a zigzag.** Fringes drawn as zigzag lines read as torn string. One smooth limb down each side of the plume and ONE web from
  edge to edge (the plume lies down its middle) reads as a feather and costs half of two webs. `K.web` needs `across` of 2 or more.
- **A thorn is short and stout**: at least half as wide at the root as it is long. Long thin ones were "extra legs" and "feelers" to both judges.
- **A knee needs two points close together**, or the line rounds it into an arch and the limb looks soft.

**The three surest so far** (`centipede`, `trilobite`, `stagbeetle`: both judges, 5 of 5 sure, second draft). What they share:
- **Animals flat by nature, seen from above, are the kit's best subjects**: the N = 2 mirror IS their symmetry. Look there first (beetles, crabs, bugs,
  rays, lizards) before an animal that needs a profile.
- **Every named part is a closed, webbed shape**: jaw, shield, wing case, rib field. A lone spar reads as a feeler whatever its girth. The beetle's jaws
  went from twisted wire to jaws with a second, toothed line inside the first and a web between.
- **A row of ribs gets a notched hem behind it**, one limb webbed to the middle lobe, or it reads as a row of limbs.
- **Something long in front? Slide the body back and let the heart ride in the gap.** The law allows a quarter of the body ahead of the heart; the
  beetle's heart sits between its jaws (`SET`).

**Six more the same way** (`anomalocaris`, `plesiosaur`, `draco`, `glaucus`, `horseshoecrab`, `ladybird`: all twelve answers right, 5 of 5 sure), and one redrawn:
- **Extinct animals are easy to name.** Each has one drawing that everybody has seen, usually from above. Use that view.
- **A new species can take an old one's name away.** Once there was a flying lizard, both judges called the frilled lizard one too. Put the nearest existing
  body in every blind set, and redraw the older of the two when it loses.
- **A ruff, collar or bell is a cone round the axis, not a fan at each side.** `K.polar(r, a + pi * ((j + 0.5) / RAYS - 0.5), z)` for each half, webbed across the
  two seams (`Ray05` to `Ray10`, `Ray15` to `Ray00`): a full disc from in front, a blade from above.
- **Redrawing a merged species keeps its prism count.** Fewer needs a person's yes (the performance rule).
- **Reshaping a merged species moves the cells that hold it.** Their volume thresholds are worked out from its body, and CI does not check
  them. `grep -l '"<Species>"' Tools/Build/cell_kit/cells/*.py`, then `cell.py write <those keys>` and commit the configs (Cinder, 2026-12-26: three of five cells).
- **A flat fan of fingers opens about 65 degrees each way.** At 83 it was a starburst on a stalk.

**Thirteen more** (seven old lab sketches redrawn, then `elephant`, `triceratops`, `ankylosaur`, `crane`, `stingray`, `starfish`; two fresh judges each, every one
named in at least one round):
- **A long front needs the heart inside it.** A beak, neck or trunk may lead by a quarter of the body, so slide the body back (`SET` in `pterosaur`, `crane`) and let
  the crystal ride in the neck. Lengthen what trails, not what leads.
- **The rim decides what a ribbed fan is.** Ribs with open ends: a bat's hand or a fish's fin. The same ribs closed by one round hem limb: an ear (`elephant`).
- **Notches are feathers only while they are shallow.** A deep saw-tooth was "ragged" on the albatross and "bat membrane" on the swallow. About one unit is enough.
- **A wider wing can be the wrong animal.** The lacewing, broadened because a judge called its wings narrow, became a moth to both. Judge again after a fix like that.
- **Two separate limbs that should be one body need the same width where they meet.** Both ending on the axis is a wasp's waist.
- **On an N of 5, point every sting straight behind** (`axis` 0, 0, -1): tilted ones differ by a hair and only one counts as the trailing end.
- **A wing beats ACROSS the body, never along itself.** A body from `K.angles(2)` lies flat in y and z, so its wings, fins and oars need `sway` `"dir": [1, 0, 0]`. With
  `[0, 1, 0]` they slide in and out of the body: seventeen species had it before anyone looked at a film, because every still sheet looks right. A long body that
  slithers or swims is the other way round: `[0, 1, 0]` bends it side to side. `fauna.py check` now prints LOOK for it. Film one stroke of every new flyer.
- **For a bird, turn the giveaway flat to the span.** The barn owl's face, the puffin's bill and cheeks and the egret's tucked neck are drawn in the plane of the wings. Facing
  them forward made the owl a rotifer to both readers; laid flat, all six birds were named by both (sure 3 to 5).
- **Horns say which animal.** The same body was a bighorn ram with horns curling round the ears, and an antelope with the horns laid back over the neck. A dog needs a waist: with
  a wide ruff running into wide hips the wolf was "a hyena" (sure 2); a narrow neck and hips made it a wolf to both (sure 3).
- **Draw a four-limbed beast as a hide spread on the floor.** Muzzle forward, two lamps and a nose on the face, lobes at its sides, each limb one CLOSED outline that is slim at the
  wrist and broad at the paw, three claws. The lion was named by both on the first drawing (sure 5). The wolf, whose limbs were single wires and whose face was blank, was
  "a deer" to one reader until it was redrawn this way (then wolf, wolf, sure 4). The lamps and the nose cost under a hundred vertices and do most of it.
  `_kit.pawed(name, root, shares, joints, a, widths, claws, reach)` draws such a limb from its joints (claws=0 is a hoof). Giraffe, raccoon, beaver, rhino and anteater were all
  drawn with it in one sitting and all five were named by both readers at the first try (sure 4 or 5). Spend the wire on ONE thing no other beast has: patches, a mask and rings, a
  scaled paddle, a horn on the line of travel, a tube and hooks.
- **An animal everyone knows from the side can lie ACROSS its flight.** A man o' war drawn along its flight was a squid to both judges. Turned a quarter, float across the axis,
  sail ahead, lines behind, it was named at once (4 and 4): two-fold symmetry fits any side view whose ends match.
- **A pale mark is a closed ring with skin in it.** An orca's patch and saddle, a skua's wing flash, a badger's stripe with a darker one inside: each was the feature both judges
  gave as the reason. Marks joined by one thread turn into a zigzag (a starling became a petrel), so run a thread the way feathers lie and put the marks on it.
- **Ask first whether its sign survives two sides and a view from above.** A snail's coil is mirrored into a heart, and a flamingo's bent bill points down out of sight: neither was
  drawn. A spoonbill's spoon lies flat, and both judges named it at sure 5. Pick the relative whose sign lies in the plane.
- **Put the skin on the outline people know.** The bison had skin only on an inner ridge, so it had a waist and "looked like an insect". The same skin moved out to the ragged
  edge of the mantle, and the ornament across the face taken away, took it from sure 3 to sure 4.
- **A stripe is two edges with skin between, on a bare body.** The zebra's bars as closed loops over a skinned barrel tangled with the skin's own lines, and one judge saw a cow. The same
  bars as webbed pairs, with the barrel's skin taken away, were a zebra to both (4 and 4).
- **When the second guess is the same twice, draw that one.** A blotched fire salamander was a gecko or a Gila monster in two rounds, and both judges' second guess was a giant
  salamander. Drawn as that (shovel face, frill, fin, no blotches) it was named by both at sure 4.
- **Name what the judges name.** Two fresh judges called the boar a warthog, for its mane and tasselled tail. They were right, so the name changed and the body did not.
- **One feature told the judge: keep it in every draft.** The first new Tern was named for its long bill. Shortening the bill in the next draft made it a barn swallow to both judges, and putting it
  back made it a tern to both. Write down what each judge said "told" them, and do not touch it while you fix the rest.
- **A long bill goes ahead of the heart only up to a quarter of the body.** For a kingfisher or a pterosaur, seat the heart INSIDE the bill and start the head behind it: the bill reads as twice as long.
- **Rings beside a face read as a folded neck.** A kingfisher's cheek patches drawn as loops were "a heron's neck" to one judge. Fill the head as one solid shape with one small lamp in it.
- **What cannot roll to one side rolls to both.** A chameleon's tail split into two mirrored spirals and was still named at sure 5 by both; the turret eyes and mitten feet carried it.
- **But a crest that stands up from ONE side cannot be spread to two.** A hoopoe's fan, opened to both sides, was a ruff: six
  judges over three drafts, and one named it; the rest said peacock, crowned pigeon and harpy eagle. Ask first whether the giveaway lies in the
  plane you see from above. If it stands up out of that plane (a crest, a dorsal sail, a cockscomb), choose another animal.
- **A ring beside a face is a horn; a filled disc is a lobe that hears.** The mouse's open C read as a ram's horn until a second
  ring and a web closed it. Then both judges were at 5.
- **Whatever hangs beside a head must be thinner than the limbs and touch the cheek**, or it is a third pair of limbs (the musk
  ox's first horns). Taper it from the boss to a point, and let only the tip leave the face.
- **A comb must lie in the plane you see.** Barbs with `dir: "tangent"` stand up out of a flat body and vanish from above; `dir: [0, 0, 1]` on a
  feeler that runs sideways gave the moth and the mosquito their feathers, and both judges read them first.
- **The crystal can be the eye.** A fish drawn from the side has one eye and the body law wants two halves alike: a ring round the crystal is both.
- **When both judges give the same other name, take it.** A caterpillar was drawn three times and never named first. The third draft
  (ringed body, stub feet, two thick feelers) was called a velvet worm by both judges, so it was finished as one and named by two new ones.
- **Small hooks are one bent wire, not two.** Two hooks on each of eighteen feet as separate limbs put Mass 2,000 vertices over the bar;
  one wire bent into a fork, and a crease on every other fold, brought it under and read better.
- **A coat of spines is a saw-toothed wire, and its `step` must be about half a spine.** With a long step the corners are smoothed away and a
  hedgehog is a tortoise. Three rows (hem, middle, spine line) fill the back; a bare middle reads as a shell.
- **Pick animals people already see from above.** Earwig, weevil, longhorn beetle and silverfish were each named by both judges on the first draft
  (4 or 5 sure of 5). The kangaroo and the ostrich, which people know from the side, were named too, but at 2 or 3. Insects are the cheapest good creatures.
- **A bird's species is in its proportions, so change those first.** The siskin was a swallow to both judges while its tail was forked, an owl to one while
  its head was wide and blunt, and a finch to both once the tail was straight with a small notch, the head no wider than half the body and the bill a clear cone.
  Judge a bird among other birds (`blind.py --only siskin,barnowl,starling`): alone, any bird passes as "a bird".
- **Before you redraw an old sketch, look its name up in `author_spawn_matrix_roster.py`.** Locust and Lurker were already two swarm fauna, so the redrawn
  sketches became DesertLocust and Trapdoor. `sync.py run` drops the old form and fits the new one by itself; change the name in `lab_export.py` and `curation.py` too.
- **An insect limb is one thin closed outline out and back, joined to the body at BOTH ends** (`K.leg`), with one bent
  wire for its two hooks. Left open at the root it is a loose hair.
- **To give a face a long part in front, put the crystal half way along that part** and move the whole body back: the weevil's drill, the ostrich's
  neck. The lead law then costs nothing.
- **A shapeless animal can't be drawn here.** The body law wants two halves alike, and a mirrored blob is an inkblot: neither judge could name
  an amoeba drawn as one flowing outline with a nucleus and its meals inside. Pick single cells with an outline of their own (paramecium, rotifer).
- **A bristled Charge form goes over the mesh bar first.** `bare` every small loop (lamps, nose, lobes, toes, scales): barbs on them are never seen and cost up to 900 vertices.
- **A leaf-shaped flap behind the face is an ear only when it lies close along the body.** The hare's, opened wide, were wings; at under thirty degrees from the back they were ears.
- **Cut a round thing in half and give a half to each side.** A scallop is one fan, and N of 2 wants two copies: the hinge on the axis behind, half the ribs each side, one web across the middle.
- **A pike, a deer or a fish with matching fins is already two-fold from the side.** Look for the view of the real animal that mirrors by itself before changing the animal.
- **Big jaws, pincers or ears in front: draw the animal first, then slide it back.** Write every point through one helper, `P = polar(r, a, z - S)`, and raise S
  until the front is inside a quarter of the body's length. The camel spider (S 5) and the book scorpion (S 7.5) kept their proportions and passed at once;
  shrinking the part that names the animal is the wrong fix. Prisms must still sit behind the crystal, so put them on the arm, not on the pincer.
- **Loose threads near the front read as limbs.** The tadpole shrimp's three bent feelers were called crab limbs by both readers; thin, straight and few, they are feelers.
- **Skin only the part that has the shape.** A web between the left and right halves of a swept part fills the notch: the diplocaulus's boomerang became a tent.
  Web the front edge to a seam inside the same half (`K.web(horn, seam, 5)`) and leave the notch open.
- **Few, large fins.** A guitarfish with four small pairs down its tail was read as a prawn. One broad pair by the disc, one small pair and a short tail fin: named by both.
- **A sting needs a limb with no children.** For a tufted or feathered tail, put the long tail in `limbs` and hang a short `Tip` on its end for the sting (tarsier, archaeopteryx).
- **Extinct animals work well.** The archaeopteryx, diplocaulus, opabinia, hallucigenia and marrella were all named by both readers on the first showing: each has one part no living animal has.
- **Pick the relative whose mark shows from above.** A Hercules beetle's one long horn, seen from above, is a weevil's snout (both readers, sure of it).
  The Japanese rhinoceros beetle's horn forks at the end: same body, new tip, named exactly by both. If the mark only shows from the side, change the species, not the drawing.
- **Whiskers go forwards; feelers curl back.** A catfish whose long whiskers swept back past the fins was a lobster to one reader and a sea scorpion to the other.
  Spread them ahead and to the sides, and run the face into the body as one outline: a cross bar behind the face reads as a carapace.
- **No wire down the middle of a face.** The goose's head was a tangle because its outline started at the crystal and ran up the axis to the bill. Start two limbs at the
  crystal's side instead, one forwards round the face and one back down the neck, and the bill is clean.
- **Do not pinch the wingtip.** Feathers that all leave one point read as a hand or a vulture. Root them along the last quarter of the leading edge, wide from the start.
- **Lay a standing part flat.** A stegosaur's plates seen from above are a line. Laid out to each side, as if pressed in a book, both readers named it at once, 5 out of 5.
- **Side limbs near a tail's end take no sway of their own.** The tail already carries them; with the tail's sway as well, the four spikes swung through each other.
- **A thing it carries can name it.** A round beetle is any beetle; a round beetle with a ball held in its hind legs is a dung beetle. Leave a gap, or the ball is its abdomen.
- **A spar limb is a zigzag up close.** A folding arm drawn as `design="spar"` read as a curled horn; as two ribs with clean edges it was a jack-knife. Use spar for thorns and tails.
- **Width names a bug.** A water scorpion with a wide shield and a wide leaf was a horseshoe crab; the same limbs on a body a quarter narrower were named at once.
- **Turn a mouth to the side to show it.** The two mirrored halves can be an upper and a lower jaw. A gulper eel seen from above with its mouth shut was a tadpole; the same animal as two open jaws with the crystal between them was named at once.
- **A split tail fin is a fluke.** Two leaves with a gap between them make any swimmer a whale or a modern fish. For one long fin, close both edges on the axis past the tail and rule rays across.
- **Splayed fingers make a paddle a foot.** Two edges with a web between them, ending in one point, read as a flipper.
- **A round body with fins is a turtle.** The cowfish drawn as an oval was one; square shoulders, straight sides that widen to the back and a long bare tail stalk made it a box.
- **Tiles are two zigzags.** A row of closed six-sided rings needs a wire out to each and reads as scribble. Two zigzag limbs down the back, one the mirror of the other, close clean cells between them.
- **Sharp things need thin wire.** At girth 1.4 a horn ends in a square strap; at 0.8, with its two edges meeting at one point, it ends in a point.
- **Pick animals with one thing nothing else has.** Four wings, four shovels for a face, sleeves on a bell: a sea angel, a Microraptor and a slipper lobster were each named at 4 or 5 out of 5 on the first drawing. Choose the subject by asking what a stranger would count or point at.
- **Go to the strangest member of a family you already have.** The game had a spider, a trilobite and a flying fish; the curved spiny orb weaver, the trident trilobite and the flying gurnard were still named to the species by both judges on the first test.
- **A pinch makes a head.** A vampire squid's bell narrowed at the crystal, and the round part in front of the narrowing was read as a goldfish's head. Carry the outline past the crystal at full width: start the front limb's second point where the side limb's second point is. Fill small fins too, because an empty loop reads as a leg or a feeler.
- **Hang every wing's sheet between two edges.** A back wing drawn as one closed loop was an empty snail shell to both readers of a lanternfly. Give it an inner edge limb with the same number of points and put a web between the two. A feathered streamer needs the same care at its root: taper it from nothing, or it starts as a square strip that belongs to nobody.
- **A net wing needs a zigzag, not a sheet.** One vein that runs from edge to edge and back told both readers "snakefly"; the game's older lacewing, with plain sheets for wings, was "a moth" to the same two.
- **What only reads from the side can't be drawn from above.** A sea pig (balloon legs under a body, horns over it) was a mite and then a bristle worm; a barreleye (eyes that look up) was a dragonfly nymph. Both were dropped. Before drawing, ask what the animal's shadow looks like from straight above.
- **Start from animals known by their plan.** Spider crab (small body, huge limbs), ichneumon (a tail longer than the animal), flying frog (four webbed fans), giraffe weevil (a box on a long neck): four of four were named first by both judges on the first round. Each has one part out of all proportion, and that part lies flat when seen from above. Where the real animal has a long tail weapon, let it be the sting.
- **A cloak is one sheet.** Two sheets with a gap down the middle are a pair of wings: a blanket octopus drawn so was a moth to both judges. A web between the two inner edges (`K.web("Inner0", "Inner1", 3)`) made it an octopus. Coiled free arms with cups on them did the rest. A sauropod stayed a lizard in two drawings (seen from above its columns splay out), and a batfish was a duck (horn for a beak, webbed fins for feet); both were dropped.
- **Hair is separate strands that lie over.** A zigzag along a limb is thorns, whatever its length. Strands rooted one by one, each bent over toward the tip and overlapping the next, are hair (`fur()` in `yeticrab.py`). About 20 strands a limb is what the Mass form has room for.
- **Spines need length to beat a shell.** An echidna with spines a third of its half-width was a softshell turtle; at two thirds, on a slimmer body, both judges had it.
- **A pincer needs its gap.** Two lines that meet at the tip are a leaf. Draw each finger as a closed shape with daylight between them.
- **Extinct animals with one strange part are a rich seam.** Arthropleura, Sharovipteryx, Bothriolepis: both judges named the species itself, first guess, on the first drawing. The strange part must sit where the fossil has it (the glider's wings on its hind limbs, with toes at the corner; the placoderm's jointed arms behind the box), because that place is what the judge reads.
- **Long and plated costs strands.** Every plate brings a cross line, a limb and its mirror. Twelve plates fitted the Mass form where thirteen did not; draw the cross line with two points, not three, and count before adding a plate.
- **Claws past the lead limit: put the heart at the nose.** A crab that holds its claws far forward breaks the lead law with the heart in the middle of its shell. Move `S` up so the heart sits at the tip of the face, root the face there, and hang the shell on the face.
- **Eye spots are a disc in a ring, two to a wing.** That alone made a bird a sunbittern to both judges, with a thin neck and a dagger bill. Give the spots an `amp` of 0.5 and the wing's own hem as parent.
- **`K.along` moves in steps, so never take a direction from two close points.** It gives the nearest ring of the limb: two points 0.02 apart can be the same one, the direction is zero, and the flag or hair you hang there has no size at all. The check passes, and the part is simply missing. Take the direction from 0.05 behind to 0.05 ahead.
- **"Square to the limb" means in the plane the body lies in.** For a limb at angle `a`, with `u = (cos a, sin a)` and direction `d`, it is `(-dz*ux, -dz*uy, dx*ux + dy*uy)`. Flags and fringes made with x and z alone stood up out of the page and showed as dots from above. Look at the "ahead" picture: it should be one thin line.
- **Something held in two hands moves with both.** A net between left and right limbs tore down the middle when the two sides swung in opposite phase. Give both sides the same phase and a sway along the body, and it stays whole.
- **A corner needs three points close together.** An angel shark with a corner drawn as one point got round paddles and was a catfish to one judge; two or three points within a few units at the shoulder and at the tip gave straight edges and sharp corners, and both judges had it. The same change took a lace bug from "a beetle" to a lace bug.
- **A very long bill carries the heart.** For a bill longer than the body, set `S` so the heart rides halfway along it, root one limb going forward and one going back, and hang the head on the one that goes back. The lead law then holds with room to spare.
- **What sits on top or hangs below is turned into the plane.** The goblin shark's jaws drop out from under its snout, so they are drawn as two toothed bows thrown out sideways round the snout; the hornbill's casque stands on its bill, so it is drawn inside the bill's outline, narrower, with its two front points. Make the lower part wide enough to hold the upper one: a casque drawn wider than the bill read as two round eyes.
- **A stripe is a filled strip, not a loop.** Single wide limbs laid across a body read as ribs or eggs. Draw each stripe as two thin limbs from the midline that meet at the side, with a `K.web` of three rows between them, and take the web off the body itself so that the stripes are the only filled thing on it (`thylacinus`). Long curved horns laid out beside an antelope's body read as a beetle's feelers: the saiga was dropped for it.
- **What eleven first-try names had in common (2026-12-26).** Each animal was picked because one part is out of all proportion AND lies in the plane seen from above: a goblin shark's jaws, a pom-pom crab's anemones, a tripod fish's stilts, a harlequin beetle's arms. The part was drawn first, at full size, and the body was kept plain behind it. Pick the subject by that test before drawing; a saiga fails it, because its nose hangs down. No prism may sit ahead of the heart, so a great front limb carries none.
- **A ribbon that kinks half way along a curve (2026-12-26).** A limb of `section=2` takes its flat side from `normal` (straight up unless you say so), and where the limb runs within about 18 degrees of that direction the kit swaps to another one, so the ribbon flips there. The Watusi's horn, which leaves the head sideways and ends pointing forward, had a break in the middle. Give such a limb a `normal` it never runs along: `normal=[1.0, 0.0, 0.0]` for a limb that stays in the picture's plane.
- **Before you draw an animal, ask `twins.py` for its Latin name.** `python3 Tools/Build/fauna_kit/twins.py Acrocinus`
  says who already draws it, whatever we called it; with no name it lists every species drawn twice. A search by our own
  names let through a second harlequin beetle, horned orb weaver and frigatebird. All three were caught late.
- **Fangs do not survive the view from above.** A sabre-toothed cat was a mole-rat, a rat and an Arsinoitherium to four
  judges in two rounds: teeth laid forward are a rodent's teeth. Dropped. Choose the part that is wide from above.
- **To part two look-alikes, change the outline, not the markings.** The second frigatebird became a swallow-tailed kite
  and both judges still said frigatebird; as a magpie (short round wings, long wedge tail) both named it.
- **Before you name a creature, ask git, not your memory.** `git ls-files Tools/Build/fauna_kit/specs/<name>.py`: a script that writes specs will write straight over a shipped one.
- **Over the vertex limit in Charge alone (2026-12-26).** Charge puts sparks on every limb that is not in `bare`. A bird's wing feathers cost more there than the whole tail: put them in `SKIN`. The drongo went from 5353 to 4991 that way with nothing taken off.
- **A paddle, club or lure at the end of a swaying wire keeps no sway of its own.** It already rides the wire's end; a second sway folds it up (the drongo's rackets went from a leaf to an arrowhead and back each beat).
- **Only prisms count for the sting being last.** Wire may trail behind the sting (the jacana's toes, the drongo's rackets); a health prism there fails L5.
- **Jaws or arms? It depends where they are hinged (2026-12-26).** The bobbit worm's jaws started from the side of its head and two judges saw a mantis shrimp's arms. Hinged at the very front, close to the axis, and curving back in until the tips nearly meet, the same jaws were named as jaws by two fresh judges.
- **A winding horn is a real helix.** Drawn as a wave in one plane it was a snake; wound round a slanting line with `K.lifted(r + g*sin(w), a, z, g*cos(w))` and a fixed `normal`, it read as a kudu's at once, because the ribbon turns as it goes.
- **Thin lines from the hem are legs, whatever you call them.** Wiwaxia's seven spines a side were legs to both judges.
  Five flat blades with two edges and a web between them, narrow at the root, were blades. Give a spine, a fin or a
  leaf its two edges.
- **A thick club is a box, not a fat braid.** A `rib` with a wide girth crosses its own strands and reads as a petal.
  `K.grown(..., design="shell", strands=4, section=2, ties=1, step=4.6)` gives four straight edges and a rung at every
  step: the slate pencil urchin went from a flower to a name both judges were sure of.
- **When the odd part covers the head, drop the animal (2026-12-26).** The shovel-tusked elephant's shovel is its sign, but it hides the trunk and the face, and what is left was a weevil or a warthog. An odd part works when the plain animal can still be read beside it.
- **A curl drawn in the plane through the axis shows from the side and from three quarters (2026-12-26).** The flower hat jelly's 24 curls are each a spiral in (r, z) at one angle. From straight ahead they are spikes, but the ride camera is never straight ahead. Both judges named the species, not only "jellyfish".
- **Never leave a body flat: `K.hoop` and `K.ridge`.** Judges called batch after batch "paper-thin from above and from ahead". Crossbars drawn straight across a body cost nearly as much as half rings drawn over it: `K.hoop(name, side_limb, a, z, fat)` arches from one side limb over the face to the other, its twin does the other face, and `K.ridge(name, hoops, z0, z1)` runs the line of the back over their tops. Four to eight hoops and a ridge cost 500 to 850 vertices in the Time form and leave the outline seen from above unchanged. `fat` 0.5 for a flat animal, 0.8 for a bird, 1.0 for a round one. Put `Hoop`, `Band` and `Ridge` in `bare`.
- **`K.solid(SPEC)` does the same to a body that is already drawn.** Put it on the last line of the spec. It finds the two sides by the web that joins them (`K.web("Side0", "Side1")`), so give every body one. Over budget? `hoops=5`, then 4, then `line=False`. It leaves sheets such as `Leaf` and `Fluke` alone; leave an animal flat only when it is flat in life, as the lobster larva is.
- **Hoops are `shell`, never limbs.** An attack whips the limbs of the busiest parent, so ribs added to a side once became the thing a creature hit with. `K.hoop`, `K.ridge` and `K.solid` mark theirs; mark your own wall parts `shell=True`. After reshaping an old body, compare its prefab part by part with the last commit: prisms, moving parts and renderers should not change.
- **Give the odd limb the empty space.** A weta's feelers swept right round the outside, and nothing else out there, were read at once as feelers longer than the insect. Aardvark ears laid beside the claws were neither; moving the arms back by 12 units gave both.
- **Nothing may cross a claw.** One feeler lying over a hermit crab's pincers turned them into paddles on sticks; a web between the two fingers does the same. Leave the gap empty.
- **Texture goes over the back too.** Stones only along the edges of a caddis's tube were a frill. Chips grown from the hoops (`parent` = the hoop, `shell=True`) made it a case.
- **A bird needs a head wider than its neck.** With eyes on the outside of a straight neck a kiwi was a loon; a round head with the eyes inside it is a kiwi.
- **An open mouth is three hoops on the jaw.** The basking shark was named at once from its gape, though its flat outline is only a fish. Join it to a neck as wide as the hoops: over a narrow one it read as a diving helmet on a string.
- **Feathers start at the shoulder.** Both judges marked down a gap between the body and the first wing feather. Put the first one at about 0.05 along the wing.
- **Fur or armour, never both.** A pink fairy armadillo with bands and a fringe of hair was a mole to both judges; bands that each end in a square flap, with plate seams across them and no hair, was an armadillo to two new ones.
- **A crest becomes legs when it has knobs on.** Mirrored plumes with flags at their tips made an oarfish a cuttlefish. Bare plumes swept back, a body a third longer and half as wide, and one paddle a side made it an oarfish.
- **A round body (N of 4 and up) pays for every part N times.** Mass is the form that runs out first, because its strands are already at their thinnest: aim for a Time form under 4,400 vertices. Put every small repeated part (`Puff{k}_0`, `Fringe{k}_0`) in `bare`, or the Charge form gives each one sparks and doubles. Hang the thorns on the tail, not on the arms.
- **For something round, spend the parts on the rim, not on long arms.** A blue button drawn as a small disc with eight long feathered arms was a crinoid and a baby jellyfish to the judges. The same parts as a broad disc with 36 short clubbed stalks were named first by both.
- **A real pattern beats a real outline on a round body.** The moon jelly's four horseshoes and the sand dollar's petals and slots were named to the species by both judges on the first showing, once the middle was left clear: put the web round the pattern, never behind it.
- **Many arms with side spines read as forked arms.** A crown-of-thorns starfish was a basket star twice, once with a solid middle; its thorns stand up off its back, and nothing seen face on can show that. Dropped.
- **Check the vessels too before naming a creature.** A brittle star was drawn before anyone noticed that Brittle Star is a hull. `grep -rn '"<Name>"' Tools/Build/element_ability_table.py` lists the hulls.
- **A fan is rays plus a scalloped edge.** Nine rays from one root and one short bowed limb from tip to tip reads as a sheet, and it costs far less than a web. If the Charge form is over its limit, put the edge in `bare`.
- **Streamers are the surest signature.** A spoonwing, a moon moth and a standard-winged nightjar were each named at 4 or 5 on the first test. Take the sting's tail past the end of the streamers, or law L5 fails.
- **Detail at the end of a streamer must hold still.** Bars, keels and spots add their own sway to their parent's, so they swing out of the flag they are drawn on. Give them an `amp` of about 0.5, and feathers about 1.8 where the wing has 7.
- **An ornament that stands up cannot be laid flat.** The Bocydium's globes stand over its back in life. Laid beside its shoulders, one judge in two named it and the other saw a frog's feet or pollen.
- **Two rails need rungs.** The Tully monster's trunk, drawn as one line a side, was read as two stalks (a sea slug, a violin beetle). Four short rungs from rail to rail made it one hose, and both judges named it at 4.
- **A shape carried in front must be as wide where it leaves the body.** The Paddlefish's paddle on a thin neck was a sucker, then a bird's head. Start it at the body's own width.
- **A fish known by its paired fins turns into a lizard.** Every fin here has a mirror twin, so the Coelacanth's fleshy fins read as four legs (platypus, leaf insect, lizard) three times over. Dropped. Pick fish known by a front end, a tail or an outline.
- **Listen to the wrong name.** Both judges called the first Paddlefish a remora, so a real Remora was drawn next, and named by both.
- **Keep a cross band short of the far edge.** A band that runs from a flap's front edge to its hem follows the front edge only, so it pokes out behind on the back stroke. End it three quarters of the way.
- **Search the roster for the name before drawing.** The game had a swarming Locust, so the redrawn body is `grasshopper`.

- **Draw the whole shelf on one sheet before choosing.** Forty finished lab bodies had no creature in the game. Seen side by side in two views, about ten
  were ready; the rest are thin early sketches. Passing the laws is not being ready: `eel` passes and both readers saw a DNA helix, `comet` and nobody could say.
- **A tall sail, mirrored, is a pair of wings.** The first marlin was a manta. A narrow spike swept back, falling to a low ridge, on a longer body, was a marlin.
- **Feelers decide moth or butterfly.** Feathered: moth. Smooth and thin with a small closed loop at the tip (the club): butterfly. Thickening the tip looks like rope.
- **Ribs longer than the gap between them are a fish's.** A snake's skeleton wants short ribs of even length on a long line.
- **The bead nearest the crystal sets the Mass and Space size.** One at 10 u made the bone snake 3.5 times too long; the first bead at 23 u left it its own size.
- **Open jaws in the mirror plane are pincers, and a scalloped edge is a row of limbs.** A moray with both was "a mantis shrimp" to both readers. The same eel
  with a closed head, two small fins at the neck and one smooth long fin was "eel" to both. When a part keeps being misread, take it away.
- **Give the giveaway its own open space.** The firefly's lamp is a bare cage behind a skinned pod: a beetle, and then both readers saw the light.
- **Do not name a limb after a growth** (`Prop`, `Thread` ...: `_kit.GROWTHS`): the form that grows one stops with "a limb the body already has".

## Lessons from the Spanish dancer (2026-12-21: made from these skills alone, for a cell that lacked it)

- **A limb may have many points** when its shape is a rhythm: a ruffled hem is 25 points from a small function
  (`hem_line`), with the wave going out AND up so it ruffles in all three views. The 4-to-6 rule is for plain limbs.
- **A point off a copy's own plane** (a ruffle that stands up) must turn with the copy or law L6 fails:
  `K.polar(hypot(r, y), a + atan2(y, r), z)`.
- **`"motion": pulse` is only for limbs that open and close from the axis.** `animate.py --metrics` printing `lock n/a`
  means the body has no power stroke: leave `motion` out and let the wave carry it.
- **`"species"` is one word** (`SpanishDancer`): it names every asset. The spaced name goes in the Spawn Matrix row.
- Add the animal's word list to `ladder/blind_meant.py` BEFORE you ask a judge.

## Lessons from the ladder (2026-12-11: nineteen bodies made and reworked for `/fauna-ladder`)

- **Is the name free?** `ls Tools/Build/fauna_kit/specs/<name>.py` before step 2. The kit has about ninety bodies and
  on 2026-12-11 a second "pterosaur" was started over the first. `fauna.py new` refuses an existing name: never work round it.
- **The sheet draws limbs now.** Until 2026-12-11 `fauna.py sheet` drew only membranes and prisms (a grown limb is
  edges, and it drew triangles), so every maker judged a body it could not see. Fixed in `dossier.sheet`. For four
  views, or one element form: `python3 Tools/Build/fauna_kit/ladder/view.py <name> out.png [--form Charge]`.
- **Those drawings make every limb too bold: look at `view.py <name> out.png --in-game` before you call a body done.**
  A limb's strand is 0.18 units wide at its root and 0.08 at its tip, which is under one pixel on a 1080-line screen
  from 200 units. The plain picture and the naming test draw it as a full bright line. Seen in Amoebius on 2026-12-27
  (not in Unity): a goliath beetle, nearly all web, read well, and a butterfly whose wings were open wire with a few
  webbed bars fell apart into loose scraps. So the parts that name the animal must be web, or stand on web. Leave a
  part open only when the animal is still itself without it.
  - **How to make an outline solid** (126 bodies done this way on 2026-12-27; the bear and the painted lady were seen in
    Amoebius and read at once). A leg, paw, ear or feather drawn as ONE closed line: `K.fill(name, limbs, membranes,
    prisms)`, called last, before the sting. Two lines that run the same way, back and belly or the two sides:
    `K.web(a, b, 3, every=2.6)`. No prism moves. A web over a web is brighter, so solid spots, bands and stripes still
    show on a solid body.
  - **A web joins its two lines point by point, so it fills a notch.** Between a butterfly's front wings or an owl's ears
    that makes a flat top. Web each wing to the body's own line instead (`Fore` to `Core`, `CoreIn` to `Hind`).
  - **`every`** is the units from row to row (1.3 when left out). A big plain web wants 2.6; a form over the vertex bar
    wants 5 or 9. Then put the small parts' names in Charge's `bare`: sparks on forty claws cost more than the body.
  - **A leg drawn as one line vanishes, and the body floats.** `K.stout([names of the leg's parts], limbs, membranes, a,
    (width at the top, width at the foot))` sets a twin line beside each part and webs the two, in the plane the animal
    is drawn in (`a` is its angle in `K.angles(N)`). The leg itself stays, and so does any prism on it. A width of about
    1.25 times the leg's girth at the top and 0.85 at the foot suits horses, dogs and waders alike (47 done this way).
- **The outline number is a guard against twins, not a target.** `elements.py --silhouette <name>` takes about 10
  seconds: run it on the first ROUGH body to see who you resemble. Under about 0.40 against a kept body means change
  the PLAN. Do not search shape numbers to raise it: makers who did passed the bar and lost the animal. And check the
  bar is the game's: a checkout without the vessel hull models prints 0.522 where the game's is 0.406
  (`/fauna-ladder` section 3, step 4; `ladder/outline.py` measures with the hulls). If the true animal cannot clear
  the bar, keep the animal and report the number: accepting it is the person's (`silhouette.ACCEPTED`).
- **The sting shapes the forms.** Nothing may reach behind the sting, so a Time or Space form cannot trail behind
  the body: fling what it adds sideways or forward.
- **`"lead"` is a quarter of the length at most,** so a head, mantle or bell ahead of the crystal is short and the
  body also runs behind the crystal. Plan the proportions with that in hand.
- **Leave the Mass form room.** A base body over about 3,700 vertices puts Mass at the bar with rings spaced x1.5.
  Spend vertices on the two or three shapes a child would draw; use `step=2.0` on long straight limbs.
- **Surface reads, lines do not.** The bodies a stranger could name had woven mantles, cages, veined membranes and
  barbed plumes. But keep the big shapes bold: detail never rescues an outline.
- **Every prism on a lifeform is a health prism (law L4, Garrett 2026-12-13)**, in a plain or a danger state; a sting
  counts. No count is required, so a 2- or 3-prism body lives in `specs/` (`/fauna-ladder` section 4).
- **Prove it reads:** you cannot judge your own body. `ladder/blind.py` makes an unlabelled picture of every body
  and `blind.py score` scores fresh readers' guesses by a stated rule (`/fauna-ladder` section 7). On 2026-12-11
  fresh readers named six of sixteen bodies their makers could all name; each miss was reworked from what the reader
  CALLED it, proportions first (`/fauna-ladder` `references/brief_refine.md`). A second test with two readers a
  picture named ten of nineteen by both and missed four by both. Use two readers: one reader's answer moved an
  unchanged body by a verdict.
- **Ask whether the PLAN hides the animal before reworking detail.** Named after a rework: a seahorse drawn as one
  true profile that the half turn doubles (it had been a three-tailed pinwheel), a pterosaur whose wings lie level
  in one view. Two more were named by both readers only in round 6, each by one change of plan:
  - **Put the whole icon in ONE plane.** The hammerhead's hammer lay in one plane and its tail in the other, so no
    view showed a hammerhead ("flying fish", "tuna"). With hammer, pectorals and tail in one plane, and the hammer
    thin front to back with a neck behind it (a deep one read as a tail fluke), both readers said hammerhead.
  - **One closed body; a mouth is a wedge cut into its front.** An anglerfish drawn as two mirrored lobes that met
    only at the tail was a moth to both readers: the gap between the halves read as the gap between wings. One solid
    disc with a short wedge mouth, a few thick fangs, a ring for an eye and one plain lamp was an anglerfish to both.
  - **When judges name the wrong animal, add the part only yours has.** Two long tail streamers with a sharp face
    are a swallow, and with big eyes a goldfish. A blunt snout, four slanting gill slits and the notch near the tail
    tip made the same body a thresher shark to both judges. Improving the parts it shares with the wrong animal
    (a finer nose, a neater eye) only swapped one wrong name for another. A narrow neck at the heart also says "bird": for a
    fish, let the first points of Side and Face leave the heart almost sideways so the two outlines join.
  - **Soft leaves in pairs are flaps.** A leaf sheep, a slug under a fleece of leaves, was a sea scorpion, a Melibe and
    twice a Kerygmachela to four judges, with ten separate leaves and with sixteen overlapping ones. Flat paired blades down
    a long body are Cambrian swimming flaps to any reader. Dropped.
  - **Curved horns ahead of a wide head are jaws.** A mammoth was an antlion or a stag beetle until the trunk came out thick
    and filled between the tusks and past their tips; even then only one new judge of two named it.
  - **Draw what the judges wrongly guessed.** A wrong first guess from two strangers names an animal the wire already draws well. Kerygmachela, the telescope goldfish and the tiger flatworm all began as wrong guesses about other bodies, and two fresh judges each named all three at the first showing.
  - **Vertices are paid per limb, not per length.** Over budget, longer steps save almost nothing. Take limbs out (eleven flaps became eight), or list the second edge of a flap in SKIN to leave it bare in Charge. Webbing the flaps into one sheet is cheaper still, but the row of flaps is gone and so is the animal.
  - **An animal whose name lives in its fins' softness does not survive the wire (2026-12-26).** A lungfish went through three rounds as a stonefly, a cockroach and a newt: four soft threads are legs. Spriggina, with an open crescent, a filled one and a feather body, was a trilobite each time bar one. Both dropped after three rounds. The stonefly the judges kept seeing was then drawn on purpose.
  - **A gap down the middle of folded wings makes wing cases.** Web the wings to each other across the midline and the beetle goes away.
  - **Use the second plane (2026-12-26).** `Q = polar(r, a + math.pi / 2, z - S)` beside the usual `P` puts legs, side fins and the body's width at right angles to the sail, crest or anvil. Every judge who complains that "above" and "ahead" show nothing is asking for this. Both views then show a different side of one animal, and Stethacanthus was named exactly by both judges at the first showing. Any animal whose famous part stands up on its back can be drawn this way. Beware the mirrored sail: two of four judges first saw Dimetrodon's pair as a gliding lizard's wings.
  - **The second plane brings back dropped animals.** The hoopoe had been given up as unreadable because its crest stands up while its wings lie flat. With the crest in `Q`, two judges of two named it, and a Nyctosaurus with its forked crest as well. Before giving an animal up for good, ask which plane its famous part lives in. The coelacanth came back the same way, two of two.
  - **A crest must start on the forehead.** Parasaurolophus's crest, rooted where the head meets the neck, was an axolotl's gills or a pair of flippers. Rooted two thirds of the way up the face, rising over the skull and lying close along the neck, both judges named it.
  - **Three facts name an animal; one alone does not.** The John Dory got the surest answers so far (3 of 3, twice) from a deep round body, one ringed spot and long trailing threads, each drawn once and large. When a judge is unsure, add the second or third fact before adding detail to the first.
  - **A crest feather is a leaf, not a line.** The cockatoo's crest was a fish's fin when webbed into one sheet and spider legs when drawn as single ribs. Two ribs that meet at a forward-curled tip, webbed only to each other, four of them from one spot on the brow, and both judges named the species.
  - **Farm animals are named by one thing each**: a donkey is its ears, a Highland cow its fringe under a pair of swept horns. Long hair on the belly hides the legs: keep each hair well under half a leg.
  - **Not every larva is easy**: a fluke larva with a forked tail was a tuna and a spoonworm, and a Lacrymaria with a winding neck was a lacewing and a worm. The ones that pass at once have an organ nothing else has (a horseshoe, a web of threads from one knot, one huge eye). A long bare tube with something at the end is always a worm.
  - **Plankton larvae are the easiest animals of all**: nature drew them as open outlines with one or two solid organs, which is exactly what our bodies are. A zoea is a helmet, one huge eye and two spikes; a trochophore is a top with a belt and a tuft. Before another mammal, look for a larva.
  - **A bag of eggs is a string of solid beads, not a leaf**: with one leaf-shaped web at each hip a Cyclops was a mantis and a water bug; with four round eggs in a string both judges named it, egg sacs and all. **Keep a solid part off the body's own cross line**: a nucleus tied straight across from the edge read as a belt round a Euglena; hang it from the near edge, off the middle.
  - **A single cell is named by what is inside it**: draw the outline open and the organs solid. Two round nuclei and a median bar are Giardia; a string of beads in a trumpet is Stentor; both were sure at the first drawing. An outline alone is not enough: three drawings of desmids (lobes, forked arms) were named a lobster, a turtle and a Venus flytrap, and a saddleback caterpillar with horns at its corners was named a desmid.
  - **Listen to the judge who is sure**: a belted cow was a British Saddleback pig to a judge who was sure of it, so it was redrawn as that pig (lop ear forward, disc snout, teats, band moved to the shoulder) and both next judges named the breed. A wrong name given with confidence is often the better animal. A ground sloth was dropped: any long arm with big solid claws is Therizinosaurus, and the game has it.
  - **Bars between two curved lines are a comb or a brush**: a long upturned beak with close bars across it was Pterodaustro to both judges at once, where a plain upturned beak would be an avocet. Lystrosaurus was dropped: a blunt shovel face with two tusks was a hippopotamus to one judge and Deinotherium to the other.
  - **A giant is told by its legs and neck, not its beak**: on a round body the same beak was a dodo to one judge; on long legs and a long neck it was a terror bird. A four-tusked elephant was dropped: with a long lower jaw it is Platybelodon to everyone, and the game has one.
  - **A blunt knob is two lines and a web with an open end**: one thick limb that widens frays into three strands and reads as a twig. A fork on a nose is a moose, whatever its size: the thunder beast was dropped after two tries.
  - **Relatives are told apart by the crest alone**, so the body can be the same: a hatchet with a spike behind it is Lambeosaurus, never Corythosaurus; a nose horn bent forward is Einiosaurus, never Styracosaurus.
  - **Dinosaurs read better than most living mammals**: each is known for one odd part (a nose horn, a thumb claw, a brush of bristles), so draw that part twice its size on the same plain two-legged body.
  - **Half of one animal and half of another names a fossil at once**: a crocodile's head from above on a fish's scales and fins was Tiktaalik to both judges, sure 3.
  - **An animal that carries something is named by its load**: draw the load big, open and separate (eight eggs beside the legs, not a heap under them) and the plain toad beneath it gets its exact name. For a lizard the pinch between a fat tail and the body says gecko.
  - **The odd part must be the solid part.** The first shoveler had its head and flank solid and its great beak open with a comb of teeth, and was a caterpillar to both judges. With the beak solid and the rest open it was a shoveler. Teeth along an edge read as legs.
  - **Two odd solid parts on one plain body are enough for the exact species** (parasol and sleeve). An arm that carries a spike, a web and three fingers is a tangle: judges took an Iguanodon's thumbs for a griffin's wings.
  - **An ear is a leaf, not a stick**: two straight edges read as a horn or as an aardvark; bulge both edges in the middle and web them. A long hopping foot and small clawed hands then told the bilby from the aardvark. A dinosaur is told by what stands on its nose.
  - **If the animal's name says what its face does, draw only that, twice its size and solid** (crossbill: two hooked beaks that cross). A coat of loops reads as a mandarinfish when each loop is a solid band left open in the middle.
  - **A ringed tail is two lines with solid rings between them**, carried up over the back where the sting cannot cross it: that and rows of marks named a genet at the first drawing.
  - **An animal of two halves is the easiest of all**: fill the upper half solid with a straight hem and leave the lower half open (honey badger, at the first drawing). A hooded merganser was dropped after three: a round crest hanging behind a head is a throat pouch, an ear or a gill, whatever its edge.
  - **Bands across the breast name a wader at once** (killdeer, sure 3 twice). **Put a cheek under the eye, not behind it**: hung from the back line it was a nape patch and the finch was a redpoll.
  - **A parrot's beak is one smooth solid hook**: with bristles at the root it was a frogmouth. **A tail cocked up beside the heart** is enough for a wren, though the sting runs through it.
  - **A crest and bars across the tail are a blue jay; an eye stripe alone is nobody**: a nuthatch was dropped after three drawings, because a stripe through the eye reads as a gill, a wing or a crest. Choose small birds with a mark on the wing, the tail or the outline.
  - **A small bird is its wing bars**: draw the folded wing as one line, and put only the bars in it solid. Two bars and a collar are a pigeon, one broad bar and a mask are a goldfinch. Nothing may stick out past the beak or the head: a small curl there made the pigeon a quail.
  - **A fin is a solid border with open rays, swept back**: filled solid to the body, the sea robin's fans were read as gills and wings; with a solid rim, three rays and the back edge swept toward the tail both judges said fins. A parrotfish was dropped after three drawings: its beak read as lips, then as a tail.
  - **One solid patch in each claw is what makes a scorpion an emperor**: a common family member needs the one part that is biggest in that species drawn solid and drawn too big. Count the legs before judging: judges do.
  - **The strange corner of a wing names a moth**: the Atlas moth's hooked tip with a snake's eye and its three-cornered windows were named at the first look, while a chessboard butterfly could not be afforded (six patches a wing breaks the vertex budget). **A long fish is two parallel lines, not a lens**, and its jaw has to stand open with the teeth as long as the gap.
  - **A perched bird side on, tail to the heart**: wire body, one solid folded wing hung from the back line, two thin legs with one toe each, and then ONE solid thing on the head (the cardinal's mask). A mandrill was dropped after two drawings (a heavy monkey on all fours with a beard is a bison), and a kookaburra after two (it is a kingfisher, and there is one).
  - **A ringed tail held up beside the sting is free**: it stands in the empty space behind the heart, so it can be as long as the body. Leave pale gaps as wide as the rings, or it is one solid leaf.
  - **A corkscrew is a twisted ribbon**: two lines that swap sides every 14 u with a web between them; as two bare crossing lines it was a scribble. A guinea pig was dropped after three drawings: big solid patches on an animal with no neck and no legs are wings.
  - **A horse is its neck**: a solid mane standing off the crest, the head hung from the top of it, and a face longer than the neck is wide; then the coat can say which horse.
  - **Two solid triangles side by side on a head are an open beak.** A lynx with long ears was an eagle twice; ears no longer than the face (11 u), wide at the foot, with a THIN brush on each, and a muzzle that sticks out beyond the forehead, made it a lynx twice. **Legs that end in a point are ribbons; a leg is a closed post with a foot** (eight points: down, along the sole, back up).
  - **Four-legged animals side on, rump to rump, on four plain legs.** A big solid patch hangs from the back line by two lines and a web (`blob`), so it needs no stalk; small spots do, so scatter them from the back AND the belly, in three sizes. A cow is patches, an udder and a horn; a dog is its ear and muzzle.
  - **A fish with a long bill goes bill to bill**: the join takes the bill's point, which is a line anyway, and leaves the tail free. **A jet of water is a limb**: an archerfish's spit was an Opabinia's trunk and a sawshark's snout. A thing that flies free of the body cannot be drawn.
  - **Draw the animal doing the thing it is famous for.** An ant is one of ten ants; an ant with a solid leaf over its back is a leafcutter, sure 3 twice, at the first drawing. Wire body, solid load.
  - **An animal that pretends to be a thing: draw the thing whole, then put the animal's feelers on it.** The dead-leaf butterfly is one leaf with a solid midrib and six side veins, plus a head and two clubs. **An animal that lives in a shell needs a face outside it**: a queen conch with a lip, knobs and a spire but no animal was a swallowtail, a cuckoo and a whale.
  - **A tortoise is a shape from the side, a turtle is a shape from above.** Seen from above with bow-tie stars it was a pond turtle; side on, a tall dome with rays spreading DOWN from the top of each plate, a stretched neck and legs like posts was a star tortoise at once. **A mark that is really a number or a letter can be drawn as itself**: the eighty-eight butterfly's 88, thick (3.4) in a thin ring, named the species twice.
  - **A butterfly with tails goes nose to nose.** Tail to tail, the heart swallows the tails; the other way round they stand free at the ends and the wings fill the middle. And never call a limb's variable `core`: that name is the crystal's.
  - **Whiskers on a round head are feelers.** The ribbon seal was a beetle until its whiskers came off and its head grew. Leave off any thin line at the head of a mammal that an insect would also have.
  - **A marking drawn as a closed ring can be two half lines from the middle.** The violin on the fiddler beetle is one limb down the seam and, on each side of it, two lines that leave it and come back to it, with a web between: no line has to cross the open back.
  - **One solid mark in an open body is the strongest drawing there is.** The black widow is an empty circle, eight thin lines and an hourglass, and both judges were certain. Look for the animals a child knows by one mark, draw the mark solid on a limb of its own down the middle, and leave everything round it bare.
  - **A snake needs a solid head.** An empty loop at the end of a banded tube was an earwig's pincers; the same loop filled in, with a pale line down the middle, was a viper to both judges. A pattern down the spine goes on a limb of its own that follows the curve: hang each solid diamond on that line.
  - **Stripes alone say potato beetle; the outline says shield bug.** The same four stripes became a shield bug when the shoulders went square and spiked and the edge got its chequers. When a pattern is shared by two animals, change the outline, not the pattern.
  - **A narrow wing swept back is an oar.** Two judges saw a backswimmer in the bee fly until the body line was set back to c = -20, which leaves room for wings half as long again, held straight out. A neck in front of elbowed feelers is a weevil: shorten the neck, give the head its eyes, make the feelers straight. And an animal known by its tail goes nose to nose, or the heart hides the tail.
  - **Stripes that run along the body are as good as bands across it.** Two lines ruled from tail to shoulder with a web between, four of them, named the June beetle to the species at once. And a crab that has a famous thinner cousin (king crab, spider crab) reads as the cousin: thick legs drawn solid turn into fins.
  - **The view from above is not only for insects.** Turtles, crabs and spiders drawn tail to tail with `K.domed` were named to the species at the first drawing. Give each animal the one thing its name is made of (plates for a hawksbill, paddles for a swimming crab, open arms for a crab spider), draw that solid or out of proportion, and leave the rest open.
  - **Bands say bee or burying beetle, whatever carries them.** Oil beetles were drawn three times (bands, a solid belly, a long belly) and named once: a swollen body with bands is a bee. A moth at rest with plain wings is a beetle, and the same moth with its wings spread is a red admiral. For a butterfly the EDGE names the species: tear it well into points and bays, and keep its blotches loose inside the wing, because one that runs in from the edge is an admiral's band.
  - **A judge's wrong guess is the next commission.** The goliath beetle was twice called a cockchafer and the longhorn a wasp beetle; both were free, and both passed at the first drawing. In the Charge form every limb NOT in SKIN grows thorns: a body over budget only in Charge is mended by adding belly lines, eyes and small legs to SKIN, not by cutting the animal.
  - **An animal drawn from above needs a back and a belly before it is done.** Look at the `above` and `ahead` views of view.py: two slivers there mean a cut-out. Use `P = K.domed(a, c, half width, height, droop=0.8)` in place of `K.polar` (`vane=0.45` for butterflies, whose wings then stand in a V); draw every band with `K.across(P, a, c, p, q)`, because a band drawn straight from edge to edge stays flat; hang a `Keel` line under the body from the tail to the neck and one `Belt` hoop across it (about 200 vertices; where they do not fit keep one). A flat-winged moth takes a low dome (7): at 14 it read as a beetle.
  - A spot costs four limbs a pair of wings. Ten spots an animal is the most that fits; look for a real cousin with fewer spots before dropping one from the species you meant.
  - A butterfly's outline can BE the two body spindles, one a side, from the tail round both wings to the head: the edge carries the prisms and leaves the budget for the pattern. Two or three solid marks a wing, in their real places, are enough for the species.
  - The two-animal plan has a true reading of its own: many insects really do join tail to tail, and judges say so. Choose those first. A spot is two half-hoops webbed together, hung from the edge by one short line.
  - An insect from above, its real bands solid and in their real places, is the most exactly named drawing in this kit: judges give the Latin name. Look up where the bands sit on the living animal before drawing them.
  - Solid wing cases with one open seam down the middle say beetle faster than any number of legs.
  - When two judges who have not spoken agree on the wrong animal, check whether the game has that animal; if not, draw THAT, properly, and judge it again. And stripes inside an open outline float free of the body: stripes need a solid head beside them or edges they touch.
  - Give the one long part that names an animal (a longhorn's feelers) a clear sweep of its own, outside everything else and crossing nothing.
  - An insect seen from above with stripes down its back reads at once. A bird that is known by black, white and a RED bill does not read in one colour: without the red it is any wading bird.
  - Bars that run from the back line to the belly line carry a whole animal when the bars are few (four on a hyena, seven on a snake) and the gaps are as wide as the bars. A body that bends has to bend BELOW the heart: lower the whole curve until every prism on it trails.
  - A band on a bill is worth as much as a band on a body. And a smooth curved limb set low on a bird is a wing to half the judges, whatever is behind it: a penguin whose flippers curve is a hummingbird.
  - Two dark parts that touch become one: where a webbed bill meets a webbed cap, leave the bill open. And a stripe that turns a corner is one web between two lines that turn with it, so keep its two lines the same number of points.
  - WEB WHAT IS DARK, LEAVE OPEN WHAT IS PALE. Before drawing a pied, barred or banded animal, list its dark patches, take the body's own web out, and give each patch two short lines and a web. Four animals drawn this way (okapi, clown loach, lapwing, and the sergeant major before them) are among the surest readings here: the pattern names the species where the outline only names the family.
  - BARS ON PART OF AN ANIMAL: web the plain part between its own two short lines that lie on the outline, stop it where the pattern begins, and web only the bars after that. The contrast of solid front and barred haunch made the okapi the surest reading in this list. Thin bars carry no sparks: name them in the skin list or the Charge form is thousands over.
  - SOLID LIMBS: a limb that names the animal is drawn as two lines with a web between them, not as one wide wire. The gorilla's arms as wire were a tangle; webbed and STRAIGHT they were arms (webbed and wavy they were hair). Use it for the one pair of limbs that matters. And leave a small ear out if it stands off the head: judges read it as a horn.
  - An animal that tapers into its tail, a dinosaur above all, has the heart where nature thins it: tail to tail costs nothing and leaves the whole of both bodies. And an animal known by how it SITS does not work across the axis: drawn upright along the rod it lies on its side in every picture, and nobody turns the picture (proboscis monkey, read as a beagle and a weevil).
  - Two horns side by side are one horn in profile. Lean them apart in the second plane until the view from ahead shows a V, and leave the snout showing past their roots: with the horns at the very end of the face the head was gone.
  - The END of a nose names the animal: the same long snout ending wide read as an aardvark, and ending in a point as an elephant shrew. When a judge names a relative, compare the tips before changing the body.
  - A flat blade that lies across the picture is invisible from the side: draw its loop in the second plane, so that it shows from ahead and in the three-quarter view, and both judges will name it by that loop.
  - A standing bird tail to tail has everything a judge needs in one side view: the S of the neck, the bill in empty air, and the legs. Five of the six dropped animals tried again this way passed; the one that did not, the barreleye, is known by something transparent, and wire has no glass.
  - A bill needs empty air on both sides of it: tail to tail, folded wings, nothing beyond the head. Two judges found the folded wings hard, so keep them thin and let the bill carry the name.
  - Go back over the drop list whenever a new pose is found: an animal that failed for its pose is not an unreadable animal. Both judges found the wrasse's mouth faint; give a face one clear gap for a mouth, not a line inside the web.
  - TAIL TO TAIL. A pair may also stand with the tails at the heart and the faces outward: start both edges of the body at the heart as the tail stalk, fold the fork of the tail in beside it, and put the eye, the mouth and the brow at the far end where nothing crosses them. Use it for any animal known by its face; two deep fish mouth to mouth are always read as kissing gouramis. SOLID BARS: a stripe drawn on a webbed body vanishes in the hatching. Leave the body's own web out, and web only the bars, each between two straight lines from back to belly.
  - A wing drawn as a leaf needs veins that start on a midrib; the web's own lines then read as the blade of the leaf and not as fur.
  - A closed loop for a fin is read as a ring until it has a ray in it. One short line from the body into the loop costs about thirty vertices and is worth it.
  - Listen to the wrong guesses: judges shown a failed widowbird and a failed springtail said guppy and mayfly nymph, nobody had drawn either, and both passed at once. Two streamers are always a quetzal, a tall scalloped sail is always a sailfish, and a webbed curtain is always a fin, never a bird's tail.
  - Spines are drawn as narrow wedges with both feet on the back and clear air between them; three wedges were enough for two judges to name the species. A springtail beside it failed three judgings: a forked limb behind three pairs of legs is always read as hind legs or as an earwig's pincers.
  - An animal told by its face does not work in a pair with the heads at the heart: two fangtooths and two humphead wrasse failed three judgings each, because lips, fangs and brow all fall in the ten units where the two bodies meet. One told by its back, its fins or its tail passes at once.
  - The one odd part must stand clear of its neighbours: a sword webbed into the tail fan was only a big tail, and pipes behind the sweep of the feelers could not be seen. Give the fan its own root line and leave a wedge of dark between it and the sword.
  - An open mouth cannot be drawn inside the body's own web: the web fills the gape. Run the body web to the roof of the mouth only and make the lower jaw a small webbed piece of its own hung from the throat. A fin sewn along an edge is one line inside the outline with nine short rays across.
  - Length against depth names a fish before any fin does: the same face, fin and tail on a body a quarter longer and a fifth shallower went from sea bream to mahi-mahi. An eye ring must not touch the mouth line, or both become a tangle.
  - Three side-flat animals in a row (flea, hatchetfish, sandhopper) passed first time: look for animals that are thin from side to side, because the pair recipe draws exactly that. Bowed lines across the web at every plate edge turn a filled outline into a plated body, and five rings of radius 2.4 set 13 percent in from the edge read as lamps. The one line judges disliked is the Flank arc on a thin fish: leave it off when the real animal is flat.
  - An insect that is flat from side to side is made for the pair recipe: the body is one web, five bowed lines across it say hoops, and the view from ahead (a thin line) is itself a clue the judges used. A skimmer was dropped after two drawings (frigatebird, swallow, pterosaur): spread wings outvote any detail of a bill, so a bird known by its bill must stand with its wings shut.
  - A hoofed animal in the pair recipe is known by horns against the sky and one thing under the chin: two webbed scimitars and three hairs of a beard were enough. A proboscis monkey was dropped (rat, aardvark, big cat, mastiff): a face that hangs down over its own body has no outline, and drawn-up knees in front of a belly are a tangle.
  - When two judges independently give the same wrong name and nobody has drawn that animal, draw that animal: an Oviraptor that both called Allosaurus became one with four edits. For a bird known by its legs, shrink the body to two thirds, not the legs longer: a longer neck made the stilt a stork both times. Two paddles at the end of a tail say motmot.
  - A fish known by its bite needs the bite pushed: deepen the notch, put the lower jaw ahead of the upper and make the teeth as long as the eye is wide. A ring of puppies round a bowl was dropped after one judging (rats, ants) and a redraw that ran over budget: a dog is known by its profile, so seen from above it is only a long oval with legs. Rings of whole animals need an animal that is known from above, or one lying flat on its side like a fish.
  - A ring of small whole animals round a shared knot reads at once. Start every tail at the heart, swing it once round the ring with a rise and a dip so it passes over one neighbour and under the next, and lay each body flat to the front view as two webbed side lines. When a form is over budget after x2.6, thinner lines no longer help: take out a whole line. A back sail outvotes everything else: Ouranosaurus was read as Dimetrodon by both judges and dropped.
  - Hair cannot stand in for an outline. Two komondors made of hanging cords were read as an Afghan hound, then, with thicker cords, as a flytrap and a larva, and were dropped. If the coat hides the shape in life, choose another animal.
  - Where a long bill meets a thin neck, the head must be a knob. Raise the top line and drop the under line together over ten units, or the bill and the neck read as one hose.
  - A standing bird is a long-legged hunter with other numbers. Take the last two-legged pair, change the top and under lines, draw the folded wing as a closed leaf on each flank, thin the legs, and spend the rest on the one part nobody else has (a crest as long as the bill, a pouch).
  - Use the width too. A bulldog is known from above and ahead: shoulders twice as wide as the hips, legs bowed out. A pair of crests is known the same way, as a V. Give one feature to each view, and the side view needs less.
  - A head that hangs needs lines of its own. When one web runs from the brow round the face to the belly, it fills the throat and the animal reads as a bison. Draw the face as its own pair of lines from the brow, leave a gap behind the jaw, and hang the beard in the gap.
  - One proportion pushed all the way names the exact species. The same dog, drawn with a body nearly to the ground, is a Scottish terrier; drawn with legs longer than its body, a maned wolf. Push the one thing people say about the animal, and keep the head plain.
  - **Wool cannot be drawn as an outline alone (2026-12-26).** A merino sheep was tried three times with a fleece of scallops: sheep and Highland cow, then two bighorn rams, then boar and cattle. Scallops read as rough hair, and anything curved beside a woolly head reads as a horn. A soft animal needs another idea than a ragged edge; a smooth one with one loud part (the pig's corkscrew tail) is named at once.
  - **An ear smaller than four units is a horn (2026-12-26).** The dromedary's ears were two single ribs standing off the brow, and both judges, sure of the camel, still called them horns or a tangle. A small ear is one short rib folded back along the skull. A tail drawn as a curl (a spiral of one rib, normal across the body) is the quickest way to say dog.
  - **Let the topline do the naming (2026-12-26).** Corgi, hyena, capybara and bull terrier were each named exactly by two of two judges on one or two drawings, and in every case by the top edge: ears and no tail, a falling back, a flat head with the ears far back, a brow with no step. Write that one sentence about the topline before the first number; if there is none, take another animal. Judges' one steady complaint is a muzzle that thins to a point at the heart: keep it at least six units deep by r = 6.
  - **A flank rib is an arc, not a box (2026-12-26).** Ribs that leave the back at a right angle, run level and come back read as a panel, a saddle or a shell, and both judges said so. Give the rib six points: shallow at the shoulder, deepest at two thirds, shallow at the rump. And two blunt faces need a gap: let only the tips of the noses touch, or two muzzles become one block.
  - **A crest needs a neck to stand clear of (2026-12-26).** Corythosaurus's helmet was the right shape at first drawing and read as a bent neck, because the neck began at the helmet's own back edge. Narrowing the helmet, cutting a notch straight down behind it and starting the neck lower made it a helmet, and two of two judges then named the genus. Do not spend tries on a bird with a deep bill and an S neck (the terror bird, three misses): it is a swan, a flamingo or a pelican to everybody.
  - **Give the famous part empty space (2026-12-26).** Deinotherium's chin tusks were there in the first drawing and could not be seen, because a foreleg stood behind them. Moving the leg eight units back and the tusk four forward, with nothing in between, was the whole repair, and both judges then named the genus. Trunks that meet at the heart make the best join of any pair so far: nothing of the face is pinched into the point.
  - **Extinct animals with one famous part are named to the genus (2026-12-26).** Elasmotherium (one horn on the brow) and Carnotaurus (two horns, no arms) were both named by both judges, 3 of 3 sure, at the first judging. Hair that hangs is a ragged EDGE of the outline: drawn as separate tufts under a belly it was teats or extra legs. A horn or a cone is two ribs that start apart and run straight to one point; if either bows outward it is a leaf or an ear.
  - **One joined fountain beats two loose ones (2026-12-26).** The bird of paradise took three drawings. Eight loose strands were spider legs or a lyrebird; the same plumes webbed into one spray down the middle cost half as much and read as plumes. What finally split it from the lyrebird was the BODY: a big head on almost no neck, a stout bill, wings up over the back, and tail wires that run on straight, since a curl at the tip is the lyrebird's own sign.
  - **Two animals with the same horns are told apart by the ears (2026-12-26).** The first blackbuck was a kudu to one judge of two: broad leaf ears and a wide open spiral are the kudu's. With small narrow ears, five tight turns instead of four, and the horn axis dead straight, both said blackbuck. Before you draw, name the nearest animal already in the game and change the part they do NOT share.
  - **A ball of wool is one ring (2026-12-26).** A poodle's pompom is a single closed loop of nine points in the body's plane, hung on the leg at t 0.72 and listed in SKIN: ten of them cost less than one webbed fan, and both judges were as sure as they can be. Two puffs that touch melt into one, so cut the outline in to the neck between the topknot and the mane. A runner wants its legs flung OUT of the body's own outline: legs folded under it were read as anything, legs fore and aft as a greyhound.
  - **Dog breeds, and a flier on foot (2026-12-26).** Breeds that people made are caricatures already: one proportion pushed past sense, which is just what a wire drawing can say. Two dachshunds were named by both judges, as sure as they can be (3 of 3), at the first drawing: long level back, legs a tenth of it, ears hung to the jaw. And an animal known for flying need not fly: Quetzalcoatlus walking on its knuckles, wing fingers folded back like umbrellas, was named to the genus by both.
  - **Choose the outline before the pose (2026-12-26).** The game shows a long body lying on its side, so an animal whose only sign is that it STANDS UP reads as one running: two meerkats on sentry duty were kangaroos, then greyhounds and horses. The gerenuks got away with it because the neck names them. A hanging bat needs its big ears: with short ears and a long muzzle it was a grebe. The same hour two dodos and two strutting turkeys were named by both judges at the first asking, because no other animal has a round body with a curl for a tail, or that fan. Ask first which line of the outline nobody else has; if the answer is a pose, choose another animal.
  - **Give the animal the thing it does.** A gerenuk on four legs is one more gazelle; standing up at a tree with its neck stretched, both judges named the species. Lengthen what the name praises until it looks too long, then stop. (Two proboscis monkeys nose to nose were elephants twice: a big nose that leads to the heart is read as a trunk.)
  - **Hang them from the heart.** The crystal can be the hold: two gibbons each on one long arm were named by both judges on the first drawing. An animal known by its reach should reach for the heart, body and all behind it.
  - **Swing the tail away from the body's line.** A thick ringed tail that carried straight on from the back turned a red panda into a caterpillar; pinched and curled it was a squirrel. Turned outward at the rump, long and hooped, both judges said red panda.
  - **Leave daylight between the animal and its pole.** The first mice hugged the stalk and closed up into one round beetle; moved ten units off it, with arms and legs crossing the gap, one judge said two harvest mice on either side of a stalk.
  - **Give the sting a job.** Judge after judge said the long central rod belonged to no animal. Two woodpeckers clinging to it from either side turn it into a tree trunk, and both judges said so. Animals that climb a trunk, a stalk or a pole, N = 2, bodies along the axis: head at the front, feet and tail on the rod.
  - **When both judges agree on another animal, draw that one.** Avocets drawn twice were called ibises, because a curved bill on a bird lying on its side has no clear up. Drawn as ibises, with the lacy tail that only the sacred ibis has, both judges named the very species.
  - **Let the pose say the name.** Two dinosaurs meeting crown to crown are Pachycephalosaurus before the dome is even clear. And shorten a long tail: the picture is fitted to the longest part, so a long tail makes the head small.
  - **What is missing names it too.** A whale with no back fin, a pinched neck and a round brow is a beluga to both judges at once. Leave the bare place bare.
  - **A small extra at the very end can carry the name.** Two thin feathers a little past the end of the tail are what made both judges say bee-eater and not kingfisher. Keep such a mark clear of everything else, against empty sky.
  - **An animal known by its nose should meet another by the nose.** Saiga failed alone; with the two swollen muzzles touching at the heart both judges named it. The heart sits on the one part that names it.
  - **Take away the part that names somebody else.** A fan at the end of the tail made a feathered raptor a Caudipteryx to one judge; without it, and with a deeper skull, both said Velociraptor. When two judges split, ask which part carried the other name.
  - **A beast is its slope.** High shoulders, a falling back and a stub of a tail made a sabre-toothed cat of a body whose fangs both judges found thin. Alone it had failed three times.
  - **The first drawing can be the best one.** Both judges named the long-necked dinosaurs at once; made steeper, with a shorter tail, to suit the species they had guessed, the same body was an otter and a lizard. When a drawing passes, save it and stop. Two gannets fencing split the judges three times (gull) and were shelved.
  - **The neck is the bird.** A flamingo is a neck longer than the body, a bill bent in the middle, and one leg folded: with those three it was named at once and with certainty, though the wings are a tangle.
  - **Go back to what failed alone.** A snail, a hoofed animal, a flamingo and a long-necked dinosaur had all been dropped as single creatures, because one side view cannot be mirrored round an axis. As a pair, each one is a plain side view: try the dropped list again this way first.
  - **A horn is thin and stands on something blunt.** Drawn as the taper of the snout, a rhino's horn was a pig's nose; a horn a few units wide standing on a square lip was a white rhinoceros to both judges, and they were sure. Feet as one flat line at the end of a straight leg beat a leg with three bends.
  - **The one odd part carries a duck.** Two sails standing out of the back and a crest swept down the nape said mandarin to both judges, with no feet drawn at all. Two elephant seals with a hanging nose were sea lions three times out of four: the nose was at the heart, where every pair pinches in. Put the mark that names the animal away from the heart.
  - **A lizard is its crest and its elbows.** One jagged line from crown to tail, the peaks a little smaller each time, and four legs that go out first and down second, each ending in one long claw.
  - **A hoofed animal works as a pair where it failed alone.** Lay each one across the axis with its legs trailing back: the whole side view shows at once, four legs and all. Two skins between a top line and an under line carry the body; the legs are single limbs with the knee drawn in.
  - **Listen to a wrong answer.** Two penguins were called great crested grebes by both judges, so the body became the grebes, with a beard of weed, and passed. **A webbed crest at the front end is a tail fluke**: the same birds with a double webbed crest were a narwhal. Keep a crest to one small tuft unless it is the whole animal. Dolphins, whose bodies lie across the axis, are the clearest pair so far.
  - **A spiral fills when its turns are separate limbs.** Draw a shell's outer turn and its next turn in as two limbs, the second starting on the end of the first, and web them: a solid whorl. One long spiral is a loose spring. An eye on a stalk is a ring of eight points at the tip; five points make a claw. A snail drawn alone had failed; two of them face to face was named at once.
  - **Give a bird its family's own mark.** Two cranes with thick necks were "a heron" twice; a slim neck, a rounder head and the drooping bustle over the tail made both judges say red-crowned crane. A pair of plump prairie dogs nose to nose was a skunk and a warthog: sitting up is a pose, and a pose needs a head that can be told at once.
  - **A pair meets at the heart.** With N = 2 the heart sits exactly between the two, so draw them touching there: lips, bills. Lay each one ACROSS the axis, its up along the axis, so both are seen side on at once and upright. Both judges named the species from the pose alone. **What failed here:** two grebes standing breast to breast, head end first, read as a pitcher plant, because each body lay along the axis and the heads were a tangle at the heart.
  - **Two of an animal can be one creature.** N = 2 is made for a pair: wind them round the axis (`polar(r, a - TURN * z, -z)`) and put the heart where they cross. A twist needs no second plane, it is solid from every side. **What failed here:** a duck seen from above with ducklings was a queen ant (a waist and a round end is an insect), a snake swallowing an egg was a light bulb, an opossum with young was a tangle.
  - **An open mouth is N = 2 by nature** and whatever sits in it can hold the heart: draw the tenant first, from the heart, and hang the host's jaws on the end of it. Close the seam down the middle with a narrow web, or a mirrored fish reads as two fish. **Riders sit above the plane** (`V(r, up, z)`): flat in it they read as a pattern.
  - **How many of a thing decides what it is.** Four ovals in a fringed ring were a moon jelly; three in a deep bowl are eggs. **A nest is sticks laid along the rim,** at a slant, past each other's ends; sticks pointing outward are thorns. Four open-mouthed chicks were too fine for their size and read as gears: put detail on one animal, not on four. Shelved: a pearl oyster, named by one judge of two in each of three rounds (the other saw a giant clam or a scallop, always with its pearl).
  - **Small scenes read to the species.** A queen with her attendants and a spider in its bell were both named exactly: the second thing in the picture settles which animal the first one is. Companions stand against the animal, never on a stalk, or they become its limbs. **To round a dome** draw it in both planes (P and Q) and join them with rings of `polar(r, a + t * pi / 2)`; it is the first of these bodies that looks solid from ahead.
  - **An egg, a house or a load can be the creature.** A mermaid's purse with the shark inside was named to the species by both judges: the case gives an outline nothing else has, and the small animal inside gives a reason to come closer. Leave the case unskinned so the inside shows, and skin the one inside. Look for more of these small scenes.
  - **A skin joins two limbs from end to end.** To skin only part of a body (a fin's root, an egg bag) give that part a limb of its own laid along the body and skin to that; skinning to the whole body fills the snout and the waist, which are what names the animal. **A row of many like legs is one wave:** give leg i the phase -i/5.5 of a turn and the row reads as rowing in any still.
  - **Horns, spikes and teeth on a rim are one jagged line, not many hairs.** One limb that goes out and back gives a saw edge for the price of one; separate short limbs draw as bristles with forked ends. A horn is two edges from two places on the skull to one tip, with a skin: a single wide ribbon pinches at its root and reads as a loose leaf. **Fish that are the same above and below** (discus, moorish idol) need nothing changed for N = 2.
  - **A star is not a flower.** A filled round middle with thin rays round it and the tail behind is a sunflower to every judge. Broad arms that run into one another at the middle, narrow to a point and curl at the tip are a starfish. **A mark can name the species:** a skull split down the axis is mirrored by nature, so N = 2 draws it whole. **Twenty prisms is the most one creature carries**, sting included; the body check does not say so, blind.py only skips it.
  - **Small and plump reads as well as long and strange.** An antlion and a bobtail squid were both named at first drawing: a round body, one narrow joint, and one pair of parts nothing else has. Put nothing inside a skinned body: an arc there is an organ or a mistake to a judge.
  - **Draw what the animal is doing.** A sea otter's body alone was a beaver to one judge and a lumpsucker to the next; opened up, with a solid shell held on its chest and its feet close behind, two more said sea otter on its back. Skin the thing it holds and leave the chest open, never both.
  - **Claws go in front, with the heart between them.** Give the shell a short neck behind the heart, and there is room ahead for claws within the lead. **Some animals are mirrored by nature:** a clam's two shells and a chiton's plates cost no compromise at all. An even number of ridges makes the two lips interlock. **Leave out a detail that needs explaining:** a true fringe on the chiton read as legs or buds, and its cost was worth four more solid plates.
  - **Rings inside rings share one spoke.** Every ring hangs on the one round it by a strand; start all of them at the angle where the outer one meets its limb, or the strands cross the eye and read as scribble. **What tells a housefly from a robber fly** is a square striped chest, wings held back and a round banded end. **A mark on a wing gets no sway of its own:** a ring or band rides the limb it hangs on, and with a sway as well it slides off the wing in mid beat. Only the film shows it.
  - **A spiral ramp is a winding edge skinned to its own spike.** Wind the edge from the wide end up, put a thin straight limb up the middle, and web the two: a fir tree. A wide ribbon wound the same way is a tangle. **A mouth as big as the animal's is the name of a whale:** two bowed lips with combs between them, open to see through, said bowhead to both judges.
  - **A thick leg is two edges and a skin.** One wide wire twists into tape; two thin ones a set width apart with a web between them stay solid at any angle. Mark the second edge, and every hair, as SKIN, or each element form grows thorns on it too. **End the sting just past the creature's own longest tail** (it must be the last point) and no further, or judges count one tail more.
  - **A ragged edge needs dips as well as points.** Limbs all ending at their tips with webs between them make a smooth sail; put a short limb between every two long ones and the same web becomes a saw. **The near relative is a list of differences:** wide-set eyes, stalked wings and a pin of a body made two judges say damselfly, not dragonfly, and name the species.
  - **A mouth alone does not name an animal.** A sea lamprey with a round toothed cup was named by one judge of two, three rounds running (the other said squid): a flared front with fins at the far end is a squid. Plate lines on a shell are straight; wavy ones read as organs.
  - **Count the wings and legs.** One pair of wings and six bristled legs told two judges robber fly rather than wasp, in spite of the sting. A ghost pipefish was dropped after three tries: a thin body with mirrored fans is always an insect.
  - **A bird is named by its proportions, front to back.** Long neck, dagger bill, long fan and open wings named the anhinga; no marking was needed. Get neck, body and tail lengths right before drawing one feather.
  - **A round body with circles on it is a turtle.** The horned frog became a frog when its horns broke the outline, its thighs grew heavy and its blotches went from eight to four.
  - **Fill the body when loose lines are the point.** The roosterfish's comb only stood out once the body behind it was a solid surface; before that, everything was lines.
  - **Small true details are read.** Both judges named the diving beetle's sex from two round discs on its front feet. A detail that is right for the animal is worth its vertices more than another curve.
  - **A marking must be bigger than the limb that wears it.** Rings narrower than the blue-ringed octopus's arms were read as suckers; rings half as wide again as the arm, laid flat with `normal=` facing out, named it. **The number of chains under one hub is checked on the element forms too**, so a body at two chains passes as neither lunge nor whip: give it three.
  - **Read `twins.py --list` before choosing, not after drawing.** A camel spider and a whip spider were drawn twice because the name search ran in the same step as the drawing; the list of every real animal takes a minute to read. **When both judges name a nearer relative, believe them**: the bluefin tuna had a yellowfin's long sickles, so it became the yellowfin.
  - **A web along the rim alone is a ring; web the middle too.** The softshell turtle was a horseshoe until its inner ring was webbed across, and then both judges were certain. **Keep the odd plan of a small animal exactly**: claws at the front, paddles in the middle, feet only at the very back made a skeleton shrimp certain with a body that is almost nothing.
  - **Bars across a body do two jobs.** Two webbed bars from edge to edge gave the Moorish idol its markings and closed an empty outline at the same time, for four limbs. Markings that are also structure cost nothing extra.
  - **When lightening stops helping, take limbs away.** The fried egg jelly stayed over the budget however coarse its 24 stalks became, and its buttons turned into diamonds. Sixteen stalks with finer steps came in under it and read better. Fewer than three limb chains under one hub means the attack must be a lunge.
  - **Find the nearest relation, then draw the difference.** It was taken for Diplocaulus until its head was cut square and its gills stood clear of its hands. Ask the second guess what it has that yours has not.
  - **One impossible part on an ordinary body.** Draw everything else as the plainest shark there is, gill slits included, and the shears need no explaining: both judges were certain.
  - **Exaggerate the proportion that makes the name.** A shell wider than it is long and a head cut off square: two plain shapes, and nobody said turtle first.
  - **Look for the animal that is already symmetrical.** A fish with the same fin above and below, a horn that forks, a pair of antlers: nothing has to be excused, and these are named the first time.
  - **Give each plane its own animal.** The sail alone is a ray and the arms alone are a frog; seen together they are one dinosaur, and both judges were certain. **Leave a needle a needle:** a fan of single pointed feathers, unwebbed, is a grouse; webbed it is a turkey or a peacock.
  - **A web in front of the face is a funnel.** Fill the fins and leave the face an open outline, and a cone of a snout belongs to the fish instead of shooting out of it.
  - **Take the judges' wrong answer.** When two judges name the same other animal, that animal is already half drawn: the barnacle they called a sea cucumber became one, and was named the first time. **An empty loop is no head.** Close it with a web, in both planes.
  - **Open the box.** Two halves with a gap between them say shell; one webbed oval says sac. And a leg that is a net curls over and carries its bristles on the inside only: bristles both ways are branches, and branches are a sea cucumber.
  - **Give a gape room.** Teeth between two close lines are leaves on a hoop; move the inner lip well back, then draw half as many teeth twice as long.
  - **Cut the teeth into the edge.** Small limbs stood along a rim are leaves to every judge; the same teeth as a zigzag in the rim's own line are a saw, and cost fewer vertices. **Seat a fin on the body.** A fin webbed to a base that runs along the body is a fin; one that only starts there is a loose feather.
  - **A plate has a flat back edge.** The trilobite beetle's armour, drawn with both edges swept back, was six wings to a judge. With each plate squared off, a gap between, and the narrow abdomen webbed as one piece behind, two new judges named it. A swept edge says it flies; a square one says it does not.
  - **Count the parts that make the name.** Twenty-four separate plumes, twelve a side, were read as exactly that by both judges, fully sure. When the animal is named for a number, spend the vertices on the number and take them from the detail on each part.
  - **Half a disc makes a whole one.** A crest that is a half-circle in life becomes the full disc under the half-turn, and that is no loss: both judges named the cock-of-the-rock. **Let a judge correct the species.** The band inside the crest and the curled wing plumes were the Guianan bird's, not the Andean one's it was first labelled as.
  - **A pair that is a pair already is free.** Antlers, oars, claws and wings stand left and right in life, so the half-turn costs them nothing: put them in the first plane and the legs in the second. The giant deer was named by both judges at the first showing, fully sure, and told apart from the moose by the reach of the antlers and the narrow muzzle.
  - **Close the head.** An outline with teeth inside it and nothing between is a lamprey's sucker to every judge, whatever body follows it. Web a head across to its other half, and take the vertices from the teeth. A long even row of one repeated part (the remipede's forked oars) reads at once.
  - **Bring the footprint along.** The pond skater carries the rings its feet press into water, and both judges named it at once, fully sure. If an animal is known by the mark it leaves, draw the mark.
  - **A crest that makes ears becomes part of the head.** The cassowary's casque, drawn as a blade on each side, was a pair of ears to judge after judge. Seated low on the skull and webbed across to its other half it is one helmet; with a long bare neck behind it, both judges said cassowary. Four rounds: keep going while each round's complaint is a new one.
  - **Hairs, not a skin.** The backswimmer's oars were first webbed, and a judge saw a cicada with wings. Nine separate hairs on a bare arm and both judges saw a rowing water bug. A web between two limbs always says wing or fin; use one only when that is what it is.
  - **A tusk has to show which end it grows from.** The babirusa's first tusks touched snout and brow alike, and one judge saw a ram. Thick at the snout, thin to a point, with a gap before the brow and a flat nose disc behind the root, both judges named it, fully sure. A web between two long limbs is paid for along their whole length: give the tail its own limb, and the web covers only the fin.
  - **Two borrowed parts name an animal that one would hide.** Skin wings alone are a bat; paddle-tipped ribbons alone are a bird. Yi has both, and two fresh judges of two named it at once. A crest that stands straight out reads as legs: lay it back along the neck.
  - **Long arms streaming behind are always a squid.** A sea urchin's larva, drawn twice with eight straight arms on ladders, was a swallow, a blanket octopus, a vampire squid and a helmet jelly. Arms that the real animal holds in front of itself cannot be shown here, where nothing may lead the heart by much: choose another animal. Tomopteris, with paddles down a thin body, was named four times of four, fully sure.
  - **A body may bend out of its plane at rest.** Venus's girdle drawn straight was a glider. With a long S-wave put into its points (sideways by a sine of the distance out, which the half-turn symmetry allows), it was a ribbon from every side and the first of these bodies to be shaped in all three directions. **Take off what the real animal does not have:** two short feelers and two threads behind made one judge see a mayfly.
  - **A floating animal may lie across its own path.** The man o' war with its float pointing forward was a jellyfish. Turned crossways, as it really sits, with the crest leading and the threads streaming from the underside, both judges were fully sure.
  - **Let the symmetry draw the animal.** Everything here is mirrored top to bottom, so look for animals that already are: the Hercules beetle's horn above and horn below, the viperfish's fangs up and down. Both were named to the species, by both judges, on the first drawing.
  - **A mirrored crest turns into wings.** Tapejara's tall pointed sail, drawn twice by the symmetry, was a bat's second pair of wings to one judge of two. One smooth round edge, smaller than the wings and well forward of them, and both named the species.
  - **An animal with one impossible part is the easiest of all.** Helicoprion's toothed spiral and Longisquama's row of bent paddles were named exactly, fully sure, by both judges on the first drawing. Look for the fossil that people argued about for a century.
  Every body readers named outright shows its whole icon in a single view; none needed two views put together.

## Into Unity (all five grown creatures are in: Ray, Plume, Lantern, Ammon, Nettle)

Only do this when a person asks. (2026-12-24: eight went in with `--dry`, the write, the two lists and a sync; nothing else was needed.) **`references/RAY.md` is one creature taken the whole way, with what went wrong at
each step: read it first.** A creature goes to Unity only with its own four forms (step 6.5) and
`elements.py --check <name>` passing. It needs NO new code and NO `"unity"` block: three commands.

```bash
python3 Tools/Build/fauna_kit/unity_port.py <name> --dry     # make and check everything in memory; write nothing
python3 Tools/Build/fauna_kit/unity_port.py <name>           # write the assets (and remove ones it no longer makes)
python3 Tools/Build/fauna_kit/unity_port.py <name> --check   # the assets are still what the spec makes
```

Then add its row and one description to `Tools/Build/author_spawn_matrix_roster.py` (copy the Plume's), run it, give
the new configs their slots in the ecology species catalog (append-only: merge `bleeding-edge` first), and run the gates:

```bash
python3 Tools/Build/author_spawn_matrix_roster.py && python3 Tools/Build/author_spawn_matrix_roster.py --check
python3 Tools/Build/author_ecology_species_catalog.py --wait && python3 Tools/Build/author_ecology_species_catalog.py --check   # drops a marker; commit it
python3 Tools/Build/fauna_kit/unity_port.py --self-test
python3 Tools/Build/check_network_prefab_hashes.py
python3 Tools/Build/author_lifeform_heart_collection.py --check
python3 Tools/Build/verify_fauna_heart_seat.py
python3 Tools/Build/colour_trace.py --check
```

**After the port, run `/shapeshifter-sync` again**: once the species has its four configs it joins the table of
species a shapeshifter can be CONVERTED to, and a game fauna that is not a shapeshifter form fails `sync.py --check`.

**What the tool writes**, so you can say it to a person: ONE PREFAB FOR EACH ELEMENT (the Time form keeps the
creature's name; the others are `<Species>Charge`, `<Species>Mass`, `<Species>Space`), each with its own meshes and
material; one data asset; the four element configs, each pointing at its own prefab with the body size from the
spec's `"elements"`. It puts the creature in NO cell (the Spawn Matrix row is how a person looks at it; a cell's own
spawn profile is `/ecology`'s, because it changes the collider budget) and NOT in the network prefab list (no fauna
species is network-synced, and that list is part of the multiplayer protocol).

**What makes it alive in the game, in five lines:**
- **The wave is in the shader.** Every mesh vertex carries its own wave (the numbers the lab plays). Give limbs
  `sway` in the spec (`/spindle` section 3); a limb with no sway is still.
- **It answers its own turning** (stroke, twist, lag, bank). Automatic; `/spindle` section 3.
- **Prisms ride both** on the CPU (`GrownLimbDriver`), because a prism is a collider.
- **Its ridden feel is the spec's `"possession"` block** (step 4), read by the one class `GrownFauna`.
- **Its attack is the spec's `"attack"`.** For `"whip"`, the tool cuts each limb the lab whips along its own path
  and hangs the pieces from joints the game's attack turns; for `"lunge"` the body is whole. You write nothing.

**The Space prefab is authored already thinned, and says so** (`spindleAuthoredEroded`): the game's own Space
thinning would tear a jointed body (`python3 Tools/Build/fauna_kit/erosion.py <Species>` measures it). The tool does
this and checks it.

**Only for a body with flat wings that should whip as wings** (the Ray): a `"unity"` block cuts by planes instead of
along a limb. Copy the Ray's; a form names the part each limb it adds rides (`"unity": {"wires": {"VaneA": [...]}}`).

**Then RUN it, because a file check cannot see behaviour.** Load `/amoebius`, build the engine, spawn each element's
config through the spawner's own calls (`BindSpeciesData`, `Initialize`, `AssignLineage`, `FaunaNetworkSync.ServerSpawn`)
and read back: no error or exception; every prism active; Mass plain prisms shielded; Charge prisms all danger; the
Space root at its scale with its meshes' vertex counts unchanged; `PlayPossessionAttack` finds the limbs the spec
whips. The Ray's first run found a fault in the game itself. Amoebius is not Unity: it does not draw the spindle
shader, so say so.

**Then have it READ by someone told to break it** (only when the port needed new C#, shader or tool code; a
creature made from a spec alone adds none). The checks and the run visit the states you thought of. A reader with only
the diff found four faults they could not: at death, on a second reading of a prefab field, with a rival out of reach,
in a turn faster than the test's (`references/RAY.md` section 5). Ask what breaks when the creature dies, is pooled,
is reparented, turns its hardest, or uses the widest setting. A finding a file can show becomes a check with a planted
defect in `unity_port.py --self-test`; one that needs the running game becomes a hand test in the entry below.

**Last, write the entry in `Docs/UNITY_VERIFICATION_CHECKLIST.md`** (copy the four creatures' entry): what each
element should look like, how it should feel under a rider, and what the engine run showed. Nothing here opens Unity.

| what you see | do |
|---|---|
| `the game has no suction shape '...' yet` | the lab has shapes the game does not (`funnel`, `bore`). Use `ahead`, `ram` or `all`, or tell the person the game needs that shape first |
| `the donor moved` | the creature prefabs are made from `QuadFish.prefab`, and someone changed it. Read what changed (`git log -3 -- Assets/_Prefabs/FloraAndFauna/QuadFish.prefab`) and follow it in `unity_port.py`; never patch the generated prefabs by hand |
| `the spec's attack is 'whip' and the game's attack finds N limb(s)` | fewer than three limbs grow from one limb. Make the attack `"lunge"`, or grow the limbs from one hub |
| `... is in two moving parts` | a `"unity"` block names one limb twice |
| `the prefab's object ... states '<field>' N times` | the tool wrote a field beside the donor's own. Fix the tool to REPLACE the donor's line (`unity_port.prefab`); never delete the line from a prefab by hand |
| the body is still, or pink, in the editor | `"unity": {"sway": "joints"}` in the spec and run the tool again: the body goes back to the shared SpindleMaterial (and, with a plane-cut `"unity"` block, beats at its joints). Tell the person which one is in the build |

**Not available yet for any grown creature:** a Codex page. The lab's light running down a limb is the lab's stand-in
for the game's own lace on the spindle shader; it is not ported and is not meant to be.

**Six drawn solid from the start** (2026-12-27: `gypaetus`, `heteroconger`, `antennarius`, `bipes`, `heterocephalus`, `amphioctopus`; both judges named each one
from the `--in-game` picture, in two drafts at most):
- **One animal from in front, doing the one thing it is known for** (2026-12-27: thirteen drawn, thirteen named by both judges,
  twelve of them on the first picture). Two mirrored halves (N = 2), head at the top with the heart on its brow, body, two
  arms, two feet, a bough or the ground under them. Then exaggerate the ONE odd part and pose it: a slow loris with both arms
  up, a sifaka in mid leap, a marmoset's ear fans, a sun bear's tongue lying across the dark crescent on its chest, a gelada's
  hourglass cut out of its mane, an aye-aye's one long finger down on the wood, a howler's round open mouth. When a judge
  wavers between two species, make that part larger, not the whole drawing finer. Check the pose for a rude gesture: a long
  middle finger points down. A tail hangs straight down or is wrapped along the feet, never to one side (law L6).
  By the end of the day about six in seven were named by both judges. Most of the first failures were lost by the MIRROR (a snow leopard's own
  tail in its mouth became two arms) or by a double (a bloodhound is the basset the game has; a bongo's stripes were a yak's coat).
- **Leave a dark gap round the odd part, and hollow the body to make room for it** (2026-12-27). A bag, a balloon or a bib laid
  over a solid body vanishes: both are one bright sheet. Draw the body's inner edge as a second line 2 to 3 units outside the
  part, web body to that line, and the part stands alone in the dark (siamang's throat bag, hooded seal's balloon, husky's bib).
- **Fur is a jagged edge with a sheet behind it: two `rib`s and a `K.web`, never one closed `shape`** (2026-12-27). `K.fill`
  keeps nine points a side, so every tuft on a closed outline is smoothed away. Draw the outer edge as one rib with teeth 8 to 12
  units deep, the edge round the face as another, and web them (baboon's cloak, mountain goat's trousers, papillon's ears).
- **A patterned coat is separate patches with the dark between them**, each rooted on the one before (African wild dog). A
  hollow ring where the pattern should be reads as a horn or a bone. **Folds are the same idea across**: a stack of thick
  crescents, dark under each (shar pei; with split jowls the same dog was a bulldog to both judges, so the muzzle is one pad).
- **Glasses, masks and moustaches start on the centre line**, so the two halves join over the nose (spectacled bear, Inca tern).
- **A part that is there for truth and not for the picture costs a guess**: a tail drawn on both sides was "arms" to everybody.
  Leave it off when the front view would not show it.
- **A dark animal is drawn by its marks alone** (2026-12-27, the surest recipe so far: Dobermann, Bernese mountain dog, black
  and white cat, both judges sure 4 or 5). The outline is one thin bright band (two `rib`s 3 u apart and a `K.web`), dark ears are
  a rim with nothing in them, and only the light marks are filled: brow spots, blaze, muzzle, bib, boots. Tell the judges that
  dark inside the outline means dark on the animal; that is what a player sees too.
- **Breeds people know read at once from in front**: one part exaggerated (bat ears, folded ears, a ruff, an apple skull, a mop of
  curls over a dark face). When both judges agree on the wrong one, make THAT one if the game lacks it (keeshond for pomeranian,
  condor for king vulture).
- **Teeth, tabs and fringes start on the gum or lip they hang from** (`near(gum, ...)`); rooted in the core, their fill runs to the
  middle and the row becomes one block.
- **Only an eye gets a light** (2026-12-27). A limb named `Lamp...` is a hole with a light in it, so lit nostrils on a chamois
  were "a second small face", and lit spots on a serval were a dozen eyes. A nostril on a wide snout (pig, cow, horse) may keep
  one; a spot or an ear hollow is a rib inside a rib with a web between, nothing lit.
- **A patch hangs from what is nearest to it, never from the core.** A closed shape rooted in the core is filled right back to the
  middle: two eye patches became one bright bar. Root it with `near(brow, ...)` or `near(cheek, ...)`, first and last point.
- **A ragged edge (ears of a spaniel, a mane) is two ribs and a web**, one jagged and one smooth, ending at the same point:
  `K.fill` keeps nine points a side and irons the waves out.
- **A smile is a dark gap** between a white upper lip and a white jaw, both ends turned up. Drawn as a bright line it is a moustache.
- **Rings within rings, small eyes, no beak to speak of: that is how to tell one owl from another.** Two big ringed eyes are
  "an owl". Three thin bands round each small close-set eye, cut off where the two sets meet, are the great grey owl at once.
- **A thing in the animal's place needs a line to hang on.** Eggs, pebbles and berries rooted one by one on the body turn into
  teeth and feathers. Run one thin line through them all (`Clutch`, `Wall`), root each closed ring on it, then fill.
- **An eye is a HOLE with a light in it** (2026-12-27; photographed in Amoebius). A bright eye drawn on a bright, solid head
  cannot be seen in the game: the rounded head swallows the flat ring. The builder now cuts a round hole through the head at
  every limb named `Lamp...` and leaves a small light in it (`Tools/Build/fauna_kit/sockets.py`), so draw the eye as a closed
  ring (`Lamp{k}`, about 1.4 to 3 units in radius, at least 1.9 radii clear of the head's rim) and lie it on the head. An owl or
  a monkey, known by its face, is better with a dark mask and bright ringed eyes: put the ring in a gap of the web instead.
  `"sockets": False` in SPEC turns it off. Judge eyes in a photograph of the game, never in the kit's line drawing.
- **A face from the front is DARK inside a bright ring** (2026-12-27; snow monkeys in a hot spring, named to the species and the
  place by both judges). Solid eyes on a solid head cannot be seen: the first try was a blob. Draw the fur as one closed loop, the
  bare face as a second closed loop inside it (same number of points, both starting on the same side), and web the two into a ring.
  Then put solid eyes and a solid muzzle in the dark. Ears must stand clear of the ring. The place tells the species: water to the
  chest and steam made it a snow monkey, a hole in a mound made it a burrowing owl.
- **Or the other way round: dark eyes are HOLES in a bright face** (seal pup). Web the head's outline to an inner line that goes
  round the OUTSIDE of the eye and down beside the muzzle, fill the bridge of the nose and the whisker pads, and what is left
  open is the eye. Put one small solid light in it, two units wide, high up. Keep the hole a quarter of the face or it is a skull.
- **One animal from in front is the easiest body there is** (snow monkey, orangutan, bushbaby, hamster, seal pup: all named on the
  first picture). It is made of two mirrored halves, so give every line `k` and web half to half across the belly. The heart sits
  on the brow. Nothing may be on one side only: a tail that curls to the left breaks the no-up law, so hang it straight down.
- **A barred tail or cape: web the BARS, not the tail.** Draw pairs of short lines across it and web each pair; the gaps stay dark
  (golden pheasant). A bird's foot needs a toe behind, or the bird is a small dinosaur.
- **An odd part that looks like a limb needs the real limb beside it.** The emperor tamarin's moustache was read as arms until
  it had arms.
- **Two animals and one thing between them** (2026-12-27; robins and one worm, boobies bill to bill, storks on one nest were
  named by both judges on the first draft). With N = 2 the crystal is the thing they share: the middle of the worm, the point
  where the bills meet, the ridge of the tent. The act names the animal, so pick one people already know from a picture.
  It does not rescue a plain outline: eagles with locked talons came back as eagles, then crows, then parrots, and wasps
  on a paper comb came back as honeybees every time.
- **Fill as you draw, in the same loop**: every part is a closed outline, and one `K.fill` list at the end names them all. A solid first draft shows at
  once what the shape says; an open one hides a bad outline behind its lines.
- **A slim body (an eel, an arm, a neck) is one middle line and a list of half widths**: `strip` in `heteroconger`, the arms in `amphioctopus`. Moving the
  middle line keeps the width right.
- **A row of necks out of one base is a hydra.** Tall and short by turns, heads no wider than the neck, and a lip round each hole made them eels.
- **What is carried must be held.** The bone floated behind the vulture and one judge saw a fish; two legs with the feet closed round it, and both were sure.
- **Long front teeth are rabbit ears** until they are short, touch each other and stand in front of a clear lip. Two, not four.
- **When both judges agree on another animal and the game lacks it, make it that one** (2026-12-27: it saved ten drawings of about
  fifty). A fox terrier was a border collie, a muntjac a pronghorn, a cotton-top a golden lion tamarin, a ferret a meerkat, a king
  penguin a Magellanic. Then change the marks that did not fit (a second chest band, throat bands, dark low ears) and judge it again.
- **A solid pale body from in front: web the outer edge to an inner line that runs straight down the middle** (r 0.8, eight points
  or so from the neck to the belly). It is one even sheet, and any dark mark is a dent in that inner line: an eye is a small notch
  reached by a corridor one unit wide, a nose a short wide notch. A corridor wider than two units joins the eyes into a mask.
- **Horned animals are told apart by the horns' curve and one white mark**: a blaze pinched between the eyes (bontebok), a bib
  (waterbuck), two throat bands and a prong (pronghorn), four spikes (chousingha). Horns that spread sideways are cattle. Let them
  rise, and state a `lead` up to a quarter of the body's length for them.
- **Torn patches on a coat fail from in front.** Patches on the middle are a second face; patches on the edge cut the outline up.
- **Traps in the code**: a variable of your own called `tail`, or a limb called `Tail{k}`, takes over the sting's, and the port
  then says "Tail1 is in two moving parts": call it `plume` or `Fan{k}`. Claws, whiskers and tassels are teeth on a web's outer
  line, not shapes of their own.
- **Look the name up in the game before drawing it, not after** (2026-12-27). A Sphynx and a spectacled owl were drawn over specs
  the game already had, because both judges had named them and the change of name skipped the check. Every change of name is a new
  name: `ls specs/<name>.py` and `twins.py` again. A drawing script should refuse a name that has a spec.
- **A duck on the water from in front is an owl on a branch** (2026-12-27: a spectacled eider read as a spectacled owl, a smew as a
  barn owl). Round face, round eyes, one flat line underneath. Draw a duck side on, or pick another bird.
- **A boldly marked bird is easiest IN FLIGHT, from above or below, drawn by its pattern** (2026-12-27: ruddy turnstone, harlequin duck,
  Sabine's gull and swallow-tailed kite, both judges right, up to 5 and 5): `rib` outlines for the dark wing and body, a filled `shape` for each
  white patch, in the places a field guide points at. A dark forked tail stays dark but gets BROAD blades with a thicker rib (2.8). Rows of
  small squares down the back read as a spine (Cape petrel, dropped), and there is no grey: a web is always solid.
- **Do not write such a bird by hand: `python3 Tools/Build/fauna_kit/flyer.py my_bird.py`** (2026-12-27) builds the whole spec, banked and with
  solid wing edges, from one pattern file: the outline, two wing edges, the light patches. `--example` prints a file to start from. Nineteen birds
  came out of this recipe in one afternoon, each named by two fresh judges. What decided it:
  - An OUTLINE nobody else has beats any pattern: pennants on the wings, scissors or ribbons for a tail, a scythe of a wing (all 4 or 5 of 5).
  - A long bill and a ragged crest settled the pied kingfisher after its breast bands had read as a killdeer.
  - A big patch on the lower back is taken for a belly seen from below. Keep a rump small, and lay shoulder stripes in a V along the back.
  - Ducks are the hardest: only a head pattern nobody else has worked (bufflehead). Egyptian goose and king eider were dropped.
  - When both judges agree on ANOTHER bird the game lacks, that is the bird you drew: check the name and make it that one (Abdim's stork, woodchat
    shrike, long-tailed sylph, brown booby and Wilson's petrel all came about so).
- **A dark body still needs an edge you can see.** In Amoebius (2026-12-27) the mockingbird was two wings and a tail: its outline was a hairline. `K.stout([Pad, Side, Fan], limbs, membranes, a, (1.3, 0.9), every=5.0)` draws the outline of head, body and tail as a band and costs few vertices; 33 birds were redone so. `flyer.py` does it by itself. Photograph one of every new kind in the game before drawing twenty.
- **One model file a form (2027-01-02).** `unity_port.py` writes the body and every limb as Meshes of ONE asset, `<Species>Body.asset`: the body is `fileID: 4300000`, the limbs follow in joint order (`mesh_ids`). Unity imports file by file, and a file a limb made 84,000 files of 3,600 forms. Never write a mesh file per limb again; a tool that opens a creature's mesh must read the `fileID`, not only the guid (`dossier._native_mesh`).
- **Find the faint ones with `python3 Tools/Build/fauna_kit/ladder/fading.py`** (2026-12-27): it draws every spec as the game does, ranks them by how much still shows, and lists the bare limbs. Cure: `K.stout_all(["Stilt#_#"], limbs, membranes, N, (1.8, 1.2))` just before SKIN or FORMS. It moves no limb and no prism, and its strips are marked `shell`, so the attack whips the same limbs as before. A strip added by hand with `K.stout` is NOT marked and can change which limbs whip: look for new `...InWhip0` meshes after `unity_port.py`. 59 long-legged species were redone so.
- **A body near the vertex limit takes the light strip:** `K.stout_all([...], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)` (no barbs, long steps). 144 more species were widened so (2026-12-27). An animal seen from in front loses its outline FIRST (penguins, antelopes and bears were markings floating in the dark): widen `Side#`, `Pad#`, `Neck#`, `Mask#` before the legs. The Mass form is the one that goes over the limit; drop the least important family, not the width. Do not widen one half of a leg only, and do not widen what is meant to be dark (a coat pattern): look at before and after side by side.
- **Prove "only wider" with `python3 Tools/Build/fauna_kit/ladder/moved.py`** before you commit: it compares every prism and limb of the changed prefabs with the last commit.
- **Butterflies and moths from above also go through `flyer.py`**: four outlines (`front`, `hem`), `"coarse": 1.6` to 2.3 to stay under the vertex bar, one bold pattern per wing as patches. Named at once: mourning cloak, monarch, blue morpho, cecropia, white-lined sphinx. Not named: white admiral, malachite, bluebottle (thin bars alone say nothing; the outline must be odd as well).
- **A bird drawn from above is a sheet of paper from the side: bank it** with `P = K.aloft(a)` in place of `K.polar` (one wing up, the other
  down; both up in a V breaks L6, the body must not have an up). Its dark wing edges are hairlines in the game: `K.stout([...], a, (0.9, 0.6),
  every=2.6)` makes them solid. At (2.6, 1.2) a judge took them for extra limbs and named three of seven; at 0.9 two judges named all six.
- **A ragged edge survives as a zigzag RIB webbed to a smooth inner rib** (the bald eagle's hackles, the Maine Coon's ruff); as one filled `shape`
  its points are smoothed away, and as separate tufts it falls apart.
- **White marks on a dark face do the whole job for an antelope** (nyala, nilgai, both named at once): a chevron or stacked cheek spots,
  a pale lip, a bib, bands on the legs. Root each mark on the head limb at its outer edge; a mark rooted on the core is pulled to
  the middle line and becomes a rib cage.
