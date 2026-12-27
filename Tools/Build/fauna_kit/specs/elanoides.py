"""The Elanoides: a pair of scissors that learned to fly.

THE REAL ANIMAL (Elanoides forficatus, the swallow-tailed kite): it hardly ever beats its wings. It steers with the tail, twisting it almost upright, plucks wasps' nests and tree frogs out of the leaves, and eats and drinks without
landing. Before it goes south, hundreds sleep in one tree in Florida.

THE HYPERSEA'S: N = 2, one seen from below: a solid white head and body, long narrow wings solid white in front with a broad dark band all along the trailing edge and the tips, and an enormous dark tail
forked like open scissors.

PRISMS: 5 along each wing (10) + 1 on each blade of the tail (2) + 1 sting = 13.
MOTION (science): it does nothing, beautifully, and the tail turns.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.aloft(a)
    head = shape(f"Pad{k}", core, [P(0.5, -0.4), P(3.4, -1.6), P(5.0, -6.0), P(5.0, -11.0), P(7.6, -17.0), P(8.6, -26.0), P(7.6, -36.0), P(4.6, -45.0), P(0.6, -50.0), P(0.6, -36.0), P(0.6, -20.0), P(0.6, -8.0)], (1.9, 1.6), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(6.6, -14.4)), P(16.0, -11.0), P(27.0, -12.0), P(38.0, -18.0), P(48.0, -28.0)], (1.9, 1.6), 2.0)
    mid = rib(f"Rim{k}", f"Pad{k}", [near(head, P(8.4, -24.0)), P(17.0, -20.4), P(27.0, -20.4), P(37.0, -23.6), P(47.0, -30.0)], (1.4, 1.1), 2.0)
    limbs += [front, mid]
    membranes.append(K.web(front, mid, 2, every=1.6))
    tip = rib(f"Fore{k}", f"Side{k}", [near(front, P(47.4, -27.4)), P(55.0, -39.0), P(60.0, -53.0), P(51.0, -43.0), P(42.0, -36.0)], (1.7, 1.2), 2.1)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.4, -29.4)), P(18.0, -29.6), P(28.0, -30.4), P(36.0, -32.6), P(43.0, -36.8)], (1.6, 1.3), 2.1)
    limbs += [tip, hem]
    fork = rib(f"Hind{k}", f"Pad{k}", [near(head, P(4.4, -45.0)), P(10.0, -51.0), P(17.0, -61.0), P(23.0, -73.0), P(27.0, -87.0)], (2.8, 2.2), 1.9)
    limbs.append(fork)
    limbs.append(rib(f"Claw{k}", f"Hind{k}", [near(fork, P(26.8, -86.0)), P(18.0, -77.0), P(10.0, -69.0), P(4.6, -64.0), P(0.8, -61.6)], (2.8, 2.2), 1.9))
    K.stout([f"Fore{k}", f"Fan{k}", f"Hind{k}", f"Claw{k}"], limbs, membranes, a, (0.9, 0.6), every=2.6)
    prisms += K.plates(front, (0.30, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(fork, (0.5,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Pad{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Fore{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it does nothing, beautifully, and the tail turns.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a wasp's nest, plucked.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder on the wind.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "scissors open.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Elanoides",
    "premise": "A white bird of prey with black edges and a tail like open scissors. It has been up there an hour and has not flapped. It is not going to.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Elanoides forficatus (swallow-tailed kite)", "kept": ["a deeply forked dark tail", "white wings with a broad dark trailing edge", "a white head and body"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 88.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.6, "feel": "Nothing. Nothing. Tilt."},
}
