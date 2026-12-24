"""The Cobra: a hood like an open hand, and a long smooth argument behind it.

THE REAL ANIMAL (Naja): a small blunt head, long ribs that swing out to spread the neck into a hood with a pair of rings on it, and a smooth body
that runs back to a whip of a tail.
THE HYPERSEA'S: N = 2, seen from above, hood always spread. The forked tongue leads the crystal.

PRISMS: 1 in each ring of the hood (2) + 1 on each edge (2) + 11 down the core + 1 sting = 16.
MOTION (science): the body throws a slow wave back from the hood; the hood itself stays level.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, RIBS = 2, 176.0, 6
WAVE = {"dir": [1, 0, 0], "amp": 9.0, "waves": 1.2, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.12, 0.3, 0.5, 0.75, 1.0)], girth=(2.2, 0.7), design="core", step=3.6, sway=WAVE)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.6, 0.15), design="spar", step=4.0, sway=WAVE)
limbs, membranes, prisms = [], [], []


def hood(z):
    """Half the hood's width at z: it springs from behind the head, is widest a third of the way down, and runs out into the body."""
    s = (-z - 8.0) / 46.0
    return 4.2 + (17.5 * math.sin(math.pi * s ** 0.72) ** 0.85 if 0.0 < s < 1.0 else 0.0)


for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(4.4, -8.4), P(7.4, -5.0), P(6.6, 1.0), P(4.2, 6.4), P(0.4, 8.6)], girth=(1.0, 0.7), design="rib", section=2, step=2.4)
    fork = K.grown(f"Fork{k}", f"Face{k}", [K.along(face, 0.985)[0], P(0.4, 14.0), P(0.8, 19.0), P(3.6, 25.0)], girth=(0.4, 0.15), design="whip", section=2, step=2.6, sway={"dir": "radial", "amp": 1.0, "waves": 0.6})
    limbs += [face, fork]
    edge = K.grown(f"Edge{k}", None, [P(1.2, -2.6), P(4.4, -8.6)] + [P(hood(z), z) for z in (-12.0, -18.0, -25.0, -33.0, -42.0, -50.0)] + [P(3.8, -58.0)], girth=(1.2, 0.8), design="rib", section=2, step=3.0)
    limbs.append(edge)
    flank = K.grown(f"Flank{k}", f"Edge{k}", [K.along(edge, 0.985)[0], P(5.0, -80.0), P(5.6, -108.0), P(4.4, -146.0), P(1.2, -LONG + 0.6)], girth=(0.8, 0.4), design="rib", section=2, step=4.0, sway=WAVE)
    limbs.append(flank)
    prisms += K.plates(edge, (0.52,), (0.7, 2.6, 5.4))
    for j in range(RIBS):                                                                        # the ribs that hold the hood open
        z = -13.0 - 6.6 * j
        limbs.append(K.grown(f"Rib{k}_{j}", "Core", [P(0.8, z + 2.0), P(0.5 * hood(z), z + 0.6), P(0.97 * hood(z), z - 1.6)], girth=(0.6, 0.4), design="spar", section=2, step=4.0))
    ring = K.grown(f"Ring{k}", f"Rib{k}_1", [K.along(K.find(limbs, f"Rib{k}_1"), 0.30)[0]] + [P(9.6 + 4.9 * math.sin(t), -24.0 - 5.2 * math.cos(t)) for t in (-0.7, 0.3, 1.3, 2.3, 3.3, 4.3, 5.2)], girth=(1.2, 0.9), design="rib", section=2, step=2.6)
    limbs.append(ring)
    prisms += K.plates(K.find(limbs, f"Rib{k}_2"), (0.55,), (0.7, 3.4, 4.0))
    keel = K.grown(f"Keel{k}", None, [Q(1.0, -2.6), Q(3.6, -12.0), Q(4.4, -40.0), Q(5.0, -90.0), Q(3.8, -146.0), Q(1.0, -LONG + 0.6)], girth=(0.6, 0.3), design="rib", section=2, step=4.6, sway=WAVE)
    limbs.append(keel)
membranes += [K.web("Edge0", "Edge1", 5), K.web("Face0", "Face1", 3), K.web("Flank0", "Flank1", 3)]
prisms += K.plates(core, tuple(0.07 + 0.085 * i for i in range(11)), (0.7, 3.6, 5.6))
prisms.append(K.sting(pith, -LONG - 13.6, 6.0))
BONES = [f"Rib{{k}}_{j}" for j in range(RIBS)]
FORMS = {
    "Time": K.form(limbs, N, "the strike, drawn out: ribbons off the hood.", grow=[("stream", "Edge{k}", 0.5, (0.8, 0.0, -0.9), 42.0)]),
    "Charge": K.form(limbs, N, "the warning.", grow=[("blade", "Flank{k}", 0.2, (1.0, 0.2, -0.4), 22.0)], thorns=["Edge{k}"], bare=["Keel{k}", "Flank{k}"] + BONES),
    "Mass": K.form(limbs, N, "the king: thick through, slow to turn.", grow=[("prop", "Edge{k}", 0.5, (1.0, 0.0, 0.0), 11.0)]),
    "Space": K.form(limbs, N, "a hood for a horizon.", grow=[("thread", "Edge{k}", 0.5, (1.0, 0.0, 0.5), 44.0), ("thread", "Flank{k}", 0.6, (0.9, 0.0, -0.8), 42.0)]),
}
SPEC = {
    "species": "Cobra",
    "premise": "A hood like an open hand, and a long smooth argument behind it.",
    "role": "predator", "symmetry": N, "lead": 25.5, "sway_hz": 0.5, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Naja (the cobras)", "kept": ["the spread hood and its ribs", "the pair of rings on it", "a forked tongue", "a long tapering body"],
              "changed": ["the hood never closes"], "vessel": "no hull has a hood"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 5.0, "feel": "Rise, sway, and make them choose."},
}
