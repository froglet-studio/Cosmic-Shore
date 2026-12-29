"""The Trilobite: three lobes, a crescent and a great many ribs.

THE REAL ANIMAL (Trilobita, 270 million years of them): a broad crescent of a head shield whose corners run back in two long spines, a raised lobe down the
middle, ribbed lobes on either side, crescent sight ridges, and a small ribbed tail shield.
THE HYPERSEA'S: N = 2, plated on both faces, so it is the same way up either way.

PRISMS: 5 down the core + 2 on the head shield of each side (4) + 3 on the ribs of each side (6) + 1 sting = 16.
MOTION (science): it ripples: the ribs lift one after another, front to back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, RIBS = 2, 68.0, 9
FLEX = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.5, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(1.8, 0.8), design="core", step=3.4, sway=FLEX)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.15), design="spar", step=4.0, sway=FLEX)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    brim = K.grown(f"Brim{k}", None, [P(0.6, 2.6), P(0.6, 13.0), P(12.0, 11.6), P(22.0, 5.4), P(28.6, -5.0), P(31.0, -18.0), P(31.0, -36.0), P(28.0, -52.0)], girth=(1.6, 0.2), design="rib", section=2, step=3.2)
    hem = K.grown(f"Hem{k}", None, [P(1.6, -2.4), P(9.0, -8.0), P(17.0, -9.6), P(24.0, -9.6), P(27.0, -14.0), P(28.4, -26.0), P(28.6, -38.0), P(27.6, -51.0)], girth=(1.0, 0.4), design="rib", section=2, step=3.6)
    brow = K.grown(f"Brow{k}", f"Hem{k}", [K.along(hem, 0.16)[0], P(13.6, -2.4), P(13.0, 2.6), P(8.4, 5.6)], girth=(2.2, 0.8), design="rib", section=2, step=2.8)
    limbs += [brim, hem, brow]
    membranes.append(K.web(brim, hem, 3))
    prisms += K.plates(hem, (0.30, 0.46), (0.6, 2.6, 5.0))
    lobe = K.grown(f"Lobe{k}", None, [P(1.6, -2.4), P(7.4, -9.0), P(7.0, -24.0), P(5.6, -42.0), P(3.6, -58.0), P(0.6, -LONG + 0.4)], girth=(0.9, 0.5), design="rib", section=2, step=4.0, sway=FLEX)
    dome = K.grown(f"Dome{k}", None, [Q(1.6, -2.4), Q(7.6, 3.0), Q(9.0, -6.0), Q(8.4, -24.0), Q(6.4, -44.0), Q(0.6, -LONG + 0.4)], girth=(0.8, 0.5), design="rib", section=2, step=4.4, sway=FLEX)
    limbs += [lobe, dome]
    for j in range(RIBS):                                                                        # a rib: one broad bent blade, falling back to a point
        z, r = -14.0 - 5.4 * j, 23.0 - 0.10 * j - 0.15 * j * j
        lift = {"dir": [0, 1, 0], "amp": 1.8, "waves": 0.1, "phase": -0.8 * j}
        limbs.append(K.grown(f"Rib{k}_{j}", "Core", [P(0.7, z), P(0.62 * r, z - 0.8), P(0.68 * r, z - 1.4), P(r, z - 9.0 - 0.6 * j)], girth=(2.4 - 0.1 * j, 0.3), design="spar", section=2, step=4.6, sway=lift))
        if j in (1, 4, 7):
            prisms += K.plates(limbs[-1], (0.48,), (0.6, 2.0, 5.0))
    edge = [P(1.6, -2.4), P(9.0, -10.4), P(20.0, -12.0)]                                          # the hem of the ribs, notched between each and the next
    for j in range(RIBS):
        z, r = -14.0 - 5.4 * j, 23.0 - 0.10 * j - 0.15 * j * j
        edge += [P(r, z - 9.0 - 0.6 * j), P(0.88 * r, z - 8.0 - 0.6 * j)]
    flank = K.grown(f"Flank{k}", None, edge + [P(3.0, -LONG + 0.4)], girth=(0.5, 0.4), design="rib", section=2, step=5.0, sway=FLEX)
    limbs.append(flank)
    membranes.append(K.web(flank, lobe, 3))
    shield = K.grown(f"Shield{k}", "Core", [P(0.7, -LONG + 6.0), P(9.0, -LONG + 3.4), P(12.4, -LONG - 3.0), P(9.0, -LONG - 11.0), P(0.6, -LONG - 14.6)], girth=(1.2, 0.8), design="rib", section=2, step=3.2, sway=FLEX)
    limbs.append(shield)
membranes += [K.web("Lobe0", "Lobe1", 3), K.web("Shield0", "Shield1", 3)]
prisms += K.plates(core, tuple(0.18 + 0.15 * j for j in range(5)), (0.7, 5.0, 5.6))
prisms.append(K.sting(pith, -LONG - 25.6, 6.0))
RIBNAMES = [f"Rib{{k}}_{j}" for j in range(RIBS)]
FORMS = {
    "Time": K.form(limbs, N, "older than hurry: a ribbon off each corner.", grow=[("stream", "Brim{k}", 0.97, (0.2, 0.0, -1.0), 42.0)]),
    "Charge": K.form(limbs, N, "every rib a row of sparks.", grow=[("blade", "Brow{k}", 0.6, (1.0, 0.3, 0.4), 14.0)], thorns=["Brim{k}"], bare=["Dome{k}", "Lobe{k}", "Hem{k}"] + RIBNAMES),
    "Mass": K.form(limbs, N, "a stone that remembers swimming.", grow=[("prop", "Shield{k}", 0.4, (1.0, 0.0, -0.2), 9.0)]),
    "Space": K.form(limbs, N, "feelers across an ocean.", grow=[("thread", "Brow{k}", 0.96, (0.5, 0.0, 1.0), 46.0)]),
}
SPEC = {
    "species": "Trilobite",
    "premise": "Three lobes, a crescent and a great many ribs. It was here first and it has seen everything end twice.",
    "role": "omnivore", "symmetry": N, "lead": 14.0, "sway_hz": 0.5, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Trilobita (the trilobites)", "kept": ["a crescent head shield with two long corner spines", "three lobes", "ribs falling back to points", "a small tail shield"],
              "changed": ["plated on both faces"], "vessel": "no hull is ribbed and shielded"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "feel": "Glide low. There is no rush, there never was."},
}
