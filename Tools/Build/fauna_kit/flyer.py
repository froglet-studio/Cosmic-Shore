#!/usr/bin/env python3
"""flyer.py: write the spec of ONE BIRD IN FLIGHT, seen from above or below, from its field-guide pattern.

  python3 Tools/Build/fauna_kit/flyer.py --example          print a pattern file to start from (the mockingbird)
  python3 Tools/Build/fauna_kit/flyer.py my_bird.py         write specs/<species>.py from the pattern file
  python3 Tools/Build/fauna_kit/flyer.py my_bird.py --force the same, over a spec that exists

A pattern file sets one dict, BIRD. Every point is (r, z) in units: r out from the centre line, z back from the heart at
the bill (so z is negative). One half is drawn; the other is its mirror (N = 2). The outline is thin line, which is how DARK
reads in the game; a patch is a solid shape, which is how LIGHT reads. So draw only the light marks.

  head     bill, head, neck, flank and tail, one line from the bill to the end of the tail
  front    the leading edge of the wing, from the flank to the tip      hem  the trailing edge, flank to tip
  patches  name -> (parent, points); parent is "head", "front", "hem", or None for a patch on the centre line
           a WING patch must have "front" or "hem": rooted on the centre it is stretched to the middle of the body
           names: Nose Mask Dome Rim Cheek Cheek0 Band Band0 Band1 Band2 (a name with Wing in it breaks law L9)
  tail     the light part of the tail; "dark_tail": True leaves it dark, with an edge
  coarse   1.6 or so for a butterfly: fewer points on every line, so big wings stay under the vertex limit
  fingers  spread wing-tip feathers of a soaring bird, or long thin tail feathers: (parent, root, tip);
           "stout_fingers": True makes them wide enough to see in the game (a tail needs it, wing tips do not)

  feelers  a butterfly's or a moth's: (root, tip, knob), drawn on the head as one thin solid strip. knob is the half width at
           the tip: 1.5 is a butterfly's club, 0.5 a moth's plain thread. A finger here reads as a feathery moth's comb.

What the blind judges taught: a long bill and a crest settle a species that patches alone leave open; a big patch on the
lower back is read as a belly seen from below; broad round wings read as a moth or an owl, so keep them long and narrow;
no neck between head and body turns a songbird into a duck.
Then `python3 Tools/Build/fauna_kit/fauna.py check <species>` and the blind judges, as for any spec (/fauna-maker).
"""
import argparse
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARENTS = (None, "head", "front", "hem")
NEEDED = ("species", "doc", "long", "head", "front", "hem", "patches", "tail", "forms", "premise", "role", "real", "kept", "feel")

EXAMPLE = '''BIRD = {
    "species": "Mimus",
    "doc": """The Mimus: it does impressions, at three in the morning.

THE REAL ANIMAL (Mimus polyglottos, the northern mockingbird): one bird knows two hundred songs and adds more every year.

THE HYPERSEA'S: N = 2, one seen from above, flying: a slim dark bird, a white patch in each round wing, a long dark tail
with a white stripe down each side.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): slow showy beats, so that the white flashes.""",
    "long": 96.0,
    "head": [(0.5, -0.2), (1.4, -4.0), (4.4, -7.0), (6.0, -11.6), (5.6, -17.0), (7.6, -24.0), (8.2, -33.0), (6.4, -43.0),
             (4.6, -49.0), (7.0, -66.0), (8.6, -84.0), (4.4, -88.0), (0.6, -89.0)],
    "front": [(7.0, -22.0), (15.0, -15.0), (25.0, -13.0), (35.0, -17.0), (43.0, -25.0), (48.0, -37.0)],
    "hem": [(8.0, -35.0), (16.0, -41.0), (26.0, -44.0), (37.0, -43.4), (47.0, -38.6)],
    "patches": {
        "Dome": ("front", [(28.0, -14.0), (34.0, -16.4), (37.0, -22.0), (37.0, -29.0), (34.0, -34.0), (29.6, -34.0), (28.0, -24.0)]),
    },
    "tail": [(5.0, -52.0), (6.4, -52.0), (7.8, -66.0), (9.0, -82.0), (6.2, -84.0), (5.4, -68.0)],
    "forms": ("slow showy beats, a flash on each.", "at the cat, from behind.", "rounder, singing at the moon.", "wings up, to show the white."),
    "premise": "A slim grey bird with a white flash in each wing. It can do a frog, a gate and a car alarm. It is about to do all three.",
    "role": "omnivore",
    "real": "Mimus polyglottos (northern mockingbird)",
    "kept": ["a big white patch in each round wing", "a long dark tail with white sides"],
    "feel": "Flash. Flash. Swoop.",
    # optional: "dark_tail": True, "fingers": [("front", (55.0, -20.6), (69.0, -22.0))], "top_speed": 78.0, "turn_rate": 13.0,
    #           "speed_ease": 0.3, "body": 9.0 (the half width that does not bank), "plates": (0.30, 0.44, 0.58, 0.72, 0.86)
}
'''

