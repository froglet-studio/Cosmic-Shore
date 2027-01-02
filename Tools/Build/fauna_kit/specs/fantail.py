"""The Fantail: a pigeon that stayed for the applause.

THE REAL ANIMAL (Columba livia domestica, the fantail pigeon): a rock dove has twelve tail feathers. This one has thirty or forty, held up
in a full fan, and puts its chest so far forward and its head so far back that it can lose sight of its own feet. Charles Darwin kept
them, and used them to show how far a breeder can take a wild bird without anyone having noticed a single step.

THE HYPERSEA'S: N = 2, one pigeon from in front: a great round fan of separate white feathers standing up behind, a dark gap, a round
puffed-out chest like a ball, a very small head on top of it with a short beak and two bright eyes, and two short red feet.

PRISMS: 5 round each side of the fan (10) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it walks up and down on its toes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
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

import math as m
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    arc = lambda R, d: P(max(0.5, R * m.sin(m.radians(d))), -34.0 + R * m.cos(m.radians(d)))
    pts = [P(0.4, 2.4), arc(49.0, 2.0)]
    for j in range(10):
        d = 11.2 * j
        if j:
            pts += [arc(48.0, d + 2.2)]
        pts += [arc(49.6, d + 5.6), arc(48.0, d + 9.2), arc(37.0, d + 11.2)]
    fan = rib(f"Side{k}", None, pts, (2.0, 1.7), 3.2, sway=SWING)
    low = rib(f"Rim{k}", None, [P(0.4, -2.4)] + [arc(26.0, 18.0 + 94.0 * j / 6) for j in range(7)], (1.6, 1.3), 2.8, sway=SWING)
    limbs += [fan, low]
    membranes.append(K.web(fan, low, 2, every=1.6))
    head = shape(f"Pad{k}", core, [P(0.4, -12.0), P(4.0, -12.8), P(6.6, -16.4), P(6.6, -21.0), P(4.6, -25.0), P(2.4, -24.4), P(1.8, -21.0), P(0.6, -19.0)], (2.0, 1.6), 1.8, sway=BOB)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 4.0, -17.0, 1.2, a, (1.6, 1.6), step=0.7))
    chest = shape(f"Neck{k}", core, [P(0.5, -28.4), P(8.0, -29.0), P(15.6, -34.0), P(19.0, -43.0), P(18.0, -54.0), P(12.0, -64.0), P(0.5, -69.0)], (2.2, 1.8), 2.6)
    limbs.append(chest)
    foot = shape(f"Fore{k}", core, [P(4.6, -70.0), P(6.8, -69.6), P(7.0, -78.0), P(14.0, -83.0), P(7.6, -83.0), P(6.4, -87.0), P(5.0, -83.0), P(1.4, -84.0), P(4.8, -78.0)], (1.6, 1.3), 1.9)
    limbs.append(foot)
    prisms += K.plates(low, (0.30, 0.44, 0.58, 0.72, 0.86), (0.6, 1.6, 3.2)) + K.plates(foot, (0.32,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Pad{k}", f"Neck{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Pad{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it walks up and down on its toes.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the fan snaps open.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "chest out.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every feather apart.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Fantail",
    "premise": "A white pigeon with far too much tail, walking up and down on its toes. It has seen you looking, and thanks you.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 19.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Columba livia domestica (fantail pigeon)", "kept": ["a full round fan of a tail", "a round puffed-out chest", "a very small head"],
              "changed": ["the heart at the top of its fan", "one pigeon made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.7, "feel": "Short steps, chest first."},
}
