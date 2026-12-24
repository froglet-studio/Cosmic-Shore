"""The Anomalocaris: the first great hunter, all flaps and two barbed arms.

THE REAL ANIMAL (Anomalocaris, half a billion years ago): two jointed arms in front, curled down and barbed inside, two globes of sight on short stalks,
a long body with a row of overlapping flaps on each side, widest a third of the way back, and a tail of three raised pairs of blades.
THE HYPERSEA'S: N = 2, seen from above. It flies by the flaps alone.

PRISMS: 5 down the core + 1 on each arm (2) + 3 on the flaps of each side (6) + 1 on each sight stalk (2) + 1 sting = 16.
MOTION (science): one wave runs down the flaps from front to back, both sides together, and carries the body forward.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, FLAPS = 2, 86.0, 7
FLEX = {"dir": [0, 1, 0], "amp": 2.0, "waves": 0.4, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(2.0, 0.8), design="core", step=4.0, sway=FLEX)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.15), design="spar", step=4.4, sway=FLEX)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.22, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(9.0, -9.0), P(10.6, -3.0), P(7.0, 4.0), P(0.4, 6.4)], girth=(1.1, 0.8), design="rib", section=2, step=2.8)
    grip = {"dir": "radial", "amp": 1.6, "waves": 0.2}
    arm = K.grown(f"Arm{k}", f"Face{k}", [K.along(face, 0.70)[0], P(10.0, 9.0), P(15.0, 17.0), P(20.6, 20.6), P(25.0, 16.0), P(24.6, 9.0), P(20.6, 4.6)], girth=(1.4, 0.3), design="spar", section=2, step=3.4, sway=grip)
    barbs = K.grown(f"Barbs{k}", f"Face{k}", [K.along(face, 0.84)[0], P(6.6, 11.0), P(9.6, 15.6), P(16.6, 12.0), P(13.8, 18.0), P(18.6, 12.4), P(19.8, 17.0), P(20.0, 10.6), P(22.4, 11.6), P(20.6, 4.6)], girth=(0.8, 0.3), design="spar", section=2, step=3.4, sway=grip)
    limbs += [face, arm, barbs]
    membranes.append(K.web(arm, barbs, 2))
    stalk = K.grown(f"Stalk{k}", "Core", [P(0.8, -7.0), P(11.0, -8.4), P(16.0, -6.4)], girth=(1.0, 0.8), design="spar", section=2, step=3.2)
    bead = K.grown(f"Bead{k}", f"Stalk{k}", [P(16.0, -6.4), P(18.0, -9.8), P(21.8, -9.0), P(22.6, -5.0), P(19.6, -2.4), P(16.4, -4.6)], girth=(1.6, 1.6), design="rib", section=2, step=2.8)
    limbs += [stalk, bead]
    prisms += K.plates(stalk, (0.46,), (0.6, 2.0, 3.8))
    for j in range(FLAPS):                                                                       # a flap: two edges that meet in a swept point
        t = j / (FLAPS - 1)
        z = -13.0 - 10.0 * j
        r = 27.0 * math.sin(math.pi * (0.28 + 0.62 * t)) ** 1.1
        wave = {"dir": [0, 1, 0], "amp": 5.6, "waves": 0.15, "phase": -0.85 * j}
        tip = P(r, z - 12.0 - 3.0 * t)
        limbs.append(K.grown(f"Flap{k}_{j}", "Core", [P(0.8, z), P(0.50 * r, z + 0.4), P(0.86 * r, z - 3.0), tip], girth=(1.3, 0.5), design="rib", section=2, step=4.6, sway=wave))
        limbs.append(K.grown(f"Hem{k}_{j}", "Core", [P(0.8, z - 8.8), P(0.46 * r, z - 10.2), P(0.80 * r, z - 11.8 - 1.5 * t), tip], girth=(0.6, 0.3), design="rib", section=2, step=5.2, sway=wave))
        membranes.append(K.web(f"Flap{k}_{j}", f"Hem{k}_{j}", 2))
        if j in (1, 3, 5):
            prisms += K.plates(K.find(limbs, f"Flap{k}_{j}"), (0.58,), (0.6, 2.4, 5.0))
    for j, (r, back, h) in enumerate(((22.0, 12.0, 0.5), (15.0, 20.0, 0.8))):                    # the tail: raised blades
        z = -LONG + 6.0 - 0.6 * j
        blade = K.grown(f"Vane{k}_{j}", "Core", [P(0.8, z), U(0.5 * r, z - 0.2 * back, h), U(r, z - back, h)], girth=(1.6, 0.4), design="rib", section=2, step=4.0, sway=FLEX)
        under = K.grown(f"Edge{k}_{j}", "Core", [P(0.8, z - 5.0), U(0.42 * r, z - 5.0 - 0.45 * back, h), U(r, z - back, h)], girth=(0.7, 0.3), design="rib", section=2, step=5.0, sway=FLEX)
        limbs += [blade, under]
        membranes.append(K.web(blade, under, 2))
membranes += [K.web("Face0", "Face1", 3)]
prisms += K.plates(core, tuple(0.16 + 0.165 * j for j in range(5)) , (0.7, 6.0, 6.0))
prisms.append(K.sting(pith, -LONG - 29.6, 6.0))
HEMS = [f"Hem{{k}}_{j}" for j in range(FLAPS)] + ["Edge{k}_0", "Edge{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "one long wave: ribbons off the tail.", grow=[("stream", "Vane{k}_0", 0.96, (0.6, 0.0, -1.0), 42.0)]),
    "Charge": K.form(limbs, N, "the arms open.", grow=[("blade", "Bead{k}", 0.4, (1.0, 0.0, 0.2), 14.0)], thorns=["Arm{k}"], bare=["Bead{k}", "Stalk{k}", "Barbs{k}"] + HEMS + [f"Flap{{k}}_{j}" for j in range(FLAPS)]),
    "Mass": K.form(limbs, N, "the biggest thing there had ever been.", grow=[("prop", "Vane{k}_0", 0.5, (1.0, 0.0, 0.0), 9.0)], bare=HEMS),
    "Space": K.form(limbs, N, "an empty sea, all its own.", grow=[("thread", "Vane{k}_1", 0.96, (0.4, 0.0, -1.0), 46.0)]),
}
SPEC = {
    "species": "Anomalocaris",
    "premise": "The first great hunter, all flaps and two barbed arms. When it was made there was nothing yet to be afraid of but it.",
    "role": "predator", "symmetry": N, "lead": 23.0, "sway_hz": 0.6, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Anomalocaris (the radiodonts)", "kept": ["two barbed arms curled in front", "sight on short stalks", "a row of overlapping flaps", "a fan of raised tail blades"],
              "changed": ["seven flaps a side"], "vessel": "no hull rows"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 5.0, "feel": "Let the wave carry you. Close the arms at the end."},
}
