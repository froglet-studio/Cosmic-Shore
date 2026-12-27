"""The Callithrix: hearing things.

THE REAL ANIMAL (Callithrix jacchus): the common marmoset of Brazil, a monkey that weighs less than an apple. It has a white
blaze on its forehead, a great fan of white hair standing out from each ear, claws where other monkeys have nails, and a long
tail in rings. It gnaws a hole in a tree and waits for the gum to run. It nearly always has twins, and the father carries them.

THE HYPERSEA'S: N = 2, one marmoset from in front, sitting on a bough with its hands on it: the fans at both ears, the heart
on the blaze, and the ringed tail hanging straight down with the sting at the end of it.

PRISMS: 1 on each fan (2) + 3 down each side (6) + 2 on the rings each side (4) + 1 sting = 13.
MOTION (science): the fans tremble; the head tips to listen.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 126.0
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


FAN = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.3, "pow": 1.4}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 2.2), P(11.4, -0.4), P(15.0, -6.0), P(15.4, -13.0), P(12.0, -20.0), P(6.6, -24.0), P(0.5, -25.4)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.6), P(4.0, -5.0), P(9.0, -4.8), P(11.0, -9.6), P(9.0, -14.6), P(6.0, -19.0), P(0.5, -21.0)], (1.6, 1.4), 2.4, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.6))
    tuft = shape(f"Fan{k}", head, [P(13.6, -3.0), P(18.0, 4.0), P(22.4, 8.4), P(23.6, 3.0), P(30.0, 5.0), P(28.0, -1.6), P(34.6, -3.0), P(29.6, -7.6), P(34.0, -13.0), P(27.0, -13.6), P(27.6, -20.0), P(21.0, -16.4), P(15.4, -13.0)], (1.6, 1.3), 1.8, sway=FAN)          # the fan of hair at the ear
    limbs.append(tuft)
    K.splay(tuft, a, 5.0)
    limbs.append(ring(f"Lamp{k}", mask, 6.0, -9.4, 2.7, a, (1.6, 1.6)))
    limbs.append(ring(f"Iris{k}", mask, 6.0, -9.4, 1.0, a, (1.2, 1.2), step=0.8))
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, -12.6)), P(1.6, -13.4), P(2.6, -16.4), P(1.8, -19.0), P(0.5, -19.6)], (1.6, 1.3), 1.8))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -24.0)), P(9.0, -24.6), P(14.0, -29.0), P(15.0, -38.0), P(18.0, -48.0), P(17.0, -57.0), P(10.0, -62.0), P(0.5, -63.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(13.0, -27.0), P(20.0, -31.0), P(25.6, -41.0), P(24.0, -52.0), P(22.0, -61.0), P(24.4, -68.0), P(17.6, -69.0), P(17.0, -60.0), P(19.0, -51.0), P(19.6, -42.0), P(14.0, -35.0)], (1.6, 1.3), 2.4)          # an arm down, the hand on the bough
    limbs.append(arm)
    K.splay(arm, a, 5.0)
    leg = shape(f"Stride{k}", side, [P(7.0, -50.0), P(13.0, -52.0), P(14.6, -59.0), P(12.0, -66.0), P(14.0, -69.6), P(5.0, -69.6), P(5.6, -62.0), P(4.4, -55.0)], (1.6, 1.3), 2.2)
    limbs.append(leg)
    K.splay(leg, a, 7.0)
    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -68.0)), P(14.0, -67.6), P(30.0, -69.0), P(44.0, -67.0), P(56.0, -64.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -74.0)), P(14.0, -74.0), P(30.0, -74.6), P(44.0, -71.6), P(56.0, -64.4)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.4))
    for j in range(6):          # the rings of the tail
        z = -77.0 - 7.4 * j
        w = 3.8 if j < 5 else 3.2
        limbs.append(rib(f"Band{k}_{j}", "Core", [near(core, P(0.0, z)), P(w * 0.8, z - 0.4), P(w, z - 2.2), P(w * 0.8, z - 4.0), P(0.5, z - 4.6)], (1.6, 1.4), 1.6))
    prisms += K.plates(tuft, (0.74,), (0.6, 2.0, 4.0)) + K.plates(side, (0.34, 0.48), (0.6, 2.0, 4.2)) + K.plates(arm, (0.22,), (0.6, 2.0, 4.0)) + K.plates(K.find(limbs, f"Band{k}_1"), (0.5,), (0.6, 2.0, 3.4)) + K.plates(K.find(limbs, f"Band{k}_4"), (0.5,), (0.6, 2.0, 3.4))
membranes += [K.web("Side0", "Side1", 5, every=3.4), K.web("Blaze0", "Blaze1", 3, every=2.0)] + [K.web(f"Band0_{j}", f"Band1_{j}", 3, every=1.8) for j in range(6)]
for k in range(N):
    for part in (f"Fan{k}", f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
    membranes.append(K.web(f"Lamp{k}", f"Iris{k}", 2, every=1.6))
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
K.round_out(membranes, ["WebBlaze0Blaze1"], 1.4)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Iris{k}", "Blaze{k}", "Fan{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a listen at a time.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "claws, where the others have nails.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "twins, and it carries both.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears wider.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Callithrix",
    "premise": "A very small monkey on a bough, with a great white fan of hair at each ear and a tail in rings. It heard you some time ago.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Callithrix jacchus (common marmoset)", "kept": ["a fan of hair at each ear", "a tail in rings, hanging straight down", "a small dark face"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 38.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.6, "feel": "Quick, small, and listening."},
}
