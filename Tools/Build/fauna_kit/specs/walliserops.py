"""The Walliserops: a ribbed oval trilobite with spines curving back from every rib, and out of the front of its face a long handle with a three-pronged fork on the end.

THE REAL ANIMAL (Walliserops trifurcatus): four hundred million years old, and the fork was probably for flipping rivals over.
THE HYPERSEA'S: N = 2, seen from above. The Trilobite is the plain one.

PRISMS: 3 on the rim and 1 on the last spine a side, + 1 sting = 9.
MOTION (science): it creeps; the ribs ripple from back to front and the fork is held steady.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
FORE = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -37.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

RIB = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.6, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    grip = rib(f"Grip{k}", None, [P(1.9, 10.4), P(1.1, 13.0), P(1.0, 16.0), P(1.2, 18.6)], (1.4, 1.1), 1.5)          # the handle, out through the crystal
    limbs.append(grip)
    for j in range(3):          # rungs across the handle
        limbs.append(rib(f"Rung{k}_{j}", f"Grip{k}", [K.along(grip, 0.36 + 0.22 * j)[0], [0, 0, K.along(grip, 0.36 + 0.22 * j)[0][2] - 0.2]], (1.0, 1.0), 0.8))
    limbs.append(rib(f"Prong{k}", f"Grip{k}", [P(1.2, 18.6), P(4.6, 19.2), P(7.2, 21.6), P(7.8, 25.6), P(6.6, 29.2), P(5.6, 25.0), P(3.9, 22.2), P(1.0, 21.6)], (1.4, 0.9), 1.5))
    limbs.append(rib(f"Tine{k}", f"Grip{k}", [P(1.2, 18.6), P(1.1, 23.0), P(0.9, 27.0), P(0.2, 30.6)], (1.3, 0.7), 1.6))
    brim = rib(f"Brim{k}", None, [P(1.9, 10.4), P(7.0, 9.4), P(12.6, 5.4), P(15.6, -1.6), P(16.6, -10.0), P(18.6, -20.0)], (2.0, 1.0), 1.9)          # the front shield, drawn back to a spine
    hem = rib(f"Hem{k}", f"Brim{k}", [K.along(brim, 0.72)[0], P(12.4, -7.0), P(6.6, -7.4), P(0.3, -7.0)], (1.4, 1.0), 1.7)
    dome = rib(f"Dome{k}", f"Hem{k}", [K.along(hem, 0.74)[0], P(4.8, -1.0), P(4.6, 4.4), P(2.4, 7.4), P(0.3, 8.0)], (1.6, 1.8), 1.6)
    limbs += [brim, hem, dome]
    limbs.append(rib(f"Lamp{k}", f"Dome{k}", [K.along(dome, 0.30)[0]] + [P(*q) for q in loop(8.4, 0.0, 1.8, 2.4, 10)], (2.0, 2.4), 1.2))
    for j in range(9):          # the ribs, each running on into a curved spine
        z = -9.6 - 3.7 * j
        w = 13.4 * math.sqrt(max(0.10, 1 - (j / 10.4) ** 2.2))
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.3, z), P(3.9, z + 0.6), P(4.5, z - 0.3), P(0.72 * w, z - 0.2), P(w, z - 2.0), P(w + 4.6 - 0.1 * j, z - 7.4 - 0.5 * j)], (1.6 if j < 8 else 1.9, 0.6), 2.1, sway=dict(RIB, phase=-0.5 * j)))
    prisms += [p for j in (1, 4, 7) for p in K.plates(K.find(limbs, f"Hoop{k}_{j}"), (0.62,), (0.5, 1.6, 3.2))] + K.plates(brim, (0.60,), (0.5, 1.6, 3.4))
membranes += [K.web("Brim0", "Brim1", 2), K.web("Dome0", "Dome1", 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Hoop{{k}}_{j}" for j in range(0, 9, 2)] + [f"Rung{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "four hundred million years at a walking pace.", grow=[("stream", "Brim{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "fork first, questions after.", grow=[("blade", "Hoop{k}_4", 0.8, (1.0, 0.0, -0.3), 5.0)], thorns=["Brim{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a paving stone at a dinner party.", grow=[("prop", "Hoop{k}_4", 0.8, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the last guest, still holding the cutlery.", grow=[("thread", "Brim{k}", 0.8, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Walliserops",
    "premise": "It came to dinner four hundred million years early and brought its own fork.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 19.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Trident trilobite (Walliserops trifurcatus)", "kept": ["a three-pronged fork on a handle", "ribs that end in curved spines", "tall eyes"],
              "changed": ["no up: two faces the same", "a sting behind the last rib"], "vessel": "no hull carries a fork"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Slow and level with a long reach in front. Get the fork under it and lift."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
