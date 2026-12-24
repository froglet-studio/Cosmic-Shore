# Brief: the look pass (make a creature that passes every bar look like a star)

Bars prove a body is lawful. They do not make it good. The eight Kaiju passed every one in December 2026 and still
had heads too small to see and belly plates that read as legs. This is the pass that fixed them (PRs #2993, #2998).
It works on a colony or a one-crystal body. It changes PROPORTIONS and layout, never the rules.

**Must not change:** member ids, the wither `ORDER`, `RECIPE`, `EXPRESSES`, crystal ranges, prism counts, law files.
`colony.py check` still passes.

## 1. Critique before you touch anything
Look at the sheet at the top count, the bottom count and one above `hurt_to`, and at `sheet ... t` (moving). For a
batch, use reviewers who did not make the body. Write exactly THREE fixes a creature, the biggest first, each naming
the part, what a stranger takes it for, and the change ("belly scutes read as legs: shrink to a third and tuck in").

| ask | what it kept finding | what fixed it |
|---|---|---|
| Is the head the first thing I see? | heads, crowns and beaks undersized on nearly every Kaiju | bigger head, and give it its own noun (mane, antlers, gills, beak) |
| Does anything read as legs that is not? | flank and belly plates in rows | shrink them, sweep them back, or turn them into one armour edge |
| Is there ONE signature, exaggerated? | several equal nouns: three hills, three claw beads, two bulbs | one leads and the rest step down: one summit over three, one bold palm, one teardrop bulb |
| Do long limbs stay apart in all three views? | arms, tentacles and tail streamers crossing and drooping | put each on its own fixed ray from the hub, or one clean spiral |
| Do big shapes overlap? | crest eyes stacked into one blob | fan them round the travel axis so each stands clear |
| Does the line taper and sweep? | blunt ends, crests standing straight up | taper the tail, sweep crests back into sails |
| Where does the detail sit? | lace everywhere, weight nowhere | put weight at the tips and the rim that draw the outline, take it off the middle |

Garrett's bar: "celestial, alien and fun ... exaggerated in just the right places", never sloppy; and of an earlier
round, "they still look fisher price when i want planet earth". A creature may become its own thing: "as long as they
have a name and look awesome".

## 2. Redesign
One creature a maker. Change layout and scale first, a new member part only when a shape cannot be had otherwise (a new
part shifts the library's form numbers: `/shapeshifter-sync` rebuilds everything that stores one).

## 3. It must win a blind A/B
```bash
python3 Tools/Build/fauna_kit/ladder/ab.py make <key> ...          # HEAD is "before", your uncommitted files "after"
# two fresh judges, each given ONLY /tmp/ladder/ab/judge_<k>/ and the brief below
python3 Tools/Build/fauna_kit/ladder/ab.py score
```
The judge's whole brief: "In this folder are pairs of pictures, `<id>_1.png` and `<id>_2.png`: one glowing-wire
creature drawn two ways, from the side, from above and from ahead. For each pair say which one you would rather meet
in a game: the clearer, bolder, better made animal. 0 if you see no difference; do not be kind. Open nothing else.
Write `answers.json` here: {"<id>": {"pick": 1, "strength": "slight" or "clear", "why": "a few words"}}."

**Kept only when every judge picks it.** Otherwise restore the file (`git checkout -- <file>`), write down what the
judges said, and try once more with a DIFFERENT idea: the first scorpion and phoenix lost, more of the same would have
lost again, and a new plan for each (open pincers with one palm; a crown and a flat fan) won.
If the animal is new, also run the naming test (`/fauna-ladder` section 7).

## 4. What wire cannot do
A long body of ringed or plated segments reads as an arthropod whatever you call it: the Giant Axolotl was missed by
every judge ("shrimp", "centipede", "trilobite"). For a soft animal use one closed skin and few members, or
choose an animal whose real build is segments. After two lost tries, report it and stop.

## 5. After a win
`/shapeshifter-sync` (it refits the changed parts and rebuilds the mimic field, or the crowd keeps forming the OLD
shape). Save the before and after pictures for the hand-back, and say how much better you think it could still get and
what that would take.