SPEC = '''"""{doc}
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, {long}
COARSE = {coarse}          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
BOB = {{"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}}
SWING = {{"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step * COARSE, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


def shape(name, parent, points, girth=(1.4, 1.1), step=1.7):
    """One closed outline, rooted on its parent where its first point falls. K.fill makes it solid afterwards."""
    root = near(parent, points[0])
    return rib(name, parent["name"], [root] + points[1:] + [root], girth, step)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.aloft(a, {body})          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{{k}}", core["name"], [{head}], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{{k}}", f"Pad{{k}}", [near(head, P{front0}), {front}], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{{k}}", f"Pad{{k}}", [near(head, P{hem0}), {hem}], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
{marks}    rear = shape(f"Hind{{k}}", core, [{tail}], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, {plates}, (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([{stout}], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in ({solid},):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{{k}}", "Hind{{k}}"]
FORMS = {{
    "Time": K.form(limbs, N, {f0}, grow=[("stream", "Side{{k}}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, {f1}, grow=[("blade", "Side{{k}}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{{k}}"], bare=SKIN),
    "Mass": K.form(limbs, N, {f2}, grow=[("prop", "Side{{k}}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, {f3}, grow=[("thread", "Side{{k}}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}}


SPEC = {{
    "species": {species},
    "premise": {premise},
    "role": {role},
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": {sway_hz},
    "steering_up": "carried",
    "mouth": "front",
    "clade": {{"real": {real}, "kept": {kept},
              "changed": {changed}, "vessel": "Squirrel"}},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {{"top_speed": {top_speed}, "mouth_reach": 20.0, "attack": "whip", "turn_rate": {turn_rate}, "speed_ease": {speed_ease}, "feel": {feel}}},
}}
'''


