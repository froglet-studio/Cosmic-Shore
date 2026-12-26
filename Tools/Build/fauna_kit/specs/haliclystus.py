"""The Haliclystus: a stalked jelly, a trumpet that gave up swimming, with eight arms round its bell and a pompom on the end of every one.

THE REAL ANIMAL (Haliclystus auricula): it sits on weed by its foot all its life and turns slow cartwheels when it must move house.
THE HYPERSEA'S: N = 8, flying bell first. The Medusa's bell is shut behind; this one's is open in front, and it trails its own stem.

PRISMS: 1 on each arm and 1 on each rib of the bell (16) + 1 sting = 17.
MOTION (science): the arms fold in one at a time, as if each were bringing something to the middle.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 8, 56.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -38.0], [0, 0, -LONG]], girth=(3.0, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

TAU = 2 * math.pi
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    fold = {"dir": [-math.cos(a), -math.sin(a), 0.4], "amp": 3.4, "waves": 0.2, "pow": 1.8, "phase": TAU * k / N}
    puff = {"dir": [0, 0, 1], "amp": 0.6, "waves": 0.2, "pow": 1.3}
    arm = rib(f"Arm{k}", None, [P(1.6, -1.9), P(8.0, -5.6), P(16.0, -7.0), P(25.0, -5.6), P(33.0, -3.6)], (2.0, 1.4), 2.2, sway=fold)          # over the face of the bell and out
    cone = rib(f"Cone{k}", f"Arm{k}", [min((K.along(arm, i / 60)[0] for i in range(61)), key=lambda e: math.dist(e, P(24.0, -5.8))), P(22.0, -12.0), P(15.0, -21.0), P(6.4, -31.0), P(3.0, -42.0), P(5.2, -58.0)], (1.7, 1.4), 2.4)          # down the outside to the stem and its foot
    limbs += [arm, cone]
    end = K.along(arm, 1.0)[0]
    for j in range(3):          # the pompom
        u = (j - 1) * 1.15
        up = (0.5, -0.3)[j % 2]
        c, s = math.cos(u), math.sin(u)
        d = [math.cos(a) * c - math.sin(a) * s, math.sin(a) * c + math.cos(a) * s, up]
        n = math.sqrt(sum(x * x for x in d))
        L = 7.4
        limbs.append(rib(f"Puff{k}_{j}", f"Arm{k}", [end, [end[i] + d[i] / n * L for i in range(3)]], (0.6, 2.4), 2.3, sway=puff))
    prisms += K.plates(arm, (0.60,), (0.6, 2.0, 3.8)) + K.plates(cone, (0.24,), (0.6, 2.0, 3.8))
for k in range(N):
    membranes.append(K.web(f"Cone{k}", f"Cone{(k + 1) % N}", 2))
    limbs.append(rib(f"Hem{k}", f"Arm{k}", [K.along(K.find(limbs, f"Arm{k}"), 0.72)[0], K.polar(18.6, K.angles(N)[k] + math.pi / N, -7.6), K.along(K.find(limbs, f"Arm{(k + 1) % N}"), 0.72)[0]], (1.1, 1.1), 2.2))          # the edge of the bell, scalloped between the arms
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Hem{k}", "Cone{k}"] + [f"Puff{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "one arm folds in. The next one is already thinking about it.", grow=[("stream", "Arm{k}", 0.8, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "eight fists full of pins.", grow=[("blade", "Arm{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Tail"], bare=SKIN),
    "Mass": K.form(limbs, N, "a trumpet with weight behind it.", grow=[("prop", "Cone{k}", 0.4, (1.0, 0.0, -0.2), 3.6)]),
    "Space": K.form(limbs, N, "open wide, every arm of it.", grow=[("thread", "Arm{k}", 0.8, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Haliclystus",
    "premise": "It has eight pompoms and nobody has yet told it what it is cheering for.",
    "role": "predator",
    "symmetry": N,
    "lead": 3.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Stalked jelly (Haliclystus auricula)", "kept": ["an open trumpet of a bell", "eight arms with a pompom on each", "a stem behind"],
              "changed": ["it swims, and drags its stem", "the stem ends in a sting"], "vessel": "no hull is a trumpet"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Open the bell and fall forward. Fold the arms to brake."},
}
