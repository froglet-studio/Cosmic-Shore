"""The Manis (the small pangolin; "Pangolin" is the colony): a long pine cone that walks. Rows of overlapping scales from its brow to the end of its tail.

THE REAL ANIMAL (Manis): a small cone of a head with a long thin tongue, a humped back, a tail as long and nearly as wide as the body, and every part
of it shingled in broad pointed scales. It walks on its hind limbs with two great digging claws folded.
THE HYPERSEA'S: N = 2, seen from above. The scales are the outline: each row is a limb with a pointed edge, and each row overlaps the next.

PRISMS: 9 scales down the core + 1 on each fore claw (2) + 2 on each edge of the tail (4) + 1 sting = 16.
MOTION (science): a slow roll from side to side, the tail level behind for balance.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, ROWS = 2, 104.0, 10
ROLL = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.6, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.25, 0.5, 0.75, 1.0)], girth=(1.9, 0.7), design="core", step=3.6, sway=ROLL)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.6, 0.15), design="spar", step=4.0)


def wide(t):
    """Half its width a share t of the way down: a neck, a broad back, a waist at the root of the tail, a wide tail that closes to a point."""
    trunk = 15.0 * math.sin(math.pi * min(1.0, 0.16 + t / 0.60)) ** 0.7 if t < 0.50 else 0.0
    tail = 12.5 * min(1.0, 1.9 * (1.03 - t)) ** 0.8
    return max(trunk, tail if t > 0.36 else 0.0, 5.0 if t < 0.1 else 0.0)


limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.22 * r)
    snout = K.grown(f"Snout{k}", None, [P(1.6, -2.5), P(5.6, -6.0), P(5.4, 1.0), P(3.0, 10.0), P(0.5, 17.0)], girth=(0.9, 0.5), design="rib", section=2, step=2.8)
    tongue = K.grown(f"Whip{k}", f"Snout{k}", [K.along(snout, 0.97)[0], P(0.5, 19.0), P(0.8, 21.5), P(2.0, 23.6)], girth=(0.4, 0.1), design="whip", step=2.4, sway={"dir": "radial", "amp": 0.8, "waves": 0.5})
    limbs += [snout, tongue]
    for j in range(ROWS):                                                                        # the shingles: each row steps out and back to a point
        t = 0.05 + 0.90 * j / (ROWS - 1)
        r, z, d = wide(t), -LONG * t, 9.4
        tip = P(r + 4.0, z - 1.55 * d)
        limbs.append(K.grown(f"Row{k}_{j}", "Core", [P(0.6, z), P(0.55 * r, z - 0.6), P(r, z - 3.0), P(r + 3.0, z - 0.85 * d), tip], girth=(0.9, 0.4), design="rib", section=2, step=3.8))
        limbs.append(K.grown(f"Hem{k}_{j}", "Core", [P(0.6, max(z - d, -LONG + 0.5)), P(0.5 * r, z - 1.02 * d), P(0.85 * r, z - 1.2 * d), tip], girth=(0.5, 0.3), design="rib", section=2, step=5.0))
    ridge = K.grown(f"Ridge{k}", "Core", [Q(0.8, -5.0)] + [Q(0.62 * wide(t), -LONG * t) for t in (0.12, 0.28, 0.44, 0.60, 0.80)] + [Q(0.8, -LONG)], girth=(0.6, 0.3), design="rib", section=2, step=4.4, sway=ROLL)
    limbs.append(ridge)
    membranes += [K.web(f"Row{k}_{j}", f"Hem{k}_{j}", 2) for j in range(ROWS)]
    claw = K.grown(f"Claw{k}", "Core", [P(0.8, -15.0), U(15.0, -9.0), U(22.0, -2.0), U(20.0, 6.0), U(14.0, 9.0)], girth=(1.6, 0.2), design="spar", section=2, step=2.6, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.3})
    hind = K.grown(f"Stride{k}", "Core", [P(0.8, -42.0), U(18.0, -40.0), U(24.0, -46.0), U(23.0, -54.0)], girth=(1.6, 0.5), design="spar", section=2, step=3.0, sway={"dir": [0, 0, 1], "amp": 2.0, "waves": 0.3, "phase": 1.5})
    limbs += [claw, hind]
    prisms += K.plates(claw, (0.40,), (0.6, 2.0, 4.4))
    for j in (6, 8):
        prisms += K.plates(K.find(limbs, f"Row{k}_{j}"), (0.80,), (0.6, 2.0, 4.6))
membranes += [K.web("Snout0", "Snout1", 4)]
prisms += K.plates(core, tuple(0.14 + 0.092 * i for i in range(9)), (0.7, 5.0, 6.4))
prisms.append(K.sting(pith, -LONG - 15.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "the unrolling: a ribbon off each fold of the tail.", grow=[("stream", "Row{k}_8", 0.96, (0.8, 0.0, -0.8), 38.0)]),
    "Charge": K.form(limbs, N, "every scale lifted.", grow=[("blade", "Stride{k}", 0.55, (1.0, 0.2, -0.4), 26.0)], thorns=["Row{k}_3"], bare=["Snout{k}", "Ridge{k}", "Row{k}_9", "Row{k}_7", "Row{k}_5"] + [f"Hem{{k}}_{j}" for j in range(ROWS)]),
    "Mass": K.form(limbs, N, "the ball that nothing opens.", grow=[("prop", "Row{k}_4", 0.7, (1.0, 0.0, 0.0), 14.0)], struts=[("Row{k}_5", 0.8, "Row{k}_6", 0.8)]),
    "Space": K.form(limbs, N, "a long way between ant hills.", grow=[("thread", "Claw{k}", 0.96, (0.9, 0.0, 0.8), 40.0), ("thread", "Row{k}_9", 0.9, (0.9, 0.0, -0.8), 42.0)]),
}
SPEC = {
    "species": "Manis",
    "premise": "A long pine cone that walks: scales from its brow to the end of its tail, two great claws and a tongue as thin as thread.",
    "role": "predator", "symmetry": N, "lead": 25.0, "sway_hz": 0.5, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Manidae (the pangolins)", "kept": ["overlapping pointed scales", "a tail as long and wide as the body", "digging claws", "the thread of a tongue"],
              "changed": ["scaled on both faces"], "vessel": "no hull is shingled"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 4.0, "feel": "Unhurried. Everything breaks on you."},
}
