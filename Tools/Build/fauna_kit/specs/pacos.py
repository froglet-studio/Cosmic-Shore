"""The Pacos: it hums when it is thinking.

THE REAL ANIMAL (Vicugna pacos, the alpaca): bred from the vicuna in the high Andes six thousand years ago, for its wool, and not to
carry anything. The Inca kept its finest cloth for the emperor. Alpacas hum to one another, and all of a herd use the same place as
a lavatory. It spits, but mostly at other alpacas, and mostly about food.

THE HYPERSEA'S: N = 2, one alpaca from in front: a mop of wool over the forehead between two ears like bananas, a short face with
dark eyes and a small split lip, a long straight woolly neck, and a square woolly body on thin legs.

PRISMS: 1 on each ear (2) + 4 down each side of neck and body (8) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): the neck goes up.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 122.0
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
    mop = shape(f"Pad{k}", core, [P(0.5, 2.0), P(5.0, 2.4), P(9.6, 0.4), P(14.0, -1.6), P(14.6, -7.0), P(11.4, -8.4), P(9.0, -12.0), P(5.4, -10.4), P(3.0, -13.6), P(0.5, -12.6)], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(mop)
    ear = shape(f"Horn{k}", mop, [near(mop, P(8.4, 1.0)), P(9.0, 8.0), P(13.6, 16.0), P(16.6, 9.0), P(16.0, 1.0), near(mop, P(13.4, -1.6))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    cheek = shape(f"Cheek{k}", mop, [near(mop, P(14.4, -6.0)), P(17.0, -13.0), P(16.0, -21.0), P(11.0, -27.6), P(8.4, -25.0), P(12.0, -19.6), P(12.6, -14.0), near(mop, P(11.6, -8.6))], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(cheek)
    eye_ = shape(f"Bead{k}", cheek, [near(cheek, P(12.6, -13.0)), P(9.6, -12.8), P(5.6, -14.4), P(5.6, -17.4), P(9.0, -20.0), near(cheek, P(12.2, -19.0))], (2.2, 1.8), 1.6, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 8.8, -16.4, 1.4, a, (1.8, 1.8), step=0.9))
    muzzle = shape(f"Dome{k}", core, [P(0.4, -17.4), P(3.6, -18.0), P(6.4, -22.0), P(7.6, -27.0), P(5.4, -31.6), P(2.4, -32.4), P(0.4, -30.4)], (2.2, 1.8), 2.0, sway=BOB)
    limbs.append(muzzle)
    limbs.append(ring(f"LampNose{k}", muzzle, 2.8, -24.0, 1.1, a, (1.6, 1.6), step=0.8))
    neck = shape(f"Neck{k}", core, [P(0.5, -35.6), P(6.0, -34.0), P(10.6, -31.6), P(12.0, -38.0), P(10.4, -46.0), P(12.0, -54.0), P(14.0, -63.0), P(8.0, -66.0), P(0.5, -67.0)], (2.0, 1.6), 3.0)
    limbs.append(neck)
    body = shape(f"Side{k}", core, [P(0.5, -70.0), P(9.0, -69.0), P(17.0, -65.6), P(26.0, -68.0), P(30.0, -76.0), P(29.0, -86.0), P(23.0, -93.6), P(11.0, -96.0), P(0.5, -96.0)], (2.0, 1.6), 3.0)
    limbs.append(body)
    leg = shape(f"Fore{k}", body, [near(body, P(21.0, -93.6)), P(19.4, -101.0), P(16.6, -109.0), P(18.0, -119.0), P(10.0, -119.0), P(10.6, -109.0), P(8.0, -102.0), near(body, P(10.0, -96.4))], (2.0, 1.6), 2.6)
    limbs.append(leg)
    prisms += K.plates(cheek, (0.36,), (0.6, 1.8, 3.4)) + K.plates(neck, (0.36, 0.48), (0.6, 1.8, 3.6)) + K.plates(body, (0.38, 0.5), (0.6, 1.8, 3.6)) + K.plates(leg, (0.36,), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Cheek{k}", f"Dome{k}", f"Neck{k}", f"Bead{k}", f"Side{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Dome{k}", "Cheek{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the neck goes up.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it spits.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two fleeces thick.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer neck.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pacos",
    "premise": "A long neck with a haircut on top. It is humming because it has seen you and has not decided yet. Stand to one side of it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.4,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vicugna pacos (alpaca)", "kept": ["a mop of wool over the brow", "ears like bananas", "a long woolly neck"],
              "changed": ["the heart on its brow", "one alpaca made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Ambles with its head up. Bolts sideways."},
}
