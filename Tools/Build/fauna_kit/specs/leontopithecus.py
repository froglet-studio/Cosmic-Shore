"""The Leontopithecus: a lion, at one hundredth of the size.

THE REAL ANIMAL (Leontopithecus rosalia, the golden lion tamarin): by the 1970s fewer than two hundred were left, in scraps of forest near Rio de Janeiro. Zoos all over the world bred them and sent
their young back, and now there are some thousands. The gold of the coat may come from the sun and from what it eats. It pulls insects
out of bark with long thin fingers.

THE HYPERSEA'S: N = 2, one tamarin from in front: a silky mane all the way round a small bare dark face, two bright eyes, a small pale nose, a slim pale body, and
thin pale arms and legs with long clawed fingers.

PRISMS: 3 on each side of the mane (6) + 2 on each arm (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it leaps, and the mane arrives a moment later.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 90.0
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
    crest = rib(f"Pad{k}", None, [P(0.4, 2.8), P(1.4, 9.0), P(6.0, 7.0), P(10.4, 9.0), P(14.0, 5.0), P(19.6, 5.0), P(20.6, 0.0), P(26.0, -3.0), P(24.6, -8.4), P(29.4, -13.4), P(26.0, -18.0), P(29.6, -25.0), P(24.6, -27.4), P(26.0, -35.0), P(20.0, -34.0), P(18.0, -41.0), P(13.0, -37.6), P(8.6, -43.0), P(5.0, -38.6), P(0.5, -42.0)], (1.9, 1.5), 2.0, sway=BOB)
    brow = rib(f"Mask{k}", None, [P(0.4, 2.0), P(1.0, -3.0), P(5.0, -3.4), P(10.0, -5.6), P(12.6, -11.0), P(12.0, -18.0), P(9.0, -24.0), P(4.6, -27.6), P(0.6, -28.6), P(0.8, -32.0), P(0.5, -41.0)], (1.6, 1.3), 2.0, sway=BOB)
    limbs += [crest, brow]
    membranes.append(K.web(crest, brow, 2, every=1.5))
    limbs.append(ring(f"Lamp{k}", brow, 5.6, -11.0, 1.6, a, (2.2, 2.2), step=0.8))
    nose = shape(f"Dome{k}", core, [P(0.5, -16.4), P(2.6, -17.0), P(3.0, -19.4), P(1.6, -20.6), P(0.5, -20.0)], (1.4, 1.1), 1.2, sway=BOB)
    limbs.append(nose)
    chest = rib(f"Side{k}", core["name"], [P(0.5, -45.0), P(6.0, -45.0), P(12.0, -42.0), P(14.0, -47.0), P(11.6, -55.0), P(13.0, -62.0), P(8.0, -67.0), P(0.5, -68.0)], (1.9, 1.6), 2.2)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -45.0), P(0.8, -48.0), P(0.8, -51.0), P(0.8, -54.0), P(0.8, -58.0), P(0.8, -63.0), P(0.5, -67.6)], (1.4, 1.2), 2.2)
    limbs += [chest, inn]
    membranes.append(K.web(chest, inn, 2, every=2.0))
    arm = shape(f"Fore{k}", chest, [near(chest, P(12.4, -42.4)), P(20.0, -43.0), P(26.0, -48.0), P(27.0, -58.0), P(31.6, -64.0), P(27.4, -63.6), P(27.6, -69.0), P(24.0, -65.0), P(21.0, -68.0), P(22.4, -60.0), P(21.4, -51.0), P(17.6, -48.0), near(chest, P(13.6, -48.6))], (1.7, 1.4), 2.0)
    limbs.append(arm)
    leg = shape(f"Neck{k}", chest, [near(chest, P(12.6, -62.6)), P(20.0, -68.0), P(21.0, -76.0), P(16.0, -83.0), P(21.0, -89.0), P(15.0, -88.0), P(13.4, -92.6), P(10.6, -87.6), P(6.6, -88.6), P(10.6, -81.6), P(14.4, -75.0), P(11.4, -71.0), near(chest, P(8.0, -67.0))], (1.7, 1.4), 2.0)
    limbs.append(leg)
    prisms += K.plates(crest, (0.42, 0.55, 0.68), (0.5, 1.5, 2.8)) + K.plates(arm, (0.18, 0.30), (0.5, 1.4, 2.6)) + K.plates(leg, (0.22,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Dome{k}", f"Fore{k}", f"Neck{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it leaps, and the mane arrives a moment later.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "long fingers, straight in.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is a small gold cushion.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "mane out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Leontopithecus",
    "premise": "A very small lion that lives in a tree and eats fruit. It roars, but it comes out as a whistle.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leontopithecus rosalia (golden lion tamarin)", "kept": ["a silky mane right round its face", "a small bare dark face", "long clawed fingers"],
              "changed": ["the heart at the root of its mane", "one monkey made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 70.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.3, "feel": "Leap, cling, whistle, leap."},
}
