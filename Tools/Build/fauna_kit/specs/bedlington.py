"""The Bedlington: a lamb, from a distance.

THE REAL ANIMAL (Canis familiaris, the Bedlington terrier): bred by miners in Northumberland to catch rats and win races, and as fast as it looks
slow. The coat curls like fleece and hardly sheds. Its arched back is borrowed from a whippet, and everything else is a terrier.

THE HYPERSEA'S: N = 2, one dog from in front: a tall narrow pear-shaped head with a round woolly topknot and no stop at all, small dark eyes, a big
dark nose right at the end, long flat ears hanging close with a tassel on each tip, a narrow woolly chest and body, and two straight legs
close together.

PRISMS: 1 on each ear (2) + 2 on each side of the head (4) + 2 on each flank (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it minces, and then it runs.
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.8), P(0.8, 9.0), P(4.0, 9.6), P(5.4, 7.0), P(9.4, 7.0), P(9.8, 3.4), P(12.4, 1.0), P(11.0, -2.6), P(12.0, -7.0), P(9.6, -13.0), P(8.0, -21.0), P(7.6, -29.0), P(5.6, -34.0), P(0.5, -36.4)], (2.0, 1.6), 2.2, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, 2.0), P(0.8, -2.0), P(0.9, -8.0), P(3.4, -8.8), P(4.6, -6.6), P(8.2, -7.6), P(7.4, -11.4), P(3.8, -11.4), P(0.9, -9.8), P(0.8, -18.0), P(0.9, -25.6), P(4.4, -26.4), P(3.8, -30.0), P(1.0, -31.4), P(0.5, -35.0)], (1.4, 1.2), 2.0, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.6))
    ear = shape(f"Horn{k}", head, [near(head, P(11.6, -5.0)), P(16.4, -7.0), P(20.0, -14.0), P(20.0, -22.0), P(23.0, -30.0), P(19.6, -29.0), P(18.0, -33.0), P(16.0, -28.4), P(13.4, -29.6), P(15.0, -21.0), P(12.6, -13.0), near(head, P(11.0, -9.0))], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", face, 5.6, -9.0, 1.0, a, (1.6, 1.6), step=0.6))
    side = rib(f"Side{k}", core["name"], [P(0.5, -39.0), P(7.0, -38.0), P(13.0, -40.0), P(14.0, -44.0), P(18.6, -48.0), P(17.6, -52.0), P(21.0, -57.0), P(18.6, -61.0), P(19.6, -66.6), P(15.0, -69.0), P(8.0, -72.0), P(0.5, -72.6)], (2.0, 1.7), 2.6)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -39.0), P(0.8, -42.0), P(0.8, -46.0), P(0.8, -50.0), P(0.8, -54.0), P(0.8, -58.0), P(0.8, -62.0), P(0.8, -66.0), P(0.8, -69.0), P(0.5, -72.6)], (1.4, 1.2), 2.6)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.0))
    leg = shape(f"Fore{k}", core, [P(2.6, -74.0), P(12.0, -72.6), P(13.6, -78.0), P(11.6, -84.0), P(12.6, -91.0), P(14.0, -97.0), P(9.0, -99.6), P(3.4, -99.0), P(3.0, -86.0)], (2.0, 1.6), 2.4)
    limbs.append(leg)
    prisms += K.plates(ear, (0.36,), (0.5, 1.4, 2.8)) + K.plates(head, (0.60, 0.76), (0.5, 1.4, 2.6)) + K.plates(side, (0.46, 0.64), (0.6, 1.8, 3.2)) + K.plates(leg, (0.34,), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Horn{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it minces, and then it runs.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "sharp, once.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it goes quite still.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "fluffed up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Bedlington",
    "premise": "It looks like a lamb that has been to a very good hairdresser. The rats of Northumberland made the same mistake.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Bedlington terrier)", "kept": ["a tall woolly topknot", "tassels on its ears", "a big dark nose at the end of a long face"],
              "changed": ["the heart in its topknot", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.4, "feel": "Dainty, dainty, gone."},
}
