"""The Vanner: the horse that pulled the house.

THE REAL ANIMAL (Equus caballus, the Gypsy cob or Vanner): bred by the Romani of Britain and Ireland after the last war to pull a
painted wagon, a vardo, at a steady trot all day, and to be safe with children. The best ones were black and white, with hair down
to the ground from the knee, called feather, and a double mane that falls on both sides of the neck.

THE HYPERSEA'S: N = 2, one horse from in front: small ears, a white forelock and a white blaze down a long dark face to a white
muzzle, a double mane falling in locks, a broad white chest, two dark legs, and feather spreading over each hoof like a bell.

PRISMS: 4 down each side of the mane (8) + 1 on each leg (2) + 1 sting = 11.
MOTION (science): the wind gets into the mane.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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


HAIR = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.5, "pow": 1.6}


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
    fore = shape(f"Pad{k}", core, [P(0.5, 2.0), P(6.0, 1.4), P(10.0, -2.6), P(10.6, -10.0), P(8.4, -18.0), P(6.6, -15.6), P(5.0, -23.0), P(3.0, -21.6), P(2.8, -34.0), P(0.5, -35.0)], (2.0, 1.6), 2.4, sway=HAIR)          # forelock
    limbs.append(fore)
    ear = shape(f"Horn{k}", fore, [near(fore, P(6.4, 1.0)), P(7.0, 6.6), P(11.4, 11.6), P(14.4, 6.0), P(13.4, 0.0), near(fore, P(10.0, -2.6))], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(ear)
    cheek = rib(f"Cheek{k}", f"Pad{k}", [near(fore, P(10.0, -4.0)), P(15.0, -9.0), P(16.0, -17.0), P(13.6, -29.0), P(10.4, -42.0)], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(cheek)
    eye_ = shape(f"Bead{k}", cheek, [near(cheek, P(15.4, -13.0)), P(12.0, -12.4), P(10.2, -15.0), P(11.4, -18.0), near(cheek, P(15.4, -18.6))], (2.2, 1.8), 1.5, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 12.8, -15.2, 1.1, a, (1.6, 1.6), step=0.8))
    nose = shape(f"Nose{k}", core, [P(0.4, -37.0), P(4.0, -38.0), P(8.6, -42.0), P(11.0, -48.0), P(8.6, -54.6), P(4.4, -57.6), P(0.4, -58.0)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(nose)
    limbs.append(ring(f"LampNose{k}", nose, 6.8, -47.6, 1.5, a, (1.8, 1.8), step=0.9))
    mane = shape(f"Side{k}", fore, [near(fore, P(9.6, -1.6)), P(16.0, -0.6), P(24.0, -3.0), P(29.0, -13.0), P(32.0, -26.0), P(29.0, -27.0), P(34.0, -39.0), P(29.6, -40.0), P(33.0, -52.0), P(26.0, -50.0), P(25.0, -60.0), P(20.6, -52.0), P(17.6, -56.0), P(17.0, -44.0), P(19.4, -30.0), P(20.0, -16.0), P(15.6, -7.0), near(fore, P(10.4, -5.0))], (2.0, 1.6), 2.8, sway=HAIR)
    limbs.append(mane)
    body = shape(f"Hem{k}", core, [P(0.5, -61.0), P(8.0, -61.0), P(13.0, -56.0), P(20.0, -59.0), P(26.0, -66.0), P(26.0, -74.0), P(20.0, -80.0), P(9.0, -83.0), P(0.5, -84.0)], (2.0, 1.6), 2.8)
    limbs.append(body)
    leg = shape(f"Fore{k}", body, [near(body, P(20.0, -80.0)), P(18.4, -90.0), P(23.0, -100.0), P(27.0, -110.0), P(22.0, -108.6), P(19.0, -112.0), P(14.0, -109.0), P(9.0, -112.0), P(4.0, -109.0), P(8.0, -98.0), P(10.4, -90.0), near(body, P(10.0, -82.6))], (2.0, 1.6), 2.6)
    limbs.append(leg)
    prisms += K.plates(mane, (0.14, 0.22, 0.32, 0.42), (0.6, 1.8, 3.6)) + K.plates(leg, (0.36,), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Bead{k}", f"Nose{k}", f"Side{k}", f"Hem{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Lamp{k}", "LampNose{k}", "Nose{k}", "Cheek{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the wind gets into the mane.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it kicks.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it pulled the house.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "more feather.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Vanner",
    "premise": "A black and white horse with a great deal of hair at both ends. It used to pull a whole house at a trot, with the kettle on.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Equus caballus (Gypsy cob)", "kept": ["a white blaze on a dark face", "a mane on both sides", "feather over the hooves"],
              "changed": ["the heart on its brow", "one horse made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 1.2, "feel": "A short quick trot. Stops dead when it likes."},
}
