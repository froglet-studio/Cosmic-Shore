"""The Murex: the Venus comb, a snail that lives in a fish skeleton of its own making.

THE REAL ANIMAL (Murex pecten): over a hundred spines, in three rows, down a siphon far longer than the shell. They keep it from sinking in the mud and from being eaten.
THE HYPERSEA'S: N = 2, seen from above, spire first. A small round whorled shell, and behind it a long straight tube with a comb of long curved spines down each side.

PRISMS: 2 on the shell a side (4) + 4 along the tube a side (8) + 1 sting = 13.
MOTION (science): it creeps. The comb shivers a little at the ends.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 122.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -40.0], [0, 0, -81.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

SHIVER = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.3, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 9.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    tip = rib(f"Spire{k}", None, [P(1.6, 10.4), P(8.6, 9.4), P(8.8, 12.6), P(5.6, 13.6), P(5.8, 16.6), P(3.0, 17.6), P(3.0, 20.4), P(0.3, 24.0)], (2.0, 1.2), 1.5)          # a stepped spire
    whorl = rib(f"Side{k}", None, [P(1.6, 10.4), P(12.0, 7.4), P(18.4, -1.0), P(18.6, -9.0), P(13.0, -19.0), P(5.6, -27.0), P(3.6, -34.0), P(3.2, -70.0), P(2.4, -100.0), P(0.3, -111.0)], (2.4, 1.6), 2.0)          # the round shell runs into the tube
    limbs += [tip, whorl]
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", whorl, a, (6.0, -1.0, -8.0, -15.0, -23.0)[j] - S, 0.85, (1.4, 1.4), 2.6))
    limbs.append(rib(f"Mouth{k}", "Core", [[0, 0, 3.0 - S], P(6.0, 1.0), P(9.4, -6.0), P(7.4, -14.0), P(2.6, -22.0), P(1.2, -40.0), P(1.0, -96.0)], (2.4, 1.6), 2.4))          # the opening
    for j in range(4):          # spines on the shoulder of the shell
        q = K.along(whorl, 0.09 + 0.055 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = (15.0, 22.0, 26.0, 28.0)[j]
        d = (0.75, 0.42, 0.14, -0.10)[j]
        limbs.append(rib(f"Quill{k}_{j}", f"Side{k}", [q, P(r0 + 0.5 * L * math.cos(d), z0 + 0.5 * L * math.sin(d) - 0.6), P(r0 + L * math.cos(d), z0 + L * math.sin(d) + 4.6)], (2.4, 0.4), 3.2, sway=SHIVER))
    for j in range(15):          # and the comb: long ones and short ones by turns
        z = -21.0 - 6.0 * j
        ts = min(range(41), key=lambda i: abs(K.along(whorl, i / 40.0)[0][2] + S - z)) / 40.0
        q = K.along(whorl, ts)[0]
        r0 = K.rz(q)[0]
        z = q[2] + S
        L = (36.0 - 1.3 * j) * (1.0 if j % 2 == 0 else 0.72)
        limbs.append(rib(f"Tine{k}_{j}", f"Side{k}", [q, P(r0 + 0.35 * L, z - 1.6), P(r0 + 0.72 * L, z + 0.6), P(r0 + L, z + 6.0)], (2.4, 0.4), 4.2, sway=SHIVER))
    prisms += K.plates(whorl, (0.18, 0.28), (0.5, 1.9, 4.2)) + K.plates(whorl, (0.52, 0.64, 0.76, 0.87), (0.5, 1.6, 4.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Spire0", "Spire1", 2)]
prisms.append(K.sting(tail, -LONG - 8.6, 5.0))
SKIN = ["Mouth{k}"] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Tine{{k}}_{j}" for j in range(15)]
FORMS = {
    "Time": K.form(limbs, N, "a comb, and nobody's hair to do.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "please do not pick it up.", grow=[("blade", "Quill{k}_2", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Quill{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "there is a snail in here somewhere.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "the shell went by. This is still the shell.", grow=[("thread", "Quill{k}_3", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Murex",
    "premise": "It grew a hundred spines so that it could sit down in peace.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Venus comb murex (Murex pecten)", "kept": ["a long tube with a comb of curved spines down each side", "a small round whorled shell", "a stepped spire"],
              "changed": ["no up: two combs, not three", "a sting at the end of the tube"], "vessel": "no hull is a comb"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "Slowly. Everything here catches on something."},
}
