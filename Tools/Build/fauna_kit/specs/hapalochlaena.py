"""The Hapalochlaena: a blue-ringed octopus, the size of a golf ball, and the politest warning in the sea.

THE REAL ANIMAL (Hapalochlaena lunulata): for most of the day it is a small brown lump under a shell. Touched, it lights sixty rings, bright blue, each one winking about twice a second. That is the only notice it gives. Its bite is hardly felt, and there is no cure for it, only someone to breathe for you until it wears off. It lives two years and lays its eggs once, and carries them in its arms.
THE HYPERSEA'S: N = 8, crown first. A small round bag of a body covered in rings, a waist, and eight short thick arms that spread behind it and curl at the ends, with rings down every one.

PRISMS: 1 on each arm (8) + 1 sting = 9.
MOTION (science): the arms gather, and open. The rings are quite still. That is the warning.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 8, 64.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -46.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

TAU = 2 * math.pi
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    gather = {"dir": [math.cos(a), math.sin(a), 0], "amp": 7.0, "waves": 0.4, "pow": 1.6}
    bag = rib(f"Bag{k}", None, [P(1.6, -1.9), P(12.0, -4.0), P(20.0, -14.0), P(20.0, -26.0), P(12.0, -37.0), P(10.0, -43.0)], (2.2, 1.8), 3.8)          # a round bag, and a waist
    limbs.append(bag)
    arm = rib(f"Arm{k}", f"Bag{k}", [K.along(bag, 0.985)[0], P(20.0, -50.0), P(35.0, -60.0), P(47.0, -76.0), P(50.0, -94.0), P(43.0, -106.0), P(35.0, -101.0), P(37.0, -93.0)], (5.4, 0.7), 4.2, sway=gather)          # a short thick arm, curled at the end
    limbs.append(arm)
    prisms += K.plates(arm, (0.46,), (0.6, 2.2, 5.0))
    n = [math.cos(a), math.sin(a), 0.0]
    def ring(name, parent, c, r, girth):
        """A ring lying on the skin: round a point c, in the plane that faces away from the middle."""
        u = [-math.sin(a), math.cos(a), 0.0]
        pts = [[c[i] + r * math.cos(q * TAU / 9) * u[i] + n[i] * 0.7 + (r * math.sin(q * TAU / 9) if i == 2 else 0.0) for i in range(3)] for q in range(10)]
        limbs.append(rib(name, parent, [c] + pts, (girth, girth), 5.0, normal=n))
    c = K.along(bag, 0.52)[0]
    ring(f"Ring{k}_0", f"Bag{k}", c, 7.6, 1.5)
    ring(f"Ring{k}_3", f"Bag{k}", K.along(bag, 0.83)[0], 4.6, 1.2)
    ring(f"Ring{k}_1", f"Arm{k}", K.along(arm, 0.22)[0], 7.2, 1.5)
    ring(f"Ring{k}_2", f"Arm{k}", K.along(arm, 0.50)[0], 7.2, 1.4)
for k in range(N):
    membranes.append(K.web(f"Bag{k}", f"Bag{(k + 1) % N}", 2))
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = [f"Ring{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the arms gather. The rings wink. Go.", grow=[("stream", "Arm{k}", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the politest warning in the sea.", grow=[("blade", "Arm{k}", 0.8, (1.0, 0.0, -0.3), 8.0)], thorns=["Bag{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a golf ball. Do not pick it up.", grow=[("prop", "Bag{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "sixty rings, and room for you between them.", grow=[("thread", "Arm{k}", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Hapalochlaena",
    "premise": "The size of a golf ball, and the politest warning in the sea.",
    "role": "predator",
    "symmetry": N,
    "lead": 3.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Blue-ringed octopus (Hapalochlaena lunulata)", "kept": ["a small round bag of a body", "eight short thick arms curled at the ends", "rings on the body and down every arm"],
              "changed": ["it flies body first and has no up", "one sting below, where the real one's is in its bite"], "vessel": "no hull warns you first"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Gather. Open. Leave the rings lit."},
}
