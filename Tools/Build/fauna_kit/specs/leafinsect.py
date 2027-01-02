"""The Leaf Insect: a leaf that walks.

THE REAL ANIMAL (Phyllium): the body is flattened into a leaf with a midrib, veins and a browned edge; the limbs carry smaller leaves; it rocks as it walks, the way a
leaf does in a light wind.
THE HYPERSEA'S: N = 2, seen from above. One broad leaf with paired side veins and a nibbled margin, four small lobed limbs behind, two in front.

PRISMS: 5 down the midrib + 2 on each side's veins (4) + 1 on each of the two rear limbs a side (4) + 1 sting = 14.
MOTION (science): the whole leaf rocks.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

ROCK = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.2, "pow": 1.2}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -48.0], [0, 0, -74.0]], girth=(1.5, 0.6), design="core", step=3.8)
tail = K.grown("Tail", "Core", [[0, 0, -74.0], [0, 0, -82.0], [0, 0, -92.0]], girth=(0.6, 0.15), design="spar", step=3.6)
tails = [tail]
limbs, membranes, prisms = [], [], []
edge = [(1.2, -21.0), (9.0, -25.0), (17.4, -33.0), (21.4, -43.0), (20.0, -52.0), (21.0, -55.0), (15.6, -64.0), (8.0, -71.0), (0.8, -75.0)]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    F = lambda r, z, a=a: K.lifted(r, a, z, 0.0055 * r * r)                                 # the leaf cups a little
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 3.0), 30.0, 5.0, 8.0))
    head = K.grown(f"Brow{k}", None, [P(1.2, -2.2), P(4.0, -3.4), P(4.4, 1.0), P(2.4, 4.6), P(0.3, 6.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.0)
    limbs.append(head)
    limbs.append(K.grown(f"Feeler{k}", f"Brow{k}", [K.along(head, 0.75)[0], P(5.0, 8.6), P(6.4, 13.4)], girth=(0.5, 0.15), design="spar", section=2, step=2.8))
    chest = K.grown(f"Chest{k}", "Core", [P(0.9, -4.0), P(3.6, -6.6), P(5.0, -12.0), P(3.4, -18.0), P(1.0, -21.0)], girth=(0.7, 0.5), design="rib", section=2, step=2.4)
    limbs.append(chest)
    rim = K.grown(f"Rim{k}", "Core", [F(*q) for q in edge], girth=(0.8, 0.5), design="rib", section=2, step=3.0, sway=ROCK)
    limbs.append(rim)
    membranes.append(K.web(rim, "Core", 6))
    veins = []
    for j, (z0, t) in enumerate(((-24.0, 0.28), (-31.0, 0.40), (-39.0, 0.54), (-48.0, 0.68), (-57.0, 0.80))):
        end = K.along(rim, t)[0]
        r1, z1 = K.rz(end)
        veins.append(K.grown(f"Vein{k}{j}", "Core", [[0, 0, z0], F(r1 * 0.5, z0 + (z1 - z0) * 0.40), F(r1 * 0.96, z1)], girth=(0.8, 0.3), design="spar", section=2, step=3.4, sway=ROCK))
    limbs += veins
    prisms += K.plates(veins[1], (0.60,), (0.6, 1.8, 4.4)) + K.plates(veins[3], (0.58,), (0.6, 1.8, 4.4))
    for j, (t, knee, foot) in enumerate(((0.24, (12.0, 1.0), (15.0, 11.0)), (0.52, (18.0, -10.0), (29.0, -5.0)), (0.74, (18.0, -18.0), (31.0, -22.0)))):
        step = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "phase": 1.6 * j + math.pi * k}
        thigh = K.grown(f"Thigh{k}{j}", f"Chest{k}", [K.along(chest, t)[0], L(*knee)], girth=(1.0, 0.8), design="spar", section=2, step=2.8, sway=step)
        shin = K.grown(f"Shin{k}{j}", f"Thigh{k}{j}", [L(*knee), L(*foot)], girth=(0.8, 0.3), design="spar", section=2, step=2.8, sway=step)
        r0, z0 = K.rz(K.along(chest, t)[0])
        dr, dz = knee[0] - r0, knee[1] - z0
        w = math.hypot(dr, dz)
        nr, nz = -dz / w, dr / w                                                            # square to the thigh, in the plan
        lobes = []
        for m in (-1, 1):                                                                  # the small leaf it wears on each limb
            lobes.append(K.grown(f"Lobe{k}{j}{'ab'[m > 0]}", f"Thigh{k}{j}", [K.along(thigh, 0.30)[0], L(r0 + dr * 0.66 + nr * 3.8 * m, z0 + dz * 0.66 + nz * 3.8 * m), L(*knee)], girth=(0.6, 0.4), design="rib", section=2, step=2.6, sway=step))
        limbs += [thigh, shin] + lobes
        membranes.append(K.web(lobes[0], lobes[1], 3))
        if j:
            prisms += K.plates(thigh, (0.62,), (0.6, 1.8, 3.6))
membranes += [K.web("Brow0", "Brow1", 3), K.web("Chest0", "Chest1", 4)]
prisms += K.plates(core, (0.36, 0.48, 0.60, 0.72, 0.84), (0.9, 3.4, 5.0))
prisms.append(K.sting(tail, -91.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "autumn: ribbons off the leaf's edge.", grow=[("stream", "Rim{k}", 0.62, (1.0, 0.1, -0.9), 36.0)]),
    "Charge": K.form(limbs, N, "a leaf with a thorn.", grow=[("blade", "Thigh{k}1", 0.96, (0.6, 0.8, 0.5), 28.0)], bare=["Vein{k}0", "Vein{k}2", "Vein{k}4", "Lobe{k}0a", "Lobe{k}0b", "Lobe{k}1a", "Lobe{k}1b", "Feeler{k}"]),
    "Mass": K.form(limbs, N, "a leaf that stands in a gale: limb braced to rim.", grow=[("prop", "Rim{k}", 0.5, (1.0, -0.3, 0.0), 14.0)], struts=[("Shin{k}2", 0.7, "Rim{k}", 0.45)]),
    "Space": K.form(limbs, N, "seen from the next tree.", grow=[("thread", "Shin{k}1", 0.96, (1.0, 0.2, 0.2), 38.0), ("thread", "Rim{k}", 0.70, (1.0, 0.0, -0.9), 38.0)]),
}


SPEC = {
    "thin": True,
    "species": "LeafInsect",
    "premise": "A leaf that walks: a midrib, paired veins, a nibbled edge, and smaller leaves on its limbs. It rocks as it goes, in case you were watching.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Phyllium (the leaf insects)", "kept": ["a body like a veined leaf", "small leaves on its limbs", "the rocking walk"],
              "changed": ["two identical faces", "a sting where the stalk would be"], "vessel": "no hull is a leaf"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 42.0, "attack": "whip", "turn_rate": 5.0, "feel": "Rock forward, rock back. Nobody looks at a leaf."},
}
