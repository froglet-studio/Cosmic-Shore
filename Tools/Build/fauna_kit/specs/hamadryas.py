"""The Hamadryas: a great deal of hair, and a face like a dog's.

THE REAL ANIMAL (Papio hamadryas): the sacred baboon of the cliffs beside the Red Sea. The male wears a silver mane that falls
from his cheeks to his elbows like a cloak. In old Egypt he was Thoth, who weighs the hearts of the dead and writes down the
answer, and he was carved sitting exactly like this, with his hands on his knees.

THE HYPERSEA'S: N = 2, one baboon from in front, sitting as he was carved: a long naked muzzle, close-set eyes under a heavy
brow, the mane standing out from his cheeks and falling over his shoulders, and both hands on his knees.

PRISMS: 1 on each cheek (2) + 3 down each side of the mane (6) + 1 on each arm (2) + 1 on each knee (2) + 1 sting = 13.
MOTION (science): he does not move. The mane does.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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


MANE = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.4, "pow": 1.6}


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
    brow = shape(f"Pad{k}", core, [P(0.5, -2.0), P(5.0, -1.4), P(9.4, -4.6), P(10.6, -9.6), P(5.6, -9.0), P(0.5, -10.6)], (2.0, 1.7), 2.4)
    limbs.append(brow)
    muzzle = shape(f"Muzzle{k}", core, [P(0.4, -12.0), P(5.6, -10.6), P(11.0, -11.4), P(12.0, -16.6), P(9.4, -21.6), P(9.0, -28.0), P(9.6, -34.0), P(6.0, -39.0), P(0.4, -40.0)], (2.0, 1.6), 2.2)          # long, and naked
    limbs.append(muzzle)
    limbs.append(ring(f"LampNose{k}", muzzle, 3.4, -34.6, 1.2, a, (1.5, 1.5), step=1.0))
    limbs.append(ring(f"Lamp{k}", muzzle, 7.2, -15.4, 1.6, a, (1.7, 1.7), step=1.0))
    mane = rib(f"Side{k}", "Core", [near(core, P(0.0, 0.8)), P(9.0, 1.4), P(17.0, -1.0), P(29.0, -2.0), P(27.0, -8.0), P(40.0, -13.0), P(35.0, -20.0), P(47.0, -29.0), P(39.0, -34.0), P(48.0, -47.0), P(38.0, -48.0), P(41.0, -62.0), P(31.0, -57.0), P(28.0, -70.0), P(21.0, -60.0), P(13.0, -71.0), P(8.0, -60.0), P(0.5, -67.0)], (2.0, 1.6), 2.9)
    gap = rib(f"Fore{k}", "Core", [near(core, P(0.0, -1.0)), P(9.0, -1.6), P(14.6, -7.0), P(15.6, -17.0), P(13.0, -27.0), P(13.0, -36.0), P(8.0, -43.0), P(0.5, -44.0)], (1.7, 1.4), 2.8)          # the dark round the face
    limbs += [mane, gap]
    membranes.append(K.web(mane, gap, 3, every=3.2))
    for j, pts in enumerate((((15.6, -10.0), (24.0, -12.0), (32.0, -19.0)), ((14.6, -21.0), (24.0, -26.0), (36.0, -39.0)), ((13.0, -33.0), (21.0, -39.0), (31.0, -54.0)))):          # combed
        limbs.append(rib(f"Hair{k}_{j}", f"Fore{k}", [near(gap, P(*pts[0]))] + [P(*p) for p in pts[1:]], (3.0, 1.6), 4.0, sway=MANE))
    arm = shape(f"Reach{k}", mane, [near(mane, P(16.0, -60.0)), near(mane, P(24.0, -57.0)), P(28.0, -66.0), P(28.0, -74.0), P(27.0, -80.0), P(18.0, -80.0), P(19.0, -73.0), P(18.0, -66.0)], (1.8, 1.4), 3.0)
    limbs.append(arm)
    leg = shape(f"Stride{k}", core, [P(0.5, -68.0), P(9.0, -69.0), P(15.6, -72.0), P(15.0, -83.0), P(29.0, -83.0), P(32.0, -90.0), P(26.0, -96.0), P(19.0, -92.0), P(17.0, -101.0), P(22.0, -106.0), P(8.0, -106.0), P(9.0, -94.0), P(7.0, -84.0), P(0.5, -80.0)], (1.8, 1.4), 3.2)
    limbs.append(leg)
    prisms += K.plates(brow, (0.42,), (0.6, 2.0, 3.8)) + K.plates(mane, (0.20, 0.30, 0.40), (0.6, 2.0, 4.2)) + K.plates(arm, (0.34,), (0.6, 2.0, 4.0)) + K.plates(leg, (0.42,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Pad{k}", f"Muzzle{k}", f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Muzzle{k}"]
FORMS = {
    "Time": K.form(limbs, N, "he does not move. The mane does.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a very long yawn.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "weighs a heart.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer cloak.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Hamadryas",
    "premise": "A baboon sitting with his hands on his knees in a silver cloak of his own hair. He used to be a god of writing. He has written this down.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 8.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Papio hamadryas (hamadryas baboon)", "kept": ["a mane like a cloak", "a long naked muzzle", "he sits with his hands on his knees"],
              "changed": ["the heart on his brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.8, "feel": "Sits. Then does not."},
}
