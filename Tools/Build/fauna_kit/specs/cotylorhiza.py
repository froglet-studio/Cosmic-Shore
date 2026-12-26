"""The Cotylorhiza: a fried egg, sunny side forward, with fish living under it.

THE REAL ANIMAL (Cotylorhiza tuberculata): a flat pale dish with a round yellow dome in the middle and, below, a crowd of short arms ending in purple buttons. It keeps gardens of algae in its skin and swims up to give them light. Small silver fish shelter among the buttons and are not eaten. It lives half a year.
THE HYPERSEA'S: N = 8, crown first. A high round dome on a wide flat dish with a scalloped edge; below the dish a thick bunch of stalks of two lengths, each with a round button at its end.

PRISMS: 1 on each ray of the dish (8) + 1 sting = 9.
MOTION (science): the dish claps. The dome does not notice.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 8, 46.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -32.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

TAU = 2 * math.pi
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    clap = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 2.2}
    dome = rib(f"Yolk{k}", None, [P(1.6, -1.9), P(8.0, -3.0), P(14.0, -7.0), P(17.0, -13.0), P(16.4, -18.0)], (2.2, 2.0), 4.0)          # the yolk
    limbs.append(dome)
    ray = rib(f"Ray{k}", f"Yolk{k}", [K.along(dome, 0.98)[0], P(26.0, -19.4), P(38.0, -20.6), P(50.0, -23.0)], (1.9, 1.4), 4.6, sway=clap)          # the white
    limbs.append(ray)
    rim = K.along(ray, 0.99)[0]
    hem = rib(f"Ring{k}", f"Ray{k}", [rim] + [K.polar(50.0 + 4.6 * math.sin(math.pi * u) ** 0.7, a + u * TAU / N, -23.0 - 1.4 * math.sin(math.pi * u)) for u in (0.12, 0.35, 0.65, 0.88, 1.0)], (1.8, 1.8), 5.0, sway=clap)          # a scallop of the edge
    limbs.append(hem)
    fold = rib(f"Fold{k}", f"Yolk{k}", [K.along(dome, 0.98)[0]] + [K.polar(16.4, a + u * TAU / N, -18.0) for u in (0.5, 1.0)], (1.8, 1.8), 6.0)          # where the yolk sits
    limbs.append(fold)
    for j, (c, r1, z1, r2, z2, b) in enumerate(((0.0, 15.0, -36.0, 14.0, -56.0, 4.2), (0.5, 27.0, -32.0, 31.0, -44.0, 4.6))):          # stalks with buttons
        w = a + c * TAU / N
        root = K.along(fold, 0.02 if c == 0.0 else 0.5)[0]
        bob = {"dir": [math.cos(w), math.sin(w), 0], "amp": 2.4, "waves": 0.3, "pow": 1.5, "phase": 1.3 * j + 0.7 * k}
        bead = [K.polar(r2 + b * math.sin(u * TAU / 6), w, z2 - b + b * math.cos(u * TAU / 6)) for u in range(7)]
        limbs.append(rib(f"Stalk{k}_{j}", f"Fold{k}", [root, K.polar(r1, w, z1)] + bead, (1.8, 2.0), 3.3, sway=bob))
    prisms += K.plates(ray, (0.55,), (0.6, 2.2, 4.6))
for k in range(N):
    membranes.append(K.web(f"Yolk{k}", f"Yolk{(k + 1) % N}", 2))
    membranes.append(K.web(f"Ray{k}", f"Ray{(k + 1) % N}", 2))
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Ring{k}", "Fold{k}"] + [f"Stalk{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "clap. The fish under it do not look up.", grow=[("stream", "Stalk{k}_1", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "every button is a mouth, and most of them are full.", grow=[("blade", "Ray{k}", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Stalk{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "sunny side forward.", grow=[("prop", "Ray{k}", 0.8, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it carries a garden, and holds it up to the light.", grow=[("thread", "Stalk{k}_1", 0.7, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Cotylorhiza",
    "premise": "A fried egg, sunny side forward, with fish living under it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 3.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fried egg jelly (Cotylorhiza tuberculata)", "kept": ["a high round dome on a wide flat dish", "a scalloped edge", "short stalks below, each ending in a round button"],
              "changed": ["it flies yolk first, so there is no up", "one sting below the middle"], "vessel": "no hull is breakfast"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 20.0, "attack": "lunge", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Clap. Coast. Hold it up to the light."},
}
