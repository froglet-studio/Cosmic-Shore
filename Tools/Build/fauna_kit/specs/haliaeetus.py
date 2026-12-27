"""The Haliaeetus: the scream belongs to somebody else.

THE REAL ANIMAL (Haliaeetus leucocephalus, the bald eagle): not bald. The name is from an old word for white. Its real voice is a high thin giggle, so films play a red-tailed hawk over it. It steals more fish than it catches. A pair
adds to the same nest every year, and one nest in Florida weighed nearly three tonnes.

THE HYPERSEA'S: N = 2, one from in front, perched: a solid white head with a heavy scowling brow over each pale eye, a great deep hooked beak, ragged white hackles that end in points on a dark breast, dark
wings folded at the sides, feathered legs, bright talons on a branch, and a white tail.

PRISMS: 5 along each wing (10) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it turns its head to look at you with the other eye.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 98.0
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.4), P(6.0, 0.4), P(11.6, -2.6), P(14.6, -9.0), P(15.0, -17.0), P(17.6, -25.0), P(21.0, -32.0), P(16.6, -31.0), P(17.0, -38.0), P(11.6, -35.0), P(9.6, -42.0), P(5.6, -37.0), P(0.6, -44.0)], (1.9, 1.6), 1.7, sway=BOB)
    inner = rib(f"Mask{k}", core["name"], [P(0.5, -1.0), P(0.8, -4.0), P(0.9, -7.0), P(4.0, -8.6), P(6.4, -12.0), P(6.6, -17.0), P(4.6, -22.0), P(0.9, -26.6), P(0.8, -31.0), P(0.8, -36.0), P(0.5, -43.0)], (1.3, 1.1), 1.7, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=1.3))
    limbs.append(ring(f"Lamp{k}", head, 8.6, -7.6, 1.5, a, (1.8, 1.8), step=0.6))
    limbs.append(shape(f"Brow{k}", head, [near(head, P(14.2, -5.6)), P(9.4, -4.4), P(4.6, -7.8), P(4.4, -9.4), P(9.0, -7.4), near(head, P(14.6, -8.0))], (1.8, 1.5), 1.2, sway=BOB))
    beak = shape(f"Nose{k}", core, [P(0.5, -9.0), P(3.0, -10.4), P(4.4, -14.0), P(3.8, -18.0), P(1.8, -21.0), P(1.2, -23.6), P(0.5, -25.0)], (1.8, 1.5), 1.4, sway=BOB)
    limbs.append(beak)
    wing = shape(f"Side{k}", head, [near(head, P(18.6, -28.0)), P(26.0, -32.0), P(30.6, -42.0), P(30.6, -56.0), P(26.0, -70.0), P(18.0, -84.0), P(22.4, -70.0), P(26.4, -56.0), P(26.6, -44.0), P(21.0, -35.4)], (2.0, 1.7), 2.2)
    limbs.append(wing)
    breast = rib(f"Dome{k}", f"Side{k}", [near(wing, P(23.0, -67.0)), P(15.0, -70.0), P(8.0, -72.6), P(0.8, -73.6)], (1.8, 1.5), 2.2)
    limbs.append(breast)
    leg = rib(f"Fore{k}", f"Dome{k}", [near(breast, P(12.0, -71.4)), P(13.0, -76.0), P(10.6, -80.0)], (2.0, 1.7), 1.8)
    limbs.append(leg)
    for j, (u, v) in enumerate(((4.0, -88.0), (9.6, -90.0), (15.4, -88.0))):
        c = (8.6, 10.4, 12.0)[j]
        limbs.append(shape(f"Claw{j}{k}", leg, [near(leg, P(10.8, -79.6)), P((c + u) / 2 - 1.8, -82.0), P(u, v), P((c + u) / 2 + 1.8, -82.0)], (1.5, 1.2), 1.4))
    limbs.append(shape(f"Rim{k}", core, [P(0.6, -83.6), P(18.0, -83.4), P(36.0, -81.0), P(36.6, -83.0), P(18.0, -86.4), P(0.6, -87.0)], (1.6, 1.3), 2.0))
    limbs.append(shape(f"Cheek{k}", core, [P(0.6, -90.0), P(4.0, -91.0), P(7.0, -100.0), P(5.0, -103.0), P(0.6, -104.0)], (1.6, 1.3), 1.7))
    prisms += K.plates(wing, (0.12, 0.19, 0.26, 0.33, 0.40), (0.6, 1.6, 3.0)) + K.plates(leg, (0.5,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in [f"Nose{k}", f"Brow{k}", f"Side{k}", f"Rim{k}", f"Cheek{k}"] + [f"Claw{j}{k}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it turns its head to look at you with the other eye.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "somebody else's fish.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "another branch on the nest.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the brow comes down.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Haliaeetus",
    "premise": "A large dark eagle with a white head, a very deep beak and a scowl. It looks as if it would scream. It giggles. Do not mention it.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Haliaeetus leucocephalus (bald eagle)", "kept": ["a solid white head with ragged points at the neck", "a heavy brow over each eye", "a great deep hooked beak"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 70.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.45, "feel": "Scowl. Turn. Scowl."},
}
