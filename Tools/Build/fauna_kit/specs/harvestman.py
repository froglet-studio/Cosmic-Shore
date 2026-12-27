"""The Harvestman: a bead of a body slung between eight impossibly long, thin, bent limbs.

THE REAL ANIMAL (Opiliones, daddy longlegs): one round body with no waist, limbs twenty times as long as it, each raised to a high knee
and let down to a fine foot; the second pair, the longest, feels the way ahead. They gather in caves in thousands and bob together.
THE HYPERSEA'S: N = 2: from ahead one side's knees rise as the other's fall. The limbs are all of it, so the prisms sit at the knees,
far out: a ring of lamps round nothing.

PRISMS: on the three hinder pairs, 1 at each knee (6) + 1 below it (6) + 1 more on the last two pairs (4) + 1 sting = 17.
MOTION (science): it bobs: every knee gives together, and the long pair wanders.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
BOB = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.3, "pow": 1.0}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -19.0]], girth=(1.6, 0.6), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -19.0], [0, 0, -38.0], [0, 0, -58.0]], girth=(0.35, 0.12), design="whip", sway={"dir": [1, 0, 0], "amp": 1.5, "waves": 0.6})
limbs, membranes, prisms = [], [], []
for i, a in enumerate(K.angles(6)):                                        # the bead: a round cage of six ribs
    limbs.append(K.grown(f"Bead{i}", "Core", [K.polar(0.8, a, -2.6), K.polar(5.4, a, -5.0), K.polar(7.0, a, -10.5), K.polar(5.2, a, -16.0), K.polar(0.8, a, -18.8)], girth=(0.35, 0.25), design="rib", section=2, step=2.4))
membranes += [K.web(f"Bead{i}", f"Bead{(i + 1) % 6}", 3) for i in range(6)]
# (root z, knee out, knee z, foot out, foot z, how high the knee, how low the foot)
STRIDE = ((-5.0, 24.0, 5.0, 43.0, 11.0, 15.0, 13.0), (-8.0, 33.0, -8.0, 62.0, -2.0, 19.0, 10.0), (-12.0, 29.0, -16.0, 52.0, -24.0, 17.0, 15.0), (-15.0, 25.0, -28.0, 45.0, -44.0, 15.0, 15.0))
for k, a in enumerate(K.angles(N)):
    Q = lambda r, z, h, a=a: K.lifted(r, a, z, h)
    for j, (z0, kr, kz, fr, fz, up, down) in enumerate(STRIDE):
        bob = dict(BOB, amp=6.0 if j == 1 else 3.0, phase=0.5 * j + (1.6 if j == 1 else 0.0))
        rise = K.grown(f"Rise{k}{j}", "Core", [Q(0.9, z0, 0.0), Q(8.5, z0 + (kz - z0) * 0.25, up * 0.42), Q(kr * 0.68, z0 + (kz - z0) * 0.65, up * 0.86), Q(kr, kz, up)], girth=(0.85, 0.5), design="spar", section=2, step=3.2, sway=bob)
        fall = K.grown(f"Fall{k}{j}", f"Rise{k}{j}", [Q(kr, kz, up), Q(kr + (fr - kr) * 0.42, kz + (fz - kz) * 0.42, up * 0.62), Q(kr + (fr - kr) * 0.8, kz + (fz - kz) * 0.8, -down * 0.45), Q(fr, fz, -down), Q(fr + 5.0, fz + 1.0, -down - 1.0)], girth=(0.55, 0.1), design="spar", section=2, step=3.2, sway=bob)
        limbs += [rise, fall]
        if j > 0:                                                          # the front pair reaches past the crystal, so it carries none
            prisms += K.plates(rise, (0.86,) if j == 1 else (0.56, 0.86), (0.5, 1.5, 3.8)) + K.plates(fall, (0.24,), (0.5, 1.3, 3.6))
    limbs.append(K.grown(f"Palp{k}", "Core", [Q(0.8, -3.0, 0.0), Q(4.0, 1.0, 0.5), Q(5.6, 5.0, 0.0), Q(3.0, 8.6, -0.5)], girth=(0.6, 0.15), design="spar", section=2, sway={"dir": "radial", "amp": 1.2, "waves": 0.4}))
prisms.append(K.sting(tail, -57.6, 5.0))
K.stout_all(["Fall#", "Rise#"], limbs, membranes, N, (1.6, 1.0), every=5.0)          # wide enough to see in the game
FORMS = {
    "Time": K.form(limbs, N, "the quick step: ribbons off its longest feet.", grow=[("stream", "Fall{k}1", 0.96, (0.7, -0.9, 0.6), 38.0)]),
    "Charge": K.form(limbs, N, "eight needles: a blade raised from the high knees.", grow=[("blade", "Rise{k}1", 0.97, (0.5, 0.1, 1.0), 32.0)], thorns=["Fall{k}2", "Fall{k}3"]),
    "Mass": K.form(limbs, N, "the old bridge: knee braced to knee.", grow=[("prop", "Fall{k}2", 0.8, (1.0, -0.3, 0.2), 20.0)], struts=[("Rise{k}1", 0.95, "Rise{k}2", 0.95), ("Rise{k}2", 0.95, "Rise{k}3", 0.95)]),
    "Space": K.form(limbs, N, "a cave with nobody in it: threads to the floor.", grow=[("thread", "Fall{k}1", 0.95, (0.1, 0.0, -1.0), 40.0), ("thread", "Rise{k}2", 0.96, (0.2, -0.2, 1.0), 46.0)]),
}


SPEC = {
    "species": "Harvestman",
    "premise": "A bead of a body slung between eight impossibly long thin limbs, every knee held high. One is a curiosity; a cave roof of them, "
               "bobbing together, is the reason to look up.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 14.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Opiliones (harvestmen, daddy longlegs)", "kept": ["one round body with no waist", "limbs many times its length", "high knees and fine feet", "the longest pair feels ahead"],
              "changed": ["one side's knees rise as the other's fall", "a sting on a thread behind"], "vessel": "no hull is this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 21.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.5, "feel": "You are mostly legs. It sways, steps wide and bobs when it stops."},
}