def quoted(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def points(line):
    return ", ".join(f"P({float(r)}, {float(z)})" for r, z in line)


def problems(bird):
    """What would make a bad body, said before it is built."""
    out = [f"BIRD has no {k!r}" for k in NEEDED if k not in bird]
    if out:
        return out
    for name, (parent, line) in bird["patches"].items():
        if parent not in PARENTS:
            out.append(f"patch {name}: parent {parent!r} is not one of {PARENTS}")
        if parent is None and min(r for r, _ in line) > 5.0:
            out.append(f"patch {name}: it does not touch the centre line, so root it on \"head\", \"front\" or \"hem\"")
        if "Wing" in name:
            out.append(f"patch {name}: a limb named Wing breaks law L9")
    for key in ("head", "front", "hem", "tail"):
        if any(z > 0 for _, z in bird[key]):
            out.append(f"{key}: a point ahead of the heart (z must be negative)")
    if len(bird["forms"]) != 4:
        out.append("forms: one line each for Time, Charge, Mass and Space")
    return out


def feeler(root, tip, knob, thin=0.5):
    """The outline of one feeler: thin all the way, `knob` wide at the end."""
    long = ((tip[0] - root[0]) ** 2 + (tip[1] - root[1]) ** 2) ** 0.5
    along = ((tip[0] - root[0]) / long, (tip[1] - root[1]) / long)

    def at(v, side):
        return (round(root[0] + along[0] * long * v - along[1] * side, 2), round(root[1] + along[1] * long * v + along[0] * side, 2))
    return [root, at(0.76, thin), at(0.9, knob), at(1.0, 0.0), at(0.9, -knob), at(0.76, -thin)]


def write(bird):
    marks = ""
    for j, (root, tip, knob) in enumerate(bird.get("feelers", ())):
        marks += f'    limbs.append(shape(f"Probe{j}{{k}}", head, [{points(feeler(root, tip, knob))}], (0.7, 0.5), 2.4))\n'
    for name, (parent, line) in bird["patches"].items():
        marks += f'    limbs.append(shape(f"{name}{{k}}", {parent or "core"}, [{points(line)}]))\n'
    for j, (parent, root, tip) in enumerate(bird.get("fingers", ())):
        middle = ((root[0] + tip[0]) / 2, (root[1] + tip[1]) / 2 + 0.6)
        marks += f'    limbs.append(rib(f"Claw{j}{{k}}", {parent}["name"], [near({parent}, P{tuple(root)}), P{middle}, P{tuple(tip)}], (2.0, 1.2), 1.8))\n'
    solid = [f'f"{n}{{k}}"' for n in list(bird["patches"]) + [f"Probe{j}" for j in range(len(bird.get("feelers", ())))]] + ([] if bird.get("dark_tail") else ['f"Hind{k}"'])
    f = [quoted(x) for x in bird["forms"]]
    stout = ['f"Pad{k}"', 'f"Side{k}"', 'f"Fan{k}"'] + [f'f"Claw{j}{{k}}"' for j in range(len(bird.get("fingers", ()))) if bird.get("stout_fingers")] + (['f"Hind{k}"'] if bird.get("dark_tail") else [])
    return SPEC.format(
        doc=bird["doc"].strip(), long=float(bird["long"]), body=float(bird.get("body", 9.0)), head=points(bird["head"]),
        front0=tuple(bird["front"][0]), front=points(bird["front"][1:]), hem0=tuple(bird["hem"][0]), hem=points(bird["hem"][1:]),
        marks=marks, stout=", ".join(stout), tail=points(bird["tail"]), plates=tuple(bird.get("plates", (0.30, 0.44, 0.58, 0.72, 0.86))), solid=", ".join(solid),
        f0=f[0], f1=f[1], f2=f[2], f3=f[3], species=quoted(bird["species"]), premise=quoted(bird["premise"]), role=quoted(bird["role"]),
        real=quoted(bird["real"]), kept="[" + ", ".join(quoted(x) for x in bird["kept"]) + "]", feel=quoted(bird["feel"]),
        sway_hz=bird.get("sway_hz", 0.7), top_speed=bird.get("top_speed", 80.0), turn_rate=bird.get("turn_rate", 12.0),
        speed_ease=bird.get("speed_ease", 0.35), coarse=float(bird.get("coarse", 1.0)),
        changed="[" + ", ".join(quoted(x) for x in bird.get("changed", ("the heart at its bill", "one bird made of two mirrored halves"))) + "]")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pattern", nargs="?", help="a file that sets BIRD")
    ap.add_argument("--example", action="store_true", help="print a pattern file to start from")
    ap.add_argument("--force", action="store_true", help="write over a spec that exists")
    ap.add_argument("--out", help="write here instead of specs/<species>.py")
    args = ap.parse_args()
    if args.example:
        print(EXAMPLE, end="")
        return 0
    if not args.pattern:
        ap.error("give a pattern file, or --example")
    bird = runpy.run_path(args.pattern).get("BIRD")
    if not isinstance(bird, dict):
        print(f"FAIL {args.pattern} sets no BIRD dict (see --example)")
        return 1
    bad = problems(bird)
    for line in bad:
        print("FAIL", line)
    if bad:
        return 1
    out = args.out or os.path.join(HERE, "specs", bird["species"].lower() + ".py")
    if os.path.exists(out) and not args.force:
        print(f"FAIL {out} exists; is it another animal? --force writes over it")
        return 1
    with open(out, "w", encoding="utf-8") as f:
        f.write(write(bird))
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
