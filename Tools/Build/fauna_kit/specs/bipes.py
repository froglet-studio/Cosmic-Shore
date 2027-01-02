"""The Bipes: a worm with hands.

THE REAL ANIMAL (Bipes biporus): the Mexican mole lizard. It is neither a worm nor a snake, and has never been seen to
answer to lizard. It is pink, ringed from end to end, as long as a pencil, and it digs through the sand of Baja California
with two broad little hands set right behind its head. There is nothing where the other two would be.

THE HYPERSEA'S: N = 2, seen from above: a long body of one width, ringed like a worm, a blunt round head, a blunt end,
and one pair of short strong arms at the neck with five big claws each.

PRISMS: 6 down each side (12) + 1 on each arm (2) + 1 sting = 15.
MOTION (science): a wave down the body, and the hands digging.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 134.0
DIG = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", None, [P(0.3, -1.8), P(0.3, 8.8), P(3.4, 7.6), P(5.0, 4.0), P(5.2, -3.0), P(4.4, -9.0), P(5.2, -20.0), P(5.6, -48.0), P(5.6, -84.0), P(5.4, -114.0), P(4.6, -128.0), P(0.4, -LONG + 1.0)], (1.7, 1.3), 5.0)
    limbs.append(side)
    ring = [P(2.5 + 0.7 * math.cos(t * math.pi / 3), 3.4 + 0.8 * math.sin(t * math.pi / 3)) for t in range(7)]
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [near(side, ring[1])] + ring[1:] + ring[1:2], (0.9, 0.9), 1.2))
    arm = rib(f"Fore{k}", f"Side{k}", [near(side, P(4.6, -10.0)), P(13.0, -9.0), P(18.0, -5.0), P(22.0, -4.0), P(27.0, -1.0), P(30.0, -6.0), P(28.0, -12.0), P(22.0, -13.0), P(16.0, -14.4), near(side, P(5.0, -16.0))], (1.7, 1.4), 2.6, sway=DIG)
    limbs.append(arm)
    for j, (r, z, r1, z1) in enumerate(((22.4, -3.8, 23.6, 6.6), (25.4, -1.8, 29.4, 8.0), (28.0, -2.2, 35.6, 5.6), (29.6, -5.6, 39.0, -0.6), (29.0, -9.4, 38.0, -8.4))):          # five big claws
        d = math.hypot(r1 - r, z1 - z)
        nr, nz = 1.3 * (z - z1) / d, 1.3 * (r1 - r) / d
        limbs.append(rib(f"Claw{k}_{j}", f"Fore{k}", [near(arm, P(r + nr, z + nz)), P(0.5 * (r + r1) + 1.2 * nr, 0.5 * (z + z1) + 1.2 * nz), P(r1, z1), P(0.5 * (r + r1) - 0.4 * nr, 0.5 * (z + z1) - 0.4 * nz), near(arm, P(r - nr, z - nz))], (0.9, 0.9), 3.0, sway=DIG))
    for j in range(11):          # the rings, one bright band and one plain
        z = -20.0 - 9.8 * j
        w = 5.4
        one = rib(f"Band{k}_{j}", "Core", [P(0.3, z), P(0.5 * w, z - 0.3), near(side, P(w, z - 0.8))], (0.9, 0.9), 5.4)
        two = rib(f"BandIn{k}_{j}", "Core", [P(0.3, z - 4.4), P(0.5 * w, z - 4.6), near(side, P(w, z - 5.0))], (0.9, 0.9), 5.4)
        limbs += [one, two]
        membranes.append(K.web(one, two, 2, every=4.0))
    prisms += K.plates(side, (0.30, 0.41, 0.52, 0.63, 0.74, 0.85), (0.6, 1.8, 4.2)) + K.plates(arm, (0.22,), (0.6, 1.8, 3.6))
for k in range(N):
    K.fill(f"Fore{k}", limbs, membranes, prisms)
    for j in range(5):
        K.fill(f"Claw{k}_{j}", limbs, membranes, prisms, across=2, every=3.4)
membranes.append(K.web("Side0", "Side1", 3, every=3.4))
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Side{k}"] + [f"Claw{{k}}_{j}" for j in range(5)] + [f"{w}{{k}}_{j}" for w in ("Band", "BandIn") for j in range(11)]
FORMS = {
    "Time": K.form(limbs, N, "a ripple, going by under the sand.", grow=[("stream", "Side{k}", 0.62, (0.8, 0.0, -1.0), 28.0)]),
    "Charge": K.form(limbs, N, "digs.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, -0.6), 14.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more of it than you thought.", grow=[("prop", "Side{k}", 0.56, (1.0, 0.0, -0.1), 9.0)]),
    "Space": K.form(limbs, N, "nobody has seen it for a year.", grow=[("thread", "Side{k}", 0.74, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "Bipes",
    "premise": "A long ringed worm of a body with two broad hands behind its head, and nothing else. It is for digging.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.8,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bipes biporus (Mexican mole lizard)", "kept": ["one width from end to end, ringed", "a pair of strong hands right behind the head", "no other limbs"],
              "changed": ["the claws spread wide so that they show", "a sting behind the tail"], "vessel": "no hull has only hands"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.2, "feel": "A long pull with both hands, and the rest of it follows."},
}
