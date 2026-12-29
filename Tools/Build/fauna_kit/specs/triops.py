"""The Triops: a tadpole shrimp. One smooth round shield with a bite out of the back of it, two lamps set close together, and from under the shield a thin ringed tail that ends in two long threads.

THE REAL ANIMAL (Triops cancriformis): its eggs wait in dry mud for years; when it rains it has a month to do everything.
THE HYPERSEA'S: N = 2, seen from above. The HorseshoeCrab has one spike; this has a long ringed tail and two threads.

PRISMS: 3 on the shield and 1 on the thread a side, + 1 sting = 9.
MOTION (science): dozens of small paddles beat under the shield in a wave, and the tail flicks.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
FORE = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -27.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

PADDLE = {"dir": [0, 0, 1], "amp": 1.8, "waves": 0.2, "pow": 1.2}
FLICK = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.6, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    shield = rib(f"Shield{k}", "Core", [P(0.4, -1.7), P(5.0, -1.2), P(10.4, -4.4), P(14.0, -10.0), P(14.8, -17.0), P(12.8, -24.0), P(8.6, -29.4), P(6.4, -28.4), P(4.6, -23.4), P(2.4, -20.6), P(0.4, -20.0)], (1.7, 1.3), 2.0)
    rim = rib(f"Rim{k}", f"Shield{k}", [K.along(shield, 0.10)[0], P(8.6, -6.0), P(11.4, -11.4), P(12.0, -17.0), P(10.4, -22.6), K.along(shield, 0.66)[0]], (0.9, 0.7), 2.0)
    lamp = rib(f"Lamp{k}", "Core", [[0, 0, -6.2]] + [P(*q) for q in loop(1.9, -6.2, 1.2, 1.7, 9)], (1.6, 1.4), 0.9)
    groove = rib(f"Groove{k}", f"Rim{k}", [K.along(rim, 0.30)[0], P(6.4, -12.6), P(3.0, -13.6), P(0.4, -13.0)], (1.0, 0.8), 1.8)
    limbs += [shield, rim, lamp, groove]
    for j, (s, r, z) in enumerate(((0.20, 25.0, 1.0), (0.23, 27.0, -7.0), (0.26, 25.0, -15.0))):          # three feeling threads a side
        q = K.rz(K.along(shield, s)[0])
        limbs.append(rib(f"Feel{k}_{j}", f"Shield{k}", [K.along(shield, s)[0], P((q[0] + r) / 2, (q[1] + z) / 2 + 0.6), P(r, z)], (0.7, 0.3), 2.6, sway=PADDLE))
    for j in range(5):          # paddles, seen past the bite in the shield
        z = -23.0 - 1.9 * j
        limbs.append(rib(f"Paddle{k}_{j}", "Core", [P(0.3, z + 0.6), P(3.4 - 0.35 * j, z - 0.6), P(4.4 - 0.5 * j, z - 2.2)], (1.0, 0.6), 1.6, sway=dict(PADDLE, phase=-0.7 * j)))
    rod = rib(f"Rod{k}", "Core", [P(0.4, -20.4), P(2.4, -22.4), P(2.3, -30.0), P(1.8, -37.0), P(1.4, -43.6), P(0.4, -44.2)], (1.1, 0.8), 2.0, sway=FLICK)
    limbs.append(rod)
    for j in range(8):          # rings down the tail
        s = 0.30 + 0.078 * j
        q = K.rz(K.along(rod, s)[0])
        limbs.append(rib(f"Ring{k}_{j}", f"Rod{k}", [K.along(rod, s)[0], P(0.2, q[1] - 0.3)], (1.5, 1.3), 1.4, sway=FLICK))
    thread = rib(f"Thread{k}", f"Rod{k}", [K.along(rod, 0.93)[0], P(4.0, -50.0), P(7.6, -59.0), P(9.4, -69.0), P(9.0, -77.0)], (1.2, 0.5), 2.6, sway=FLICK)
    limbs.append(thread)
    prisms += K.plates(shield, (0.20, 0.36, 0.52), (0.5, 1.6, 3.6)) + K.plates(thread, (0.24,), (0.5, 1.3, 2.8))
membranes += [K.web("Shield0", "Shield1", 5)]
prisms.append(K.sting(tail, -LONG - 9.6, 5.0))
SKIN = ["Rim{k}", "Lamp{k}", "Groove{k}"] + [f"Feel{{k}}_{j}" for j in range(3)] + [f"Paddle{{k}}_{j}" for j in range(5)] + [f"Ring{{k}}_{j}" for j in range(8)]
FORMS = {
    "Time": K.form(limbs, N, "it rained. there is a month.", grow=[("stream", "Thread{k}", 0.6, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "everything in the puddle, by thursday.", grow=[("blade", "Shield{k}", 0.45, (1.0, 0.0, -0.3), 5.0)], thorns=["Thread{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "eggs in dry mud, counting.", grow=[("prop", "Shield{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "two threads out behind, as long as the rest of it.", grow=[("thread", "Thread{k}", 0.97, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Triops",
    "premise": "A smooth round shield with a bite out of the back, two lamps close together, and a thin ringed tail that ends in two long threads.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 3.4,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tadpole shrimp (Triops)", "kept": ["the round shield with a bite out of it", "two lamps close together", "the ringed tail", "two long threads"],
              "changed": ["no up: two faces the same", "a sting between the threads"], "vessel": "no hull is all shield"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.4, "feel": "Busy. It never quite stops, noses into everything, and flips over for no reason."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
