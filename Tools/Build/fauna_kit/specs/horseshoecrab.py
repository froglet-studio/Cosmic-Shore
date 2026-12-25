"""The Horseshoe Crab: a helmet, a hinge and a spike.

THE REAL ANIMAL (Limulus polyphemus): a great smooth horseshoe of a shield whose corners sweep back, two small side ridges for sight, a hinged second
shield edged with short spines, and a long straight tail spike. It has not changed its mind in four hundred million years.
THE HYPERSEA'S: N = 2, domed on both faces, so it cannot be turned over.

PRISMS: 4 down the core + 3 round the rim of each side (6) + 1 on each second shield (2) + 2 on the tail spike + 1 sting = 15.
MOTION (science): the hinge flexes slowly and the spike swings to steer.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, SPIKE = 2, 66.0, 62.0
HINGE = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.35, "pow": 1.6}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(2.0, 1.2), design="core", step=3.4, sway=HINGE)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 0.5 * SPIKE], [0, 0, -LONG - SPIKE]], girth=(3.6, 0.2), design="spar", step=4.0, sway=HINGE)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    rim = K.grown(f"Rim{k}", None, [P(0.6, 2.6), P(0.6, 13.6), P(14.0, 11.6), P(26.0, 4.0), P(33.0, -8.0), P(35.6, -22.0), P(34.4, -36.0), P(30.0, -52.0)], girth=(1.8, 0.4), design="rib", section=2, step=3.4)
    inner = K.grown(f"Inner{k}", None, [P(1.6, -2.4), P(3.0, -14.0), P(4.0, -30.0), P(15.0, -34.6), P(20.0, -35.6), P(24.0, -40.0), P(27.0, -47.0), P(29.6, -51.6)], girth=(1.0, 0.4), design="rib", section=2, step=3.8)
    membranes.append(K.web(rim, inner, 4))
    limbs += [rim, inner]
    prisms += K.plates(rim, (0.54, 0.67, 0.80), (0.6, 3.0, 6.2))
    for s, side in enumerate((1, -1)):                                                           # a ridge for sight on each face, and the keel of the dome
        R = lambda r, z, h, side=side, a=a: [x + y for x, y in zip(K.polar(r, a, z), K.polar(side * h, a + math.pi / 2, 0.0))]
        limbs.append(K.grown(f"Ridge{k}_{s}", "Core", [K.polar(side * 0.8, a + math.pi / 2, -4.0), R(8.0, 2.0, 6.0), R(16.0, -4.0, 6.8), R(18.4, -14.0, 6.0), R(17.0, -26.0, 3.4), R(15.0, -33.0, 0.8)], girth=(1.0, 0.5), design="rib", section=2, step=4.0))
    dome = K.grown(f"Dome{k}", None, [Q(1.6, -2.4), Q(6.0, 7.0), Q(10.0, -2.0), Q(10.6, -18.0), Q(8.0, -34.0), Q(7.4, -44.0), Q(4.4, -58.0), Q(0.8, -LONG + 0.4)], girth=(0.9, 0.6), design="rib", section=2, step=4.0, sway=HINGE)
    limbs.append(dome)
    edge = [P(0.8, -35.0), P(13.0, -39.0), P(19.6, -43.0)]                                       # the second shield: a hem of short spines
    for j in range(5):
        r, z = 19.4 - 1.9 * j, -45.0 - 4.3 * j
        edge += [P(r + 4.0, z - 4.6), P(r - 0.6, z - 4.2)]
    edge += [P(6.0, -LONG - 1.0), P(0.8, -LONG + 2.0)]
    shield = K.grown(f"Shield{k}", "Core", edge, girth=(1.2, 0.8), design="rib", section=2, step=3.6, sway=HINGE)
    limbs.append(shield)
    prisms += K.plates(shield, (0.24,), (0.6, 2.6, 5.0))
membranes.append(K.web("Shield0", "Shield1", 5))
prisms += K.plates(core, (0.20, 0.40, 0.62, 0.82), (0.7, 5.4, 6.0)) + K.plates(pith, (0.22, 0.48), (0.6, 2.6, 6.4))
prisms.append(K.sting(pith, -LONG - SPIKE + 0.4, 7.0))
FORMS = {
    "Time": K.form(limbs, N, "the tide going out.", grow=[("stream", "Rim{k}", 0.97, (0.3, 0.0, -1.0), 42.0)]),
    "Charge": K.form(limbs, N, "blue all through.", grow=[("blade", "Shield{k}", 0.30, (1.0, 0.0, -0.5), 12.0)], thorns=["Rim{k}"], bare=["Dome{k}", "Ridge{k}_0", "Ridge{k}_1"]),
    "Mass": K.form(limbs, N, "a hill that came up the beach.", grow=[("prop", "Shield{k}", 0.30, (1.0, 0.0, -0.5), 9.0)]),
    "Space": K.form(limbs, N, "older than the shore.", grow=[("thread", "Rim{k}", 0.97, (0.6, 0.0, -1.0), 48.0)]),
}
SPEC = {
    "species": "HorseshoeCrab",
    "premise": "A helmet, a hinge and a spike. It has not changed its mind in four hundred million years.",
    "role": "omnivore", "symmetry": N, "lead": 14.6, "sway_hz": 0.35, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Limulus polyphemus (the horseshoe crab)", "kept": ["a horseshoe shield with swept corners", "a hinged second shield edged with spines", "a long tail spike", "a ridge for sight on each side"],
              "changed": ["domed on both faces"], "vessel": "no hull is a helmet"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 3.0, "feel": "Push along the bottom. You were never going to be fast."},
}
