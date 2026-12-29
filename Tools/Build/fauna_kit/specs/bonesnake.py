"""The BoneSnake: a snake with nothing on. A long skull with an open jaw, a beaded spine, and short ribs all the way to a point.

THE REAL ANIMAL (any Serpentes, as its skeleton): the most ribs of anything alive, all alike, from neck to needle; a light loose skull, its two lower
jaws not joined; a backbone like a string of beads that ends in a needle.
THE HYPERSEA'S: N = 2 and no ground. The ribs are the outline: gaps between them, no skin anywhere.

PRISMS: 9 beads down the spine + 1 on each of 3 pairs of hoops (6) + 1 sting = 16.
MOTION (science): one slow wave from the skull to the needle; the ribs ride it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, PAIRS = 2, 128.0, 17
WAVE = {"dir": [0, 1, 0], "amp": 11.0, "waves": 1.5, "pow": 0.6}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.25, 0.5, 0.75, 1.0)], girth=(2.0, 0.8), design="core", step=2.6, sway=WAVE)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 11.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.2), design="spar")
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    skull = K.grown(f"Skull{k}", None, [P(1.0, -2.6), P(7.6, -6.6), P(10.0, -1.0), P(7.0, 7.0), P(4.6, 14.0), P(0.4, 18.0)], girth=(1.0, 0.7), design="rib", step=2.0)
    ring = K.grown(f"Socket{k}", None, [P(1.2, 0.4), P(3.6, -2.2), P(6.6, -0.6), P(6.0, 4.0), P(3.0, 6.0), P(1.2, 3.6)], girth=(0.7, 0.6), design="rib", step=1.8)
    fang = K.grown(f"Fang{k}", f"Skull{k}", [K.along(skull, 0.86)[0], K.lifted(4.4, a, 15.4, 3.4), K.lifted(3.6, a, 12.0, 7.8)], girth=(1.0, 0.1), design="spar", step=2.0)
    limbs += [skull, ring, fang]
    for j in range(PAIRS):                                                                       # the ribs, each a sickle swept back
        t = (j + 0.6) / PAIRS
        z, r = -9.0 - 112.0 * t, 7.4 * min(1.0, 0.72 + 1.6 * t) * min(1.0, 2.6 * (1.04 - t)) ** 0.7
        limbs.append(K.grown(f"Hoop{k}_{j}", "Core", [P(0.6, z), K.lifted(0.62 * r, a, z + 0.6, 0.34 * r), K.lifted(r, a, z - 3.4, 0.30 * r), K.lifted(0.94 * r, a, z - 8.4, -0.10 * r)],
                             girth=(1.1, 0.25), design="rib", section=2, step=3.0))
    for j in (3, 8, 12):
        prisms += K.plates(K.find(limbs, f"Hoop{k}_{j}"), (0.62,), (0.6, 1.6, 4.0))
prisms += K.plates(core, tuple(0.18 + 0.096 * i for i in range(9)), (1.8, 1.8, 3.4))
prisms.append(K.sting(tail, -LONG - 21.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "what was shed: a ribbon off the longest ribs.", grow=[("stream", "Hoop{k}_8", 0.96, (0.6, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "every rib a hook.", grow=[("blade", "Skull{k}", 0.30, (1.0, 0.1, -0.7), 30.0)], thorns=["Hoop{k}_5", "Hoop{k}_10"]),
    "Mass": K.form(limbs, N, "old bone: the ribs grown together.", struts=[("Hoop{k}_6", 0.7, "Hoop{k}_7", 0.7), ("Hoop{k}_7", 0.7, "Hoop{k}_8", 0.7), ("Hoop{k}_8", 0.7, "Hoop{k}_9", 0.7)],
                   grow=[("prop", "Hoop{k}_8", 0.7, (1.0, 0.0, 0.0), 14.0)]),
    "Space": K.form(limbs, N, "almost dust: threads where the skin was.", grow=[("thread", "Hoop{k}_4", 0.9, (0.8, 0.0, 1.0), 40.0), ("thread", "Hoop{k}_12", 0.9, (0.8, 0.0, -1.0), 40.0)]),
}
SPEC = {
    "species": "BoneSnake",
    "premise": "A long skull, a string of beads and more ribs than it can count, going quietly about its business without the rest of the snake.",
    "role": "predator", "symmetry": N, "lead": 18.6, "sway_hz": 0.45, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Serpentes (a snake's skeleton)", "kept": ["ribs all alike, from neck to needle", "a beaded spine", "an open skull with fangs"],
              "changed": ["no skin, no ground"], "vessel": "the Serpent hull is closed segments; this is open hoops"},
    "spindles": [core] + limbs + [tail], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 6.0, "feel": "You rattle a little when you turn."},
}
