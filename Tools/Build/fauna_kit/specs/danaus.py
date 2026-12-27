"""The Danaus: four generations to cross a continent.

THE REAL ANIMAL (Danaus plexippus, the monarch): it weighs half a gram and flies from Canada to one mountain in Mexico that neither it nor its parents have ever seen. It tastes foul, from the milkweed it was raised on, and wears the colours that say so: orange panes in black leading, and white dots in the border.

THE HYPERSEA'S: N = 2, one butterfly seen from above: two knobbed feelers, a slim dark body, and four long wings like stained glass, bright panes with dark veins between them and a wide dark border with a row of bright dots.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): flap, flap, sail. South.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 1.8          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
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
    P = K.aloft(a, 5.6)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(0.8, -9.0), P(2.8, -13.0), P(3.4, -17.0), P(3.0, -20.0), P(5.0, -25.0), P(5.0, -33.0), P(3.4, -39.0), P(3.8, -48.0), P(2.6, -60.0), P(0.6, -65.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(4.6, -23.0)), P(15.0, -13.0), P(29.0, -6.0), P(44.0, -3.6), P(55.0, -6.0), P(58.0, -12.0), P(52.0, -24.0), P(46.0, -34.0), P(41.0, -44.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(4.0, -38.0)), P(8.0, -56.0), P(15.0, -72.0), P(24.0, -78.0), P(33.0, -76.0), P(41.0, -66.0), P(44.0, -56.0), P(41.4, -45.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Dome{k}", front, [P(12.6, -17.0), P(24.0, -11.4), P(34.0, -10.0), P(33.0, -17.0), P(22.0, -22.0), P(11.0, -25.0)]))
    limbs.append(shape(f"Band{k}", head, [P(4.8, -28.4), P(14.0, -27.4), P(25.0, -24.0), P(35.0, -19.6), P(41.0, -20.0), P(37.0, -28.0), P(28.0, -32.0), P(15.0, -34.4), P(5.0, -34.0)]))
    limbs.append(shape(f"Rima{k}", head, [P(4.0, -39.0), P(14.0, -38.0), P(26.0, -37.0), P(35.0, -40.0), P(33.6, -47.0), P(22.0, -47.0), P(12.0, -46.0)]))
    limbs.append(shape(f"Rimb{k}", hem, [P(6.6, -50.0), P(18.0, -51.0), P(33.0, -51.0), P(34.0, -58.0), P(27.0, -66.0), P(18.0, -67.0), P(11.0, -62.0)]))
    limbs.append(shape(f"Dot{k}", front, [P(49.0, -4.8), P(52.6, -6.0), P(50.0, -10.6), P(46.0, -9.4)]))
    limbs.append(shape(f"Spot{k}", front, [P(51.0, -24.4), P(47.6, -30.0), P(44.0, -27.6), P(47.0, -22.0)]))
    limbs.append(shape(f"Fleck{k}", hem, [P(43.6, -54.0), P(42.4, -61.0), P(38.4, -60.0), P(39.4, -54.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(1.6, -11.0)), P(7.3, -5.7), P(13.0, -1.6)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Dome{k}", f"Band{k}", f"Rima{k}", f"Rimb{k}", f"Dot{k}", f"Spot{k}", f"Fleck{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "flap, flap, sail.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "taste me and see.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a million on one tree.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every pane lit.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Danaus",
    "premise": "Half a gram of stained glass, flying to a mountain it has never seen. Do not eat it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Danaus plexippus (monarch)", "kept": ["bright panes with dark veins between them", "a dark border with bright dots", "long front wings"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Flap, flap, sail. South."},
}
