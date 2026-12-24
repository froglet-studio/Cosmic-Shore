"""The Glaucus: a blue dragon the length of a thumb, all fans.

THE REAL ANIMAL (Glaucus atlanticus, the blue dragon sea slug): a tapering body that floats upside down, and three pairs of short arms that each end in a
fan of long pointed fingers, the first pair the greatest, the last the least, and a long whip of a tail.
THE HYPERSEA'S: N = 2, seen from above. Every finger is a blade and every fan is open.

PRISMS: 5 down the core + 2 on each front arm (4) + 1 on each middle arm (2) + 1 on each back arm (2) + 1 sting = 14.
MOTION (science): it drifts: the fans open and close slowly, one pair after another.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
FLEX = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.5, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.25, 0.5, 0.75, 1.0)], girth=(2.0, 0.8), design="core", step=4.0, sway=FLEX)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 32.0]], girth=(0.8, 0.15), design="spar", step=4.4, sway=FLEX)
limbs, membranes, prisms = [], [], []
OUT = [(1.2, -2.6), (6.0, -7.0), (8.4, -16.0), (9.6, -26.0), (7.4, -40.0), (6.6, -52.0), (4.8, -66.0), (3.2, -82.0), (0.8, -LONG - 8.0)]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(5.4, -5.0), P(5.8, 0.6), P(3.6, 5.4), P(0.4, 7.0)], girth=(1.0, 0.7), design="rib", section=2, step=2.8)
    feeler = K.grown(f"Feeler{k}", f"Face{k}", [K.along(face, 0.70)[0], P(6.6, 8.4), P(10.0, 12.0)], girth=(1.6, 0.4), design="spar", section=2, step=2.8)
    side = K.grown(f"Side{k}", None, [P(*q) for q in OUT], girth=(1.1, 0.5), design="rib", section=2, step=4.0, sway=FLEX)
    dome = K.grown(f"Dome{k}", "Core", [Q(0.8, -4.0), Q(6.6, -14.0), Q(7.4, -28.0), Q(4.6, -56.0), Q(0.8, -LONG + 0.6)], girth=(0.7, 0.4), design="rib", section=2, step=5.0, sway=FLEX)
    limbs += [face, feeler, side, dome]
    for j, (z0, arm, fan, n, turn) in enumerate(((-20.0, 20.0, 33.0, 9, 0.06), (-45.0, 14.0, 24.0, 7, -0.22), (-66.0, 9.0, 16.0, 5, -0.45))):
        beat = {"dir": [1, 0, 0], "amp": 3.4, "waves": 0.2, "phase": -1.1 * j}
        d = lambda q, turn=turn: (math.cos(q + turn), math.sin(q + turn))                        # out along the arm, and forward
        c0 = d(0.0)
        hub = (arm * c0[0], z0 + arm * c0[1])
        limb = K.grown(f"Arm{k}_{j}", "Core", [P(0.8, z0), U(0.5 * hub[0], 0.5 * (z0 + hub[1]) - 1.0), U(*hub)], girth=(5.0 - 0.9 * j, 4.0 - 0.8 * j), design="spar", section=2, step=3.4, sway=beat)
        limbs.append(limb)
        for i in range(n):                                                                       # the fan: long in the middle, short at its ends
            u = 2.0 * i / (n - 1) - 1.0
            q = d(1.12 * u)
            L = fan * (1.0 - 0.42 * u * u)
            bend = 0.10 * L
            limbs.append(K.grown(f"Ray{k}_{j}_{i}", f"Arm{k}_{j}", [U(*hub), U(hub[0] + 0.52 * L * q[0], hub[1] + 0.52 * L * q[1] - 0.2 * bend), U(hub[0] + L * q[0], hub[1] + L * q[1] - bend)], girth=(2.7 - 0.5 * j, 0.1), design="spar", section=2, step=5.0, sway=beat))
        if j == 0:
            prisms += K.plates(K.find(limbs, f"Ray{k}_0_2"), (0.42,), (0.6, 2.0, 5.0)) + K.plates(K.find(limbs, f"Ray{k}_0_6"), (0.42,), (0.6, 2.0, 5.0))
        else:
            prisms += K.plates(K.find(limbs, f"Ray{k}_{j}_{n // 2}"), (0.42,), (0.6, 2.0, 5.0))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3)]
prisms += K.plates(core, (0.15, 0.30, 0.46, 0.62, 0.78), (0.7, 5.0, 6.0))
prisms.append(K.sting(pith, -LONG - 31.6, 7.0))
RAYS = [f"Ray{{k}}_{j}_{i}" for j, n in enumerate((9, 7, 5)) for i in range(n)]
FORMS = {
    "Time": K.form(limbs, N, "on the current: ribbons from the fans.", grow=[("stream", "Ray{k}_0_4", 0.97, (0.8, 0.0, -0.8), 40.0)]),
    "Charge": K.form(limbs, N, "every finger stings.", grow=[("blade", "Feeler{k}", 0.6, (1.0, 0.0, 0.3), 12.0)], thorns=["Ray{k}_0_4"], bare=["Side{k}", "Dome{k}", "Arm{k}_0", "Arm{k}_1", "Arm{k}_2"] + RAYS),
    "Mass": K.form(limbs, N, "a dragon after all.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 8.0)], bare=RAYS),
    "Space": K.form(limbs, N, "a very long tail of thought.", grow=[("thread", "Feeler{k}", 0.96, (0.5, 0.0, 1.0), 46.0)]),
}
SPEC = {
    "species": "Glaucus",
    "premise": "A dragon the length of a thumb, all fans. It eats things that sting and keeps the sting.",
    "role": "predator", "symmetry": N, "lead": 13.0, "sway_hz": 0.35, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Glaucus atlanticus (the blue dragon)", "kept": ["three pairs of arms that end in fans of fingers", "each pair smaller than the last", "a long whip of a tail"],
              "changed": ["the fingers are blades"], "vessel": "no hull has hands"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "feel": "Drift. Open every hand at once."},
}
