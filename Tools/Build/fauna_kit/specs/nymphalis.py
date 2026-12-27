"""The Nymphalis: a dark coat with a cream hem.

THE REAL ANIMAL (Nymphalis antiopa, the mourning cloak, or Camberwell beauty): it sleeps through the winter as a butterfly, under bark, with something like antifreeze in its blood, and flies over the last snow in March. Maroon almost to black, with a torn cream edge as if its petticoat showed.

THE HYPERSEA'S: N = 2, one butterfly seen from above: two knobbed feelers, a slim furred body, four wide dark wings with ragged corners, one broad pale border round all of them, and two pale marks on the front edge.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): flap, sail, sail, bark.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 1.6          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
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
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(4.6, -23.0)), P(15.0, -13.0), P(28.0, -7.0), P(42.0, -5.0), P(51.0, -7.0), P(55.0, -11.0), P(50.0, -21.0), P(49.0, -31.0), P(44.0, -43.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(4.0, -38.0)), P(9.0, -56.0), P(17.0, -73.0), P(24.0, -80.0), P(29.0, -77.0), P(32.0, -86.0), P(38.0, -76.0), P(45.0, -62.0), P(46.0, -52.0), P(43.4, -45.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Dome{k}", front, [P(54.6, -11.6), P(50.6, -21.0), P(49.2, -31.0), P(44.4, -42.6), P(38.4, -41.0), P(43.0, -30.0), P(44.0, -20.0), P(47.0, -10.6)]))
    limbs.append(shape(f"Rim{k}", hem, [P(43.6, -46.6), P(45.6, -53.0), P(44.4, -62.0), P(37.6, -75.6), P(32.0, -84.0), P(28.0, -75.6), P(23.0, -78.0), P(22.0, -72.0), P(29.0, -69.0), P(35.0, -65.0), P(38.6, -57.0), P(38.0, -47.6)]))
    limbs.append(shape(f"Dot{k}", front, [P(33.0, -6.4), P(38.0, -5.6), P(38.0, -10.6), P(33.6, -11.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(1.6, -11.0)), P(7.3, -5.7), P(13.0, -1.6)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Dome{k}", f"Rim{k}", f"Dot{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "flap, sail, sail.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "my sunny gap in the wood.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "asleep under the bark.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole cream hem.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Nymphalis",
    "premise": "A dark coat with a cream hem. It sleeps under bark all winter and flies over the last snow.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Nymphalis antiopa (mourning cloak, Camberwell beauty)", "kept": ["four dark wings with one broad pale border", "ragged wing corners", "two knobbed feelers"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Flap, sail, sail, land."},
}
