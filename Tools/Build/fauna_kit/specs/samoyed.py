"""The Samoyed: it is always smiling, and there is a reason.

THE REAL ANIMAL (Canis familiaris, the Samoyed): kept by the Nenets of the Siberian Arctic to herd reindeer and pull sleds, and let
into the tent at night, where the whole family slept against it for the warmth. The corners of its mouth turn up. That is the famous
smile, and it is there so that it will not dribble, because a wet chin at fifty below grows icicles.

THE HYPERSEA'S: N = 2, one dog from in front: a white cloud of a ruff all round the head, two small thick ears, dark almond eyes
in a white face, a black nose, a black smile that turns up at both ends with a tongue in it, a deep white chest and white feet.

PRISMS: 1 on each ear (2) + 3 down each side of the ruff (6) + 2 on each side of the chest (4) + 1 sting = 13.
MOTION (science): it is pleased to see you.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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
    head = shape(f"Pad{k}", core, [P(0.5, 1.8), P(9.0, 1.4), P(16.0, -2.0), P(20.0, -9.0), P(20.6, -17.0), P(15.6, -20.0), P(12.0, -17.0), P(6.0, -16.4), P(3.0, -17.4), P(0.5, -17.0)], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(head)
    ear = shape(f"Horn{k}", head, [near(head, P(9.6, 1.2)), P(12.0, 8.4), P(17.0, 12.4), P(21.0, 7.0), P(21.0, -2.0), near(head, P(18.0, -5.0))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", head, 9.4, -9.4, 2.0, a, (2.1, 2.1), step=1.0))
    nose = shape(f"Nose{k}", core, [P(0.4, -19.4), P(4.4, -19.8), P(4.0, -22.8), P(0.4, -25.0)], (2.8, 2.2), 1.6, sway=BOB)
    limbs.append(nose)
    lip = shape(f"Lip{k}", core, [P(0.4, -26.8), P(5.4, -25.6), P(6.6, -20.6), P(12.0, -19.0), P(18.6, -21.0), P(14.4, -27.0), P(7.6, -30.6), P(0.4, -31.6)], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(lip)
    jaw = shape(f"Chin{k}", core, [P(0.4, -34.6), P(8.0, -33.4), P(15.0, -29.8), P(20.0, -24.0), P(19.6, -31.0), P(14.0, -38.0), P(7.6, -43.4), P(0.4, -45.0)], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(jaw)
    tongue = shape(f"Tongue{k}", core, [P(0.4, -34.4), P(4.4, -34.2), P(5.0, -39.0), P(3.2, -41.6), P(0.4, -42.4)], (2.0, 1.6), 1.8, sway=BOB)
    limbs.append(tongue)
    n = 11
    out = rib(f"Ruff{k}", f"Pad{k}", [near(head, P(20.0, -9.0))] + [P((35.0 if j % 2 else 29.5) * m.sin(m.radians(72 + 9.6 * j)), -20.0 + (33.0 if j % 2 else 28.0) * m.cos(m.radians(72 + 9.6 * j))) for j in range(n)] + [P(0.5, -52.0)], (2.0, 1.6), 2.6, sway=BOB)
    inn = rib(f"RuffIn{k}", f"Pad{k}", [near(head, P(20.6, -16.0)), P(22.0, -22.0), P(20.6, -29.0), P(16.0, -35.6), P(11.0, -41.0), P(7.6, -47.0), P(0.5, -48.0)], (1.6, 1.3), 2.6, sway=BOB)
    limbs += [out, inn]
    membranes.append(K.web(out, inn, 2, every=2.4))
    chest = shape(f"Side{k}", core, [P(0.5, -56.6), P(9.0, -56.0), P(17.0, -52.0), P(26.0, -48.6), P(31.0, -56.0), P(29.0, -62.0), P(32.0, -69.0), P(28.0, -74.0), P(26.0, -80.0), P(14.0, -79.0), P(0.5, -81.0)], (2.0, 1.6), 2.8)
    limbs.append(chest)
    leg = shape(f"Fore{k}", chest, [near(chest, P(23.0, -79.6)), P(22.6, -88.0), P(25.6, -94.0), P(20.0, -96.4), P(9.6, -96.4), P(8.0, -92.0), P(10.0, -87.0), near(chest, P(9.0, -79.6))], (2.0, 1.6), 2.6)
    limbs.append(leg)
    prisms += K.plates(ear, (0.70,), (0.6, 1.8, 3.4)) + K.plates(out, (0.24, 0.42, 0.60), (0.6, 1.8, 3.6)) + K.plates(chest, (0.40, 0.52), (0.6, 1.8, 3.6))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Nose{k}", f"Lip{k}", f"Chin{k}", f"Tongue{k}", f"Side{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Lip{k}", "Chin{k}", "Tongue{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it is pleased to see you.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a bark.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two coats of wool.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "more ruff.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Samoyed",
    "premise": "A white dog that smiles all the time. It is very warm to lean on, and it knows. It would like to help with the reindeer.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Samoyed)", "kept": ["a smile that turns up", "a white ruff", "small thick ears"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 56.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.6, "speed_ease": 1.0, "feel": "Bounces. Glad about everything."},
}
