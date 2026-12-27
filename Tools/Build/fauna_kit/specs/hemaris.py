"""The Hemaris: a bee as far as you know.

THE REAL ANIMAL (Hemaris thysbe, the hummingbird clearwing): a hawkmoth that flies by day. Its wings lose their scales on the first flight and are clear as glass from then on, with a dark red edge. It has a fat furry body like a bumblebee's and a fan of a tail, and it hovers.

THE HYPERSEA'S: N = 2, one moth seen from above: two thick feelers, a fat furry body with one dark belt, narrow wings that are open panes in a solid border with a patch at the tip, two tiny back wings, and a broad fan at the end of the tail.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): hover, sip, back off.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 1.4          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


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
    P = K.aloft(a, 9.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.2, -8.0), P(4.6, -12.0), P(7.6, -17.0), P(9.6, -24.0), P(9.6, -34.0), P(8.8, -44.0), P(8.8, -52.0), P(6.0, -58.0), P(3.4, -61.0), P(0.6, -64.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.6, -21.0)), P(20.0, -12.0), P(33.0, -7.0), P(46.0, -7.0), P(56.0, -13.0), P(59.0, -20.0), P(51.0, -26.0), P(40.0, -30.0), P(28.0, -33.0), P(17.0, -34.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.0, -34.0)), P(16.0, -37.0), P(25.0, -41.0), P(28.0, -47.0), P(23.0, -52.0), P(15.0, -50.0), P(8.0, -45.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Rim{k}", front, [P(57.6, -19.6), P(54.6, -13.4), P(47.0, -9.6), P(43.0, -10.4), P(48.6, -15.0), P(51.4, -20.0), P(50.6, -24.0)]))
    limbs.append(shape(f"Furry{k}", core, [P(1.0, -12.0), P(4.6, -13.6), P(8.0, -20.0), P(9.0, -28.0), P(8.4, -36.0), P(1.0, -37.0)]))
    limbs.append(shape(f"Furryb{k}", core, [P(1.0, -46.0), P(8.4, -45.4), P(7.4, -53.0), P(1.0, -55.0)]))
    limbs.append(shape(f"Flare{k}", core, [P(1.0, -58.0), P(5.6, -57.6), P(13.0, -72.0), P(7.0, -75.0), P(1.0, -76.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(2.4, -9.6)), P(8.7, -4.5), P(15.0, -0.6)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -58.0), P(5.6, -58.0), P(13.4, -72.0), P(7.0, -76.0), P(0.6, -77.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Rim{k}", f"Furry{k}", f"Furryb{k}", f"Flare{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "hover, sip, back off.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "at the bee balm.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "warming up, humming.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "one clear pane.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Hemaris",
    "premise": "It has the fur of a bee, the trick of a hummingbird and wings you can read through. It is a moth.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hemaris thysbe (hummingbird clearwing, a hawkmoth)", "kept": ["clear wings in a solid border", "a fat furry body with one dark belt", "a broad fan at the end of the tail"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Hover, sip, back off."},
}
