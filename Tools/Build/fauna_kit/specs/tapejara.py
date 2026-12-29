"""The Tapejara: a flying reptile that is mostly the sail on its own head.

THE REAL ANIMAL (Tapejara navigans, now Tupandactylus): a small body from the salt lagoons of Brazil, a short beak that turns down, and over it a crest taller than the skull is long. A bony mast stood at the front, a long spar went out behind, and a sheet of skin was stretched between. It flew with this. In wind.
THE HYPERSEA'S: N = 2. In one plane, the crest, a tall thin mast over the beak, a long spar out behind the head, and the curved sail between them, rayed like a fan. In the other, two long narrow wings bent at the wrist and two small feet.

PRISMS: 1 on the mast, 1 on the sail and 1 on the spar a side (6) + 2 on each wing (4) + 1 sting = 11.
MOTION (science): long soaring beats. The sail steers, or the wind does. It has not been settled.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

SOAR = {"dir": [0, 1, 0], "amp": 11.0, "waves": 0.3, "pow": 1.5}
LUFF = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.6, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the wings, the feet and the width of the body
    face = rib(f"Face{k}", None, [P(1.8, 12.4), P(5.8, 9.0), P(6.6, 15.0), P(4.4, 22.0), P(3.0, 29.0), P(0.3, 35.6)], (2.1, 1.4), 2.4)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.34)[0]] + [P(*q) for q in loop(4.0, 14.0, 1.5, 1.7, 8)], (1.4, 1.4), 1.2))
    mast = rib(f"Mast{k}", f"Face{k}", [K.along(face, 0.66)[0], P(14.0, 23.0), P(26.0, 17.0), P(37.0, 3.0)], (3.0, 0.7), 3.2, sway=LUFF)          # the mast
    spar = rib(f"Spar{k}", f"Face{k}", [K.along(face, 0.16)[0], P(10.0, -4.0), P(14.0, -15.0), P(21.0, -31.0)], (2.4, 0.7), 3.2, sway=LUFF)          # the spar behind
    limbs += [mast, spar]
    rays = []
    for j, (t, m, e) in enumerate(((0.50, (21.0, 9.0), (37.0, -8.0)), (0.36, (18.0, 1.0), (33.0, -18.0)), (0.25, (14.0, -3.0), (27.0, -25.0)))):          # the sail between
        rays.append(rib(f"Sail{k}_{j}", f"Face{k}", [K.along(face, t)[0], P(*m), P(*e)], (1.2, 0.6), 4.2, sway=dict(LUFF, phase=0.5 * j)))
    limbs += rays
    sheet = [mast] + rays + [spar]
    for j in range(4):
        membranes.append(K.web(sheet[j], sheet[j + 1], 3))
    prisms += K.plates(mast, (0.88,), (0.5, 1.9, 4.6)) + K.plates(rays[1], (0.74,), (0.5, 1.9, 4.4)) + K.plates(spar, (0.70,), (0.5, 1.9, 4.4))
    side = rib(f"Side{k}", None, [P(1.8, 12.4), P(3.0, 2.0), P(5.0, -12.0), P(5.0, -28.0), P(3.0, -44.0), P(1.2, -58.0)], (2.0, 1.4), 3.0)
    flank = rib(f"Case{k}", None, [Q(1.8, 12.4), Q(4.6, 2.0), Q(6.6, -12.0), Q(5.4, -30.0), Q(1.8, -52.0)], (1.9, 1.4), 3.4)
    limbs += [side, flank]
    arm = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.24)[0], Q(17.0, -14.0), Q(31.0, 3.0), Q(46.0, -4.0), Q(62.0, -18.0), Q(76.0, -40.0)], (2.8, 0.8), 3.2, sway=SOAR)
    limbs.append(arm)
    limbs += [rib(f"Claw{k}_{i}", f"Fore{k}", [K.along(arm, 0.40)[0], Q(30.0 + 4.0 * i, 10.0)], (1.2, 0.4), 3.0, sway=SOAR) for i in range(2)]
    edge = rib(f"Fan{k}", f"Case{k}", [K.along(flank, 0.72)[0], Q(18.0, -36.0), Q(36.0, -27.0), Q(56.0, -28.0), Q(76.0, -40.0)], (1.1, 0.7), 4.4, sway=SOAR)
    limbs.append(edge)
    membranes.append(K.web(arm, edge, 5))
    prisms += K.plates(arm, (0.52, 0.72), (0.5, 1.9, 4.8))
    foot = rib(f"Heel{k}", f"Case{k}", [K.along(flank, 0.92)[0], Q(6.0, -60.0), Q(9.0, -72.0)], (1.6, 0.5), 3.2)
    limbs.append(foot)
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Fan{k}", "Claw{k}_0", "Claw{k}_1", "Heel{k}"] + [f"Sail{{k}}_{j}" for j in (0, 2)]
FORMS = {
    "Time": K.form(limbs, N, "the lagoon has gone. The sail is still arriving.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the mast is sharper than the beak.", grow=[("blade", "Mast{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Spar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the sail has filled.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the wind has it now.", grow=[("thread", "Mast{k}", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Tapejara",
    "premise": "It is mostly the sail on its own head. It flies with this. In wind.",
    "role": "predator",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tapejara (Tapejara navigans, now Tupandactylus)", "kept": ["a sail on the head between a mast and a long spar", "long wings bent at the wrist", "a short beak"],
              "changed": ["a sail on both sides, because there is no up", "a sting between the feet"], "vessel": "no hull hangs its sail off its nose"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 17.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Soar. Luff. Let the wind argue."},
}
