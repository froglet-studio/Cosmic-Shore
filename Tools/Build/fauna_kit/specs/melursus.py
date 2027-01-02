"""The Melursus: it has a hole in its teeth, on purpose.

THE REAL ANIMAL (Melursus ursinus, the sloth bear): it closes its nostrils, tears a termite mound open with sickle claws, puts its long lips to the hole, and sucks, through the gap where its two upper
front teeth are missing. It can be heard a hundred and fifty metres off. Mothers carry their cubs on their backs, and no other bear
does.

THE HYPERSEA'S: N = 2, one bear standing up from in front: a wild shaggy dark ruff round the head, big shaggy ears, a long bare pale muzzle with a dark
nose and hanging lips, a bold white Y on a dark chest, and long arms with long pale sickle claws.

PRISMS: 2 on each side of the ruff (4) + 2 on each flank (4) + 2 on each arm (4) + 1 sting = 13.
MOTION (science): it shuffles, blows, and sucks.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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
    ruff = rib(f"Pad{k}", None, [P(0.4, 2.8), P(6.0, 5.0), P(10.6, 2.6), P(16.0, 8.0), P(18.0, 4.0), P(24.0, 6.0), P(22.6, 0.0), P(28.0, -3.0), P(23.0, -7.0), P(28.0, -13.0), P(22.6, -16.0), P(26.0, -23.0), P(20.0, -25.0), P(21.0, -32.0), P(15.0, -32.0)], (2.4, 2.0), 2.0, sway=BOB)
    limbs.append(ruff)
    muz = rib(f"Dome{k}", None, [P(0.4, -2.0), P(5.0, -5.0), P(8.0, -10.0), P(7.0, -16.0), P(7.6, -23.0), P(9.0, -29.0), P(5.0, -34.0), P(0.5, -35.6)], (1.9, 1.6), 1.9, sway=BOB)
    nos = rib(f"Mask{k}", None, [P(0.4, -2.0), P(0.8, -6.0), P(0.8, -12.0), P(0.9, -19.0), P(4.6, -19.6), P(4.6, -23.6), P(0.9, -25.6), P(0.5, -34.6)], (1.4, 1.2), 1.9, sway=BOB)
    limbs += [muz, nos]
    membranes.append(K.web(muz, nos, 2, every=1.4))
    limbs.append(ring(f"Lamp{k}", muz, 10.4, -8.0, 1.2, a, (1.9, 1.9), step=0.6))
    side = rib(f"Side{k}", f"Pad{k}", [near(ruff, P(20.0, -28.0)), P(26.0, -38.0), P(25.6, -52.0), P(27.0, -66.0), P(23.0, -78.0), P(12.0, -84.0), P(0.5, -85.0)], (2.6, 2.2), 2.4)
    limbs.append(side)
    vee = shape(f"Neck{k}", core, [P(0.5, -51.0), P(6.0, -45.6), P(13.0, -41.0), P(18.6, -39.0), P(20.0, -43.4), P(13.4, -47.0), P(7.0, -52.0), P(3.6, -57.0), P(3.0, -66.0), P(0.5, -68.0)], (1.7, 1.4), 1.8)
    limbs.append(vee)
    arm = rib(f"Fore{k}", f"Side{k}", [near(side, P(26.0, -40.0)), P(34.0, -44.0), P(38.0, -54.0), P(35.0, -66.0), P(30.0, -64.0), P(31.0, -55.0), near(side, P(25.6, -52.0))], (2.6, 2.2), 2.2)
    limbs.append(arm)
    for j, (r, z) in enumerate(((36.0, -65.0), (33.0, -66.6), (30.4, -65.0))):
        limbs.append(shape(f"Lock{j}{k}", arm, [near(arm, P(r + 0.8, z)), P(r + 1.6, z - 5.0), P(r - 1.0, z - 11.0), P(r - 1.0, z - 5.0), near(arm, P(r - 1.0, z))], (1.4, 1.1), 1.4))
    foot = rib(f"Cheek{k}", f"Side{k}", [near(side, P(20.0, -80.0)), P(24.0, -87.0), P(23.0, -95.0), P(14.0, -97.0), P(9.0, -93.0), P(10.0, -85.0)], (2.4, 2.0), 2.0)
    limbs.append(foot)
    prisms += K.plates(ruff, (0.62, 0.80), (0.5, 1.5, 2.8)) + K.plates(side, (0.32, 0.50), (0.6, 1.8, 3.2)) + K.plates(arm, (0.26, 0.44), (0.5, 1.5, 2.8))
for k in range(N):
    for part in [f"Neck{k}"] + [f"Lock{j}{k}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Neck{k}"]

K.stout_all(["Side#", "Pad#", "Fore#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it shuffles, blows, and sucks.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "both arms, all the claws.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is asleep in the hill it ate.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ruff out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Melursus",
    "premise": "A bear that has been pulled through a hedge and has a pale face like a boot. It is about to put its lips to something and suck. You will hear it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Melursus ursinus (sloth bear)", "kept": ["a wild shaggy ruff", "a long pale muzzle", "a white Y on its chest", "long sickle claws"],
              "changed": ["the heart on its crown", "one bear made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.6, "feel": "Shuffle, huff, dig, and a noise like a drain."},
}
