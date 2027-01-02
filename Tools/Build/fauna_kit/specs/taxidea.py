"""The Taxidea: it can leave downwards.

THE REAL ANIMAL (Taxidea taxus, the American badger): it digs faster than a person with a spade. On the prairie it sometimes hunts with a
coyote: the badger digs at one end of a ground squirrel's burrow and the coyote waits at the other, and both do better than alone.
Cameras have filmed a pair of them travelling together through a culvert, the coyote bouncing about for the badger to hurry up.

THE HYPERSEA'S: N = 2, one badger from in front: a wide flat head with one thin white line running from the nose up over the brow, a black
bar like a badge on each white cheek, small round white ears set low, a wide low shaggy body, and two great front paws, each with
five long claws.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 4 down each arm (8) + 1 sting = 13.
MOTION (science): it digs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 80.0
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
    line = shape(f"Pad{k}", core, [P(0.4, 2.0), P(2.6, 1.4), P(2.4, -8.0), P(1.8, -18.0), P(0.4, -26.0)], (1.8, 1.5), 1.6, sway=BOB)
    limbs.append(line)
    crown = rib(f"Mask{k}", None, [P(0.4, 2.0), P(8.0, 1.4), P(16.0, -1.6), P(21.0, -7.0)], (1.8, 1.5), 2.4, sway=BOB)
    limbs.append(crown)
    ear = shape(f"Horn{k}", crown, [near(crown, P(18.0, -3.4)), P(22.0, 1.0), P(27.0, -0.6), P(28.6, -6.0), P(25.0, -10.0), near(crown, P(20.6, -6.8))], (2.0, 1.6), 1.9, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", crown, 8.0, -12.0, 1.6, a, (2.0, 2.0), step=0.8))
    brow = shape(f"Bead{k}", crown, [near(crown, P(12.0, -0.2)), P(8.6, -4.6), P(8.0, -7.6), P(11.6, -8.6), P(13.0, -13.0), P(15.6, -13.6), P(16.4, -8.0), near(crown, P(16.6, -2.2))], (1.8, 1.5), 1.6, sway=BOB)
    limbs.append(brow)
    cheek = shape(f"Cheek{k}", crown, [near(crown, P(20.4, -6.4)), P(25.0, -13.0), P(24.4, -21.0), P(18.0, -29.0), P(9.0, -34.0), P(0.6, -36.0), P(0.6, -32.6), P(7.0, -28.0), P(12.0, -21.0), P(18.6, -17.0), P(20.0, -11.0)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(cheek)
    nose = shape(f"Nose{k}", core, [P(0.4, -27.0), P(3.0, -27.4), P(3.4, -29.4), P(1.6, -31.0), P(0.4, -31.2)], (1.8, 1.5), 1.3, sway=BOB)
    limbs.append(nose)
    out = [P(0.5, -39.0), P(14.0, -36.0), P(26.0, -33.0), P(35.0, -36.0), P(40.0, -43.0), P(37.6, -45.0), P(42.0, -51.0), P(38.0, -52.4), P(39.0, -58.0), P(36.0, -62.0), P(36.6, -67.0)]
    for j in range(5):
        r = 35.6 - 4.2 * j
        out += [P(r - 0.6, -73.0), P(r - 1.6, -82.0), P(r - 3.0, -73.0)]
    side = rib(f"Side{k}", core["name"], out + [P(14.6, -68.0)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -45.0), P(12.0, -43.0), P(21.0, -43.6), P(23.0, -50.0), P(19.0, -56.0), P(15.0, -61.0), P(14.0, -66.0)], (1.6, 1.3), 2.6)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.0))
    belly = shape(f"Fore{k}", core, [P(0.5, -50.0), P(7.0, -51.0), P(11.0, -57.0), P(9.6, -66.0), P(5.0, -71.0), P(0.5, -72.0)], (2.0, 1.6), 2.2)
    limbs.append(belly)
    prisms += K.plates(ear, (0.62,), (0.5, 1.4, 2.6)) + K.plates(cheek, (0.24,), (0.6, 1.6, 3.0)) + K.plates(side, (0.14, 0.22, 0.30, 0.38), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Bead{k}", f"Cheek{k}", f"Nose{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Pad{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it digs.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a hiss like a kettle.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it goes flat.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "fur on end.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Taxidea",
    "premise": "A wide flat badger with one thin line down its face and a shovel on each arm. It can be somewhere else very quickly, mostly down.",
    "role": "predator",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Taxidea taxus (American badger)", "kept": ["one thin white line up the face", "a black badge on each cheek", "five long claws on each paw"],
              "changed": ["the heart on its brow", "one badger made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 54.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.5, "feel": "Low, wide and suddenly gone."},
}
