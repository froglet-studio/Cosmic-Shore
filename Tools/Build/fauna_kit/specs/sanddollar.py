"""The Sand Dollar: a flat round biscuit with a flower pressed into it and five slots cut through.

THE REAL ANIMAL (Mellita, the keyhole sand dollar): alive, it is furred with tiny spines that pass sand along like a crowd passing a singer.
THE HYPERSEA'S: N = 5, face on. The Porpita has a fringe and rings; this one has a flower and holes.

PRISMS: 1 on each side of a petal and 1 on the rim of each fifth (15) + 1 sting = 16.
MOTION (science): it hardly bends. The fur along the rim runs round it like wind over grass.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 5, 12.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -4.0], [0, 0, -8.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 11.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

TAU = 2 * math.pi
DOME = 0.0042          # how fast the shell falls away from the middle
for k, a in enumerate(K.angles(N)):
    b = a + TAU / N / 2
    B = lambda along, across, c=a: K.polar(math.hypot(along, across), c + math.atan2(across, along), -2.0 - DOME * (along * along + across * across))          # `along` an angle, `across` it, on the shell
    fur = {"dir": [-math.sin(b), math.cos(b), 0], "amp": 1.6, "waves": 0.3, "pow": 1.4}
    for s, n in ((-1, "L"), (1, "R")):          # a petal: two sides that meet at the tip
        side = rib(f"Petal{k}{n}", None if s < 0 else f"Petal{k}L", [B(1.5, 0.0), B(6.0, s * 1.4), B(12.0, s * 4.0), B(18.0, s * 4.8), B(23.0, s * 3.4), B(25.6, 0.0)], (2.2, 2.0), 1.9)
        limbs.append(side)
        prisms += K.plates(side, (0.60,), (0.6, 1.9, 3.8))
    vein = rib(f"Vein{k}", f"Petal{k}L", [B(25.6, 0.0), B(31.0, 0.0), B(37.0, 0.0)], (0.9, 1.2), 2.2)          # holds the rim
    rim = rib(f"Rim{k}", f"Vein{k}", [K.along(vein, 1.0)[0]] + [B(r, 0.0, a + u * TAU / N) for u, r in ((0.14, 38.4), (0.28, 38.6), (0.42, 37.6), (0.5, 37.0), (0.58, 37.6), (0.72, 38.6), (0.86, 38.4), (1.0, 37.0))], (2.4, 2.4), 2.1)
    spoke = rib(f"Spoke{k}", f"Rim{k}", [K.along(rim, 0.5)[0], B(34.0, 0.0, b)], (1.0, 1.0), 2.0)
    slot = rib(f"Slot{k}", f"Spoke{k}", [B(28.0 + 6.0 * math.cos(TAU * i / 12), 1.9 * math.sin(TAU * i / 12), b) for i in range(13)], (2.0, 2.0), 1.6)          # a slot, between two petals
    limbs += [vein, rim, spoke, slot]
    for j in range(6):          # fur
        c = a + (j + 0.5) / 6 * TAU / N
        root = K.along(rim, (j + 0.5) / 6)[0]
        limbs.append(rib(f"Fur{k}_{j}", f"Rim{k}", [root, K.polar(math.hypot(root[0], root[1]) + 4.6, c + 0.03, root[2] - 1.6)], (0.9, 0.5), 2.4, sway=dict(fur, phase=c)))
    prisms += K.plates(rim, (0.25,), (0.6, 1.9, 3.8))
for k in range(N):
    membranes.append(K.web(f"Petal{k}L", f"Petal{k}R", 3))
prisms.append(K.sting(tail, -LONG - 10.6, 5.0))
SKIN = ["Slot{k}", "Spoke{k}", "Vein{k}", "Petal{k}L", "Petal{k}R"] + [f"Fur{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "the fur goes round. The coin stays where it is.", grow=[("stream", "Fur{k}_2", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "milled at the edge.", grow=[("blade", "Rim{k}", 0.5, (1.0, 0.0, -0.3), 4.0)], thorns=["Tail"], bare=SKIN),
    "Mass": K.form(limbs, N, "small change, and heavy.", grow=[("prop", "Rim{k}", 0.5, (1.0, 0.0, -0.2), 3.6)]),
    "Space": K.form(limbs, N, "five holes to look through.", grow=[("thread", "Fur{k}_3", 0.6, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "SandDollar",
    "premise": "Do not spend it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 3.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Keyhole sand dollar (Mellita quinquiesperforata)", "kept": ["a flat round shell with a scalloped rim", "five petals pressed into it", "five slots cut right through"],
              "changed": ["it flies face first, so there is no up", "a sting behind the shell"], "vessel": "no hull is a coin"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "Fly it flat on like a thrown plate."},
}
