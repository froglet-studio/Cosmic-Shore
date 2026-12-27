"""The Nyctea: it hunts by daylight, because there is no other kind in June.

THE REAL ANIMAL (Bubo scandiacus, the snowy owl): it nests on the bare ground in the far north, where the summer has no night. In a
year with many lemmings a pair raises eleven chicks; in a year with none it lays nothing. The old males are pure white and the young
hens are barred with brown. Its feet are feathered down to the claws, like slippers.

THE HYPERSEA'S: N = 2, one owl from in front, sitting: a smooth round white head with no ears, two narrow bright eyes set close, a
white chest barred down both sides with short dark dashes, folded white wings, and big feathered feet.

PRISMS: 2 on each side of the head (4) + 3 on each wing (6) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): the head turns and the body does not.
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

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    crown = rib(f"Pad{k}", None, [P(0.3, 1.8), P(10.0, 0.8), P(18.0, -4.0), P(23.0, -13.0), P(23.0, -24.0), P(18.0, -33.0), P(9.0, -38.0), P(0.5, -39.0)], (2.0, 1.7), 2.4, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, -2.4), P(0.6, -9.0), P(1.6, -15.4), P(5.0, -14.6), P(7.0, -10.8), P(15.0, -8.6), P(17.0, -13.0), P(12.0, -19.0), P(5.4, -19.0), P(3.8, -25.0), P(0.5, -29.0)], (1.6, 1.3), 2.2, sway=BOB)
    limbs += [crown, face]
    membranes.append(K.web(crown, face, 2, every=2.4))
    limbs.append(ring(f"Lamp{k}", face, 11.2, -13.8, 2.3, a, (2.2, 2.2), step=1.0))
    beak = shape(f"Nose{k}", core, [P(0.4, -18.4), P(1.9, -19.6), P(1.7, -23.0), P(0.4, -26.4)], (1.8, 1.5), 1.4, sway=BOB)
    limbs.append(beak)
    wing = rib(f"Side{k}", core["name"], [P(0.5, -40.6), P(14.0, -39.6), P(25.0, -42.6), P(32.0, -52.0), P(34.0, -65.0), P(32.0, -78.0), P(26.0, -91.0)], (2.0, 1.7), 2.8)
    lap = rib(f"Rim{k}", core["name"], [P(0.5, -43.0), P(13.0, -42.6), P(21.0, -46.0), P(26.0, -54.0), P(27.4, -66.0), P(26.0, -78.0), P(23.0, -90.0)], (1.6, 1.3), 2.8)
    limbs += [wing, lap]
    membranes.append(K.web(wing, lap, 2, every=2.6))
    row = [P(0.5, -45.6), P(15.0, -46.0), P(21.0, -52.0)]
    for z, r in ((-55.0, 23.0), (-62.0, 24.6), (-69.0, 24.0), (-76.0, 22.6)):
        row += [P(16.0, z - 0.4), P(r, z - 2.0), P(r, z - 5.4)]
    chest = rib(f"Neck{k}", core["name"], row + [P(10.0, -83.0), P(0.5, -86.0)], (1.6, 1.3), 2.4)
    mid = rib(f"Mid{k}", core["name"], [P(0.5, -45.6), P(0.8, -56.0), P(0.8, -68.0), P(0.8, -78.0), P(0.5, -86.0)], (1.2, 1.0), 2.8)
    limbs += [chest, mid]
    membranes.append(K.web(chest, mid, 2, every=1.8))
    foot = shape(f"Fore{k}", core, [P(4.0, -86.6), P(13.0, -86.0), P(18.0, -91.0), P(19.0, -97.0), P(12.0, -99.0), P(4.0, -98.0)], (2.0, 1.6), 2.0)
    limbs.append(foot)
    prisms += K.plates(crown, (0.36, 0.60), (0.6, 1.6, 3.2)) + K.plates(wing, (0.44, 0.60, 0.76), (0.6, 1.8, 3.6)) + K.plates(foot, (0.44,), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Nose{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the head turns and the body does not.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it opens both eyes.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "round as a drift.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wings let down.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Nyctea",
    "premise": "A white owl that hunts in broad daylight. It has turned its whole face to you and left its body where it was.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bubo scandiacus (snowy owl)", "kept": ["a smooth round white head", "narrow bright eyes", "short dark bars down both sides"],
              "changed": ["the heart on its brow", "one owl made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 62.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.7, "feel": "Slow, low and completely silent."},
}
