"""The MoleCricket: a velvet barrel of a neck shield, two broad toothed spades in front, a soft tapering body and two long feelers behind.

THE REAL ANIMAL (Gryllotalpa gryllotalpa): it digs a burrow shaped like a horn and sings from the narrow end, and the ground does the rest.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 1 on the shield, 3 on the bands a side, + 1 sting = 9.
MOTION (science): the spades push apart, the body follows through.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

DIG = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 6.6), P(1.8, 6.0), P(3.2, 3.4), P(3.8, 0.4), P(3.4, -2.2), P(0.4, -2.8)], (1.2, 1.0), 1.4)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.64)[0]] + [P(*q) for q in loop(2.7, 2.0, 0.7, 0.9, 7)], (1.2, 1.2), 0.8)
    feel = rib(f"Feel{k}", f"Face{k}", [K.along(face, 0.50)[0], P(3.4, 8.0), P(4.6, 10.6), P(5.4, 12.2)], (0.9, 0.4), 1.6)
    limbs += [face, lamp, feel]
    shield = rib(f"Shield{k}", "Core", [P(0.4, -3.4), P(4.0, -3.4), P(6.4, -5.4), P(7.2, -9.4), P(6.8, -13.6), P(4.6, -16.2), P(0.4, -16.8)], (1.4, 1.1), 1.8)
    limbs.append(shield)
    spade = rib(f"Spade{k}", f"Shield{k}", [K.along(shield, 0.34)[0], P(7.4, -3.0), P(7.6, 0.6), P(7.0, 4.8), P(8.6, 8.4), P(12.2, 8.0), P(14.4, 4.2), P(14.4, -1.4), P(12.4, -6.4), P(9.6, -9.6), P(7.0, -9.8)], (1.5, 1.2), 1.7, sway=DIG)
    limbs.append(spade)
    for j, (r, z) in enumerate([(7.6, 11.6), (11.8, 11.8), (15.8, 9.0), (17.6, 4.2)]):          # four blunt teeth on its edge
        t = (0.40, 0.49, 0.57, 0.65)[j]
        q, w = K.along(spade, t)[0], K.along(spade, t + 0.06)[0]
        limbs.append(rib(f"Tooth{k}_{j}", f"Spade{k}", [q, P(r, z), P(r + 0.8, z - 1.2), w], (1.2, 1.0), 1.4, sway=DIG))
    pane = rib(f"Pane{k}", "Core", [P(0.6, -17.2), P(4.6, -17.2), P(5.8, -20.6), P(5.0, -26.0), P(2.6, -29.0), P(0.8, -27.0)], (1.1, 0.9), 1.8)
    limbs.append(pane)
    limbs.append(rib(f"Vein{k}", f"Pane{k}", [K.along(pane, 0.20)[0], P(3.6, -21.4), P(2.4, -26.6)], (0.7, 0.5), 1.8))
    for j in range(8):
        z, r = -20.0 - 3.2 * j, (6.2, 6.6, 6.8, 6.7, 6.3, 5.6, 4.6, 3.4)[j]
        limbs.append(rib(f"Band{k}_{j}", "Core", [P(0.4, z), P(r * 0.7, z - 0.1), P(r, z - 1.0), P(r + 0.2, z - 2.4), P(r * 0.7, z - 2.2), P(0.4, z - 2.2)], (1.0, 0.9), 2.2))
    limbs += K.leg(f"Mid{k}", shield, 0.72, [(10.4, -14.6), (14.0, -13.6), (17.6, -16.4)], a, wide=1.1, sway=HIND)
    limbs += K.leg(f"Hind{k}", K.find(limbs, f"Band{k}_0"), 0.50, [(10.4, -20.4), (15.4, -24.0), (16.2, -32.6)], a, wide=1.7, sway=FORE)
    lash = rib(f"Lash{k}", "Core", [P(0.6, -LONG + 0.6), P(3.4, -LONG - 4.0), P(6.4, -LONG - 9.4), P(8.0, -LONG - 14.4)], (1.0, 0.3), 1.8)
    limbs.append(lash)
    prisms += K.plates(shield, (0.52,), (0.5, 1.6, 3.4)) + [p for j in (1, 3, 5) for p in K.plates(K.find(limbs, f"Band{k}_{j}"), (0.50,), (0.5, 1.5, 3.0))]
membranes += [K.web("Face0", "Face1", 3), K.web("Shield0", "Shield1", 4)] + [K.web(f"Band0_{j}", f"Band1_{j}", 2) for j in range(8)]
prisms.append(K.sting(tail, -LONG - 11.0, 5.0))
K.stout_all(["Hind#", "Mid#", "Spade#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Face{k}", "Lamp{k}", "Feel{k}", "Shield{k}", "Spade{k}", "Pane{k}", "Vein{k}", "Lash{k}"] + [f"Band{{k}}_{j}" for j in range(8)] + [f"Tooth{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "gone down before the dust lands.", grow=[("stream", "Band{k}_6", 0.5, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "two spades, and a reason to use them on you.", grow=[("blade", "Band{k}_2", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Hind{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a chamber under the roots, packed with eggs.", grow=[("prop", "Band{k}_3", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "one note, all night, out of a hole in the ground.", grow=[("thread", "Feel{k}", 0.6, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "MoleCricket",
    "premise": "A barrel of a neck shield, two broad toothed spades in front, a soft tapering body and two long feelers behind.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "European mole cricket (Gryllotalpa gryllotalpa)", "kept": ["the toothed spades", "the barrel shield", "the feelers behind"],
              "changed": ["no up: two faces the same", "a sting between the hind feelers"], "vessel": "no hull digs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "It shoulders its way: push, push, through."},
}
