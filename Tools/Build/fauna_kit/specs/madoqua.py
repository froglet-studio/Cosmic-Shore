"""The Madoqua: the smallest antelope with the longest face.

THE REAL ANIMAL (Madoqua kirkii, Kirk's dik-dik): an antelope no bigger than a hare, named for the alarm whistle it makes, "zik-zik". Its long soft nose is a
radiator: it pants through it and cools its blood before the blood reaches the brain. Pairs stay together for life, and mark their borders
with tears from the dark gland in front of each eye.

THE HYPERSEA'S: N = 2, one dik-dik from in front: a narrow head with a tuft of hair standing up between two tiny spike horns, large upright leaf ears,
enormous dark eyes in pale rings, a long soft drooping nose, a slim body, and two legs as thin as pencils.

PRISMS: 4 on each flank (8) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): it zigzags.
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
    tuft = shape(f"Horn{k}", core, [P(0.4, 2.8), P(0.6, 14.0), P(2.6, 8.8), P(4.2, 11.4), P(4.4, 6.0), P(6.0, 6.6), P(4.6, 1.8)], (1.8, 1.4), 1.6, sway=BOB)
    limbs.append(tuft)
    head = rib(f"Pad{k}", None, [P(0.4, 1.6), P(6.0, 1.4), P(10.4, -2.0), P(13.4, -7.0), P(12.6, -12.6), P(8.0, -16.4), P(4.8, -20.0), P(4.6, -25.0), P(6.4, -30.0), P(6.8, -35.0), P(4.0, -39.0), P(0.5, -39.6)], (2.0, 1.6), 1.9, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, 0.8), P(0.8, -2.0), P(0.8, -8.6), P(3.6, -8.8), P(4.6, -5.8), P(7.4, -4.2), P(10.4, -5.8), P(10.8, -9.4), P(8.4, -12.4), P(5.0, -12.0), P(3.6, -10.2), P(0.8, -10.0), P(0.8, -20.0), P(0.9, -33.4), P(4.0, -33.0), P(3.0, -36.4), P(0.5, -37.0)], (1.3, 1.1), 1.9, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.4))
    limbs.append(ring(f"Lamp{k}", face, 7.8, -9.4, 1.7, a, (2.2, 2.2), step=0.8))
    spike = shape(f"Nose{k}", head, [near(head, P(6.4, 1.2)), P(8.0, 5.0), P(9.4, 8.6), P(9.8, 4.4), near(head, P(8.4, 0.0))], (1.6, 1.2), 1.4, sway=BOB)
    limbs.append(spike)
    ear = rib(f"Neck{k}", f"Pad{k}", [near(head, P(9.6, -1.2)), P(14.0, 6.0), P(20.0, 11.6), P(26.6, 13.0), P(27.0, 6.0), P(23.4, -1.0), P(18.0, -5.0), near(head, P(13.0, -5.6))], (1.9, 1.5), 1.9, sway=BOB)
    ear2 = rib(f"HornB{k}", f"Pad{k}", [near(head, P(10.4, -1.8)), P(15.0, 3.6), P(20.0, 8.0), P(24.0, 9.4), P(24.0, 5.6), P(21.0, 0.8), P(17.0, -2.4), near(head, P(12.4, -4.0))], (1.4, 1.2), 1.9, sway=BOB)
    limbs += [ear, ear2]
    membranes.append(K.web(ear, ear2, 2, every=1.6))
    chest = rib(f"Side{k}", core["name"], [P(0.5, -41.6), P(4.6, -41.0), P(6.6, -43.0), P(8.0, -47.0), P(13.4, -52.0), P(16.0, -59.0), P(15.4, -66.0), P(11.0, -71.0), P(0.5, -73.0)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -41.6), P(0.8, -44.0), P(0.8, -47.0), P(0.8, -52.0), P(0.8, -57.0), P(0.8, -62.0), P(0.8, -67.0), P(0.5, -72.6)], (1.4, 1.2), 2.4)
    limbs += [chest, inn]
    membranes.append(K.web(chest, inn, 2, every=2.0))
    leg = shape(f"Fore{k}", chest, [near(chest, P(14.4, -67.4)), P(11.6, -78.0), P(10.4, -88.0), P(11.0, -97.0), P(9.0, -101.0), P(6.4, -97.0), P(6.6, -88.0), P(6.6, -78.0), near(chest, P(8.0, -72.0))], (1.8, 1.4), 2.2)
    limbs.append(leg)
    prisms += K.plates(chest, (0.36, 0.46, 0.56, 0.66), (0.6, 1.6, 3.0)) + K.plates(leg, (0.18, 0.34), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Horn{k}", f"Nose{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Neck{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it zigzags.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a whistle, and gone.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has frozen. You cannot see it. You can.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "tuft up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Madoqua",
    "premise": "A very small antelope with very large eyes and a nose that seems to belong to somebody bigger. It is married. It is always with its wife.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Madoqua kirkii (Kirk's dik-dik)", "kept": ["huge ringed eyes", "a tuft between tiny horns", "a long soft nose", "pencil legs"],
              "changed": ["the heart at the root of its tuft", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 76.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.3, "feel": "Left, right, left, whistle."},
}
