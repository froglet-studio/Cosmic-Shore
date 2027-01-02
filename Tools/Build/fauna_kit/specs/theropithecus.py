"""The Theropithecus: a heart on its chest.

THE REAL ANIMAL (Theropithecus gelada): the gelada of the Ethiopian highlands, the last of the grass eating monkeys. It lives
on cliff edges in herds of hundreds, sits down to eat and shuffles along without getting up. The male has a mane to the elbows
like a cloak and, on his chest, a patch of bare red skin in the shape of an hourglass. When he is cross he folds his lip
right back over his nose.

THE HYPERSEA'S: N = 2, one gelada from in front, sitting in the grass: the great mane, a dark face with two lamps in it, the
hourglass open on its chest, two hands down on the ground.

PRISMS: 4 down each side of the mane (8) + 2 on each arm (4) + 1 sting = 13.
MOTION (science): it picks a stalk; it picks a stalk.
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


BLOW = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.3, "pow": 1.4}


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
    mane = rib(f"Pad{k}", None, [P(0.3, 1.8), P(7.0, 2.2), P(14.0, 0.0), P(21.0, -5.0), P(27.0, -14.0), P(30.0, -24.0), P(34.0, -30.0), P(33.0, -38.0), P(38.0, -46.0), P(35.0, -52.0), P(39.0, -62.0), P(31.0, -60.0), P(29.0, -69.0), P(22.0, -63.0), P(17.0, -70.0), P(11.0, -64.0), P(0.5, -66.0)], (2.0, 1.7), 2.8, sway=BLOW)          # the mane, in locks at the hem
    mask = rib(f"Mask{k}", None, [P(0.4, -2.6), P(5.0, -4.4), P(10.0, -5.0), P(11.4, -10.0), P(8.4, -16.0), P(8.6, -23.0), P(5.0, -27.0), P(1.0, -28.4), P(2.4, -33.0), P(9.4, -34.0), P(11.0, -38.0), P(7.0, -42.0), P(3.6, -44.6), P(8.0, -48.0), P(11.4, -53.0), P(8.0, -57.4), P(0.5, -58.0)], (1.6, 1.4), 2.4)          # round the face, then round the hourglass
    limbs += [mane, mask]
    membranes.append(K.web(mane, mask, 4, every=2.8))
    limbs.append(ring(f"Lamp{k}", mask, 6.0, -9.6, 2.6, a, (1.6, 1.6)))
    limbs.append(ring(f"Iris{k}", mask, 6.0, -9.6, 1.0, a, (1.2, 1.2), step=0.8))
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, -12.0)), P(1.8, -13.0), P(2.6, -17.0), P(5.0, -20.0), P(4.0, -23.4), P(0.5, -24.4)], (1.7, 1.4), 1.8))          # the long ridged muzzle
    arm = shape(f"Reach{k}", mane, [P(31.0, -56.0), P(37.0, -60.0), P(38.0, -70.0), P(34.0, -79.0), P(37.0, -86.0), P(28.6, -87.0), P(28.0, -79.0), P(31.0, -70.0), P(28.0, -64.0)], (1.7, 1.4), 2.4)          # a forearm, out of the cloak
    limbs.append(arm)
    K.splay(arm, a, 5.0)
    leg = shape(f"Stride{k}", "Core" and mask, [P(6.0, -60.0), P(16.0, -66.0), P(24.0, -74.0), P(22.0, -82.0), P(25.0, -87.4), P(13.0, -88.0), P(13.0, -80.0), P(9.0, -72.0), P(3.0, -68.0)], (1.7, 1.4), 2.4)
    limbs.append(leg)
    K.splay(leg, a, 7.0)
    prisms += K.plates(mane, (0.20, 0.32, 0.44, 0.55), (0.6, 2.0, 4.2)) + K.plates(arm, (0.18, 0.34), (0.6, 2.0, 4.0))
membranes += [K.web("Blaze0", "Blaze1", 3, every=2.0)]
for k in range(N):
    for part in (f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
    membranes.append(K.web(f"Lamp{k}", f"Iris{k}", 2, every=1.6))
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.8)
K.round_out(membranes, ["WebBlaze0Blaze1"], 1.4)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Iris{k}", "Blaze{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one stalk at a time.", grow=[("stream", "Pad{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the lip, folded back.", grow=[("blade", "Pad{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more cloak.", grow=[("prop", "Pad{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole cliff.", grow=[("thread", "Pad{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Theropithecus",
    "premise": "A monkey in a great cloak of hair, sitting in the grass, with the shape of an hourglass open on its chest. It is eating the lawn.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Theropithecus gelada (gelada)", "kept": ["a mane like a cloak", "an hourglass on the chest", "a dark face with a long muzzle"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 2.4, "feel": "Shuffles along without getting up."},
}
